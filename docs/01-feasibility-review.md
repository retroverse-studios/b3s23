# Feasibility review

Written 2026-11-28, before any game code. It answers the questions in `00-original-concept.md`.

**Revised the same day**, after Michael's replies. He asked whether red against blue fits a plain console and whether the edges can be switched between wrapping and walls. Both were built and measured, and sections 1, 2, 5, 6, 7, 8 and 10 changed. `decisions.md` records what he chose.

**Revised again** when the repository was made public. The 2013 program was taken out of it, and the name and the licence were chosen.

**And once more** after Video Life's ROM was run and its grid measured. Sections 3, 4, 7 and 9 changed.

**Since then** the first cartridge has been built, in `games/01-b3s23`. Its `SPEC.md` has the measurements as built: 12.8 generations a second where this review estimated 12. The review is left as it was otherwise.

The facts in here are not equally good, so each kind is marked.

- Measured facts come from running code in this repository. `docs/reference/engine-spike` reproduces them.
- Facts about the 2013 code come from reading its source.
- Facts about other people's work come from web pages. `sources.md` lists every one and says whether the page was read or only a search extract of it.
- Estimates are called estimates.

Section 9 lists what nobody checked.

## 1. Short answers

- **Is the wish list possible in 4K?** A cursor to set cells, a list of starting patterns, run, pause, step and sound all fit. ROM is not the limit. The routine that computes a generation is 664 bytes. RAM is the limit. A plain console has 128 bytes, and that holds a grid of 32 by 18.
- **Is it fast enough?** Yes. The routine written for this review computes a 32 by 18 generation in about 17,900 CPU cycles. With a full-height picture on screen that is 12 generations a second.
- **Wrapping edges or walls?** Both. A console switch chooses, and it costs no RAM.
- **Red against blue?** Yes, and without a Superchip. It is a known game from 1971 called Immigration. A second routine written for this review runs it on a plain console, on a board of 16 by 20, at 7.5 generations a second. A Superchip would allow 32 by 18.
- **Selectable resolutions?** Only coarser ones on a plain console. Finer grids need RAM in the cartridge. The finest modes are also narrow: 48 pixels across without flicker, 96 with. Section 4 has a picture.
- **A scrolling world in 32K?** ROM size does not buy a bigger world. RAM does. With 2K of cartridge RAM the 6507 could run a 128 by 96 world at about one generation every second and a half. An ARM cartridge would run it every frame. Both figures are estimates.
- **ARM, Superchip, or a version for every era?** Drop the ladder of ROM sizes. For Life, an 8K or 16K version would be the 4K version with more patterns in it. Build the plain 4K cartridge first. Section 7 has the reasons.
- **Sound from the pattern?** Yes, on any cartridge. Section 6 says how to make an oscillator sound like a loop.
- **A name?** B3/S23. Section 8.

## 2. What was in the folder

One program, not several. `life.zip` held the same eight files that sat loose beside it.

That program is not in this repository. It is someone else's work, its author is not yet known, and permission to use it is not permission to publish it. Michael keeps his copy. What follows comes from reading it.

- `life.asm` assembles with dasm 2.20.16 to 4,096 bytes. `life.bin` is 8,192 bytes, and each half of it is identical to that build.
- The grid is 32 by 16 cells, drawn with the playfield. Each cell is 4 colour clocks wide and 8 scanlines tall.
- It needs a Superchip. It keeps three 64-byte buffers: the current generation, the one before, and the one being computed.
- The kernel draws the current generation and the previous one in two colours on alternate scanlines, and swaps them every frame. So this code already shows two colours per cell, which is what a red against blue game needs.
- It counts neighbours one cell at a time. Each call handles 4 cells and there are three calls a frame. 512 cells take 43 frames, and three more frames go on sound, copying and clearing. That is about 46 frames a generation, or 1.3 generations a second. This comes from reading the source. Nobody timed it in an emulator.
- It has sound. Once a generation it folds the grid into two bytes with XOR and uses them as the two pitches.
- It has eight starting patterns at 64 bytes each, a cursor made from a missile, and support for a Genesis pad.
- The kernel and the score routine use the undocumented opcodes `dcp`, `lax`, `arr` and `sbx`. Comments say the score routine and the playfield macros come from batari Basic.
- The header is an unfilled template, so the source does not name its author. The source files in the zip are dated June 2013 and the binary December 2019. Michael has permission to use it. The author is very probably RevEng, of the AtariAge forum. `history.md` has the evidence, and it is not yet confirmed with him.

The version that works "almost at pixel level" was not in the folder. It is probably ZackAttack's 2015 demo in the next section.

