; fast.inc: the title and the 40 by 38 game, in slices 2, 3 and 4.
;
;   slice 2   the frame, the kernel, the controls, the title, the strip
;   slice 3   the engine
;   slice 4   the pattern loader and the patterns
;
; The grid is in RAM page 1, which stays mapped whichever slice is. So
; nothing here needs the last 1.5K of the ROM except to call another
; slice, with FarCall.

; =====================================================================
; Slice 2
; =====================================================================
        ORG $1000, $FF
        RORG $F000

        include "text48.inc"    ; first in the slice, so its loops and the font cross no page
        include "font.inc"
        .byte $CC,$CC,$30,$CC,$CC   ; 12: X   #.# #.# .#. #.# #.#
GLYPH_ARROW     = 13
        .byte $C0,$F0,$FC,$F0,$C0   ; 13: the menu's arrow   #.. ##. ### ##. #..
        .byte $F0,$CC,$CC,$CC,$F0   ; 14: D   ##. #.# #.# #.# ##.
        .byte $FC,$CC,$CC,$CC,$CC   ; 15: U   #.# #.# #.# #.# ###
        .byte $FC,$C0,$FC,$C0,$FC   ; 16: E   ### #.. ### #.. ###
        .byte $FC,$C0,$C0,$C0,$C0   ; 17: L   #.. #.. #.. #.. ###
        .byte $30,$30,$30,$30,$FC   ; 18: T   ### .#. .#. .#. .#.
        .byte $C0,$C0,$FC,$CC,$FC   ; 19: P   ### #.# ### #.. #..
        .byte $0C,$F0,$CC,$CC,$FC   ; 20: Q   ### #.# #.# ##. ..#
        .byte $CC,$CC,$FC,$CC,$FC   ; 21: A   ### #.# ### #.# #.#
FontEndX
        SAME_PAGE Font, FontEndX-1

        include "fastkernel.inc"
        ; a branch that crosses a page costs a cycle the kernel does not have
        IF ((FGridSBr+2) / 256) != (FGridSDone / 256)
            ECHO "the 40 by 38 kernel's first exit crosses a page"
            ERR
        ENDIF
        IF ((FGridZBr+2) / 256) != (FGridBottom / 256)
            ECHO "the 40 by 38 kernel's second exit crosses a page"
            ERR
        ENDIF

; FEnter: Restart jumps here, in overscan with the timer running, with
; the console's RAM and the TIA cleared.
        SUBROUTINE
FEnter
        lda PAGE0+1             ; the grid's page
        lda #1
        sta rng
        sta CTRLPF              ; the playfield reflected, never changed
        lda #20
        sta cursX
        lda #19
        sta cursY
        lda #$83                ; a button still held from before is not a press
        sta inPrev
        lda #$F0                ; nor a stick
        sta stPrev
        lda #$0C                ; nor the second
        sta stPrev2
        ldx from                ; the menu's line: the one just left
        lda FFromLine,x
        sta game
        IFCONST CARD40
        lda #FNPAT              ; the test card sits after the patterns
        sta pattern
        ELSE
        lda #FL_TITLE           ; pattern 0, the logo
        sta flags
        ENDIF
        lda #ST_LOAD1           ; cleared in the next frame's overscan, filled
        sta state               ; in the one after
        lda #$FF
        sta row
        jmp FTail

FMain
        FRAME_START_T FVBLANK_TIM   ; lines 0-2, then the picture-off timer
        inc frame
        jsr FLogic
        ldx #4                  ; the cells' colour and the grid's background,
        ldy #$FE                ; in slice 4
        jsr FarCall

        ldx #$FF                ; where the cursor shows: in edit mode,
        ldy #$FF                ; 24 frames in 32
        lda state
        cmp #ST_EDIT
        bne .hide
        lda frame
        and #$18
        cmp #$18
        beq .hide
        ldy cursY
        lda FRowK,y
        cpy #FTOPROWS
        ldy #$FF
        bcs .inZ
        tax
        bcc .hide
.inZ    tay
.hide   stx curRowS
        sty curRowZ

        lda cursX               ; missile 0 to the cursor's column
        asl
        asl
        adc #1                  ; C is clear: cursX < 64
        ldx #2
        jsr FPos
        sta WSYNC
        sta HMOVE

        ldx #3                  ; engine units, in slice 3
        ldy #FVB_TICKS
        jsr FarCall

        lda state               ; the title has a frame of its own from here
        bne .game
        jmp FMenu
.game   bit flags               ; the strip: the generation count in the game,
        bvc .count              ; nothing while the logo is alive
        ldx #10
        lda #GLYPH_BLANK
