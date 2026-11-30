; B3/S23: Conway's Game of Life on the Atari 2600.
;
; A 16K M-Network cartridge (E7): 2K of RAM, no processor of its own.
; Three programs share it. Each has its own frame, kernel and engine, and
; the console's RAM is cleared on the way from one to the other.
;
; The 96 by 80 game. Its grid is in the 1K block of RAM. While that block
; is mapped the only ROM in reach is the last 1.5K, $FA00-$FFFF, so the
; kernel, the engine and everything else that touches the grid lives
; there. The rest of it is in 2K slices that take the grid's place at
; $F000 when they run:
;
;   slice 0   the frame, the controls, the status line, the sound
;   slice 1   the pattern loader and the patterns
;
; The title and the 40 by 38 game, in fast.inc. Their grid is in a RAM
; page, which is always mapped:
;
;   slice 2   the frame, the kernel, the controls, the title, the strip
;   slice 3   the engine
;   slice 4   the pattern loader and the patterns
;
; Red v Blue, in duel.inc. Its board is in another RAM page:
;
;   slice 5   the frame, the kernel, the controls, the strip
;   slice 6   the engine
;
; The console starts on the title.
;
; Documented opcodes only.

        processor 6502
        include "vcs.h"

; The frame. Lines 0-2 VSYNC, 3-47 picture off, 48-220 picture on,
; 221-261 picture off.
;   48       blank
;   49-58    the status line: five rows of two lines
;   59       the top wall
;   60-219   the grid: eighty rows of two lines
;   220      the bottom wall
VBLANK_TIM      = 53            ; expires in line 47
OVERSCAN_TIM    = 48            ; expires in line 261
        include "frame.inc"
        include "hue.inc"

JOB_TICKS       = 19            ; the loader starts a unit only with 18 whole ticks left: 1,152 cycles

ROWS            = 80
COLS            = 96
NCOL            = 12
TEXT_ROWS       = 5
X0              = 32            ; the grid's left edge, on even frames
DELAY           = 14            ; frames before a held joystick repeats
REPEAT          = 2             ; and frames between repeats
HOLD            = 40            ; frames fire is held still, in edit mode, to run
NOTE_VOL        = 10            ; a generation's note, as loud as the other games'
CELLS_A_UNIT    = 6             ; cells the loader plots in one unit of work
BLANK           = 10            ; the blank digit
NAME_BYTES      = 6             ; a pattern's name on the status line: 12 letters
CARD_ROW        = 30            ; where the test card puts the cursor
CARD_COL        = 50

MODE_EDIT       = 0
MODE_RUN        = 1

; where the engine is in a generation
S_GHOST         = 0             ; copy row 0 for the last row to read
S_PREP          = 1             ; fetch a row to sum
S_SUM           = 2             ; sum it, as many bytes as there is time for
S_TOT           = 3             ; a row's totals, as many bytes as there is time for
S_APPLY         = 4             ; write the row back
SKIPS           = 3             ; empty rows the engine may pass over in one unit

; The title and the 40 by 38 game. Its frame: lines 0-2 VSYNC, 3-51
; picture off, 52-218 picture on, 219-261 picture off.
FVBLANK_TIM     = 57            ; expires in line 51
FOVERSCAN_TIM   = 50            ; expires in line 261
FUNIT_TICKS     = 22            ; a unit starts only with 21 whole ticks left: 1,344 cycles
FVB_TICKS       = FUNIT_TICKS+6 ; and 384 more at the top for the strip
FRUNIT_TICKS    = 30            ; a unit of a rule other than Life: 29 whole ticks, 1,856 cycles
FRULES          = 6             ; Life and five others: the settings' RULE
FROWS           = 38
FCOLS           = 40
FW              = 5             ; bytes a row
FTOPROWS        = 25            ; rows 0-24 are the kernel's first loop
FGRID           = 3             ; the grid's offset in RAM page 1
FGHOST          = 5*FROWS       ; "row 38", after the grid: old row 0, or empty for walls
FROW0           = 5*(FROWS-1)   ; row 0's offset from the grid
FSOUP_SPLIT     = 95            ; soup: offsets from here up in one frame, the rest in the next
FMENUROWS       = 19            ; the title shows rows 0-18 of the grid, lines 66-141
FMENU_FIRST     = 146           ; the scanline the menu's first strip starts on
FMENU_PITCH     = 15            ; scanlines from one line of the menu to the next
FNLINES         = FNGAMES       ; the menu's lines
FMENU_TAIL      = 219-(FMENU_FIRST+12+FMENU_PITCH*(FNLINES-1))  ; and from the last to overscan
FMENU_LIT       = $0E           ; the chosen line's colour
FMENU_DIM       = $06           ; and the others'

; Odd states run the engine.
ST_TITLE        = 0             ; the logo, waiting
ST_ATTRACT      = 1             ; the logo, alive
ST_EDIT         = 2
ST_RUN          = 3
ST_LOAD1        = 4             ; a pattern asked for: clear in overscan
ST_RUNONE       = 5             ; finish this generation, then edit
ST_LOAD2        = 6             ; then fill at the top of the next frame

FL_PAINT        = $80           ; flags: what a held fire paints
FL_TITLE        = $40           ; flags: the load under way is the title's

FFIRST_DELAY    = 16
FREPEAT_DELAY   = 3
FHOLD           = 40            ; frames fire is held still, in edit mode, to run
FNOTE_VOL       = 10
FATTRACT_AFTER  = 2             ; times the frame counter wraps, about 8 seconds
FATTRACT_GENS   = $03           ; hundreds of generations before the logo comes back
FCURSOR_COL     = $9A           ; the 96 by 80 game's cursor colour too
FCELL_COL       = $CA
FCELL_BW        = $0E
FSTRIP_COL      = $0C

; Red v Blue. Its frame: lines 0-2 VSYNC, 3-51 picture off, 52-226 picture
; on, 227-261 picture off.
DVBLANK_TIM     = 57            ; expires in line 51
DOVERSCAN_TIM   = 40            ; expires in line 261
DUNIT_TICKS     = 27            ; a unit starts only with 26 whole ticks left: 1,664 cycles
DVB_TICKS       = DUNIT_TICKS+5 ; and 320 more at the top for the status digits
DROWS           = 20
DW              = 2
DPLANE          = DROWS*DW      ; 40 bytes a colour
DBLUEOFF        = DPLANE+DW     ; blue, as an offset from red

DST_SETUP       = 0             ; both players place their cells
DST_RUN         = 1
DST_OVER        = 2

