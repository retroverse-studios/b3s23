; fastengine.inc: one generation of Life on 40 by 38, in slice 3.
;
; The method is cartridge 1's: for each row, two bits per cell hold "this
; cell plus its left and right neighbours", three rows of those add up to
; every cell's nine-cell total T, and a cell lives next time if T = 3, or
; if T = 4 and it is alive now. The grid is updated in place.
;
; A row is 5 bytes, in the order tools/make_fast.py describes. Bytes 1 to
; 4 meet their neighbours bit 0 to bit 0 or bit 7 to bit 7. Byte 0 holds
; both ends of the row, columns 0-3 in its high half and 36-39 in its low
; half, so it has code of its own.
;
; The grid is in RAM page 1, read at FG_R and written at FG_W. X is a
; row's offset from the grid.
;
; A generation is 39 units: a start, then one a row. Between units the
; engine needs the grid, the ghost row, hA, hC and row.
;
; The left difficulty switch chooses the edges, read as the engine runs.
;
; The settings' RULE can choose a rule other than Life. Then FRule, in
; fastrule.inc, works out each row in place of COMBINE: it is slower, so
; a unit then needs FRUNIT_TICKS. The title's logo always runs by Life.

; HSUM: {1} = the row's base, {2} = the byte, {3} = the byte whose bit 0
; touches ours, {4} = the byte whose bit 7 touches ours. X = the row.
        MAC HSUM
        lda {1}+{3},x
        lsr
        lda {1}+{2},x
        rol
        sta tA
        lda {1}+{4},x
        asl
        lda {1}+{2},x
        ror
        HTAIL {1},{2}
        ENDM

; HTAIL: A = one neighbour of every cell, tA = the other. Leaves the sums.
        MAC HTAIL
        tay
        eor tA
        sta tX
        eor {1}+{2},x
        sta hB+{2}              ; bit 0 of left + self + right
        tya
        and tA
        sta tA
        lda tX
        and {1}+{2},x
        ora tA
        sta hB+FW+{2}            ; bit 1
        ENDM

; HSUM4: byte 4. Its bit 7 is column 35, whose right neighbour is column
; 36, bit 3 of byte 0.
        MAC HSUM4
        lda {1}+3,x
        lsr
        lda {1}+4,x
        rol
        sta tA
        lda {1}+0,x
        and #$08
        cmp #$08                ; C = column 36
        lda {1}+4,x
        ror
        HTAIL {1},4
        ENDM

; HSUM0: byte 0. Shifting it up moves every cell to its neighbour, except
; that bit 3 must not reach bit 4 and the two ends of the row, bits 0 and
; 4, pass to each other: ASwap does that, and walls take those two away.
; Shifting it down needs column 4 in bit 7 and column 35 in bit 3.
        MAC HSUM0
        lda {1}+0,x
        tay
        lda FASwap,y
        bit SWCHB
        bvc .wrap
        and #$EE                ; walls: nothing beyond columns 0 and 39
.wrap   sta tA
        tya
        lsr
        and #$77
        sta tX
        lda {1}+1,x
        and #$80                ; column 4
        ora tX
        sta tX
        lda {1}+4,x
        bpl .no
        lda tX
        ora #$08                ; column 35
        sta tX
.no     lda tX
        HTAIL {1},0
        ENDM

; COMBINE: {1} = where to read the row, {2} = where to write it, {3} = the
; byte. X = the row.
        MAC COMBINE
        lda hA+{3}
        eor hC+{3}
        tay
        eor hB+{3}
        sta s0                  ; bit 0 of T
        tya
        and hB+{3}
        sta t1
        lda hA+{3}
        and hC+{3}
        ora t1                  ; carry out of the bit 0 column, worth 2
        tay
        eor hB+FW+{3}
        sta tr
        tya
        and hB+FW+{3}
        sta ts
        lda hA+FW+{3}
        and hC+FW+{3}
        tay
        lda hA+FW+{3}
        eor hC+FW+{3}
        sta tp
        eor tr
        sta tpr
        tya
        ora ts
        eor #$ff
        and tpr                 ; exactly one "2"
        and s0                  ; with bit 0 set: T = 3
        sta t1
        tya
        eor ts
        sta tq
        lda tpr
        eor #$ff
        and tq
        sta tq
        lda tp
        and tr
        ora tq                  ; exactly two "2"s
        and {1}+{3},x           ; T = 4 counts only for a live cell
        sta tq
        lda s0
        eor #$ff
        and tq
        ora t1
        sta {2}+{3},x
        ENDM

