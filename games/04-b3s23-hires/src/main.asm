; B3/S23 in high resolution: 96 by 80 cells on the Atari 2600.
;
; A 16K M-Network cartridge (E7): 2K of RAM, no processor of its own.
; The grid is in the 1K block. While that block is mapped the only ROM in
; reach is the last 1.5K, $FA00-$FFFF, so the kernel, the engine and
; everything else that touches the grid lives there.
;
; This is the second milestone: the display and the engine. It starts on
; the Gosper glider gun and runs. Documented opcodes only.

        processor 6502
        include "vcs.h"

; The frame. Lines 0-2 VSYNC, 3-59 picture off, 60-220 picture on,
; 221-261 picture off.
VBLANK_TIM      = 67            ; expires in line 59
OVERSCAN_TIM    = 48            ; expires in line 261
        include "frame.inc"

UNIT_TICKS      = 21            ; a unit starts only with 20 whole ticks left: 1,280 cycles
VB_TICKS        = UNIT_TICKS+1

ROWS            = 80
NCOL            = 12
SPLIT           = 4             ; the engine does bytes 11-5 of a row, then 4-0
X0              = 32            ; the grid's left edge, on even frames

; E7 hotspots: touching one maps something
SLICE0          = $FFE0         ; ROM slice 0-6 at $F000-$F7FF: SLICE0+n
RAM1K           = $FFE7         ; or the 1K of RAM there
PAGE0           = $FFE8         ; RAM page 0-3 at $F800-$F9FF: PAGE0+n

hrW             = $F000         ; the 1K: written here
hrR             = $F400         ; and read back here
pgW             = $F800         ; the RAM page: written here
pgR             = $F900         ; and read back here

; The twelve column arrays. Three to a page of 256, so that an index of
; 0 to 79 never crosses a page.
COL0    = hrR
COL1    = hrR+81
COL2    = hrR+162
COL3    = hrR+256
COL4    = hrR+256+81
COL5    = hrR+256+162
COL6    = hrR+512
COL7    = hrR+512+81
COL8    = hrR+512+162
COL9    = hrR+768
COL10   = hrR+768+81
COL11   = hrR+768+162
WR      = hrW-hrR               ; add to a column's address to write it

; The engine's working space, in RAM page 0.
HB0     = 0                     ; three buffers of row sums: 12 bytes of
HB1     = 32                    ; bit 0, then 12 of bit 1
HB2     = 64
NXT     = 96                    ; the row being summed, with a guard byte each side: 14
N3      = 112                   ; cells whose nine-cell total is 3: 12
N4      = 128                   ; cells whose total is 4: 12
GHOST   = 144                   ; old row 0, for the last row to read: 12

        SEG.U ram
        ORG $80
frame   ds 1
step    ds 1                    ; where the engine is in a generation
row     ds 1                    ; the row being worked out
gen     ds 3                    ; generations, BCD, low byte first
pA0     ds 2                    ; the sums of the row above: bit 0
pA1     ds 2                    ; and bit 1
pC0     ds 2                    ; of this row
pC1     ds 2
pB0     ds 2                    ; of the row below
pB1     ds 2
wB0     ds 2                    ; the same buffer as pB, to write
wB1     ds 2
zA      ds 1                    ; whether each buffer holds anything but zeros
zC      ds 1
zB      ds 1
rd      ds 2
wr      ds 2
s0      ds 1
tr      ds 1
ts      ds 1
tp      ds 1
tpr     ds 1
t1      ds 1
tA      ds 1
tX      ds 1
tEnd    ds 1
ramEnd

; ---------------------------------------------------------------------
; Slices 0 to 6 are empty so far.
        SEG code
        ORG $0000
        RORG $F000
        ; Stella takes a 16K ROM for a Superchip one if every 4K bank starts
        ; with 256 identical bytes. This text makes sure the first does not.
        .byte "B3/S23 FOR THE ATARI 2600. M-NETWORK E7 CARTRIDGE: 16K ROM, 2K RAM."
        ORG $3800-1
        .byte $FF

; Slice 7. Its first 512 bytes are never seen: the RAM page sits there.
        ORG $3800
        RORG $F800
        ds 512, $FF

; ---------------------------------------------------------------------
; The kernel. Both sprites show three copies 32 pixels apart, player 1
; sixteen pixels right of player 0, so the six copies are six strips of
; eight pixels with eight-pixel gaps. A line shows six of the twelve
; column arrays. The next frame moves both sprites eight pixels right and
; shows the other six, so every cell is lit every other frame.
;
; A copy shows whatever is in GRP0 or GRP1 as the beam passes it, so each
; register is written three times a line, between its copies. On an even
; frame the strips start at cycle 33.3, 38.7, 44, 49.3, 54.7 and 60:
;
;   strip   register   lands   must land
;     0       GRP0        7    by 33
;     1       GRP1       14    by 38
;     2       GRP0       40    37 to 43
;     3       GRP1       47    42 to 49
;     4       GRP0       50    47 to 54
;     5       GRP1       57    53 to 59
;
; On an odd frame everything is 8 pixels, 2.67 cycles, later, and the last
; four writes land 3 cycles later.

