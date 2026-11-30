# B3/S23, cartridge 4: the one binary

Life on the Atari 2600, on a 16K M-Network cartridge (E7) with 2K of RAM and no processor of its own. NTSC. Documented opcodes only.

This is the cartridge everything is being gathered in. Decision 26 in `docs/decisions.md` has the order.

**Status, 2026-11-30:** a title with a menu worked by the joystick, Life on 96 by 80 cells, Life on 40 by 38 with five other rules to choose from and change as it runs, colours that can count the generations, Red v Blue for two players or one, a four-colour game for one or two against the console, and a settings screen. Every check below passes.

The folder and the ROM are still called `hires`, from when this was only the 96 by 80 game.

## 1. What the player sees

### The title

The logo, B3/S23, drawn in live cells, changing hue as it waits. Under it is the menu: 96X80 and 40X38, which are Life for one player named by its grid, DUEL, which is Red v Blue, QUAD, which is the four-colour game, and SETUP, which opens the settings. The chosen line is brighter and has an arrow.

| Control | What it does |
|---|---|
| Joystick up and down | Move the choice. It goes round at both ends. One push is one line |
| SELECT | The same as down |
| Fire or RESET | Start the chosen game, or open the settings |

Left alone for about eight seconds, the menu goes and the logo comes alive where it is. It runs by the rule for 300 generations, then the title comes back. Any button or a push of the stick stops the show.

The menu has five lines, and the screen has room for no more.

### The settings

Six sliders and DONE. Each slider is a row: its name, its value, and under them a bar that grows from the middle with the value. RULE's row is the rule's name alone, as six characters have no room for both. The lit row is brighter.

| Slider | What it sets | Values |
|---|---|---|
| GEN | How many generations a game runs. A Life game pauses there and RESET runs it on. Red v Blue ends there, and with no limit runs 240. It does not change the title's own show | `---` for no limit, 100, 200, 300, 500, 800 |
| CELL | Red v Blue: the cells each player may place | 5, 6, 8, 10, 12, 15, 20 |
| DROP | Red v Blue: the drops each player starts with | 0 to 9 |
| RULE | The 40 by 38 game's rule | LIFE, MAZE, CITIES, CORAL, NIGHT, SEEDS |
| SWAP | Whether the second joystick changes the rule in the 40 by 38 game | `--` for no, ON |
| HUE | The Life games' colour: the rule's, or a new one every so many generations | `---` for the rule's, 100, 500, 1K |

They start at no limit, 10, 3, Life, ON and the rule's colour, and are kept until the console is switched off.

| Control | With a joystick | With a paddle in the left socket |
|---|---|---|
| Choose a row | Up and down | |
| Change the lit row's value | Left and right | The dial |
| Go on to the next row. On DONE, back to the title | Fire | The button |
| Back to the title | SELECT or RESET | |

The console takes a paddle to be there once its dial has been turned. Until then the button means what a joystick's "right" means. A row newly lit keeps its value until the dial is turned.

### Life on 96 by 80

7,680 cells. A status line, then the grid. The grid is 96 pixels wide in the middle of the screen. A cell is one pixel wide and two scanlines tall, which is close to square on a television.

It starts on the Gosper glider gun, running.

| Control | In edit mode | While running |
|---|---|---|
| Joystick | Move the cursor. Held, it repeats. It wraps at the edges | |
| Fire | Flip the cell. Held while moving, it paints. Held still for 40 frames, it runs, and the cell is put back | Pause |
| RESET | Run | Pause |
| SELECT | The next pattern, paused. After the last, the title | The same |
| Left difficulty | B: the grid wraps. A: walls, shown as a box round the grid | |
| Right difficulty | B: RESET runs until paused. A: one generation | |
| Colour / B&W | Green cells, or white | |

A pause waits for the generation in hand to finish, which can take up to a second on a full grid.

**The status line** shows the pattern's name on the left and the generation count on the right, up to 999,999. It is white while the game runs and the cursor's blue while it is paused.

**The cursor** is one cell, in blue, and blinks. It shows only in edit mode.

**The patterns**, in SELECT order: glider gun, acorn, R-pentomino, four spaceships, five oscillators, diehard, an infinite row, soup, blank. `tools/make_tables.py` draws them. The soup is a random field in the middle 64 by 40 cells, different each time. The infinite row is a line of 28 cells in 39 that grows for ever on an endless grid.