DSTART_CELLS    = $10           ; BCD: the console places 10. Players place what the settings say
DMAX_DROPS      = 9
DGAME_GENS      = 240           ; unless the menu's setting says otherwise
DFIRST_DELAY    = 16
DREPEAT_DELAY   = 4
DNOTE_VOL       = 10
DAI_PATIENCE    = 24            ; cells the console looks at for a good drop before it takes a fair one

DRED_COL        = $46
DBLUE_COL       = $86
DRED_CURSOR     = $4E
DBLUE_CURSOR    = $8E
DRED_WIN        = $42
DBLUE_WIN       = $82
DDRAW_COL       = $06
DBAR_COL        = $0C
DSTRIP_COL      = $0C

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

; RAM page 0. The engine's working space, the status line, and a buffer
; the loader fills for the ROM that can reach the grid to copy in.
HB0     = 0                     ; three buffers of row sums: 12 bytes of
HB1     = 32                    ; bit 0, then 12 of bit 1
HB2     = 64
NXT     = 96                    ; the row being summed, with a guard byte each side: 14
N3      = 112                   ; cells whose nine-cell total is 3: 12
N4      = 128                   ; cells whose total is 4: 12
GHOST   = 144                   ; old row 0, for the last row to read: 12
TXT     = 160                   ; the status line: twelve arrays of 5, bottom row first
BUF     = 220                   ; 20 bytes on their way to the grid

TX0     = pgR+TXT
TX1     = pgR+TXT+5
TX2     = pgR+TXT+10
TX3     = pgR+TXT+15
TX4     = pgR+TXT+20
TX5     = pgR+TXT+25
TX6     = pgR+TXT+30
TX7     = pgR+TXT+35
TX8     = pgR+TXT+40
TX9     = pgR+TXT+45
TX10    = pgR+TXT+50
TX11    = pgR+TXT+55

; RAM page 1: the 40 by 38 grid.
FG_R    = pgR+FGRID             ; read here
FG_W    = pgW+FGRID             ; and written here
FK1     = FG_R+5*(FROWS-FTOPROWS)-3 ; the kernel's base for rows 0-24
FK2     = FG_R-3                ; and for rows 25-37
FK3     = FG_R+5*(FROWS-FMENUROWS)-3    ; and for the title's rows 0-18

; RAM page 2: Red v Blue's board. Blue must sit DBLUEOFF bytes after red,
; and each colour's ghost row straight after its plane: the engine reads
; "row 20" as the ghost.
Dred    = pgR                   ; read here
Dredg   = Dred+DPLANE
Dblue   = Dred+DBLUEOFF
Dblueg  = Dblue+DPLANE
DredW   = Dred+pgW-pgR          ; and written here
DredgW  = Dredg+pgW-pgR
DblueW  = Dblue+pgW-pgR
DbluegW = Dblueg+pgW-pgR

        SEG.U ram
        ORG $80
; The settings, kept from one program to the next. Each is a slider's
; place on the settings screen: src/setup.inc.
opt     ds 1                    ; generations: 0 for no limit, or 1 to 5 for 100, 200, 300, 500 or 800
optC    ds 1                    ; Red v Blue: the cells a player may place: 5, 6, 8, 10, 12, 15 or 20
optD    ds 1                    ; Red v Blue: the drops a player starts with, 0 to 9
optR    ds 1                    ; the 40 by 38 game's rule: 0 Life, then FRULES-1 others
optS    ds 1                    ; 1: the second joystick changes the rule in the 40 by 38 game. 0: it does not
optH    ds 1                    ; the Life games' colour: 0 by the rule, 1 to 3 a new one every 100, 500 or 1,000 generations
frame   ds 1
slice   ds 1                    ; the slice to map again on the way out of the fixed ROM
leave   ds 1                    ; go to another program at the end of this frame: its slice, and one
from    ds 1                    ; the slice this program was entered from
; the engine
step    ds 1                    ; where the engine is in a generation
phase   ds 1                    ; whose sums are being made: the last row's, the first's, the row below's
row     ds 1                    ; the row being worked out
ri      ds 1                    ; the index of the row being summed. $FF: the ghost row
sy      ds 1                    ; the next byte of a row to sum or total
tk      ds 1                    ; the timer when this unit of work began
gen     ds 3                    ; generations, BCD, low byte first
run     ds 1                    ; the engine is running
stop    ds 1                    ; stop it when this generation is done
tick    ds 1                    ; a generation was finished, or a pattern loaded
busy    ds 1                    ; rows worked out so far this generation
act     ds 1                    ; and in the one before
pA0     ds 2                    ; the sums of the row above: bit 0
pA1     ds 2                    ; and bit 1
pC0     ds 2                    ; of this row
pC1     ds 2
pB0     ds 2                    ; of the row below
pB1     ds 2
wB0     ds 2                    ; the same buffer as pB, to write
wB1     ds 2
hiA     ds 1                    ; each buffer's sums are zeros outside the bytes
hiC     ds 1                    ; lo to hi. hi = 0 says all of it is zeros: a row
hiB     ds 1                    ; with a cell in it always reaches byte 1 or beyond
loA     ds 1
loC     ds 1
loB     ds 1
nlo     ds 1                    ; N3 is zeros outside nlo to nhi
nhi     ds 1
elo     ds 1                    ; the byte the loop under way ends on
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
; the kernel
sv      ds 1                    ; the stack pointer, while the kernel borrows it
cur     ds 1                    ; the row index the cursor is on, or $FF
cCol    ds 1                    ; the cells' colour
wS      ds 1                    ; PF1 for the side walls
wT      ds 1                    ; PF1 for the top and bottom walls
wF      ds 1                    ; PF2 for them
; the game
mode    ds 1
pat     ds 1                    ; the pattern
cx      ds 1                    ; the cursor: column
cy      ds 1                    ; and row
bl      ds 1                    ; the frame it last moved on, for its blink
pm      ds 1                    ; bit 7: Plot sets the cell. Clear: it flips it
swPrev  ds 1                    ; RESET and SELECT last frame
fPrev   ds 1                    ; the fire button last frame
joyT    ds 1                    ; frames until a held joystick moves again
snd0    ds 1                    ; each voice's volume, falling
snd1    ds 1
dg      ds 6                    ; the count's six digits
; the loader
job     ds 1                    ; 0, or where the loader is
auto    ds 1                    ; run when the pattern is in
jf      ds 1                    ; the next piece of the grid to fill
jx      ds 1                    ; where it is in the noise
jp      ds 2                    ; the next run
jr      ds 1                    ; the run being drawn: row
jc      ds 1                    ; column
jn      ds 1                    ; cells left
jd      ds 1                    ; step
jk      ds 1
fh      ds 1                    ; frames fire has been held still since a press in edit mode, or 0
ramEnd

