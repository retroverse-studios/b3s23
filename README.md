# B3/S23

Conway's Game of Life for the Atari 2600, on a plain 4K cartridge with no extra chip.

The name is the rule: a cell is born on 3 neighbours and survives on 2 or 3.

**Status, 2026-11-28:** four cartridges, each a step toward one. The newest runs Life at 96 by 80 on a 16K cartridge with 2K of RAM, and is where everything else will be gathered. It has no controls yet. Before it came the Superchip edition, with a title and Life on 40 by 38. Of the two plain 4K ones: The first plays, in Stella and in the test tools. The second, Red v Blue, passes every check but nobody has played it yet. Neither has run on a real console.

## What exists

- **High resolution**, in `games/04-b3s23-hires`: 96 by 80 cells, 7,680 of them, drawn the way CommaVid's Video Life drew them in 1981, with flicker. The glider gun runs at about 5 generations a second, a full random field at 1.2. Display and engine only so far. `SPEC.md` there has the rest.
- **The Superchip edition**, in `games/03-b3s23-sc`: 8K of ROM and Atari's 128-byte RAM chip. A title whose logo is made of live cells, and Life on 40 by 38 cells across the whole screen, with the Gosper glider gun among its patterns. 6.2 generations a second. Red v Blue and a four-player game are to be added to it. `SPEC.md` there has the rest.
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
docs/
  00-original-concept.md     the messages this project started from, unchanged
  01-feasibility-review.md   prior art, hardware limits, the measured engines, names
  decisions.md               the decision log
  history.md                 Life since 1970, Life on the 2600 since 1981, and what this project owes
  sources.md                 every source, and how each was read
  img/display-modes.png      what each display mode covers on a television
games/
  01-b3s23/                  the first cartridge: SPEC.md, src/, tools/, Makefile
  02-red-v-blue/             the second, for two players, laid out the same way
  03-b3s23-sc/               the Superchip edition: 8K, two banks, 40 by 38
  04-b3s23-hires/            high resolution: 16K with 2K of RAM, 96 by 80
  reference/
    engine-spike/            the two engines, the programs that measure them, the script that draws the picture
    video-life/              a script that measures how CommaVid's Video Life draws its grid. The ROM is not here
shared/
  frame.inc, pos.inc,        the frame, positioning, and six digits of text
  text48.inc, font.inc
  tools/vcs.py               a headless 2600 with a cycle-exact 6507, and three kinds of cartridge
  tools/gates.py             gates 1 to 5: size, opcodes, memory, frame shape, write timing
  tools/scenes.py            gate 6: pictures from Gopher2600
```

The files in `shared/` come from Michael's other Atari work, with small changes. `vcs.py` began as `headless.py` in [Stella's Evolution](https://github.com/retroverse-studios/stellas-evolution).

## Playing it

```
cd games/01-b3s23
make            # builds build/b3s23.bin and runs every check that needs no person
make run        # opens it in Stella
```

The joystick moves the cursor and fire flips a cell. RESET runs and pauses, and SELECT picks the next pattern. The left difficulty switch at A turns the edges into walls. The right one at A makes RESET run one generation at a time.

`make pictures` renders the test card and four scenes in Gopher2600 and compares them with the approved ones. It needs Gopher2600 in `.tools/`, which `shared/tools/get-gopher2600.sh` builds.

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

The idea is Michael Borck's. A generative AI model wrote the feasibility review, the two engines, the cartridge and their tests on 2026-11-28, at his direction. He has not reviewed the code yet.

## Licence

MIT. See `LICENSE`.
