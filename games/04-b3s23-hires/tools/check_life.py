#!/usr/bin/env python3
"""B3/S23 on 96 by 80: the game on the headless 6507, against Python.
The title and the 40 by 38 game have tools/check_fast.py.

    python3 tools/check_life.py build/hires.bin build/hires.sym

1. The patterns are what their names say, in Python alone.
2. Started from the title, the game begins on the glider gun, running,
   with its name and the count on the status line.
3. Every generation the ROM computes equals one computed in Python, on
   96 by 80 cells, with the edges wrapping and as walls: the gun, an
   R-pentomino, gliders crossing every edge, and random fields.
4. Every unit of the engine's work ends with timer ticks to spare.
5. How fast it runs, which depends on how much is alive.
6. The controls: pause, the cursor, flipping and painting cells, running
   again, one generation at a time, and every pattern SELECT brings in.
7. The sound.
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
AUDF0, AUDV0, AUDV1 = 0x17, 0x19, 0x1A
rom = open(sys.argv[1], "rb").read()
sym = symbols(sys.argv[2])
fails = 0


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def addr(name):
    return sym[name] & 0x7F


def life(cells, walls=False, rows=ROWS, cols=COLS):
    """One generation. rows = None: on an endless grid."""
    n = {}
    for (r, c) in cells:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    rr, cc = r + dr, c + dc
                    if rows is None:
                        pass
                    elif walls:
                        if not (0 <= rr < rows and 0 <= cc < cols):
                            continue
                    else:
                        rr, cc = rr % rows, cc % cols
                    n[(rr, cc)] = n.get((rr, cc), 0) + 1
    return {k for k, v in n.items() if v == 3 or (v == 2 and k in cells)}


def after(cells, gens):
    for _ in range(gens):
        cells = life(cells, rows=None)
    return cells


def moved(cells, dr, dc):
    return {(r + dr, c + dc) for (r, c) in cells}


class Game:
    """A console, with names for what the checks read."""

    def __init__(self):
        self.run = Run(rom, sym)
        self.m = self.run.m
        self.frames(3)                  # the title, with 96X80 on its menu
        self.frames(2, reset=True)
        self.frames(1)
        assert self.v("slice") == 0, "RESET on the title did not start the 96 by 80 game"

    def v(self, name):
        return self.m.ram[addr(name)]

    def gen(self):
        g = self.m.ram[addr("gen"):addr("gen") + 3]
        return int(f"{g[2]:02X}{g[1]:02X}{g[0]:02X}")

    def cells(self):
        return mt.unpack(self.m.e7ram)

    def text(self):
        return mt.read_text(self.m.e7pages[0][sym["TXT"]:sym["TXT"] + 60])

    def frames(self, n, **inputs):
        for _ in range(n):
            self.run.frame(**inputs)

    def tap(self, **inputs):
        """Hold for 2 frames, then let go for 2."""
        self.frames(2, **inputs)
        self.frames(2)

    def until(self, test, limit=600, **inputs):
        n = 0
        while not test() and n < limit:
            self.run.frame(**inputs)
            n += 1
        return n

    def loaded(self):
        return self.until(lambda: self.v("job") == 0)

    def paused(self):
        """Pause, and wait for the generation to end."""
        self.tap(reset=True)
        return self.until(lambda: self.v("mode") == 0)


class Units:
    """Times every unit of the engine's work, and keeps the grid as each
    generation ends."""

    def __init__(self, game):
        self.g = game
        m = self.m = game.m
        self.least = None           # the fewest ticks on the timer as a unit ended
        self.late = 0               # units that ran past the timer
        self.count = 0
        self.start = None
        self.done = []
        self.seen = game.gen()
        step = m.step

        def timed():
            if self.start is None and m.pc == sym["EngineUnit"]:
                self.start, self.sp = m.clk, m.sp
            step()
            if self.start is not None and m.sp == (self.sp + 2) & 0xFF:
                self.start = None
                self.count += 1
                value, expired = m._timer(m.clk)
                self.late += expired
                if not expired:
                    self.least = value if self.least is None else min(self.least, value)
                if game.gen() != self.seen:
                    self.seen = game.gen()
                    self.done.append(game.cells())
        m.step = timed


def start_with(cells):
    """A console about to begin a generation on these cells."""
    g = Game()
    g.loaded()
    g.until(lambda: g.gen() > 0 and g.v("step") == 0)
    g.m.e7ram[:] = mt.pack(cells)
    for k in range(3):
        g.m.ram[addr("gen") + k] = 0
    return g


def soak(name, cells, gens, walls):
    g = start_with(cells)
    units = Units(g)
    f0 = g.run.frames
    while len(units.done) < gens and g.run.frames - f0 < 80 * gens + 200:
        g.run.frame(left_a=walls)
    bad = None
    for i, got in enumerate(units.done[:gens]):
        cells = life(cells, walls)
        if got != cells:
            bad = f"{name}: generation {i + 1} ({len(got ^ cells)} cells differ)"
            break
    if bad is None and len(units.done) < gens:
        bad = f"{name}: only {len(units.done)} generations"
    return bad, units, (g.run.frames - f0) / max(1, len(units.done))


print(f"check_life: {sys.argv[1]}")

# ---- 1. the patterns, in Python alone --------------------------------
pats = dict(mt.PATTERNS)
ships = [("glider", mt.GLIDER, (1, 1)), ("lightweight", mt.LWSS, (0, 2)),
         ("middleweight", mt.MWSS, (0, 2)), ("heavyweight", mt.HWSS, (0, 2))]
bad = [n for n, pic, (dr, dc) in ships if after(mt.draw((0, 0, pic)), 4) != moved(mt.draw((0, 0, pic)), dr, dc)]
say("the four spaceships are themselves again after 4 generations, one cell on for the glider and two for the others",
    not bad, ", ".join(bad))
osc = pats["OSCILLATORS"]
say("the oscillators repeat after 30 generations and not after 15 or 6",
    after(osc, 30) == osc and after(osc, 15) != osc and after(osc, 6) != osc)
say("diehard has cells at generation 129 and none at 130",
    len(after(pats["DIEHARD"], 129)) > 0 and not after(pats["DIEHARD"], 130))
grow = [len(after(pats["INFINITE ROW"], n)) for n in (0, 300, 1000)]
say(f"the infinite row grows on an endless grid: {grow[0]} cells, {grow[1]} after 300 generations, {grow[2]} after 1,000",
    grow[0] < grow[1] < grow[2])
gun = [len(after(mt.START, n)) for n in (0, 30, 60, 90)]
say(f"the gun makes a glider every 30 generations: {gun} cells", gun == [36, 41, 46, 51])
say("the acorn settles to 633 cells by generation 5,206", len(after(pats["ACORN"], 5206)) == 633)
say("the R-pentomino settles to 116 cells by generation 1,103", len(after(pats["R-PENTOMINO"], 1103)) == 116)

# ---- 2. power-on -------------------------------------------------------
g = Game()
n = g.loaded()
say(f"started from the title, the game loads the glider gun in {n} frames and runs it", g.cells() == mt.START and g.v("run") == 1
    and g.v("mode") == 1, f"{len(g.cells())} cells")
g.frames(1)
say("the status line says GLIDER GUN and 0", g.text() == "GLIDER GUN".ljust(23) + "0", repr(g.text()))
g.until(lambda: g.gen() == 12)
g.frames(1)
say("and then counts", g.text() == "GLIDER GUN".ljust(22) + "12", repr(g.text()))

# ---- 3 to 5. the engine ------------------------------------------------
GLIDER = {(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)}
q = random.Random(1970)
tests = [("glider gun", mt.START, 70), ("r-pentomino", {(39, 48), (39, 49), (40, 47), (40, 48), (41, 48)}, 60)]
for dr, dc, tag in ((1, 1, "SE"), (1, -1, "SW"), (-1, 1, "NE"), (-1, -1, "NW")):
    cells = {((r * dr + 76) % ROWS, (c * dc + 92) % COLS) for (r, c) in GLIDER}
    tests.append((f"glider {tag} over the corner", cells, 40))
edge = {(r, c) for r in (0, 1, 78, 79) for c in range(0, 96, 3)} | {(r, c) for c in (0, 1, 94, 95) for r in range(0, 80, 3)}
tests.append(("cells along every edge", edge, 12))
for i, d in enumerate((0.08, 0.3, 0.5)):
    tests.append((f"soup at {d}", {(r, c) for r in range(ROWS) for c in range(COLS) if q.random() < d}, 10))

least, late, count = None, 0, 0
speed = {}
for walls in (False, True):
    bad = []
    n = 0
    for name, cells, gens in tests:
        b, units, fpg = soak(name, cells, gens, walls)
        if b:
            bad.append(b)
        if units.least is not None:
            least = units.least if least is None else min(least, units.least)
        late += units.late
        count += units.count
        n += gens
        speed[name] = fpg
    say(f"{n} generations equal the reference, edges {'as walls' if walls else 'wrapping'}", not bad,
        "; ".join(bad[:4]))
say(f"all {count:,} units of the engine's work end with the timer at {least} or more", late == 0 and least >= 1,
    f"{late} ran past it")
for name in ("glider SE over the corner", "r-pentomino", "glider gun", "soup at 0.08", "soup at 0.5"):
    print(f"        {name}: {speed[name]:.1f} frames a generation, {60 / speed[name]:.1f} generations a second")

# ---- 6. the controls ---------------------------------------------------
g = Game()
g.loaded()
g.until(lambda: g.gen() == 3)
g.frames(2)
want = mt.START
for _ in range(4):
    want = life(want)
n = g.paused()
say(f"RESET pauses when the generation is done, here {n} frames later, at generation 4",
    g.gen() == 4 and g.cells() == want and g.v("run") == 0, f"generation {g.gen()}")
g.frames(40)
say("and it stays paused", g.gen() == 4 and g.cells() == want)

cx, cy = g.v("cx"), g.v("cy")
say("the cursor starts in the middle", (cx, cy) == (48, 40), f"{cx}, {cy}")
shown = set()
for _ in range(40):
    g.frames(1)
    shown.add(g.v("cur"))
say("and blinks on its row", shown == {0xFF, ROWS - 1 - cy}, f"{sorted(shown)}")
g.frames(1, stick="R")
say("a push moves it one cell", (g.v("cx"), g.v("cy")) == (cx + 1, cy))
g.frames(sym["DELAY"] - 1, stick="R")
say("held, it waits", g.v("cx") == cx + 1, f"{g.v('cx')}")
g.frames(1 + 10 * sym["REPEAT"], stick="R")
say("and then repeats", g.v("cx") == cx + 12, f"{g.v('cx')}")
g.frames(3)
for stick, name, want_xy in (("L", "left", (cx + 11, cy)), ("U", "up", (cx + 11, cy - 1)),
                             ("D", "down", (cx + 11, cy)), ("DR", "down and right", (cx + 12, cy + 1))):
    g.frames(1, stick=stick)
    g.frames(2)
    say(f"it moves {name}", (g.v("cx"), g.v("cy")) == want_xy, f"{g.v('cx')}, {g.v('cy')}")
g.m.ram[addr("cx")], g.m.ram[addr("cy")] = 95, 79
g.frames(1, stick="DR")
g.frames(2)
say("and wraps from the last cell to the first", (g.v("cx"), g.v("cy")) == (0, 0))
g.frames(1, stick="UL")
g.frames(2)
say("and back", (g.v("cx"), g.v("cy")) == (95, 79))

before = g.cells()
g.frames(3, fire=True)
say("fire sets the cell under the cursor", g.cells() == before | {(79, 95)})
say("with a sound", g.m.tia[AUDV1] > 0)
g.frames(3)
g.frames(3, fire=True)
say("and fire again clears it", g.cells() == before)
g.frames(3)
g.m.ram[addr("cx")], g.m.ram[addr("cy")] = 10, 60
g.frames(2, fire=True)
g.frames(sym["DELAY"] + 4 * sym["REPEAT"], fire=True, stick="R")
say("fire held while moving paints", g.cells() == before | {(60, c) for c in range(10, 16)},
    f"{sorted(g.cells() - before)}")
g.frames(3)

# fire held still runs. A new console for it: the cells are left as they were.
h = Game()
h.loaded()
h.paused()
still = h.cells()
hold = sym["HOLD"]
h.frames(hold - 5, fire=True)
flipped = h.cells() ^ still
early = h.v("mode")
h.frames(10, fire=True)
say(f"fire held still for {hold} frames runs the game, and puts back the cell the press flipped",
    len(flipped) == 1 and early == 0 and h.v("mode") == 1 and h.v("run") == 1,
    f"{len(flipped)} cell flipped, mode {early} then {h.v('mode')}")
h.frames(40, fire=True)
say("held on, it goes on running", h.v("mode") == 1 and h.v("run") == 1)
h.frames(3)
h.frames(3, fire=True)                      # a new press: pause
h.until(lambda: h.v("mode") == 0, fire=True)
at = h.gen()
h.frames(hold + 30, fire=True)              # still held from the pause
say("fire still held from the press that paused does not run it again", h.v("mode") == 0 and h.gen() == at)
h.frames(3)
h.frames(hold + 30, fire=True, stick="R")
say("and fire held with the stick pushed draws, and does not run", h.v("mode") == 0 and h.gen() == at)
h.frames(3)

painted = g.cells()
g.tap(reset=True)
say("RESET runs it again, and the cursor goes", g.v("run") == 1 and g.v("mode") == 1 and g.v("cur") == 0xFF)
g.until(lambda: g.gen() == 5)
say("from the cells as painted", g.cells() == life(painted))
g.paused()
at = g.gen()
cells = g.cells()
g.tap(reset=True, right_a=True)
g.until(lambda: g.v("mode") == 0, right_a=True)
say("with the right difficulty switch at A, RESET runs one generation", g.gen() == at + 1 and g.cells() == life(cells),
    f"generation {g.gen()}, was {at}")
g.frames(30, right_a=True)
say("and stops", g.gen() == at + 1)
g.tap(reset=True)
g.until(lambda: g.gen() == at + 3)
g.frames(2, fire=True)
g.until(lambda: g.v("mode") == 0)
want = cells
for _ in range(g.gen() - at):
    want = life(want)
say("fire pauses too, without changing a cell", g.v("run") == 0 and g.cells() == want and g.gen() in (at + 3, at + 4),
    f"generation {g.gen()}")
g.frames(4)

bad = []
names = []
for i in range(1, len(mt.PATTERNS)):
    name, cells = mt.PATTERNS[i]
    g.tap(select=True)
    frames = 4 + g.loaded()
    if cells == mt.SOUP:
        cells = mt.soup((g.v("jx") - 20 * len(mt.SOUP_ARRAYS) * len(mt.SOUP_QUARTERS)) & 255)
        soup_cells = len(cells)
    names.append(f"{name.lower()} {frames}")
    g.frames(1)
    if (g.cells() != cells or g.v("pat") != i or g.gen() != 0 or g.v("run") or g.v("mode")
            or g.text() != name.ljust(23) + "0"):
        bad.append(f"{name}: {len(g.cells())} cells, want {len(cells)}; text {g.text()!r}")
say(f"SELECT brings in each of the {len(mt.PATTERNS) - 1} patterns after the first as drawn, named, paused, at generation 0", not bad,
    "; ".join(bad[:3]))
print(f"        frames to load: {', '.join(names)}")
say(f"the soup is {soup_cells} cells in the middle 64 by 40, about half of them",
    0.42 * 2560 < soup_cells < 0.58 * 2560)
g.tap(select=True)
say("SELECT after the last pattern leaves for the title", g.v("slice") == 2, f"slice {g.v('slice')}")
g = Game()
g.loaded()
g.tap(select=True, reset=True)
g.loaded()
say("SELECT wins over RESET pressed with it", g.v("pat") == 1 and g.v("mode") == 0, f"pattern {g.v('pat')}")

# ---- 7. the sound --------------------------------------------------------
g = Game()
g.loaded()
vols, notes = set(), set()
for _ in range(300):
    g.frames(1)
    vols.add(g.m.tia[AUDV0])
    notes.add(g.m.tia[AUDF0])
NOTES = {23, 19, 17, 15, 11, 9, 8, 7}       # the eight notes every game plays
say(f"a note for each generation, fading by 2 a frame: volumes {sorted(vols)}", vols == {0, 2, 4, 6, 8, 10})
say(f"one of the eight notes the other games play, by how many rows had work: AUDF0 {sorted(notes)}",
    len(notes) >= 2 and notes <= NOTES)
def status_colour(game):
    """The first colour a frame gives player 0: the status line's. The grid's comes later."""
    seen = []
    game.m.on_tia = lambda line, landing, reg, value, pc: seen.append(value) if reg == 0x06 else None
    game.frames(1)
    game.m.on_tia = None
    return seen[0]


g.paused()
g.frames(2)
paused = status_colour(g)
cursor = g.m.tia[0x08]                      # COLUPF: the cursor and the walls
g.tap(reset=True)
g.frames(3)
running = status_colour(g)
say("the status line takes the cursor's colour while the game is paused, and its own when it runs",
    paused == cursor and running != cursor, f"${paused:02X} paused, ${running:02X} running, cursor ${cursor:02X}")

print(f"check_life: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
