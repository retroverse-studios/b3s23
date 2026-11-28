; B3/S23: Conway's Game of Life for the Atari 2600, on a Superchip.
; 8K of ROM in two banks (F8), the console's 128 bytes of RAM and the
; Superchip's 128. SPEC.md describes what it does. Documented opcodes only.
;
; Bank 0 is the frame, the kernel, the controls, the title and the
; patterns. Bank 1 is the engine. Either may be mapped at power-on.

        processor 6502
        include "vcs.h"

; The frame. Lines 0-2 VSYNC, 3-51 picture off, 52-218 picture on,
; 219-261 picture off.
VBLANK_TIM      = 57            ; expires in line 51
OVERSCAN_TIM    = 50            ; expires in line 261
        include "frame.inc"

UNIT_TICKS      = 22            ; a unit starts only with 21 whole ticks left: 1,344 cycles
VB_TICKS        = UNIT_TICKS+6  ; and 384 more at the top for the strip

ROWS            = 38
W               = 5
SCROWS          = 25            ; rows 0-24 are in the Superchip
ROW0            = 5*(SCROWS-1)+3 ; row 0's offset there
ROWZ0           = 5*(ROWS-SCROWS-1) ; row 25's offset in zgrid
COLS            = 40

; Odd states run the engine.
ST_TITLE        = 0             ; the logo, waiting
ST_ATTRACT      = 1             ; the logo, alive
ST_EDIT         = 2
ST_RUN          = 3
ST_LOAD1        = 4             ; a pattern asked for: clear in overscan
ST_RUNONE       = 5             ; finish this generation, then edit
ST_LOAD2        = 6             ; then fill at the top of the next frame

F_PAINT         = $80           ; flags: what a held fire paints
F_TITLE         = $40           ; flags: the load under way is the title's

FIRST_DELAY     = 16
REPEAT_DELAY    = 3
NOTE_VOL        = 10
ATTRACT_AFTER   = 2             ; times the frame counter wraps, about 8 seconds
ATTRACT_GENS    = $03           ; hundreds of generations before the logo comes back

CURSOR_COL      = $46
CELL_COL        = $CA
CELL_BW         = $0E
STRIP_COL       = $0C

BANK0           = $FFF8         ; touching these maps a bank
BANK1           = $FFF9

; The Superchip: written at scW, read back at scR.
scW             = $F000
scR             = $F080
GEN             = 0             ; generations, BCD, low byte first: 3 bytes
                                ; rows 0-24 follow, from offset 3

; ---------------------------------------------------------------------
        SEG.U ram
        ORG $80
ghost   ds W                    ; $80  "row 38": old row 0, or empty for walls
zgrid   ds (ROWS-SCROWS)*W      ; $85  rows 25-37, the last row first
hA      ds 2*W                  ; $C6  sums of the row above
hC      ds 2*W                  ; $D0  sums of this row
scratch                         ;      free between engine units:
hB      ds 2*W                  ; $DA  sums of the row below
s0      ds 1                    ; $E4
tr      ds 1
ts      ds 1
tp      ds 1
tpr     ds 1                    ; $E8
t1      ds 1
tq      ds 1                    ; $EA
row     ds 1                    ; $EB  the next row, or $FF between generations
state   ds 1                    ; $EC
frame   ds 1                    ; $ED
cursX   ds 1                    ; $EE  0-39
cursY   ds 1                    ; $EF  0-37
curRowS ds 1                    ; $F0  the cursor's row offset if it is in the
curRowZ ds 1                    ; $F1  Superchip, or in zgrid; else $FF
pattern ds 1                    ; $F2
inPrev  ds 1                    ; $F3  held last frame: 7 fire, 1 select, 0 reset
rpt     ds 1                    ; $F4  stick repeat; on the title, the idle count
sndVol  ds 1                    ; $F5
pop     ds 1                    ; $F6  cells counted this generation, mod 256
rng     ds 1                    ; $F7  8-bit LFSR, never 0
flags   ds 1                    ; $F8
game    ds 1                    ; $F9  the title's choice
ramEnd                          ; $FA-$FF: the stack, three calls deep

tA      = t1                    ; the engine's row-sum temporaries
tX      = tq

