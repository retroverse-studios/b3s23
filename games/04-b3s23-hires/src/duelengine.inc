; duelengine.inc: one generation of Immigration on 16 x 20, cut into units.
; In slice 6. The board is in RAM page 2: read at Dred and Dblue, written
; at DredW and DblueW.
;
; Immigration is Life in two colours, from 1971. Cells live and die as in
; Life. A newborn takes the colour that two or more of its three parents
; have, and a survivor keeps its colour.
;
; The arithmetic is docs/reference/engine-spike/immigration.asm, whose
; macros are copied here unchanged. What is new is the cutting. A
; generation is 22 units: row 0 with the start, rows 1 to 19, then a count
; of red and a count of blue. Between units the engine needs only the two
; planes, their ghost rows, the pending row and Drowoff.
;
; Drowoff: $FF between generations, 0 to 38 for the next row, 40 for the
; red count and 41 for the blue count.
;
; Each new row is held back in DpenR and DpenB and written one row late, so
; that the row below still reads old cells. So while a generation is under
; way the kernel shows the rows above Drowoff-2 new, and the rest old.

; Sum each cell of DtU with its left and right neighbours. DtO is the other
; byte of the same row. Bit 0 of each sum goes to {1}, bit 1 is left in A.
        MAC HS
        lda DtO
        lsr                     ; carry = the cell beyond our bit 0, across the wrap
        bit SWCHB
        bvc .+3
        clc                     ; walls: nothing beyond the edge
        lda DtU
        rol
        sta DtA
        lda DtO
        asl                     ; carry = the cell beyond our bit 7, mid-board
        lda DtU
        ror
        sta DtB
        eor DtA
        sta DtX
        eor DtU
        sta {1}
        lda DtA
        and DtB
        sta DtA
        lda DtX
        and DtU
        ora DtA
        ENDM

; Load a row for HS. {1} = this byte, {2} = the other byte of the row.
; UY, UX: red and blue together. RY, RX: red alone. Y points at the row
; above. X points at this row, and adding W reaches the row below.
        MAC UY
        lda Dred+{1},y
        ora Dblue+{1},y
        sta DtU
        lda Dred+{2},y
        ora Dblue+{2},y
        sta DtO
        ENDM
        MAC UX
        lda Dred+{1},x
        ora Dblue+{1},x
        sta DtU
        lda Dred+{2},x
        ora Dblue+{2},x
        sta DtO
        ENDM
        MAC RY
        lda Dred+{1},y
        sta DtU
        lda Dred+{2},y
        sta DtO
        ENDM
        MAC RX
        lda Dred+{1},x
        sta DtU
        lda Dred+{2},x
        sta DtO
        ENDM

; One byte of the new row. {1} = the byte, {2} = the other byte.
        MAC NEWBYTE
        ; Which cells are alive next time. T is the nine-cell total of both
        ; colours: alive if T = 3, or if T = 4 and alive now.
        UY {1},{2}
        HS De
        sta Dp
        UX {1},{2}
        HS Dt0
        sta Dt1
        and Dp
        sta Dq
        lda Dp
        eor Dt1
        sta Dp
        lda Dt0
        and De
        sta Df
        lda De
        eor Dt0
        sta De
        UX {1}+DW,{2}+DW
        HS Dt0
        sta Dt1
        lda Dt0
        and De
        ora Df
        sta Df                   ; carry out of the bit 0 column, worth 2
        lda De
        eor Dt0
        sta De                   ; bit 0 of T
        lda Dt1
        and Df
        sta Dt0
        lda Dt1
        eor Df
        sta Dt1
        eor Dp
        sta Df
        lda Dq
        ora Dt0
        eor #$ff
        and Df
        and De
        sta DtA                  ; T = 3
        lda Dq
        eor Dt0
        sta DtB
        lda Df
        eor #$ff
        and DtB
        sta DtB
        lda Dp
        and Dt1
        ora DtB
        sta DtB
        lda Dred+{1},x
        ora Dblue+{1},x
        and DtB
        sta DtB
        lda De
        eor #$ff
        and DtB                  ; T = 4 and alive now
        ora DtA
        sta DcurB+{1}            ; everything alive next time, colour not yet decided
        ; Which of them are red. A birth has exactly three parents, so red
        ; wins when two or more of the nine cells are red.
        RY {1},{2}
        HS De
        sta Dp
        RX {1},{2}
        HS Dt0
        ora Dp
        sta Dp
        lda Dt0
        and De
        sta Df
        lda De
        eor Dt0
        sta De
        RX {1}+DW,{2}+DW
        HS Dt0
        ora Dp
        sta Dp
        lda Dt0
        and De
        ora Df
        ora Dp
        sta Dt0                  ; two or more red around here
        lda Dred+{1},x
        ora Dblue+{1},x
        eor #$ff
        and Dt0                  ; an empty cell with a red majority
        ora Dred+{1},x           ; or a cell that is red already
        and DcurB+{1}            ; and alive next time
        sta DcurR+{1}
        eor DcurB+{1}
        sta DcurB+{1}            ; the rest of the living are blue
        ENDM


; ---------------------------------------------------------------------
        SUBROUTINE
DGenUnit
        ldx Drowoff
        bpl .notStart
        bit SWCHB               ; the start: the ghost rows
        bvs .walls
        lda Dred                 ; wrapping: old row 0, for row 19 to read
        sta DredgW
        lda Dred+1
        sta DredgW+1
        lda Dblue
        sta DbluegW
        lda Dblue+1
        sta DbluegW+1
        jmp .row0
