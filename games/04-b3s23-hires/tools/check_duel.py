#!/usr/bin/env python3
"""Red v Blue in the 16K cartridge: its own checks, on the headless 6507.

    python3 tools/check_duel.py build/hires.bin build/hires.sym

0. DUEL on the title's menu starts it, with an empty board.

1. Every generation the ROM computes, from random two-colour boards,
   equals Immigration computed in Python, with the edges wrapping and as
   walls, and the counts on the strip match the board.
2. The longest engine unit, against what UNIT_TICKS allows.
3. Setting up: each cursor stays in its own half, fire places and takes
   back, ten cells at most, never on the other colour.
4. Drops: three to start, one lands at the end of the generation it was
   asked for, one more is earned every 32 generations.
5. The end: 240 generations, then the winner's colour, then RESET.
6. SELECT is a step back: from a game to an empty board, from an empty
   board to the title, where the menu still points at DUEL.
7. The menu's setting changes a game's length.
8. The console plays a colour that has placed no cells: it starts with one
   of its four sets of ten in its own half, moves its cursor a cell at a
   time, and uses its drops.
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_duel as mt  # noqa: E402
import make_fast as mf  # noqa: E402
from vcs import Run, symbols  # noqa: E402

ROWS, COLS, W = mt.ROWS, mt.COLS, mt.W
PLANE = ROWS * W
rom = open(sys.argv[1], "rb").read()
sym = symbols(sys.argv[2])
fails = 0
R, B = "r", "b"


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def a(name):
    """A variable of the duel's in the console's RAM."""
    return sym["D" + name] & 0x7F


def board_of(m):
    """The board, from RAM page 2."""
    red, blue = mt.planes(m.e7pages[2])
    assert not red & blue, "a cell in both colours"
    return {**{k: R for k in red}, **{k: B for k in blue}}


def poke(run, board):
    """Put a board straight into RAM, as if two players had placed it: a
    colour with no cells counted would be taken over by the console."""
    page = run.m.e7pages[2]
    for colour, base in ((R, mt.RED), (B, mt.BLUE)):
        page[base:base + PLANE] = mt.pack({k for k, v in board.items() if v == colour})
    run.m.ram[a("popL")] = run.m.ram[a("popL") + 1] = 1


def immigration(cells, walls):
    around = {}
    for (r, c), v in cells.items():
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    rr, cc = r + dr, c + dc
                    if walls:
                        if not (0 <= rr < ROWS and 0 <= cc < COLS):
                            continue
                    else:
                        rr, cc = rr % ROWS, cc % COLS
                    around.setdefault((rr, cc), []).append(v)
    out = {}
    for k, par in around.items():
        if k in cells:
            if len(par) in (2, 3):
                out[k] = cells[k]
        elif len(par) == 3:
            out[k] = R if par.count(R) >= 2 else B
    return out


def bcd(h, l):
    return int(f"{h:X}{l:02X}")


def ram(run, name, k=0):
    return run.m.ram[a(name) + k]


class Units:
    """Times every GenUnit call, and keeps the board and the counts as
    they stand when each generation is finished."""

    def __init__(self, run):
        self.m = run.m
        self.longest = 0
        self.start = None
        self.done = []
        step = self.m.step

        def timed():
            if self.start is None and self.m.pc == sym["DGenUnit"] and self.m.bank == 6:
                self.start, self.sp = self.m.clk, self.m.sp
            step()
            if self.start is not None and self.m.sp == (self.sp + 2) & 0xFF:
                self.longest = max(self.longest, self.m.clk - self.start)
                self.start = None
                if self.m.ram[a("rowoff")] == 0xFF:
                    r = bytes(self.m.ram)
                    self.done.append((board_of(self.m), bcd(r[a("popH")], r[a("popL")]),
                                      bcd(r[a("popH") + 1], r[a("popL") + 1])))
        self.m.step = timed


DUEL_LINE = mf.GAMES.index("DUEL ")


def frames(run, n, **inputs):
    return [run.frame(**inputs) for _ in range(n)]


def fresh():
    """A console in Red v Blue, setting up, from the title's menu."""
    run = Run(rom, sym)
    frames(run, 3)
    for _ in range(DUEL_LINE):
        frames(run, 2, stick="D")
        frames(run, 2)
    frames(run, 2, fire=True)               # held into the game's first frame
    frames(run, 3)
    assert run.m.ram[sym["slice"] & 0x7F] == 5, "DUEL on the menu did not start Red v Blue"
    return run


print(f"check_duel: {sys.argv[1]}")

# 0. from the menu
run = fresh()
say("DUEL on the menu starts Red v Blue: setting up, an empty board, and the fire that chose it places nothing",
    ram(run, "state") == 0 and not board_of(run.m) and run.m.e7page == 2)

