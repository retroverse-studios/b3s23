; quad1.inc: the four-colour game, QUAD on the menu: its frame and its
; kernel, in the spare room of slice 1. Its controls are in slice 0, its
; engine in slice 6 with Red v Blue's, and its counts in slice 3.
;
; The frame is Red v Blue's: lines 0-2 VSYNC, 3-51 picture off, 52-226
; picture on, 227-261 picture off.
;
;   53-63     four bars, one for each colour's cells
;   64        set-up
;   65        the time bar
;   66-225    the board, 20 rows of 8 lines: each colour on two of them
;   226       the bottom wall, or nothing
;
; A cell is in two boards, one in RAM page 2 and one in page 3, and only
; one page can be seen at a time. A colour's cells are those in one plane
; of the first board and also in one plane of the second. So each half of
; a line is two reads with a change of page between them, and a line has
; time for only one of the four colours. That is where the stripes come
; from. The left half of each line is worked out at the end of the line
; before.

QcurCol = DaiTx                 ; the cursors' colours, set each frame
QCOL0   = $46
QCOL1   = $86
QCOL2   = $C8
QCOL3   = $1C

; QTop: the four colours' bars, lines 53 to 63: two lines each, a line
; apart. Returns late in line 63.
        SUBROUTINE
QTop    ldx #0
.bar    lda #2
        sta QlineCnt
.line   sta WSYNC
        lda QCols,x             ; 4
        sta COLUPF              ; 7
        lda QbarL,x             ; 11
        sta PF2                 ; 14
        ldy QbarR,x             ; 18
        jsr QRts                ; 30
        jsr QRts                ; 42
        bit $80                 ; 45
        sty PF2                 ; 48
        dec QlineCnt            ; 53
        bne .line               ; 55
        cpx #3
        beq QRts2
        sta WSYNC               ; a line between bars
        lda #0
        sta PF2
        inx
        bne .bar                ; always
QRts2   rts
QTopEnd

; QNew: an empty board, and everybody setting up.
        SUBROUTINE
QNew    bit PAGE0+3
        jsr .clr
        bit PAGE0+2
        jsr .clr
        ldx #QcellMax-Qphase-1  ; the game's own bytes, but the last
.z      sta Qphase,x
        dex
        bpl .z
        sta Dstate              ; DST_SETUP
        sta Dgen
        sta Dgen+1
        sta Dacc
        sta Dacc+1
        sta Dbar
        sta Dflags
        sta Dai
        lda #$FF
        sta Drowoff
        lda #3
        sta Dcx
        lda #12
        sta Dcx+1
        lda #4
        sta Dcy
        sta Dcy+1
        rts
.clr    ldx #DBLUEOFF+DPLANE+DW-1   ; both planes and their ghosts
        lda #0
.c      sta DredW,x
        dex
        bpl .c
        rts

; QPos: PosObject from pos.inc again, for this slice. A = x, X = object.
        SUBROUTINE
QPos
        sec
        sta WSYNC
.div
        sbc #15
        bcs .div
        IF ((.div) / 256) != ((.div+4) / 256)
            ECHO "QPos's loop crosses a page"
            ERR
        ENDIF
        eor #7
        asl
        asl
        asl
        asl
        sta.wx HMP0,x
        sta RESP0,x
        rts

QBits   .byte 1,2
QCols   .byte QCOL0,QCOL1,QCOL2,QCOL3
QCurCols .byte $4E,$8E,$CE,$1E  ; the cursors: the same colours, brighter
; the cells a colour may have, by the setting
QCells  .byte 5,6,8,10,12,15,20
; the time bar, by how far the game has got, for the left and right PF2
QTimeL  .byte $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$7F,$3F,$1F,$0F,$07,$03,$01,$00
QTimeR  .byte $FF,$FE,$FC,$F8,$F0,$E0,$C0,$80,$00,$00,$00,$00,$00,$00,$00,$00
        SAME_PAGE QTimeL, QTimeR+15

; QBoard: lines 64 to 226. Returns early in line 227.
        SUBROUTINE
