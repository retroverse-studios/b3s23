; setup.inc: the settings screen, a fourth program, in the spare room of
; slice 4. Six sliders and DONE:
;
;   GEN    how many generations a game runs: opt
;   CELL   Red v Blue: the cells each player may place: optC
;   DROP   Red v Blue: the drops each player starts with: optD
;   RULE   the 40 by 38 game's rule, shown by its name: optR
;   SWAP   whether the second joystick changes the rule in that game: optS
;   HUE    the Life games' colour, by the rule or by the generations: optH
;
; A row is a strip of six characters, the slider's name and its value, and
; under it a bar as long as the value. The lit row is brighter.
;
; A joystick: up and down choose a row, left and right change its value,
; fire goes on to the next row, and on DONE goes back to the title.
; A paddle: the dial sets the lit row's value and the button goes on.
; SELECT and RESET go back to the title.
;
; The paddle. VBLANK's bit 7 holds the paddles' lines at ground through
; overscan, and clearing it as the picture starts lets them charge. Every
; scanline of the picture that is not part of a strip asks whether paddle
; 0's line has charged yet, and SPadHi counts those that say yes: SPOLLED
; if it charged at once, 0 if it never did. So the dial's place is a count
; of scanlines, and the console needs no arithmetic to read it.
;
; A paddle's button arrives on the pin a joystick uses for "right". So the
; console has to know which is plugged in. A joystick's line never
; charges, and some emulators answer with a count that never changes. So
; a paddle is there once the count has moved 3 scanlines from where it
; rested when the screen opened, and stays there until the screen is left.
;
; Turning to another row must not change its value at once, or the dial's
; place would be forced on every row passed through. So the dial does
; nothing to a row until it has moved 3 scanlines from where it was when
; the row was lit.
;
; Nothing here is cut into units of work: the frame is counted in
; scanlines from the end of vertical blank to the start of overscan.
;
;   lines 0-2      VSYNC
;   3-25           picture off: the controls
;   26-231         the picture, 206 lines: 1, 14 that ask, seven rows of 26, then 9 that ask
;   232-261        picture off, and the paddles' lines held at ground

SVBLANK_TIM     = 26            ; expires early in line 25: six sliders to show, and a paddle to read
SOVERSCAN_TIM   = 35            ; expires in line 261
STOP            = 14            ; scanlines above the first row
SGAP            = 5             ; and after each row's bar
SBOTTOM         = 206-1-STOP-SROWS*26   ; the first line of the picture asks nothing
SLIT            = $0E           ; the lit row's colour
SDIM            = $06           ; and the others'

; SEnter: Restart jumps here, in overscan with the timer running, with the
; console's RAM and the TIA cleared, but for the settings themselves.
        SUBROUTINE
SEnter
        lda #1
        sta CTRLPF              ; the playfield reflected: a bar grows from the middle
        ldx #6*SROWS-1
.t      lda STemplate,x
        sta sTxt,x
        dex
        bpl .t
        lda #>SFont             ; the high bytes of the strip's six pointers
        ldx #10
.hi     sta ST48Ptr+1,x
        dex
        dex
        bpl .hi
        lda #$FF                ; a button still held from before is not a press
        sta sPrev
        lda #3                  ; frames before the paddle's count is believed
        sta sWarm
        jmp STail

SMain
        FRAME_START_T SVBLANK_TIM
        inc frame
        jsr SLogic
        lda #0
        sta sPadHi
        VBLANK_END              ; line 26: the picture on, and the paddles let go

        ldx #STOP
        jsr SPolls
        lda #0
        sta sRowNo
SRow    sta WSYNC               ; a row's first line. This and the next set
        lda sRowNo              ; the strip's six pointers: 6 * row + 5 is
        asl                     ; the row's last character
        adc sRowNo
        asl
        adc #5
        tay
        ldx #10
.w      lda sTxt,y
        sta ST48Ptr,x
        dey
        dex
        dex
        bpl .w
        ldx sRowNo
        ldy sCol,x
