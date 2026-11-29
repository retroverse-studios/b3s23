# B3/S23, cartridge 3: the Superchip edition

The one binary Michael asked for, as far as it is built. 8K of ROM in two banks (F8) with a Superchip: the console's 128 bytes of RAM and 128 more on the cartridge. NTSC. Documented opcodes only.

**Status, 2026-11-29:** overtaken. Its title and its game are now in cartridge 4, `games/04-b3s23-hires`, and nothing more will be added here. What follows describes it as it was left on 2026-11-28: a title and Life on a 40 by 38 grid. Every check below passes. Nobody has played it yet, in Stella or on a console. Red v Blue and the four-player game are not in it yet; section 8 has the plan.

## 1. What the player sees

**The title.** The logo, B3/S23, is drawn in live cells on the grid, and changes hue as it waits. The strip above it says LIFE. Fire or RESET starts the game. Left alone for about eight seconds, the logo comes alive and runs by the rule for 300 generations, then comes back. Any button stops the show.

**The game.** Life on 40 by 38 cells, 1,520 of them, across the whole width of the screen. The strip shows the generation count.

| Control | In edit mode | While running |
|---|---|---|
| Joystick | Move the cursor. Held, it repeats | |
| Fire | Flip the cell. Held while moving, it paints | Pause |
| RESET | Run | Pause |
| SELECT | The next pattern. After the last, back to the title | The same |
| Left difficulty | B: the grid wraps. A: walls, shown as a line above and below | |
| Right difficulty | B: RESET runs until paused. A: one generation | |
| Colour / B&W | Green cells, or white | |

The patterns, in SELECT order: acorn, R-pentomino, the Gosper glider gun, three spaceships, pulsar, pentadecathlon, diehard, soup, blank. `tools/make_tables.py` draws them. The glider gun is 36 cells wide and fits because the grid is 40.

## 2. Speed

| | Measured |
|---|---|
| A generation | 39 units: a start, then one a row |
| Longest unit | 1,340 cycles |
| Frames a generation | 9.7 |
| Generations a second | 6.2 |

Cartridge 1 runs 576 cells at 12.8 generations a second. This runs 1,520 cells at 6.2: more cells a second, and fewer generations.

## 3. Memory

The grid is 190 bytes, 5 a row, and neither block of RAM holds it. Rows 0 to 24 are in the Superchip and rows 25 to 37 in the console's RAM. `tools/make_tables.py` has the layout.

| Where | Bytes | What |
|---|---|---|
| Superchip | 3 | The generation count |
| Superchip | 125 | Rows 0 to 24 |
| Console | 5 | The ghost row |
| Console | 65 | Rows 25 to 37 |
| Console | 20 | Row sums the engine carries between units |
| Console | 17 | Scratch, shared with the strip's 14 bytes and the cells' colour |
| Console | 15 | The game: row, state, frame, cursor, pattern, inputs, sound, population, random, flags, the title's choice |
| Console | 6 | Stack: the bank stub, the engine unit, a row sum |

Every byte is used.

A row's five bytes are in the order the playfield registers want. Byte 0 is PF0 for both halves of the screen: columns 0 to 3 in its high half, 36 to 39 in its low half. The engine has code of its own for that byte.

## 4. The kernel

`src/kernel.inc`. All 40 playfield pixels are cells, so every line writes PF0, PF1 and PF2 twice, in a reflected playfield, with the cursor between.

| Write | Lands on cycle |
|---|---|
| PF0, left | 7 |
| ENAM0, the cursor | 13 |
| PF1, left | 24 |
| PF2, left | 31 |
| PF2, right | 48, exactly |
| PF1, right | 51 |
| PF0, right | 66 or 67 |

There is no time left on a line for a row counter. So a row is four lines of code written out. The first three end in WSYNC. The fourth steps the row index down and takes exactly 76 cycles, so the next row starts on time without one.

The index counts down to below zero, which is why both blocks store their rows last row first. The first loop draws the Superchip's rows and falls straight into the second, which draws the console's.

## 5. The banks

| Bank | What |
|---|---|
| 0 | The frame, the kernel, the controls, the title, the pattern loader and patterns, the strip |
| 1 | The engine, twice over: one copy reads and writes the Superchip, one the console's RAM |

Stubs at `$FFD0` in both banks pass control between them. Either bank may be mapped at power-on, and both start by mapping bank 0. Bank 0 has 1,522 bytes free and bank 1 has 1,488.

Loading a pattern takes two frames, because clearing 190 bytes and writing a pattern would not fit in one frame's blank time.

## 6. Checks

`make` runs these. All pass as of 2026-11-28.

| Check | Tool | What it proves |
|---|---|---|
| Gates 1 to 5 | `shared/tools/gates.py` with `tools/timing.py` | 8,192 bytes, documented opcodes, no write outside RAM and registers, no read of the Superchip's write half, the stack within 6 bytes, a cold boot from either bank with random RAM in both blocks runs like a clean one, 102,010 frames all 262 lines, 131 million kernel writes inside their windows |
| The game | `tools/check_life.py` | The title, every pattern, 640 generations against Python with both kinds of edge, the longest unit, the controls in both blocks of RAM, the title's show and its return, the sound |
| The picture | `tools/check_picture.py` (`make pictures`) | A test card in Gopher2600: every cell on all four of its lines, where the bytes meet, both ends of byte 0, the last Superchip row beside the first console row, the cursor |
| Scenes | `shared/tools/scenes.py` | Five approved pictures: the title, the logo alive, the acorn, the glider gun firing, soup with walls |

The headless console in `shared/tools/vcs.py` learned F8 and the Superchip for this cartridge.

Not checked yet:

- Stella, played by a person. Stella should recognise the cartridge as F8SC by the zeros in each bank's first 256 bytes, as Gopher2600 does.
- A real console. The kernel has one write on an exact cycle and one line of exactly 76 cycles.
- The sound, by ear.

## 7. Known limits

- A generation takes about ten frames and the grid is updated in place, so the picture shows a slow wipe from top to bottom as each generation is worked out.
- Walls are shown by a line above and below the grid. There is no room at the sides, where every pixel is a cell.
- The cells are 4 pixels wide and 4 lines tall, which is wider than tall on a television.
- The title's menu has one entry.

## 8. Still to build

In the order agreed:

1. Red v Blue in this binary, on a 32 by 24 board, with DUEL on the title's menu.
2. Four players on paddles: QuadLife, four colours.
3. The paddle as a fast cursor for Life.

A finer grid than this needs more RAM than a Superchip has. Video Life's 96 by 80 took 960 bytes.
