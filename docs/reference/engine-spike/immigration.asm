; Two-colour Life for a plain console. A measured spike, not a game.
;
; The rule is Immigration, from 1971. Cells live and die exactly as in
; Life. A cell that is born takes the colour that two or more of its three
; parents have. A cell that survives keeps its colour.
;
; 16 x 20 cells, a red plane and a blue plane, in the console's own 128
; bytes of RAM. Each row is two bytes: PF2 on the left of the screen and
; PF2 on the right, in a reflected playfield. So byte 0 has its leftmost
; cell in bit 0 and byte 1 has it in bit 7. The two bytes meet bit 7 to
; bit 7 in the middle of the board, and bit 0 to bit 0 across the wrap.
;
; RAM is the scarce thing here and time is not, so nothing is cached. Each
; byte's sums are worked out from the three rows around it every time. The
; new row is held back and written one row late, so that the row below
; still reads old cells.
;
; The left difficulty switch chooses the edges. B: the board wraps. A: the
; edges are walls. The switch is read as the engine runs and costs no RAM.
;
; Documented opcodes only.

        processor 6502

SWCHB   = $0282                 ; bit 6 = left difficulty, set at A

ROWS    = 20
W       = 2
PLANE   = ROWS*W

        SEG.U ram
        ORG $80
red     ds PLANE
redg    ds W                    ; read as "row 20": old row 0, or nothing when the edges are walls
blue    ds PLANE
blueg   ds W
curR    ds W                    ; the row being worked out
curB    ds W
penR    ds W                    ; the row above it, waiting to be written
penB    ds W
e       ds 1
f       ds 1
p       ds 1
q       ds 1
t0      ds 1
t1      ds 1
tA      ds 1
tB      ds 1
tX      ds 1
tU      ds 1                    ; the byte being summed
tO      ds 1                    ; the other byte of its row
ramtop  = .

        SEG code
        ORG $F000

; Sum each cell of tU with its left and right neighbours. tO is the other
; byte of the same row. Bit 0 of each sum goes to {1}, bit 1 is left in A.
        MAC HS
        lda tO
        lsr                     ; carry = the cell beyond our bit 0, across the wrap
        bit SWCHB
        bvc .+3
        clc                     ; walls: nothing beyond the edge
        lda tU
        rol
        sta tA
        lda tO
        asl                     ; carry = the cell beyond our bit 7, mid-board
        lda tU
        ror
        sta tB
        eor tA
        sta tX
        eor tU
        sta {1}
        lda tA
        and tB
        sta tA
        lda tX
        and tU
        ora tA
        ENDM

; Load a row for HS. {1} = this byte, {2} = the other byte of the row.
; UY, UX: red and blue together. RY, RX: red alone. Y points at the row
; above. X points at this row, and adding W reaches the row below.
        MAC UY
        lda red+{1},y
        ora blue+{1},y
        sta tU
        lda red+{2},y
        ora blue+{2},y
        sta tO
        ENDM
        MAC UX
        lda red+{1},x
        ora blue+{1},x
        sta tU
        lda red+{2},x
        ora blue+{2},x
        sta tO
        ENDM
        MAC RY
        lda red+{1},y
        sta tU
        lda red+{2},y
        sta tO
        ENDM
        MAC RX
        lda red+{1},x
        sta tU
        lda red+{2},x
        sta tO
        ENDM

; One byte of the new row. {1} = the byte, {2} = the other byte.
        MAC NEWBYTE
        ; Which cells are alive next time. T is the nine-cell total of both
        ; colours: alive if T = 3, or if T = 4 and alive now.
        UY {1},{2}
        HS e
        sta p
        UX {1},{2}
        HS t0
        sta t1
        and p
        sta q
        lda p
        eor t1
        sta p
        lda t0
        and e
        sta f
        lda e
        eor t0
        sta e
        UX {1}+W,{2}+W
        HS t0
        sta t1
        lda t0
        and e
        ora f
        sta f                   ; carry out of the bit 0 column, worth 2
        lda e
        eor t0
        sta e                   ; bit 0 of T
        lda t1
        and f
        sta t0
        lda t1
        eor f
        sta t1
        eor p
        sta f
        lda q
        ora t0
        eor #$ff
        and f
        and e
        sta tA                  ; T = 3
        lda q
        eor t0
        sta tB
        lda f
        eor #$ff
        and tB
        sta tB
        lda p
        and t1
        ora tB
        sta tB
        lda red+{1},x
        ora blue+{1},x
        and tB
        sta tB
        lda e
        eor #$ff
        and tB                  ; T = 4 and alive now
        ora tA
        sta curB+{1}            ; everything alive next time, colour not yet decided
        ; Which of them are red. A birth has exactly three parents, so red
        ; wins when two or more of the nine cells are red.
        RY {1},{2}
        HS e
        sta p
        RX {1},{2}
        HS t0
        ora p
        sta p
        lda t0
        and e
        sta f
        lda e
        eor t0
        sta e
        RX {1}+W,{2}+W
        HS t0
        ora p
        sta p
        lda t0
        and e
        ora f
        ora p
        sta t0                  ; two or more red around here
        lda red+{1},x
        ora blue+{1},x
        eor #$ff
        and t0                  ; an empty cell with a red majority
        ora red+{1},x           ; or a cell that is red already
        and curB+{1}            ; and alive next time
        sta curR+{1}
        eor curB+{1}
        sta curB+{1}            ; the rest of the living are blue
        ENDM

; One generation.
step    SUBROUTINE
        bit SWCHB
        bvs .walls
        lda red                 ; keep old row 0 for the last row to read
        sta redg
        lda red+1
        sta redg+1
        lda blue
        sta blueg
        lda blue+1
        sta blueg+1
        ldy #(ROWS-1)*W         ; above row 0 is the last row
        bne .go
.walls  lda #0
        sta redg
        sta redg+1
        sta blueg
        sta blueg+1
        ldy #PLANE              ; above row 0 is the empty ghost row
.go     ldx #0
rowloop NEWBYTE 0,1
        NEWBYTE 1,0
        cpx #0
        beq .first
        lda penR                ; the row above is no longer needed in its old form
        sta red-W,x
        lda penR+1
        sta red-W+1,x
        lda penB
        sta blue-W,x
        lda penB+1
        sta blue-W+1,x
.first  lda curR
        sta penR
        lda curR+1
        sta penR+1
        lda curB
        sta penB
        lda curB+1
        sta penB+1
        txa
        tay                     ; this row is "above" for the next one
        inx
        inx
        cpx #PLANE
        beq .last
        jmp rowloop
.last   lda penR
        sta red+PLANE-W
        lda penR+1
        sta red+PLANE-W+1
        lda penB
        sta blue+PLANE-W
        lda penB+1
        sta blue+PLANE-W+1
        rts

entry   jsr step
done    jmp done

reset   jmp reset

        echo "engine code bytes:", [entry - step]d
        echo "engine ram bytes:", [ramtop - red]d

        ORG $FFFC
        .word reset
        .word reset