; The title and the 40 by 38 game use the bytes from here up in their own
; way. They share the engine's temporaries above, row, gen and rd.
        ORG pA0                 ; over the 96 by 80 engine's pointers and ranges
hA      ds 2*FW                 ; sums of the row above
hC      ds 2*FW                 ; of this row
        IF * > rd
            ECHO "the 40 by 38 game's sums run into rd, which it shares"
            ERR
        ENDIF
        ORG sv
hB      ds 2*FW                 ; of the row below
tq      ds 1
state   ds 1
cursX   ds 1                    ; 0-39
cursY   ds 1                    ; 0-37
curRowS ds 1                    ; the kernel's index on the cursor's row, in its
curRowZ ds 1                    ; first loop or its second; else $FF
pattern ds 1
inPrev  ds 1                    ; held last frame: 7 fire, 1 select, 0 reset
stPrev  ds 1                    ; the stick last frame: 5 down, 4 up
fhold   ds 1                    ; frames fire has been held still since a press in edit mode, or 0
rpt     ds 1                    ; stick repeat; on the title, the idle count
sndVol  ds 1
pop     ds 1                    ; cells counted this generation, mod 256
rng     ds 1                    ; 8-bit LFSR, never 0
flags   ds 1
game    ds 1                    ; the title's choice
pfCol   ds 1                    ; the cells' colour this frame
lim     ds 1                    ; the timer value the engine stops at
T48Ptr  ds 12                   ; the strip
T48Line ds 1
T48Tmp  ds 1
stPrev2 ds 1                    ; the second joystick last frame: 3 right, 2 left
bgCol   ds 1                    ; the grid's background: 0, or a colour behind black cells
ramEndF

; Red v Blue uses the bytes from step up in its own way.
        ORG step
DpenR   ds DW                   ; the row waiting to be written
DpenB   ds DW
Dscratch                        ; free between engine units:
DcurR   ds DW
DcurB   ds DW
De      ds 1
Df      ds 1
Dp      ds 1
Dq      ds 1
Dt0     ds 1
Dt1     ds 1
DtA     ds 1
DtB     ds 1
DtX     ds 1
DtU     ds 1
DtO     ds 1
Drowoff ds 1                    ; next row, 40 and 41 the counts, $FF between
Dstate  ds 1
Dcx     ds 2                    ; cursor columns, 0-15: red, blue
Dcy     ds 2                    ; cursor rows, 0-19
DcurRow ds 2                    ; Dcy*2 when the cursor shows, else $FF
Ddrops  ds 2
Dgen    ds 2                    ; generations, low byte first
Dacc    ds 2                    ; 15 for each generation, less the game's length each time the bar steps
Dbar    ds 1                    ; the time bar: 0 at the start to 15 at the end
DpopH   ds 2                    ; cells, BCD hundreds: red, blue
DpopL   ds 2                    ; BCD tens and units
DinPrev ds 1                    ; held: 7 red fire, 6 blue fire, 1 select, 0 reset
Drpt    ds 2                    ; stick repeat countdowns
DsndVol ds 1
Dflags  ds 1                    ; bit 0 red, bit 1 blue: a drop asked for
Dlim    ds 1                    ; the timer value the engine stops at
DcellMax ds 1                   ; the cells a player may place, in BCD
; The four-colour game uses Red v Blue's bytes above, and these.
Qphase  ds 1                    ; where its engine is in a generation
Qi      ds 1                    ; the next byte of the board to count
Qcnt    ds 4                    ; each colour's cells
Qdrops  ds 4                    ; and drops
Qdx     ds 4                    ; where each colour's drop was asked for: column
Qdy     ds 4                    ; and row
QbarL   ds 4                    ; each colour's bar, as the left PF2
QbarR   ds 4                    ; and the right
QbgCol  ds 1                    ; the winner's colour
Qreq    ds 1                    ; the controls ask the frame for a new game
QlineCnt ds 1                   ; the kernel's counter
QcellMax ds 1                   ; the cells a colour may have
Dai     ds 1                    ; bit 0 red, bit 1 blue: the console plays this colour
Drng    ds 1                    ; 8-bit LFSR, never 0
DaiTx   ds 2                    ; where the console means to drop: column
DaiTy   ds 2                    ; and row, or $FF while it is still looking
DaiTry  ds 2                    ; cells looked at since its last choice
DramEnd

; Overlays on the scratch bytes, used only between engine units.
DT48Ptr  = DcurR                ; 12 bytes
DT48Line = DtX
DT48Tmp  = DtU
DlineCnt = DtX                  ; the kernel's line-pair counter, after the strip
DbgCol   = DtO                  ; the background below the strip, set in line 64

; The stack has the top 12 bytes, $F4 to $FF. gates.py checks that no
; program goes deeper.
; The settings screen uses the bytes from step up in its own way.
        ORG step
sRowNo  ds 1                    ; the row being drawn
sLit    ds 1                    ; the row that is lit
sPadHi  ds 1                    ; scanlines of this frame on which paddle 0's line had charged
sPadRef ds 1                    ; that count when the lit row was lit
sArmed  ds 1                    ; the dial has moved since then
sSeen   ds 1                    ; a paddle is plugged in: its dial has been turned
sWarm   ds 1                    ; frames left before the paddle's count is believed
sPrev   ds 1                    ; held last frame: 7 right, 6 left, 5 down, 4 up, 1 a switch, 0 fire
sT0     ds 1
sT1     ds 1
sT2     ds 1
sT3     ds 1
sTxt    ds 6*7                  ; the seven rows' characters
sFill   ds 7                    ; each row's bar, as PF2
sCol    ds 7                    ; each row's colour
ST48Ptr ds 12                   ; the strip
ST48Line ds 1
ST48Tmp ds 1
SramEnd

        IF ramEnd > $F4 || ramEndF > $F4 || DramEnd > $F4 || SramEnd > $F4
            ; DramEnd comes after the four-colour game's bytes too
            ECHO "RAM overflows into the stack reserve"
            ERR
        ENDIF
        ECHO "RAM ends at", ramEnd, ramEndF, DramEnd, SramEnd

