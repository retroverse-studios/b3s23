#!/usr/bin/env python3
"""B3/S23 in high resolution: the engine against Python, on the headless 6507.

    python3 tools/check_life.py build/hires.bin build/hires.sym

1. The ROM starts on the glider gun.
2. Every generation the ROM computes equals one computed in Python, on
   96 by 80 cells, with the edges wrapping and as walls: the gun, an
   R-pentomino, gliders crossing every edge, and random fields.
3. The longest engine unit, against what UNIT_TICKS allows.
4. How fast it runs, which depends on how much is alive.
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_tables as mt  # noqa: E402
from vcs import Run, symbols  # noqa: E402

ROWS, COLS = mt.ROWS, mt.COLS
rom = open(sys.argv[1], "rb").read()
sym = symbols(sys.argv[2])
fails = 0


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def addr(name):
    return sym[name] & 0x7F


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


def gencount(m):
    g = m.ram[addr("gen"):addr("gen") + 3]
    return int(f"{g[2]:02X}{g[1]:02X}{g[0]:02X}")


class Units:
    def __init__(self, run):
        self.m = run.m
        self.longest = 0
        self.start = None
        self.done = []
        self.seen = gencount(self.m)
        step = self.m.step

        def timed():
            if self.start is None and self.m.pc == sym["EngineUnit"]:
                self.start, self.sp = self.m.clk, self.m.sp
            step()
            if self.start is not None and self.m.sp == (self.sp + 2) & 0xFF:
                self.longest = max(self.longest, self.m.clk - self.start)
                self.start = None
                if gencount(self.m) != self.seen:
                    self.seen = gencount(self.m)
                    self.done.append(mt.unpack(self.m.e7ram))
        self.m.step = timed


def start_with(cells):
    """A console that has just begun a generation on these cells."""
    run = Run(rom, sym)
    m = run.m
    while m.ram[addr("step")] != 0 or gencount(m) == 0:      # let a generation finish
        run.frame()
    m.e7ram[:] = mt.pack(cells)
    for k in range(3):
        m.ram[addr("gen") + k] = 0
    return run


def soak(name, cells, gens, walls):
    run = start_with(cells)
    units = Units(run)
    f0 = run.frames
    while len(units.done) < gens and run.frames - f0 < 40 * gens + 200:
        run.frame(left_a=walls)
    bad = None
    for i, got in enumerate(units.done[:gens]):
        cells = life(cells, walls)
        if got != cells:
            bad = f"{name}: generation {i + 1} ({len(got ^ cells)} cells differ)"
            break
    if bad is None and len(units.done) < gens:
        bad = f"{name}: only {len(units.done)} generations"
    return bad, units.longest, (run.frames - f0) / max(1, len(units.done))


print(f"check_life: {sys.argv[1]}")
run = Run(rom, sym)
run.frame()
say("the ROM starts on the glider gun", mt.unpack(run.m.e7ram) == mt.START or gencount(run.m) > 0,
    f"{len(mt.unpack(run.m.e7ram))} cells")

GLIDER = {(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)}
q = random.Random(1970)
tests = [("glider gun", mt.START, 70), ("r-pentomino", {(39, 48), (39, 49), (40, 47), (40, 48), (41, 48)}, 60)]
for dr, dc, tag in ((1, 1, "SE"), (1, -1, "SW"), (-1, 1, "NE"), (-1, -1, "NW")):
    g = {((r * dr + 76) % ROWS, (c * dc + 92) % COLS) for (r, c) in GLIDER}
    tests.append((f"glider {tag} over the corner", g, 40))
edge = {(r, c) for r in (0, 1, 78, 79) for c in range(0, 96, 3)} | {(r, c) for c in (0, 1, 94, 95) for r in range(0, 80, 3)}
tests.append(("cells along every edge", edge, 12))
for i, d in enumerate((0.08, 0.3, 0.5)):
    tests.append((f"soup at {d}", {(r, c) for r in range(ROWS) for c in range(COLS) if q.random() < d}, 10))

longest = 0
speed = {}
for walls in (False, True):
    bad = []
    n = 0
    for name, cells, gens in tests:
        b, lng, fpg = soak(name, cells, gens, walls)
        if b:
            bad.append(b)
        longest = max(longest, lng)
        n += gens
        speed[name] = fpg
    say(f"{n} generations equal the reference, edges {'as walls' if walls else 'wrapping'}", not bad,
        "; ".join(bad[:4]))
limit = (sym["UNIT_TICKS"] - 1) * 64
say(f"the longest engine unit is {longest} cycles; UNIT_TICKS allows {limit}", 0 < longest <= limit)
for name in ("glider gun", "r-pentomino", "glider SE over the corner", "soup at 0.08", "soup at 0.5"):
    print(f"        {name}: {speed[name]:.1f} frames a generation, {60 / speed[name]:.1f} generations a second")

print(f"check_life: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
