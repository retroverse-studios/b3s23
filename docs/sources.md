# Sources

Every source behind `01-feasibility-review.md`, `history.md` and `decisions.md`, gathered on 2026-11-28. Add to this file when a new claim goes into the docs.

The last column matters. Most forum pages could not be opened, so the claim was taken from a search engine's summary of the page. Treat those as leads to confirm, and open the page in a browser before repeating the claim in public.

- **Read** means the page itself was fetched and the claim is on it.
- **Read from a PDF** means Michael saved the page from his browser on 2026-11-28 and its text was read. The PDFs hold other people's writing and are not in the repository.
- **Extract** means only a search summary was seen.
- **Refused** means a direct fetch was tried and the site answered 403 or 429.

## 1. Measured in this repository

| Claim | Where it comes from |
|---|---|
| The mono engine's cycles, bytes, RAM and speed | `docs/reference/engine-spike/engine.asm`, run by `measure.py` |
| The two-colour engine's cycles, bytes, RAM and speed | `docs/reference/engine-spike/immigration.asm`, run by `measure_immigration.py` |
| The 2013 code assembles to the same bytes as each half of `life.bin` | dasm 2.20.16 on Michael's copy, which is not in this repository |
| The zip holds the same files as the loose copies | `cmp` on each file, done before the folder was rearranged |
| The picture of display modes | `docs/reference/engine-spike/draw_modes.py` |
| Video Life: a 2,048-byte ROM, a grid of 96 by 80 in 960 bytes of cartridge RAM, two scanlines a cell, alternate columns on alternate frames | `docs/reference/video-life/measure_video_life.py`, run on a copy of the ROM that Michael downloaded from Atari Mania on 2026-11-28. The ROM is not in the repository |
| Cartridge 4: its speeds, how much of a frame the engine gets, that its patterns behave as named, how long the move between its two programs takes, and every check in its `SPEC.md` | `games/04-b3s23-hires/tools/check_life.py`, `check_fast.py`, `check_duel.py`, the three picture checks and `timing.py`, run by `make` and `make pictures` there |
| The browser player runs the ROM: the title, the 96 by 80 game, and its Walls and Black and white boxes the right way round | `shared/tools/check_page.py`, in headless Chrome, 2026-11-29. It needs Chrome and is not part of `make` |
| The manual's sections 15 and 16, a short history and design notes | Section 15 repeats `docs/history.md`, whose facts are sourced in section 3 below. Section 16 repeats `games/04-b3s23-hires/SPEC.md` and `docs/decisions.md`. "About three quarters of the console's time" is the spec's 5,000 cycles for the engine out of 19,912 a frame. "17 spare bytes" is the 14 left in slice 1 and the 3 in slice 6. "Some 4,200 generations" is the 3,200 counted for rc4 and the 1,040 that `check_rules.py` adds |
| The other rules: that the 40 by 38 game's second engine gives each rule's B and S, generation by generation, with both kinds of edge; their speed of about 3 generations a second; the longest unit; the cells' colours; that the logo stays Life; that RULE on the settings screen is the rule the game runs by | `games/04-b3s23-hires/tools/check_rules.py`. Its Python rule, built from the B and S that `tools/make_setup.py` lists, is the definition |
| SWAP and HUE: the second joystick stepping the rule with every generation one rule's, and the colours at every step of HUE in both Life games, with the background's scanline | `games/04-b3s23-hires/tools/check_rules.py`, sections 7 and 8 |
| That on 96 by 80 black cells on colour would look half as dark: the game draws each column every other frame | `games/04-b3s23-hires/SPEC.md`, section 2, and the 96 by 80 picture check |
| What each rule does on the 40 by 38 grid, as the manual's section 10 and its things to try describe it: Maze grows to a still maze, small patterns die or stop under Walled Cities, Coral and Day & Night, Coral's crust covers most of the grid, Seeds keeps changing, a T of four cells grows a maze for over a hundred generations, two cells under Seeds fill the grid | `games/04-b3s23-hires/tools/rule_tour.py`, from the cartridge's patterns and a random half-full field, with the edges wrapping |
| The four-colour game: that its two-board engine equals the rule computed on colours in Python, its speed of 2.7 generations a second, its units, who the console plays, its end, and its picture | `games/04-b3s23-hires/tools/check_quad.py` and `check_quad_picture.py`. The Python rule in `check_quad.py` is the definition: a newborn's colour is the majority of its parents' colours, bit by bit |
| With three parents of different colours, the two that cancel are red and yellow, or blue and green | Worked out from the rule above, colours numbered red 0, blue 1, green 2, yellow 3. The four cases: red, blue, green gives red. Red, blue, yellow gives blue. Red, green, yellow gives green. Blue, green, yellow gives yellow |
| The settings screen with a joystick and with a paddle, and that the games obey the settings | `games/04-b3s23-hires/tools/check_setup.py`. The paddle is a model in `shared/tools/vcs.py`, built from memory of how a paddle works and not checked against a real one |
| Cartridge 3: its speed and every check in its `SPEC.md` | `games/03-b3s23-sc/tools/`, run by `make` and `make pictures` there |
| Video Life's power-on sweep, and that it draws and changes a pattern when left alone | Runs on the same copy with scripts that were not kept. Not reproducible from the repository |