; ---------------------------------------------------------------------
; One line of six strips. Both sprites show three copies 32 pixels apart,
; player 1 sixteen pixels right of player 0, so the six copies are six
; strips of eight pixels with eight-pixel gaps. A line shows six of
; twelve arrays. The next frame moves both sprites eight pixels right and
; shows the other six, so every pixel is lit every other frame.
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
;
; The cursor is the ball. The stack pointer sits on ENABL through the
; grid, so php writes the Z flag of "is this the cursor's row?" into the
; ball's enable bit, and pla puts the stack pointer back.

; HLINE: {1}-{6} = the six arrays, left to right. {7} = 0 or 1, the frame.
; {8} = 1 with the cursor.
        MAC HLINE
        lda {1},y               ; 4
        sta GRP0                ; 7
        lda {2},y               ; 11
        sta GRP1                ; 14
        ldx {5},y               ; 18
        IF {8}
        cpy cur                 ; 21
        php                     ; 24: ENABL
        pla                     ; 28
        ELSE
        nop
        nop
        nop
        nop
        nop                     ; 28
        ENDIF
        IF {7}
        nop
        nop
        nop
        nop                     ; 36
        ELSE
        nop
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

; =====================================================================
; Slice 0: the frame, the controls, the status line, the sound.
; =====================================================================
        SEG code
        ORG $0000, $FF
        RORG $F000

        jmp QLogic              ; FarCall comes in here, from the four-colour game

; Strip: the status line, lines 49 to 58, and the top wall on line 59.
; It goes straight on into the grid, and returns from there.
        SUBROUTINE
Strip
        ldy #TEXT_ROWS-1
        lda frame
        lsr
        bcs StB
StA     sta WSYNC
        HLINE TX0,TX2,TX4,TX6,TX8,TX10,0,0
        sta WSYNC
        HLINE TX0,TX2,TX4,TX6,TX8,TX10,0,0
        dey
        bpl StA
        bmi StEnd
StB     sta WSYNC
        HLINE TX1,TX3,TX5,TX7,TX9,TX11,1,0
        sta WSYNC
        HLINE TX1,TX3,TX5,TX7,TX9,TX11,1,0
        dey
        bpl StB
StEnd   sta WSYNC               ; line 59
        lda #0
        sta GRP0
        sta GRP1
        lda wT
        sta PF1
        lda wF
        sta PF2
        lda cCol
        sta COLUP0
        sta COLUP1              ; 29
        jmp FarGrid             ; 32
StripEnd
        SAME_PAGE StA, StEnd

; ---------------------------------------------------------------------
; ColdPages: at power-on, clear all four RAM pages.
        SUBROUTINE
ColdPages
        ldy #3
.page   lda PAGE0,y
        lda #0
        tax
.pclr   sta pgW,x
        inx
        bne .pclr
        dey
        bpl .page
        rts

; Init: Restart jumps here, in overscan with the timer running, with the
; console's RAM and the TIA cleared.
        SUBROUTINE
Init
        lda PAGE0               ; this game's RAM page
        lda #0                  ; an empty status line
        ldx #NCOL*TEXT_ROWS-1
.txt    sta pgW+TXT,x
        dex
        bpl .txt
        lda #3                  ; a button still held from before is not a press
        sta swPrev
        lda #$80
        sta fPrev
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
        lda #NCOL-1             ; nothing is known to be zeros: every buffer's
        sta hiA                 ; sums may be anything from byte 0 to byte 11
        sta hiC
        sta hiB
        sta nhi
        lda #6                  ; three copies, 32 pixels apart
        sta NUSIZ0
        sta NUSIZ1
        lda #5                  ; the playfield reflected, and in front of the players
        sta CTRLPF
        lda #12
        sta AUDC0
        lda #4
        sta AUDC1
        IFCONST CARD
        lda #CARD_COL
        sta cx
        lda #CARD_ROW
        sta cy
        lda #1
        sta job                 ; load pattern 0, the test card, and stay still
        ELSE
        lda #COLS/2
        sta cx
        lda #ROWS/2
        sta cy
        lda #1
        sta job                 ; load pattern 0
        sta auto                ; and run it
        ENDIF
        jmp HiTail

MainLoop
        FRAME_START
        inc frame
        lda mode                ; the cursor is on show only in edit mode
        bne .noBall
        lda cx
        clc
        adc #X0+1
        ldx #4
        jsr PosObject
.noBall lda frame               ; both sprites to this frame's place, in one
        and #1                  ; line: player 0 at 32 or 40, player 1 sixteen
        tax                     ; pixels right of it
        sta WSYNC
        lda PlaceP0,x           ; 4
        sta HMP0                ; 7
        lda PlaceP1,x           ; 11
        sta HMP1                ; 14
        jsr Return              ; 26
        nop                     ; 28
        nop                     ; 30
        sta RESP0               ; 33: pixel 36, less the 4 or plus the 4 in HMP0
        nop                     ; 35
        sta RESP1               ; 38: pixel 51, less 3 or plus 5
        sta WSYNC
        sta HMOVE
        jsr Logic
        sta HMCLR               ; long after the HMOVE
        jsr Work
        VBLANK_END              ; line 48
        jsr Strip               ; lines 49 to 220: the status line, then the grid
        sta WSYNC
        lda #0
        sta PF1
        sta PF2
        OVERSCAN_START          ; line 221
        lda leave               ; SELECT went past the last pattern: the title
        beq .stay
        ldy #2
        jmp Restart
.stay   jsr Work
HiTail  OVERSCAN_END
        jmp MainLoop

; Work: units of work for as long as the timer has room: the loader's
; while a pattern is coming in, then the engine's while it runs.
        SUBROUTINE
Work
.l      lda job
        beq .eng
        lda INTIM
        cmp #JOB_TICKS
        bcc .x
        jsr FarJob
        jmp .l
.eng    lda run
        beq .x
        ldx opt                 ; the menu's setting: stop at so many generations.
        beq .go                 ; The engine stops at the end of a generation if
        lda gen                 ; it is told to before, so tell it during the
        cmp #$99                ; one before. No generation is shorter than one
        bne .go                 ; of these calls
        lda gen+1
        cmp GenLim-1,x
        bne .go
        lda gen+2
        bne .go
        lda #1
        sta stop
.go     jmp FarEngine
.x
Return  rts
; the generation before each of the setting's limits: its hundreds, in BCD
GenLim  .byte $00,$01,$02,$04,$07
; the settings' HUE colours: hue.inc
Hues    HUES

; ---------------------------------------------------------------------
; Logic: once a frame, with the picture off.
        SUBROUTINE
