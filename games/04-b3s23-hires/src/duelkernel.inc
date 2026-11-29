; duelkernel.inc: Red v Blue's board. 20 rows of 4 line pairs, lines 66 to 225.
;
; The board is the 16 middle playfield pixels, 12 to 27: PF2 on the left
; half and PF2 mirrored on the right, x = 48 to 111, cells 4 pixels wide.
; Each row byte 0 is the left PF2, leftmost cell in bit 0, and byte 1 the
; right PF2, leftmost cell in bit 7.
;
; Each pair of lines draws red on the first line and blue on the second,
; with COLUPF changed at the start of each line, so a cell shows as four
; stripes of its colour. The right PF2 lands on cycle 48 exactly, as in
; cartridge 1: in a reflected playfield the right PF2 starts the instant
; the left one ends.
;
; The cursors are missiles 0 and 1. With the stack pointer parked on
; ENAM1, two `php` write the Z flags of `cpx DcurRow+1` and `cpx DcurRow`
; into ENAM1 and ENAM0.
;
; Line 65 is the time bar: 16 cells shrinking to none over the game.
;
; The board is in RAM page 2, read at Dred and Dblue.
;
; Called straight after DText48, which returns at cycle 29 of line 64.
; Returns at cycle 17 of line 227.

        SUBROUTINE
DBoard                           ; 35 of line 64
        lda #DRED_CURSOR         ; 37
        sta COLUP0              ; 40
        lda #DBLUE_CURSOR        ; 42
        sta COLUP1              ; 45
        lda #$20                ; 47  missiles four pixels wide
        sta NUSIZ0              ; 50
        sta NUSIZ1              ; 53
        lda DbgCol               ; 56  black during the strip, so that its
        sta COLUBK              ; 59  HMOVE bar does not show at the end
        ldx #ENAM1              ; 61
        txs                     ; 63  php now writes ENAM1, then ENAM0
        lda #4                  ; 65
        sta DlineCnt             ; 68
        sta WSYNC               ; 71
                                ; ---- line 65: the time bar
        lda SWCHB               ; 4   no branch, so both edges take the same time
        asl                     ; 6
        asl                     ; 8   C = the left difficulty at A
        lda #0                  ; 10
        sbc #0                  ; 12  0 with C set, $FF without
        eor #$FF                ; 14  $FF: walls
        sta PF0                 ; 17  PF0 stays as the side walls
        ldx Dbar                ; 20
        nop                     ; 22
        nop                     ; 24
        nop                     ; 26
        nop                     ; 28
        nop                     ; 30
        lda DBarL,x              ; 34
        sta PF2                 ; 37  just in time for the left PF2 at 38.7
        ldy DBarR,x              ; 41
        ldx #0                  ; 43
        nop                     ; 45
        sty PF2                 ; 48
DBoardLine
        sta WSYNC
                                ; ---- line A of a pair: red
        lda Dred+0,x             ; 4
        sta PF2                 ; 7
        lda #DRED_COL            ; 9
        sta COLUPF              ; 12
        cpx DcurRow+1            ; 15
        php                     ; 18  ENAM1 on in blue's cursor row
        cpx DcurRow              ; 21
        php                     ; 24  ENAM0 on in red's
        pla                     ; 28
        pla                     ; 32
        lda Dred+1,x             ; 36
        nop                     ; 38
        nop                     ; 40
        nop                     ; 42
        bit $80                 ; 45
        sta PF2                 ; 48
        sta WSYNC               ; 51
                                ; ---- line B: blue
        lda Dblue+0,x            ; 4
        sta PF2                 ; 7
        lda #DBLUE_COL           ; 9
        sta COLUPF              ; 12
        ldy Dblue+1,x            ; 16
        dec DlineCnt             ; 21
        bne .same               ; 23 / 24
        inx                     ; 25
        inx                     ; 27  the next row
        lda #4                  ; 29
        sta DlineCnt             ; 32
        nop                     ; 34
        nop                     ; 36
        nop                     ; 38
        nop                     ; 40
        nop                     ; 42
        bit $80                 ; 45
        sty PF2                 ; 48
        cpx #DPLANE              ; 50
        bne DBoardLine           ; 53 taken, 52 at the end
DBoardBottom
        ldx #$FD                ; 54
        txs                     ; 56  the stack, with Board's return address
        sta WSYNC               ; 59
                                ; ---- line 226: the bottom wall, or nothing
        lda #0                  ; 2
        sta ENAM0               ; 5
        sta ENAM1               ; 8
        lda #DBAR_COL            ; 10
        sta COLUPF              ; 13
        lda #0                  ; 15
        bit SWCHB               ; 19
        bvc .nb                 ; 21 / 22
        lda #$FF                ; 23
.nb     sta PF2                 ; 26
        sta WSYNC
                                ; ---- line 227
        lda #0                  ; 2
        sta PF0                 ; 5
        sta PF2                 ; 8
        nop                     ; 10
        rts                     ; 16
DBoardSame
.same   nop                     ; 26
        nop                     ; 28
        nop                     ; 30
        nop                     ; 32
        nop                     ; 34
        nop                     ; 36
        nop                     ; 38
        nop                     ; 40
        nop                     ; 42
        bit $80                 ; 45
        sty PF2                 ; 48
        jmp DBoardLine           ; 51
DBoardEnd
        SAME_PAGE DBoardLine, DBoardEnd
