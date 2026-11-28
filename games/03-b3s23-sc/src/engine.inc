; engine.inc: one generation of Life on 40 x 38, in bank 1.
;
; The method is cartridge 1's: for each row, two bits per cell hold "this
; cell plus its left and right neighbours", three rows of those add up to
; every cell's nine-cell total T, and a cell lives next time if T = 3, or
; if T = 4 and it is alive now. The grid is updated in place.
;
; What is new here:
;
; - A row is 5 bytes, in the order tools/make_tables.py describes. Bytes
;   1 to 4 meet their neighbours bit 0 to bit 0 or bit 7 to bit 7, as in
;   cartridge 1. Byte 0 holds both ends of the row, columns 0-3 in its high
;   half and 36-39 in its low half, so it has code of its own.
; - Rows 0-24 are in the Superchip and rows 25-37 in the console's RAM.
;   Every routine touches one row, so there are two copies of each: one
;   reading the Superchip at scR and writing it at scW, one using zgrid.
;
; A generation is 39 units: a start, then one a row. Between units the
; engine needs the grid, ghost, hA, hC and row.
;
; The left difficulty switch chooses the edges, read as the engine runs.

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
        sta hB+W+{2}            ; bit 1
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
        lda ASwap,y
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
        eor hB+W+{3}
        sta tr
        tya
        and hB+W+{3}
        sta ts
        lda hA+W+{3}
        and hC+W+{3}
        tay
        lda hA+W+{3}
        eor hC+W+{3}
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
        REPEAT W
        ldy {1}+K,x
        clc
        adc PopCnt,y
K       SET K+1
        REPEND
        sta pop
        ENDM

; hB := the sums of the Superchip row at X
        SUBROUTINE
HSumSC
        HSUM0 scR
        HSUM scR,1,2,0
        HSUM scR,2,1,3
        HSUM scR,3,4,2
        HSUM4 scR
        rts

; hB := the sums of the zgrid row at X. X = 251 is the ghost row.
        SUBROUTINE
HSumZP
        HSUM0 zgrid
        HSUM zgrid,1,2,0
        HSUM zgrid,2,1,3
        HSUM zgrid,3,4,2
        HSUM4 zgrid
        rts

; GenStart: the first unit of a generation.
        SUBROUTINE
GenStart
        lda #0
        sta pop
        bit SWCHB
        bvs .walls
        ldx #W-1
.g      lda scR+ROW0,x          ; old row 0, for the last row to read
        sta ghost,x
        dex
        bpl .g
        ldx #0                  ; the old last row is "above" row 0
        jsr HSumZP
        ldx #2*W-1
.a      lda hB,x
        sta hA,x
        dex
        bpl .a
        bmi .first
.walls  lda #0                  ; nothing above row 0 or below row 37
        ldx #W-1
.z      sta ghost,x
        dex
        bpl .z
        ldx #2*W-1
.y      sta hA,x
        dex
        bpl .y
.first  ldx #ROW0
        jsr HSumSC
        ldx #2*W-1
.c      lda hB,x
        sta hC,x
        dex
        bpl .c
        lda #0
        sta row
        rts

; GenUnit: one unit.
        SUBROUTINE
GenUnit
        ldy row
        bpl .unit
        jmp GenStart
.unit   iny                     ; the row below, still old. Row 38 is the ghost
        ldx RowOff1,y
        cpy #SCROWS
        bcs .belowZ
        jsr HSumSC
        jmp .comb
.belowZ jsr HSumZP
.comb   ldy row
        ldx RowOff1,y
        cpy #SCROWS
        bcc .sc
        jmp .zp
.sc     COMBINE scR,scW,0
        COMBINE scR,scW,1
        COMBINE scR,scW,2
        COMBINE scR,scW,3
        COMBINE scR,scW,4
        POPROW scR
        jmp .rot
.zp     COMBINE zgrid,zgrid,0
        COMBINE zgrid,zgrid,1
        COMBINE zgrid,zgrid,2
        COMBINE zgrid,zgrid,3
        COMBINE zgrid,zgrid,4
        POPROW zgrid
.rot
I       SET 0
        REPEAT 2*W
        lda hC+I
        sta hA+I
        lda hB+I
        sta hC+I
I       SET I+1
        REPEND
        inc row
        lda row
        cmp #ROWS
        beq .done
        rts
.done   lda #$FF                ; the generation is done
        sta row
        sed
        clc
        lda scR+GEN
        adc #1
        sta scW+GEN
        lda scR+GEN+1
        adc #0
        sta scW+GEN+1
        lda scR+GEN+2
        adc #0
        sta scW+GEN+2
        cld
        lda pop                 ; a note from the population
        and #7
        tay
        lda Notes,y
        sta AUDF0
        lda #12
        sta AUDC0
        lda #NOTE_VOL
        sta sndVol
        lda state
        cmp #ST_RUNONE
        bne .rts
        lda #ST_EDIT
        sta state
.rts    rts
GenUnitEnd

; one note per population, mod 8: A3 C4 D4 E4 A4 C5 D5 E5 on AUDC 12
Notes   .byte 23,19,17,15,11,9,8,7