; HLINE: {1}-{6} = the six arrays, left to right. {7} = 0 or 1, the frame.
        MAC HLINE
        lda {1},y               ; 4
        sta GRP0                ; 7
        lda {2},y               ; 11
        sta GRP1                ; 14
        ldx {5},y               ; 18
        nop                     ; 20
        nop                     ; 22
        nop                     ; 24
        nop                     ; 26
        nop                     ; 28
        nop                     ; 30
        IF {7}
        nop                     ; 32
        nop                     ; 34
        nop                     ; 36
        ELSE
        bit frame               ; 33
        ENDIF
        lda {3},y               ; 37 / 40
        sta GRP0                ; 40 / 43
        lda {4},y               ; 44 / 47
        sta GRP1                ; 47 / 50
        stx GRP0                ; 50 / 53
        lda {6},y               ; 54 / 57
        sta GRP1                ; 57 / 60
        ENDM

        SUBROUTINE
HiKernel
        ldy #ROWS-1
        lda frame
        lsr
        bcs HiB
HiA     sta WSYNC
        HLINE COL0,COL2,COL4,COL6,COL8,COL10,0
        sta WSYNC
        HLINE COL0,COL2,COL4,COL6,COL8,COL10,0
        dey
        bpl HiA
        bmi HiEnd
HiB     sta WSYNC
        HLINE COL1,COL3,COL5,COL7,COL9,COL11,1
        sta WSYNC
        HLINE COL1,COL3,COL5,COL7,COL9,COL11,1
        dey
        bpl HiB
HiEnd   sta WSYNC
        lda #0
        sta GRP0
        sta GRP1
        rts
HiKernelEnd
        SAME_PAGE HiA, HiEnd

; ---------------------------------------------------------------------
Reset
        COLD_START
        ; Emulators tell an M-Network cartridge by how it touches its
        ; hotspots. Gopher2600 looks for an lda of one, Stella for this sta.
        lda SLICE0+5
        sta RAM1K               ; the 1K of RAM at $F000, for good
        ldy #3                  ; clear all four RAM pages, ending on page 0
.page   lda PAGE0,y
        lda #0
        tax
.pclr   sta pgW,x
        inx
        bne .pclr
        dey
        bpl .page
.clr    sta hrW,x
        sta hrW+$100,x
        sta hrW+$200,x
        sta hrW+$300,x
        inx
        bne .clr
        lda #>pgR               ; the three sum buffers
        sta pA0+1
        sta pA1+1
        sta pC0+1
        sta pC1+1
        sta pB0+1
        sta pB1+1
        lda #>pgW
        sta wB0+1
        sta wB1+1
        lda #HB0
        sta pA0
        lda #HB0+NCOL
        sta pA1
        lda #HB1
        sta pC0
        lda #HB1+NCOL
        sta pC1
        lda #HB2
        sta pB0
        sta wB0
        lda #HB2+NCOL
        sta pB1
        sta wB1
        sta zA                  ; anything but 0: none is known to be clear
        sta zC
        sta zB
        jsr LoadRuns

MainLoop
        FRAME_START
        inc frame
        lda frame               ; both sprites to this frame's place
        and #1
        asl
        asl
        asl
        adc #X0
        pha
        ldx #0
        jsr PosObject
        pla
        clc
        adc #16
        ldx #1
        jsr PosObject
        sta WSYNC
        sta HMOVE
        lda #6                  ; three copies, 32 pixels apart
        sta NUSIZ0
        sta NUSIZ1
        lda #$CA
        sta COLUP0
        sta COLUP1
        IFNCONST CARD
.top    lda INTIM
        cmp #VB_TICKS
        bcc .topDone
        jsr EngineUnit
        jmp .top
.topDone
        ENDIF
        sta HMCLR               ; long after the HMOVE
        VBLANK_END              ; line 60
        jsr HiKernel            ; lines 61 to 220
        OVERSCAN_START          ; line 221
        IFNCONST CARD
.bot    lda INTIM
        cmp #UNIT_TICKS
        bcc .botDone
        jsr EngineUnit
        jmp .bot
.botDone
        ENDIF
        OVERSCAN_END
        jmp MainLoop

