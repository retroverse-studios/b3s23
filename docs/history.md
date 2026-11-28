# History and acknowledgements

Where Life came from, who has put it on the Atari 2600 before, and what this project owes each of them. Written 2026-11-28.

Every fact here has a line in `sources.md`, which says how each source was read. Section 4 lists what is uncertain.

## 1. The Game of Life

John Horton Conway, a British mathematician, devised it in 1970. The public first saw it in the October 1970 issue of Scientific American, in Martin Gardner's "Mathematical Games" column, which Gardner wrote from conversations with Conway.

The rules, for a grid of cells that are each alive or dead:

- A live cell with fewer than two live neighbours dies.
- A live cell with two or three live neighbours lives on.
- A live cell with more than three live neighbours dies.
- A dead cell with exactly three live neighbours becomes alive.

Written as a rulestring, that is B3/S23: born on 3, survives on 2 or 3.

Conway offered fifty dollars to the first person who could prove or disprove, before the end of 1970, his guess that no pattern grows without limit. A pattern now called the Gosper glider gun settled it. It makes its first glider on the 15th generation and another every 30 generations after.

Patterns that run for a long time before settling are called methuselahs. The first one found was the R-pentomino, five cells that take 1,103 generations to settle.

In 1971 Don Woods turned Life into a game for two players, called Immigration. Cells come in two colours. A newborn cell takes the colour that most of its three parents have, and a surviving cell keeps its colour. This project's red against blue game uses that rule.

Wikipedia's article is "Conway's Game of Life". Its article "The Game of Life" is about the Milton Bradley board game.

## 2. Life on the Atari 2600

| When | What | Who | Notes |
|---|---|---|---|
| 1981 or 1982 | Video Life | CommaVid | The commercial one. 96 by 80 cells, with flicker. See below |
| 2013 | The program this project started from | Very probably RevEng. Not confirmed | 32 by 16 cells, 4K and a Superchip. Not in this repository |
| November 2015 | Game of Life demo | ZackAttack, on the AtariAge forum | 160 by 192, by driving the data bus from the cartridge, with 30 Hz flicker |
| December 2015 | A plain 4K version, proposed | ZackAttack, in the same thread | 30 by 30. A display test existed. No sign that it was finished |
| 2017 to 2019 | life2600 | Brian Shea, on GitHub | Written with batari Basic, using the DPC+ kernel |
| Not found | Equivocator demo | Sold in the AtariAge store | A 5 by 8 Life is one part of it |
| 2026 | B3/S23, this project | Michael Borck | 32 by 18 in one colour and 16 by 20 in two, on an unexpanded console |

### Video Life

CommaVid began in 1981 as Computer Magic Video, founded by Irwin Gaines, John Bronstein and Joseph Biel. It released six games between 1981 and 1983.

One of its products was MagiCard, a cartridge for writing programs on the 2600. Gaines is reported as saying that 50 to 100 were made.

Video Life was sold only by mail order, and only to people who owned a MagiCard. Wikipedia says fewer than 20 cartridges were made. A 2003 report in the Chicago Reader put the price of one at up to 3,000 dollars.

A write-up from June 2001, by a user called passport, adds more. It gives the model number as cm002 and the year as 1982. It says the cartridge had no box, that nobody knew whether it came with a manual, and that it "was created to show what the Magicard programming cartridge could do, which is why it was only available to Magicard owners". It calls the game "probably the rarest Atari 2600 game ever made". In 2001 its ROM had not been copied off a cartridge. It has been since.

Its cartridge is reported to hold 2K of ROM and 1K of RAM, the same format as MagiCard.

A video of it running is on YouTube, titled "Video Life for the Atari 2600", on the channel Highretrogamelord. Michael found it.

### What Video Life's ROM shows

Michael also found a copy of the ROM. It is not in this repository. `docs/reference/video-life/measure_video_life.py` runs a copy on the headless 6507, with CommaVid's 1K of RAM added, and watches what the display does. Measured on 2026-11-28:

