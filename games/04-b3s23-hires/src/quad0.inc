; quad0.inc: the four-colour game's controls, in the spare room of slice 0.
; Its frame, in slice 1, calls QLogic here once a frame.
;
; Colour 0 has neither bit set, colour 1 bit 0, colour 2 bit 1 and colour 3
; both. Each has a corner: 0 the top left, 1 the top right, 2 the bottom
; left, 3 the bottom right. Setting up, a cell placed in a corner is that
; corner's colour, and either joystick may place in any of them. In the
; run the left joystick plays colour 0 and the right colour 1, and the
; console plays the others, and any colour nobody set up.
;
; A cell is in two boards: RAM page 2 has bit 0 of its colour and page 3
; has bit 1. In each, Dred is the plane of cells with the bit set and
; Dblue the plane of cells with it clear.
        IFCONST CARDQ
; The test card build has no controls. Every frame it draws the same
; board: tools/check_quad_picture.py has what it should look like. Each
; byte of a row holds all four colours, two cells of each, by bit: bits 0
; and 1 are colour 3, bits 2 and 3 colour 2, bits 4 and 5 colour 1, bits 6
; and 7 colour 0. Which cells are alive goes by the row, in fours.
        SUBROUTINE
QLogic  ldx #DPLANE-1
.c      txa
        lsr
        and #3
        tay
        lda QCardRow,y
        sta De
        bit PAGE0+2
        and #$33
        sta DredW,x
        lda De
        and #$CC
        sta DblueW,x
        bit PAGE0+3
        lda De
        and #$0F
        sta DredW,x
        lda De
        and #$F0
        sta DblueW,x
        dex
        bpl .c
        ldx #3                  ; and four bars: 16 cells, 12, 6 and 1
.b      lda QCardL,x
        sta QbarL,x
        lda QCardR,x
        sta QbarR,x
        dex
        bpl .b
        rts
QCardRow .byte $FF,$00,$A5,$5A
QCardL  .byte $FF,$FF,$3F,$01
QCardR  .byte $FF,$F0,$00,$00
QStart
QPlace
        ELSE
        SUBROUTINE
QLogic  lda INPT4               ; held this frame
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
        sta Df                  ; pressed this frame: 7 and 6 fire, 1 SELECT, 0 RESET

        and #$02                ; SELECT: a step back. From a game, to an empty
        beq .noSel              ; board. From an empty board, to the title
        lda Dstate
        ora Qcnt
        ora Qcnt+1
        ora Qcnt+2
        ora Qcnt+3
        bne .new
        lda #2+1
        sta leave
        rts
.new    lda #1                  ; the frame, in slice 1, has the routine
        sta Qreq
        rts
.noSel  lda Dstate
        cmp #DST_OVER
        bne .notOver
        lsr Df                  ; over: RESET starts again
        bcs .new
        rts
.notOver
        cmp #DST_SETUP
        bne .players
        lda Df                  ; setting up: RESET runs
        lsr
        bcc .players
        jmp QStart

.players
        ldx #1
.player lda Dstate              ; in the run, a colour the console plays has no stick
        beq .mine
        lda Dai
        and QBit0,x
        beq .mine
        jmp .next
.mine   lda SWCHA               ; this player's stick in the high nibble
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
.move   lda De                  ; 0 = pushed: 7 right, 6 left, 5 down, 4 up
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
        and #15
        sta Dcx,x

.fire   lda Df
        and QFire,x
        beq .next
        lda Dstate
        beq .place
        lda Qdrops,x            ; running: a drop here, at the end of this generation
        beq .next
        lda Dcx,x
        sta Qdx,x
        lda Dcy,x
        sta Qdy,x
        lda Dflags
        ora QBit0,x
        sta Dflags
        bne .next               ; always
.place  jsr QPlace
.next   dex
        bmi .done
        jmp .player
.done   rts

; QPlace: X = a joystick, setting up. The cell under its cursor: if one is
; there, take it back, whatever its colour. If none, place one of the
; corner's colour, unless that colour has all it may. Keeps X. Uses De,
; Dp, Dq, Dt0 and Dt1.
        SUBROUTINE
QPlace  lda #0                  ; the corner's colour
        ldy Dcy,x
        cpy #DROWS/2
        bcc .top
        lda #2
