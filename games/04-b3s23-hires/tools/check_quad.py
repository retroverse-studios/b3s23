#!/usr/bin/env python3
"""The four-colour game, QUAD, on the headless 6507.

    python3 tools/check_quad.py build/hires.bin build/hires.sym

The rule. Cells live and die as in Life. A cell's colour is two bits. A
newborn cell takes, for each bit, what most of its three parents have,
and a survivor keeps its colour. So when two parents share a colour the
newborn has it, and when all three differ it has one of them.

1. QUAD on the title's menu starts it, with an empty board.
2. Every generation the ROM computes, from random four-colour boards,
   equals that rule computed in Python, with the edges wrapping and as
   walls, and its count of each colour matches the board.
3. Setting up: a cell placed in a corner is that corner's colour, from
   either joystick, a colour has a limit, and fire on a cell takes it back.
4. Starting: a colour with no cells is the console's and gets ten in its
   own corner. Colours 2 and 3 are the console's in the run whoever
   placed them.
5. The run: the console's colours make drops, and a player's drop lands
   at the end of its generation in the player's colour.
6. The end, and the winner's colour.
7. SELECT is a step back, and at last to the title with its arrow on QUAD.
8. Every frame 262 lines, no stray write, no work past a timer, and the
   longest unit of work inside its limit.
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_duel as md  # noqa: E402
import make_fast as mf  # noqa: E402
import make_setup as ms  # noqa: E402
from vcs import Run, symbols  # noqa: E402

ROWS, COLS, W, PLANE = md.ROWS, md.COLS, md.W, md.PLANE
rom = open(sys.argv[1], "rb").read()
sym = symbols(sys.argv[2])
fails = 0
QUAD_LINE = mf.GAMES.index("QUAD ")
SETUP, RUN, OVER = 0, 1, 2
WIN = [0x42, 0x82, 0xC2, 0x14]
lines_seen = set()


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def a(name, k=0):
    return (sym[name] & 0x7F) + k


def z(run, name, k=0):
    return run.m.ram[a(name, k)]


def frames(run, n, **inputs):
    for _ in range(n):
        lines_seen.add(run.frame(**inputs))


def board_of(m):
    """(row, column) -> colour 0 to 3, from the two boards."""
    set0, clear0 = md.planes(m.e7pages[2])
    set1, clear1 = md.planes(m.e7pages[3])
    assert not set0 & clear0 and not set1 & clear1, "a cell in both planes of a board"
    assert set0 | clear0 == set1 | clear1, "the two boards disagree about which cells are alive"
    return {k: (k in set0) + 2 * (k in set1) for k in set0 | clear0}


def poke(run, board):
    """Put a board straight into RAM, as if players had placed it."""
    for page, bit in ((2, 1), (3, 2)):
        ram = run.m.e7pages[page]
        ram[md.RED:md.RED + PLANE] = md.pack({k for k, v in board.items() if v & bit})
        ram[md.BLUE:md.BLUE + PLANE] = md.pack({k for k, v in board.items() if not v & bit})
    for c in range(4):
        run.m.ram[a("Qcnt", c)] = min(255, sum(1 for v in board.values() if v == c))


def step(cells, walls):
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
            out[k] = (sum(p & 1 for p in par) >= 2) + 2 * (sum(p >> 1 for p in par) >= 2)
    return out


class Watch:
    """Keeps the board and the counts as each generation ends, and times
    every unit of the engine's work."""

    def __init__(self, run):
        m = self.m = run.m
        self.done, self.longest, self.start = [], 0, None
        self.first = None                       # the board as the first generation begins
        self.gen = z(run, "Dgen") + 256 * z(run, "Dgen", 1)
        step_ = m.step

        def timed():
            if self.start is None and m.pc == sym["QUnit"] and m.bank == 6:
                self.start, self.sp = m.clk, m.sp
                if self.first is None:
                    self.first = board_of(m)
                gen = m.ram[a("Dgen")] + 256 * m.ram[a("Dgen", 1)]
                if gen != self.gen:                 # the first unit after a generation ended
                    self.gen = gen
                    self.done.append((board_of(m), [m.ram[a("Qcnt", c)] for c in range(4)]))
            step_()
            if self.start is not None and m.sp == (self.sp + 2) & 0xFF:
                self.longest = max(self.longest, m.clk - self.start)
                self.start = None
        m.step = timed


def fresh(drops=None):
    """A console in QUAD, setting up, from the title's menu."""
    run = Run(rom, sym)
    frames(run, 3)
    if drops is not None:
        run.m.ram[a("optD")] = drops            # as the settings screen would leave it
    for _ in range(QUAD_LINE):
        frames(run, 2, stick="D")
        frames(run, 2)
    frames(run, 2, fire=True)
    frames(run, 3)
    assert z(run, "slice") == 1, "QUAD on the menu did not start the four-colour game"
    return run


print(f"check_quad: {sys.argv[1]}")