.blank  sta T48Ptr,x
        dex
        dex
        bpl .blank
        bvs .prep               ; always: V is still the logo's
.count  lda gen+2
        ldx #0
        jsr T48Bcd
        lda gen+1
        ldx #4
        jsr T48Bcd
        lda gen
        ldx #8
        jsr T48Bcd
.prep   jsr T48Prep
        sta HMCLR               ; long after the HMOVE
        ldx #FSTRIP_COL         ; the strip's colour: while paused, the cursor's
        lda state
        cmp #ST_EDIT
        bne .lit
        ldx #FCURSOR_COL
.lit
        VBLANK_END              ; line 52
        txa                     ; 5
        jsr Text48              ; 11: lines 52-63
        jsr FGrid               ; lines 64-218, returns early in 219
FOver   OVERSCAN_START_T FOVERSCAN_TIM  ; line 219
        lda #0                  ; the background black again, for the strip
        sta COLUBK

        lda sndVol
        sta AUDV0
        beq .quiet
        sec
        sbc #2
        bcs .vol
        lda #0
.vol    sta sndVol
.quiet
        ldy leave               ; a game that is another program was chosen
        beq .stay
        dey
        jmp Restart
.stay   lda state
        cmp #ST_LOAD1
        bne .work
        ldx #4                  ; the loader, in slice 4
        jsr FarCall
.work   ldx #3
        ldy #FUNIT_TICKS
        jsr FarCall

FTail   OVERSCAN_END
        jmp FMain

; ---------------------------------------------------------------------
; FMenu: the title's frame, from the end of the picture-off time to
; overscan. Rows 0 to 18 of the grid, where the logo is, on the lines the
; whole grid would put them, so that nothing moves when the logo comes
; alive. Then the menu: a strip of six characters for each game, the
; chosen one brighter and with an arrow.
;
; The strip's pointers are set between one strip and the next. That and
; the strip's own thirteenth line make a menu line FMENU_PITCH scanlines.
; Nothing here counts cycles from line to line except the strip and the
; grid's loop, so each piece of work between them must end well inside a
; scanline. tools/check_fast.py measures where each ends.
        SUBROUTINE
FMenu
        lda frame               ; the logo changes hue as it waits
        and #$F0
        ora #$0A
        sta pfCol
        lda #>Font              ; the high bytes of the strip's six pointers
        ldx #10
.hi     sta T48Ptr+1,x
        dex
        dex
        bpl .hi
        lda #$FF
        sta curRowS             ; no cursor
        sta s0                  ; the menu line before the first
        sta HMCLR
        VBLANK_END              ; line 52
        ldx #13
.top    sta WSYNC
        dex
        bne .top                ; line 65
        lda pfCol
        sta COLUPF
        ldx #3+5*(FMENUROWS-1)
        sta WSYNC               ; line 66
FLogo1  GLINE FK3,curRowS
        sta WSYNC
        GLINE FK3,curRowS
        sta WSYNC
        GLINE FK3,curRowS
        sta WSYNC
        GLAST FK3,curRowS
FLogoBr bmi FLogoDone           ; 73, or 74 taken
        jmp FLogo1              ; 76
FLogoDone                       ; 74 of line 141
        lda #0                  ; 76
        sta PF0                 ; 3
        sta PF1                 ; 6
        sta PF2                 ; 9
FLogoEnd
        sta WSYNC               ; line 143
        jsr FMenuRts            ; 12: the first line's work starts about where
        jsr FMenuRts            ; 24  the others' does, at 37
        nop
        nop
        nop                     ; 30
FMenuLine                       ; ends two lines on, at about cycle 20
        inc s0
        lda s0                  ; the line's last character: 6 * line + 5
        asl
        adc s0
        asl
        adc #5
        tay
        ldx #10
.w      lda FGameWord,y
        sta T48Ptr,x
        dey
        dex
        dex
        bpl .w
        ldx s0
        cpx game
        bne .other
        lda #<(Font+5*GLYPH_ARROW)  ; the chosen line
        sta T48Ptr
        ldy #FMENU_LIT
        bne .go                 ; always
.other  ldy #FMENU_DIM
        nop
        nop
        nop                     ; as long as the other way
.go
FMenuSync
        sta WSYNC
        bit frame               ; 3
        tya                     ; 5
        jsr Text48              ; 11, as the strip expects
        ldx s0
        cpx #FNLINES-1
        bne FMenuLine
        ldx #FMENU_TAIL
.tail   sta WSYNC
        dex
        bne .tail
        jmp FOver               ; line 219