Logic
        ldx #0                  ; colours
        lda SWCHB
        and #$08
        bne .col
        ldx #3
.col    lda Palette,x
        sta cCol
        txa                     ; in colour, the settings' HUE may step the
        bne .hued               ; cells through eight colours by the generations
        ldx optH
        beq .hued0
        HUE_STEP s0
        and #7
        tax
        lda Hues,x
        sta cCol
.hued0  ldx #0
.hued   lda Palette+1,x
        sta COLUPF
        lda Palette+2,x         ; the status line's colour, until the grid:
        ldy mode                ; while paused, the cursor's colour
        bne .lit
        lda Palette+1,x
.lit    sta COLUP0
        sta COLUP1
        lda #0                  ; walls, if the left difficulty switch is at A
        bit SWCHB
        bvc .wall
        lda #$FF
.wall   sta wF
        and #$1F
        sta wT
        and #$10
        sta wS

        IFNCONST CARD
        lda SWCHB               ; RESET and SELECT, newly pressed, in tX
        eor #$FF
        and #3
        tax
        eor swPrev
        stx swPrev
        and swPrev
        sta tX
        lda INPT4               ; fire, newly pressed, in bit 7 of tA
        eor #$80
        and #$80
        tax
        eor fPrev
        stx fPrev
        and fPrev
        sta tA
        lda job
        beq .ready
        jmp .show               ; a pattern is coming in
.ready  lda tX
        and #2
        beq .noSel
        ldx pat                 ; SELECT: the next pattern
        inx
        cpx #NPAT
        bcc .pat
        inc leave               ; after the last, the title
        jmp .show
.pat    stx pat
        lda #1
        sta job
        lda #0
        sta auto
        sta fh
        lda #8                  ; the sound of a new pattern
        sta snd1
        sta AUDF1
        lda #4
        sta AUDC1
        jmp .show

.noSel  lda mode
        beq .edit
        lda run
        bne .going
        sta mode                ; the engine stopped itself: edit
        jmp .show
.going  lda tX
        lsr
        bcs .pause              ; RESET or fire: pause when this generation is done
        lda tA
        bpl .toShow
.pause  lda #1
        sta stop
.toShow jmp .show

.edit   lda tX
        lsr
        bcc .noRun
.goRun  lda #0                  ; RESET, or fire held: run
        sta fh
        lda #MODE_RUN
        sta run
        sta mode
        lda SWCHB               ; right difficulty at A: one generation
        asl
        lda #0
        rol
        sta stop
        jmp .show
.noRun  lda SWCHA
        eor #$FF
        and #$F0
        bne .dir
        sta joyT
        beq .fire
.dir    sta tX
        lda #0                  ; fire held while the stick is pushed draws:
        sta fh                  ; it is not a hold to run
        lda joyT
        beq .first
        dec joyT
        bne .fire
        lda #REPEAT
        bne .setT
.first  lda #DELAY
.setT   sta joyT
        asl tX
        bcc .nr
        inc cx                  ; right
        lda cx
        cmp #COLS
        bcc .nr
        lda #0
        sta cx
.nr     asl tX
        bcc .nl
        dec cx                  ; left
        bpl .nl
        lda #COLS-1
        sta cx
.nl     asl tX
        bcc .nd
        inc cy                  ; down
        lda cy
        cmp #ROWS
        bcc .nd
        lda #0
        sta cy
.nd     asl tX
        bcc .nu
        dec cy                  ; up
        bpl .nu
        lda #ROWS-1
        sta cy
.nu     lda frame
        sta bl
        bit fPrev
        bpl .show
        lda #$80                ; moved with fire held: paint
        bne .plot
.fire   lda tA
        bmi .press
        bit fPrev               ; no new press. Fire held still since a press
        bpl .let                ; here, for long enough: put the cell back as
        lda fh                  ; it was, and run
        beq .show
        inc fh
        lda fh
        cmp #HOLD
        bcc .show
        lda #0
        sta pm
        ldx cx
        ldy cy
        jsr FarPlot
        jmp .goRun
.let    lda #0
        sta fh
        beq .show               ; always
.press  lda #1
        sta fh
        lda #0                  ; fire, newly pressed: flip the cell
.plot   sta pm
        ldx cx
        ldy cy
        jsr FarPlot
        lda #6                  ; a click, the same in every game
        sta snd1
        lda #31
        sta AUDF1
        lda #12
        sta AUDC1
.show
        ENDIF

        ldx #$FF                ; the cursor: its row index, or nowhere
        IFCONST CARD
        ldx #ROWS-1-CARD_ROW
        ELSE
        lda mode
        ora job
        bne .hide
        lda frame
        sec
        sbc bl
        and #16
        bne .hide               ; it blinks, and is lit just after it moves
        lda #ROWS-1
        sec
        sbc cy
        tax
        ENDIF
.hide   stx cur

        ldx #1                  ; both voices fade, by 2 a frame
.fade   lda snd0,x
        sta AUDV0,x
        beq .faded
        sec
        sbc #2
        bcs .vol
        lda #0
.vol    sta snd0,x
.faded  dex
        bpl .fade

        IFNCONST CARD
        lda tick                ; a new count to show
        bne .count
        ENDIF
        rts
.count  lda #0
        sta tick
        lda act                 ; a note for the generation, one of the eight
        lsr                     ; the other games play: the more rows had
        lsr                     ; anything to do, the higher
        cmp #8
        bcc .note
        lda #7
.note   tax
        lda Notes,x
        sta AUDF0
        lda #NOTE_VOL
        sta snd0
        ldx #2                  ; six digits, the first in dg
        ldy #0
.d      lda gen,x
        lsr
        lsr
        lsr
        lsr
        sta dg,y
        iny
        lda gen,x
        and #$0F
        sta dg,y
        iny
        dex
        bpl .d
        ldy #0                  ; blank the zeros in front
.z      lda dg,y
        bne .put
        lda #BLANK
        sta dg,y
        iny
        cpy #5
        bne .z
.put
; DIGROW: buffer row {1} of the count's three bytes
        MAC DIGROW
        ldx dg
        lda DigH{1},x
        ldx dg+1
        ora DigL{1},x
        sta pgW+TXT+45+{1}
        ldx dg+2
        lda DigH{1},x
        ldx dg+3
        ora DigL{1},x
        sta pgW+TXT+50+{1}
        ldx dg+4
        lda DigH{1},x
        ldx dg+5
        ora DigL{1},x
        sta pgW+TXT+55+{1}
        ENDM
        DIGROW 0
        DIGROW 1
        DIGROW 2
        DIGROW 3
        DIGROW 4
        rts

