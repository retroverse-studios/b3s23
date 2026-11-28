#!/usr/bin/env python3
"""B3/S23 on a Superchip: the game's own checks, on the headless 6507.

    python3 tools/check_life.py build/b3s23sc.bin build/b3s23sc.sym

1. Power-on shows the logo and waits. RESET starts the game.
2. Every pattern loads as tools/make_tables.py draws it.
3. Every generation the ROM computes, with the edges wrapping and as
   walls, equals one computed in Python.
4. The longest engine unit, against what UNIT_TICKS allows.
5. The controls, in both halves of the grid's memory.
6. The title: SELECT past the last pattern returns to it, and left alone
   the logo comes alive, runs by the rule, and comes back.
7. The sound.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_tables as mt  # noqa: E402
from vcs import Run, symbols  # noqa: E402

ROWS, COLS, W = mt.ROWS, mt.COLS, mt.W
rom = open(sys.argv[1], "rb").read()
sym = symbols(sys.argv[2])
fails = 0
TITLE, ATTRACT, EDIT, RUN = 0, 1, 2, 3


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def addr(name):
    return sym[name] & 0x7F


ZG = addr("zgrid")
ZN = (ROWS - mt.SCROWS) * W


def cells_of(m):
    return mt.unpack(bytes(m.sc), bytes(m.ram[ZG:ZG + ZN]))


def life(cells, walls):
    n = {}
    for (r, c) in cells:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    rr, cc = r + dr, c + dc
                    if walls:
                        if not (0 <= rr < ROWS and 0 <= cc < COLS):
                            continue
                    else:
                        rr, cc = rr % ROWS, cc % COLS
                    n[(rr, cc)] = n.get((rr, cc), 0) + 1
    return {k for k, v in n.items() if v == 3 or (v == 2 and k in cells)}


def ram(run, name):
    return run.m.ram[addr(name)]


def gencount(m):
    return int(f"{m.sc[2]:02X}{m.sc[1]:02X}{m.sc[0]:02X}")


class Units:
    """Times every GenUnit call, and keeps the grid as it stands each time
    the generation count moves."""

    def __init__(self, run):
        self.m = run.m
        self.longest = 0
        self.start = None
        self.done = []
        self.seen = gencount(self.m)
        step = self.m.step

        def timed():
            if self.start is None and self.m.pc == sym["GenUnit"] and self.m.bank == 1:
                self.start, self.sp = self.m.clk, self.m.sp
            step()
            if self.start is not None and self.m.sp == (self.sp + 2) & 0xFF:
                self.longest = max(self.longest, self.m.clk - self.start)
                self.start = None
                if gencount(self.m) != self.seen:
                    self.seen = gencount(self.m)
                    self.done.append(cells_of(self.m))
        self.m.step = timed


def fresh(start=True):
    run = Run(rom, sym)
    for _ in range(3):
        run.frame()
    if start:
        run.frame(reset=True)
        for _ in range(3):
            run.frame()
    return run


def to_pattern(run, k):
    n = 0
    while not (ram(run, "pattern") == k and ram(run, "state") == EDIT):
        run.frame(select=ram(run, "state") == EDIT)
        run.frame()
        n += 1
        assert n < 100, "pattern never loaded"


print(f"check_life: {sys.argv[1]}")
names = [n for n, _ in mt.PATTERNS]

# 1. power-on
run = fresh(start=False)
say("power-on shows the logo and waits", ram(run, "state") == TITLE and cells_of(run.m) == mt.cells("logo"),
    f"state {ram(run, 'state')}, {len(cells_of(run.m))} cells")
run.frame(reset=True)
for _ in range(3):
    run.frame()
say("RESET starts the game on the acorn, in edit mode",
    ram(run, "state") == EDIT and cells_of(run.m) == mt.cells("acorn"), f"state {ram(run, 'state')}")

# 2. patterns
bad = []
for k, name in enumerate(names):
    if k == 0:
        continue
    to_pattern(run, k)
    got = cells_of(run.m)
    if name == mt.SOUP:
        if not 550 < len(got) < 970:
            bad.append(f"soup has {len(got)} cells")
    elif got != mt.cells(name):
        bad.append(name)
say(f"all {len(names) - 1} game patterns load as drawn, and soup is about half full", not bad, ", ".join(bad))

# 3 and 4. generations
longest, total, fpg = 0, 0, []
for walls in (False, True):
    mism = []
    for k, name in enumerate(names):
        if name in ("logo", "blank"):
            continue
        run = fresh()
        to_pattern(run, k)
        cells = cells_of(run.m)
        units = Units(run)
        run.frame(reset=True, left_a=walls)
        f0 = run.frames
        want_n = 40
        while len(units.done) < want_n and run.frames - f0 < 2000:
            run.frame(left_a=walls)
        for i, got in enumerate(units.done[:want_n]):
            cells = life(cells, walls)
            if got != cells:
                mism.append(f"{name}: generation {i + 1}")
                break
        if len(units.done) < want_n:
            mism.append(f"{name}: only {len(units.done)} generations")
        total += min(want_n, len(units.done))
        longest = max(longest, units.longest)
        fpg.append((run.frames - f0) / max(1, len(units.done)))
    say(f"40 generations of each pattern equal the reference, edges {'as walls' if walls else 'wrapping'}",
        not mism, "; ".join(mism[:4]))
limit = (sym["UNIT_TICKS"] - 1) * 64
say(f"the longest engine unit is {longest} cycles; UNIT_TICKS allows {limit}", 0 < longest <= limit)
f = sum(fpg) / len(fpg)
print(f"        {total} generations checked. {f:.2f} frames a generation, {60 / f:.1f} generations a second")

# 5. controls
run = fresh()
to_pattern(run, names.index("blank"))
x, y = ram(run, "cursX"), ram(run, "cursY")
run.frame(stick="R")
for _ in range(3):
    run.frame()
run.frame(fire=True)
run.frame()
say("the stick moves the cursor a cell, and fire sets it, in the Superchip's rows",
    cells_of(run.m) == {(y, x + 1)} and y < mt.SCROWS, f"{sorted(cells_of(run.m))}")
run.frame(fire=True)
run.frame()
say("fire again clears it", cells_of(run.m) == set())
for _ in range(120):
    run.frame(stick="D")
    if ram(run, "cursY") == 30:
        break
for _ in range(3):
    run.frame()
run.frame(fire=True)
run.frame()
say("and in the console's rows", cells_of(run.m) == {(30, x + 1)}, f"{sorted(cells_of(run.m))}")
run.frame(stick="D")                    # to an empty row, then paint along it
for _ in range(3):
    run.frame()
for _ in range(60):
    run.frame(stick="R", fire=True)
painted = cells_of(run.m) - {(30, x + 1)}
say("holding fire while moving paints a line", len(painted) > 8 and {r for r, _ in painted} == {31},
    f"{len(painted)} cells")
for _ in range(200):
    run.frame(stick="R")
for _ in range(200):
    run.frame(stick="U")
say("the cursor wraps at 40 columns and 38 rows", ram(run, "cursX") < COLS and ram(run, "cursY") < ROWS)

run = fresh()
run.frame(reset=True, right_a=True)
for _ in range(60):
    run.frame(right_a=True)
say("right difficulty at A: RESET runs exactly one generation",
    gencount(run.m) == 1 and ram(run, "state") == EDIT, f"{gencount(run.m)} generations")
run = fresh()
run.frame(reset=True)
for _ in range(4):
    run.frame()
mid = ram(run, "row")
run.frame(fire=True)
for _ in range(20):
    run.frame()
say("fire pauses, after finishing the generation under way",
    mid != 0xFF and ram(run, "state") == EDIT and ram(run, "row") == 0xFF and gencount(run.m) >= 1,
    f"row was {mid}, state now {ram(run, 'state')}")

# 6. the title
run = fresh()
to_pattern(run, len(names) - 1)
run.frame(select=True)
for _ in range(4):
    run.frame()
say("SELECT past the last pattern returns to the title",
    ram(run, "state") == TITLE and cells_of(run.m) == mt.cells("logo"))
units = Units(run)
n = 0
while ram(run, "state") == TITLE and n < 1200:
    run.frame()
    n += 1
say("left alone for a few seconds, the logo comes alive", ram(run, "state") == ATTRACT, f"after {n} frames")
for _ in range(400):
    run.frame()
cells = mt.cells("logo")
ok = len(units.done) > 20
for got in units.done[:30]:
    cells = life(cells, False)
    ok = ok and got == cells
say("and what it does is Life", ok, f"{len(units.done)} generations")
run.frame(fire=True)
for _ in range(4):
    run.frame()
say("any button brings the logo back", ram(run, "state") == TITLE and cells_of(run.m) == mt.cells("logo"))
n = 0
while not (ram(run, "state") == TITLE and n > 700) and n < 9000:
    run.frame()
    n += 1
    if ram(run, "state") == ATTRACT:
        seen_attract = True
say("left alone again, it runs its show and comes back by itself",
    ram(run, "state") == TITLE and cells_of(run.m) == mt.cells("logo") and n < 9000, f"after {n} frames")

# 7. sound
run = fresh()
heard = []
run.m.on_tia = lambda line, landing, reg, value, pc: heard.append((reg, value))
for _ in range(60):
    run.frame()
quiet = not any(reg == 0x19 and v for reg, v in heard)
heard.clear()
run.frame(reset=True)
for _ in range(200):
    run.frame()
notes = {23, 19, 17, 15, 11, 9, 8, 7}
freqs = [v for reg, v in heard if reg == 0x17]
say("silent in edit mode, and a note after each generation while running",
    quiet and freqs and set(freqs) <= notes and len(freqs) >= gencount(run.m),
    f"{len(freqs)} notes for {gencount(run.m)} generations")

print(f"check_life: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
