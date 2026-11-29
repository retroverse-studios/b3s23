; setuptab.inc: made by tools/make_setup.py. Do not edit.

SROWS = 4
SPOLLED = 149

; the four rows as they start: six characters each, as the low bytes of their glyphs' addresses
STemplate .byte <(SFont+65),<(SFont+70),<(SFont+75),<(SFont+60),<(SFont+60),<(SFont+60)   ; GEN---
         .byte <(SFont+80),<(SFont+70),<(SFont+85),<(SFont+85),<(SFont+5),<(SFont+0)   ; CELL10
         .byte <(SFont+90),<(SFont+95),<(SFont+0),<(SFont+100),<(SFont+50),<(SFont+15)   ; DROP 3
         .byte <(SFont+50),<(SFont+90),<(SFont+0),<(SFont+75),<(SFont+70),<(SFont+50)   ;  DONE 

; each slider: its greatest value, and how many of the polled lines one step of the dial is
SMax    .byte 5,6,9
SStep   .byte 24,21,14

; where each slider's value goes in its row, how many characters, and where its words start below
SValAt  .byte 3,10,17
SValLen .byte 3,2,1
SWordAt .byte 0,18,32
SWords
        .byte <(SFont+60),<(SFont+60),<(SFont+60),<(SFont+5),<(SFont+0),<(SFont+0)
        .byte <(SFont+10),<(SFont+0),<(SFont+0),<(SFont+15),<(SFont+0),<(SFont+0)
        .byte <(SFont+25),<(SFont+0),<(SFont+0),<(SFont+40),<(SFont+0),<(SFont+0)
        .byte <(SFont+50),<(SFont+25),<(SFont+50),<(SFont+30),<(SFont+50),<(SFont+40)
        .byte <(SFont+5),<(SFont+0),<(SFont+5),<(SFont+10),<(SFont+5),<(SFont+25)
        .byte <(SFont+10),<(SFont+0),<(SFont+0),<(SFont+5),<(SFont+10),<(SFont+15)
        .byte <(SFont+20),<(SFont+25),<(SFont+30),<(SFont+35),<(SFont+40),<(SFont+45)

; each slider's bar, out of 8, for each value: where each slider's start, then the lengths as PF2 bytes
SFillAt .byte 0,6,13
SFills  .byte $00,$C0,$E0,$F8,$FC,$FF,$80,$C0,$E0,$F0,$FC,$FE,$FF,$00,$80,$C0,$E0,$F0,$F8,$FC,$FE,$FF,$FF
