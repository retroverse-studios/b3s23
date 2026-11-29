; dueltab.inc: made by tools/make_duel.py. Do not edit.

; the time bar, by gen >> 4, for the left and right PF2
DBarL   .byte $FF,$FF,$FF,$FF,$FF,$FF,$FF,$FF,$7F,$3F,$1F,$0F,$07,$03,$01,$00
DBarR   .byte $FF,$FE,$FC,$F8,$F0,$E0,$C0,$80,$00,$00,$00,$00,$00,$00,$00,$00
        SAME_PAGE DBarL, DBarR+15

; one mask per column
DMask16 .byte $01,$02,$04,$08,$10,$20,$40,$80,$80,$40,$20,$10,$08,$04,$02,$01

        IFCONST CARDD
DTestRed
        .byte $FF,$FF,$00,$00,$80,$00,$01,$00,$00,$01
        .byte $00,$00,$40,$40,$00,$00,$00,$00,$01,$00
        .byte $02,$00,$04,$00,$08,$00,$10,$00,$20,$00
        .byte $40,$00,$80,$00,$00,$00,$00,$00,$15,$00
DTestBlue
        .byte $00,$00,$00,$00,$00,$80,$00,$01,$01,$00
        .byte $00,$00,$80,$80,$00,$00,$00,$00,$00,$01
        .byte $00,$02,$00,$04,$00,$08,$00,$10,$00,$20
        .byte $00,$40,$00,$80,$00,$00,$00,$00,$2A,$00
; the card's counts in BCD, so that the game takes both colours as placed by players
DTEST_RED = $32
DTEST_BLUE = $16
        ENDIF