**The sound** is a note as each generation ends, one of the eight the other games play. It is higher the more rows had anything in or beside them. A cell flipped makes a click, and a new pattern has a sound of its own.

### Life on 40 by 38

1,520 cells across the whole width of the screen, with no flicker. A cell is 4 pixels wide and 4 lines tall. The strip above shows the generation count.

It starts on the acorn, paused. The controls are the 96 by 80 game's. Walls show as a line above and below the grid, because every pixel at the sides is a cell. The cursor is a block the size of a cell, in the same blue, and the count turns that blue while the game is paused.

**The patterns**, in SELECT order: acorn, R-pentomino, the glider gun, three spaceships, pulsar, pentadecathlon, diehard, soup, blank. Then the title. `tools/make_fast.py` draws them.

**The sound** is a note as each generation ends, one of eight, chosen by the number of live cells.

**Other rules.** With RULE at anything but LIFE the game runs by that rule, and the cells take its colour:

| RULE | Rule | Cells |
|---|---|---|
| LIFE | B3/S23 | `$CA`, as before |
| MAZE | Maze, B3/S12345 | `$1C` |
| CITIES | Walled Cities, B45678/S2345 | `$FA` |
| CORAL | Coral, B3/S45678 | `$4C` |
| NIGHT | Day & Night, B3678/S34678 | `$6C` |
| SEEDS | Seeds, B2/S | `$AC` |

The title's logo always runs by Life. The other games have no RULE: section 7 says why.

**The second joystick**, with SWAP at ON, steps the rule left and right, running or paused, and round at both ends. It changes the settings' RULE. The colour changes at once. The engine keeps the rule it started a generation with, and takes the new one at the next.

**HUE.** At 100, 500 or 1K the cells take a new colour every 100, 500 or 1,000 generations: eight colours on black, then black cells on the same eight as the background, sixteen steps and round again. The eight are `$CA $1C $EA $3A $4A $5A $6A $AC`, with no blue, so the cursor shows on all of them. The count of hundreds starts again past 9,999 generations, so the colours jump once there. In black and white the cells are white on black. The 96 by 80 game takes the same eight colours on black and starts again, with no black-cell half: it draws a cell every other frame, so a live cell shown black on colour would be black only every other frame and look half as dark as it should.

### Red v Blue

DUEL on the menu. Two players, two joysticks, one board of 16 by 20. Each colour lives by Conway's rules, and a newborn cell takes the colour most of its three parents have. That rule is Immigration, a two-player Life from 1971.

It is cartridge 2's game, moved in as it was. `games/02-red-v-blue/SPEC.md` has its rules in full. In short:

- **Setting up.** Red's cursor stays in the left half and blue's in the right. Fire places a cell of your colour, or takes one back, up to 10 each. The strip shows red's count, then blue's.
- **Running.** RESET starts. Each player has 3 drops: fire puts a cell under your cursor at the end of the generation, if the cell is empty. A player with cells earns another drop every 32 generations, up to 9. The bar under the counts is the time left.
- **The end.** After 240 generations, or the number the menu's setting gives, the background turns the winner's colour, or grey for a draw. RESET starts a new game.
- **One player.** A colour with no cells placed when RESET starts the game is played by the console. It begins with one of four sets of ten cells in its own half, and uses its drops. If neither colour has placed a cell, the console plays both.
- **SELECT is a step back.** From a game it stops for a new setup. With cells placed it clears the board. On an empty board it goes to the title.
- **Left difficulty** at A gives walls, as in the other games.

The rules and their numbers are still proposals. They need two players.

### Four colours

QUAD on the menu. Red v Blue's board with four colours: red, blue, green and yellow, numbered 0 to 3. One or two joysticks, and the console plays every colour that is left. Decision 45 has why it is built this way.

- **The rule.** A colour is two bits. A newborn cell takes each bit from the majority of its three parents. With two parents alike, that is their colour. With three different, the two whose colours share no bit cancel, red and yellow or blue and green, and the cell takes the third's.
- **Corners.** Red has the top left, blue the top right, green the bottom left and yellow the bottom right. Colours that cancel sit in opposite corners.
- **Setting up.** Both cursors go anywhere. A cursor is the colour of the corner it is in, and fire places a cell of that colour, or takes back a cell of any colour. Each colour may have 10 cells, or the settings' number.
- **Starting.** RESET. The left joystick plays red and the right plays blue. A colour with no cells is the console's and gets one of four sets of ten in its corner. Green and yellow are always the console's in the run, whoever placed their cells. With nothing placed the console plays all four.
- **Running.** Drops as in Red v Blue, for all four colours: 3 to start with or the settings' number, one more every 32 generations for a colour with cells, 9 at most. A console colour picks at random an empty cell, not on the board's edge, with two or three live neighbours. It has no cursor.
- **The screen.** Four bars, one a colour, a cell of bar for every four cells on the board. The time bar. The board, each cell two single lines of its colour in its eight.
- **The end.** After 240 generations, or the settings' number, the background turns the colour with most cells, or grey if two share the lead. RESET clears the board for a new setup.
- **SELECT** steps back as in Red v Blue, and the left difficulty at A gives walls.

