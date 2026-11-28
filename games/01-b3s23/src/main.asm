; B3/S23: Conway's Game of Life for the Atari 2600.
; 4,096 bytes of ROM, the console's own 128 bytes of RAM, no extra chip.
; SPEC.md describes what it does. Documented opcodes only.

        processor 6502
        include "vcs.h"

; ---------------------------------------------------------------------
; The frame. Lines 0-2 VSYNC, 3-51 picture off, 52-228 picture on,
; 229-261 picture off. The engine runs in both stretches with the
; picture off. tools/timing.py names the lines for gate 4.
VBLANK_TIM      = 57            ; 3,648 cycles: expires in line 51
OVERSCAN_TIM    = 38            ; 2,432 cycles: expires in line 261
        include "frame.inc"

; A unit of engine work is started only while the timer shows at least
; this many 64-cycle ticks. tools/check_life.py measures the longest
; unit, and gate 5 fails if any frame outlasts its timer.
UNIT_TICKS      = 19            ; 18 whole ticks = 1,152 cycles
VB_TICKS        = UNIT_TICKS+5  ; and 320 more for the status digits

ROWS            = 18
W               = 4
GRIDSZ          = ROWS*W

ST_EDIT         = 0             ; the cursor is out, nothing runs
ST_RUN          = 1             ; generation after generation
ST_RUNONE       = 2             ; finish this generation, then edit

FIRST_DELAY     = 16            ; frames before a held stick repeats
REPEAT_DELAY    = 4             ; frames between repeats
NOTE_VOL        = 10

CURSOR_COL      = $46           ; red
CELL_COL        = $CA           ; green
CELL_BW         = $0E
STRIP_COL       = $0C

; ---------------------------------------------------------------------
; RAM. The grid must be at $80 with ghost straight after it: the engine
; reads "row 18" as ghost.
        SEG.U ram
        ORG $80
grid    ds GRIDSZ               ; $80  the cells
ghost   ds W                    ; $C8  old row 0, or empty for walls
hA      ds 8                    ; $CC  sums of the row above
hC      ds 8                    ; $D4  sums of this row
scratch                         ;      free between engine units:
hB      ds 8                    ; $DC  sums of the row below
s0      ds 1                    ; $E4
tr      ds 1
ts      ds 1
tp      ds 1
tpr     ds 1                    ; $E8
t1      ds 1                    ; $E9
tq      ds 1                    ; $EA
rowoff  ds 1                    ; $EB  next row, or $FF between generations
frame   ds 1                    ; $EC
state   ds 1                    ; $ED
cursX   ds 1                    ; $EE  0-31
cursY   ds 1                    ; $EF  0-17
curRow  ds 1                    ; $F0  cursY*4 on frames it shows, else $FF
gen     ds 3                    ; $F1  generations, BCD, low byte first
pattern ds 1                    ; $F4
inPrev  ds 1                    ; $F5  held last frame: 7 fire, 1 select, 0 reset
rpt     ds 1                    ; $F6  stick repeat countdown
sndVol  ds 1                    ; $F7
pop     ds 1                    ; $F8  cells counted this generation, mod 256
rng     ds 1                    ; $F9  8-bit LFSR, never 0
flags   ds 1                    ; $FA  bit 7: what a held fire paints
ramEnd                          ; $FB, and $FC-$FF for the stack

tA      = t1                    ; the engine's row-sum temporaries
tX      = tq

; Overlays on the scratch bytes, used only between engine units.
T48Ptr  = hB                    ; 12 bytes: $DC-$E7
T48Line = tpr
T48Tmp  = t1
lineCnt = tpr                   ; the kernel's line counter, after Text48
pfCol   = tq                    ; the cells' colour this frame
ptr     = hB                    ; LoadPattern's pointer

        IF ramEnd > $FC
            ECHO "RAM overflows into the stack reserve"
            ERR
        ENDIF

; WORK ticks: engine units while the timer allows and something runs.
        MAC WORK
.w      lda state
        beq .done
        lda INTIM
        cmp #{1}
        bcc .done
        jsr GenUnit
        jmp .w
.done
        ENDM

; ---------------------------------------------------------------------
        SEG code
        ORG $F000

; The grid kernel and Text48 come first, so their loops sit inside page $F0.
        include "kernel.inc"
        include "text48.inc"

Reset
        COLD_START
        lda #1
        sta rng
        sta CTRLPF              ; the playfield reflected, never changed
        lda #16
        sta cursX
        lda #9
        sta cursY
        lda #0                  ; pattern 0
        IFCONST TESTCARD
        lda #NPATTERNS          ; the test card sits after the patterns
        ENDIF
        sta pattern
        jsr LoadPattern

MainLoop
        FRAME_START             ; lines 0-2, then the picture-off timer
        inc frame
        jsr Logic

        ; the cursor shows in edit mode, 24 frames in 32
        ldx #$FF
        lda state
        bne .hide
        lda frame
        and #$18
        cmp #$18
        beq .hide
        lda cursY
        asl
        asl
        tax
.hide   stx curRow

        ; missile 0 to the cursor's column
        lda cursX
        asl
        asl
        adc #16+1               ; C is clear: cursX < 64
        ldx #2
        jsr PosObject
        sta WSYNC
        sta HMOVE

        WORK VB_TICKS

        ; the status strip: six digits of the generation count
        lda gen+2
        ldx #0
        jsr T48Bcd
        lda gen+1
        ldx #4
        jsr T48Bcd
        lda gen
        ldx #8
        jsr T48Bcd
        jsr T48Prep
        lda SWCHB               ; colour or black and white
        and #$08
        beq .bw
        lda #CELL_COL
        .byte $2C               ; bit abs: skips the next lda