.top    ldy Dcx,x
        cpy #8
        bcc .left
        ora #1
.left   sta Dp
        lda QMask0,y            ; the cell's mask, and its byte in a plane
        sta De
        eor #$FF
        sta Dt0
        lda Dcy,x
        asl
        cpy #8
        adc #0
        tay
        stx Dt1
        bit PAGE0+2
        lda Dred,y
        ora Dblue,y
        and De
        beq .put
        ldx #0                  ; a cell is here: which colour?
        lda Dred,y
        and De
        beq .bit0
        inx
.bit0   lda Dt0
        and Dred,y
        sta DredW,y
        lda Dt0
        and Dblue,y
        sta DblueW,y
        bit PAGE0+3
        lda Dred,y
        and De
        beq .bit1
        inx
        inx
.bit1   lda Dt0
        and Dred,y
        sta DredW,y
        lda Dt0
        and Dblue,y
        sta DblueW,y
        dec Qcnt,x
        jmp .click
.put    ldx Dp
        lda Qcnt,x
        cmp QcellMax
        bcs .rts
        inc Qcnt,x
        txa
        and #1
        jsr .set
        bit PAGE0+3
        lda Dp
        and #2
        jsr .set
.click  lda #31                 ; a click
        sta AUDF0
        lda #12
        sta AUDC0
        lda #6
        sta DsndVol
.rts    ldx Dt1
        rts
.set    beq .clear              ; the mapped board: its "set" plane, or its "clear" one
        lda Dred,y
        ora De
        sta DredW,y
        rts
.clear  lda Dblue,y
        ora De
        sta DblueW,y
        rts

; QStart: RESET, setting up. The game runs. A colour with no cells is the
; console's and gets ten, in its own corner. So are colours 2 and 3,
; whoever placed their cells: there are only two joysticks.
        SUBROUTINE
QStart  lda #DST_RUN
        sta Dstate
        lda frame               ; when RESET was pressed is the only chance there is
        ora #1
        sta Drng
        lda #%1100
        sta Dai
        ldx #3
.who    lda optD                ; the drops to start with, from the settings
        sta Qdrops,x
        lda Qcnt,x
        bne .human
        lda Dai
        ora QBit0,x
        sta Dai
        lda #10
        sta Qcnt,x
        txa                     ; which set of ten: 0 to 3
        clc
        adc frame
        and #3
        asl
        asl
        asl
        sta Dp                  ; its first byte
        lda frame               ; its top row: 0 or 2, in the corner's ten rows
        and #2
        cpx #2
        bcc .upper
        adc #DROWS/2-1          ; C is set
.upper  asl                     ; the row's offset in a plane
        sta Dq
        txa                     ; the right-hand corners are a row's second byte
        and #1
        ora Dq
        sta Dq
        bit PAGE0+2             ; board 0: the plane of cells with bit 0 set, or clear
        txa
        and #1
        jsr .seed
        bit PAGE0+3             ; board 1, by bit 1
        txa
        and #2
        jsr .seed
.human  dex
        bpl .who
        rts
.seed   beq .clear              ; Z set: the "clear" plane, DBLUEOFF bytes on
        lda Dq
        bpl .at                 ; always
.clear  lda Dq
        clc
        adc #DBLUEOFF
.at     tay
        stx Dt1
        ldx Dp
        lda #8
        sta Dt0
.row    lda QSeeds,x
        sta DredW,y
        inx
        iny
        iny
        dec Dt0
        bne .row
        ldx Dt1
        rts

QBit0   .byte 1,2,4,8
QFire   .byte $80,$40
; one mask per column
QMask0  .byte $01,$02,$04,$08,$10,$20,$40,$80,$80,$40,$20,$10,$08,$04,$02,$01
; four sets of ten cells for the console to start with, 8 rows each, as
; Red v Blue has them: the right-hand corners get the mirror image
QSeeds  .byte $06,$03,$02,$00,$10,$20,$38,$00   ; an R-pentomino and a glider
        .byte $02,$08,$73,$00,$00,$1C,$00,$00   ; an acorn and a blinker
        .byte $06,$03,$02,$00,$60,$30,$20,$00   ; two R-pentominoes
        .byte $02,$04,$07,$00,$20,$40,$70,$00   ; two gliders
        ENDIF
