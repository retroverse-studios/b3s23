; quad3.inc: the four-colour game's counts, in the spare room of slice 3,
; where the table of bit counts is.

; QStep: Qphase 2 to 5 count ten bytes of the board each.
        SUBROUTINE
QStep   lda Qphase
        cmp #2
        bne .part
        lda #0
        sta Qi
        sta Qcnt
        sta Qcnt+1
        sta Qcnt+2
        sta Qcnt+3
.part   lda #10
        sta Dq
.b      ldx Qi
        bit PAGE0+2
        lda Dred,x
        sta De                  ; bit 0 set
        lda Dblue,x
        sta Df                  ; bit 0 clear
        bit PAGE0+3
        lda Dred,x
        sta Dp                  ; bit 1 set
        lda Dblue,x             ; bit 1 clear
        and Df                  ; colour 0: neither
        tay
        lda Qcnt
        clc
        adc FPopCnt,y
        sta Qcnt
        lda Dblue,x             ; colour 1: bit 0 only
        and De
        tay
        lda Qcnt+1
        clc
        adc FPopCnt,y
        sta Qcnt+1
        lda Df                  ; colour 2: bit 1 only
        and Dp
        tay
        lda Qcnt+2
        clc
        adc FPopCnt,y
        sta Qcnt+2
        lda De                  ; colour 3: both
        and Dp
        tay
        lda Qcnt+3
        clc
        adc FPopCnt,y
        sta Qcnt+3
        inc Qi
        dec Dq
        bne .b
        inc Qphase
        rts