### What the new code owes it

Michael asked whether the new work is different enough to call the 2013 program an inspiration and acknowledge it as the source. It is.

- No line of the 2013 program is in either new engine. They use a different method, a different memory layout and documented opcodes only.
- What the mono engine shares with it is the order of the four playfield bytes in a row. The TIA's reflected playfield fixes that order, and any 32-column kernel uses it.
- What this project learned from reading it: that two colours on alternate scanlines work, and that the grid can drive the sound. Those are ideas, and they deserve a credit.

That stays true only if the cartridge gets its own kernel, its own patterns and its own title. Lifting the 2013 kernel or its pattern tables would make the cartridge a derived work, and the credit would have to say so. The same goes for the batari Basic score routine.

ZackAttack's demo is a different matter. Nothing here uses its technique. It is prior art to cite.

One more duty comes with any speed comparison. A claim like "ten times the 2013 code" names someone else's work, and an earlier draft of this review made it. It is gone. The 1.3 figure above is a reading of the source. It should be timed, and shown to its author, before anyone builds a claim on it.

## 3. Prior art

| What | Who, when | Hardware | Grid | Notes |
|---|---|---|---|---|
| Video Life | CommaVid, 1981 or 1982 | 2K ROM and 1K RAM in the cartridge | 96 by 80, measured from its ROM | A commercial Life for the 2600. It draws alternate columns on alternate frames, so it flickers at 30 Hz. Sold by mail order to owners of CommaVid's MagiCard. Wikipedia says fewer than 20 were made. A search extract gives AtariAge's estimate as about 500 |
| The program this project started from | Unnamed, 2013 | 4K and a Superchip | 32 by 16 | Section 2 |
| Game of Life demo | ZackAttack, November 2015 | A cartridge that drives the data bus, with about 50 KB of RAM | 160 by 192 | Uses bus-stuffing and 30 Hz flicker. Its author said it would not run on a Harmony and had not been tested on a real console when posted |
| A 4K version, proposed | ZackAttack, December 2015 | Plain 4K | 30 by 30 | He had a display test that used 120 of the 128 bytes, and thought the rest feasible. The thread does not say it was finished |
| life2600 | Brian Shea, on GitHub, 2017 to 2019 | DPC+, which means an ARM cartridge | not stated | Written with batari Basic |
| Equivocator demo | Sold in the AtariAge store | not found | 5 by 8 | Life is one part of a demo |

Not found: a finished Life on an unexpanded console bigger than the Equivocator's 40 cells, and any two-player Life on the 2600. Read "not found" as "not found in a handful of searches".

The proposal matters for what this project may claim. ZackAttack said in 2015 that a plain 4K Life was feasible, and at 900 cells, which is more than the 576 measured here. Section 7 says what that leaves.

`history.md` tells the same story in order, with the credits.

## 4. What the hardware allows

### Display

![What each display mode covers on a television](img/display-modes.png)

Each panel is the 160 by 192 area a game normally uses, drawn at the shape a television gives it. `make picture` in the spike folder redraws it. The red and blue panel shows solid cells. On a television each of those cells is lit on alternate scanlines, so it looks dimmer.

| Mode | Columns | Cell size | Bytes a row | Cost |
|---|---|---|---|---|
| Playfield, PF2 only | 16 | 4 clocks wide, any height | 2 | 2 register writes a line. A board in the middle 40% of the screen |
| Playfield, PF1 and PF2 | 32 | 4 clocks wide, any height | 4 | 4 writes a line. The 2013 kernel does this |
| Playfield, all three registers | 40 | 4 clocks wide, any height | 5 or 6 | 6 writes a line |
| Six sprite copies | 48 | 1 clock wide | 6 | Takes the whole scanline. The grid is a window 30% of the screen wide |
| Six sprite copies, moved on alternate frames | 96 | 1 clock wide | 12 | Each cell is lit every other frame, so it flickers at 30 Hz. Video Life did this in 1981. Michael accepts the flicker |
| Bus-stuffing | 160 | 1 clock wide | 20 | A special cartridge, 30 Hz flicker, and 50 KB of RAM in the one known demo. Not a base for a release |

The TIA sets these limits. An ARM in the cartridge does not move them. It can feed the registers faster, but there are still 40 playfield bits and two 8-bit sprites.

So "choose a resolution, down to the finest" has a catch. The finest grids are narrow windows. The mode that fills the screen is the chunky one.

### RAM

One bit per cell. Red against blue needs two. A grid has to sit in one unbroken block of RAM, and the console's 128 bytes and the Superchip's 128 bytes are separate blocks.

