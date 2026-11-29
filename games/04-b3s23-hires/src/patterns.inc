; patterns.inc: made by tools/make_tables.py. Do not edit.

NPAT    = 9

; where each pattern's runs are, its name, and whether it is soup
PatLo   .byte <Pat0,<Pat1,<Pat2,<Pat3,<Pat4,<Pat5,<Pat6,<Pat7,<Pat8
PatHi   .byte >Pat0,>Pat1,>Pat2,>Pat3,>Pat4,>Pat5,>Pat6,>Pat7,>Pat8
NameLo  .byte <Name0,<Name1,<Name2,<Name3,<Name4,<Name5,<Name6,<Name7,<Name8
NameHi  .byte >Name0,>Name1,>Name2,>Name3,>Name4,>Name5,>Name6,>Name7,>Name8
PatKind .byte 0,0,0,0,0,0,0,1,0

; runs: row, first column, how many, step. $FF ends a pattern.
Pat0                            ; glider gun
        IFCONST CARD
        .byte 0,0,96,1
        .byte 79,0,96,1
        .byte 20,0,48,2
        .byte 22,1,48,2
        .byte 13,0,2,95
        .byte 2,7,2,1
        .byte 3,15,2,1
        .byte 4,23,2,1
        .byte 5,31,2,1
        .byte 6,39,2,1
        .byte 7,47,2,1
        .byte 8,55,2,1
        .byte 9,63,2,1
        .byte 10,71,2,1
        .byte 11,79,2,1
        .byte 12,87,2,1
        .byte 40,0,1,1
        .byte 41,0,1,1
        .byte 42,0,1,1
        .byte 43,0,1,1
        .byte 44,0,1,1
        .byte 45,0,1,1
        .byte 46,0,1,1
        .byte 47,0,1,1
        .byte 48,0,1,1
        .byte 49,0,1,1
        .byte 40,95,1,1
        .byte 41,95,1,1
        .byte 42,95,1,1
        .byte 43,95,1,1
        .byte 44,95,1,1
        .byte 45,95,1,1
        .byte 46,95,1,1
        .byte 47,95,1,1
        .byte 48,95,1,1
        .byte 49,95,1,1
        .byte 60,40,1,1
        .byte 61,41,1,1
        .byte 62,42,1,1
        .byte 63,43,1,1
        .byte 64,44,1,1
        .byte 65,45,1,1
        .byte 66,46,1,1
        .byte 67,47,1,1
        ELSE
        .byte 6,30,1,1
        .byte 7,28,1,1
        .byte 7,30,1,1
        .byte 8,18,2,1
        .byte 8,26,2,1
        .byte 8,40,2,1
        .byte 9,17,1,1
        .byte 9,21,1,1
        .byte 9,26,2,1
        .byte 9,40,2,1
        .byte 10,6,2,1
        .byte 10,16,1,1
        .byte 10,22,1,1
        .byte 10,26,2,1
        .byte 11,6,2,1
        .byte 11,16,1,1
        .byte 11,20,1,1
        .byte 11,22,2,1
        .byte 11,28,1,1
        .byte 11,30,1,1
        .byte 12,16,1,1
        .byte 12,22,1,1
        .byte 12,30,1,1
        .byte 13,17,1,1
        .byte 13,21,1,1
        .byte 14,18,2,1
        ENDIF
        .byte $FF
Pat1                            ; acorn
        .byte 38,45,1,1
        .byte 39,47,1,1
        .byte 40,44,2,1
        .byte 40,48,3,1
        .byte $FF
Pat2                            ; r-pentomino
        .byte 38,47,2,1
        .byte 39,46,2,1
        .byte 40,47,1,1
        .byte $FF
Pat3                            ; spaceships
        .byte 8,7,1,1
        .byte 9,8,1,1
        .byte 10,6,3,1
        .byte 24,7,4,1
        .byte 25,6,1,1
        .byte 25,10,1,1
        .byte 26,10,1,1
        .byte 27,6,1,1
        .byte 27,9,1,1
        .byte 40,7,5,1
        .byte 41,6,1,1
        .byte 41,11,1,1
        .byte 42,11,1,1
        .byte 43,6,1,1
        .byte 43,10,1,1
        .byte 44,8,1,1
        .byte 56,7,6,1
        .byte 57,6,1,1
        .byte 57,12,1,1
        .byte 58,12,1,1
        .byte 59,6,1,1
        .byte 59,11,1,1
        .byte 60,8,2,1
        .byte $FF
