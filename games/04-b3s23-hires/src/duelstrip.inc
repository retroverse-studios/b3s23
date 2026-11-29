; duelstrip.inc: made by tools/make_duel.py from shared/pos.inc, text48.inc
; and font.inc. Do not edit.

; pos.inc: horizontal positioning.
;
; DPosObject: A = x, 0 to 159. X = object: 0 P0, 1 P1, 2 M0, 3 M1, 4 BL.
;   Starts with its own sta WSYNC, so it takes one scanline, and writes
;   the fine shift to the object's HM register. The caller strobes HMOVE
;   straight after the next WSYNC, then leaves the HM registers alone
;   for 24 cycles before HMCLR.
;
;   The loop subtracts 15 in 5 cycles, the time the beam takes to draw 15
;   pixels. `sta.wx` is 5 cycles on purpose: with it the RESP strobe lands
;   at cycle 23 plus 5 per loop, which puts a player exactly at x. Missiles
;   and the ball are drawn one pixel further left than players by the TIA,
;   so add 1 to their x. Gate 6 measures both from screenshots.
;
;   The divide loop must not cross a page, or every turn costs 6 cycles.
;

        SUBROUTINE
DPosObject
        sec
        sta WSYNC
.div
        sbc #15
        bcs .div
        IF ((.div) / 256) != ((.div+4) / 256)
            ECHO "DPosObject's loop crosses a page"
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

; text48.inc: six characters across 48 pixels, the status strip.
;
; Both players are set to three close copies, 16 pixels apart, with
; player 1 eight pixels right of player 0, so the six copies sit side by
; side from x = 56 to x = 103:
;
;   P0  P1  P0  P1  P0  P1      copies 0, 0, 1, 1, 2, 2
;   d0  d1  d2  d3  d4  d5
;
; With vertical delay on both players, a GRP0 store only shows when GRP1
; is next written, and the other way round. That lets the last four
; stores of a line, three cycles apart, change each copy's picture just
; after the beam has drawn the copy before it. Landing cycles, which gate
; 5 checks against shared/tools/windows.py:
;
;   d0, d1, d2   any time up to cycle 41, where copy 0 of P0 starts
;   d3 GRP1      45   after P0 copy 0 ends, before P0 copy 1 starts
;   d4 GRP0      48   after P1 copy 0, before P1 copy 1
;   d5 GRP1      51   after P0 copy 1, before P0 copy 2
;   -- GRP0      54   moves d5 into view, after P1 copy 1
;
; RAM, 14 bytes:
;   DT48Ptr   12   six pointers into DFont, one per character. Before
;                 DT48Prep, the low byte of each holds a glyph code.
;   DT48Line   1   line counter, 9 down to 0
;   DT48Tmp    1   holds character 5 for one instruction
;
; Use:
;   in vertical blank: put six glyph codes in DT48Ptr, DT48Ptr+2 ... +10
;     (DT48Bcd does two at a time from a BCD byte), then jsr DT48Prep.
;     GRP0 and GRP1 must be clear, both new and old values. They are
;     after COLD_START and after DText48 returns.
;   then: VBLANK_END, and straight after it TEXT48_STRIP colour.
;
; It draws 12 lines: one to place the players, one to move them and set
; them up, and ten of text, each glyph row twice. It returns early in
; the 13th line, about cycle 29, with both players cleared, vertical
; delay off and NUSIZ0 and NUSIZ1 at 0. The HM registers are cleared.
; It uses A, X and Y.



; ---------------------------------------------------------------------
        SUBROUTINE
DT48Prep                         ; codes -> pointers, in place
        ldx #10
.next
        lda DT48Ptr,x
        sta DT48Tmp
        asl
        asl
        adc DT48Tmp              ; code * 5. C is clear: codes are 0 to 11
        adc #<DFont
        sta DT48Ptr,x
        lda #>DFont
        sta DT48Ptr+1,x
        dex
        dex
        bpl .next
        rts

; DT48Bcd: A = two BCD digits, X = 0, 4 or 8 for characters 0-1, 2-3, 4-5
        SUBROUTINE
DT48Bcd
        pha
        lsr
        lsr
        lsr
        lsr
        sta DT48Ptr,x
        pla
        and #$0F
        sta DT48Ptr+2,x
        rts

; ---------------------------------------------------------------------
; The strip. Cycle counts are landing cycles within the scanline.
        SUBROUTINE
