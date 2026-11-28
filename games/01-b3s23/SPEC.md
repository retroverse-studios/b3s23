# B3/S23, cartridge 1: Life for one player

Conway's Game of Life on a plain 4K cartridge: 4,096 bytes of ROM, the console's own 128 bytes of RAM, no extra chip. NTSC.

**Status, 2026-11-28:** playable. Every check below passes, and Michael has played it in Stella: "Working well." That was before big cells were added; nobody has played those yet. Not yet run on a real console.

This spec was written after the code, on the day the code was written. It describes what was built.

## 1. What the player sees

A 32 by 18 grid of cells in the middle of the screen, and a six-digit generation count above it. Some patterns use big cells instead: a 16 by 9 grid, each cell 8 pixels wide and 18 lines tall. The game starts in edit mode on the first pattern, the acorn, with a red cursor blinking in the middle.

| Control | In edit mode | While running |
|---|---|---|
| Joystick | Move the cursor one cell. Held, it repeats after 16 frames, then every 4 | Nothing |
| Fire | Flip the cell under the cursor. Held while moving, it paints: every cell the cursor reaches is set to what the first flip made it | Pause |
| RESET | Run | Pause |
| SELECT | The next pattern, with the count back at 0 | Stop, and the next pattern |
| Left difficulty | B: the grid wraps at its edges. A: the edges are walls, drawn as a box | The same, read as the engine runs |
| Right difficulty | B: RESET runs until paused. A: RESET runs one generation | |
| Colour / B&W | Green cells, or white | |

A pause waits for the generation under way to finish, so the grid is never left half updated.

The patterns, in SELECT order. Small cells: acorn, R-pentomino, a glider and a lightweight spaceship, pulsar, pentadecathlon, diehard, four gliders, soup (random, about half full), blank. Then big cells: a glider, three oscillators, R-pentomino, soup, blank. Then round to the acorn again. Choosing a pattern chooses the resolution, so the controls are the same in both. `tools/make_patterns.py` draws them.

Big cells were added after Michael asked where the resolution options were. A plain console can only offer coarser grids than 32 by 18, because 32 by 18 fills its RAM. Finer grids need a cartridge with extra RAM.

Sound: after each generation, one note on channel 0, chosen by the population mod 8 from A3, C4, D4, E4, A4, C5, D5, E5. A grid that settles holds one note. A grid in turmoil plays a tune. Flipping a cell clicks. The notes are computed, not listened to; see section 7.

## 2. Speed

| | Measured |
|---|---|
| A generation | 19 units: a start, then 18 rows |
| Longest unit | 1,067 cycles |
| Frames a generation | 4.7 on average over 1,920 generations |
| Generations a second | 12.8 |
| Big cells: a generation | 9 units, one a row, the first only on every fourth frame |
| Big cells: generations a second | 15.1, held there on purpose. Without the hold it would be about 30 |

## 3. The frame

| Lines | What |
|---|---|
| 0 to 2 | VSYNC |
| 3 to 51 | Picture off. Controls, the cursor's position, engine units, the status digits |
| 52 to 63 | The status strip: Text48, six digits |
| 64 | Grid set-up |
| 65 | The top wall, or nothing |
| 66 to 227 | The grid, 18 rows of 9 lines |
| 228 | The bottom wall, or nothing |
| 229 to 261 | Picture off. Sound, engine units |

The picture is off for 49 lines at the top, not the usual 37, and comes on 178 lines later. The frame is still 262 lines. Gate 4 checks those lines, as named in `tools/timing.py`.

An engine unit starts only while the timer shows at least `UNIT_TICKS` ticks of 64 cycles, 19 now, enough for 1,152 cycles. In the picture-off time at the top, 5 more ticks are kept for the status digits.

## 4. The kernel

`src/kernel.inc`. The playfield is reflected, so the right half of the screen shows PF2, PF1 and PF0 mirrored. The grid is the 32 middle playfield pixels, x = 16 to 143. Every line writes PF1 and PF2 twice:

| Write | Lands on cycle | Why |
|---|---|---|
| PF1, left | 7 | Before the left PF1 starts at 28 |
| PF2, left | 14 | Before the left PF2 starts at 38.7 |
| ENAM0, by `php` | 20 | Before the grid starts |
| PF1, right | 42 or 43 | After the left PF1 ends at 38.7, before the right one starts at 60 |
| PF2, right | 48, exactly | In a reflected playfield the right PF2 starts the instant the left one ends |