; ---------------------------------------------------------------------
; The engine. The method is cartridge 1's: two bits per cell hold "this
; cell plus its left and right neighbours", three rows of those add up to
; every cell's nine-cell total T, and a cell lives next time if T = 3, or
; if T = 4 and it is alive now. The grid is updated in place.
;
; A row is twelve bytes, one from each column array, the leftmost cell in
; bit 7 of each. The engine copies a row into NXT to sum it, so that its
; loops run over twelve bytes in a line and not twelve arrays.
;
; The three buffers of sums are reached through pointers, and moving on a
; row turns the pointers round. Nothing is copied.
;
; Rows with nothing in them are common, and cheap: a buffer known to hold
; zeros is left alone, and a row with nothing in it, above it or below it
; is not worked out at all.
;
; A unit of work is one of: the ghost row; the last row's sums; the first
; row's sums; a row's sums; half a row's totals; the other half, and the
; row written back.

; ReadSum: the sums of the row at index Y into the buffer at wB. Y = $FF
; reads the ghost row.
        SUBROUTINE
ReadSum
        bmi .ghost
        lda COL0,y              ; anything in the row?
        ora COL1,y
        ora COL2,y
        ora COL3,y
        ora COL4,y
        ora COL5,y
        ora COL6,y
        ora COL7,y
        ora COL8,y
        ora COL9,y
        ora COL10,y
        ora COL11,y
        bne .has
        jmp SumEmpty
.has    lda COL0,y
        sta pgW+NXT+1
        lda COL1,y
        sta pgW+NXT+2
        lda COL2,y
        sta pgW+NXT+3
        lda COL3,y
        sta pgW+NXT+4
        lda COL4,y
        sta pgW+NXT+5
        lda COL5,y
        sta pgW+NXT+6
        lda COL6,y
        sta pgW+NXT+7
        lda COL7,y
        sta pgW+NXT+8
        lda COL8,y
        sta pgW+NXT+9
        lda COL9,y
        sta pgW+NXT+10
        lda COL10,y
        sta pgW+NXT+11
        lda COL11,y
        sta pgW+NXT+12
        jmp .guards
.ghost  ldx #NCOL-1
        lda #0
        sta t1
.g      lda pgR+GHOST,x
        sta pgW+NXT+1,x
        ora t1
        sta t1
        dex
        bpl .g
        lda t1
        bne .guards
        jmp SumEmpty
.guards bit SWCHB               ; the cells beyond each end of the row
        bvs .walls
        lda pgR+NXT+NCOL
        sta pgW+NXT
        lda pgR+NXT+1
        sta pgW+NXT+NCOL+1
        jmp .sum
.walls  lda #0
        sta pgW+NXT
        sta pgW+NXT+NCOL+1
.sum    ldy #NCOL-1
.h      lda pgR+NXT+2,y
        asl                     ; C = the cell right of our bit 0
        lda pgR+NXT+1,y
        rol                     ; every cell's right neighbour
        sta tA
        lda pgR+NXT,y
        lsr                     ; C = the cell left of our bit 7
        lda pgR+NXT+1,y
        ror                     ; every cell's left neighbour
        tax
        eor tA
        sta tX
        eor pgR+NXT+1,y
        sta (wB0),y             ; bit 0 of left + self + right
        txa
        and tA
        sta tA
        lda tX
        and pgR+NXT+1,y
        ora tA
        sta (wB1),y             ; bit 1
        dey
        bpl .h
        lda #1
        sta zB
        rts
; SumEmpty: the row is empty, so its sums are zeros.
SumEmpty
        lda zB
        beq .rts                ; the buffer holds zeros already
        lda #0
        ldy #NCOL-1
.c      sta (wB0),y
        sta (wB1),y
        dey
        bpl .c
        sta zB
.rts    rts

; Rotate: this row's sums become the row above's, and so on round.
        SUBROUTINE
Rotate
        ldx pA0
        lda pC0
        sta pA0
        lda pB0
        sta pC0
        stx pB0
        stx wB0
        ldx pA1
        lda pC1
        sta pA1
        lda pB1
        sta pC1
        stx pB1
        stx wB1
        ldx zA
        lda zC
        sta zA
        lda zB
        sta zC
        stx zB
        rts

; Totals: for bytes Y down to tEnd+1 of the row, which cells have a
; nine-cell total of 3, into N3, and which of 4, into N4.
        SUBROUTINE
