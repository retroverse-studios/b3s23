# B3/S23

Conway's Game of Life for the Atari 2600, with no processor in the cartridge.

The name is the rule: a cell is born on 3 neighbours and survives on 2 or 3.

**Status, 2026-11-30:** four cartridges, each a step toward one. The newest is where everything is being gathered: a 16K cartridge with 2K of RAM, a title with a menu, Life at 96 by 80, Life at 40 by 38, Red v Blue for two players or one against the console, and a four-colour game for one or two with the console playing the rest. Version 1.0 is out. The four-colour game, five rules besides Life for the 40 by 38 game, a second joystick that changes the rule as it runs, and colours that count the generations are in the newest build. Four people on paddles is still to come. Before it came the Superchip edition and two plain 4K cartridges. Every cartridge passes its checks. Michael has played the game, in all its modes, in Stella, in the browser and on a real Atari 2600 from a Harmony cartridge.

## Play it

**The landing page:** <https://b3s23.retroverse.studio/>. It has the game running in the browser, the ROM, the manual and the source.

- **The ROM:** [`downloads/b3s23-v1.1-rc6.bin`](downloads/b3s23-v1.1-rc6.bin), the newest build, and [`downloads/b3s23-v1.0.bin`](downloads/b3s23-v1.0.bin), version 1.0. A 16K cartridge of type E7, for Stella or a Harmony cartridge.
- **The manual:** [`games/04-b3s23-hires/MANUAL.md`](games/04-b3s23-hires/MANUAL.md). It also says why the game is called B3/S23.
- **The plain 4K version:** [`downloads/b3s23-4k-v1.0-rc1.bin`](downloads/b3s23-4k-v1.0-rc1.bin).

To see the landing page on your own computer, run `python3 -m http.server` in this folder and open `http://localhost:8000`. The player will not start from a file opened directly.

## What exists

![The title: the logo B3/S23 in cells, and under it a menu of four games and a setting](docs/img/title.png)

![The glider gun at 96 by 80, with the status line](docs/img/hires-gun.png)

The newest cartridge: its title, and its 96 by 80 game with two frames laid over each other. `make look` in `games/04-b3s23-hires` draws the second.

- **The one binary**, in `games/04-b3s23-hires`. It starts on a title whose logo is made of live cells, and comes alive if left alone. The joystick moves up and down a menu of games, and fire starts one. The menu's last line opens a screen of sliders, worked with the joystick or with a paddle's dial: how long a game runs, the cells and drops of the two colour games, the 40 by 38 game's rule and whether a second joystick may change it, and whether the cells' colour shows the rule or the generations.
  - **96 by 80 cells**, 7,680 of them, drawn the way CommaVid's Video Life drew them in 1981, with flicker. A one-pixel cursor, nine patterns, a status line with the pattern's name and the generation count, walls or wrapping edges, a note for each generation. The glider gun runs at 6 generations a second, a single glider at 12, a full random field at 1.
  - **40 by 38 cells** across the whole screen, with no flicker, at 6.2 generations a second. Nine patterns, the Gosper glider gun among them. The settings can switch it to one of five other rules, Maze, Walled Cities, Coral, Day & Night and Seeds, which run at about 3 generations a second in a colour each.
  - **Red v Blue**, the DUEL line: the two-player game below, moved in as it is.
  - **Four colours**, the QUAD line: red, blue, green and yellow on Red v Blue's board, a corner each. Either joystick places cells of any colour by moving to that colour's corner. In the run the joysticks play red and blue, and the console plays green, yellow and any colour left empty. It runs at 2.7 generations a second.
  - `SPEC.md` there has the rest.
- **The Superchip edition**, in `games/03-b3s23-sc`: 8K of ROM and Atari's 128-byte RAM chip. The title and the 40 by 38 game were built here first. It is overtaken now and stays as a step.
- **The plain 4K cartridge**, in `games/01-b3s23`. Draw cells with a cursor or pick one of fourteen patterns, then run. 32 by 18 cells at 12.8 generations a second, or 16 by 9 big cells at 15, edges that wrap or walls, a note after every generation. `games/01-b3s23/SPEC.md` has the controls and how it works.
- **Red v Blue**, in `games/02-red-v-blue`: two players, two joysticks, Immigration on a 16 by 20 board. Set up 10 cells each, then run for 240 generations with drops. Its `SPEC.md` has the rules, which are proposals.
- An engine for one colour. It runs a 32 by 18 grid in the console's own 128 bytes of RAM at 12 generations a second.
- An engine for two colours, for a red against blue game. It runs a 16 by 20 board in the same 128 bytes at 7.5 generations a second.
- In both, a console switch chooses whether the edges wrap or are walls.
- A review of what the hardware allows, what others have built, and which cartridges are worth building.
- A history of Life on the 2600, with credits, and a list of every source.


## Read these

1. `docs/00-original-concept.md` for the idea, in Michael's words.
2. `docs/01-feasibility-review.md` for the answers. Section 1 is the short version, section 5 has the measurements and section 7 says what to build.
3. `docs/decisions.md` for what is settled and what is open.
4. `docs/history.md` for where Life came from, who put it on the 2600 before, and the credits.
5. `docs/sources.md` for where every claim came from.

## Layout