Nobody has played it yet.

## 2. Flicker

This is the 96 by 80 game only. Each frame draws half of the columns, in six strips of eight pixels with gaps between. The next frame draws the other half in the gaps. So every cell is lit every other frame, and the picture flickers at 30 Hz. CommaVid's Video Life drew the same grid the same way in 1981.

The status line is drawn the same way and flickers the same. The cursor and the walls do not.

## 3. Speed

On 96 by 80 it depends on how much is alive, because the engine skips rows with nothing in them or beside them.

| Starting from | Generations a second |
|---|---|
| A glider | 12.2 |
| An R-pentomino | 8.5 |
| The glider gun | 6.2 |
| A random field, 8% full | 1.6 |
| A random field, half full | 1.0 |

Those are averages over the first 10 to 70 generations of each, from `tools/check_life.py`. The engine has about 5,000 cycles of each frame's 19,912. The rest draws the picture.

On 40 by 38 it is 6.2 generations a second whatever is alive, from `tools/check_fast.py`. A generation is 39 units of work, the longest 1,339 cycles, and takes 9.7 frames. By the other rules it is 3.2 generations a second, from `tools/check_rules.py`, with the longest unit 1,810 cycles.

Red v Blue runs at 5.5 generations a second, from `tools/check_duel.py`. A generation is 22 units, the longest 1,593 cycles, and a game of 240 generations lasts about 44 seconds.

The four-colour game runs at 2.7 generations a second, from `tools/check_quad.py`. A generation is two passes of Red v Blue's engine and then a count: 22.0 frames. The longest unit is 1,614 cycles. A game of 240 generations lasts about 89 seconds.

## 4. The cartridge

| Address | What |
|---|---|
| `$F000-$F7FF` | A 2K slice of ROM, or the 1K of RAM: written at `$F000`, read at `$F400` |
| `$F800-$F9FF` | One of four 256-byte pages of RAM: written at `$F800`, read at `$F900` |
| `$FA00-$FFFF` | The last 1.5K of the ROM, always there |

Five programs share the cartridge: the 96 by 80 game, the title with the 40 by 38 game, Red v Blue, the four-colour game, and the settings screen. Each has its own frame and kernel. The four-colour game came last and has no slice of its own. Its parts are in the room five slices had left.

| Slice | What | Free |
|---|---|---|
| 0 | 96 by 80: the frame, the controls, the status line and its kernel, the sound, the colour by HUE. Four colours: the controls, placing cells, starting a game | 36 bytes |
| 1 | 96 by 80: the pattern loader, the patterns and their names, 256 bytes of noise for the soup. Four colours: the frame and the kernel | 14 bytes |
| 2 | The title and 40 by 38: the frame, the kernels, the controls with the second joystick, the strip | 27 bytes |
| 3 | 40 by 38: the engine and its two tables of 256, and the second engine for the other rules. Four colours: the count of each colour | 2 bytes |
| 4 | 40 by 38: the pattern loader, the patterns, and the colours of the cells and the background. The settings screen, a program of its own, with a third copy of the strip and its font in a page of its own | 12 bytes |
| 5 | Red v Blue: the frame, the kernel, the controls, the console as a player, its own copy of the strip. Four colours: the end of a generation | 156 bytes |
| 6 | Red v Blue: the engine and a table of 256. Four colours: the engine's steps, and the console as a player | 3 bytes |
| The last 1.5K | 96 by 80: the grid's kernel and the engine. For all of them: reset, the move between programs, calls between slices | 20 bytes |

**The 96 by 80 grid** is in the 1K block. While that block is mapped, the only ROM in reach is the last 1.5K. So that 1.5K holds everything that touches the grid: the grid's kernel, the engine, and three small routines that set a cell, copy 20 bytes into the grid, and return to a slice.