# 1. from the menu
run = fresh()
say("QUAD on the menu starts the four-colour game: setting up, an empty board, and the fire that chose it places nothing",
    z(run, "Dstate") == SETUP and not board_of(run.m))

# 2. the rule
q = random.Random(1986)
longest, total = 0, 0
for walls in (False, True):
    bad = []
    for trial in range(6):
        run = fresh(drops=0)                    # no drops, so that nothing but the rule changes the board
        density = q.choice((0.15, 0.3, 0.45))
        board = {(r, c): q.randrange(4) for r in range(ROWS) for c in range(COLS) if q.random() < density}
        poke(run, board)
        watch = Watch(run)
        frames(run, 1, reset=True, left_a=walls)
        want = 28                               # a drop is earned at generation 32
        while len(watch.done) < want and run.frames < 4000:
            frames(run, 1, left_a=walls)
        cells = board
        for i, (got, counts) in enumerate(watch.done[:want]):
            cells = step(cells, walls)
            if got != cells:
                bad.append(f"board {trial}: generation {i + 1}, {len(set(got.items()) ^ set(cells.items()))} cells differ")
                break
            should = [sum(1 for v in cells.values() if v == c) for c in range(4)]
            if counts != should:
                bad.append(f"board {trial}: generation {i + 1} counts {counts}, is {should}")
                break
        if len(watch.done) < want:
            bad.append(f"board {trial}: only {len(watch.done)} generations")
        total += min(want, len(watch.done))
        longest = max(longest, watch.longest)
    say(f"168 generations from random four-colour boards equal the rule, and the counts match, "
        f"edges {'as walls' if walls else 'wrapping'}", not bad, "; ".join(bad[:3]))
limit = (sym["DUNIT_TICKS"] - 1) * 64
say(f"the longest unit of the engine's work is {longest} cycles; DUNIT_TICKS allows {limit}", 0 < longest <= limit)
run = fresh(drops=0)
poke(run, {(5, 5): 0, (5, 6): 0, (5, 7): 0, (12, 9): 3, (12, 10): 3, (12, 11): 3})
watch = Watch(run)
frames(run, 1, reset=True)
f0 = run.frames
while len(watch.done) < 20:
    frames(run, 1)
fpg = (run.frames - f0) / len(watch.done)
print(f"        {fpg:.2f} frames a generation, {60 / fpg:.1f} generations a second")

# 3. setting up
run = fresh()
got, shown = {}, {}
for colour, (cy, cx) in enumerate(((4, 3), (4, 12), (14, 3), (14, 12))):
    for stick in (0, 1):
        run.m.ram[a("Dcx", stick)], run.m.ram[a("Dcy", stick)] = cx + stick, cy
        frames(run, 1, **({"fire": True} if stick == 0 else {"fire1": True}))
        frames(run, 2)
    b = board_of(run.m)
    got[colour] = (b.get((cy, cx)), b.get((cy, cx + 1)))
    shown[colour] = (z(run, "QcurCol"), z(run, "QcurCol", 1))
say("either joystick places in any corner, in that corner's colour",
    got == {c: (c, c) for c in range(4)}, f"{got}")
CURSOR = [0x4E, 0x8E, 0xCE, 0x1E]
say("while setting up, a cursor is the colour of the corner it is in",
    shown == {c: (CURSOR[c], CURSOR[c]) for c in range(4)}, f"{shown}")
frames(run, 1, reset=True)
frames(run, 3)
say("and once the game runs, each cursor is its player's colour, wherever it is",
    z(run, "Dstate") == RUN and (z(run, "QcurCol"), z(run, "QcurCol", 1)) == (CURSOR[0], CURSOR[1]))
run = fresh()
cap = ms.SLIDERS[1][2][ms.DEFAULTS[1]]
placed = 0
for k in range(cap + 3):                        # colour 0, down two columns of its corner
    run.m.ram[a("Dcx")], run.m.ram[a("Dcy")] = k // 8, k % 8
    frames(run, 1, fire=True)
    frames(run, 2)
b = board_of(run.m)
say(f"a colour may have {cap} cells and no more", len(b) == cap and z(run, "Qcnt") == cap, f"{len(b)} cells")
run.m.ram[a("Dcx")], run.m.ram[a("Dcy")] = 0, 0
frames(run, 1, fire=True)
frames(run, 2)
say("fire on a cell takes it back, and its colour's count with it",
    (0, 0) not in board_of(run.m) and z(run, "Qcnt") == cap - 1, f"count {z(run, 'Qcnt')}")

# 4. starting
run = fresh()
frames(run, 1, fire=True)                       # one cell of colour 0
frames(run, 2)
mine = board_of(run.m)
watch = Watch(run)
frames(run, 1, reset=True)
frames(run, 1)
b = watch.first
by = {c: {k for k, v in b.items() if v == c} for c in range(4)}
home = {0: lambda r, c: r < 10 and c < 8, 1: lambda r, c: r < 10 and c >= 8,
        2: lambda r, c: r >= 10 and c < 8, 3: lambda r, c: r >= 10 and c >= 8}
