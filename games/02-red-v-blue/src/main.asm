; B3/S23 Red v Blue: two players, Immigration, on a plain 4K cartridge.
; 4,096 bytes of ROM, the console's own 128 bytes of RAM, no extra chip.
; SPEC.md describes what it does. Documented opcodes only.

        processor 6502
        include "vcs.h"

; The frame. Lines 0-2 VSYNC, 3-51 picture off, 52-226 picture on,
; 227-261 picture off.
VBLANK_TIM      = 57            ; expires in line 51
OVERSCAN_TIM    = 40            ; expires in line 261
        include "frame.inc"

UNIT_TICKS      = 27            ; a unit starts only with 26 whole ticks left: 1,664 cycles
VB_TICKS        = UNIT_TICKS+5  ; and 320 more at the top for the status digits

ROWS            = 20
W               = 2
PLANE           = ROWS*W        ; 40 bytes a colour
BLUEOFF         = PLANE+W       ; blue, as an offset from red

ST_SETUP        = 0             ; both players place their cells
ST_RUN          = 1
ST_OVER         = 2

START_CELLS     = $10           ; BCD: each player places up to 10
START_DROPS     = 3
MAX_DROPS       = 9
GAME_GENS       = 240
FIRST_DELAY     = 16
REPEAT_DELAY    = 4
NOTE_VOL        = 10

RED_COL         = $46
BLUE_COL        = $86
RED_CURSOR      = $4E
BLUE_CURSOR     = $8E
RED_WIN         = $42
BLUE_WIN        = $82
DRAW_COL        = $06
BAR_COL         = $0C
STRIP_COL       = $0C

; ---------------------------------------------------------------------
; RAM. Blue must sit BLUEOFF bytes after red, and each colour's ghost row
; straight after its plane: the engine reads "row 20" as the ghost.
        SEG.U ram
        ORG $80
red     ds PLANE                ; $80
redg    ds W                    ; $A8
blue    ds PLANE                ; $AA
blueg   ds W                    ; $D2
penR    ds W                    ; $D4  the row waiting to be written
penB    ds W                    ; $D6
scratch                         ;      free between engine units:
curR    ds W                    ; $D8
curB    ds W                    ; $DA
e       ds 1                    ; $DC
f       ds 1
p       ds 1
q       ds 1
t0      ds 1                    ; $E0
t1      ds 1
tA      ds 1
tB      ds 1
tX      ds 1                    ; $E4
tU      ds 1                    ; $E5
tO      ds 1                    ; $E6
rowoff  ds 1                    ; $E7  next row, 40 and 41 the counts, $FF between
frame   ds 1                    ; $E8
state   ds 1                    ; $E9
cx      ds 2                    ; $EA  cursor columns, 0-15: red, blue
cy      ds 2                    ; $EC  cursor rows, 0-19
curRow  ds 2                    ; $EE  cy*2 when the cursor shows, else $FF
drops   ds 2                    ; $F0
gen     ds 1                    ; $F2  generations, 0 to 240
popH    ds 2                    ; $F3  cells, BCD hundreds: red, blue
popL    ds 2                    ; $F5  BCD tens and units
inPrev  ds 1                    ; $F7  held: 7 red fire, 6 blue fire, 1 select, 0 reset
rpt     ds 2                    ; $F8  stick repeat countdowns
sndVol  ds 1                    ; $FA
flags   ds 1                    ; $FB  bit 0 red, bit 1 blue: a drop asked for
ramEnd                          ; $FC-$FF: the stack

; Overlays on the scratch bytes, used only between engine units.
T48Ptr  = curR                  ; 12 bytes: $D8-$E3
T48Line = tX
T48Tmp  = tU
lineCnt = tX                    ; the kernel's line-pair counter, after Text48
bgCol   = tO                    ; the background below the strip, set in line 64

        IF ramEnd > $FC
            ECHO "RAM overflows into the stack reserve"
            ERR
        ENDIF