; POPROW: add the row's cells to pop. {1} = where to read the row.
        MAC POPROW
        lda pop
K       SET 0
        REPEAT FW
        ldy {1}+K,x
        clc
        adc FPopCnt,y
K       SET K+1
        REPEND
        sta pop
        ENDM

; hB := the sums of the row at X. X = FGHOST is the ghost row.
        SUBROUTINE
FHSum
        HSUM0 FG_R
        HSUM FG_R,1,2,0
        HSUM FG_R,2,1,3
        HSUM FG_R,3,4,2
        HSUM4 FG_R
        rts

; FGenStart: the first unit of a generation.
        SUBROUTINE
FGenStart
        jsr FRuleNow            ; the rule, for the whole generation
        sta frule
        lda #0
        sta pop
        bit SWCHB
        bvs .walls
        ldx #FW-1
.g      lda FG_R+FROW0,x        ; old row 0, for the last row to read
        sta FG_W+FGHOST,x
        dex
        bpl .g
        ldx #0                  ; the old last row is "above" row 0
        jsr FHSum
        ldx #2*FW-1
.a      lda hB,x
        sta hA,x
        dex
        bpl .a
        bmi .first
.walls  lda #0                  ; nothing above row 0 or below row 37
        ldx #FW-1
.z      sta FG_W+FGHOST,x
        dex
        bpl .z
        ldx #2*FW-1
.y      sta hA,x
        dex
        bpl .y
.first  ldx #FROW0
        jsr FHSum
        ldx #2*FW-1
.c      lda hB,x
        sta hC,x
        dex
        bpl .c
        lda #0
        sta row
        rts

; FGenUnit: one unit.
        SUBROUTINE
.rule   jsr FRule               ; a rule other than Life: here, where Life's
        jmp .pop                ; way past it costs one untaken branch
FGenUnit
        ldy row
        bpl .unit
        jmp FGenStart
.unit   ldx FRowOff3+1,y        ; the row below, still old. Row 38 is the ghost
        jsr FHSum
        ldy row
        ldx FRowOff3,y
        lda frule
        bne .rule
        COMBINE FG_R,FG_W,0
        COMBINE FG_R,FG_W,1
        COMBINE FG_R,FG_W,2
        COMBINE FG_R,FG_W,3
        COMBINE FG_R,FG_W,4
.pop    POPROW FG_R
I       SET 0
        REPEAT 2*FW
        lda hC+I
        sta hA+I
        lda hB+I
        sta hC+I
I       SET I+1
        REPEND
        inc row
        lda row
        cmp #FROWS
        beq .done
        rts
.done   lda #$FF                ; the generation is done
        sta row
        sed
        clc
        lda gen
        adc #1
        sta gen
        lda gen+1
        adc #0
        sta gen+1
        lda gen+2
        adc #0
        sta gen+2
        cld
        lda pop                 ; a note from the population
        and #7
        tay
        lda FNotes,y
        sta AUDF0
        lda #12
        sta AUDC0
        lda #FNOTE_VOL
        sta sndVol
        lda state
        cmp #ST_RUNONE
        beq .stop
        cmp #ST_RUN             ; the menu's setting: stop at so many generations.
        bne .rts                ; Not the title's show, which has its own length
        ldx opt
        beq .rts
        lda gen
        ora gen+2
        bne .rts
        lda gen+1
        cmp FGenLim-1,x
        bne .rts
.stop   lda #ST_EDIT
        sta state
.rts    rts
FGenUnitEnd
; the setting's limits: hundreds of generations, in BCD
FGenLim .byte $01,$02,$03,$05,$08

; one note per population, mod 8: A3 C4 D4 E4 A4 C5 D5 E5 on AUDC 12
FNotes  .byte 23,19,17,15,11,9,8,7