- The ROM is 2,048 bytes.
- The grid is 96 columns by 80 rows, 7,680 cells. Each cell is one colour clock wide and two scanlines tall.
- It is drawn with the two sprites, each in three copies, so a scanline shows six bytes of the grid in six strips with gaps between them. The next frame moves the sprites eight clocks over and shows the six bytes that fill the gaps. Each cell is lit every other frame, so the picture flickers at 30 Hz.
- The grid takes 960 of the cartridge's 1,024 bytes of RAM.

So the first Life on the console had more cells than anything since except ZackAttack's demo, and it used the flicker that this project had put aside for a later cartridge.

Seen in other runs that day, with scripts that were not kept: at power-on a full line sweeps down the screen. Left alone after that, the program draws a pattern and keeps changing it, with between 15 and 138 cells alive over a minute.

Michael disassembled the ROM himself in December 2019. The disassembly shows what the program listens to: both joysticks, both fire buttons, the Reset switch and both difficulty switches. It never reads the keypad or paddle ports, and it writes to the sound registers, so it has sound.

Not worked out: what each control does, how fast it runs, and whether its edges wrap. A check for exact Life generations from one frame to a later one found none, probably because it updates the grid in place over several frames.

### The 2013 program

This is the code Michael was given, and the reason this project exists. It runs a 32 by 16 grid, shows the previous generation in a second colour, and plays a sound made from the grid. `01-feasibility-review.md`, section 2, describes it.

Its source does not name its author. It did not come from ZackAttack's thread. No post there mentions a 32 by 16 grid, a Superchip or a Genesis pad.

The author is very probably RevEng. In a thread in AtariAge's 7800 forum he wrote on 2 March 2015: "I wrote a 4 color version of it for the 2600 a while back, complete with editor." And the next day: "I did the same for my 2600 version, which used a 32x16 cell world. It's not as constraining as it sounds, if you allow the cells' world to wrap around at the screen edges. I have built-in start-up configs that have large and small gliders flying across the screen and colliding with each other".

The program Michael was given has every one of those: 32 by 16, edges that wrap, two bit planes that make four colours, an editor, and a starting pattern its source calls "when spaceships colide". Its files are dated June 2013, and a comment in it mentions the author's 7800. Michael's own backup from August 2022 keeps it in a folder he named after RevEng.

That is strong, and it is not confirmation. Until RevEng says so, and says whether the program may be published, it stays out of this repository.

### The 2015 demo

ZackAttack posted it to AtariAge on 6 November 2015. His words: "Small demo program I made to test out my 160x192 bitmap rendering algorithm. It uses bus-stuffing and 30Hz flicker to draw the bitmap." It seeds the screen at random and then runs Life. He added: "Has not been tested on real hardware yet."

From his later posts in the thread:

- There are 160 pixels on each scanline, and about half of them are drawn on alternating frames. Each scanline takes 25 writes to the TIA.
- Bus-stuffing means the cartridge overrides what the 6507 is sending to the TIA, by pulling bits of the data bus low. He had tested the simpler of his two kinds of write on a real console.
- He built it by adding a new cartridge type to the Stella emulator.
- It would not run on a Harmony. It keeps two copies of a whole frame and uses "about 50KB of RAM", and it was aimed at a cartridge of his own design.

In the same thread SpiceWare said bus-stuffing "was used back in the day for The Graduate", and that he was developing a bus-stuffing format for the Harmony and Melody.

A video of the demo is on YouTube, titled "Atari 2600 - Conway's game of life", on the channel customfiber.

### The 4K version ZackAttack proposed

On 5 December 2015, waiting for parts, he wrote: "I've been thinking about trying a 4k ROM version of this. Since the RAM is so limited I think the best resolution I could do would be 30x30 or 900 cells total." He had a test program that showed that resolution. It used 120 bytes of RAM for the screen, "which leaves only 8 bytes for implementing the GoL algorithm. I'm pretty sure it's technically feasible though. I'm wondering if it's worth completing."