; WORK ticks: engine units while the timer allows and the game runs.
        MAC WORK
.w      lda state
        cmp #ST_RUN
        bne .done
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

        include "kernel.inc"

Reset
        COLD_START
        lda #1
        sta CTRLPF              ; the playfield reflected, never changed
        jsr NewGame
        IFCONST TESTCARD
        ldx #PLANE-1            ; the test card instead of an empty board
.tc     lda TestRed,x
        sta red,x
        lda TestBlue,x
        sta blue,x
        dex
        bpl .tc
        ENDIF

MainLoop
        FRAME_START
        inc frame
        jsr Logic

        ldx #1                  ; where each cursor shows
.cr     ldy #$FF
        lda state
        cmp #ST_RUN
        beq .run
        bcs .put                ; over: no cursors
        lda frame               ; setting up: blink, 24 frames in 32
        and #$18
        cmp #$18
        beq .put
        bne .show
.run    lda drops,x             ; running: only with drops left
        beq .put
.show   lda cy,x
        asl
        tay
.put    sty curRow,x
        dex
        bpl .cr

        lda cx                  ; missile 0 to red's cursor
        asl
        asl
        adc #48+1               ; C is clear
        ldx #2
        jsr PosObject
        lda cx+1                ; missile 1 to blue's
        asl
        asl
        adc #48+1
        ldx #3
        jsr PosObject
        sta WSYNC
        sta HMOVE

        WORK VB_TICKS

        lda popH                ; the strip: red's cells, then blue's
        sta T48Ptr
        lda popL
        ldx #2
        jsr T48Bcd
        lda popH+1
        sta T48Ptr+6
        lda popL+1
        ldx #8
        jsr T48Bcd
        jsr T48Prep

        lda #BAR_COL            ; Text48 leaves COLUPF alone
        sta COLUPF
        lda #0                  ; the background: black through the strip,
        sta COLUBK              ; then the winner's colour at the end
        ldx state
        cpx #ST_OVER
        bne .bg
        lda popH
        cmp popH+1
        bne .cmp
        lda popL
        cmp popL+1
        beq .draw
.cmp    lda #RED_WIN
        bcs .bg
        lda #BLUE_WIN
        .byte $2C
.draw   lda #DRAW_COL
.bg     sta bgCol
        sta HMCLR               ; long after the HMOVE

        VBLANK_END              ; line 52
        TEXT48_STRIP STRIP_COL  ; lines 52-63
        jsr Board               ; lines 64-226, returns early in 227
        OVERSCAN_START          ; line 227

        lda sndVol
        sta AUDV0
        sta AUDV1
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
; NewGame: an empty board and both players setting up.
        SUBROUTINE
NewGame
        ldx #BLUEOFF+PLANE+W-1  ; both planes and their ghosts
        lda #0
.c      sta red,x
        dex
        bpl .c
        sta state               ; ST_SETUP
        sta gen
        sta popH
        sta popH+1
        sta popL
        sta popL+1
        sta drops
        sta drops+1
        sta flags
        lda #$FF
        sta rowoff
        lda #3
        sta cx
        lda #12
        sta cx+1
        lda #10
        sta cy
        sta cy+1
        rts

; Logic: the switches and both players, once a frame, before the engine.
; Uses e and f. The player loop is inline, so that CellAt is only the
; second call deep.
        SUBROUTINE
Logic
        lda INPT4               ; held this frame
        and #$80
        eor #$80
        sta e
        lda INPT5
        and #$80
        eor #$80
        lsr
        ora e
        sta e
        lda SWCHB
        and #$03
        eor #$03
        ora e
        tay
        eor inPrev
        sty inPrev
        and inPrev
        sta f                   ; pressed this frame

        and #$02                ; SELECT: start again, from any state
        bne NewGame
        lda state
        cmp #ST_OVER
        bne .notOver
        lsr f                   ; over: RESET starts again
        bcs NewGame
        rts