The grid is twelve column arrays of 80 bytes, three to a page of 256, so an index of 0 to 79 never crosses a page and every read in the kernel takes the same time. Video Life laid its RAM out the same way.

RAM page 0 holds that engine's working space, the status line as twelve arrays of 5 bytes, and a 20-byte buffer. A pattern comes in over about ten frames. The loader is in a slice and cannot reach the grid, so it fills the buffer and asks the fixed ROM to copy it in, 20 bytes at a time, and then asks for each cell to be set.

**The 40 by 38 grid** is 190 bytes in RAM page 1, 5 a row in the order the playfield registers want, with a spare row after it for the engine. A page is always mapped, so none of that game's code needs the last 1.5K. Its three slices call each other through one routine there, `FarCall`.

**Red v Blue's board** is 84 bytes in RAM page 2: a plane of 40 bytes for each colour, each with a spare row. In cartridge 2 it filled most of the console's own RAM. Its two slices call each other through `FarCall` too.

The strip of six characters is needed in slice 2 and in slice 5, and a slice cannot reach another slice's code. So `tools/make_duel.py` writes slice 5 a copy of it from `shared/`, with a D in front of every name.

**The four-colour game's board** is two of Red v Blue's boards, one in RAM page 2 and one in page 3. The first holds each cell's low colour bit and the second its high bit: in each, a cell with the bit set is in the plane Red v Blue calls red, and a cell with it clear is in the plane it calls blue. So a red cell, colour 0, is in the blue plane of both. Pages 2 and 3 answer at the same addresses, and one write to a hotspot changes which is there.

A slice has one entry for calls from other slices, at its first address. So each slice that holds a part of the four-colour game starts with a few bytes that send such a call the right way. Slices 3 and 6 look at the Y register, which their own games never set above 127.

The settings screen uses no cartridge RAM.

**Moving between the programs.** The console's 128 bytes of RAM are shared: each program lays its own variables over them. So a move clears that RAM and the TIA's registers, maps the other program's first slice and jumps to a fixed address at the end of it. That takes 2,231 cycles on the way to the 96 by 80 game and 1,557 on the way back. It is done at the start of overscan, with the old program's timer still running, and the new program begins by waiting for that timer. So no frame is cut short or stretched. A button still held from before the move is not taken as a new press. The new program is told which slice it came from, which is how the title puts its arrow back on the game just left. Six bytes are not cleared: the settings, which every program reads.

## 5. The frames

96 by 80:

| Lines | What |
|---|---|
| 0 to 2 | VSYNC |
| 3 to 47 | Picture off: the controls, then the engine |
| 48 | Blank |
| 49 to 58 | The status line: five rows of two lines |
| 59 | The top wall |
| 60 to 219 | The grid: eighty rows of two lines |
| 220 | The bottom wall |
| 221 to 261 | Picture off: the engine |

40 by 38, and the logo alive:

| Lines | What |
|---|---|
| 0 to 2 | VSYNC |
| 3 to 51 | Picture off: the controls, then the engine |
| 52 to 63 | The strip: a line to place it, a line to set it up, five rows of two lines |
| 64 | Colours |
| 65 | The top wall |
| 66 to 217 | The grid: thirty-eight rows of four lines |
| 218 | The bottom wall |
| 219 to 261 | Picture off: the pattern loader, then the engine |

Red v Blue:

| Lines | What |
|---|---|
| 0 to 2 | VSYNC |
| 3 to 51 | Picture off: both players, then the engine |
| 52 to 63 | The strip |
| 64 | Board set-up. The background changes here, after the strip |
| 65 | The time bar |
| 66 to 225 | The board: twenty rows of four line pairs |
| 226 | The bottom wall, or nothing |
| 227 to 261 | Picture off: the engine |

Four colours:

| Lines | What |
|---|---|
| 0 to 2 | VSYNC |
| 3 to 51 | Picture off: the controls, a console colour's thinking, then the engine |
| 52 | Blank |
| 53 to 63 | Four bars of two lines, a line apart |
| 64 | Board set-up. The background changes here |
| 65 | The time bar |
| 66 to 225 | The board: twenty rows of eight lines, a colour to a line |
| 226 | The bottom wall, or nothing |
| 227 to 261 | Picture off: the engine |

The settings:

| Lines | What |
|---|---|
| 0 to 2 | VSYNC |
| 3 to 25 | Picture off: the controls, and all six sliders' words and bars |
| 26 | The picture on, and the paddles' lines let go |
| 27 to 40 | Blank |
| 41 to 222 | Seven rows of 26 lines: two to set up the words, twelve of words, a gap, a bar of three lines, a gap |
| 223 to 231 | Blank |
| 232 to 261 | Picture off, and the paddles' lines held at ground |

Every line from 23 to 231 that is not setting up or drawing words asks the paddle whether its line has charged: 149 lines. This frame is counted in scanlines, with no timer inside the picture.

The title:

| Lines | What |
|---|---|
| 0 to 51 | As above |
| 52 to 65 | Blank |
| 66 to 141 | Rows 0 to 18 of the grid, where the logo is, on the lines the whole grid would put them |
| 142 to 145 | Blank: the first menu line's characters are set up |
| 146 to 157 | The menu's first line: a strip |
| 158 to 160 | Blank: the next line's characters are set up |
| 161 to 172 | The menu's second line |
| 173 to 175 | Blank |
| 176 to 187 | The menu's third line |
| 188 to 190 | Blank |
| 191 to 202 | The menu's fourth line |
| 203 to 205 | Blank |
| 206 to 217 | The menu's fifth line |
| 218 | Blank |
| 219 to 261 | As above |

## 6. The kernels

### 96 by 80

Both sprites show three copies 32 pixels apart, player 1 sixteen pixels right of player 0. Each register is written three times a line, between its copies.

| Strip | Register | Lands, even frame | Lands, odd frame |
|---|---|---|---|
| 0 | GRP0 | 7 | 7 |
| 1 | GRP1 | 14 | 14 |
| 2 | GRP0 | 40 | 43 |
| 3 | GRP1 | 47 | 50 |
| 4 | GRP0 | 50 | 53 |
| 5 | GRP1 | 57 | 60 |

On an odd frame both sprites sit 8 pixels further right. One scanline with the picture off puts both in place.

The status line's kernel is in slice 0 and the grid's is in the fixed ROM. They are the same code reading different arrays.

**The cursor** is the ball. Through the grid the stack pointer sits on the ball's enable register, so one `php` a line writes "is this the cursor's row?" into it, and a `pla` puts the stack pointer back. That is 10 cycles a line.

**The walls** are playfield, in front of the sprites. The side walls are one playfield pixel each side, 4 screen pixels wide, held through the grid. The top wall is the same register with more bits set, for one line. Turning the top wall into the side walls takes two writes that must land after the beam has passed the wall and before the next line starts: PF2 on cycle 61 and PF1 on cycle 71 or 72 of line 59.

### 40 by 38

`src/fastkernel.inc`. All 40 playfield pixels are cells, so every line writes PF0, PF1 and PF2 twice, in a reflected playfield, with the cursor between.

| Write | Lands on cycle |
|---|---|
| PF0, left | 7 |
| ENAM0, the cursor | 13 |
| PF1, left | 24 |
| PF2, left | 31 |
| PF2, right | 48, exactly |
| PF1, right | 51 |
| PF0, right | 66 or 67 |

The line above the grid writes COLUBK on cycle 6, before the picture: black, or with HUE's black cells the colour behind them. The frame sets it back to black at the start of overscan, so the strip at the top is always on black.

There is no time left on a line for a row counter. So a row is four lines of code written out. The first three end in WSYNC. The fourth steps the row index down by 5 and takes exactly 76 cycles, so the next row starts on time without one.

The loop ends when the index goes below zero, and an index above 127 counts as below zero from the start. So the grid is drawn by two loops, rows 0 to 24 and then rows 25 to 37, each with a base address that keeps its index under 128.

The strip is `shared/text48.inc`: six characters from two sprites, three copies each.

### Red v Blue

`src/duelkernel.inc`. The board is the 16 middle playfield pixels. Each pair of lines shows red on the first line and blue on the second, with the playfield's colour changed at cycle 12 of each line, so a cell is four stripes of its colour. The cursors are the two missiles, both set by `php` with the stack pointer parked on a missile's enable register.

### Four colours

`src/quad1.inc`. The board is where Red v Blue's is. A colour's cells are those in one plane of the first board and one plane of the second, and only one of the two RAM pages can be read at a time. So a byte of picture costs two reads with a change of page between them: 15 cycles. A line has time for one colour's two bytes and no more, and that is why each line shows one colour. The four colours take four lines in turn, twice in a row of eight.

| Write | Lands on cycle |
|---|---|
| PF2, left | 3 |
| ENAM1, ENAM0, on a red line | 27, 33 |
| PF2, right | 48 |
| COLUPF, for the next line | 69 |