say("one colour placed: at RESET the console takes the other three, each with ten cells in its own corner",
    z(run, "Dai") == 0b1110 and by[0] == set(mine) and all(len(by[c]) == 10 and all(home[c](*k) for k in by[c])
                                                           for c in (1, 2, 3)),
    f"ai {z(run, 'Dai'):04b}, cells {[len(by[c]) for c in range(4)]}")
run = fresh()
watch = Watch(run)
frames(run, 1, reset=True)
frames(run, 1)
say("nothing placed: the console plays all four", z(run, "Dai") == 0b1111 and len(watch.first) == 40,
    f"ai {z(run, 'Dai'):04b}, {len(watch.first)} cells")
run = fresh()
poke(run, {(4, 3): 0, (4, 12): 1, (14, 3): 2, (14, 12): 3})
watch = Watch(run)
frames(run, 1, reset=True)
frames(run, 1)
say("all four placed by hand: the joysticks play colours 0 and 1 and the console plays 2 and 3, with no cells added",
    z(run, "Dai") == 0b1100 and len(watch.first) == 4, f"ai {z(run, 'Dai'):04b}")

# 5. the run
run = fresh()
frames(run, 1, reset=True)                      # four consoles
watch = Watch(run)
asked = [0, 0, 0, 0]
n = 0
while z(run, "Dstate") == RUN and n < 6000:
    before = z(run, "Dflags")
    frames(run, 1)
    now = z(run, "Dflags")
    for c in range(4):
        asked[c] += (now >> c & 1) > (before >> c & 1)
    n += 1
counts = [z(run, "Qcnt", c) for c in range(4)]
best = max(counts)
want_bg = WIN[counts.index(best)] if counts.count(best) == 1 else 0x06
say(f"four consoles play a whole game: drops asked for {asked}, and it ends after 240 generations",
    z(run, "Dstate") == OVER and z(run, "Dgen") == 240 and sum(asked) >= 4, f"state {z(run, 'Dstate')}, {n} frames")
say(f"the background is the winner's colour: cells {counts}", z(run, "QbgCol") == want_bg,
    f"${z(run, 'QbgCol'):02X}, want ${want_bg:02X}")
fpg = n / max(1, len(watch.done))
print(f"        with four consoles, {fpg:.1f} frames a generation, {60 / fpg:.1f} generations a second")
frames(run, 1, reset=True)
frames(run, 2)
say("RESET then starts a new setup", z(run, "Dstate") == SETUP and not board_of(run.m))

run = fresh()
poke(run, {(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 0, (0, 14): 1, (0, 15): 1, (1, 14): 1, (1, 15): 1,
           (18, 0): 2, (18, 1): 2, (19, 0): 2, (19, 1): 2, (18, 14): 3, (18, 15): 3, (19, 14): 3, (19, 15): 3})
run.m.ram[a("Dcx")], run.m.ram[a("Dcy")] = 5, 8
run.m.ram[a("Dcx", 1)], run.m.ram[a("Dcy", 1)] = 10, 8
watch = Watch(run)
frames(run, 1, reset=True)
frames(run, 3)
frames(run, 1, fire=True, fire1=True)
while len(watch.done) < 2 and run.frames < 2000:
    frames(run, 1)
b = watch.done[0][0]                        # the generation it was asked in: alone, it dies in the next
say("a player's drop lands at the end of its generation, in the player's colour: left colour 0, right colour 1",
    b.get((8, 5)) == 0 and b.get((8, 10)) == 1, f"{b.get((8, 5))} and {b.get((8, 10))}")

# 7. SELECT
run = fresh()
frames(run, 1, fire=True)
frames(run, 2)
frames(run, 1, reset=True)
frames(run, 20)
running = z(run, "Dstate")
frames(run, 1, select=True)
frames(run, 2)
say("SELECT during a game stops it for a new setup", running == RUN and z(run, "Dstate") == SETUP and not board_of(run.m))
frames(run, 1, fire=True)
frames(run, 2)
had = len(board_of(run.m))
frames(run, 1, select=True)
frames(run, 2)
say("SELECT with cells placed clears the board and stays", had == 1 and not board_of(run.m) and z(run, "slice") == 1)
frames(run, 30, select=True)
frames(run, 4)
say("SELECT on an empty board goes to the title, with the menu still on QUAD",
    z(run, "slice") == 2 and z(run, "game") == QUAD_LINE, f"slice {z(run, 'slice')}, game {z(run, 'game')}")

# 8. the frames
say(f"every frame of all this was 262 lines: {sorted(lines_seen)}", lines_seen == {262})
say("no read of a write port, no stray write, no work past a timer",
    not run.m.bad_reads and not run.m.bad_writes and not run.m.timer_overruns,
    f"{run.m.bad_reads[:2]} {run.m.bad_writes[:2]} {run.m.timer_overruns[:2]}")

print(f"check_quad: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
