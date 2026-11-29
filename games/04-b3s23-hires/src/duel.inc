; duel.inc: Red v Blue, in slices 5 and 6. Two players, two joysticks,
; Immigration on a 16 by 20 board. It is cartridge 2's game, with its
; board moved out of the console's RAM into RAM page 2.
;
;   slice 5   the frame, the kernel, the controls, the strip
;   slice 6   the engine

; =====================================================================
; Slice 5
; =====================================================================
        ORG $2800, $FF
        RORG $F000

        include "duelkernel.inc"

; DEnter: Restart jumps here, in overscan with the timer running, with
; the console's RAM and the TIA cleared.
        SUBROUTINE
DEnter
        lda PAGE0+2             ; the board's page
        lda #1
        sta CTRLPF              ; the playfield reflected, never changed
        lda #$C3                ; a button still held from before is not a press
        sta DinPrev
        jsr DNewGame
        IFCONST CARDD
        ldx #DPLANE-1           ; the test card instead of an empty board
.tc     lda DTestRed,x
        sta DredW,x
        lda DTestBlue,x
        sta DblueW,x
        dex
        bpl .tc
        ENDIF
        jmp DTail

DMain
        FRAME_START_T DVBLANK_TIM  ; lines 0-2, then the picture-off timer
        inc frame
        jsr DLogic

        ldx #1                  ; where each cursor shows
.cr     ldy #$FF
        lda Dstate
        cmp #DST_RUN
        beq .run
        bcs .put                ; over: no cursors
        lda frame               ; setting up: blink, 24 frames in 32
        and #$18
        cmp #$18
        beq .put
        bne .show
.run    lda Ddrops,x             ; running: only with drops left
        beq .put
.show   lda Dcy,x
        asl
        tay
.put    sty DcurRow,x
        dex
        bpl .cr

        lda Dcx                  ; missile 0 to red's cursor
        asl
        asl
        adc #48+1               ; C is clear
        ldx #2
        jsr DPosObject
        lda Dcx+1                ; missile 1 to blue's
        asl
        asl
        adc #48+1
        ldx #3
        jsr DPosObject
        sta WSYNC
        sta HMOVE

        ldx #6                  ; engine units, in slice 6
        ldy #DVB_TICKS
        jsr FarCall

        lda DpopH                ; the strip: red's cells, then blue's
        sta DT48Ptr
        lda DpopL
        ldx #2
        jsr DT48Bcd
        lda DpopH+1
        sta DT48Ptr+6
        lda DpopL+1
        ldx #8
        jsr DT48Bcd
        jsr DT48Prep

        lda #DBAR_COL            ; DText48 leaves COLUPF alone
        sta COLUPF
        lda #0                  ; the background: black through the strip,
        sta COLUBK              ; then the winner's colour at the end
        ldx Dstate
        cpx #DST_OVER
        bne .bg
        lda DpopH
        cmp DpopH+1
        bne .cmp
        lda DpopL
        cmp DpopL+1
        beq .draw
.cmp    lda #DRED_WIN
        bcs .bg
        lda #DBLUE_WIN
        .byte $2C
.draw   lda #DDRAW_COL
.bg     sta DbgCol
        sta HMCLR               ; long after the HMOVE

        VBLANK_END              ; line 52
        lda #DSTRIP_COL
        jsr DText48             ; lines 52-63
        jsr DBoard               ; lines 64-226, returns early in 227
        OVERSCAN_START_T DOVERSCAN_TIM  ; line 227

        lda DsndVol
        sta AUDV0
        sta AUDV1
        beq .quiet
        sec
        sbc #2
        bcs .vol
        lda #0
.vol    sta DsndVol
.quiet
        lda leave               ; SELECT on an empty board: the title
        beq .stay
        ldy #2
        jmp Restart
.stay   ldx #6
        ldy #DUNIT_TICKS
        jsr FarCall

DTail   OVERSCAN_END
        jmp DMain

; ---------------------------------------------------------------------
; DNewGame: an empty board and both players setting up.
        SUBROUTINE
DNewGame
        ldx #DBLUEOFF+DPLANE+DW-1  ; both planes and their ghosts
        lda #0
.c      sta DredW,x
        dex
        bpl .c
        sta Dstate               ; DST_SETUP
        sta Dgen
        sta Dgen+1
        sta Dacc
        sta Dacc+1
        sta Dbar
        sta DpopH
        sta DpopH+1
        sta DpopL
        sta DpopL+1
        sta Ddrops
        sta Ddrops+1
        sta Dflags
        lda #$FF
        sta Drowoff
        lda #3
        sta Dcx
        lda #12
        sta Dcx+1
        lda #10
        sta Dcy
        sta Dcy+1
        rts

; Logic: the switches and both players, once a frame, before the engine.
; Uses De and Df. The player loop is inline, so that DCellAt is only the
; second call deep.
        SUBROUTINE
DLogic
        lda INPT4               ; held this frame
        and #$80
        eor #$80
        sta De
        lda INPT5
        and #$80
        eor #$80
        lsr
        ora De
        sta De
        lda SWCHB
        and #$03
        eor #$03
        ora De
        tay
        eor DinPrev
        sty DinPrev
        and DinPrev
        sta Df                   ; pressed this frame

        and #$02                ; SELECT: a step back. From a game, to an empty
        beq .noSel              ; board. From an empty board, to the title
        lda Dstate
        ora DpopL
        ora DpopL+1
        bne DNewGame
        inc leave
        rts
