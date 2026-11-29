; fast2.inc: made by tools/make_fast.py. Do not edit.

FNGAMES = 3
FNOPTS = 5

; a row's offset from the grid
FRowOff2
        .byte $B9,$B4,$AF,$AA,$A5,$A0,$9B,$96,$91,$8C,$87,$82
        .byte $7D,$78,$73,$6E,$69,$64,$5F,$5A,$55,$50,$4B,$46
        .byte $41,$3C,$37,$32,$2D,$28,$23,$1E,$19,$14,$0F,$0A
        .byte $05,$00,$BE
; the kernel's index while it draws a row
FRowK
        .byte $7B,$76,$71,$6C,$67,$62,$5D,$58,$53,$4E,$49,$44
        .byte $3F,$3A,$35,$30,$2B,$26,$21,$1C,$17,$12,$0D,$08
        .byte $03,$3F,$3A,$35,$30,$2B,$26,$21,$1C,$17,$12,$0D
        .byte $08,$03
; a column's byte in its row, and its mask
FColByte
        .byte $00,$00,$00,$00,$01,$01,$01,$01,$01,$01,$01,$01,$02,$02,$02,$02,$02,$02,$02,$02
        .byte $03,$03,$03,$03,$03,$03,$03,$03,$04,$04,$04,$04,$04,$04,$04,$04,$00,$00,$00,$00
FColMask
        .byte $10,$20,$40,$80,$80,$40,$20,$10,$08,$04,$02,$01,$01,$02,$04,$08,$10,$20,$40,$80
        .byte $80,$40,$20,$10,$08,$04,$02,$01,$01,$02,$04,$08,$10,$20,$40,$80,$08,$04,$02,$01
; the menu's lines, six characters each, as the low bytes of their glyphs' addresses:
; a line for each game, then one for each value of the setting
FGameWord
        .byte <(Font+50),<(Font+45),<(Font+30),<(Font+60),<(Font+40),<(Font+0)     ; 96X80
        .byte <(Font+50),<(Font+20),<(Font+0),<(Font+60),<(Font+15),<(Font+40)     ; 40X38
        .byte <(Font+50),<(Font+70),<(Font+75),<(Font+80),<(Font+85),<(Font+50)     ; DUEL 
        .byte <(Font+50),<(Font+90),<(Font+50),<(Font+95),<(Font+95),<(Font+95)     ; G ---
        .byte <(Font+50),<(Font+90),<(Font+50),<(Font+5),<(Font+0),<(Font+0)     ; G 100
        .byte <(Font+50),<(Font+90),<(Font+50),<(Font+10),<(Font+0),<(Font+0)     ; G 200
        .byte <(Font+50),<(Font+90),<(Font+50),<(Font+25),<(Font+0),<(Font+0)     ; G 500
        .byte <(Font+50),<(Font+90),<(Font+5),<(Font+0),<(Font+0),<(Font+0)     ; G1000
; where each game is: 0 for this program, or its program's first slice and one.
; $FF for the line that is a setting
FGameSlice .byte 1,0,6,$FF