Cycle 48 is the same cycle the 2013 program uses for the same write. It is often said that a reflected playfield cannot show different halves. It can, at the cost of one exact cycle: `tools/check_picture.py` renders a test card in Gopher2600 and checks every one of the 576 cells, including the ones that meet where PF2 changes.

**Big cells** use a second copy of the line loop, `BigLine`, that draws each row for 18 lines and steps two display rows at a time. The big-cell engine doubles each new row into the display as small display row 2k, using two 16-byte tables, so the kernel draws big cells from the same display bytes. Line 65 picks the loop and sets the row height and the cursor's width. `tools/check_picture.py --big` checks a big-cell test card in Gopher2600.

The cursor is missile 0, four pixels wide, or eight for big cells. The stack pointer is parked on ENAM0 during the grid, and `cpx curRow / php / pla` turns it on in the cursor's row only. `curRow` is `$FF` on frames where the cursor hides.

## 5. RAM

All 128 bytes are spoken for. `src/main.asm` has the map.

In big-cell mode the small engine's `ghost`, `hA` and `hC` hold the big state instead: 18 bytes of cells and a 2-byte ghost row. The row waiting to be written sits in display row 1, which the big kernel never draws.

| Bytes | What |
|---|---|
| 72 | The grid |
| 4 | `ghost`: old row 0 for the last row to read, or empty for walls |
| 16 | `hA` and `hC`: row sums the engine carries between units |
| 15 | Scratch: `hB` and seven temporaries. Free between units, so Text48's 14 bytes, the kernel's line counter and the cells' colour live here too |
| 1 | `rowoff`: the next row, or `$FF` between generations |
| 16 | The game: frame, state, cursor, cursor row, count (3), pattern, inputs, repeat, sound, population, random, paint, mode |
| 4 | Stack. Two calls deep at most |

## 6. ROM

| Part | Bytes |
|---|---|
| Kernel, both loops | 179 |
| Text48 | 142 |
| Main loop, controls, pattern loader, positioning, tables | 1,150 |
| Small-cell engine | 750 |
| Big-cell engine and doubling | 707 |
| Population table | 256 |
| Font | 60 |
| Lost to page alignment | about 450 |
| Free | 702 |

Text48 starts a page so that its loops stay inside one, and soup reads that page of code as its random source. The population table also starts a page. Moving code to fill the gaps before them would recover most of the 450 bytes.

## 7. Checks

`make` runs these. All pass as of 2026-11-28.

| Check | Tool | What it proves |
|---|---|---|
| Gates 1 to 5 | `shared/tools/gates.py` with `tools/timing.py` | 4,096 bytes, documented opcodes, writes only to RAM and registers, the stack within 4 bytes, a cold boot with random RAM runs like a clean one, 101,384 frames all 262 lines, every kernel write inside its window, no frame outlasting its timer |
| The game | `tools/check_life.py` | Every pattern loads as drawn. 1,920 small-cell and 960 big-cell generations computed by the ROM equal Python's, with both kinds of edge, and the big cells show doubled on the display after every one. The longest unit fits `UNIT_TICKS`. The cursor, fire, painting, wrapping, pause, one generation at a time. A note from the table after every generation, and silence in edit mode |
| The picture | `tools/check_picture.py` (`make pictures`) | Two test cards in Gopher2600, small and big cells, every cell, the cell height, the cursor's place |
| Scenes | `shared/tools/scenes.py` with `tools/scenes.txt` | Five approved pictures: the acorn in edit mode, the acorn running, the pulsar with walls, soup in black and white, the big glider running |

Not checked yet:

- A real console, through a flash cartridge.
- The sound, by ear. The pitches are computed from the TIA's divider and nobody has heard them.
- PAL.

## 8. Not built yet

- A title screen, or any text but digits.
- A score. The review's section 6 proposes one: place up to 7 cells and count the generations until the grid settles.
- Red against blue. Its engine is measured in `docs/reference/engine-spike/immigration.asm`. It would be cartridge 2, or a variation of this one if the ROM has room.
- A way to see which pattern is loaded, other than by looking.
- Finer resolutions. They need a cartridge with extra RAM.