SRowSync
        sta WSYNC
        bit frame               ; 3
        tya                     ; 5
        jsr SText48             ; 11, as the strip expects: 12 lines
        ldx sRowNo              ; the strip's thirteenth line
        lda sCol,x
        sta COLUPF
        ldx #2                  ; two lines clear of the words
        jsr SPolls
        ldx sRowNo
        lda sFill,x
        jsr SBar                ; the bar: 3 lines
        ldx #2
        jsr SPolls
        lda #0
        jsr SBar                ; and off
        ldx #SGAP
        jsr SPolls
        inc sRowNo
        lda sRowNo
        cmp #SROWS
        bne SRow
        ldx #SBOTTOM
        jsr SPolls
        sta WSYNC               ; line 232
        lda #$82                ; the picture off, and the paddles' lines to ground
        sta VBLANK
        lda #SOVERSCAN_TIM
        sta TIM64T
        ldy leave
        beq STail
        dey
        jmp Restart
STail   OVERSCAN_END
        jmp SMain

; SBar: a scanline that starts with A in PF2, and asks the paddle.
SBar    sta WSYNC
        sta PF2                 ; 3
        jmp SAsk
; SPolls: X scanlines that ask the paddle.
SPolls  jsr SPoll
        dex
        bne SPolls
        rts
; SPoll: one scanline. It takes the same time whatever the paddle says.
SPoll   sta WSYNC
SAsk    lda INPT0               ; bit 7: the line has charged
        asl
        lda sPadHi
        adc #0
        sta sPadHi
        rts

; ---------------------------------------------------------------------
; SLogic: the controls, once a frame, with last frame's count of the
; paddle in sPadHi.
        SUBROUTINE
SLogic
        lda SWCHA               ; held: 7 right, 6 left, 5 down, 4 up,
        eor #$FF                ; 1 SELECT or RESET, 0 fire
        and #$F0
        sta sT0
        lda SWCHB
        and #$03
        cmp #$03
        beq .noSw
        lda #$02
        .byte $2C               ; bit abs: skips the next lda
.noSw   lda #$00
        ora sT0
        bit INPT4
        bmi .noFire
        ora #$01
.noFire tay
        eor sPrev
        sty sPrev
        and sPrev
        sta sT0                  ; pressed this frame

        lda sSeen               ; is a paddle there? Only a dial that has been
        bne .known              ; turned says so
        lda sWarm
        beq .watch
        dec sWarm               ; the first frames here: where the dial rests,
        lda sPadHi              ; if there is one
        sta sPadRef
        jmp .known
.watch  lda sPadHi
        sec
        sbc sPadRef
        bcs .far
        eor #$FF
        adc #1
.far    cmp #3
        bcc .known
        sta sSeen               ; anything but 0
        lda sPadHi              ; and the lit row keeps its value until the
        sta sPadRef             ; dial moves again
.known
        lda sT0
        and #$02
        beq .stay
.back   lda #2+1                ; SELECT or RESET: the title, in slice 2
        sta leave
        rts
.stay   lda sT0                  ; up and down
        and #$10
        beq .notUp
        dec sLit
        bpl .moved
        lda #SROWS-1
        sta sLit
        bne .moved              ; always
.notUp  lda sT0
        and #$20
        bne .next
        lda sT0                  ; fire goes on. So does a paddle's button,
        lsr                     ; which is the pin a joystick calls right
        bcs .on
        lda sSeen
        beq .value
        bit sT0
        bpl .value
.on     lda sLit
        cmp #SROWS-1
        beq .back               ; on DONE: back to the title
.next   inc sLit
        lda sLit
        cmp #SROWS
        bcc .moved
        lda #0
        sta sLit
.moved  lda sPadHi              ; a row newly lit: the dial does nothing to it
        sta sPadRef             ; until it has moved from here
        lda #0
        sta sArmed
        beq .show               ; always

.value  ldx sLit
        cpx #SROWS-1
        beq .show               ; DONE has no value
        bit sT0                  ; left: one less
        bvc .notL
        lda opt,x
        beq .notL
        dec opt,x
.notL   lda sSeen               ; right: one more, with a joystick
        bne .dial
        bit sT0
        bpl .show
        lda opt,x
        cmp SMax,x
        bcs .show
        inc opt,x
        bne .show               ; always