FMenuRts
        rts
        IF ((FLogoBr+2) / 256) != (FLogoDone / 256)
            ECHO "the title's kernel's exit crosses a page"
            ERR
        ENDIF

; ---------------------------------------------------------------------
; FLogic: the controls, once a frame, before the engine.
        SUBROUTINE
FLogic
        lda rng                 ; the LFSR steps every frame
        lsr
        bcc .r
        eor #$B8
.r      sta rng

        lda INPT4               ; held this frame: 7 fire, 1 select, 0 reset
        and #$80
        eor #$80
        sta s0
        lda SWCHB
        and #$03
        eor #$03
        ora s0
        tay
        eor inPrev
        sty inPrev
        and inPrev
        sta tr                  ; pressed this frame
        lda SWCHA               ; the stick, for the menu: 7 right, 6 left, 5 down, 4 up
        eor #$FF
        and #$F0
        tay
        eor stPrev
        sty stPrev
        and stPrev
        sta ts                  ; pushed this frame

        ldx state
        cpx #ST_LOAD2
        bne .notFill
        ldx #4                  ; the loader, in slice 4, in place of the controls
        jmp FarCall
.notFill
        cpx #ST_LOAD1
        beq .rts
        cpx #ST_EDIT
        bcc .title
        jmp .game

        ; ---- the title: the menu, or the logo alive
.title  cpx #ST_ATTRACT
        bne .menu
        lda tr
        ora ts
        bne .back               ; anything stops the show
        lda gen+1
        cmp #FATTRACT_GENS
        bcc .rts
.back   jmp FToTitle
.rts    rts
.menu   lda tr                  ; SELECT counts as a push down
        and #$02
        asl
        asl
        asl
        asl
        ora ts
        beq .still
        sta ts
        and #$20
        bne .down
        lda ts
        and #$10
        bne .up
        rts                     ; left or right: nothing on this menu
.down   inc game                ; down, and round to the top
        lda game
        cmp #FNLINES
        bcc .moved
        lda #0
        beq .wrap
.up     dec game                ; up, and round to the bottom
        bpl .moved
        lda #FNLINES-1
.wrap   sta game
.moved  lda #0                  ; and the show waits again
        sta rpt
        rts
.still  lda tr                  ; fire or RESET starts the game
        and #$81
        beq .idle
        ldx game
        lda FGameSlice,x
        beq .mine
        sta leave               ; another program: its slice, and one
        rts
.mine   lda #0
        sta flags
        lda #1                  ; with the first pattern
        bne FLoadIt
.idle   lda frame
        bne .rts
        inc rpt
        lda rpt
        cmp #FATTRACT_AFTER
        bcc .rts
        lda #ST_ATTRACT         ; let the logo live
        sta state
        rts
FToTitle
        lda #FL_TITLE
        sta flags
        lda #0
        sta rpt
FLoadIt sta pattern             ; A = the pattern to load
        lda #ST_LOAD1
        sta state
        lda #0
        sta fhold
        rts

        ; ---- the game
.game   lda optS                ; the second joystick: left and right change
        beq .noSwap             ; the rule, if the settings say so
        lda SWCHA
        eor #$FF
        and #$0C                ; 3 right, 2 left
        tay
        eor stPrev2
        sty stPrev2
        and stPrev2             ; pushed this frame
        beq .noSwap
        ldx optR
        and #$08
        beq .left
        inx                     ; right: the next rule, and round
        cpx #FRULES
        bcc .rule
        ldx #0
        beq .rule
.left   dex                     ; left: the one before, and round
        bpl .rule
        ldx #FRULES-1
.rule   stx optR
.noSwap lda tr
        and #$02                ; SELECT: the next pattern, then the title
        beq .noSel
        lda #8                  ; the sound of a new pattern, as on 96 by 80
        sta AUDF0
        sta sndVol
        lda #4
        sta AUDC0
        lda #0
        sta flags
        ldy pattern
        iny
        cpy #FNPAT
        bcs FToTitle
        tya
        bne FLoadIt             ; always: pattern 0 is the title's
.noSel  cpx #ST_EDIT
        beq .edit
        lda tr                  ; running: fire or RESET pauses
        and #$81
        beq .rts3
        lda row
        bmi .toEdit             ; between generations: stop now
        lda #ST_RUNONE          ; otherwise finish this one first
        .byte $2C
.toEdit lda #ST_EDIT
        sta state
.rts3   rts

.edit   lsr tr                  ; RESET runs. C = RESET, tr bit 6 = fire
        bcc .noRun
