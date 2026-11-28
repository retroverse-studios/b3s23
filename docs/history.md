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
| 1981 or 1982 | Video Life | CommaVid | The commercial one. See below |
| 2013 | The program this project started from | Not yet known | 32 by 16 cells, 4K and a Superchip. Not in this repository |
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

A video of it running is on YouTube, titled "Video Life for the Atari 2600", on the channel Highretrogamelord. Michael found it. Nobody has yet written down what it shows, and it should settle the grid size.

### The 2013 program

This is the code Michael was given, and the reason this project exists. It runs a 32 by 16 grid, shows the previous generation in a second colour, and plays a sound made from the grid. `01-feasibility-review.md`, section 2, describes it.

Its source does not name its author. Michael is tracing them. Until they are found and agree, the program stays out of this repository. It did not come from ZackAttack's thread. No post there mentions a 32 by 16 grid, a Superchip or a Genesis pad.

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

### life2600

Brian Shea's README says he wrote it on an aeroplane out of boredom. The repository's commits run from 16 December 2017 to 24 January 2019.

## 3. What this project owes

- **John Conway**, for the game, and **Martin Gardner**, for telling everyone.
- **Don Woods**, for Immigration, the rule behind red against blue.
- **The author of the 2013 program.** This project started from reading it. Two ideas came from it: two colours drawn on alternate scanlines, and sound made from the grid. No code from it is in the new engines.
- **ZackAttack**, twice. His demo is the highest-resolution Life on the console that we found, and this project uses none of its technique. He also said first that a plain 4K Life was feasible, and at more cells than ours.
- **CommaVid**, who did it first, on a cartridge almost nobody has seen.
- **Brian Shea**, for a public, readable example.
- **batari Basic**, which the 2013 program borrows a score routine and playfield macros from. This project has not used them.

## 4. What is uncertain

- **The year of Video Life.** Wikipedia gives none. The 2001 write-up says 1982. A search summary says most listings give 1981 and one database gives May 1981.
- **What a copy sells for.** The 2001 write-up says "over $250". The Chicago Reader said up to 3,000 dollars in 2003. A summary Michael found says 2,000 to 7,000 dollars for boxed copies, with no source, and the 2001 write-up says the cartridge had no box.
- **Whether Video Life was made to show off MagiCard.** Only the 2001 write-up says so, and it cites nothing.
- **Video Life's grid size.** Not found in any text. The video above should show it.
- **Whether ZackAttack finished the 4K version**, or released the demo. The thread does not say.
- **Who wrote the 2013 program.** A search summary of another AtariAge thread, in the 7800 forum, mentions a poster who "used a 32x16 cell world for his 2600 version". Nobody here has read that thread.