; Overlays on the scratch bytes, used only between engine units.
T48Ptr  = hB                    ; 12 bytes: $DA-$E5
T48Line = ts
T48Tmp  = tp
pfCol   = tpr                   ; the cells' colour this frame
ptr     = hB                    ; the pattern loader's pointer

        IF ramEnd > $FA
            ECHO "RAM overflows into the stack reserve"
            ERR
        ENDIF

; =====================================================================
; Bank 0
; =====================================================================
        SEG bank0
        ORG $1000
        RORG $F000
        ds 256, 0               ; the Superchip's window. Zeros in every bank
                                ; are how emulators recognise the cartridge

        include "kernel.inc"
        ; a branch that crosses a page costs a cycle the kernel does not have
        IF ((GridSBr+2) / 256) != (GridSDone / 256)
            ECHO "the kernel's first exit crosses a page"
            ERR
        ENDIF
        IF ((GridZBr+2) / 256) != (GridBottom / 256)
            ECHO "the kernel's second exit crosses a page"
            ERR
        ENDIF

Reset
        COLD_START
        lda #1
        sta rng
        sta CTRLPF              ; the playfield reflected, never changed
        lda #20
        sta cursX
        lda #19
        sta cursY
        IFCONST TESTCARD
        lda #NPATTERNS          ; the test card sits after the patterns
        sta pattern
        ELSE
        lda #F_TITLE            ; pattern 0, the logo
        sta flags
        ENDIF
        jsr LoadClear           ; the Superchip powers up with noise

MainLoop
        FRAME_START             ; lines 0-2, then the picture-off timer
        inc frame
        jsr Logic

        ldx #$FF                ; where the cursor shows: in edit mode,
        ldy #$FF                ; 24 frames in 32
        lda state
        cmp #ST_EDIT
        bne .hide
        lda frame
        and #$18
        cmp #$18
        beq .hide
        ldy cursY
        lda RowOff,y
        cpy #SCROWS
        ldy #$FF
        bcs .inZ
        tax
        bcc .hide
.inZ    tay
.hide   stx curRowS
        sty curRowZ

        lda cursX               ; missile 0 to the cursor's column
        asl
        asl
        adc #1                  ; C is clear: cursX < 64
        ldx #2
        jsr PosObject
        sta WSYNC
        sta HMOVE

        jsr WorkTop             ; engine units, in bank 1

        lda state               ; the strip: the game's name on the title,
        cmp #ST_EDIT            ; the generation count in the game
        bcs .count
        ldx #10
        ldy #5
.word   lda GameWord,y
        sta T48Ptr,x
        dey
        dex
        dex
        bpl .word
        lda frame               ; and the logo changes hue as it waits
        and #$F0
        ora #$0A
        bne .col                ; always
.count  lda scR+GEN+2
        ldx #0
        jsr T48Bcd
        lda scR+GEN+1
        ldx #4
        jsr T48Bcd
        lda scR+GEN
        ldx #8
        jsr T48Bcd
        lda SWCHB               ; colour or black and white
        and #$08
        beq .bw
        lda #CELL_COL
        .byte $2C               ; bit abs: skips the next lda
.bw     lda #CELL_BW
.col    sta pfCol
        jsr T48Prep
        sta HMCLR               ; long after the HMOVE

        VBLANK_END              ; line 52
        TEXT48_STRIP STRIP_COL  ; lines 52-63
        jsr Grid                ; lines 64-218, returns early in 219
        OVERSCAN_START          ; line 219

        lda sndVol
        sta AUDV0
        beq .quiet
        sec
        sbc #2
        bcs .vol
        lda #0
.vol    sta sndVol
.quiet
        lda state
        cmp #ST_LOAD1
        bne .work
        jsr LoadClear
.work   jsr WorkBot             ; engine units, in bank 1

        OVERSCAN_END
        jmp MainLoop

; ---------------------------------------------------------------------
; Logic: the controls, once a frame, before the engine. Uses the scratch.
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

        ldx state
        cpx #ST_LOAD2
        bne .notFill
        jmp LoadFill