## 2. Read from the 2013 source

The 2013 program is not in this repository. These were read from Michael's copy, and nobody else can check them yet.

| Claim | File |
|---|---|
| 32 by 16 grid, Superchip, three 64-byte buffers | `life.asm`, the equates at the top and `runsim` |
| Two colours on alternate scanlines, swapped each frame | `life.asm`, `PF_LOOP1` and `PF_LOOP2` |
| 4 cells a call, three calls a frame, three frames of bookkeeping | `life.asm`, `runsim` and the phase code in overscan |
| Sound from an XOR fold of the grid | `life.asm`, `calculatesound` |
| Score routine and playfield macros from batari Basic | Comments in `scorekernel.asm`, `pf_drawing.h`, `pf_drawing.asm` |
| Undocumented opcodes `dcp`, `lax`, `arr`, `sbx` | `life.asm` and `scorekernel.asm` |
| Dates of June 2013 and December 2019 | Timestamps inside `life.zip` |

## 3. Web pages

### Other Life programs for the 2600

| Claim | Source | How read |
|---|---|---|
| ZackAttack's demo: 160 by 192, bus-stuffing, 30 Hz flicker, about 50 KB of RAM, would not run on a Harmony, untested on a real console when posted, built as a new cartridge type in Stella, aimed at his own cartridge | [AtariAge: Conway's game of life](https://forums.atariage.com/topic/245311-conways-game-of-life/), both pages | Read from a PDF |
| It was posted on 6 November 2015 | The same thread, as the forum showed it in Michael's time zone. A search summary said 5 November | Read from a PDF |
| 160 pixels a scanline, about half drawn on alternating frames, 25 TIA writes a scanline | The same thread, ZackAttack, 7 November 2015 | Read from a PDF |
| On 5 December 2015 ZackAttack proposed a 4K version at 30 by 30, with a display test using 120 bytes of RAM and 8 left for the algorithm | The same thread | Read from a PDF |
| SpiceWare: bus-stuffing "was used back in the day for The Graduate" | The same thread, 7 November 2015 | Read from a PDF |
| Andromeda Stardust's request for a way to doodle on the screen | The same thread, 6 November 2015 | Read from a PDF |
| DrWho198: "more of an hardware than software breakthrough" | The same thread, 7 December 2015 | Read from a PDF |
| No post in the thread mentions a 32 by 16 grid, a Superchip or a Genesis pad. The thread's last post is dated 9 December 2015 | The same thread | Read from a PDF |
| Michael's link into that thread, comment 3360687 | [The comment](https://forums.atariage.com/topic/245311-conways-game-of-life/#comment-3360687) | Not identified. The saved pages do not show comment numbers |
| A video of that demo, described as a prototype kernel for 160 by 192 bitmaps at 30 Hz | [YouTube](https://www.youtube.com/watch?v=bSWhDHybXDY) | Extract |
| The video's title is "Atari 2600 - Conway's game of life" and its channel is customfiber | YouTube's oEmbed record for that video | Read |
| The same thread, from the Internet Archive | `web.archive.org` copies of both thread addresses | Not seen. The fetcher cannot reach that site |
| Video Life was sold only by mail order to MagiCard owners. Fewer than 20 were made, footnoted to Joe Santulli, 2003. A 2003 Chicago Reader report put a cartridge at up to 3,000 dollars. The page gives no year for Video Life | [Wikipedia: CommaVid](https://en.wikipedia.org/wiki/CommaVid) | Read |
| CommaVid was first called Computer Magic Video, was founded in 1981 by Irwin Gaines, John Bronstein and Joseph Biel, and released six games between 1981 and 1983. 50 to 100 MagiCards were made, according to Gaines | The same page | Read |
| Video Life has 2K of ROM and 1K of RAM | [AtariAge: Info on KS](https://forums.atariage.com/topic/97812-info-on-ks/) | Extract |
| AtariAge estimates about 500 copies of Video Life. A release date of May 1981 | Search summary citing AtariAge and [TheGamesDB](https://www.thegamesdb.net/game.php?id=33495) | Extract |
| A video of Video Life running, titled "Video Life for the Atari 2600", on the channel Highretrogamelord | [YouTube](https://www.youtube.com/watch?v=gqSwlcb-NgU), from its oEmbed record. Michael supplied the link. The video itself has not been described here | Read |
| Video Life reads both joysticks, both fire buttons, Reset and both difficulty switches, never the keypad or paddle ports, and writes to the sound registers | Michael's own DiStella disassembly of the ROM, dated 29 December 2019. Not in the repository | Read |
| Video Life: model number cm002, released 1982, no box, made to show what MagiCard could do, "over $250", ROM not yet copied in 2001 | A write-up titled "Video Life", "(thing) by passport", dated 13 June 2001. The PDF does not name the site. The layout looks like Everything2 | Read from a PDF |
| life2600 is by Brian Shea, uses batari Basic and the DPC+ kernel, and was written on an aeroplane | [GitHub: metalbabble/life2600](https://github.com/metalbabble/life2600) | Read |
| Its commits run from 16 December 2017 to 24 January 2019 | [Its commit list](https://github.com/metalbabble/life2600/commits/master) | Read |
| The Equivocator demo includes a 5 by 8 Life | [AtariAge store: Equivocator demo](https://store.atariage.com/products/equivocator-demo-atari-2600) | Extract. Refused |
| RevEng, on 2 and 3 March 2015: he wrote a four-colour Life for the 2600 with an editor, a 32 by 16 world that wraps, and built-in start-ups of gliders colliding. The evidence for who wrote the 2013 code | [AtariAge: Coneay's Game of Life](https://atariage.com/forums/topic/235725-coneays-game-of-life/), in the 7800 programming forum | Read from a PDF |

### Life itself

| Claim | Source | How read |
|---|---|---|
| Devised by John Horton Conway in 1970. First public appearance in the October 1970 Scientific American, in Martin Gardner's "Mathematical Games" column | [Wikipedia: Conway's Game of Life](https://en.wikipedia.org/wiki/Conway%27s_Game_of_Life) | Read |
| The four rules, and the rulestring B3/S23 | The same page | Read |
| The fifty-dollar prize, and the Gosper glider gun's first glider on generation 15 and one every 30 after | The same page | Read |
| Long-running patterns are called methuselahs. The R-pentomino was the first found and takes 1,103 generations to settle | The same page | Read |
| The page covers Immigration and QuadLife | The same page | Extract. That part of the page came back as a summary |
| Wikipedia's "The Game of Life" is the Milton Bradley board game, first made in 1860 | [Wikipedia: The Game of Life](https://en.wikipedia.org/wiki/The_Game_of_Life) | Read |

### Life on the Atari computers

| Claim | Source | How read |
|---|---|---|
| phaeron, 25 February 2011: the Atari computer programs keep neighbour counts and visit only cells that change, and parallel adders are "probably disadvantageous on a 6502" | [AtariAge: Conway's Game of Life on the Atari](https://forums.atariage.com/topic/177747-conways-game-of-life-on-the-atari/), in the 8-bit computer forum | Read from a PDF |
| The thread's attachments are programs for the Atari 400 and 800, and are not the 2013 program | The five files, compared by name, size and date. Not used, and not in the repository | Checked |

### The two-colour rule

| Claim | Source | How read |
|---|---|---|
| Immigration is credited to Don Woods, 1971 | Search summary of a paper on arXiv, [2004.02720](https://arxiv.org/abs/2004.02720v1) | Extract |
| A newborn takes the majority colour of its three parents. Survivors keep their colour | [Stanford: variations on the Game of Life](https://cs.stanford.edu/people/eroberts/courses/soco/projects/2008-09/modeling-natural-systems/gameOfLife2.html) and [LifeWiki mirror: QuadLife](https://conwaylife.njohnston.ca/wiki/QuadLife) | Extract |
| The same, on the LifeWiki itself | [LifeWiki: Immigration](https://conwaylife.com/wiki/Immigration) | Not seen. Refused |

### Other rules

| Claim | Source | How it was seen |
|---|---|---|
| A Life-like rule is two states, the eight neighbours, and a rule that depends only on the cell and its count. B/S notation: B for birth, S for survival, so Life is B3/S23 | [Wikipedia: Life-like cellular automaton](https://en.wikipedia.org/wiki/Life-like_cellular_automaton) | Read |
| Day & Night is B3678/S34678 and is "symmetric under on-off reversal". Seeds is B2/S, and every live cell dies at once, "and many patterns lead to explosive chaotic growth" | The same page | Read |
| Day & Night: "Dead cells in a sea of live cells behave the same as live cells in a sea of dead cells." Seeds: "Every living cell dies every generation, but most patterns still explode." HighLife is B36/S23, "very similar to Conway's Life but with an interesting replicator" | [Golly: QuickLife](https://golly.sourceforge.io/Help/Algorithms/QuickLife.html) | Read |
| Maze is B3/S12345. From a random start it grows "complex mazes with well-defined walls outlining corridors" | [Wikipedia: Maze generation algorithm](https://en.wikipedia.org/wiki/Maze_generation_algorithm) and [LifeWiki mirror: Maze](https://conwaylife.njohnston.ca/wiki/OCA:Maze) | Read |
| Coral is B3/S45678, with "a surprisingly slow rate of expansion and an interesting coral-like texture" | [LifeWiki mirror: Coral](https://conwaylife.njohnston.ca/wiki/OCA:Coral) | Read |
| Walled Cities is B45678/S2345. A rectangular soup tends to make "a rectangular stable wall, which surrounds a region of high activity" | [LifeWiki mirror: Walled Cities](https://conwaylife.njohnston.ca/wiki/OCA:Walled_Cities) | Read |
| The same five on the LifeWiki itself | [LifeWiki](https://conwaylife.com/wiki/OCA:Maze) | Not seen. Refused |

None of these pages says who found or named the five rules, so the manual credits "other people" and names no one.

### Cartridge hardware

| Claim | Source | How read |
|---|---|---|
| A Melody board has 8K of RAM and 32K of flash as standard | [AtariAge store: Melody board](https://store.atariage.com/pages/melody-board) | Read |
| Its processor runs at 70 MHz. CDFJ+ sets it to 60 MHz | Search summary of AtariAge threads, among them [CDFJ overview](https://forums.atariage.com/topic/297759-part-1-cdfj-overview) and [CDFJ+](https://atariage.com/forums/topic/316378-cdfj/). The Melody page itself does not give a speed | Extract |
| CDFJ games should not be expected to work on the 2600+, Flashback consoles or MiSTer. The Harmony Encore will not support CDFJ+. PlusCart and UnoCart support is partial | Search summary of [AtariAge: CDFJ+ support](https://forums.atariage.com/topic/328026-cdfj-support/) and nearby threads. The summary did not say which post made which claim | Extract. Refused |
| E7 has 2K of RAM, the most among schemes that both Harmony and PlusCart support. 3E+ does not work on a Harmony | [AtariAge: Which bankswitching should I use](https://forums.atariage.com/topic/353882-which-bankswitching-should-i-use/), 2023 | Extract. Refused |
| 3E+ was designed by Thomas Jentzsch. The 3E scheme is capped at 32K of RAM | Search summary of [AtariAge: an easy to use 32K ROM, 32K RAM bankswitch method](https://atariage.com/forums/topic/317953-an-easy-to-use-32k-rom32k-ram-bankswitch-method/) and a [3E+ header file](https://rust-digger.code-maven.com/src/cc2600-0.4.4/headers/3eplus.h) | Extract |

### Names

| Claim | Source | How read |
|---|---|---|
| Two itch.io games are called Methuselah | [Felltree Interactive](https://felltree-interactive.itch.io/methuselah) and [Blackthornprod](https://blackthornprod-games.itch.io/methuselah) | Extract |
| An itch.io game is called Generations of Life | [RandomNick7](https://randomnick7.itch.io/generations-of-life) | Extract |
| No product titled B3/S23 was found | One web search, 2026-11-28. Its results were unrelated pages | Extract |
| No game titled Second Generation was found | One web search, 2026-11-28 | Extract |
| No game titled Petri was found | One web search, 2026-11-28, shared with other names | Extract |

### Emulators for the browser

| Claim | Source | How read |
|---|---|---|
| Stellerator is part of 6502.ts, by Christian Speckner and contributors, under the MIT licence. Its release 1.1.2 has a file made for embedding. Its keys: arrows or W A S D and Space or V for the left joystick, I J K L and B for the right, Shift+Space for SELECT, Shift+Enter for RESET, Enter for full screen, P for pause | `https://github.com/6502ts/6502.ts`: its README, its release 1.1.2 and `src/web/stella/driver/KeyboardIO.ts` | Read through GitHub's API, 2026-11-29 |
| Its M-Network cartridge does not store a write to the last byte of a RAM page. This ROM never writes there except to clear it at power-on | `src/machine/stella/cartridge/CartridgeE7.ts` in the same repository | Read through GitHub's API, 2026-11-29 |
| Javatari is under the AGPL, lists E7 among its formats, and in its release 5.0 never switches the 1K of RAM out again once it is switched in | `https://github.com/ppeccin/javatari.js`: its README and `release/stable/5.0/embedded/javatari.js` | Read through GitHub's API, 2026-11-29. The black screen was seen in headless Chrome with this ROM, while the 4K and Superchip ROMs ran in the same set-up. That test is not in the repository |
| Stella's Evolution licenses its code under MIT and its written content under CC BY-NC-SA 4.0 | Michael's own repository, `LICENSE` and `LICENSE-DOCS` | Read from his copy, 2026-11-29 |

## 4. Michael's other projects

| Claim | Source |
|---|---|
| How AI-assisted homebrew is being received, and what follows from it | Michael's notes for another project. Not public |
| Michael's 2019 disassembly of Video Life, his 2022 batari Basic sketch, and the folder he named after RevEng | Michael's backup of August 2022. Not in the repository |
| Stella's Evolution is a series by hardware tier, and Stella Was Aware is a planned ARM cartridge | [Stella's Evolution](https://github.com/retroverse-studios/stellas-evolution), its README |
| The repository layout, the numbered docs and the writing rules | Michael's other Atari projects |
| `shared/tools/vcs.py` | Unchanged from Michael's other Atari work. It began as `headless.py` in Stella's Evolution |

## 5. A summary Michael supplied

On 2026-11-28 Michael pasted a paragraph about Video Life that he had found. Its origin was not given. Its claims, checked against the pages above:

| Claim in the summary | Status |
|---|---|
| Video Life was developed and published by CommaVid, first called Computer Magic Video | Confirmed by Wikipedia |
| Released in 1982 | The 2001 write-up says 1982. Wikipedia gives no year. Other listings say 1981 |
| Fewer than 20 copies, sold by mail order to MagiCard owners | Confirmed by Wikipedia |
| Boxed copies have sold for 2,000 to 7,000 dollars | No source found. Wikipedia cites 3,000 dollars from 2003, and the 2001 write-up says the cartridge had no box |
| It was a demonstration of what MagiCard could do | The 2001 write-up says so and cites nothing |
| A 160 by 192 version was made in 2015 by independent developers | Matches ZackAttack's demo. The thread shows one author |

## 6. From the AI model's memory, not looked up

Nothing in this list has a source yet. Each needs one before it is repeated in public.

- The TIA's limits: 20 playfield bits a side, the bit order of PF0, PF1 and PF2, six sprite copies making 48 pixels, 76 CPU cycles a scanline, 262 scanlines a frame.
- The console's 128 bytes of RAM, and the Superchip adding 128 with separate read and write addresses.
- The dates in the RAM table: Superchip 1983, E7 1983, Harmony 2009.
- The TIA's sound: two voices, 32 pitches, 16 volume levels, and that its pitches are out of tune.
- "Soup" as Life hobbyists' term for a random starting field.
- The 2600 being a second-generation console.
- Still Life as a 2005 adventure game, and Glider as a 1988 Macintosh game.
- Stella's usual keys, as the manual gives them: Y, G, H, J and F for the right joystick, F1 and F2 for SELECT and RESET, F3 and F4 for the TV type, F5 to F8 for the difficulty switches.
- That a Harmony cartridge runs the E7 format.
- How paddles work, as decision 42 uses it: each port carries two, a paddle's position is read by timing how long its line takes to charge after the console lets it go, a full turn takes about a frame, and a paddle's button arrives on the pin a joystick uses for left or right.
- The M-Network (E7) cartridge's memory map and hotspots, as `games/04-b3s23-hires/SPEC.md` gives them. `shared/tools/vcs.py` is built from the same memory, so it does not confirm them. Gopher2600 runs the ROM as intended, which is one outside check.
- What Stella and Gopher2600 look for in a ROM to call it E7, and that Stella takes a 16K ROM for a Superchip one if each 4K of it starts with the same 128 bytes twice. Gopher2600 recognises the ROM. Stella has not been tried.
- The patterns' names and shapes in cartridges 3 and 4, and the numbers quoted for them: the gun's period of 30, the acorn's 633 cells at generation 5,206, the R-pentomino's 116 at 1,103, diehard's end at 130, the row of 39 that grows without end. `games/04-b3s23-hires/tools/check_life.py` confirms each number by running the pattern, but not that these are the names others use.
- That QuadLife gives a newborn with three parents of different colours the fourth colour. The pages in section 3 were read for the majority rule only. The four-colour game here does not do this, and decision 45 says so on the strength of this memory alone.
- Writing a flag into a TIA register with `php`, the stack pointer parked on it. An old trick, used in many 2600 games. No source found for who used it first.