DText48                          ; 11  A = colour
        sta COLUP0              ; 14
        sta COLUP1              ; 17
        lda #$10                ; 19  P0: one pixel left
        sta HMP0                ; 22
        lda #$20                ; 24  P1: two pixels left
        sta HMP1                ; 27
        lda #9                  ; 29
        sta.w DT48Line           ; 33
        nop                     ; 35
        nop                     ; 37
        sta RESP0               ; 40  P0 to x = 57, 56 after HMOVE
        sta RESP1               ; 43  P1 to x = 66, 64 after HMOVE
        lda #3                  ; 45
        sta WSYNC               ; 48
                                ; ---- line 1
        sta HMOVE               ; 3
        sta NUSIZ0              ; 6   three copies, close
        sta NUSIZ1              ; 9
        sta VDELP0              ; 12
        sta VDELP1              ; 15
        ldx #8                  ; 17
.wait
        dex
        bne .wait               ; 56
        sta HMCLR               ; 59  well past the 24 cycles after HMOVE
        nop                     ; 61
        sta DT48Tmp              ; 64
                                ; ---- lines 1 to 11: the loop starts at cycle 64
.line
        lda DT48Line             ; 67
        lsr                     ; 69
        tay                     ; 71  glyph row, 4 at the top
        lda (DT48Ptr),y          ; 76
        sta GRP0                ; 3   d0
        lda (DT48Ptr+2),y        ; 8
        sta GRP1                ; 11  d1, and d0 into view
        lda (DT48Ptr+4),y        ; 16
        sta GRP0                ; 19  d2, and d1 into view
        lda (DT48Ptr+10),y       ; 24
        sta DT48Tmp              ; 27
        lda (DT48Ptr+8),y        ; 32
        tax                     ; 34
        lda (DT48Ptr+6),y        ; 39
        ldy DT48Tmp              ; 42
        sta GRP1                ; 45  d3, and d2 into view
        stx GRP0                ; 48  d4, and d3 into view
        sty GRP1                ; 51  d5, and d4 into view
        sta GRP0                ; 54  d5 into view
        nop                     ; 56
        dec DT48Line             ; 61
        bpl .line               ; 64
.done                           ; 63 of line 11
        IF ((.line) / 256) != ((.done) / 256)
            ECHO "DText48's line loop crosses a page"
            ERR
        ENDIF
        sta WSYNC               ; 66
                                ; ---- line 12, the caller's
        lda #0                  ; 2
        sta GRP0                ; 5
        sta GRP1                ; 8
        sta GRP0                ; 11  both old values now 0
        sta VDELP0              ; 14
        sta VDELP1              ; 17
        sta NUSIZ0              ; 20
        sta NUSIZ1              ; 23
        rts                     ; 29
        IF ((.wait) / 256) != ((.wait+3) / 256)
            ECHO "DText48's wait loop crosses a page"
            ERR
        ENDIF
DText48End

; font.inc: ten digits, a blank and a pip, for DText48.
;
; Each glyph is 3 blocks wide and 5 rows tall. A block is 2 pixels wide,
; and DText48 shows each row on 2 lines, so a block is 2 by 2. Bits 1 and
; 0 are always clear, which leaves a 2-pixel gap between characters.
;
; Rows are stored bottom first, because DText48 counts down. 60 bytes,
; all in one page, which DT48Prep and the (zp),y loads rely on.
;
; Codes: 0 to 9 the digits, 10 (GLYPH_BLANK) blank, 11 (GLYPH_PIP) pip.

DFont
        .byte $FC,$CC,$CC,$CC,$FC   ; 0   ### #.# #.# #.# ###  (top to bottom)
        .byte $FC,$30,$30,$F0,$30   ; 1   .#. ##. .#. .#. ###
        .byte $FC,$C0,$FC,$0C,$FC   ; 2   ### ..# ### #.. ###
        .byte $FC,$0C,$3C,$0C,$FC   ; 3   ### ..# .## ..# ###
        .byte $0C,$0C,$FC,$CC,$CC   ; 4   #.# #.# ### ..# ..#
        .byte $FC,$0C,$FC,$C0,$FC   ; 5   ### #.. ### ..# ###
        .byte $FC,$CC,$FC,$C0,$FC   ; 6   ### #.. ### #.# ###
        .byte $30,$30,$0C,$0C,$FC   ; 7   ### ..# ..# .#. .#.
        .byte $FC,$CC,$FC,$CC,$FC   ; 8   ### #.# ### #.# ###
        .byte $FC,$0C,$FC,$CC,$FC   ; 9   ### #.# ### ..# ###
        .byte $00,$00,$00,$00,$00   ; blank
        .byte $00,$30,$FC,$30,$00   ; pip  ... .#. ### .#. ...
DFontEnd
        SAME_PAGE DFont, DFontEnd-1