; cells, playfield (the cursor and the walls), status line: colour, then black and white
Palette .byte $CA,$9A,$0E, $0C,$06,$0C
; a generation's note, by rows at work / 4: A3 C4 D4 E4 A4 C5 D5 E5 on AUDC 12
Notes   .byte 23,19,17,15,11,9,8,7
; the fine shift that puts each player in place: even frames, odd frames
PlaceP0 .byte $40,$C0
PlaceP1 .byte $30,$B0

        include "pos.inc"
        include "digits.inc"

        include "quad0.inc"

Slice0End
        ECHO "slice 0 bytes free:", [$F7FD - Slice0End]d
        ORG $07FD, $FF
        RORG $F7FD
        jmp Init                ; where Restart comes in

; =====================================================================
; Slice 1: the pattern loader and the patterns.
; =====================================================================
        ORG $0800, $FF
        RORG $F000

; JobUnit: one unit of the loader's work. job is 1 to start, 2 while the
; grid is being cleared or filled with soup, 3 while cells are drawn, 4
; to finish.
        SUBROUTINE
JobUnit
        ldx job
        dex
        beq JobStart
        dex
        bne .not2
        jmp JobFill
.not2   dex
        bne .not3
        jmp JobPlot
.not3   lda #0                  ; done
        sta job
        inc tick
        lda auto
        sta run
        sta mode
        rts

JobStart
        lda #0
        sta run
        sta stop
        sta step                ; S_GHOST
        sta busy
        sta act
        sta gen
        sta gen+1
        sta gen+2
        sta jf
        sta jn
        ldx pat
        lda PatLo,x
        sta jp
        lda PatHi,x
        sta jp+1
        lda NameLo,x
        sta rd
        lda NameHi,x
        sta rd+1
        ldy #5*NAME_BYTES-1     ; the name, on the status line
.name   lda (rd),y
        sta pgW+TXT,y
        dey
        bpl .name
        lda frame               ; a different soup every time
        sta jx
        inc job
        rts

; JobFill: piece jf of the grid, 20 bytes of one column array: zeros, or
; noise where the soup goes.
        SUBROUTINE
JobFill
        ldx pat
        lda PatKind,x
        beq .zeros
        lda jf                  ; soup: quarters 1 and 2
        clc
        adc #1
        and #2
        beq .zeros
        lda jf                  ; of arrays 2 to 9
        cmp #2*4
        bcc .zeros
        cmp #10*4
        bcs .zeros
        ldx #19
.noise  ldy jx
        lda Noise,y
        sta pgW+BUF,x
        inc jx
        dex
        bpl .noise
        bmi .copy
.zeros  lda #0
        ldx #19
.zero   sta pgW+BUF,x
        dex
        bpl .zero
.copy   lda jf
        and #3
        tax
        ldy QuarterTop,x
        lda jf
        lsr
        lsr
        tax
        jsr FarCopy
        inc jf
        lda jf
        cmp #4*NCOL
        bne .x
        inc job
.x      rts
QuarterTop
        .byte 79,59,39,19

; JobPlot: a few cells of the pattern's runs.
        SUBROUTINE
JobPlot
        lda #CELLS_A_UNIT
        sta jk
        lda #$80
        sta pm
.cell   lda jn
        bne .have
        ldy #0
        lda (jp),y
        bmi .done
        sta jr
        iny
        lda (jp),y
        sta jc
        iny
        lda (jp),y
        sta jn
        iny
        lda (jp),y
        sta jd
        lda jp
        clc
        adc #4
        sta jp
        bcc .have
        inc jp+1
.have   ldx jc
        ldy jr
        jsr FarPlot
        lda jc
        clc
        adc jd
        sta jc
        dec jn
        dec jk
        bne .cell
        rts
.done   inc job
        rts

        include "patterns.inc"

        IFCONST CARD
; The 96 by 80 test card's pattern takes this slice's last room, and that
; build has no controls, so nothing in it can reach the four-colour game.
QEnter  jmp QEnter
        ELSE
        include "quad1.inc"
        ENDIF

Slice1End
        ECHO "slice 1 bytes free:", [$F7FD - Slice1End]d
        ORG $0FFD, $FF
        RORG $F7FD
        jmp QEnter              ; where Restart comes in

        include "fast.inc"

        include "duel.inc"

; =====================================================================
; Slice 7. Its first 512 bytes are never seen: the RAM page sits there.
; The rest, $FA00-$FFFF, is always mapped.
; =====================================================================
        ORG $3800, $FF
        RORG $F800
        ds 512, $FF

; FarGrid: the grid, lines 60 to 219, and the bottom wall on line 220.
; The status line's kernel jumps here at cycle 32 of line 59, with the
; top wall in the playfield. The wall has to stay until the beam is past
; it and be gone before the next line, so the two writes that turn it
; into the side walls are timed: PF2 after cycle 60, PF1 after cycle 71.
        SUBROUTINE
FarGrid
        bit RAM1K               ; 36
        tsx                     ; 38
        stx sv                  ; 41
        ldx #ENABL              ; 43
        txs                     ; 45
        ldy #ROWS-1             ; 47
        lda frame               ; 50
        lsr                     ; 52
        nop                     ; 54
        nop                     ; 56
        lda #0                  ; 58
        sta PF2                 ; 61
        lda wS                  ; 64
        bcs .odd                ; 66, or 67 taken
        nop                     ; 68
        sta PF1                 ; 71
HiA     sta WSYNC               ; 74
        HLINE COL0,COL2,COL4,COL6,COL8,COL10,0,1
        sta WSYNC
        HLINE COL0,COL2,COL4,COL6,COL8,COL10,0,1
        dey
        bpl HiA
        bmi HiEnd
.odd    nop                     ; 69
        sta PF1                 ; 72
HiB     sta WSYNC               ; 75
        HLINE COL1,COL3,COL5,COL7,COL9,COL11,1,1
        sta WSYNC
        HLINE COL1,COL3,COL5,COL7,COL9,COL11,1,1
        dey
        bpl HiB
HiEnd   sta WSYNC               ; line 220
        lda wT
        sta PF1
        lda wF
        sta PF2
        lda #0
        sta GRP0
        sta GRP1
        sta ENABL
        ldx sv
        txs
HiKernelEnd
; FarRet: map the caller's slice again, and return to it.
FarRet
        ldx slice
        lda SLICE0,x
        rts
        SAME_PAGE FarGrid, HiEnd