# 1 and 2. random boards against the reference
q = random.Random(1971)
longest = 0
gens = 0
for walls in (False, True):
    bad = []
    for trial in range(8):
        run = fresh()
        density = q.choice((0.2, 0.35, 0.5))
        board = {(r, c): (R if q.random() < 0.5 else B)
                 for r in range(ROWS) for c in range(COLS) if q.random() < density}
        poke(run, board)
        units = Units(run)
        run.frame(reset=True, left_a=walls)
        while len(units.done) < 100 and run.frames < 3100:
            run.frame(left_a=walls)
        cells = board
        for i, (got, red, blue) in enumerate(units.done[:100]):
            cells = immigration(cells, walls)
            if got != cells:
                bad.append(f"board {trial}: generation {i + 1}")
                break
            want_r = sum(1 for v in cells.values() if v == R)
            want_b = len(cells) - want_r
            if (red, blue) != (want_r, want_b):
                bad.append(f"board {trial}: generation {i + 1} shows {red}-{blue}, is {want_r}-{want_b}")
                break
        if len(units.done) < 100:
            bad.append(f"board {trial}: only {len(units.done)} generations")
        gens += min(100, len(units.done))
        longest = max(longest, units.longest)
    say(f"800 generations from random boards equal Immigration, and the counts match, "
        f"edges {'as walls' if walls else 'wrapping'}", not bad, "; ".join(bad[:4]))

limit = (sym["DUNIT_TICKS"] - 1) * 64
say(f"the longest engine unit is {longest} cycles; DUNIT_TICKS allows {limit}", 0 < longest <= limit)

run = fresh()
poke(run, {(5, 5): R, (5, 6): R, (5, 7): R, (12, 9): B, (12, 10): B, (12, 11): B})
units = Units(run)
run.frame(reset=True)
f0 = run.frames
while len(units.done) < 60:
    run.frame()
fpg = (run.frames - f0) / len(units.done)
print(f"        {fpg:.2f} frames a generation, {60 / fpg:.1f} generations a second")

# 3. setting up
run = fresh()
for _ in range(80):
    run.frame(stick="R", stick1="L")
say("in setup the cursors stay in their own halves",
    ram(run, "cx") < 8 and ram(run, "cx", 1) >= 8,
    f"red at {ram(run, 'cx')}, blue at {ram(run, 'cx', 1)}")
run = fresh()
placed = 0
for k in range(14):                      # red tries 14 cells along a row
    run.frame(fire=True)
    run.frame()
    run.frame(stick="D")
    for _ in range(3):
        run.frame()
reds = [k for k, v in board_of(run.m).items() if v == R]
say("red can place ten cells and no more", len(reds) == 10 and bcd(ram(run, "popH"), ram(run, "popL")) == 10,
    f"{len(reds)} placed, strip shows {bcd(ram(run, 'popH'), ram(run, 'popL'))}")
for _ in range(5):                       # back up to the tenth cell placed
    run.frame(stick="U")
    for _ in range(3):
        run.frame()
run.frame(fire=True)
run.frame()
reds2 = [k for k, v in board_of(run.m).items() if v == R]
say("fire on your own cell takes it back", len(reds2) == 9, f"{len(reds2)}")

run = fresh()
poke(run, {(10, 3): B})                  # a blue cell under red's cursor
run.frame(fire=True)
run.frame()
say("red cannot place on a blue cell", board_of(run.m) == {(10, 3): B})

# 4. drops
run = fresh()
poke(run, {(0, 0): R, (0, 1): R, (1, 0): R, (1, 1): R,          # two blocks: still lifes
           (0, 14): B, (0, 15): B, (1, 14): B, (1, 15): B})
units = Units(run)
run.frame(reset=True)
say("each player starts the run with three drops", ram(run, "drops") == 3 and ram(run, "drops", 1) == 3)
for _ in range(20):
    run.frame(stick="D", stick1="L")
n0 = len(units.done)
run.frame(fire=True)
while len(units.done) < n0 + 1:
    run.frame()
cx, cy = ram(run, "cx"), ram(run, "cy")
b = board_of(run.m)
say("a drop lands at the end of the generation, under the cursor",
    b.get((cy, cx)) == R and ram(run, "drops") == 2, f"cell ({cy}, {cx}) is {b.get((cy, cx))}, drops {ram(run, 'drops')}")
while ram(run, "gen") < 33:
    run.frame()
say("every 32 generations a living player earns a drop", ram(run, "drops", 1) == 4,
    f"blue has {ram(run, 'drops', 1)}")

# 5. the end
while ram(run, "state") == 1 and run.frames < 4100:
    run.frame()
say("after 240 generations the game is over", ram(run, "state") == 2 and ram(run, "gen") == 240,
    f"state {ram(run, 'state')}, gen {ram(run, 'gen')}")
run.frame()                              # the next frame draws it
bg = run.m.ram[a("tO")]                  # Board puts it in COLUBK on line 64
red, blue = bcd(ram(run, "popH"), ram(run, "popL")), bcd(ram(run, "popH", 1), ram(run, "popL", 1))
want = 0x42 if red > blue else 0x82 if blue > red else 0x06
say("the background shows the winner", bg == want, f"{red}-{blue}, background ${bg:02X}")
run.frame(reset=True)
run.frame()
say("RESET then starts a new setup", ram(run, "state") == 0 and not board_of(run.m))