.noSel
        lda Dstate
        cmp #DST_OVER
        bne .notOver
        lsr Df                   ; over: RESET starts again
        bcs DNewGame
        rts
.notOver
        cmp #DST_SETUP
        bne .players
        lda Df                   ; setting up: RESET runs
        lsr
        bcc .players
        lda #DST_RUN
        sta Dstate
        lda #DSTART_DROPS
        sta Ddrops
        sta Ddrops+1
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
        sta Drpt,x
        beq .fire
.held   sta De
        lda Drpt,x
        bne .wait
        lda #DFIRST_DELAY
        sta Drpt,x
        bne .move
.wait   dec Drpt,x
        bne .fire
        lda #DREPEAT_DELAY
        sta Drpt,x
.move   lda De                   ; 0 = pushed: 7 right, 6 left, 5 down, 4 up
        asl
        bcs .nr
        inc Dcx,x
.nr     asl
        bcs .nl
        dec Dcx,x
.nl     asl
        bcs .nd
        inc Dcy,x
.nd     asl
        bcs .nu
        dec Dcy,x
.nu     lda Dcy,x
        bpl .y1
        lda #DROWS-1
.y1     cmp #DROWS
        bcc .y2
        lda #0
.y2     sta Dcy,x
        lda Dcx,x
        ldy Dstate
        bne .wide
        and #7                  ; setting up: your own half only
        ora DHalfBase,x
        .byte $2C
.wide   and #15                 ; running: the whole board
        sta Dcx,x

.fire   lda Df
        and DFireBit,x
        beq .next
        lda Dstate
        beq .place
        lda Ddrops,x             ; running: a drop, at the end of this generation
        beq .next
        lda Dflags
        ora DDropBit,x
        sta Dflags
        bne .next
.place  jsr DCellAt              ; Y = offset, De = mask
        sty Dp
        tya
        clc
        adc DPlaneOther,x
        tay
        lda Dred,y
        and De
        bne .next               ; the other colour is there
        lda Dp
        clc
        adc DPlaneOwn,x
        tay
        lda Dred,y
        and De
        bne .remove
        lda DpopL,x              ; place one, up to 10
        cmp #DSTART_CELLS
        bcs .next
        lda Dred,y
        ora De
        sta DredW,y
        sed
        lda DpopL,x
        clc
        adc #1
        bcc .count              ; always: DpopL is under $10 here
.remove lda De
        eor #$FF
        and Dred,y
        sta DredW,y
        sed
        lda DpopL,x
        sec
        sbc #1
.count  sta DpopL,x
        cld
        lda #31                 ; a click
        sta AUDF0
        lda #12
        sta AUDC0
        lda #6
        sta DsndVol
.next   dex
        bmi .done
        jmp .player
.done   rts

; DCellAt: X = player. Y = the cursor cell's offset in a plane, De and A =
; its mask.
        SUBROUTINE
DCellAt
        lda Dcx,x
        tay
        lda DMask16,y
        sta De
        lda Dcy,x
        asl
        cpy #8                  ; C = the right half: one byte on
        adc #0
        tay
        lda De
        rts

; ---------------------------------------------------------------------
DHalfBase   .byte 0, 8
DFireBit    .byte $80, $40
DDropBit    .byte 1, 2
DPlaneOwn   .byte 0, DBLUEOFF
DPlaneOther .byte DBLUEOFF, 0

        include "dueltab.inc"

        ALIGN 256
        include "duelstrip.inc" ; first in its page, so its loops and the font cross no page

Slice5End
        ECHO "slice 5 bytes free:", [$F7FD - Slice5End]d
        ORG $2FFD, $FF
        RORG $F7FD
        jmp DEnter              ; where Restart comes in

; =====================================================================
; Slice 6: the engine.
; =====================================================================
        ORG $3000, $FF
        RORG $F000

; DWork: engine units while the timer has more than Y ticks and the game
; runs. FarCall comes in here.
        SUBROUTINE
DWork
        sty Dlim
.l      lda Dstate
        cmp #DST_RUN
        bne .ret
        lda INTIM
        cmp Dlim
        bcc .ret
        jsr DGenUnit
        jmp .l
.ret    rts

        include "duelengine.inc"

; DCellAt6: DCellAt again, for this slice.
        SUBROUTINE
DCellAt6
        lda Dcx,x
        tay
        lda DMask166,y
        sta De
        lda Dcy,x
        asl
        cpy #8                  ; C = the right half: one byte on
        adc #0
        tay
        lda De
        rts

; a game's length, by the menu's setting: 240 if it says no limit
DLimLo      .byte <DGAME_GENS, <100, <200, <500, <1000
DLimHi      .byte >DGAME_GENS, >100, >200, >500, >1000
DDropBit6   .byte 1, 2
DPlaneOwn6  .byte 0, DBLUEOFF
; one note per population, mod 8: A3 C4 D4 E4 A4 C5 D5 E5 on AUDC 12
DNotes      .byte 23,19,17,15,11,9,8,7
        include "dueltab6.inc"

        ALIGN 256
DPopCnt
I       SET 0
        REPEAT 256
        .byte (I&1)+((I>>1)&1)+((I>>2)&1)+((I>>3)&1)+((I>>4)&1)+((I>>5)&1)+((I>>6)&1)+((I>>7)&1)
I       SET I+1
        REPEND

Slice6End
        ECHO "slice 6 bytes free:", [$F800 - Slice6End]d