; FarEngine: units of the engine's work for as long as the timer has room
; for the next one, or until the engine is told to stop and a generation
; is done.
        SUBROUTINE
FarEngine
        bit RAM1K
.l      ldx step
        lda INTIM
        sta tk
        cmp StepMin,x
        bcc .x
        jsr EngineUnit
        lda step
        bne .l                  ; in the middle of a generation
        lda stop
        beq .l
        lda #0
        sta run
        sta stop
.x      jmp FarRet
; The fewest timer ticks each kind of unit may start with. A unit must be
; done with a whole tick, 64 cycles, to spare. The ghost row, fetching a
; row and writing one back take a fixed time. Summing and totalling take
; as many bytes as fit, and these are enough for one.
StepMin .byte 10,14,11,6,9

; FarJob: one unit of the loader's work, which is in slice 1.
FarJob
        lda SLICE0+1
        inc slice
        jsr JobUnit
        dec slice
        jmp FarRet

; FarCall: call the routine at the start of slice X, and come back to
; this slice. Y and the zero page carry anything it needs.
FarCall
        lda slice
        pha
        stx slice
        lda SLICE0,x
        jsr $F000
        pla
        sta slice
        tax
        lda SLICE0,x
        rts

; FarPlot: set or flip the cell at row Y, column X.
FarPlot
        bit RAM1K
        jsr Plot
        jmp FarRet

; FarCopy: the 20 bytes of BUF into column array X, from index Y down.
        SUBROUTINE
FarCopy
        bit RAM1K
        jsr SetCol
        ldx #19
.c      lda pgR+BUF,x
        sta (wr),y
        dey
        dex
        bpl .c
        jmp FarRet

; SetCol: rd and wr point at column array X.
SetCol
        lda OffLo,x
        sta rd
        sta wr
        lda OffHi,x
        ora #>hrW
        sta wr+1
        ora #>hrR
        sta rd+1
        rts

; Plot: the cell at row Y, column X. Set it if bit 7 of pm is set, else
; flip it.
        SUBROUTINE
Plot
        txa
        and #7
        sta tA
        txa
        lsr
        lsr
        lsr
        tax
        jsr SetCol
        tya
        eor #$FF
        clc
        adc #ROWS               ; 79 - row
        tay
        ldx tA
        lda Mask8,x
        bit pm
        bmi .set
        eor (rd),y
        sta (wr),y
        rts
.set    ora (rd),y
        sta (wr),y
        rts

; ---------------------------------------------------------------------
        SUBROUTINE
Reset
        COLD_START
        lda #3                  ; the settings as they start: no limit,
        sta optC                ; 10 cells, 3 drops, Life, the second
        sta optD                ; joystick changing the rule, and the
        lda #1                  ; colour by the rule
        sta optS
        ; Emulators tell an M-Network cartridge by how it touches its
        ; hotspots. Gopher2600 looks for an lda of one, Stella for this sta.
        lda SLICE0+5
        sta RAM1K               ; the 1K of RAM at $F000
        lda #0
        tax
.clr    sta hrW,x
        sta hrW+$100,x
        sta hrW+$200,x
        sta hrW+$300,x
        inx
        bne .clr
        lda SLICE0
        jsr ColdPages
        lda #1                  ; a timer for the first frame's wait to see run out
        sta TIM64T
        ldy #2                  ; the title
        IFCONST CARD
        ldy #0                  ; or the 96 by 80 test card
        ENDIF
        IFCONST CARDD
        ldy #5                  ; or Red v Blue's
        ENDIF
        IFCONST CARDQ
        ldy #1                  ; or the four-colour game's
        ENDIF
; Restart: start the program in slice Y afresh: 0, the 96 by 80 game, 2,
; the title and the 40 by 38 game, 5, Red v Blue, 1, the four-colour game,
; or 4, the settings. It tells the new
; program where it was called from. It clears the console's RAM, but for
; the six settings, and the
; TIA's registers from $04 up, and jumps to the end of that slice. With
; the new program's own start that takes 1,600 to 2,300 cycles, so it is
; done in overscan, with the timer the old program set still running, and
; the new one waits for it. The frame is whole.
Restart
        lda slice               ; where from: kept in the last byte of RAM
        ldx #$FF                ; while the rest is cleared
        txs
        pha
        lda #0                  ; all but the first six bytes, the settings,
        ldx #$78                ; and the last
.zp     sta opt+6,x
        dex
        bpl .zp
        ldx #CXCLR-NUSIZ0
.tia    sta NUSIZ0,x
        dex
        bpl .tia
        pla
        sta from
        sty slice
        lda SLICE0,y
        jmp $F7FD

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
; The work comes in units, each started only if the timer has room for
; it. Summing a row and totalling a row are loops over its twelve bytes
; that can stop after any byte and go on in the next unit, so a unit does
; as many bytes as there is time for and little of a frame is left idle.

; ReadPrep: the row at index Y into NXT, with the cells beyond each end.
; Y = $FF reads the ghost row. Returns with Z set if the row is empty.
        SUBROUTINE
ReadPrep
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
        rts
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
.g      lda pgR+GHOST,x
        sta pgW+NXT+1,x
        dex
        bpl .g
        jsr Scan                ; once a generation, so there is time to look
        beq .rts
.guards bit SWCHB               ; the cells beyond each end of the row
        bvs .walls
        lda pgR+NXT+NCOL
        sta pgW+NXT
        lda pgR+NXT+1
        sta pgW+NXT+NCOL+1
        jmp .full
.walls  lda #0
        sta pgW+NXT
        sta pgW+NXT+NCOL+1
.full   lda #1
.rts    rts

; SumLoop: the sums of bytes Y down to tEnd+1 of the row in NXT, into the
; buffer at wB. 68 cycles a byte.
        SUBROUTINE
SumLoop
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
        cpy tEnd
        bne .h
        rts

; SumEmpty: the row is empty, so its sums are zeros.
        SUBROUTINE
SumEmpty
        lda hiB
        beq .rts                ; the buffer holds zeros already
        jsr ClearB
        sta hiB                 ; A is 0
        lda #NCOL-1
        sta loB
.rts    rts

; ClearB: zeros over the part of the buffer at wB that may hold anything.
; Returns A = 0. Keeps X.
        SUBROUTINE
ClearB
        lda #0
        ldy hiB
.c      sta (wB0),y
        sta (wB1),y
        cpy loB
        beq .d
        dey
        bpl .c
.d      rts

