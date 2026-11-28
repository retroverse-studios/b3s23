; engine.inc: one generation of Life on 32 x 18, cut into slices.
;
; The method is docs/reference/engine-spike/engine.asm, unchanged in its
; arithmetic. What is new is the cutting: a generation is 19 units, a
; start and 18 rows, and GenUnit does one unit per call. Between units
; everything the engine needs lives in grid, ghost, hA, hC and rowoff.
; hB and the temporaries are free for other code until the next unit.
;
; rowoff is $FF between generations, then the offset of the next row to
; work out: 0, 4 ... 68.
;
; The left difficulty switch chooses the edges, read as the engine runs.
; B: the grid wraps. A: the edges are walls.
;
; The grid is updated in place, a row at a time. While a generation is
; under way the rows above rowoff are new and the rest are old, and the
; kernel shows them as they are.

; {1} = byte in the row, {2} = the byte whose bit 0 touches ours,
; {3} = the byte whose bit 7 touches ours, {4} = 1 if our bit 7 is the
; edge of the screen. X = offset of the row. Leaves the row's sums in hB.
        MAC HSUM
        lda grid+{2},x
        lsr                     ; C = the cell beyond our bit 0
        lda grid+{1},x
        rol                     ; every cell's neighbour on one side
        sta tA
        lda grid+{3},x
        asl                     ; C = the cell beyond our bit 7
        IF {4}
        bit SWCHB
        bvc .wrap
        clc                     ; walls: nothing beyond the edge
.wrap
        ENDIF
        lda grid+{1},x
        ror                     ; every cell's neighbour on the other side
        tay
        eor tA
        sta tX
        eor grid+{1},x
        sta hB+{1}              ; bit 0 of left + self + right
        tya
        and tA
        sta tA
        lda tX
        and grid+{1},x
        ora tA
        sta hB+4+{1}            ; bit 1 of left + self + right
        ENDM

; {1} = byte in the row. X = offset of the row. Writes the new byte in
; place. T is the nine-cell total: alive next if T = 3, or T = 4 and alive.
        MAC COMBINE
        lda hA+{1}
        eor hC+{1}
        tay
        eor hB+{1}
        sta s0                  ; bit 0 of T
        tya
        and hB+{1}
        sta t1
        lda hA+{1}
        and hC+{1}
        ora t1                  ; carry out of the bit 0 column, worth 2
        tay
        eor hB+4+{1}
        sta tr
        tya
        and hB+4+{1}
        sta ts
        lda hA+4+{1}
        and hC+4+{1}
        tay
        lda hA+4+{1}
        eor hC+4+{1}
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
        and grid+{1},x          ; T = 4 counts only for a live cell
        sta tq
        lda s0
        eor #$ff
        and tq
        ora t1
        sta grid+{1},x
        ENDM

; hB := sums for the row at offset X
        SUBROUTINE
HSum
        HSUM 0,1,3,1
        HSUM 1,0,2,0
        HSUM 2,3,1,0
        HSUM 3,2,0,1
        rts

; GenStart: the first unit of a generation.
        SUBROUTINE
GenStart
        lda #0
        sta pop
        bit SWCHB
        bvs .walls
        ldx #W-1
.g      lda grid,x              ; old row 0, for the last row to read
        sta ghost,x
        dex
        bpl .g
        ldx #(ROWS-1)*W
        jsr HSum                ; the old last row is "above" row 0
        ldx #7
.a      lda hB,x
        sta hA,x
        dex
        bpl .a
        bmi .first
.walls  lda #0                  ; nothing above row 0 or below row 17
        ldx #W-1
.z      sta ghost,x
        dex
        bpl .z
        ldx #7
.y      sta hA,x
        dex
        bpl .y
.first  ldx #0
        jsr HSum
        ldx #7
.c      lda hB,x
        sta hC,x
        dex
        bpl .c
        lda #0
        sta rowoff
        rts

; GenUnit: one unit. The row is done inline, so the stack goes only two
; calls deep: GenUnit, then HSum.
        SUBROUTINE
GenUnit
        lda mode
        beq .small
        jmp BigUnit
.small  lda rowoff
        bpl .row
        jmp GenStart
.row    clc
        adc #W
        tax
        jsr HSum                ; the row below, still old. Row 18 is ghost
        ldx rowoff
        COMBINE 0
        COMBINE 1
        COMBINE 2
        COMBINE 3
        lda pop                 ; count the new row's cells, for the sound
        ldy grid+0,x
        clc
        adc PopCnt,y
        ldy grid+1,x
        clc
        adc PopCnt,y
        ldy grid+2,x
        clc
        adc PopCnt,y
        ldy grid+3,x
        clc
        adc PopCnt,y
        sta pop
I       SET 0
        REPEAT 8
        lda hC+I
        sta hA+I
        lda hB+I
        sta hC+I
I       SET I+1
        REPEND
        txa
        clc
        adc #W
        sta rowoff
        cmp #GRIDSZ
        bne .rts
GenDone                         ; the generation is done; BigUnit ends here too
        lda #$FF
        sta rowoff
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
