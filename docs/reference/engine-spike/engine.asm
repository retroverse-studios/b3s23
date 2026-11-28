; Bit-parallel Life engine. A measured spike, not a game.
;
; 32 x 18 cells in the console's own 128 bytes of RAM. The grid is updated
; in place, one row at a time, eight cells per logical operation.
;
; The left difficulty switch chooses the edges. B: the grid wraps, left to
; right and top to bottom. A: the edges are walls, and nothing lives beyond
; them. The switch is read as the engine runs and costs no RAM.
;
; The grid is stored the way the reflected playfield wants it, four bytes
; to a row: PF1 left, PF2 left, PF2 right, PF1 right. Bit order therefore
; alternates from byte to byte: byte 0 and byte 2 have their leftmost cell
; in bit 7, byte 1 and byte 3 have it in bit 0. That is convenient. Where
; two bytes meet, the two cells that touch always have the same bit number:
; bit 0 meets bit 0 between bytes 0|1 and 2|3, bit 7 meets bit 7 between
; bytes 1|2 and 3|0 (the wrap).
;
; Method. For each row keep two bytes per grid byte: bit 0 and bit 1 of
; "this cell plus its left and right neighbour" (0 to 3). The nine-cell
; total T for a cell is then the sum of three of those, from the row above,
; the row itself and the row below. The rule in terms of T, which counts
; the cell itself, is: alive next time if T = 3, or if T = 4 and alive now.
;
; Documented opcodes only.

        processor 6502

SWCHB   = $0282                 ; bit 6 = left difficulty, set at A

ROWS    = 18
W       = 4
GRIDSZ  = ROWS*W

        SEG.U ram
        ORG $80
grid    ds GRIDSZ       ; the cells
ghost   ds W            ; a copy of old row 0, read as "row 18" by the last row
hA      ds 8            ; sums for the row above: bit 0 (4 bytes), bit 1 (4 bytes)
hC      ds 8            ; sums for this row
hB      ds 8            ; sums for the row below
s0      ds 1
tr      ds 1
ts      ds 1
tp      ds 1
tpr     ds 1
t1      ds 1
tq      ds 1
rowoff  ds 1
ramtop  = .

; hsum temps share combine's, the two never run at once
tA      = t1
tX      = tq

        SEG code
        ORG $F000

; {1} = byte in the row, {2} = the byte whose bit 0 touches ours,
; {3} = the byte whose bit 7 touches ours, {4} = 1 if our bit 7 is the edge
; of the screen. X = offset of the row.
        MAC HSUM
        lda grid+{2},x
        lsr                     ; carry = the cell beyond our bit 0
        lda grid+{1},x
        rol                     ; every cell's neighbour on one side
        sta tA
        lda grid+{3},x
        asl                     ; carry = the cell beyond our bit 7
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

; {1} = byte in the row. X = offset of the row. Writes the new byte in place.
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
        tay                     ; q
        lda hA+4+{1}
        eor hC+4+{1}
        sta tp
        eor tr
        sta tpr                 ; p^r
        tya
        ora ts
        eor #$ff
        and tpr                 ; exactly one "2": with s0 set, T = 3
        and s0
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
        ora tq                  ; exactly two "2"s: with s0 clear, T = 4
        and grid+{1},x          ; T = 4 only counts for a live cell
        sta tq
        lda s0
        eor #$ff
        and tq
        ora t1
        sta grid+{1},x
        ENDM

; hB := sums for the row at offset X
hsum    SUBROUTINE
        HSUM 0,1,3,1
        HSUM 1,0,2,0
        HSUM 2,3,1,0
        HSUM 3,2,0,1
        rts

; One generation.
step    SUBROUTINE
        bit SWCHB
        bvs .walls
        ldx #W-1
.g      lda grid,x              ; keep old row 0 for the last row to read
        sta ghost,x
        dex
        bpl .g
        ldx #(ROWS-1)*W
        jsr hsum                ; sums of the old last row are "above" row 0
        ldx #7
.a      lda hB,x
        sta hA,x
        dex
        bpl .a
        bmi .first
.walls  lda #0                  ; nothing above row 0, nothing below the last row
        ldx #W-1
.z      sta ghost,x
        dex
        bpl .z
        ldx #7
.y      sta hA,x
        dex
        bpl .y
.first  ldx #0
        jsr hsum
        ldx #7
.c      lda hB,x
        sta hC,x
        dex
        bpl .c
        ldx #0
rowloop stx rowoff
        txa
        clc
        adc #W
        tax
        jsr hsum                ; row below is still old. Row 18 is the ghost
onerow  ldx rowoff
        COMBINE 0
        COMBINE 1
        COMBINE 2
        COMBINE 3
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
        tax
        cpx #GRIDSZ
        beq .done
        jmp rowloop
.done   rts

entry   jsr step
done    jmp done

reset   jmp reset

        echo "engine code bytes:", [entry - hsum]d
        echo "engine ram bytes:", [ramtop - grid]d

        ORG $FFFC
        .word reset
        .word reset