| Cartridge | RAM | From | What it holds |
|---|---|---|---|
| Plain 2K or 4K | 128 bytes | 1977 | One colour at 32 by 18, or two colours at 16 by 20. Both measured |
| Superchip | 128 more | 1983 | 32 by 32 or 40 by 21, or two colours at 32 by 18 |
| CommaVid CV | 1K | 1981 | 96 by 80 with flicker, which is what Video Life did with it |
| M-Network E7 | 2K | 1983 | 96 by 96 on paper. The RAM comes as one 1K block and four 256-byte pages, which makes the engine harder. One 2023 forum post calls it the largest RAM that both Harmony and PlusCart support |
| 3E+ | up to 32K | modern | Large worlds. Reported not to work on a Harmony |
| ARM, Harmony or Melody | 8K | 2009 | Comes with a 70 MHz processor. Section 7 has the caveats |

## 5. The measured engines

Both are in `docs/reference/engine-spike`. `make` there assembles them, runs them on `shared/tools/vcs.py`, a cycle-exact 6507, and compares every generation with a plain Python version. Both use documented opcodes only. Neither has a display kernel yet.

### One colour, 32 by 18

`engine.asm` works on eight cells at a time. For each row it makes two bytes per grid byte: the low bit and the high bit of "this cell plus its left and right neighbour". Adding three rows of those gives every cell's nine-cell total. The rule in that form is short: alive next time if the total is 3, or if it is 4 and the cell is alive now. The grid is updated in place, so there is no second copy of it.

This is the method of parallel adders. A post from 2011 doubted it would pay on a 6502, and `history.md` says why it does on this console.

The grid stays in the byte order the playfield registers want, so a kernel can read it with no conversion. That order reverses direction every byte. The reversal costs nothing, because where two bytes meet, the two touching cells always have the same bit number.

The left difficulty switch chooses the edges. At B the grid wraps. At A the edges are walls. The engine reads the switch as it runs.

| | Edges wrap | Edges are walls |
|---|---|---|
| Generations compared with the reference | 3,206, all equal | 3,206, all equal |
| CPU cycles a generation | 17,890 | 17,600 |
| Cycles a cell | 31.1 | 30.6 |
| Code | 664 bytes | the same code |
| RAM | 108 bytes: 72 of grid and 36 of working space | the same |
| Stack | 4 bytes | 4 bytes |
| Speed with a full-height picture | 5 frames a generation. 12 generations and 6,912 cells a second | the same |
| Speed with 20 scanlines spare | 4 frames a generation. 15 generations a second | the same |

The cycle count is the same for every input. The tests were empty and full grids, gliders in four directions for 300 generations each, and 20 random fields for 100 each.

Beside the 2013 program that is 576 cells against 512, and no Superchip. This review makes no claim about relative speed, because the 2013 program has not been timed.

### Two colours, 16 by 20

`immigration.asm` runs the two-player rule on a plain console. It keeps a red plane and a blue plane of 40 bytes each. Time is plentiful here and RAM is not, so it caches nothing. It works out each byte's sums from the three rows around it every time, holds the new row back, and writes it one row late so that the row below still reads old cells.

It finds the living cells from both planes together, exactly as the mono engine does. Then it counts red alone. A birth has three parents, so the newborn is red when two or more of the nine cells are red, and blue otherwise. Survivors keep their colour.

The board is 16 columns because that is what PF2 alone draws: two register writes a line, a board in the middle of the screen, and room at each side for a player's numbers.

| | Edges wrap | Edges are walls |
|---|---|---|
| Generations compared with the reference | 1,886, all equal | 1,886, all equal |
| Births whose colour was checked | 16,535 | 11,841 |
| CPU cycles a generation | 30,544 | 30,772 |
| Cycles a cell | 95.5 | 96.2 |
| Code | 1,059 bytes | the same code |
| RAM | 103 bytes: 80 of board and 23 of working space | the same |
| Stack | 2 bytes | 2 bytes |
| Speed with a full-height picture | 8 frames a generation. 7.5 generations a second | the same |

The tests were empty and one-colour boards, a glider of each colour in four directions, a red glider meeting a blue one, and 16 random two-colour fields.

### What the spikes do not show