.goRun  lda #0                  ; RESET, or fire held: run
        sta fhold
        lda #ST_RUN
        bit SWCHB
        bpl .go
        lda #ST_RUNONE          ; right difficulty at A: one generation
.go     sta state
        rts

.noRun  bit tr                  ; fire pressed: flip the cell
        bvc .noFire
        jsr FCellAddr
        lda FG_R,x
        eor tp
        sta FG_W,x
        and tp                  ; what the cell is now is what fire paints
        beq .clear
        lda #FL_PAINT
.clear  sta flags
        lda #31
        sta AUDF0
        lda #12
        sta AUDC0
        lda #6
        sta sndVol
        lda #1
        sta fhold

.noFire lda SWCHA               ; the stick, with repeat
        and #$F0
        cmp #$F0
        bne .held
        lda #0
        sta rpt
        bit inPrev              ; the stick is still. Fire held since a press
        bpl .let                ; here, for long enough: put the cell back as
        lda fhold               ; it was, and run
        beq .rts2
        inc fhold
        lda fhold
        cmp #FHOLD
        bcc .rts2
        jsr FCellAddr
        lda FG_R,x
        eor tp
        sta FG_W,x
        jmp .goRun
.let    lda #0
        sta fhold
        rts
.held   sta s0
        lda #0                  ; fire held while the stick is pushed paints:
        sta fhold               ; it is not a hold to run
        lda rpt
        bne .wait
        lda #FFIRST_DELAY
        sta rpt
        bne .move
.wait   dec rpt
        bne .rts2
        lda #FREPEAT_DELAY
        sta rpt
.move   lda s0                  ; 0 = pushed: 7 right, 6 left, 5 down, 4 up
        asl
        bcs .noR
        inc cursX
.noR    asl
        bcs .noL
        dec cursX
.noL    asl
        bcs .noD
        inc cursY
.noD    asl
        bcs .noU
        dec cursY
.noU    lda cursX
        bpl .x1
        lda #FCOLS-1
.x1     cmp #FCOLS
        bcc .x2
        lda #0
.x2     sta cursX
        lda cursY
        bpl .y1
        lda #FROWS-1
.y1     cmp #FROWS
        bcc .y2
        lda #0
.y2     sta cursY
        lda inPrev              ; fire held: paint the new cell
        bpl .rts2
        jsr FCellAddr
        lda FG_R,x
        ora tp
        bit flags
        bmi .set
        eor tp
.set    sta FG_W,x
.rts2   rts

; FCellAddr: the cursor's cell. X = its byte's offset from the grid, tp =
; its mask.
        SUBROUTINE
FCellAddr
        ldx cursX
        lda FColMask,x
        sta tp
        ldy cursY
        lda FRowOff2,y
        clc
        adc FColByte,x
        tax
        rts

; FPos: PosObject from pos.inc again, for this slice. A = x, X = object.
; On a multiple of 8, so that its loop never crosses a page.
        ALIGN 8
        SUBROUTINE
FPos
        sec
        sta WSYNC
.div
        sbc #15
        bcs .div
        IF ((.div) / 256) != ((.div+4) / 256)
            ECHO "FPos's loop crosses a page"
            ERR
        ENDIF
        eor #7
        asl
        asl
        asl
        asl
        sta.wx HMP0,x
        sta RESP0,x
        rts

        include "fast2.inc"

Slice2End
        ECHO "slice 2 bytes free:", [$F7FD - Slice2End]d
        ORG $17FD
        RORG $F7FD
        jmp FEnter              ; where Restart comes in

; =====================================================================
; Slice 3: the engine.
; =====================================================================
        ORG $1800, $FF
        RORG $F000

; FWork: engine units while the timer has more than Y ticks and the state
; is odd. FarCall comes in here.
        SUBROUTINE
FWork
        cpy #$FF                ; the four-colour game, for its counts
        bne .fast
        jmp QStep
.fast   jsr FRuleNow            ; a rule other than Life needs longer units,
        ora frule               ; now or for the generation under way
        beq .lim
        tya
        clc
        adc #FRUNIT_TICKS-FUNIT_TICKS
        tay
.lim    sty lim
.l      lda state
        lsr
        bcc .ret
        lda INTIM
        cmp lim
        bcc .ret
        jsr FGenUnit
        jmp .l
.ret    rts

        include "fastengine.inc"
        include "fast3.inc"
        include "quad3.inc"
        include "fastrule.inc"
        FRULE_TERMS
Slice3Gap
        ECHO "slice 3 bytes before the table:", [$F600 - Slice3Gap]d

        ALIGN 256
