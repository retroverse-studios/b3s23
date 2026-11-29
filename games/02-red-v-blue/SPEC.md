# B3/S23, cartridge 2: Red v Blue

Two players, two joysticks, one board. Each colour lives by Conway's rules, and a newborn cell takes the colour most of its three parents have. That rule is Immigration, Don Woods's two-player Life from 1971. Plain 4K: 4,096 bytes of ROM, the console's own 128 bytes of RAM, no extra chip. NTSC.

**Status, 2026-11-29:** this game is now also in cartridge 4, `games/04-b3s23-hires`, as the DUEL line on its menu, and changes to it will be made there. This cartridge stays as the plain 4K version. As of 2026-11-28 it was playable in the test tools and Gopher2600. Every check below passes. Nobody has played it yet, in Stella or on a console.

The rules of the duel are proposals. Michael asked for a setup, drops during the game, a limit on drops, and more drops for surviving. The numbers here are first guesses, all in constants at the top of `src/main.asm`.

## 1. How a game goes

**Setting up.** Red's cursor stays in the left half of the board, blue's in the right. Fire places a cell of your colour, or takes one back. Each player places up to 10. The cursors blink so you can see the cell under them. The strip shows the count of each colour: red's three digits, then blue's.

**Running.** RESET starts. The board runs by Immigration, about 5.5 generations a second. Each player starts with 3 drops. Your cursor now moves over the whole board. Fire drops a cell of your colour under it at the end of the generation under way, if that cell is empty. Every 32 generations a player who still has cells earns another drop, up to 9. A cursor shows only while its player has drops.

**The end.** After 240 generations the board stops, and the background turns the winner's colour: red, blue, or grey for a draw. The bar under the counts shows the time left, shrinking from the whole width of the board to nothing.

| Control | Setting up | Running | Over |
|---|---|---|---|
| Left joystick and fire | Red: move, place or take back | Red: move, drop | |
| Right joystick and fire | Blue: the same | Blue: the same | |
| RESET | Start | | A new game |
| SELECT | Clear the board | Stop, and a new game | A new game |
| Left difficulty | B: the board wraps. A: walls | The same, read as it runs | |

In Stella the left joystick is the arrow keys and Space. The right joystick is usually Y, G, H and J, with F to fire; Stella's input settings show the keys it uses.

Sound: at the end of each generation, each colour plays a note on its own channel, chosen by its population mod 8 from the same eight notes as cartridge 1. A colour with no cells is silent. Placing a cell clicks.

## 2. Speed

| | Measured |
|---|---|
| A generation | 22 units: 20 rows, then a count of each colour |
| Longest unit | 1,585 cycles |
| Generations a second | 5.5 |
| A game | 240 generations, about 44 seconds |

## 3. The frame

| Lines | What |
|---|---|
| 0 to 2 | VSYNC |
| 3 to 51 | Picture off. Both players, the cursors' places, engine units, the digits |
| 52 to 63 | The status strip |
| 64 | Board set-up. The background changes here, after the strip |
| 65 | The time bar |
| 66 to 225 | The board, 20 rows of 4 line pairs |
| 226 | The bottom wall, or nothing |
| 227 to 261 | Picture off. Sound, engine units |

## 4. The kernel

`src/kernel.inc`. The board is the 16 middle playfield pixels, x = 48 to 111, PF2 on the left and PF2 mirrored on the right. The right PF2 lands on cycle 48 exactly, as in cartridge 1.

Each pair of lines shows red on the first line and blue on the second, changing COLUPF at cycle 12 of each line. A cell is four stripes of its colour. The two colours never share a cell, so the stripes never mix.

The cursors are missiles 0 and 1. With the stack pointer parked on ENAM1, `cpx curRow+1 / php / cpx curRow / php` turns each on in its own row.

Line 65 draws the bar with no branch, so it takes the same time with walls and without, and its right PF2 still lands on 48.

## 5. RAM

All 128 bytes are used.

| Bytes | What |
|---|---|
| 84 | Red and blue, 40 bytes each, each with its 2-byte ghost row |
| 4 | The pending row, written one row late |
| 15 | Scratch, free between engine units: Text48's 14 bytes, the kernel's line counter and the background colour live here too |
| 1 | `rowoff` |
| 20 | The game: frame, state, two cursors, their rows, drops, generation, two counts in BCD, inputs, stick repeats, sound, drop requests |
| 4 | Stack |

## 6. Checks

`make` runs these. All pass as of 2026-11-28.

| Check | Tool | What it proves |
|---|---|---|
| Gates 1 to 5 | `shared/tools/gates.py` with `tools/timing.py` | As cartridge 1, over 102,054 frames of random input on both joysticks: every frame 262 lines, 92 million kernel writes inside their windows, no timer overrun |
| The game | `tools/check_duel.py` | 1,600 generations from 16 random two-colour boards equal Immigration computed in Python, with both edges, and the counts on the strip match the board each time. The longest unit fits. Setup halves, the 10-cell limit, taking back, no placing on the other colour. Three drops, a drop landing at the end of its generation, a drop earned at 32. The end at 240 and the winner's colour |
| The picture | `tools/check_picture.py` (`make pictures`) | The test card in Gopher2600: every cell's stripes on both lines of all four pairs, the bar, both cursors |
| Scenes | `shared/tools/scenes.py` with `tools/scenes.txt` | Setting up, running, and a drawn end |

Not checked yet:

- Played by two people.
- A real console.
- The sound, by ear.
- Whether the rules make a good game. That needs players.

## 7. Known flaws

- On the end screen, the right end of line 64 turns the winner's colour a line early. The background can only change after the digits, and the digits finish at cycle 29.
- A cell is drawn as stripes, so the board is half as bright as cartridge 1's. Michael has since said he likes the stripes: decision 33.

## 8. What could change after play

- The numbers: 10 cells, 3 drops, 1 per 32 generations, 9 at most, 240 generations.
- Whether drops may land in the other player's half. Now they may.
- A larger board on a Superchip: 32 by 18, the whole width. Section 6 of the feasibility review estimates it.