; Scan: X = the first byte of the row in NXT with a cell in it. Z set and
; X = NCOL if the row is empty.
        SUBROUTINE
Scan
        ldx #0
.s      lda pgR+NXT+1,x
        bne .d
        inx
        cpx #NCOL
        bne .s
.d      rts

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
        ldx hiA
        lda hiC
        sta hiA
        lda hiB
        sta hiC
        stx hiB
        ldx loA
        lda loC
        sta loA
        lda loB
        sta loC
        stx loB
        rts

; Totals: for bytes Y down to tEnd+1 of the row, which cells have a
; nine-cell total of 3, into N3, and which of 4, into N4. 171 cycles a
; byte.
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

; SetEnd: there is time for A bytes. tEnd = where the loop from sy must
; stop: sy - A, or the byte before elo if that is every byte left.
        SUBROUTINE
SetEnd
        sta t1
        lda sy
        sec
        sbc t1
        bcc .floor
        adc #0                  ; C is set: one more, the last byte this unit does
        cmp elo
        bcs .ok
.floor  lda elo
.ok     sec
        sbc #1
        sta tEnd
        ldy sy
        rts

; APPLY: the new byte of column {1} at row index Y: T = 3, or T = 4 and
; alive now.
        MAC APPLY
        lda COL{1},y
        and pgR+N4+{1}
        ora pgR+N3+{1}
        sta COL{1}+WR,y
        ENDM

; EngineUnit: one unit of work. tk = the timer as it starts.
        SUBROUTINE
EngineUnit
        ldx step
        beq .ghost
        dex
        beq .prep
        dex
        bne .not2
        jmp .sum
.not2   dex
        bne .not3
        jmp .tot
.not3   jmp .apply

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
        ldy #0                  ; first the sums of what is above row 0: the
        sty phase               ; last row, index 0, or with walls nothing,
        bit SWCHB               ; which is what the ghost row now holds
        bvc .wrap
        dey
.wrap   sty ri
        inc step                ; S_PREP
        rts

.prep   lda #SKIPS
        sta tEnd
.again  ldy ri
        jsr ReadPrep
        bne .full
        lda hiA                 ; an empty row. If the rows above and below
        ora hiC                 ; it are empty too, and their sums are known
        ora hiB                 ; to be zeros, there is nothing to do or to
        bne .slow               ; turn round: on to the next row, a few to
        lda phase               ; a unit
        cmp #2
        bne .slow
        inc row
        dec ri
        lda row
        cmp #ROWS
        bne .more
        jmp .done
.more   dec tEnd
        bne .again
        rts
.slow   lda tEnd                ; only as the first thing in a unit: there
        cmp #SKIPS              ; is not the time for it after skipping rows
        bne .rts2
        jsr SumEmpty
        jmp .summed
.full   jsr Scan                ; the row's cells are in bytes X to Y
        ldy #NCOL-1
.last   lda pgR+NXT+1,y
        bne .ends
        dey
        bne .last
.ends   txa                     ; its sums reach a byte further each way. A
        beq .whole              ; cell in the first or last byte may reach
        cpy #NCOL-1             ; round the edge: then the whole row
        beq .whole
        dex
        iny
        bne .have               ; always
.whole  ldx #0
        ldy #NCOL-1
.have   cpx loB                 ; the buffer must be zeros outside X to Y. It
        beq .left               ; is, if what it held last reached no further
        bcs .wipe
.left   cpy hiB
        bcs .fits
.wipe   stx t1
        sty tA
        jsr ClearB
        ldx t1
        ldy tA
.fits   stx loB
        stx elo
        sty hiB
        sty sy
        inc step                ; S_SUM
.rts2   rts

.sum    lda tk                  ; 68 cycles a byte: a byte for each tick
        sec                     ; past the tenth, which leaves time to work
        sbc #10                 ; out where the totals go and clear N3
        jsr SetEnd
        jsr SumLoop
        sty sy
        iny
        cpy elo
        bne .rts                ; more to sum
.summed ldx phase
        beq .p0
        dex
        beq .p1
        lda hiA                 ; the row below is summed
        ora hiC
        ora hiB
        bne .work
        jmp .next               ; nothing here, above or below
.work   inc busy
        lda loA                 ; the totals can be other than 0 only where
        cmp loC                 ; one of the three rows' sums can: X to Y
        bcc .lo1
        lda loC
.lo1    cmp loB
        bcc .lo2
        lda loB
.lo2    tax
        lda hiA
        cmp hiC
        bcs .hi1
        lda hiC
.hi1    cmp hiB
        bcs .hi2
        lda hiB
.hi2    tay
        cpx nlo                 ; N3 must be zeros outside X to Y, as the
        beq .nleft              ; buffer above. N4 need not be: it only counts
        bcs .nwipe              ; where a cell is alive
.nleft  cpy nhi
        bcs .nfits
.nwipe  stx t1
        lda #0
        ldx nhi
.nw     sta pgW+N3,x
        cpx nlo
        beq .nwd
        dex
        bpl .nw
.nwd    ldx t1
.nfits  stx nlo
        stx elo
        sty nhi
        sty sy
        lda #S_TOT
        sta step
.rts    rts
.p0     jsr Rotate              ; the last row is summed: now the first
        inc phase
        lda #ROWS-1
        bne .toPrep
.p1     jsr Rotate              ; the first row is summed: now the row below it
        inc phase
        lda #0
        sta row
        lda #ROWS-2
.toPrep sta ri
        lda #S_PREP
        sta step
        rts

.tot    lda tk                  ; 171 cycles a byte: three bytes for every
        sec                     ; eight ticks past the third
        sbc #3
        sta t1
        asl
        adc t1
        lsr
        lsr
        lsr
        jsr SetEnd
        jsr Totals
        sty sy
        iny
        cpy elo
        bne .rts                ; more to total
        inc step                ; S_APPLY
        rts

.apply  lda #ROWS-1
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
        inc row
        lda #ROWS-2             ; the row below the next one, still old: index
        sec                     ; 78 - row, which is $FF, the ghost, for the
        sbc row                 ; last row
        sta ri
        lda #S_PREP
        sta step
        lda row
        cmp #ROWS
        beq .done
        rts
.done   lda busy                ; the generation is done
        sta act
        lda #S_GHOST
        sta busy
        sta step
        inc tick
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
        rts
EngineEnd

        include "tables.inc"

CodeEnd
        ECHO "fixed ROM bytes free:", [$FFE0 - CodeEnd]d

        ORG $3FFA
        RORG $FFFA
        .word Reset
        .word Reset
        .word Reset