.notFill
        cpx #ST_LOAD1
        beq .rts
        cpx #ST_EDIT
        bcs .game

        ; ---- the title, waiting or alive
        lda tr
        beq .idle
        cpx #ST_ATTRACT
        beq ToTitle             ; anything stops the show
        and #$81                ; fire or RESET starts the game
        beq .rts
        lda #0
        sta flags
        lda #1                  ; with the first pattern
        bne LoadIt
.idle   cpx #ST_ATTRACT
        beq .show
        lda frame
        bne .rts
        inc rpt
        lda rpt
        cmp #ATTRACT_AFTER
        bcc .rts
        lda #ST_ATTRACT         ; let the logo live
        sta state
.rts    rts
.show   lda scR+GEN+1
        cmp #ATTRACT_GENS
        bcc .rts
ToTitle lda #F_TITLE
        sta flags
        lda #0
        sta rpt
LoadIt  sta pattern             ; A = the pattern to load
        lda #ST_LOAD1
        sta state
        rts

        ; ---- the game
.game   lda tr
        and #$02                ; SELECT: the next pattern, then the title
        beq .noSel
        lda #0
        sta flags
        ldy pattern
        iny
        cpy #NPATTERNS
        bcs ToTitle
        tya
        bne LoadIt              ; always: pattern 0 is the title's
.noSel  cpx #ST_EDIT
        beq .edit
        lda tr                  ; running: fire or RESET pauses
        and #$81
        beq .rts
        lda row
        bmi .toEdit             ; between generations: stop now
        lda #ST_RUNONE          ; otherwise finish this one first
        .byte $2C
.toEdit lda #ST_EDIT
        sta state
        rts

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
        bcs .flipZ
        lda scR,x
        eor tp
        sta scW,x
        bcc .flipped
.flipZ  lda zgrid,x
        eor tp
        sta zgrid,x
.flipped
        and tp                  ; what the cell is now is what fire paints
        beq .clear
        lda #F_PAINT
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
        bpl .x1
        lda #COLS-1
.x1     cmp #COLS
        bcc .x2
        lda #0
.x2     sta cursX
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
        bcs .paintZ
        lda scR,x
        ora tp
        bit flags
        bmi .setS
        eor tp
.setS   sta scW,x
.rts2   rts
.paintZ lda zgrid,x
        ora tp
        bit flags
        bmi .setZ
        eor tp
.setZ   sta zgrid,x
        rts

; CellAddr: the cursor's cell. X = its byte's offset, tp = its mask.
; C clear: in the Superchip. C set: in zgrid.
        SUBROUTINE
CellAddr
        ldx cursX
        lda ColMask,x
        sta tp
        ldy cursY
        lda RowOff,y
        clc
        adc ColByte,x
        tax
        cpy #SCROWS
        rts

; ---------------------------------------------------------------------
; Loading a pattern takes two steps, because one would not fit beside a
; frame's other work. LoadClear runs in overscan: it empties the grid, or
; for soup fills the Superchip's rows. LoadFill runs at the top of the
; next frame, in place of the controls: it writes the pattern's rows, or
; for soup fills the rest.
        SUBROUTINE
LoadClear
        lda #$FF
        sta row
        jsr PatPtr
        beq .soup
        ldx #127
        lda #0
.c      sta scW,x               ; the generation count too
        dex
        bpl .c
        ldx #(ROWS-SCROWS)*W-1
.z      sta zgrid,x
        dex
        bpl .z
        bmi .done
.soup   lda #0
        sta scW+GEN
        sta scW+GEN+1
        sta scW+GEN+2
        ldx #127
.s      lda rng
        lsr
        bcc .t
        eor #$B8
.t      sta rng
        sta scW,x
        dex
        cpx #3
        bcs .s
.done   lda #ST_LOAD2
        sta state
        rts

; PatPtr: ptr = the pattern's table. Z set if it is soup. Y = 0.
        SUBROUTINE
PatPtr
        ldx pattern
        lda PatLo,x
        sta ptr
        lda PatHi,x
        sta ptr+1
        ldy #0
        lda (ptr),y
        cmp #$FE
        rts

        SUBROUTINE
LoadFill
        jsr PatPtr
        bne .next
        ldx #(ROWS-SCROWS)*W-1  ; soup: the rows in the console's RAM
.s      lda rng
        lsr
        bcc .t
        eor #$B8