Totals
.k      lda (pA0),y
        eor (pC0),y
        tax
        eor (pB0),y
        sta s0                  ; bit 0 of T
        txa
        and (pB0),y
        sta t1
        lda (pA0),y
        and (pC0),y
        ora t1                  ; carry out of the bit 0 column, worth 2
        tax
        eor (pB1),y
        sta tr
        txa
        and (pB1),y
        sta ts
        lda (pA1),y
        and (pC1),y
        tax
        lda (pA1),y
        eor (pC1),y
        sta tp
        eor tr
        sta tpr
        txa
        ora ts
        eor #$ff
        and tpr                 ; exactly one "2"
        and s0                  ; with bit 0 set: T = 3
        sta pgW+N3,y
        txa
        eor ts
        sta t1
        lda tpr
        eor #$ff
        and t1
        sta t1
        lda tp
        and tr
        ora t1                  ; exactly two "2"s
        sta t1
        lda s0
        eor #$ff
        and t1                  ; with bit 0 clear: T = 4
        sta pgW+N4,y
        dey
        cpy tEnd
        bne .k
        rts

; APPLY: the new byte of column {1} at row index Y: T = 3, or T = 4 and
; alive now.
        MAC APPLY
        lda COL{1},y
        and pgR+N4+{1}
        ora pgR+N3+{1}
        sta COL{1}+WR,y
        ENDM

; EngineUnit: one unit of work.
        SUBROUTINE
EngineUnit
        ldx step
        beq .ghost
        dex
        beq .last
        dex
        beq .first
        dex
        beq .sums
        dex
        beq .half
        jmp .rest

.ghost  ldx #NCOL-1             ; old row 0, for row 79 to read: or nothing
.g      lda #0
        bit SWCHB
        bvs .gput
        lda OffLo,x
        sta rd
        lda OffHi,x
        ora #>hrR
        sta rd+1
        ldy #ROWS-1
        lda (rd),y
.gput   sta pgW+GHOST,x
        dex
        bpl .g
        inc step
        rts

.last   bit SWCHB               ; the last row is "above" row 0: or nothing is
        bvs .lw
        ldy #0
        jsr ReadSum
        jmp .lr
.lw     jsr SumEmpty
.lr     jsr Rotate
        inc step
        rts

.first  ldy #ROWS-1
        jsr ReadSum
        jsr Rotate
        lda #0
        sta row
        inc step
        rts

.sums   lda #ROWS-2             ; the row below, still old: index 78 - row,
        sec                     ; which is $FF, the ghost, for the last row
        sbc row
        tay
        jsr ReadSum
        lda zA
        ora zC
        ora zB
        bne .busy
        jmp .next               ; nothing here, above or below
.busy   inc step
        rts

.half   ldy #NCOL-1             ; seven bytes now, five and the writing back later
        lda #SPLIT
        sta tEnd
        jsr Totals
        inc step
        rts

.rest   ldy #SPLIT
        lda #$FF
        sta tEnd
        jsr Totals
        lda #ROWS-1
        sec
        sbc row
        tay
        APPLY 0
        APPLY 1
        APPLY 2
        APPLY 3
        APPLY 4
        APPLY 5
        APPLY 6
        APPLY 7
        APPLY 8
        APPLY 9
        APPLY 10
        APPLY 11
.next   jsr Rotate
        lda #3
        sta step
        inc row
        lda row
        cmp #ROWS
        bne .rts
        lda #0                  ; the generation is done
        sta step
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
.rts    rts
EngineEnd

; ---------------------------------------------------------------------
; LoadRuns: draw the starting picture: runs of row, first column, how
; many, step.
        SUBROUTINE
LoadRuns
        ldx #0
.run    lda Runs,x
        bmi .done
        sta s0                  ; row
        lda Runs+1,x
        sta tr                  ; column
        lda Runs+2,x
        sta ts                  ; how many
        lda Runs+3,x
        sta tp                  ; step
        txa
        pha
.cell   ldy s0
        ldx tr
        jsr Plot
        lda tr
        clc
        adc tp
        sta tr
        dec ts
        bne .cell
        pla
        clc
        adc #4
        tax
        bne .run
.done   rts

; Plot: set the cell at row Y, column X.
        SUBROUTINE
Plot
        txa
        and #7
        sty t1
        tay
        lda Mask8,y
        pha
        txa
        lsr
        lsr
        lsr
        tax
        lda OffLo,x
        sta rd
        sta wr
        lda OffHi,x
        ora #>hrR
        sta rd+1
        eor #(>hrR)^(>hrW)
        sta wr+1
        lda #ROWS-1
        sec
        sbc t1
        tay
        pla
        ora (rd),y
        sta (wr),y
        rts

        include "pos.inc"
        include "tables.inc"

CodeEnd
        ECHO "fixed ROM bytes free:", [$FFE0 - CodeEnd]d

        ORG $3FFA
        RORG $FFFA
        .word Reset
        .word Reset
        .word Reset
