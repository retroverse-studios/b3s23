; big.inc: Life on 16 x 9 big cells, for the big-cell patterns.
;
; The state is cg: 9 rows of 2 bytes, the leftmost cell of each byte in
; bit 7. It lives where the small-cell engine keeps ghost, hA and hC,
; which that engine does not need in this mode. Its ghost row follows it.
;
; Like the two-colour engine, it caches nothing: each row's sums come
; from the three rows around it. Each new row waits in cpen and is
; written one row late, so the row below still reads old cells. cpen sits
; in display row 1, which the big-cell kernel never draws.
;
; Each new row is also doubled into the display: big row k becomes small
; display row 2k, which the big-cell kernel draws 18 lines tall. So the
; kernel needs no change but its row height and step.
;
; A generation is 9 units, one a row. The first waits for a frame
; number that is a multiple of 4, which holds the speed to 15 a second.

CROWS           = 9
CW              = 2
CPLANE          = CROWS*CW
cg              = ghost         ; 18 bytes, $C8-$D9
cghost          = cg+CPLANE     ; $DA-$DB
cpen            = grid+4        ; 2 bytes in display row 1

; Scratch names for this engine, inside hB and the temporaries.
cE      = hB
cF      = hB+1
cP      = hB+2
cQ      = hB+3
cT0     = hB+4
cT1     = hB+5
cA      = hB+6
cB      = hB+7
cX      = s0
cU      = tr
cO      = ts
cNew    = tp                    ; 2 bytes: tp, tpr

; CHS {1} {2}: sum each cell of cU with its left and right neighbours.
; cO is the other byte of the row. {1} = this byte's number. Bit 0 of
; each sum goes to {2}, bit 1 is left in A.
        MAC CHS
        lda cO
        lsr                     ; C = the cell left of our bit 7
        IF {1} == 0
        bit SWCHB               ; byte 0: that is column 15, across the wrap
        bvc .+3
        clc                     ; walls: nothing left of column 0
        ENDIF
        lda cU
        ror                     ; every cell's left neighbour
        sta cA
        lda cO
        asl                     ; C = the cell right of our bit 0
        IF {1} == 1
        bit SWCHB               ; byte 1: that is column 0, across the wrap
        bvc .+3
        clc                     ; walls: nothing right of column 15
        ENDIF
        lda cU
        rol                     ; every cell's right neighbour
        sta cB
        eor cA
        sta cX
        eor cU
        sta {2}                 ; bit 0 of left + self + right
        lda cA
        and cB
        sta cA
        lda cX
        and cU
        ora cA                  ; bit 1
        ENDM

; CROWBYTE {1}: the new value of byte {1} of the row at X. Y = the row
; above. The arithmetic is the two-colour engine's, in one colour.
        MAC CROWBYTE
        lda cg+{1},y            ; the row above
        sta cU
        lda cg+1-{1},y
        sta cO
        CHS {1},cE
        sta cP
        lda cg+{1},x            ; this row
        sta cU
        lda cg+1-{1},x
        sta cO
        CHS {1},cT0
        sta cT1
        and cP
        sta cQ
        lda cP
        eor cT1
        sta cP
        lda cT0
        and cE
        sta cF
        lda cE
        eor cT0
        sta cE
        lda cg+CW+{1},x         ; the row below
        sta cU
        lda cg+CW+1-{1},x
        sta cO
        CHS {1},cT0
        sta cT1
        lda cT0
        and cE
        ora cF
        sta cF                  ; carry out of the bit 0 column, worth 2
        lda cE
        eor cT0
        sta cE                  ; bit 0 of T
        lda cT1
        and cF
        sta cT0
        lda cT1
        eor cF
        sta cT1
        eor cP
        sta cF
        lda cQ
        ora cT0
        eor #$ff
        and cF
        and cE
        sta cA                  ; T = 3
        lda cQ
        eor cT0
        sta cB
        lda cF
        eor #$ff
        and cB
        sta cB
        lda cP
        and cT1
        ora cB
        and cg+{1},x            ; T = 4 counts only for a live cell
        sta cB
        lda cE
        eor #$ff
        and cB
        ora cA
        sta cNew+{1}
        ENDM

; BigUnit: one unit of a big-cell generation. Reached from GenUnit.
        SUBROUTINE
BigUnit
        ldx rowoff
        bpl .row
        lda frame               ; a new generation every 4th frame only
        and #3
        beq .start
        rts
.start  lda #0
        sta pop
        bit SWCHB
        bvs .walls
        lda cg                  ; wrapping: old row 0, for row 8 to read
        sta cghost
        lda cg+1
        sta cghost+1
        jmp .r0
.walls  lda #0
        sta cghost
        sta cghost+1
.r0     ldx #0
        stx rowoff
.row    txa                     ; Y = the row above
        bne .mid
        ldy #(CROWS-1)*CW       ; row 0, wrapping: the last row, still old
        bit SWCHB
        bvc .go
        ldy #CPLANE             ; row 0, walls: the empty ghost row
        bne .go
.mid    tay
        dey
        dey
.go     CROWBYTE 0
        CROWBYTE 1
        cpx #0
        beq .first
        lda cpen                ; the row above is finished with
        sta cg-CW,x
        lda cpen+1
        sta cg-CW+1,x
.first  lda cNew
        sta cpen
        lda cNew+1
        sta cpen+1
        lda pop                 ; count the new row, for the sound
        ldy cNew
        clc
        adc PopCnt,y
        ldy cNew+1
        clc
        adc PopCnt,y
        sta pop
        txa                     ; show it: display row 2k is at offset 4X
        asl
        asl
        tay
        ldx cNew
        lda cNew+1
        jsr Double
        ldx rowoff
        inx
        inx
        stx rowoff
        cpx #CPLANE
        bne .rts
        lda cpen                ; the last row
        sta cg+CPLANE-CW
        lda cpen+1
        sta cg+CPLANE-CW+1
        jmp GenDone
.rts    rts

; Double: X = big row byte 0, A = byte 1, Y = a display offset. Writes
; the four display bytes there: big columns 0-3 to the left PF1, 4-7 to
; the left PF2, 8-11 to the right PF2, 12-15 to the right PF1. Uses cU, cO.
        SUBROUTINE
Double
        sta cU
        stx cO
        txa
        lsr
        lsr
        lsr
        lsr
        tax
        lda Dbl,x
        sta grid,y
        lda cO
        and #$0F
        tax
        lda DblRev,x
        sta grid+1,y
        lda cU
        lsr
        lsr
        lsr
        lsr
        tax
        lda Dbl,x
        sta grid+2,y
        lda cU
        and #$0F
        tax
        lda DblRev,x
        sta grid+3,y
        rts

; ShowRow: A = a big row number. Doubles cg's row into the display.
        SUBROUTINE
ShowRow
        asl
        tax                     ; its offset in cg
        asl
        asl
        tay                     ; display row 2k
        lda cg,x
        sta cO
        lda cg+1,x
        ldx cO
        jmp Double
BigCodeEnd