.t      sta rng
        sta zgrid,x
        dex
        bpl .s
        bmi .fin
.next   lda (ptr),y             ; a row number, then its 5 bytes
        bmi .fin
        tax
        iny
        lda RowOff,x
        cpx #SCROWS
        tax
        lda #W
        sta t1
        bcs .zrow
.srow   lda (ptr),y
        sta scW,x
        iny
        inx
        dec t1
        bne .srow
        beq .next
.zrow   lda (ptr),y
        sta zgrid,x
        iny
        inx
        dec t1
        bne .zrow
        beq .next
.fin    lda #ST_EDIT
        bit flags
        bvc .st
        lda #ST_TITLE
.st     sta state
        rts

; ---------------------------------------------------------------------
        include "pos.inc"

; the title's strip: blank, L, I, F, E, blank
GameWord .byte GLYPH_BLANK, GLYPH_L, GLYPH_I, GLYPH_F, GLYPH_E, GLYPH_BLANK

        include "tables0.inc"

        ALIGN 256
        include "text48.inc"    ; first in its page, so its loops do not cross
        include "font.inc"
GLYPH_L         = 12
GLYPH_I         = 13
GLYPH_F         = 14
GLYPH_E         = 15
        .byte $FC,$C0,$C0,$C0,$C0   ; L   #.. #.. #.. #.. ###  (top to bottom)
        .byte $FC,$30,$30,$30,$FC   ; I   ### .#. .#. .#. ###
        .byte $C0,$C0,$FC,$C0,$FC   ; F   ### #.. ### #.. #..
        .byte $FC,$C0,$FC,$C0,$FC   ; E   ### #.. ### #.. ###
FontEnd2
        SAME_PAGE Font, FontEnd2-1

CodeEnd0
        ECHO "bank 0 bytes free:", [$FFD0 - CodeEnd0]d

; The stubs, at the same addresses in both banks. A bank switch takes
; effect at once, so the instruction after it comes from the other bank.
        ORG $1FD0
        RORG $FFD0
WorkTop sta BANK1               ; $FFD0  -> bank 1, which jumps to its loop
        nop
        nop
        nop
WorkBot sta BANK1               ; $FFD6
        nop
        nop
        nop
        nop                     ; $FFDC  bank 1 comes back here...
        nop
        nop
        rts                     ; $FFDF  ...to this
Start   sta BANK0               ; $FFE0  power-on, from either bank
        jmp Reset

        ORG $1FFA
        RORG $FFFA
        .word Start
        .word Start
        .word Start

; =====================================================================
; Bank 1
; =====================================================================
        SEG bank1
        ORG $2000
        RORG $F000
        ds 256, 0               ; the Superchip's window

        include "engine.inc"

; Engine units while the timer allows and the state is odd.
        SUBROUTINE
WorkTopLoop
        lda state
        lsr
        bcc .ret
        lda INTIM
        cmp #VB_TICKS
        bcc .ret
        jsr GenUnit
        jmp WorkTopLoop
WorkBotLoop
        lda state
        lsr
        bcc .ret
        lda INTIM
        cmp #UNIT_TICKS
        bcc .ret
        jsr GenUnit
        jmp WorkBotLoop
.ret    jmp WorkRet

        include "tables1.inc"

        ALIGN 256
PopCnt
I       SET 0
        REPEAT 256
        .byte (I&1)+((I>>1)&1)+((I>>2)&1)+((I>>3)&1)+((I>>4)&1)+((I>>5)&1)+((I>>6)&1)+((I>>7)&1)
I       SET I+1
        REPEND

CodeEnd1
        ECHO "bank 1 bytes free:", [$FFD0 - CodeEnd1]d

        ORG $2FD0
        RORG $FFD0
        nop                     ; $FFD0
        nop
        nop
        jmp WorkTopLoop         ; $FFD3
        nop                     ; $FFD6
        nop
        nop
        jmp WorkBotLoop         ; $FFD9
WorkRet sta BANK0               ; $FFDC  -> bank 0, at its rts
        nop                     ; $FFDF
        sta BANK0               ; $FFE0  Start, in this bank
        nop
        nop
        nop

        ORG $2FFA
        RORG $FFFA
        .word Start
        .word Start
        .word Start
