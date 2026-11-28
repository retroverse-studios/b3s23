; patterns.inc: made by tools/make_patterns.py. Do not edit.

NPATTERNS = 14      ; small cells, then big
NSMALL = 9

Pat0                            ; acorn, 7 cells
        .byte $1D,$20,$21,$80,$25,$30,$26,$E0,$FF
Pat1                            ; r-pentomino, 5 cells
        .byte $1E,$C0,$21,$80,$22,$80,$26,$80,$FF
Pat2                            ; spaceships, 14 cells
        .byte $08,$08,$0C,$04,$10,$1C,$28,$09,$2C,$10,$30,$11
        .byte $34,$1E,$FF
Pat3                            ; pulsar, 48 cells
        .byte $09,$38,$0A,$70,$11,$42,$12,$84,$15,$42,$16,$84
        .byte $19,$42,$1A,$84,$1D,$38,$1E,$70,$25,$38,$26,$70
        .byte $29,$42,$2A,$84,$2D,$42,$2E,$84,$31,$42,$32,$84
        .byte $39,$38,$3A,$70,$FF
Pat4                            ; pentadecathlon, 12 cells
        .byte $1D,$20,$1E,$20,$21,$D8,$22,$D8,$25,$20,$26,$20
        .byte $FF
Pat5                            ; diehard, 7 cells
        .byte $1E,$20,$21,$30,$25,$20,$26,$70,$FF
Pat6                            ; four gliders, 20 cells
        .byte $04,$10,$07,$10,$08,$08,$0B,$08,$0C,$38,$0F,$38
        .byte $38,$38,$3B,$38,$3C,$08,$3F,$08,$40,$10,$43,$10
        .byte $FF
Pat7                            ; soup, random cells
        .byte $FE
Pat8                            ; blank, 0 cells
        .byte $FF
Pat9                            ; big glider, 5 cells
        .byte $02,$20,$04,$10,$06,$70,$FF
Pat10                            ; big oscillators, 17 cells
        .byte $02,$71,$03,$C0,$04,$03,$05,$80,$09,$18,$0B,$18
        .byte $0D,$06,$0F,$06,$FF
Pat11                            ; big r-pentomino, 5 cells
        .byte $07,$C0,$08,$01,$09,$80,$0B,$80,$FF
Pat12                            ; big soup, random cells
        .byte $FE
Pat13                            ; big blank, 0 cells
        .byte $FF
Pat14                            ; testcard, 66 cells
        .byte $00,$FF,$01,$FF,$02,$FF,$03,$FF,$09,$80,$0E,$80
        .byte $11,$80,$12,$80,$14,$80,$17,$80,$18,$01,$19,$01
        .byte $1E,$01,$1F,$01,$24,$80,$28,$08,$2D,$01,$31,$10
        .byte $36,$10,$3A,$01,$3F,$08,$43,$80,$44,$AA,$45,$55
        .byte $46,$AA,$47,$55,$FF
Pat15                            ; big testcard, 30 cells
        .byte $00,$FF,$01,$FF,$04,$01,$05,$80,$06,$80,$07,$01
        .byte $08,$10,$0B,$08,$10,$AA,$11,$AA,$FF

PatLo   .byte <Pat0,<Pat1,<Pat2,<Pat3,<Pat4,<Pat5,<Pat6,<Pat7,<Pat8,<Pat9,<Pat10,<Pat11,<Pat12,<Pat13,<Pat14,<Pat15
PatHi   .byte >Pat0,>Pat1,>Pat2,>Pat3,>Pat4,>Pat5,>Pat6,>Pat7,>Pat8,>Pat9,>Pat10,>Pat11,>Pat12,>Pat13,>Pat14,>Pat15

; big cells to display bytes: a nibble, each bit doubled. Dbl keeps
; the order (the leftmost cell in bit 7), DblRev reverses it (bit 0)
Dbl     .byte $00,$03,$0C,$0F,$30,$33,$3C,$3F,$C0,$C3,$CC,$CF,$F0,$F3,$FC,$FF
DblRev  .byte $00,$C0,$30,$F0,$0C,$CC,$3C,$FC,$03,$C3,$33,$F3,$0F,$CF,$3F,$FF

; one mask per column, for the cursor
CellMask
        .byte $80,$40,$20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20,$40,$80
        .byte $80,$40,$20,$10,$08,$04,$02,$01
        .byte $01,$02,$04,$08,$10,$20,$40,$80