QBoard  sta WSYNC               ; ---- line 64
        lda #0
        sta PF2                 ; 5   the last bar is over
        lda DbgCol
        sta COLUBK              ; 11  before the picture's left edge
        lda QcurCol
        sta COLUP0
        lda QcurCol+1
        sta COLUP1              ; 23
        lda #$20                ;     missiles four pixels wide
        sta NUSIZ0
        sta NUSIZ1              ; 31
        lda #DBAR_COL
        sta COLUPF              ; 36
        ldx #ENAM1
        txs                     ; 40  php now writes ENAM1, then ENAM0
        lda #2
        sta QlineCnt            ; 45
        sta WSYNC
                                ; ---- line 65: the time bar
        lda SWCHB               ; 4   no branch, so both edges take the same time
        asl
        asl                     ; 8   C = the left difficulty at A
        lda #0
        sbc #0                  ; 12  0 with C set, $FF without
        eor #$FF                ; 14  $FF: walls
        sta PF0                 ; 17  PF0 stays as the side walls
        ldx Dbar                ; 20
        lda QTimeL,x            ; 24
        sta PF2                 ; 27
        ldy QTimeR,x            ; 31
        ldx #0                  ; 33
        inc Dq
        dec Dq
        nop                     ; 45
        sty PF2                 ; 48
        bit PAGE0+2             ; 52  the first line's left half: colour 0
        lda Dblue+0,x           ; 56
        bit PAGE0+3             ; 60
        and Dblue+0,x           ; 64
        ldy #QCOL0              ; 66
        sty COLUPF              ; 69  the bar's right half ended at 60
QL0     sta WSYNC               ; 72
                                ; ---- colour 0: neither bit. The cursors too
        sta PF2                 ; 3
        bit PAGE0+2
        lda Dblue+1,x
        bit PAGE0+3
        and Dblue+1,x
        tay                     ; 21
        cpx DcurRow+1           ; 24
        php                     ; 27  ENAM1
        cpx DcurRow             ; 30
        php                     ; 33  ENAM0
        pla                     ; 37
        pla                     ; 41
        nop
        nop                     ; 45
        sty PF2                 ; 48
        bit PAGE0+2             ;     the next line's left half: colour 1
        lda Dred+0,x
        bit PAGE0+3
        and Dblue+0,x           ; 64
        ldy #QCOL1
        sty COLUPF              ; 69
        sta WSYNC               ; 72
                                ; ---- colour 1: bit 0
        sta PF2                 ; 3
        bit PAGE0+2
        lda Dred+1,x
        bit PAGE0+3
        and Dblue+1,x
        tay                     ; 21
        inc Dq                  ;     the stack pointer is on a TIA register:
        dec Dq                  ;     no calls here
        inc Dq
        dec Dq
        nop
        nop                     ; 45
        sty PF2                 ; 48
        bit PAGE0+2             ;     colour 2
        lda Dblue+0,x
        bit PAGE0+3
        and Dred+0,x            ; 64
        ldy #QCOL2
        sty COLUPF              ; 69
        sta WSYNC               ; 72
                                ; ---- colour 2: bit 1
        sta PF2                 ; 3
        bit PAGE0+2
        lda Dblue+1,x
        bit PAGE0+3
        and Dred+1,x
        tay                     ; 21
        inc Dq                  ;     the stack pointer is on a TIA register:
        dec Dq                  ;     no calls here
        inc Dq
        dec Dq
        nop
        nop                     ; 45
        sty PF2                 ; 48
        bit PAGE0+2             ;     colour 3
        lda Dred+0,x
        bit PAGE0+3
        and Dred+0,x            ; 64
        ldy #QCOL3
        sty COLUPF              ; 69
        sta WSYNC               ; 72
                                ; ---- colour 3: both bits. And the row's end
        sta PF2                 ; 3
        bit PAGE0+2
        lda Dred+1,x
        bit PAGE0+3
        and Dred+1,x
        tay                     ; 21
        dec QlineCnt            ; 26  each row is drawn twice
QSameBr bne QSame               ; 28, or 29 taken
        inx
        inx                     ; 32  the next row
        lda #2
        sta QlineCnt            ; 37
        cpx #DPLANE             ; 39
QExitBr beq QExit               ; 41, or 42 taken
        nop
        nop                     ; 45
        sty PF2                 ; 48
        bit PAGE0+2             ;     colour 0 again
        lda Dblue+0,x
        bit PAGE0+3
        and Dblue+0,x           ; 64
        ldy #QCOL0
        sty COLUPF              ; 69
        jmp QL0                 ; 72