- There is no kernel for either. The 2013 kernel is evidence that a 32-column picture with 4 writes a line works, and that two colours on alternate scanlines work.
- The mono engine and its stack leave 16 bytes for the cursor, the counters and the sound. If that is too few, 32 by 16 leaves 24. The two-colour engine leaves 23.
- The two engines together are 1,723 bytes. Whether both games, two kernels, sound and a score fit one 4K ROM is not known.
- The mono engine updates in place, so for 4 frames the top rows show the new generation and the bottom rows the old one. At 12 generations a second this should not show. Hiding it completely costs RAM the plain console does not have.
- The mono engine spends 36 bytes on speed. A version that caches nothing, as the two-colour engine does, would hold a few more rows and run slower. Not built.
- The frame counts assume NTSC, and that the work is cut into pieces that fit vertical blank and overscan with two scanlines of each kept back. PAL has more blank lines and 50 frames a second. Not worked out.

## 6. Feature by feature

**Setting cells and choosing patterns.** Fits in 4K. The 2013 code stores each pattern as a 64-byte picture. A list of cell positions is smaller. A glider is 5 cells, an R-pentomino 5, an acorn 7.

**Edges.** Selectable, and measured both ways. With walls a glider that reaches the edge dies or leaves a block. With wrapping it comes back on the far side.

**Resolutions.** On a plain console the choice is 32 by 18 or something coarser, and a coarser grid has little to recommend it. Treat resolution as a difference between cartridges. Do not make it a menu. Michael accepts 30 Hz flicker for a 96-pixel mode, which needs a cartridge with over a kilobyte of RAM.

**A scrolling world.** The mono engine costs about 31 cycles a cell, and vertical blank and overscan give room for about 140 cells a frame. At that rate the 6507 takes 16 frames for 48 by 48, 66 for 96 by 96 and 88 for 128 by 96. Cartridge RAM is slower to reach than console RAM, so add a tenth or more. Skipping rows where nothing changed would help most real patterns. All of this is scaled from the measured cost per cell. None of it was built.

**Red against blue.** Measured on a plain console in section 5. Sources credit Immigration to Don Woods in 1971.

Michael wants both ways of playing in one game. Each player places cells before the run, and can drop more while it runs. Drops are limited, and a player whose colour is still alive after a set number of generations earns another. The numbers are not chosen. Two counters fit in one byte of the 23 that are free.

A Superchip version would have 32 by 18 and the whole width of the screen. That is an estimate: about 210 of the 256 bytes, and about 7 generations a second.

**Sound.** The TIA has two voices, each with 32 pitches and 16 volume levels. Two approaches fit any cartridge.

- A fingerprint. Once a generation, reduce the grid to two numbers and play them. If the numbers do not depend on where a pattern sits, a still life holds one chord, a blinker trills, and a glider plays a four-step figure as it travels. The 2013 code does a simpler version of this.
- A playhead. A column sweeps across the grid and the cells in it choose the notes, the way a music box reads its drum. A pattern that stands still becomes a tune that repeats.

Neither has been tried here. The TIA's pitches are badly out of tune with each other, so the notes have to come from a hand-picked table.

**A score for one player.** Life has no goal, and a cartridge with no goal is a toy. One idea: place at most 7 cells, and score the number of generations before the grid settles. Life hobbyists call small long-lived patterns methuselahs. The R-pentomino is 5 cells and takes 1,103 generations to settle on an unbounded plane. Detecting "settled" is cheap: compare a fingerprint of the grid with the two before it. On a grid this small the records will differ from the famous ones, which gives players something to find. This is an idea. Nobody searched for prior art, and Michael has not said yes to it.

## 7. Which cartridges to build

The concept asked for a version per era: 2K or 4K, then 8K, 16K or 32K, then ARM. The second message asked whether to drop that and go straight to ARM or a Superchip.

Drop the ladder of ROM sizes. Michael's series Stella's Evolution already tells that story, and it suits a platform game, where more ROM means more levels. Life gets nothing from ROM. Only two things change what Life can do: RAM, and processor speed for large worlds.

Do not start with ARM either.

- Life on a 70 MHz ARM is easy, and the console becomes a display for the cartridge. Nobody will be surprised by it. A poster said as much of ZackAttack's demo in 2015: "more of an hardware than software breakthrough", and "as a collector I would avoid it".
- It does not give a finer picture. See section 4.
- It needs a new toolchain. `arm-none-eabi-gcc` is not installed here, and `vcs.py` cannot check ARM code.
- It runs in fewer places. Forum posts say CDFJ games should not be expected to work on the 2600+ or MiSTer, that the Harmony Encore will not support CDFJ+, and that PlusCart support is partial. Those posts may be out of date.

What that leaves, in build order:

