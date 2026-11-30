#!/usr/bin/env python3
"""The settings' RULE and the 40 by 38 game's other rules, on the headless 6507.

    python3 tools/check_rules.py build/hires.bin build/hires.sym

1. Each rule's terms in src/fastrule.inc, written out again here, give
   the rule's B and S for every cell and every count of neighbours.
2. Every generation the ROM computes by each rule, with the edges
   wrapping and as walls, equals one computed in Python from the rule's
   B and S.
3. The longest engine unit by those rules, against what FRUNIT_TICKS
   allows, and how fast each rule runs.
4. The cells take the rule's colour.
5. The title's logo runs by Life whatever the rule.
6. RULE chosen on the settings screen is the rule the game runs by.
7. Every frame is 262 lines, with no stray write and no work past a timer.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_fast as mf  # noqa: E402
import make_setup as ms  # noqa: E402
from vcs import Run, symbols  # noqa: E402

ROWS, COLS = mf.ROWS, mf.COLS
rom = open(sys.argv[1], "rb").read()
sym = symbols(sys.argv[2])
fails = 0
TITLE, ATTRACT, EDIT = 0, 1, 2
FAST = 2                        # the slice the title's frame is in
NAMES = [w.strip() for w in ms.SLIDERS[ms.RULE][1]]
CODES = ms.SLIDERS[ms.RULE][2]  # "B3/S23" and so on
lines_seen = set()
runs = []


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def parse(code):
    b, s = code.split("/")
    return {int(c) for c in b[1:]}, {int(c) for c in s[1:]}


RULES = [parse(c) for c in CODES]


def addr(name):
    return sym[name] & 0x7F


def ram(run, name):
    return run.m.ram[addr(name)]


def cells_of(m):
    return mf.unpack(m.e7pages[1])


def step(cells, walls, rule):
    born, survive = rule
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
    return {k for k, v in n.items() if v in (survive if k in cells else born)}


def gencount(m):
    g = m.ram[addr("gen"):addr("gen") + 3]
    return int(f"{g[2]:02X}{g[1]:02X}{g[0]:02X}")


class Units:
    """Times every FGenUnit call, and keeps the grid each time the
    generation count moves."""

    def __init__(self, run):
        self.m = run.m
        self.longest = 0
        self.start = None
        self.done = []
        self.seen = gencount(self.m)
        inner = self.m.step

        def timed():
            if self.start is None and self.m.pc == sym["FGenUnit"] and self.m.bank == 3:
                self.start, self.sp = self.m.clk, self.m.sp
            inner()
            if self.start is not None and self.m.sp == (self.sp + 2) & 0xFF:
                self.longest = max(self.longest, self.m.clk - self.start)
                self.start = None
                if gencount(self.m) != self.seen:
                    self.seen = gencount(self.m)
                    self.done.append(cells_of(self.m))
        self.m.step = timed


def frames(run, n, **inputs):
    for _ in range(n):
        lines_seen.add(run.frame(**inputs))


def push(run, **inputs):
    frames(run, 2, **inputs)
    frames(run, 2)


def fresh(rule):
    """A console in the 40 by 38 game on its first pattern, with RULE at
    `rule` as the settings screen would leave it."""
    run = Run(rom, sym)
    runs.append(run)
    frames(run, 3)
    run.m.ram[addr("optR")] = rule
    run.frame(select=True)
    frames(run, 2)
    run.frame(reset=True)
    frames(run, 3)
    return run


def to_pattern(run, k):
    n = 0
    while not (ram(run, "pattern") == k and ram(run, "state") == EDIT):
        frames(run, 1, select=ram(run, "state") == EDIT)
        frames(run, 1)
        n += 1
        assert n < 100, "pattern never loaded"


print(f"check_rules: {sys.argv[1]}")

# 1. the terms, as src/fastrule.inc writes them, for a = the cell, s = bit 0
# of its nine-cell total, gK = "k is K or more"
TERMS = {
    "MAZE": lambda a, s, g1, g2, g3, g4: (g1 & (a | s)) ^ (g2 & s & ~a) ^ (g3 & a & s) ^ (g4 & a & ~s),
    "CITIES": lambda a, s, g1, g2, g3, g4: ((g1 ^ g3) & a & s) ^ (g2 & ~(a & s)) ^ (g4 & (a ^ s)),
    "CORAL": lambda a, s, g1, g2, g3, g4: (g1 & s & ~a) ^ (g2 & s) ^ (g3 & a & ~s),
    "NIGHT": lambda a, s, g1, g2, g3, g4: (g1 & s & ~a) ^ (g2 & (a | s)) ^ (g3 & ~(a & s)) ^ (g4 & (a ^ s)),
    "SEEDS": lambda a, s, g1, g2, g3, g4: (g1 ^ g2) & ~a & ~s,
}
bad = []
for name, (born, survive) in zip(NAMES[1:], RULES[1:]):
    for a in (0, 1):
        for n in range(9):
            t = n + a
            s, k = t & 1, t >> 1
            g = [-(k >= j) for j in (1, 2, 3, 4)]
            got = TERMS[name](-a, -s, *g) & 1
            if got != (n in (survive if a else born)):
                bad.append(f"{name} {'live' if a else 'dead'} with {n}")
say(f"each rule's terms give its B and S for all 18 cases: {', '.join(NAMES[1:])}", not bad, "; ".join(bad[:4]))
say("no rule gives birth with no neighbours or one, which the engine cannot",
    all(not (born & {0, 1}) and 0 not in survive for born, survive in RULES))

# 2 and 3. generations
names = [n for n, _ in mf.PATTERNS]
TRY = ["acorn", "r-pentomino", "glider gun", mf.SOUP]
limit = (sym["FRUNIT_TICKS"] - 1) * 64
for r in range(1, len(RULES)):
    longest, fpg, mism = 0, [], []
    for walls in (False, True):
        for name in TRY:
            run = fresh(r)
            to_pattern(run, names.index(name))
            cells = cells_of(run.m)
            units = Units(run)
            run.frame(reset=True, left_a=walls)
            f0 = run.frames
            want_n = 25
            while len(units.done) < want_n and run.frames - f0 < 2000:
                frames(run, 1, left_a=walls)
            for i, got in enumerate(units.done[:want_n]):
                cells = step(cells, walls, RULES[r])
                if got != cells:
                    mism.append(f"{name} {'walls' if walls else 'wrap'}: generation {i + 1}")
                    break
            if len(units.done) < want_n:
                mism.append(f"{name}: only {len(units.done)} generations")
            longest = max(longest, units.longest)
            fpg.append((run.frames - f0) / max(1, len(units.done)))
    f = sum(fpg) / len(fpg)
    say(f"{NAMES[r]} ({CODES[r]}): 25 generations of 4 patterns, both edges, equal the reference; "
        f"{60 / f:.1f} generations a second; longest unit {longest} of {limit}",
        not mism and 0 < longest <= limit, "; ".join(mism[:3]))

# 4. colour
cols = []
for r in range(len(RULES)):
    run = fresh(r)
    frames(run, 2)
    cols.append(ram(run, "pfCol"))
table = [rom[(sym["FRuleCol"] & 0x7FF) + 0x1000 + r] for r in range(len(RULES))]
say("the cells take each rule's own colour, Life's as before",
    cols == table and cols[0] == sym["FCELL_COL"] and len(set(cols)) == len(cols), f"{[hex(c) for c in cols]}")

# 5. the logo
run = Run(rom, sym)
runs.append(run)
frames(run, 3)
run.m.ram[addr("optR")] = NAMES.index("SEEDS")
units = Units(run)
n = 0
while ram(run, "state") == TITLE and n < 1200:
    frames(run, 1)
    n += 1
frames(run, 400)
cells = mf.cells("logo")
ok = len(units.done) > 20
for got in units.done[:30]:
    cells = step(cells, False, RULES[0])
    ok = ok and got == cells
say("with RULE at SEEDS the title's logo still comes alive by Life", ok, f"{len(units.done)} generations")

# 6. through the settings screen
run = Run(rom, sym)
runs.append(run)
frames(run, 3)
for _ in range(mf.GAMES.index("SETUP")):
    push(run, stick="D")
push(run, fire=True)
frames(run, 2)
for _ in range(ms.RULE):
    push(run, stick="D")
maze = NAMES.index("MAZE")
for _ in range(maze):
    push(run, stick="R")
push(run, fire=True)                        # on to DONE
push(run, fire=True)                        # and back to the title
frames(run, 3)
for _ in range((mf.GAMES.index("40X38") - mf.GAMES.index("SETUP")) % mf.LINES):
    push(run, stick="D")
push(run, fire=True)
frames(run, 3)
to_pattern(run, names.index("r-pentomino"))
cells = cells_of(run.m)
units = Units(run)
run.frame(reset=True)
while len(units.done) < 10:
    frames(run, 1)
want = cells
for _ in range(10):
    want = step(want, False, RULES[maze])
say("MAZE chosen on the settings screen: the 40 by 38 game runs by Maze",
    ram(run, "optR") == maze and units.done[9] == want, f"optR {ram(run, 'optR')}")

# 7. the frames
say(f"every frame of all this was 262 lines: {sorted(lines_seen)}", lines_seen == {262})
say("no read of a write port, no stray write, no work past a timer",
    not any(r.m.bad_reads or r.m.bad_writes or r.m.timer_overruns for r in runs))

print(f"check_rules: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