QSame   inc Dq                  ;     the same row again
        dec Dq
        nop                     ; 41
        nop
        nop                     ; 45
        sty PF2                 ; 48
        bit PAGE0+2
        lda Dblue+0,x
        bit PAGE0+3
        and Dblue+0,x           ; 64
        ldy #QCOL0
        sty COLUPF              ; 69
        jmp QL0                 ; 72
QExit   bit $80                 ; 45
        sty PF2                 ; 48
QBottom ldx #$FD
        txs                     ;     the stack, with QBoard's return address
        sta WSYNC
                                ; ---- line 226: the bottom wall, or nothing
        lda #0
        sta ENAM0
        sta ENAM1
        lda #DBAR_COL
        sta COLUPF
        lda #0
        bit SWCHB
        bvc .nb
        lda #$FF
.nb     sta PF2
        sta WSYNC
                                ; ---- line 227
        lda #0
        sta PF0
        sta PF2
QRts    rts
QBoardEnd
        SAME_PAGE QSameBr, QSame
        SAME_PAGE QExitBr, QExit

; QEnter: Restart jumps here, in overscan with the timer running, with
; the console's RAM and the TIA cleared.
        SUBROUTINE
QEnter  lda #1
        sta CTRLPF              ; the playfield reflected, never changed
        lda #$C3                ; a button still held from before is not a press
        sta DinPrev
        ldx optC                ; the cells a colour may have, from the settings
        lda QCells,x
        sta QcellMax
        lda #1                  ; the boards are cleared in the first frame's
        sta Qreq                ; picture-off time: there is no time for it here
        jmp QTail

QMain   FRAME_START_T DVBLANK_TIM   ; lines 0-2, then the picture-off timer
        inc frame
        ldx #0                  ; the controls, in slice 0
        jsr FarCall
        lda Qreq                ; which may ask for a new game
        beq .noNew
        jsr QNew
.noNew
        ldx #1                  ; each cursor's colour: its player's while the
.cr     txa                     ; game runs. While setting up, the colour of
        ldy Dstate              ; the corner it is in, which is the colour a
        bne .own                ; cell placed there would have
        lda Dcy,x
        cmp #10
        tya                     ; 0
        rol
        ldy Dcx,x
        cpy #8
        rol                     ; 2 for the lower half, and 1 for the right
.own    tay
        lda QCurCols,y
        sta QcurCol,x
        ldy #$FF                ; and where it shows
        lda Dstate
        cmp #DST_RUN
        beq .run
        bcs .put                ; over: no cursors
        lda frame               ; setting up: blink, 24 frames in 32
        and #$18
        cmp #$18
        beq .put
        bne .show
.run    lda Dai                 ; running: a player's, while it has drops
        and QBits,x
        bne .put
        lda Qdrops,x
        beq .put
.show   lda Dcy,x
        asl
        tay
.put    sty DcurRow,x
        dex
        bpl .cr

        lda Dcx                 ; missile 0 to the left joystick's cursor
        asl
        asl
        adc #48+1               ; C is clear
        ldx #2
        jsr QPos
        lda Dcx+1               ; missile 1 to the right joystick's
        asl
        asl
        adc #48+1
        ldx #3
        jsr QPos
        sta WSYNC
        sta HMOVE

        ldx #6                  ; a colour the console plays thinks, in slice 6
        ldy #$FF
        jsr FarCall
        ldx #6                  ; engine units, there too
        ldy #$80+DUNIT_TICKS+2
        jsr FarCall

        lda #0                  ; the background: black through the bars,
        sta COLUBK              ; then the winner's colour at the end
        ldx Dstate
        cpx #DST_OVER
        bne .bg
        lda QbgCol
.bg     sta DbgCol
        sta HMCLR               ; long after the HMOVE

        VBLANK_END              ; line 52
        jsr QTop                ; lines 53-63
        jsr QBoard              ; lines 64-226, returns early in 227
        OVERSCAN_START_T DOVERSCAN_TIM  ; line 227

        lda DsndVol
        sta AUDV0
        beq .quiet
        sec
        sbc #2
        bcs .vol
        lda #0
.vol    sta DsndVol
.quiet
        ldy leave               ; SELECT on an empty board: the title
        beq .stay
        dey
        jmp Restart
.stay   ldx #6
        ldy #$80+DUNIT_TICKS
        jsr FarCall

QTail   OVERSCAN_END
        jmp QMain