# 6. SELECT, a step back each time
run = fresh()
run.frame(fire=True)
frames(run, 2)
run.frame(reset=True)
frames(run, 30)
running = ram(run, "state")
run.frame(select=True)
frames(run, 2)
say("SELECT during a game stops it for a new setup", running == 1 and ram(run, "state") == 0 and not board_of(run.m))
run.frame(fire=True)
frames(run, 2)
placed = len(board_of(run.m))
run.frame(select=True)
frames(run, 2)
say("SELECT with cells placed clears the board and stays", placed == 1 and not board_of(run.m)
    and run.m.ram[sym["slice"] & 0x7F] == 5)
lines = frames(run, 30, select=True)        # held
frames(run, 4)
z = lambda name: run.m.ram[sym[name] & 0x7F]
say("SELECT on an empty board goes to the title, every frame 262 lines, with the menu still on DUEL",
    z("slice") == 2 and z("state") == 0 and z("game") == DUEL_LINE and set(lines) == {262},
    f"slice {z('slice')}, game {z('game')}, {sorted(set(lines))}")
say("no read of a write port, no stray write, no work past a timer",
    not run.m.bad_reads and not run.m.bad_writes and not run.m.timer_overruns,
    f"{run.m.bad_reads[:2]} {run.m.bad_writes[:2]} {run.m.timer_overruns[:2]}")

# 7. the menu's setting
run = Run(rom, sym)
frames(run, 3)
frames(run, 2, stick="U")                   # round to the setting's line
frames(run, 2)
frames(run, 2, stick="R")                   # its second value
frames(run, 2)
frames(run, 2, stick="U")                   # DUEL
frames(run, 2)
frames(run, 2, fire=True)
frames(run, 3)
poke(run, {(0, 0): R, (0, 1): R, (1, 0): R, (1, 1): R, (0, 14): B, (0, 15): B, (1, 14): B, (1, 15): B})
run.frame(reset=True)
bars = set()
while ram(run, "state") == 1 and run.frames < 4000:
    run.frame()
    bars.add(ram(run, "bar"))
want = mf.LIMITS[1]
say(f"with the menu's setting at {want}, a game ends after {want} generations, and the time bar has run its 16 steps",
    ram(run, "state") == 2 and ram(run, "gen") == want and bars == set(range(16)),
    f"state {ram(run, 'state')}, gen {ram(run, 'gen')}, bar steps {sorted(bars)}")

# 8. the console as a player
def seat(run):
    """Which of the console's sets a colour was given, as (set, top row), or None."""
    red, blue = mt.planes(run.m.e7pages[2])
    out = {}
    for name, cells, is_blue in (("red", red, False), ("blue", blue, True)):
        out[name] = next(((k, top) for k in range(len(mt.SEEDS)) for top in range(ROWS - 7)
                          if cells == mt.seed_cells(k, top, is_blue)), None)
    return out


run = fresh()
run.frame(fire=True)                        # red places one cell
frames(run, 3)
mine = {k for k, v in board_of(run.m).items() if v == R}
run.frame(reset=True)
run.frame()
got = seat(run)
blue = {k for k, v in board_of(run.m).items() if v == B}
say("red places a cell and blue none: at RESET the console takes blue, with one of its sets of ten in blue's half",
    ram(run, "ai") == 2 and got["blue"] is not None and len(blue) == 10 and all(c >= 8 for _, c in blue)
    and {k for k, v in board_of(run.m).items() if v == R} == mine,
    f"ai {ram(run, 'ai')}, blue's set and row {got['blue']}, {len(blue)} cells")
units = Units(run)
asked, jumps, last = 0, 0, (ram(run, "cx", 1), ram(run, "cy", 1))
f0 = run.frames
while ram(run, "state") == 1 and run.frames - f0 < 4000:
    before = ram(run, "flags")
    run.frame()
    asked += (ram(run, "flags") & 2) > (before & 2)
    now = (ram(run, "cx", 1), ram(run, "cy", 1))
    jumps += abs(now[0] - last[0]) + abs(now[1] - last[1]) > 1
    last = now
fpg = (run.frames - f0) / max(1, len(units.done))
say(f"through a whole game the console asks for {asked} drops, and its cursor never moves more than a cell a frame",
    ram(run, "state") == 2 and asked >= 3 and jumps == 0, f"{asked} drops, {jumps} jumps")
say(f"its thinking fits: the longest engine unit is still inside its limit, and a generation takes {fpg:.1f} frames",
    units.longest <= limit and fpg < 12.5 and not run.m.timer_overruns, f"{units.longest} cycles")
run.frame(reset=True)
frames(run, 2)
say("a new game gives both colours back to the players", ram(run, "ai") == 0 and ram(run, "state") == 0)

run = fresh()
run.frame(reset=True)
run.frame()
got = seat(run)
say("neither places a cell: the console plays both, each from a set of its own",
    ram(run, "ai") == 3 and got["red"] is not None and got["blue"] is not None, f"{got}")
run = fresh()
run.frame(fire=True, fire1=True)
frames(run, 3)
run.frame(reset=True)
run.frame()
say("both place a cell: the console plays neither", ram(run, "ai") == 0 and len(board_of(run.m)) == 2)

print(f"check_duel: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