1. **A plain 4K cartridge for one player.** Michael has agreed to this. 32 by 18, a cursor, patterns, sound, and edges on a switch. Its claim needs no extra chip: 576 cells at 12 generations a second, in 128 bytes.
2. **Red against blue, also on a plain console.** 16 by 20, measured. It goes in the same cartridge if the ROM has room, and in its own plain 4K cartridge if not. Either way the whole project needs no extra chip, which is a cleaner thing to say than "4K, then a Superchip".
3. **A cartridge with more RAM**, only if the first two earn it. This is where the 96-pixel mode and a bigger red against blue board would go.
4. **ARM, for the scrolling world.** Only if that idea still appeals. It would be a useful rehearsal for Stella Was Aware, which is also an ARM cartridge and is still at the planning stage.

What the plain cartridge may claim, now that the 2015 thread has been read:

- Not the idea. ZackAttack proposed a plain 4K Life first.
- Not the most cells. His sketch had 900, with 8 bytes left for everything else. Video Life had 7,680 in 1981, with 1K of RAM in its cartridge.
- What is new here, as far as we found: an engine that is tested against a reference and published with its test, both kinds of edge, a two-colour game in the same 128 bytes, and enough RAM left over for a cursor, a score and sound.

Building one at a time is also Michael's rule for AI-assisted homebrew, which has had a hard reception. His notes on that are not public.

The history can still be shown without a cartridge per era. Run one seed on each cartridge that exists and print cells per second beside it. One row is filled already: 6,912 for the plain 4K engine. The 2013 program's row waits until it has been timed.

A 2K build is a possible stunt, since the mono engine leaves about 1,400 bytes of a 2K ROM. Nothing here shows that a kernel, a cursor and patterns fit in that.

## 8. Names

Michael chose B3/S23. The repository is `b3s23`, because a slash cannot go in a repository name. He set Methuselah aside because other games use it.

| Name | For it | Against it | Collisions found |
|---|---|---|---|
| B3/S23 | The rule itself: born on 3, survives on 2 or 3. Reads like a part number, which suits a 1977 label. Anyone who knows Life knows what the cartridge is | It is the standard way to write the rule, so a web search returns the rule and not the game. Awkward to say aloud. A slash cannot go in a file name or a repository name, so those would be `b3s23` | None found in one search |
| Second Generation | The 2600 is a second-generation console, and each step of Life is a generation | Sounds like a sequel or a remake. It is also the standard term for the console era, so a search returns history pages. Says nothing about Life until explained | None found in one search |
| Methuselah | The word for a small pattern that takes a long time to settle | Set aside | Two small itch.io games have the exact name |
| Petri | Two cultures in one dish. Suits red against blue | | None found in one search |
| Soup | What Life hobbyists call a random starting field | | Not searched |

Second Generation can still be used. "Conway's Life for a second-generation console" could go under the title on the label. If red against blue becomes its own cartridge, it is the second one, and "B3/S23 Second Generation" fits. Neither is decided.

Passed over: Generations, because an itch.io game is called Generations of Life. Still Life, because of the 2005 adventure game of that name. Glider, because of the 1988 Macintosh game. The last two are from memory and were not searched.

## 9. What was not checked

- Who wrote the 2013 code, with certainty. RevEng's posts of March 2015 describe a program that matches it point for point. He has not been asked.
- Whether ZackAttack finished his 4K version, or released the demo. Michael saved the thread as PDFs and it has now been read. It says neither.
- Which post is comment 3360687. The saved pages do not show comment numbers.
- Whether the 2013 code really runs at 1.3 generations a second. `vcs.py` stops at undocumented opcodes and has no Superchip, so it cannot run that code.
- Video Life's speed and controls. Its grid is measured at 96 by 80, so any claim for the 4K cartridge has to say "unexpanded console".
- Every statement about which cartridges and consoles support CV, E7, 3E+, CDFJ+ and the Superchip. Each rests on a search extract of one forum post, or on memory.
- Any ARM figure. Nothing was built or timed.
- The Superchip figures for red against blue. They are scaled from the plain engines.
- Whether both games fit one 4K ROM.
- PAL timing.
- Name collisions on Steam, Google Play and the AtariAge store, beyond one web search per name.
- The engines on a real console or in Stella. They have run only on `vcs.py`.
- Whether the 2013 author would be content to have the source published. It is out of this repository for that reason.

## 10. Open questions

`decisions.md` has what is settled. Still open:

1. Does RevEng confirm that the 2013 code is his, how does he want to be credited, and may it be published?
2. Red against blue: how many cells to place, how many drops, and how many generations earn another?
3. Should the solo game have a score, as in section 6?
4. Is the left difficulty switch the right control for the edges, or should it be a game variation?
5. NTSC only, or PAL as well?

## Sources

`sources.md` lists every source this review rests on, with links, and says how each was read. `history.md` has the history and the credits.
