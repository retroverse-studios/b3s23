; kernel.inc: the grid. 18 rows of 9 lines, lines 66 to 227.
;
; The playfield is reflected, so each half of the screen shows PF0, PF1,
; PF2 and the right half shows them mirrored: PF2, PF1, PF0. The grid is
; the 32 middle playfield pixels, 4 to 35, 128 colour clocks from x = 16
; to 143. PF0 is the side walls when the edges are walls.
;
; Every line writes PF1 and PF2 twice. The left values land by cycles 7
; and 14. The right PF1 lands at 42 or 43, between the end of the left
; PF1 at 38.7 and the start of the right one at 60. The right PF2 must
; land on cycle 48 exactly, because in a reflected playfield the right
; PF2 starts the instant the left one ends. Gate 5 checks every write,
; and tools/check_picture.py checks the picture in Gopher2600.
;
; The cursor is missile 0. `php` with the stack pointer parked on ENAM0
; writes the Z flag of `cpx curRow` into ENAM0's bit 1, so the missile
; shows on the cursor's row only.
;
; Called straight after Text48, which returns at cycle 29 of line 64.
; Returns at cycle 17 of line 229. Uses A, X, Y and lineCnt.

        SUBROUTINE
Grid                            ; 35 of line 64
        lda #CURSOR_COL         ; 37
        sta COLUP0              ; 40
        lda pfCol               ; 43
        sta COLUPF              ; 46  the playfield is all 0 on this line
        ldy #0                  ; 48
        bit SWCHB               ; 52
        bvc .noWall             ; 54 / 55
        dey                     ; 56  $FF: walls
.noWall ldx #ENAM0              ; 58
        txs                     ; 60  php now writes ENAM0
        sta WSYNC               ; 63
                                ; ---- line 65: the top wall, or nothing
        sty PF0                 ; 3   PF0 stays as the side walls
        sty PF1                 ; 6
        sty PF2                 ; 9
        ldx mode                ; 12
        lda NusizTab,x          ; 16  the cursor's width: ENAM0 is off here
        sta NUSIZ0              ; 19
        lda RowLines,x          ; 23  9 lines a row, or 18 for big cells
        sta lineCnt             ; 26
        ldx #0                  ; 28
        lda mode                ; 31
        beq GridLine            ; 33 / 34
        jmp BigLine             ; 37
GridLine
        sta WSYNC
                                ; ---- lines 66 to 227
        lda grid+0,x            ; 4
        sta PF1                 ; 7   left, columns 0-7
        lda grid+1,x            ; 11
        sta PF2                 ; 14  left, columns 8-15
        cpx curRow              ; 17
        php                     ; 20  ENAM0 on in the cursor's row
        pla                     ; 24
        ldy grid+3,x            ; 28
        lda grid+2,x            ; 32
        dec lineCnt             ; 37
        bne .same               ; 39 / 40
        sty PF1                 ; 42  right, columns 24-31
        bit $80                 ; 45
        sta PF2                 ; 48  right, columns 16-23
        inx                     ; 50
        inx                     ; 52
        inx                     ; 54
        inx                     ; 56  the next row
        lda #9                  ; 58
        sta lineCnt             ; 61
        cpx #GRIDSZ             ; 63
        bne GridLine            ; 66 taken, 65 at the end
GridBottom
        ldx #$FD                ; 67
        txs                     ; 69  the stack, with Grid's return address
        sta WSYNC               ; 72
                                ; ---- line 228: the bottom wall, or nothing
        lda #0                  ; 2
        sta ENAM0               ; 5
        bit SWCHB               ; 9
        bvc .nb                 ; 11 / 12
        lda #$FF                ; 13
.nb     sta PF1                 ; 16
        sta PF2                 ; 19
        sta WSYNC
                                ; ---- line 229
        lda #0                  ; 2
        sta PF0                 ; 5
        sta PF1                 ; 8
        sta PF2                 ; 11
        rts                     ; 17
GridSame
.same   sty PF1                 ; 43
        nop                     ; 45
        sta PF2                 ; 48
        jmp GridLine            ; 51
GridEnd
        SAME_PAGE GridLine, GridEnd

; The big-cell grid: the same line, 18 lines a row, display rows 0, 2 ... 16.
BigLine
        sta WSYNC
        lda grid+0,x            ; 4
        sta PF1                 ; 7
        lda grid+1,x            ; 11
        sta PF2                 ; 14
        cpx curRow              ; 17
        php                     ; 20
        pla                     ; 24
        ldy grid+3,x            ; 28
        lda grid+2,x            ; 32
        dec lineCnt             ; 37
        bne .bsame              ; 39 / 40
        sty PF1                 ; 42
        bit $80                 ; 45
        sta PF2                 ; 48
        txa                     ; 50
        clc                     ; 52
        adc #8                  ; 54  two display rows on
        tax                     ; 56
        lda #18                 ; 58
        sta lineCnt             ; 61
        cpx #GRIDSZ             ; 63
        bne BigLine             ; 66 taken, 65 at the end
        jmp GridBottom          ; 68
BigSame
.bsame  sty PF1                 ; 43
        nop                     ; 45
        sta PF2                 ; 48
        jmp BigLine             ; 51
BigEnd
        SAME_PAGE BigLine, BigEnd
