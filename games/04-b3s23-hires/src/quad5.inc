; quad5.inc: the end of a generation of the four-colour game, in the spare
; room of slice 5: the bars, the count of generations, the time bar, the
; end of the game, drops earned and drops made, the note.
        SUBROUTINE
QEnd    jsr QBars
        inc Dgen
        bne .g
        inc Dgen+1
.g      ldx opt                 ; the game's length, from the settings
        lda Dacc
        clc
        adc #15
        sta Dacc
        bcc .a
        inc Dacc+1
.a      lda Dacc
        sec
        sbc QLimLo,x
        tay
        lda Dacc+1
        sbc QLimHi,x
        bcc .noBar
        sta Dacc+1
        sty Dacc
        inc Dbar
.noBar  lda Dgen
        cmp QLimLo,x
        bne .on
        lda Dgen+1
        cmp QLimHi,x
        bne .on
        lda #DST_OVER
        sta Dstate
        jsr QWinner
        jmp .fin
.on     lda Dgen
        and #31                 ; every 32 generations, a drop for the living
        bne .earned
        ldx #3
.earn   lda Qcnt,x
        beq .none
        lda Qdrops,x
        cmp #DMAX_DROPS
        bcs .none
        inc Qdrops,x
.none   dex
        bpl .earn
.earned ldx #3                  ; drops asked for during the generation
.drop   lda Dflags
        and QBit,x
        beq .no
        lda Qdrops,x
        beq .no
        ldy Qdx,x
        lda QMask,y
        sta De
        lda Qdy,x
        asl
        cpy #8
        adc #0
        tay                     ; the cell's byte in a plane
        bit PAGE0+2
        lda Dred,y
        ora Dblue,y
        and De
        bne .no                 ; only on an empty cell
        txa
        and #1
        beq .b0clr
        lda Dred,y
        ora De
        sta DredW,y
        bne .b1                 ; always
.b0clr  lda Dblue,y
        ora De
        sta DblueW,y
.b1     bit PAGE0+3
        txa
        and #2
        beq .b1clr
        lda Dred,y
        ora De
        sta DredW,y
        bne .made               ; always
.b1clr  lda Dblue,y
        ora De
        sta DblueW,y
.made   dec Qdrops,x
.no     dex
        bpl .drop
        lda #0
        sta Dflags
.fin    lda Qcnt                ; a note, from how many cells there are
        clc
        adc Qcnt+1
        adc Qcnt+2
        adc Qcnt+3
        and #7
        tay
        lda QNotes,y
        sta AUDF0
        lda #12
        sta AUDC0
        lda #DNOTE_VOL
        sta DsndVol
        lda #0
        sta Qphase
        lda #$FF
        sta Drowoff
        rts

; QWinner: the background at the end: the colour with most cells, or grey
; if two share the lead.
        SUBROUTINE
QWinner ldy #0
        ldx #1
.w      lda Qcnt,x
        cmp Qcnt,y
        bcc .lower
        beq .lower
        txa
        tay
.lower  inx
        cpx #4
        bne .w
        lda Qcnt,y
        sta De
        lda #0
        sta Df
        ldx #3
.t      lda Qcnt,x
        cmp De
        bne .n
        inc Df
.n      dex
        bpl .t
        lda #DDRAW_COL
        ldx Df
        cpx #2
        bcs .set
        lda QWinCol,y
.set    sta QbgCol
        rts

QBit    .byte 1,2,4,8
QWinCol .byte $42,$82,$C2,$14
; one note per count of cells, mod 8, as in the other games
QNotes  .byte 23,19,17,15,11,9,8,7
; a game's length, by the setting: 240 if it says no limit
QLimLo  .byte <DGAME_GENS, <100, <200, <300, <500, <800
QLimHi  .byte >DGAME_GENS, >100, >200, >300, >500, >800
; one mask per column
QMask   .byte $01,$02,$04,$08,$10,$20,$40,$80,$80,$40,$20,$10,$08,$04,$02,$01
; a bar 0 to 16 cells wide from the left, as the left and right PF2
QWidL   .byte $00,$01,$03,$07,$0F,$1F,$3F,$7F,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF
QWidR   .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$80,$C0,$E0,$F0,$F8,$FC,$FE,$FF

; QBars: each colour's bar, from its count: a cell of bar for every four
; cells on the board, 16 at most.
        SUBROUTINE
QBars   ldx #3
.bar    lda Qcnt,x
        clc
        adc #3
        bcs .full
        lsr
        lsr
        cmp #17
        bcc .w
.full   lda #16
.w      tay
        lda QWidL,y
        sta QbarL,x
        lda QWidR,y
        sta QbarR,x
        dex
        bpl .bar
        rts
