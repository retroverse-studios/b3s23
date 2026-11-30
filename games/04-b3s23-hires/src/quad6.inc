; quad6.inc: the four-colour game's engine, in slice 6 beside Red v Blue's,
; which it uses unchanged.
;
; A cell's colour is two bits. Each bit is a game of Red v Blue of its own:
; "red" is a cell with the bit set and "blue" a cell with it clear. Both
; games have the same cells alive, because Life does not look at colour,
; and each gives a newborn the bit that most of its three parents have. So
; four colours need no new arithmetic: one board in RAM page 2 for bit 0,
; one in page 3 for bit 1, and Red v Blue's row routine run over each.
;
; Qphase: 0 and 1, the two boards, a row to a unit. 2 to 5, the count of
; each colour, ten bytes of the board to a unit. 6, the generation's
; bookkeeping. The counts are in slice 3 and the bookkeeping in slice 5.

; QWork: units while the timer has more than Y & $7F ticks and the game runs.
        SUBROUTINE
QWork   and #$7F
        sta Dlim
.l      lda Dstate
        cmp #DST_RUN
        bne .ret
        lda INTIM
        cmp Dlim
        bcc .ret
        jsr QUnit
        jmp .l
.ret    rts

        SUBROUTINE
QUnit   ldx Qphase
        cpx #2
        bcs .tally
        lda PAGE0+2,x           ; this pass's board
        lda Drowoff
        cmp #DPLANE
        beq .next
        jmp DGenUnit            ; a row
.next   lda #$FF                ; that board is done
        sta Drowoff
        inc Qphase
        rts
.tally  cpx #6
        beq .end
        ldx #3                  ; a count, in slice 3
        ldy #$FF
        jmp FarCall
.end    ldx #5                  ; the generation's end, in slice 5
        jmp FarCall

; QThink: a colour the console plays looks at one cell, once in four
; frames, and asks for a drop there if the drop would live: an empty cell,
; away from the edges, with 2 or 3 cells round it. It does not move a
; cursor: its drop simply lands.
        SUBROUTINE
QOut    rts
QThink  lda frame
        and #3
        tax
        lda Dai
        and QBit6,x
        beq QOut
        lda Qdrops,x
        beq QOut
        lda Dflags
        and QBit6,x
        bne QOut                ; it has asked already
        stx DtX
        jsr QRandom             ; columns 1 to 14, rows 1 to 18
        and #15
        beq QOut
        cmp #15
        beq QOut
        sta Dp
        jsr QRandom
        and #31
        beq QOut
        cmp #DROWS-1
        bcs QOut
        sta Dq
        bit PAGE0+2             ; either board says what is alive
        lda Dp
        sta Dt0
        lda Dq
        sta Dt1
        jsr QCell
        lda Dred,y
        ora Dblue,y
        and DtA
        bne QOut                ; not empty
        sta DtB                 ; cells round it
        ldx #7
.ring   lda Dp
        clc
        adc QRingC,x
        sta Dt0
        lda Dq
        clc
        adc QRingR,x
        sta Dt1
        jsr QCell
        lda Dred,y
        ora Dblue,y
        and DtA
        beq .none
        inc DtB
.none   dex
        bpl .ring
        lda DtB
        cmp #2
        bcc .rts
        cmp #4
        bcs .rts
        ldx DtX
        lda Dp
        sta Qdx,x
        lda Dq
        sta Qdy,x
        lda Dflags
        ora QBit6,x
        sta Dflags
.rts    rts

; QCell: the cell at column Dt0, row Dt1. Y = its byte's offset in a
; plane, DtA = its mask. Keeps X.
QCell   ldy Dt0
        lda DMask166,y
        sta DtA
        lda Dt1
        asl
        cpy #8
        adc #0
        tay
        rts

        SUBROUTINE
QRandom lda Drng
        lsr
        bcc .r
        eor #$B8
.r      sta Drng
        rts

QBit6   .byte 1,2,4,8
QRingC  .byte $FF,0,1,$FF,1,$FF,0,1
QRingR  .byte $FF,$FF,$FF,0,0,1,1,1