.walls  lda #0                  ; walls: nothing beyond the edges
        sta DredgW
        sta DredgW+1
        sta DbluegW
        sta DbluegW+1
.row0   ldx #0
        stx Drowoff
.notStart
        cpx #DPLANE
        bcc .row
        beq .red
        jmp DGenEnd
.red    ldx #DPLANE-1            ; red's last byte
        jsr DCount
        sta DpopH
        sty DpopL
        inc Drowoff
        rts

.row    txa                     ; Y = the row above
        bne .mid
        ldy #(DROWS-1)*DW         ; row 0, wrapping: the last row, still old
        bit SWCHB
        bvc .go
        ldy #DPLANE              ; row 0, walls: the empty ghost row
        bne .go
.mid    tay
        dey
        dey
.go     NEWBYTE 0,1
        NEWBYTE 1,0
        cpx #0
        beq .first
        lda DpenR                ; the row above is finished with
        sta DredW-DW,x
        lda DpenR+1
        sta DredW-DW+1,x
        lda DpenB
        sta DblueW-DW,x
        lda DpenB+1
        sta DblueW-DW+1,x
.first  lda DcurR
        sta DpenR
        lda DcurR+1
        sta DpenR+1
        lda DcurB
        sta DpenB
        lda DcurB+1
        sta DpenB+1
        inx
        inx
        stx Drowoff
        cpx #DPLANE
        bne .rts
        lda DpenR                ; the last row
        sta DredW+DPLANE-DW
        lda DpenR+1
        sta DredW+DPLANE-DW+1
        lda DpenB
        sta DblueW+DPLANE-DW
        lda DpenB+1
        sta DblueW+DPLANE-DW+1
.rts    rts

; DGenEnd: the last unit. Count blue, then the generation's bookkeeping:
; the count, the end of the game, drops earned and drops made, the notes.
        SUBROUTINE
DGenEnd
        ldx #DBLUEOFF+DPLANE-1    ; blue's last byte, as an offset from red
        jsr DCount
        sta DpopH+1
        sty DpopL+1
        lda #$FF
        sta Drowoff
        inc Dgen
        bne .g
        inc Dgen+1
.g      ldx opt                 ; the game's length, by the menu's setting
        lda Dacc                ; the bar steps 15 times in a game: add 15 for
        clc                     ; each generation, and step when that passes
        adc #15                 ; the length
        sta Dacc
        bcc .a
        inc Dacc+1
.a      lda Dacc
        sec
        sbc DLimLo,x
        tay
        lda Dacc+1
        sbc DLimHi,x
        bcc .noBar
        sta Dacc+1
        sty Dacc
        inc Dbar
.noBar  lda Dgen
        cmp DLimLo,x
        bne .on
        lda Dgen+1
        cmp DLimHi,x
        bne .on
        lda #DST_OVER
        sta Dstate
        bne .earned             ; always
.on     lda Dgen
        and #31                 ; every 32 generations, a drop for the living
        bne .earned
        ldx #1
.earn   lda DpopH,x
        ora DpopL,x
        beq .noEarn
        lda Ddrops,x
        cmp #DMAX_DROPS
        bcs .noEarn
        inc Ddrops,x
.noEarn dex
        bpl .earn
.earned ldx #1                  ; drops asked for during the generation
.drop   lda Dflags
        and DDropBit6,x
        beq .noDrop
        lda Ddrops,x
        beq .noDrop
        jsr DCellAt6             ; Y = the cell's offset, De = its mask
        lda Dred,y
        ora Dblue,y
        and De
        bne .noDrop             ; only on an empty cell
        tya
        clc
        adc DPlaneOwn6,x
        tay
        lda Dred,y
        ora De
        sta DredW,y
        dec Ddrops,x
.noDrop dex
        bpl .drop
        lda #0
        sta Dflags
        ldx #1                  ; a note each, from each population
.note   lda DpopL,x
        and #7
        tay
        lda DNotes,y
        sta AUDF0,x
        lda DpopH,x
        ora DpopL,x
        beq .mute
        lda #12
.mute   sta AUDC0,x
        dex
        bpl .note
        lda #DNOTE_VOL
        sta DsndVol
        rts

; Count: X = the plane's last byte, as an offset from red. Returns its
; cells in BCD: A = hundreds, Y = tens and units. Uses De, Df, Dp, Dq.
        SUBROUTINE
DCount
        lda #0
        sta De                   ; low byte
        sta Df                   ; high byte
        lda #DPLANE
        sta Dp
.l      ldy Dred,x
        lda De
        clc
        adc DPopCnt,y
        sta De
        bcc .n
        inc Df
.n      dex
        dec Dp
        bne .l
        ldy #0                  ; hundreds
.h      lda De
        sec
        sbc #100
        sta Dq
        lda Df
        sbc #0
        bcc .tens
        sta Df
        lda Dq
        sta De
        iny
        bne .h
.tens   sty Dp
        lda De
        ldx #0
.t      cmp #10
        bcc .u
        sbc #10
        inx
        bne .t
.u      sta Dq
        txa
        asl
        asl
        asl
        asl
        ora Dq
        tay
        lda Dp
        rts
DGenUnitEnd
