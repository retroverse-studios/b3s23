; setupfont.inc: made from shared/font.inc. Do not edit.

; font.inc: ten digits, a blank and a pip, for SText48.
;
; Each glyph is 3 blocks wide and 5 rows tall. A block is 2 pixels wide,
; and SText48 shows each row on 2 lines, so a block is 2 by 2. Bits 1 and
; 0 are always clear, which leaves a 2-pixel gap between characters.
;
; Rows are stored bottom first, because SText48 counts down. 60 bytes,
; all in one page, which ST48Prep and the (zp),y loads rely on.
;
; Codes: 0 to 9 the digits, 10 (GLYPH_BLANK) blank, 11 (GLYPH_PIP) pip.

SFont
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
SFontEnd
        SAME_PAGE SFont, SFontEnd-1