Pat4                            ; oscillators
        .byte 12,22,3,1
        .byte 12,28,3,1
        .byte 14,20,1,1
        .byte 14,25,1,1
        .byte 14,27,1,1
        .byte 14,32,1,1
        .byte 15,20,1,1
        .byte 15,25,1,1
        .byte 15,27,1,1
        .byte 15,32,1,1
        .byte 16,20,1,1
        .byte 16,25,1,1
        .byte 16,27,1,1
        .byte 16,32,1,1
        .byte 16,62,1,1
        .byte 16,67,1,1
        .byte 17,22,3,1
        .byte 17,28,3,1
        .byte 17,60,2,1
        .byte 17,63,4,1
        .byte 17,68,2,1
        .byte 18,62,1,1
        .byte 18,67,1,1
        .byte 19,22,3,1
        .byte 19,28,3,1
        .byte 20,20,1,1
        .byte 20,25,1,1
        .byte 20,27,1,1
        .byte 20,32,1,1
        .byte 21,20,1,1
        .byte 21,25,1,1
        .byte 21,27,1,1
        .byte 21,32,1,1
        .byte 22,20,1,1
        .byte 22,25,1,1
        .byte 22,27,1,1
        .byte 22,32,1,1
        .byte 24,22,3,1
        .byte 24,28,3,1
        .byte 48,66,2,1
        .byte 49,45,3,1
        .byte 49,66,2,1
        .byte 50,22,3,1
        .byte 50,44,3,1
        .byte 50,68,2,1
        .byte 51,68,2,1
        .byte $FF
Pat5                            ; diehard
        .byte 38,50,1,1
        .byte 39,44,2,1
        .byte 40,45,1,1
        .byte 40,49,3,1
        .byte $FF
Pat6                            ; infinite row
        .byte 40,28,8,1
        .byte 40,37,5,1
        .byte 40,45,3,1
        .byte 40,54,7,1
        .byte 40,62,5,1
        .byte $FF
Pat7                            ; soup
        .byte $FF
Pat8                            ; blank
        .byte $FF

; names, as the status line stores them
Name0
        IFCONST CARD
        .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
        ELSE
        .byte $6E,$A8,$A8,$88,$68,$EC,$4A,$4A,$4A,$EC,$EA,$8A,$CC,$8A,$EC
        .byte $06,$0A,$0A,$08,$06,$EA,$AA,$AA,$AA,$AC,$00,$00,$00,$00,$00
        ENDIF
Name1
        .byte $A6,$A8,$E8,$A8,$46,$4A,$AA,$AC,$AA,$4C,$A0,$A0,$A0,$A0,$C0
        .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
Name2
        .byte $A0,$A0,$CE,$A0,$C0,$8E,$88,$CC,$A8,$CE,$A4,$A4,$A4,$A4,$CE
        .byte $4A,$AA,$AE,$AE,$4A,$EA,$4A,$4A,$4A,$EC,$40,$A0,$A0,$A0,$40
Name3
        .byte $C8,$28,$4C,$8A,$6C,$A6,$A8,$E8,$A8,$46,$EC,$82,$C4,$88,$E6
        .byte $AE,$A4,$E4,$A4,$AE,$8C,$82,$C4,$A8,$C6,$00,$00,$00,$00,$00
Name4
        .byte $4C,$A2,$A4,$A8,$46,$6E,$84,$84,$84,$6E,$EE,$88,$88,$88,$88
        .byte $A4,$A4,$E4,$A4,$4E,$4A,$AA,$AC,$AA,$4C,$C0,$20,$40,$80,$60
Name5
        .byte $CE,$A4,$A4,$A4,$CE,$EA,$8A,$CE,$8A,$EA,$AA,$AA,$EC,$AA,$4C
        .byte $C0,$A0,$A0,$A0,$C0,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
Name6
        .byte $EA,$4A,$4A,$4A,$EC,$8E,$84,$C4,$84,$EE,$AE,$A4,$A4,$A4,$CE
        .byte $4E,$48,$4C,$48,$EE,$0A,$0A,$0C,$0A,$0C,$4A,$AE,$AE,$AA,$4A
Name7
        .byte $C4,$2A,$4A,$8A,$64,$E8,$A8,$AC,$AA,$AC,$00,$00,$00,$00,$00
        .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00
Name8
        .byte $CE,$A8,$C8,$A8,$C8,$AA,$AA,$EA,$AA,$4C,$A0,$A0,$C0,$A0,$A0
        .byte $00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00,$00

; 256 bytes of noise for the soup
Noise
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
        .byte $47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47,$47
