#!/usr/bin/env python3
"""B3/S23's own checks, on the headless 6507.

    python3 tools/check_life.py build/b3s23.bin build/b3s23.sym

1. Every built-in pattern loads as tools/make_patterns.py draws it.
2. Every generation the ROM computes, with the edges wrapping and as
   walls, equals one computed in Python, for 120 generations of each
   pattern.
3. The longest engine unit, against what UNIT_TICKS allows.
4. Generations a second while running.
5. The controls: the cursor, fire, painting, pause, one generation at a
   time, and that a pause waits for the generation under way.

Exit status 0 when everything passes.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_patterns as mp  # noqa: E402
from vcs import Run, symbols  # noqa: E402

ROWS, COLS, W = mp.ROWS, mp.COLS, mp.W
rom = open(sys.argv[1], "rb").read()
sym = symbols(sys.argv[2])
fails = 0


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def addr(name):
    return sym[name] & 0x7F


def grid(run):
    g = addr("grid")
    return bytes(run.m.ram[g:g + ROWS * W])


def unpack(buf):
    out = set()
    for r in range(ROWS):
        for c in range(COLS):
            byte, mask = mp.bit_of(c)
            if buf[r * W + byte] & mask:
                out.add((r, c))
    return out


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


def ram(run, name, k=0):
    return run.m.ram[addr(name) + k]


def gencount(run):
    g = [ram(run, "gen", k) for k in range(3)]
    return int(f"{g[2]:02X}{g[1]:02X}{g[0]:02X}")


class UnitTimer:
    """Times every call of GenUnit, from its first cycle to its rts, and
    keeps the grid as it stands each time a generation is finished. The
    ROM starts the next generation in the same frame, so the end of a
    frame is too late to look."""

    def __init__(self, run):
        self.m = run.m
        self.longest = 0
        self.count = 0
        self.start = None
        self.done = []
        self.ram = []
        g, ro, gc = addr("grid"), addr("rowoff"), addr("gen")
        self.count_seen = bytes(self.m.ram[gc:gc + 3])
        step = self.m.step

        def timed():
            if self.start is None and self.m.pc == sym["GenUnit"]:
                self.start, self.sp = self.m.clk, self.m.sp
            step()
            if self.start is not None and self.m.sp == (self.sp + 2) & 0xFF:
                self.longest = max(self.longest, self.m.clk - self.start)
                self.count += 1
                self.start = None
                count = bytes(self.m.ram[gc:gc + 3])
                if self.m.ram[ro] == 0xFF and count != self.count_seen:
                    self.count_seen = count     # a unit that only waited is not a generation
                    self.done.append(bytes(self.m.ram[g:g + ROWS * W]))
                    self.ram.append(bytes(self.m.ram))
        self.m.step = timed


def fresh():
    run = Run(rom, sym)
    for _ in range(3):
        run.frame()
    return run


def to_pattern(run, k):
    while ram(run, "pattern") != k:
        run.frame(select=True)
        run.frame()


print(f"check_life: {sys.argv[1]}")

# 1. patterns
run = fresh()
names = [n for n, _ in mp.PATTERNS]
bad = []
for k, name in enumerate(names):
    to_pattern(run, k)
    got = unpack(grid(run))
    if name == mp.SOUP:
        if not 100 < len(got) < 476:
            bad.append(f"soup has {len(got)} cells")
    elif got != mp.cells(name):
        bad.append(name)
say(f"all {len(names)} patterns load as drawn, and soup is about half full", not bad, ", ".join(bad))

# 2 to 4. generations against the reference
timer_longest = 0
total_gens = 0
frames_per = []
for walls in (False, True):
    mism = []
    for k, name in enumerate(names):
        if name == "blank":
            continue
        run = fresh()
        timer = UnitTimer(run)
        to_pattern(run, k)
        cells = unpack(grid(run))
        run.frame(reset=True, left_a=walls)
        f0 = run.frames
        while len(timer.done) < 120 and run.frames - f0 < 2000:
            run.frame(left_a=walls)
        for i, snap in enumerate(timer.done[:120]):
            cells = life(cells, walls)
            if unpack(snap) != cells:
                mism.append(f"{name}: generation {i + 1}")
                break
        n = min(len(timer.done), 120)
        if n < 120:
            mism.append(f"{name}: only {n} generations in 2,000 frames")
        if gencount(run) != len(timer.done):
            mism.append(f"{name}: the counter says {gencount(run)}, the engine finished {len(timer.done)}")
        total_gens += n
        frames_per.append((run.frames - f0) / max(len(timer.done), 1))
        timer_longest = max(timer_longest, timer.longest)
    say(f"120 generations of each pattern equal the reference, edges {'as walls' if walls else 'wrapping'}",
        not mism, "; ".join(mism[:4]))

limit = (sym["UNIT_TICKS"] - 1) * 64
say(f"the longest engine unit is {timer_longest} cycles; UNIT_TICKS allows {limit}",
    0 < timer_longest <= limit)
fps = sum(frames_per) / len(frames_per)
print(f"        {total_gens} generations checked. {fps:.2f} frames a generation, "
      f"{60 / fps:.1f} generations a second")

# 6. big cells
CROWS, CCOLS, CW = mp.CROWS, mp.CCOLS, mp.CW
CG = addr("ghost")                          # cg sits where the small engine keeps ghost


def big_cells(r):
    out = set()
    for row in range(CROWS):
        for c in range(CCOLS):
            byte, mask = mp.cbit_of(c)
            if r[CG + row * CW + byte] & mask:
                out.add((row, c))
    return out


def shown(r):
    """The small-cell cells on the display rows the big kernel draws."""
    g = addr("grid")
    return {(row, c) for (row, c) in unpack(r[g:g + ROWS * W]) if row % 2 == 0}


def big_life(cells, walls):
    n = {}
    for (r, c) in cells:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    rr, cc = r + dr, c + dc
                    if walls:
                        if not (0 <= rr < CROWS and 0 <= cc < CCOLS):
                            continue
                    else:
                        rr, cc = rr % CROWS, cc % CCOLS
                    n[(rr, cc)] = n.get((rr, cc), 0) + 1
    return {k for k, v in n.items() if v == 3 or (v == 2 and k in cells)}


big_names = [n for n, _ in mp.BIG]
first_big = len(names)
bad = []
run = fresh()
for k, name in enumerate(big_names):
    to_pattern(run, first_big + k)
    r = bytes(run.m.ram)
    got = big_cells(r)
    if ram(run, "mode") != 1:
        bad.append(f"{name}: mode {ram(run, 'mode')}")
    elif name == mp.BIG_SOUP:
        if not 30 < len(got) < 115:
            bad.append(f"big soup has {len(got)} cells")
    elif got != mp.cells(name):
        bad.append(name)
    if shown(r) != mp.expand(got):
        bad.append(f"{name}: the display is not the big cells doubled")
say(f"all {len(big_names)} big-cell patterns load as drawn, and the display shows them doubled", not bad,
    ", ".join(bad))
to_pattern(run, 0)
say("SELECT goes back round to the small acorn", ram(run, "mode") == 0 and unpack(grid(run)) == mp.cells("acorn"))

big_longest = 0
for walls in (False, True):
    mism = []
    for k, name in enumerate(big_names):
        if name == "big blank":
            continue
        run = fresh()
        timer = UnitTimer(run)
        to_pattern(run, first_big + k)
        cells = big_cells(bytes(run.m.ram))
        run.frame(reset=True, left_a=walls)
        f0 = run.frames
        while len(timer.ram) < 120 and run.frames - f0 < 2000:
            run.frame(left_a=walls)
        for i, r in enumerate(timer.ram[:120]):
            cells = big_life(cells, walls)
            if big_cells(r) != cells:
                mism.append(f"{name}: generation {i + 1}")
                break
            if shown(r) != mp.expand(cells):
                mism.append(f"{name}: generation {i + 1} shown wrong")
                break
        if len(timer.ram) < 120:
            mism.append(f"{name}: only {len(timer.ram)} generations")
        big_longest = max(big_longest, timer.longest)
        bfps = (run.frames - f0) / max(len(timer.ram), 1)
    say(f"120 big-cell generations of each pattern equal the reference and show doubled, edges "
        f"{'as walls' if walls else 'wrapping'}", not mism, "; ".join(mism[:4]))
say(f"the longest big-cell unit is {big_longest} cycles; UNIT_TICKS allows {limit}", 0 < big_longest <= limit)
print(f"        big cells: {bfps:.2f} frames a generation, {60 / bfps:.1f} generations a second")

run = fresh()
to_pattern(run, first_big + big_names.index("big blank"))
cx, cy = ram(run, "cursX"), ram(run, "cursY")
run.frame(stick="R")
for _ in range(3):
    run.frame()
run.frame(fire=True)
run.frame()
r = bytes(run.m.ram)
say("in big cells, the stick moves one big cell and fire sets it, on the display too",
    big_cells(r) == {(cy, (cx + 1) % 16)} and shown(r) == mp.expand({(cy, (cx + 1) % 16)}),
    f"{sorted(big_cells(r))}")
for _ in range(40):
    run.frame(stick="R")
for _ in range(40):
    run.frame(stick="D")
say("and the cursor wraps at 16 columns and 9 rows", ram(run, "cursX") < 16 and ram(run, "cursY") < 9)

# 5. controls
run = fresh()
to_pattern(run, names.index("blank"))
start = (ram(run, "cursX"), ram(run, "cursY"))
run.frame(stick="R")
for _ in range(3):
    run.frame()
run.frame(stick="D")
run.frame()
run.frame(fire=True)
run.frame()
x, y = start[0] + 1, start[1] + 1
say("the stick moves the cursor one cell a push, and fire sets that cell",
    unpack(grid(run)) == {(y, x)}, f"cells {sorted(unpack(grid(run)))}")
run.frame(fire=True)
run.frame()
say("fire again clears it", unpack(grid(run)) == set())

run.frame(fire=True)                    # set, then paint four to the right
for _ in range(40):
    run.frame(stick="R", fire=True)
painted = unpack(grid(run))
row = {c for (r, c) in painted if r == y}
say("holding fire while moving paints a line", len(painted) > 5 and painted == {(y, c) for c in row},
    f"{len(painted)} cells")

run = fresh()
to_pattern(run, names.index("blank"))
for _ in range(40):
    run.frame(stick="L")
say("the cursor wraps at the left edge", 0 <= ram(run, "cursX") < 32)
for _ in range(60):
    run.frame(stick="U")
say("and at the top", 0 <= ram(run, "cursY") < ROWS)

run = fresh()
to_pattern(run, names.index("acorn"))
run.frame(reset=True, right_a=True)
for _ in range(30):
    run.frame(right_a=True)
say("right difficulty at A: RESET runs exactly one generation",
    gencount(run) == 1 and ram(run, "state") == 0, f"{gencount(run)} generations")

run = fresh()
to_pattern(run, names.index("acorn"))
run.frame(reset=True)
for _ in range(7):
    run.frame()
mid = ram(run, "rowoff")
run.frame(fire=True)
st = ram(run, "state")
for _ in range(10):
    run.frame()
say("fire pauses, after finishing the generation under way",
    mid != 0xFF and st == 2 and ram(run, "state") == 0 and ram(run, "rowoff") == 0xFF,
    f"rowoff was {mid}, state then {st}, now {ram(run, 'state')}")

# 6. sound: a note from the table after every generation, and silence in edit mode
run = fresh()
to_pattern(run, names.index("r-pentomino"))
heard = []
run.m.on_tia = lambda line, landing, reg, value, pc: heard.append((reg, value))
for _ in range(60):
    run.frame()
quiet = not any(reg == 0x19 and v for reg, v in heard)
heard.clear()
run.frame(reset=True)
for _ in range(120):
    run.frame()
notes = set(rom[(sym["Notes"] & 0xFFF) + k] for k in range(8))
freqs = [v for reg, v in heard if reg == 0x17]
loud = [v for reg, v in heard if reg == 0x19 and v]
say("silent in edit mode, and a note from the table after each generation while running",
    quiet and freqs and set(freqs) <= notes and len(freqs) >= gencount(run) and loud,
    f"{len(freqs)} notes for {gencount(run)} generations, pitches {sorted(set(freqs))}")

print(f"check_life: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