The thread ends four days later and says no more about it.

So the idea of Life on an unexpanded console, in 4K, is his, eleven years before this project. This project did not know that when it began. It arrived at the same idea by measuring the 2013 program.

### Two other voices in that thread

Andromeda Stardust asked on the first day for a way "to 'doodle' on the screen", with Select to start and pause, Reset to clear the screen, and the colour switch to change colours. That is close to what a cursor and a pattern list give.

DrWho198 wrote on 7 December 2015 that the demo was "more of an hardware than software breakthrough". He compared it to the Super Game Boy: "A device that feeds the graphics to the console and does all the work itself." And: "as a collector I would avoid it. As a tech junky I love it." That is the argument for building on the plain console first, made by someone else in 2015.

### Next door, on the Atari computers

A thread in AtariAge's 8-bit computer forum, started by UNIXcoffee928 on 25 February 2011, looks at Life programs for the Atari 400 and 800. That is a different machine with far more memory, and nothing from that thread is used here.

One post in it bears on this project's engines. phaeron explained how those programs work. They keep a count of neighbours for every cell, and each generation they visit only the cells where something is born or dies. Then he wrote: "A more modern algorithm uses parallel adders through logic operations to process many cells at once, but between the lack of registers and low register width it's probably disadvantageous on a 6502."

The engines here use that second method, on a 6507. On the 2600 the choice is forced. A count for every cell takes at least four bits a cell, which is 288 bytes for a grid of 32 by 18, and the console has 128. The parallel method takes one bit a cell and some working space, and it measured at 31 cycles a cell.

His point holds where RAM is plentiful. The counting method does no work for a cell that does not change, so for a large world on a cartridge with more RAM it may well be the better one.

### life2600

Brian Shea's README says he wrote it on an aeroplane out of boredom. The repository's commits run from 16 December 2017 to 24 January 2019.

### This project

Michael disassembled Video Life in December 2019, and the 2013 program very probably reached him in the same days. In August 2022 he sketched a version in batari Basic: a cursor that sets cells on the playfield, built on a sample from 8bitworkshop. Its generation step was a stub. The engines in this repository were written on 28 November 2026.

## 3. What this project owes

- **John Conway**, for the game, and **Martin Gardner**, for telling everyone.
- **Don Woods**, for Immigration, the rule behind red against blue.
- **The author of the 2013 program**, very probably RevEng. This project started from reading it. Two ideas came from it: two colours drawn on alternate scanlines, and sound made from the grid. No code from it is in the new engines.
- **ZackAttack**, twice. His demo is the highest-resolution Life on the console that we found, and this project uses none of its technique. He also said first that a plain 4K Life was feasible, and at more cells than ours.
- **CommaVid**, who did it first, at 96 by 80, on a cartridge almost nobody has seen.
- **Brian Shea**, for a public, readable example.
- **batari Basic**, which the 2013 program borrows a score routine and playfield macros from. This project has not used them.

## 4. What is uncertain

- **The year of Video Life.** Wikipedia gives none. The 2001 write-up says 1982. A search summary says most listings give 1981 and one database gives May 1981.
- **What a copy sells for.** The 2001 write-up says "over $250". The Chicago Reader said up to 3,000 dollars in 2003. A summary Michael found says 2,000 to 7,000 dollars for boxed copies, with no source, and the 2001 write-up says the cartridge had no box.
- **Whether Video Life was made to show off MagiCard.** Only the 2001 write-up says so, and it cites nothing.
- **Video Life's speed, and what each control does.** Its grid is measured, and so is what it listens to.
- **Whether ZackAttack finished the 4K version**, or released the demo. The thread does not say.
- **Who wrote the 2013 program.** Very probably RevEng, as section 2 sets out. Not confirmed with him.
