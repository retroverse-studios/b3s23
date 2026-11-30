; hue.inc: the settings' HUE, for both Life games.
;
; HUE_STEP: A = how many times the colour has changed, 0 to 15, from gen,
; three bytes of BCD, low first: one step every 100, 500 or 1,000
; generations as optH is 1, 2 or 3. X = optH on entry, not 0. {1} is a
; byte of scratch. Past 9,999 generations the count of hundreds starts
; again, so the colours jump once there.
        MAC HUE_STEP
        dex
        beq .h100
        dex
        beq .h500
        lda gen+2               ; 1,000: the thousands, as a BCD byte
        asl
        asl
        asl
        asl
        sta {1}
        lda gen+1
        lsr
        lsr
        lsr
        lsr
        ora {1}
        bpl .bin                ; always: under 80 thousand
.h500   lda gen+1               ; 500: twice the thousands, and 1 more if the
        lsr                     ; hundreds are 5 or more. The shifts come first:
        lsr                     ; they would spoil the carry
        lsr
        and #$1E
        sta {1}
        lda gen+1
        and #$0F
        cmp #5
        lda {1}
        adc #0
        bcc .done               ; always
.h100   lda gen+1               ; 100: the hundreds
.bin    pha                     ; BCD to binary: tens * 10 + units
        and #$F0
        lsr
        sta {1}
        lsr
        lsr
        adc {1}
        sta {1}
        pla
        and #$0F
        adc {1}
.done   and #15
        ENDM

; HUES: the eight colours HUE steps through. No blue: the cursor is blue.
        MAC HUES
        .byte $CA,$1C,$EA,$3A,$4A,$5A,$6A,$AC
        ENDM