.bw     lda #CELL_BW
        sta pfCol
        sta HMCLR               ; long after the HMOVE

        VBLANK_END              ; line 52
        TEXT48_STRIP STRIP_COL  ; lines 52-63
        jsr Grid                ; lines 64-228, returns early in 229
        OVERSCAN_START          ; line 229

        lda sndVol
        sta AUDV0
        beq .quiet
        sec
        sbc #2
        bcs .vol
        lda #0
.vol    sta sndVol
.quiet
        WORK UNIT_TICKS

        OVERSCAN_END
        jmp MainLoop

; ---------------------------------------------------------------------
; Logic: the controls, once a frame, in the picture-off time before the
; engine. Uses the scratch bytes.
        SUBROUTINE
Logic
        lda rng                 ; the LFSR steps every frame
        lsr
        bcc .r
        eor #$B8
.r      sta rng

        lda INPT4               ; held this frame: 7 fire, 1 select, 0 reset
        and #$80
        eor #$80
        sta s0
        lda SWCHB
        and #$03
        eor #$03
        ora s0
        tay
        eor inPrev
        sty inPrev
        and inPrev
        sta tr                  ; pressed this frame

        and #$02                ; SELECT: the next pattern, in any state
        beq .noSel
        ldx pattern
        inx
        cpx #NPATTERNS
        bcc .p
        ldx #0
.p      stx pattern
        jmp LoadPattern

.noSel  lda state
        beq .edit
        lda tr                  ; running: fire or RESET pauses
        and #$81
        beq .rts
        lda rowoff
        bmi .toEdit             ; between generations: stop now
        lda #ST_RUNONE          ; otherwise finish this one first
        .byte $2C
.toEdit lda #ST_EDIT
        sta state
.rts    rts

.edit   lsr tr                  ; RESET runs. C = RESET, tr bit 6 = fire
        bcc .noRun
        lda #ST_RUN
        bit SWCHB
        bpl .go
        lda #ST_RUNONE          ; right difficulty at A: one generation
.go     sta state
        rts

.noRun  bit tr                  ; fire pressed: flip the cell
        bvc .noFire
        jsr CellAddr
        eor grid,x
        sta grid,x
        and CellMask,y          ; what the cell is now is what fire paints
        beq .clear
        lda #$80
.clear  sta flags
        lda #31
        sta AUDF0
        lda #12
        sta AUDC0
        lda #6
        sta sndVol

.noFire lda SWCHA               ; the stick, with repeat
        and #$F0
        cmp #$F0
        bne .held
        lda #0
        sta rpt
        rts
.held   sta s0
        lda rpt
        bne .wait
        lda #FIRST_DELAY
        sta rpt
        bne .move
.wait   dec rpt
        bne .rts2
        lda #REPEAT_DELAY
        sta rpt
.move   lda s0                  ; 0 = pushed: 7 right, 6 left, 5 down, 4 up
        asl
        bcs .noR
        inc cursX
.noR    asl
        bcs .noL
        dec cursX
.noL    asl
        bcs .noD
        inc cursY
.noD    asl
        bcs .noU
        dec cursY
.noU    lda cursX
        and #31
        sta cursX
        lda cursY
        bpl .y1
        lda #ROWS-1
.y1     cmp #ROWS
        bcc .y2
        lda #0
.y2     sta cursY
        lda inPrev              ; fire held: paint the new cell
        bpl .rts2
        jsr CellAddr
        bit flags
        bmi .set
        eor #$FF
        and grid,x
        .byte $2C
.set    ora grid,x
        sta grid,x
.rts2   rts

; CellAddr: X = the cursor cell's grid offset, A = its mask, Y = cursX.
        SUBROUTINE
CellAddr
        lda cursY
        asl
        asl
        sta s0
        lda cursX
        lsr
        lsr
        lsr
        ora s0
        tax
        ldy cursX
        lda CellMask,y
        rts

; LoadPattern: clear the grid and load pattern number `pattern`. Stops
; any generation and goes to edit mode with the count at 0.
        SUBROUTINE
LoadPattern
        lda #ST_EDIT
        sta state
        lda #$FF
        sta rowoff
        ldx #GRIDSZ-1
        lda #0
        sta gen
        sta gen+1
        sta gen+2
.clr    sta grid,x
        dex
        bpl .clr
        ldx pattern
        lda PatLo,x
        sta ptr
        lda PatHi,x
        sta ptr+1
        ldy #0
        lda (ptr),y
        cmp #$FE
        beq .soup
.next   lda (ptr),y
        cmp #$FF
        beq .done
        tax
        iny
        lda (ptr),y
        iny
        sta grid,x
        bne .next               ; a pattern byte is never 0
.done   rts
.soup   ldx #GRIDSZ-1           ; each byte from the LFSR through a page of code
.s      lda rng
        lsr
        bcc .t
        eor #$B8
.t      sta rng
        tay
        lda SoupSource,y
        eor rng
        sta grid,x
        dex
        bpl .s
        rts

; ---------------------------------------------------------------------
        include "pos.inc"

; one note per population, mod 8: A3 C4 D4 E4 A4 C5 D5 E5 on AUDC 12
Notes   .byte 23,19,17,15,11,9,8,7

        include "patterns.inc"

        ALIGN 256
SoupSource                      ; any page of code will do
        include "engine.inc"

        ALIGN 256
PopCnt
I       SET 0
        REPEAT 256
        .byte (I&1)+((I>>1)&1)+((I>>2)&1)+((I>>3)&1)+((I>>4)&1)+((I>>5)&1)+((I>>6)&1)+((I>>7)&1)
I       SET I+1
        REPEND

        include "font.inc"

CodeEnd
        ECHO "bytes free:", [$FFFA - CodeEnd]d

        ORG $FFFA
        .word Reset
        .word Reset
        .word Reset