```
index.html                   the landing page
CNAME                        the page's address, for GitHub Pages
art/                         the box front and the paintings behind it, and how they were made
play/                        the browser player: a page, and the Stellerator emulator, which is not ours
downloads/                   the two ROMs that are released
LICENSE, LICENSE-DOCS        MIT for code and ROMs, CC BY-NC-SA 4.0 for the manual, documents and page
docs/
  00-original-concept.md     the messages this project started from, unchanged
  01-feasibility-review.md   prior art, hardware limits, the measured engines, names
  decisions.md               the decision log
  history.md                 Life since 1970, Life on the 2600 since 1981, and what this project owes
  sources.md                 every source, and how each was read
  img/display-modes.png      what each display mode covers on a television
  img/hires-gun.png          the 96 by 80 game, from Gopher2600
  img/title.png              the title, from Gopher2600
games/
  01-b3s23/                  the first cartridge: SPEC.md, src/, tools/, Makefile
  02-red-v-blue/             the second, for two players, laid out the same way
  03-b3s23-sc/               the Superchip edition: 8K, two banks, 40 by 38
  04-b3s23-hires/            the one binary: 16K with 2K of RAM, a title, 96 by 80, 40 by 38, Red v Blue and four colours
  reference/
    engine-spike/            the two engines, the programs that measure them, the script that draws the picture
    video-life/              a script that measures how CommaVid's Video Life draws its grid. The ROM is not here
shared/
  frame.inc, pos.inc,        the frame, positioning, and six digits of text
  text48.inc, font.inc
  tools/vcs.py               a headless 2600 with a cycle-exact 6507, and three kinds of cartridge: 4K, F8 with a Superchip, E7
  tools/gates.py             gates 1 to 5: size, opcodes, memory, frame shape, write timing
  tools/scenes.py            gate 6: pictures from Gopher2600
  tools/check_page.py        the browser player, in headless Chrome
  tools/compose_box.py       sets the type on the box front
```

The files in `shared/` come from Michael's other Atari work, with small changes. `vcs.py` began as `headless.py` in [Stella's Evolution](https://github.com/retroverse-studios/stellas-evolution).

## Playing it

```
cd games/01-b3s23
make            # builds build/b3s23.bin and runs every check that needs no person
make run        # opens it in Stella
```

The joystick moves the cursor and fire flips a cell. RESET runs and pauses, and SELECT picks the next pattern. The left difficulty switch at A turns the edges into walls. The right one at A makes RESET run one generation at a time.

The newest cartridge builds the same way in `games/04-b3s23-hires`, as `build/hires.bin`. It starts on a title. Move the joystick up and down to choose a game and press fire to start it. In a game the controls are the ones above, and SELECT after the last pattern goes back to the title. The 96 by 80 game starts running, so press RESET to pause and draw. If Stella shows a solid block where a grid should be, set the cartridge type to E7 in its Game Properties.

`make pictures` renders the test cards and the scenes in Gopher2600 and compares them with the approved ones. It needs Gopher2600 in `.tools/`, which `shared/tools/get-gopher2600.sh` builds.

## Checking the claims

```
cd docs/reference/engine-spike
make            # assembles both engines, runs each against a Python reference with the edges both ways, prints the cycle counts
make picture    # redraws docs/img/display-modes.png
```

Needs dasm 2.20 or later and Python 3. The picture needs Pillow. The full `make` takes a few minutes.

`docs/reference/video-life/measure_video_life.py` needs your own copy of the Video Life ROM.

## The 2013 program

This project began with a Life for the 2600 written in 2013 by someone else: 32 by 16 cells, on a 4K cartridge with a Superchip. Michael was given it and has permission to use it.

It is not in this repository. Its source does not name its author, and permission to use a program is not permission to publish it. No code from it is in either engine here.

The author is very probably RevEng, of the AtariAge forum, who described a program like it there in 2015. That is not yet confirmed with him. `docs/history.md` has the evidence.

The docs describe it, and give its speed as read from its source. Nobody has timed it, and until it can be published nobody else can check. So the docs claim no speed advantage over it.

## Credits

- The author of the 2013 program, very probably RevEng, whose work this project started from.
- ZackAttack, whose 2015 demo is the highest-resolution Life on the console that we found, and who proposed a plain 4K Life in the same thread.
- CommaVid, for Video Life, the first: 96 by 80 cells in 1981 or 1982.
- Don Woods, for Immigration, the two-colour rule, 1971.
- John Conway, for the Game of Life, 1970.

`docs/history.md` has the full account.

## How this is made

The idea is Michael Borck's. A generative AI model wrote the feasibility review, the engines, the cartridges, their tests, the manual and the landing page on 2026-11-28 and 29, at his direction. The paintings on the box and the page were made with a generative image model on his own machine: `art/README.md` has how. He checks the work by playing it, and does not review the code line by line. [`AI-USE.md`](AI-USE.md) has the full account.

## Licence

- The source code, the tools and the ROMs: MIT. See `LICENSE`.
- The manual, the documents, the paintings and the landing page: CC BY-NC-SA 4.0. See `LICENSE-DOCS`.
- The emulator in `play/` is Stellerator, from 6502.ts, by Christian Speckner and contributors, under its own MIT licence. See `play/LICENSE-stellerator.md`.
