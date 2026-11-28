# B3/S23, cartridge 4: high resolution

Life on 96 by 80 cells, 7,680 of them. A 16K M-Network cartridge (E7) with 2K of RAM and no processor of its own. NTSC. Documented opcodes only.

This is the cartridge the one binary will be built in. Decision 26 in `docs/decisions.md` has the order.

**Status, 2026-11-28:** the display and the engine. It starts on the Gosper glider gun and runs. There are no controls, no title and no sound yet. Every check below passes. Nobody has run it in Stella or on a console.

## 1. What it shows

A grid 96 pixels wide in the middle of the screen, each cell one pixel wide and two scanlines tall, which is close to square on a television. The left difficulty switch chooses wrapping edges or walls.

Each frame draws half of the columns, in six strips of eight pixels with gaps between. The next frame draws the other half in the gaps. So every cell is lit every other frame, and the picture flickers at 30 Hz. CommaVid's Video Life drew the same grid the same way in 1981.

## 2. Speed

It depends on how much is alive, because the engine skips rows with nothing in them or beside them.

| Starting from | Generations a second |
|---|---|
| A glider | 10.3 |
| An R-pentomino | 6.0 |
| The glider gun | 4.9 |
| A random field, 8% full | 1.5 |
| A random field, half full | 1.2 |

Those are averages over the first 10 to 70 generations of each.

## 3. The cartridge

| Address | What |
|---|---|
| `$F000-$F7FF` | A 2K slice of ROM, or the 1K of RAM: written at `$F000`, read at `$F400` |
| `$F800-$F9FF` | One of four 256-byte pages of RAM: written at `$F800`, read at `$F900` |
| `$FA00-$FFFF` | The last 1.5K of the ROM, always there |

The grid is in the 1K block. While that block is mapped, the only ROM in reach is the last 1.5K, so the kernel and the engine live there. 137 bytes of it are free, and the picture loader in it can move out when a title needs the room.

The grid is twelve column arrays of 80 bytes, three to a page of 256, so an index of 0 to 79 never crosses a page and every read in the kernel takes the same time. Video Life laid its RAM out the same way.

The engine's working space is in RAM page 0: three buffers of row sums, the row being summed, and the ghost row.

## 4. The kernel

Both sprites show three copies 32 pixels apart, player 1 sixteen pixels right of player 0. Each register is written three times a line, between its copies.

| Strip | Register | Lands, even frame | Lands, odd frame |
|---|---|---|---|
| 0 | GRP0 | 7 | 7 |
| 1 | GRP1 | 14 | 14 |
| 2 | GRP0 | 40 | 43 |
| 3 | GRP1 | 47 | 50 |
| 4 | GRP0 | 50 | 53 |
| 5 | GRP1 | 57 | 60 |

On an odd frame both sprites sit 8 pixels further right.

## 5. The engine

The method is cartridge 1's. What is different:

- A row is twelve bytes from twelve arrays. The engine copies a row into one place to sum it.
- The three buffers of sums are reached through pointers, and moving on a row turns the pointers round, so nothing is copied.
- A row with nothing in it, above it or below it is not worked out. A buffer known to hold zeros is left alone.
- A busy row takes three units of work, of at most 1,237 cycles. About four units fit in a frame.

## 6. Checks

`make` runs these. All pass as of 2026-11-28.

| Check | Tool | What it proves |
|---|---|---|
| Gates 1 to 5 | `shared/tools/gates.py` with `tools/timing.py` | 16,384 bytes, documented opcodes, no read of a RAM write port, a cold boot with random RAM runs like a clean one, 101,200 frames all 262 lines, 113 million kernel writes inside their windows |
| The engine | `tools/check_life.py` | 664 generations equal Python's, with both kinds of edge: the gun, an R-pentomino, gliders over every corner, cells along every edge, random fields |
| The picture | `tools/check_picture.py` (`make pictures`) | A test card over two frames in Gopher2600: each of the 7,680 cells lit on both its lines in its own frame, dark in the other |

The headless console in `shared/tools/vcs.py` learned the M-Network cartridge for this.

Not checked yet:

- Stella. The ROM carries the byte patterns Stella and Gopher2600 each look for, and text at its start so that Stella does not take it for a Superchip cartridge. Gopher2600 recognises it. Stella has not been tried.
- A real console, and how the flicker looks on a real television.

## 7. Still to build, in order

1. Controls and a cursor, patterns, the generation count, sound.
2. The title and the fast 40 by 38 game from cartridge 3, in this binary, with the grid in a RAM page.
3. Red v Blue.
4. Four players on paddles.