.dial   lda sArmed              ; a paddle: has the dial moved from where it
        bne .set                ; was when this row was lit?
        lda sPadHi
        sec
        sbc sPadRef
        bcs .pos
        eor #$FF
        adc #1
.pos    cmp #3
        bcc .show
        sta sArmed              ; anything but 0
.set    lda sPadHi              ; the value is how many steps the count holds
        ldy #0
.div    cmp SStep,x
        bcc .got
        sbc SStep,x
        iny
        bne .div
.got    tya
        cmp SMax,x
        bcc .fits
        lda SMax,x
.fits   sta opt,x

.show   ldx #SROWS-2            ; each slider's words, its bar and its colour
.each   lda SWordAt,x
        sta sT1                  ; this slider's words start here
        lda SValLen,x
        sta sT2
        tay                     ; value * its length, by adding
        lda #0
.mul    clc
        adc opt,x
        dey
        bne .mul
        clc
        adc sT1
        sta sT1                  ; its value's first character in SWords
        ldy SValAt,x
        sty sT3                  ; and where that goes in the row
.ch     ldy sT1
        lda SWords,y
        ldy sT3
        sta sTxt,y
        inc sT1
        inc sT3
        dec sT2
        bne .ch
        lda SFillAt,x
        clc
        adc opt,x
        tay
        lda SFills,y
        sta sFill,x
        dex
        bpl .each
        lda #0
        sta sFill+SROWS-1       ; DONE has no bar
        ldx #SROWS-1
.col    lda #SDIM
        cpx sLit
        bne .dim
        lda #SLIT
.dim    sta sCol,x
        dex
        bpl .col
        rts

        include "setupstrip.inc"    ; the strip's code: its loops must cross no page
SStripEnd
        SAME_PAGE ST48Prep, SStripEnd-1

        ALIGN 256
        include "setupfont.inc"     ; first in its page, so no glyph crosses one
        .byte $00,$00,$FC,$00,$00   ; 12: a dash
        .byte $FC,$CC,$CC,$C0,$FC   ; 13: G   ### #.. #.# #.# ###
        .byte $FC,$C0,$FC,$C0,$FC   ; 14: E   ### #.. ### #.. ###
        .byte $CC,$CC,$CC,$CC,$F0   ; 15: N   ##. #.# #.# #.# #.#
        .byte $FC,$C0,$C0,$C0,$FC   ; 16: C   ### #.. #.. #.. ###
        .byte $FC,$C0,$C0,$C0,$C0   ; 17: L   #.. #.. #.. #.. ###
        .byte $F0,$CC,$CC,$CC,$F0   ; 18: D   ##. #.# #.# #.# ##.
        .byte $CC,$CC,$F0,$CC,$F0   ; 19: R   ##. #.# ##. #.# #.#
        .byte $C0,$C0,$FC,$CC,$FC   ; 20: P   ### #.# ### #.. #..
        .byte $FC,$30,$30,$30,$FC   ; 21: I   ### .#. .#. .#. ###
        .byte $C0,$C0,$F0,$C0,$FC   ; 22: F   ### #.. ##. #.. #..
        .byte $CC,$CC,$CC,$FC,$CC   ; 23: M   #.# ### #.# #.# #.#
        .byte $CC,$CC,$FC,$CC,$FC   ; 24: A   ### #.# ### #.# #.#
        .byte $30,$30,$30,$30,$FC   ; 25: T   ### .#. .#. .#. .#.
        .byte $CC,$CC,$FC,$CC,$CC   ; 26: H   #.# #.# ### #.# #.#
        .byte $FC,$C0,$30,$0C,$FC   ; 27: Z   ### ..# .#. #.. ###
        .byte $FC,$CC,$CC,$CC,$CC   ; 28: U   #.# #.# #.# #.# ###
        .byte $CC,$FC,$CC,$CC,$CC   ; 29: W   #.# #.# #.# ### #.#
        .byte $CC,$CC,$F0,$CC,$CC   ; 30: K   #.# #.# ##. #.# #.#
SFontEndX
        SAME_PAGE SFont, SFontEndX-1

        include "setuptab.inc"
        IF SROWS != 7
            ECHO "the settings' RAM in main.asm is for seven rows"
            ERR
        ENDIF