The left byte of each line is worked out at the end of the line before, after the right byte's write at 48. The playfield's colour changes at 69, after the board's right edge at cycle 60. The cursors are the two missiles, set by `php` as in Red v Blue, on the first line of each four. While the stack pointer is parked on a missile's register the kernel calls no subroutine: a call would write its return address into the TIA.

### The title

The grid's loop again, for 19 rows, with its own base address so that it stops after row 18. Then one strip for each line of the menu. The six characters of a line are set up in the three scanlines before it. That work is not counted to the cycle: it only has to end inside its third scanline, and `tools/check_fast.py` measures that it ends between cycles 17 and 25 whichever line is chosen.

## 7. The engines

Both use cartridge 1's method. Two bits a cell hold the cell plus its left and right neighbours. Three rows of those add up to each cell's nine-cell total. A cell lives next time if the total is 3, or 4 and it is alive now. The grid is updated in place.

What is different on 96 by 80:

- A row is twelve bytes from twelve arrays. The engine copies a row into one place to sum it.
- The three buffers of sums are reached through pointers, and moving on a row turns the pointers round, so nothing is copied.
- A row with nothing in it, above it or below it is not worked out. Up to three such rows are passed over in one unit of work.
- A row is worked out only from its first busy byte to its last, a byte wider each way. Each buffer of sums records the span outside which it holds zeros, and is cleared only where its last use reached further than its new one. Decision 41 has what that gained and cost.
- The work comes in units, each started only if the timer has room for it. Summing a row takes 68 cycles a byte and totalling it 171. Both are loops that can stop after any byte and go on in the next unit, so a unit does as many bytes as there is time for.

That last point matters. With units of a fixed size, about 1,200 cycles, up to that much was left idle before each wait for the timer.

The 40 by 38 engine is cartridge 3's, with the whole grid in one block of RAM where that cartridge had two. A generation is 39 units: a start, then one a row. A unit starts only with 21 whole timer ticks left. The first byte of a row holds both ends of the row, so it has code of its own.

**The other rules** need more than "is the total 3, is it 4?", which is all any of the engines asks. So the 40 by 38 game has a second engine, `src/fastrule.inc`, used for every rule but Life. Life keeps its own, and its path past the choice costs one untaken branch. The second engine takes the same three rows of sums. For each byte it works out s, the total's low bit, and from the four inputs worth 2 four masks: g1 to g4, "at least 1, 2, 3, 4 of them". Then a rule is a few terms, each one of g1 to g4 and a mask made from the cell and s, XORed together. Between one g and the next a term is either in or out, so one term switches on a run of counts and another switches it off. Each rule's terms are a few lines of code of its own, reached through a pointer, and the rule is chosen once a generation. A row takes up to 1,810 cycles this way, so with another rule a unit starts only with 29 whole ticks left.

The other games cannot have it. The 96 by 80 engine is in the last 1.5K, with 20 bytes free. Red v Blue and the four-colour game give a newborn the colour of most of its three parents, and Walled Cities can give birth with five. No rule here gives birth with no neighbours or one, which would fill empty space at once.

Red v Blue's engine is cartridge 2's, unchanged but for where the board is. It works out which cells live as Life does, on both colours together, and then which of them are red: an empty cell with two or more red cells round it, or a cell that is red already. A generation is 22 units: one a row, then a count of each colour. The time bar has 15 steps in a game of any length: the engine adds 15 for every generation and steps the bar each time the sum passes the game's length.

**The console as a player** is in slice 5 with the controls, and does its thinking in the frame's picture-off time before the engine. Every fourth frame it does one small thing: a step of its cursor, or a look at one empty cell and the eight round it, which costs about 900 cycles. Red thinks on one frame and blue two frames later, so the two never share a frame. A generation still takes 11.0 frames.

**The four-colour engine** is Red v Blue's, run twice. Take the low bit of every cell's colour and the board is a game of Immigration: bit set against bit clear. The high bit gives another. Both have the same cells alive, so both make the same cells live and die, and each gives a newborn its bit by the majority of three parents. So a generation is one pass of Red v Blue's engine over the board in RAM page 2 and one over the board in page 3. Each pass is 21 units, a row to a unit and one to close the pass. Then four units in slice 3 count each colour's cells through the 40 by 38 engine's table of bits set in a byte, and one unit in slice 5 ends the generation: the bars, the time, drops earned and drops made, the note. That is 47 units where Red v Blue has 22.

