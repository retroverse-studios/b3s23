; engine.inc: one generation of Immigration on 16 x 20, cut into units.
;
; Immigration is Life in two colours, from 1971. Cells live and die as in
; Life. A newborn takes the colour that two or more of its three parents
; have, and a survivor keeps its colour.
;
; The arithmetic is docs/reference/engine-spike/immigration.asm, whose
; macros are copied here unchanged. What is new is the cutting. A
; generation is 22 units: row 0 with the start, rows 1 to 19, then a count
; of red and a count of blue. Between units the engine needs only the two
; planes, their ghost rows, the pending row and rowoff.
;
; rowoff: $FF between generations, 0 to 38 for the next row, 40 for the
; red count and 41 for the blue count.
;
; Each new row is held back in penR and penB and written one row late, so
; that the row below still reads old cells. So while a generation is under
; way the kernel shows the rows above rowoff-2 new, and the rest old.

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


; ---------------------------------------------------------------------
        SUBROUTINE
GenUnit
        ldx rowoff
        bpl .notStart
        bit SWCHB               ; the start: the ghost rows
        bvs .walls
        lda red                 ; wrapping: old row 0, for row 19 to read
        sta redg
        lda red+1
        sta redg+1
        lda blue
        sta blueg
        lda blue+1
        sta blueg+1
        jmp .row0
.walls  lda #0                  ; walls: nothing beyond the edges
        sta redg
        sta redg+1
        sta blueg
        sta blueg+1
.row0   ldx #0
        stx rowoff
.notStart
        cpx #PLANE
        bcc .row
        beq .red
        jmp GenEnd
.red    ldx #PLANE-1            ; red's last byte
        jsr Count
        sta popH
        sty popL
        inc rowoff
        rts

.row    txa                     ; Y = the row above
        bne .mid
        ldy #(ROWS-1)*W         ; row 0, wrapping: the last row, still old
        bit SWCHB
        bvc .go
        ldy #PLANE              ; row 0, walls: the empty ghost row
        bne .go
.mid    tay
        dey
        dey
.go     NEWBYTE 0,1
        NEWBYTE 1,0
        cpx #0
        beq .first
        lda penR                ; the row above is finished with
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
        inx
        inx
        stx rowoff
        cpx #PLANE
        bne .rts
        lda penR                ; the last row
        sta red+PLANE-W
        lda penR+1
        sta red+PLANE-W+1
        lda penB
        sta blue+PLANE-W
        lda penB+1
        sta blue+PLANE-W+1
.rts    rts

; GenEnd: the last unit. Count blue, then the generation's bookkeeping:
; the count, the end of the game, drops earned and drops made, the notes.
        SUBROUTINE
GenEnd
        ldx #BLUEOFF+PLANE-1    ; blue's last byte, as an offset from red
        jsr Count
        sta popH+1
        sty popL+1
        lda #$FF
        sta rowoff
        inc gen
        lda gen
        cmp #GAME_GENS
        bne .on
        lda #ST_OVER
        sta state
.on     and #31                 ; every 32 generations, a drop for the living
        bne .earned
        ldx #1
.earn   lda popH,x
        ora popL,x
        beq .noEarn
        lda drops,x
        cmp #MAX_DROPS
        bcs .noEarn
        inc drops,x
.noEarn dex
        bpl .earn
.earned ldx #1                  ; drops asked for during the generation
.drop   lda flags
        and DropBit,x
        beq .noDrop
        lda drops,x
        beq .noDrop
        jsr CellAt              ; Y = the cell's offset, e = its mask
        lda red,y
        ora blue,y
        and e
        bne .noDrop             ; only on an empty cell
        tya
        clc
        adc PlaneOwn,x
        tay
        lda red,y
        ora e
        sta red,y
        dec drops,x
.noDrop dex
        bpl .drop
        lda #0
        sta flags
        ldx #1                  ; a note each, from each population
.note   lda popL,x
        and #7
        tay
        lda Notes,y
        sta AUDF0,x
        lda popH,x
        ora popL,x
        beq .mute
        lda #12
.mute   sta AUDC0,x
        dex
        bpl .note
        lda #NOTE_VOL
        sta sndVol
        rts

; Count: X = the plane's last byte, as an offset from red. Returns its
; cells in BCD: A = hundreds, Y = tens and units. Uses e, f, p, q.
        SUBROUTINE
Count
        lda #0
        sta e                   ; low byte
        sta f                   ; high byte
        lda #PLANE
        sta p
.l      ldy red,x
        lda e
        clc
        adc PopCnt,y
        sta e
        bcc .n
        inc f
.n      dex
        dec p
        bne .l
        ldy #0                  ; hundreds
.h      lda e
        sec
        sbc #100
        sta q
        lda f
        sbc #0
        bcc .tens
        sta f
        lda q
        sta e
        iny
        bne .h
.tens   sty p
        lda e
        ldx #0
.t      cmp #10
        bcc .u
        sbc #10
        inx
        bne .t
.u      sta q
        txa
        asl
        asl
        asl
        asl
        ora q
        tay
        lda p
        rts
GenUnitEnd