FPopCnt
I       SET 0
        REPEAT 256
        .byte (I&1)+((I>>1)&1)+((I>>2)&1)+((I>>3)&1)+((I>>4)&1)+((I>>5)&1)+((I>>6)&1)+((I>>7)&1)
I       SET I+1
        REPEND

        FRULE_MORE

Slice3End
        ECHO "slice 3 bytes free:", [$F800 - Slice3End]d

; =====================================================================
; Slice 4: the pattern loader and the patterns.
;
; Loading a pattern takes two steps, because one would not fit beside a
; frame's other work. FLoadClear runs in overscan: it empties the grid,
; or for soup fills most of it. FLoadFill runs at the top of the next
; frame, in place of the controls: it writes the pattern's rows, or for
; soup fills the rest.
; =====================================================================
        ORG $2000, $FF
        RORG $F000

; FLoad: whichever step the state asks for. FarCall comes in here.
        SUBROUTINE
FLoad
        cpy #$FE                ; the colours, from the frame
        bne .load
        jmp FHue
.load   lda state
        cmp #ST_LOAD1
        bne FLoadFill
        lda #$FF
        sta row
        lda #0
        sta gen
        sta gen+1
        sta gen+2
        jsr FPatPtr
        beq .soup
        lda #0                  ; the grid and the ghost row
        ldx #5*FROWS+FW
.c      dex
        sta FG_W,x
        bne .c
        beq .done
.soup   ldx #5*FROWS
.s      dex
        lda rng
        lsr
        bcc .t
        eor #$B8
.t      sta rng
        sta FG_W,x
        cpx #FSOUP_SPLIT
        bne .s
.done   lda #ST_LOAD2
        sta state
        rts

; FPatPtr: rd = the pattern's table. Z set if it is soup. Y = 0.
        SUBROUTINE
FPatPtr
        ldx pattern
        lda FPatLo,x
        sta rd
        lda FPatHi,x
        sta rd+1
        ldy #0
        lda (rd),y
        cmp #$FE
        rts

        SUBROUTINE
FLoadFill
        jsr FPatPtr
        bne .next
        ldx #FSOUP_SPLIT        ; soup: the rest of the grid
.s      dex
        lda rng
        lsr
        bcc .t
        eor #$B8
.t      sta rng
        sta FG_W,x
        cpx #0
        bne .s
        beq .fin
.next   lda (rd),y              ; a row number, then its 5 bytes
        bmi .fin
        tax
        iny
        lda FRowOff4,x
        tax
        lda #FW
        sta t1
.row    lda (rd),y
        sta FG_W,x
        iny
        inx
        dec t1
        bne .row
        beq .next
.fin    lda #ST_EDIT
        bit flags
        bvc .st
        lda #ST_TITLE
.st     sta state
        rts

        include "fast4.inc"
        .byte "B3/S23 FOR THE ATARI 2600. M-NETWORK E7 CARTRIDGE: 16K ROM, 2K RAM."

; The settings screen shares this slice. It is a program of its own.
        include "setup.inc"

; FHue: pfCol, the cells' colour, and bgCol, the grid's background. The
; logo changes hue. In black and white the cells are white. Otherwise they
; are the rule's colour, or by the settings' HUE they step through FHues
; every 100, 500 or 1,000 generations: eight colours on black, then black
; cells on the same eight.
        SUBROUTINE
FHue
        lda #0
        sta bgCol
        bit flags
        bvc .game
        lda frame               ; the logo
        and #$F0
        ora #$0A
        bne .cells              ; always
.game   lda SWCHB
        and #$08
        bne .colour
        lda #FCELL_BW
        bne .cells              ; always
.colour ldx optH
        bne .gens
        ldx optR
        lda FRuleCol,x
        bne .cells              ; always
.gens   HUE_STEP s0
        cmp #8                  ; the second eight: black cells on a colour
        and #7
        tax
        lda FHues,x
        bcc .cells
        sta bgCol
        lda #0
.cells  sta pfCol
        rts

; the cells' colour by the settings' RULE: Life, Maze, Walled Cities,
; Coral, Day and Night, Seeds
FRuleCol .byte FCELL_COL,$1C,$FA,$4C,$6C,$AC
        IF * - FRuleCol != FRULES
            ECHO "FRuleCol and FRULES disagree"
            ERR
        ENDIF
FHues   HUES


Slice4End
        ECHO "slice 4 bytes free:", [$F7FD - Slice4End]d
        ORG $27FD, $FF
        RORG $F7FD
        jmp SEnter              ; where Restart comes in