.notOver
        cmp #ST_SETUP
        bne .players
        lda f                   ; setting up: RESET runs
        lsr
        bcc .players
        lda #ST_RUN
        sta state
        lda #START_DROPS
        sta drops
        sta drops+1
        rts

.players
        ldx #1
.player lda SWCHA               ; this player's stick in the high nibble
        cpx #0
        beq .s0
        asl
        asl
        asl
        asl
.s0     and #$F0
        cmp #$F0
        bne .held
        lda #0
        sta rpt,x
        beq .fire
.held   sta e
        lda rpt,x
        bne .wait
        lda #FIRST_DELAY
        sta rpt,x
        bne .move
.wait   dec rpt,x
        bne .fire
        lda #REPEAT_DELAY
        sta rpt,x
.move   lda e                   ; 0 = pushed: 7 right, 6 left, 5 down, 4 up
        asl
        bcs .nr
        inc cx,x
.nr     asl
        bcs .nl
        dec cx,x
.nl     asl
        bcs .nd
        inc cy,x
.nd     asl
        bcs .nu
        dec cy,x
.nu     lda cy,x
        bpl .y1
        lda #ROWS-1
.y1     cmp #ROWS
        bcc .y2
        lda #0
.y2     sta cy,x
        lda cx,x
        ldy state
        bne .wide
        and #7                  ; setting up: your own half only
        ora HalfBase,x
        .byte $2C
.wide   and #15                 ; running: the whole board
        sta cx,x

.fire   lda f
        and FireBit,x
        beq .next
        lda state
        beq .place
        lda drops,x             ; running: a drop, at the end of this generation
        beq .next
        lda flags
        ora DropBit,x
        sta flags
        bne .next
.place  jsr CellAt              ; Y = offset, e = mask
        sty p
        tya
        clc
        adc PlaneOther,x
        tay
        lda red,y
        and e
        bne .next               ; the other colour is there
        lda p
        clc
        adc PlaneOwn,x
        tay
        lda red,y
        and e
        bne .remove
        lda popL,x              ; place one, up to 10
        cmp #START_CELLS
        bcs .next
        lda red,y
        ora e
        sta red,y
        sed
        lda popL,x
        clc
        adc #1
        bcc .count              ; always: popL is under $10 here
.remove lda e
        eor #$FF
        and red,y
        sta red,y
        sed
        lda popL,x
        sec
        sbc #1
.count  sta popL,x
        cld
        lda #31                 ; a click
        sta AUDF0
        lda #12
        sta AUDC0
        lda #6
        sta sndVol
.next   dex
        bmi .done
        jmp .player
.done   rts

; CellAt: X = player. Y = the cursor cell's offset in a plane, e and A =
; its mask.
        SUBROUTINE
CellAt
        lda cx,x
        tay
        lda Mask16,y
        sta e
        lda cy,x
        asl
        cpy #8                  ; C = the right half: one byte on
        adc #0
        tay
        lda e
        rts

; ---------------------------------------------------------------------
        include "pos.inc"
        include "text48.inc"

HalfBase   .byte 0, 8
FireBit    .byte $80, $40
DropBit    .byte 1, 2
PlaneOwn   .byte 0, BLUEOFF
PlaneOther .byte BLUEOFF, 0
; one note per population, mod 8: A3 C4 D4 E4 A4 C5 D5 E5 on AUDC 12
Notes      .byte 23,19,17,15,11,9,8,7

        include "tables.inc"

        ALIGN 256
PopCnt
I       SET 0
        REPEAT 256
        .byte (I&1)+((I>>1)&1)+((I>>2)&1)+((I>>3)&1)+((I>>4)&1)+((I>>5)&1)+((I>>6)&1)+((I>>7)&1)
I       SET I+1
        REPEND

        include "font.inc"
        include "engine.inc"

CodeEnd
        ECHO "bytes free:", [$FFFA - CodeEnd]d

        ORG $FFFA
        .word Reset
        .word Reset
        .word Reset