Between the two passes the boards disagree. The kernel shows a cell only if both boards have it, so through a generation the picture shows the cells that live on, and the newborn appear as the second pass reaches them. No cell ever shows in a wrong colour.

**The console's four-colour player** is in slice 6. Each frame one colour has a turn, by the frame's number, and nothing happens if a person plays that colour or it has no drop. Otherwise it looks at one cell chosen at random, away from the edges. If the cell is empty and has two or three live neighbours, the colour asks for a drop there.

## 8. Checks

`make` runs the first seven. All pass as of 2026-11-30.

| Check | Tool | What it proves |
|---|---|---|
| Gates 1 to 5 | `shared/tools/gates.py` with `tools/timing.py` | 16,384 bytes, documented opcodes, no read of a RAM write port, the stack within 12 bytes, a cold boot with random RAM runs like a clean one, 106,123 frames all 262 lines with the picture on and off on one of the four programs' lines, 116 million kernel writes inside their windows, no frame's work past its timer. The random runs wander through the title, the settings and all four games |
| The title and 40 by 38 | `tools/check_fast.py` | Power-on. The menu: the stick, SELECT, fire and RESET, the setting and its five values, and where the work between its lines ends. Every pattern as drawn. 640 generations equal Python's, with both kinds of edge. The longest unit of work. The controls, with fire held still to run. The title's show and its return. The move to the 96 by 80 game and back: every frame whole, 2,231 cycles one way and 1,557 the other, a held button not taken as a press, both voices silenced. With the setting at 100, both Life games pause at generation 100, and the setting is still there afterwards |
| Other rules | `tools/check_rules.py` | Each rule's terms give its B and S in all 18 cases. 1,000 generations, 200 by each of the five rules from four patterns with both kinds of edge, equal Python's from the rule's B and S. The longest unit by each rule against its 29 ticks, and the speed. The cells' colour for each rule. The logo still Life with RULE at SEEDS. MAZE chosen on the settings screen and the game then running by Maze. The second joystick stepping the rule paused, with the grid kept, and running: over 1,000 frames of pushes, every generation one rule's and equal to Python's, all six rules used, no unit past its timer. SWAP off, and the title, ignoring it. HUE at 100, 500 and 1,000 over 14 generation counts each, on both Life games, the background's colour and the scanline and cycle it is written on, and black and white. Every frame 262 lines |
| The settings | `tools/check_setup.py` | SETUP opens it. With a joystick: every row, every value of every slider and its ends, the words and the bar following the value, fire and SELECT leaving with the settings kept. With a model of a paddle: not noticed until it is turned, the dial reaching every value, a row newly lit keeping its value until the dial moves, the button going on and leaving. A joystick never taken for a paddle. Red v Blue obeying CELL, DROP and GEN. RULE's six names |
| Red v Blue | `tools/check_duel.py` | DUEL on the menu starts it. 1,600 generations from 16 random two-colour boards equal Immigration computed in Python, with both kinds of edge, and the counts on the strip match the board each time. The longest unit. Setup halves, the 10-cell limit, taking back, no placing on the other colour. Three drops, a drop landing at the end of its generation, a drop earned at 32. The end at 240 and the winner's colour. SELECT's three steps back, and the title's arrow on DUEL afterwards. With the setting at 100, the game ends at 100 and the bar runs its 16 positions. The console takes a colour that placed nothing, starts it with one of its four sets, moves its cursor a cell at a time and asks for drops through a whole game |
| Four colours | `tools/check_quad.py` | QUAD on the menu starts it. 336 generations from random four-colour boards equal the rule computed in Python, with both kinds of edge, and the counts match the board each time. The longest unit. Either joystick placing in every corner in that corner's colour, the cursor's colour following the corner, the limit, taking back. The console taking every colour left empty, and green and yellow always. Four consoles playing a whole game to 240 and the winner's colour. A player's drop landing in the player's colour. SELECT's steps back. Every frame 262 lines |
| 96 by 80 | `tools/check_life.py` | The patterns behave as named. The start from the title. 664 generations equal Python's, with both kinds of edge: the gun, an R-pentomino, gliders over every corner, cells along every edge, random fields. All units of work end with time on the timer. Pause, the cursor, flipping and painting, fire held still to run, one generation at a time, every pattern as SELECT loads it, the status line's text, the sound |
| The pictures | `tools/check_picture.py`, `check_fast_picture.py`, `check_duel_picture.py` and `check_quad_picture.py` (`make pictures`) | A test card for each game in Gopher2600. 96 by 80, over two frames: each cell lit on both its lines in its own frame, dark in the other, the cursor one pixel on its cell, and with walls a box round the grid and nothing else changed. 40 by 38: every cell on all four of its lines, and the cursor on its cell. Red v Blue: every cell red on the first line of each pair and blue on the second, the time bar, both cursors. Four colours, with `check_quad_picture.py`: every cell on its colour's two lines of the eight and dark on the other six, the four bars, the time bar, both cursors |
| Scenes | `shared/tools/scenes.py` (`make pictures`) | Nineteen approved pictures of one frame each: the title with each line of its menu chosen, the logo alive, three of the 40 by 38 game, three of the 96 by 80 game, three of Red v Blue, three of the four-colour game, and the settings screen |
| The browser | `shared/tools/check_page.py`, run by hand | In headless Chrome, the player on the landing page runs this ROM: the title, then the 96 by 80 game, with its Walls and Black and white boxes working the right switches, and the settings screen taking the arrow keys as a joystick |

