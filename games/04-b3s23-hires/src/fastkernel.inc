; fastkernel.inc: the 40 by 38 grid. 38 rows of 4 lines, lines 66 to 217.
;
; All 40 playfield pixels are cells, so every line writes PF0, PF1 and PF2
; twice. The playfield is reflected: the right half shows PF2, PF1, PF0.
;
;   write         lands   why
;   PF0, left       7     before the picture starts at 22.7
;   ENAM0 by php   13     the cursor, before the picture starts
;   PF1, left      24     before the left PF1 starts at 28
;   PF2, left      31     before the left PF2 starts at 38.7
;   PF2, right     48     exactly: the right PF2 starts as the left one ends
;   PF1, right     51     after the left PF1 ends at 38.7, before 60
;   PF0, right     66-67  after the left PF0 ends at 28, before 70.7
;
; Byte 0 of a row holds PF0 for both halves. Its high half goes straight
; to PF0 for the left. For the right it is shifted up four places first.
;
; A row is four lines of code, written out. The first three end in WSYNC.
; The fourth steps the row index down by 5 and takes exactly 76 cycles, so
; that the next row starts on time without one. The index counts down, and
; a loop ends when it goes below zero.
;
; An index above 127 is below zero from the start, so there are two loops:
; rows 0-24 from the base FK1, then rows 25-37 from FK2. The first loop
; falls out at cycle 74, and `ldx #` makes that 76.
;
; Called straight after Text48, which returns at cycle 29 of line 64.
; Returns at cycle 14 of line 219.

; GLINE: one line of a row, from cycle 0 to 66. {1} = the row's base,
; {2} = the cursor's row for this region.
        MAC GLINE
        lda {1}+0,x             ; 4
        sta PF0                 ; 7
        cpx {2}                 ; 10
        php                     ; 13  ENAM0 on in the cursor's row
        pla                     ; 17
        lda {1}+1,x             ; 21
        sta PF1                 ; 24
        lda {1}+2,x             ; 28
        sta PF2                 ; 31
        lda {1}+3,x             ; 35
        ldy {1}+4,x             ; 39
        nop                     ; 41
        nop                     ; 43
        nop                     ; 45
        sta PF2                 ; 48
        sty PF1                 ; 51
        lda {1}+0,x             ; 55
        asl                     ; 57
        asl                     ; 59
        asl                     ; 61
        asl                     ; 63
        sta PF0                 ; 66
        ENDM

; GLAST: the fourth line, from cycle 0 to 71, with the index stepped down
; by 5. The caller's bmi and jmp make it 76.
        MAC GLAST
        lda {1}+0,x             ; 4
        sta PF0                 ; 7
        cpx {2}                 ; 10
        php                     ; 13
        pla                     ; 17
        lda {1}+1,x             ; 21
        sta PF1                 ; 24
        lda {1}+2,x             ; 28
        sta PF2                 ; 31
        lda {1}+3,x             ; 35
        ldy {1}+4,x             ; 39
        dex                     ; 41
        dex                     ; 43
        dex                     ; 45
        sta PF2                 ; 48
        sty PF1                 ; 51
        lda {1}+3,x             ; 55  byte 0 of the row just left
        asl                     ; 57
        asl                     ; 59
        asl                     ; 61
        asl                     ; 63
        sta.w PF0               ; 67
        dex                     ; 69
        dex                     ; 71
        ENDM

        SUBROUTINE
FGrid                           ; 35 of line 64
        lda #FCURSOR_COL         ; 37
        sta COLUP0              ; 40
        lda #$20                ; 42  missile 0 four pixels wide
        sta NUSIZ0              ; 45
        lda pfCol               ; 48
        sta COLUPF              ; 51  the playfield is all 0 on this line
        ldx #ENAM0              ; 53
        txs                     ; 55  php now writes ENAM0
        ldy #0                  ; 57
        bit SWCHB               ; 61
        bvc .noWall             ; 63 / 64
        dey                     ; 65  $FF: walls
.noWall sta WSYNC               ; 68
                                ; ---- line 65: a line above the grid for walls
        lda bgCol               ; 3   the grid's background, to line 218
        sta COLUBK              ; 6
        sty PF0                 ; 9
        sty PF1                 ; 12
        sty PF2                 ; 15
        ldx #3+5*(FTOPROWS-1)   ; 17
        sta WSYNC
                                ; ---- lines 66 to 165: rows 0 to 24
FGridS1  GLINE FK1,curRowS
        sta WSYNC
        GLINE FK1,curRowS
        sta WSYNC
        GLINE FK1,curRowS
        sta WSYNC
        GLAST FK1,curRowS
FGridSBr bmi FGridSDone           ; 73, or 74 taken
        jmp FGridS1              ; 76
FGridSDone
        ldx #3+5*(FROWS-FTOPROWS-1) ; 76
                                ; ---- lines 166 to 217: rows 25 to 37
FGridZ1  GLINE FK2,curRowZ
        sta WSYNC
        GLINE FK2,curRowZ
        sta WSYNC
        GLINE FK2,curRowZ
        sta WSYNC
        GLAST FK2,curRowZ
FGridZBr bmi FGridBottom          ; 73, or 74 taken
        jmp FGridZ1              ; 76
FGridBottom                      ; 74 of line 217
        ldx #$FD                ; 76
                                ; ---- line 218: a line below the grid for walls
        txs                     ; 2   the stack, with FGrid's return address
        lda #0                  ; 4
        sta ENAM0               ; 7
        bit SWCHB               ; 11
        bvc .nb                 ; 13 / 14
        lda #$FF                ; 15
.nb     sta PF0                 ; 18
        sta PF1                 ; 21
        sta PF2                 ; 24
        sta WSYNC
                                ; ---- line 219
        lda #0                  ; 2
        sta PF0                 ; 5
        sta PF1                 ; 8
        sta PF2                 ; 11
        rts                     ; 17
FGridEnd
