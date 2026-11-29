; digits.inc: made by tools/make_tables.py. Do not edit.

; The ten digits and a blank, 3 pixels wide. DigHn is buffer row n of a
; digit in the left half of a byte, DigLn in the right half. Buffer row 0
; is the bottom of the letter.
DigH0   .byte $E0,$E0,$E0,$E0,$20,$E0,$E0,$20,$E0,$E0,$00
DigL0   .byte $0E,$0E,$0E,$0E,$02,$0E,$0E,$02,$0E,$0E,$00
DigH1   .byte $A0,$40,$80,$20,$20,$20,$A0,$20,$A0,$20,$00
DigL1   .byte $0A,$04,$08,$02,$02,$02,$0A,$02,$0A,$02,$00
DigH2   .byte $A0,$40,$E0,$E0,$E0,$E0,$E0,$20,$E0,$E0,$00
DigL2   .byte $0A,$04,$0E,$0E,$0E,$0E,$0E,$02,$0E,$0E,$00
DigH3   .byte $A0,$C0,$20,$20,$A0,$80,$80,$20,$A0,$A0,$00
DigL3   .byte $0A,$0C,$02,$02,$0A,$08,$08,$02,$0A,$0A,$00
DigH4   .byte $E0,$40,$E0,$E0,$A0,$E0,$E0,$E0,$E0,$E0,$00
DigL4   .byte $0E,$04,$0E,$0E,$0A,$0E,$0E,$0E,$0E,$0E,$00
