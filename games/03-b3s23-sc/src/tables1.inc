; tables1.inc: made by tools/make_tables.py. Do not edit.

; byte 0 of a row shifted for its neighbours across the wrap: every bit
; moves up one, except that bits 0 and 4 change places
ASwap
        .byte $00,$12,$04,$16,$08,$1A,$0C,$1E,$00,$12,$04,$16,$08,$1A,$0C,$1E
        .byte $21,$33,$25,$37,$29,$3B,$2D,$3F,$21,$33,$25,$37,$29,$3B,$2D,$3F
        .byte $40,$52,$44,$56,$48,$5A,$4C,$5E,$40,$52,$44,$56,$48,$5A,$4C,$5E
        .byte $61,$73,$65,$77,$69,$7B,$6D,$7F,$61,$73,$65,$77,$69,$7B,$6D,$7F
        .byte $80,$92,$84,$96,$88,$9A,$8C,$9E,$80,$92,$84,$96,$88,$9A,$8C,$9E
        .byte $A1,$B3,$A5,$B7,$A9,$BB,$AD,$BF,$A1,$B3,$A5,$B7,$A9,$BB,$AD,$BF
        .byte $C0,$D2,$C4,$D6,$C8,$DA,$CC,$DE,$C0,$D2,$C4,$D6,$C8,$DA,$CC,$DE
        .byte $E1,$F3,$E5,$F7,$E9,$FB,$ED,$FF,$E1,$F3,$E5,$F7,$E9,$FB,$ED,$FF
        .byte $00,$12,$04,$16,$08,$1A,$0C,$1E,$00,$12,$04,$16,$08,$1A,$0C,$1E
        .byte $21,$33,$25,$37,$29,$3B,$2D,$3F,$21,$33,$25,$37,$29,$3B,$2D,$3F
        .byte $40,$52,$44,$56,$48,$5A,$4C,$5E,$40,$52,$44,$56,$48,$5A,$4C,$5E
        .byte $61,$73,$65,$77,$69,$7B,$6D,$7F,$61,$73,$65,$77,$69,$7B,$6D,$7F
        .byte $80,$92,$84,$96,$88,$9A,$8C,$9E,$80,$92,$84,$96,$88,$9A,$8C,$9E
        .byte $A1,$B3,$A5,$B7,$A9,$BB,$AD,$BF,$A1,$B3,$A5,$B7,$A9,$BB,$AD,$BF
        .byte $C0,$D2,$C4,$D6,$C8,$DA,$CC,$DE,$C0,$D2,$C4,$D6,$C8,$DA,$CC,$DE
        .byte $E1,$F3,$E5,$F7,$E9,$FB,$ED,$FF,$E1,$F3,$E5,$F7,$E9,$FB,$ED,$FF

RowOff1
        .byte $7B,$76,$71,$6C,$67,$62,$5D,$58,$53,$4E,$49,$44
        .byte $3F,$3A,$35,$30,$2B,$26,$21,$1C,$17,$12,$0D,$08
        .byte $03,$3C,$37,$32,$2D,$28,$23,$1E,$19,$14,$0F,$0A
        .byte $05,$00,$FB