`make look` lays two frames of the 96 by 80 game over each other, which is nearer to what the eye sees.

The test cards are builds of the same source with a card drawn in. Two of them have no room for all of the four-colour game: the 96 by 80 card's build leaves out its frame and kernel, and Red v Blue's leaves out its end of a generation. Neither build can reach that game from its card. The four-colour game has a card build of its own.

Not checked yet:

- Stella. The ROM carries the byte patterns Stella and Gopher2600 each look for. Gopher2600 recognises it. Michael reported on 2026-11-29 that Stella was working. Which ROMs he opened, and whether Stella chose E7 by itself, is not written down yet.
- A real console, and how the flicker looks on a real television. Michael has a Harmony cartridge to try it with.
- The sound, by ear.
- Whether a one-pixel cursor is easy enough to see and to steer across 96 columns with a joystick.
- Whether 96X80, 40X38, DUEL, QUAD and SETUP are the right names for a menu, and whether the menu is easy to read.
- The settings screen with a real paddle. The check uses a model of one. How far the dial has to turn, whether its value holds steady, and how the dead places feel, are unknown.
- Red v Blue, played by two people. Whether its rules make a good game.
- Whether the console is any fun to play against. It has only been watched playing itself.
- The four-colour game, played by anybody. Whether single lines of colour are easy to tell apart on a television, yellow from green above all.
- The other rules, played or seen on a television, and whether their colours read well.

## 9. Known limits

- A full 96 by 80 grid runs at one generation a second. Both grids are updated in place, so the picture shows each generation arriving from the top.
- On 96 by 80 the cursor moves 30 cells a second at most, so crossing the grid takes three seconds. Decision 24 has the paddle for that.
- On 96 by 80 the status line touches the top wall.
- The 96 by 80 game always begins on the glider gun, running. The only way to that pattern is from the title.
- After a move the new program shows what was last in its grid until its first pattern is in: two frames for the title, about ten for the 96 by 80 game.
- The games share their sounds and cursor colour since decision 40. Their walls still look different, and the 96 by 80 game starts running where the 40 by 38 game starts paused.
- Red v Blue's board is still 16 by 20, the size that fitted a plain 4K cartridge. This cartridge has the RAM for a much bigger one.
- At the end of a game of Red v Blue, the right end of one line above the board turns the winner's colour a line early.
- The four-colour game runs at half Red v Blue's speed, and its picture shows only the cells that live on while a generation is worked out.
- In the four-colour game the bars are empty during setup, a console colour has no cursor, and a count above 255 would wrap. The board has 320 cells, so one colour would need 256 of them.
- A person can play only red or blue in the four-colour game. Four people need four controllers, which means paddles.
- The other rules are on the 40 by 38 game only, at half its speed, and the game shows which one is running by its colour alone, or not at all with HUE set to generations.
- With HUE's black cells on 40 by 38 the walls are black too. The edge of the colour is the wall.
- 96 by 80 has no black-cell half of HUE: section 1 says why.

## 10. Still to build, in order

`MANUAL.md` beside this file is the player's guide. `make release` copies the built ROM to `downloads/` at the top of the repository.

Decision 38 has the list for version 1.1:

1. A bigger board for Red v Blue, as a slider on the settings screen.
2. The paddle as a fast cursor, if a way is found, and four players on paddles.
