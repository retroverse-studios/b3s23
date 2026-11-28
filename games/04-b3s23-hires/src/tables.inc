; tables.inc: made by tools/make_tables.py. Do not edit.

; each column array's offset in the 1K of RAM
OffLo   .byte $00,$51,$A2,$00,$51,$A2,$00,$51,$A2,$00,$51,$A2
OffHi   .byte $00,$00,$00,$01,$01,$01,$02,$02,$02,$03,$03,$03
Mask8   .byte $80,$40,$20,$10,$08,$04,$02,$01

; the starting picture: row, first column, how many, step. $FF ends it.
; The test card if CARD is defined, else the glider gun
Runs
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
