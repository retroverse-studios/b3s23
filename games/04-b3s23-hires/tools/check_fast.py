#!/usr/bin/env python3
"""The title and the 40 by 38 game, on the headless 6507.

    python3 tools/check_fast.py build/hires.bin build/hires.sym

1. Power-on shows the logo and the menu, with its first line chosen. The
   stick moves the choice up and down, and SELECT moves it down. Fire or
   RESET starts the chosen game. Each piece of work between the menu's
   lines ends well inside a scanline. The last line is a setting, the
   number of generations a game runs, changed with left and right.
2. Every pattern loads as tools/make_fast.py draws it.
3. Every generation the ROM computes, with the edges wrapping and as
   walls, equals one computed in Python.
4. The longest engine unit, against what FUNIT_TICKS allows.
5. The controls, in the rows of both of the kernel's loops.
6. The title: SELECT past the last pattern returns to it, and left alone
   the logo comes alive, runs by the rule, and comes back.
7. The way to the 96 by 80 game and back: every frame whole, and a
   button held across the change is not a press.
8. The sound.
9. The setting: the 40 by 38 game and the 96 by 80 game both pause at
   the number of generations it gives, and it is still there afterwards.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_fast as mf  # noqa: E402
from vcs import Run, symbols  # noqa: E402

ROWS, COLS, W = mf.ROWS, mf.COLS, mf.W
rom = open(sys.argv[1], "rb").read()
sym = symbols(sys.argv[2])
fails = 0
TITLE, ATTRACT, EDIT, RUN = 0, 1, 2, 3
HIRES, FAST = 0, 2              # the slice each program's frame is in
NOTES = {23, 19, 17, 15, 11, 9, 8, 7}


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def addr(name):
    return sym[name] & 0x7F


def cells_of(m):
    return mf.unpack(m.e7pages[1])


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
    g = m.ram[addr("gen"):addr("gen") + 3]
    return int(f"{g[2]:02X}{g[1]:02X}{g[0]:02X}")


class Units:
    """Times every FGenUnit call, and keeps the grid as it stands each time
    the generation count moves."""

    def __init__(self, run):
        self.m = run.m
        self.longest = 0
        self.start = None
        self.done = []
        self.seen = gencount(self.m)
        step = self.m.step

        def timed():
            if self.start is None and self.m.pc == sym["FGenUnit"] and self.m.bank == 3:
                self.start, self.sp = self.m.clk, self.m.sp
            step()
            if self.start is not None and self.m.sp == (self.sp + 2) & 0xFF:
                self.longest = max(self.longest, self.m.clk - self.start)
                self.start = None
                if gencount(self.m) != self.seen:
                    self.seen = gencount(self.m)
                    self.done.append(cells_of(self.m))
        self.m.step = timed


def frames(run, n, **inputs):
    return [run.frame(**inputs) for _ in range(n)]


def fresh(start=True):
    """A console on the title, or in the 40 by 38 game on its first pattern."""
    run = Run(rom, sym)
    frames(run, 3)
    if start:
        run.frame(select=True)
        frames(run, 2)
        run.frame(reset=True)
        frames(run, 3)
    return run


def to_pattern(run, k):
    n = 0
    while not (ram(run, "pattern") == k and ram(run, "state") == EDIT):
        run.frame(select=ram(run, "state") == EDIT)
        run.frame()
        n += 1
        assert n < 100, "pattern never loaded"


print(f"check_fast: {sys.argv[1]}")
names = [n for n, _ in mf.PATTERNS]

# 1. power-on and the menu
run = fresh(start=False)
say("power-on shows the logo and waits, with the first game on the menu",
    ram(run, "slice") == FAST and ram(run, "state") == TITLE and ram(run, "game") == 0
    and cells_of(run.m) == mf.cells("logo"),
    f"slice {ram(run, 'slice')}, state {ram(run, 'state')}, {len(cells_of(run.m))} cells")
seen = []
for _ in range(mf.LINES + 1):               # round once, and on to the second line
    run.frame(select=True)
    frames(run, 2)
    seen.append(ram(run, "game"))
want = [(k + 1) % mf.LINES for k in range(mf.LINES + 1)]
say(f"SELECT steps down through the menu's {mf.LINES} lines and round again", seen == want, f"{seen}")

menu = fresh(start=False)
seen = []
last = mf.LINES - 1
for stick in ["D"] * last + ["D", "U", "U"]:
    frames(menu, 8, stick=stick)            # held for 8 frames: one move
    frames(menu, 2)
    seen.append(ram(menu, "game"))
want = list(range(1, last + 1)) + [0, last, last - 1]
say("the stick moves the choice down and up, round at both ends, one line a push however long it is held",
    seen == want, f"{seen}, want {want}")


def menu_cycles(run):
    """The cycle of its scanline at which each wait before a menu line begins."""
    m, step, out = run.m, run.m.step, []

    def timed():
        if m.pc == sym["FMenuSync"] and m.bank == FAST:
            out.append(m.clk % 76)
        step()
    m.step = timed
    run.frame()
    m.step = step
    return out


def push(run, stick):
    frames(run, 2, stick=stick)
    frames(run, 2)


ends = []
for _ in range(mf.LINES):
    ends += menu_cycles(menu)
    push(menu, "D")
say(f"the work before each line of the menu ends between cycles {min(ends)} and {max(ends)} of a scanline, "
    "whichever line is chosen: well inside it",
    len(ends) == mf.LINES ** 2 and 8 <= min(ends) and max(ends) <= 60)

menu = fresh(start=False)
before = ram(menu, "opt")
push(menu, "R")
push(menu, "L")
say("the setting starts at no limit, and left and right do nothing on a game's line",
    before == 0 and ram(menu, "opt") == 0 and ram(menu, "game") == 0)
push(menu, "U")                             # round to the last line, the setting
seen = []
for stick in ["R"] * len(mf.LIMITS) + ["L", "L"]:
    push(menu, stick)
    seen.append(ram(menu, "opt"))
n = len(mf.LIMITS)
want = [(k + 1) % n for k in range(n)] + [n - 1, n - 2]
say(f"on the setting's line, right and left step through its {n} values and round", seen == want, f"{seen}")
ends = []
for _ in mf.LIMITS:
    ends += menu_cycles(menu)
    push(menu, "R")
say(f"and the menu's work still ends inside its scanlines for every value: cycles {min(ends)} to {max(ends)}",
    8 <= min(ends) and max(ends) <= 60)
at = ram(menu, "opt")
menu.frame(fire=True)
frames(menu, 3)
say("fire on the setting's line steps it on and starts nothing",
    ram(menu, "opt") == (at + 1) % n and ram(menu, "slice") == FAST and ram(menu, "state") == TITLE)
menu = fresh(start=False)
frames(menu, 2, stick="D")
frames(menu, 2)
menu.frame(fire=True)
frames(menu, 3)
say("fire starts the chosen game too", ram(menu, "state") == EDIT and cells_of(menu.m) == mf.cells("acorn"))
run.frame(reset=True)
frames(run, 3)
say("with 40X38 on the menu, RESET starts that game on the acorn, in edit mode",
    ram(run, "state") == EDIT and cells_of(run.m) == mf.cells("acorn"), f"state {ram(run, 'state')}")

# 2. patterns
bad = []
for k, name in enumerate(names):
    if k == 0:
        continue
    to_pattern(run, k)
    got = cells_of(run.m)
    if name == mf.SOUP:
        if not 550 < len(got) < 970:
            bad.append(f"soup has {len(got)} cells")
    elif got != mf.cells(name):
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
limit = (sym["FUNIT_TICKS"] - 1) * 64
say(f"the longest engine unit is {longest} cycles; FUNIT_TICKS allows {limit}", 0 < longest <= limit)
f = sum(fpg) / len(fpg)
print(f"        {total} generations checked. {f:.2f} frames a generation, {60 / f:.1f} generations a second")

# 5. controls
run = fresh()
to_pattern(run, names.index("blank"))
x, y = ram(run, "cursX"), ram(run, "cursY")
run.frame(stick="R")
frames(run, 3)
run.frame(fire=True)
run.frame()
say("the stick moves the cursor a cell, and fire sets it, in the kernel's first loop of rows",
    cells_of(run.m) == {(y, x + 1)} and y < mf.TOPROWS, f"{sorted(cells_of(run.m))}")
run.frame(fire=True)
run.frame()
say("fire again clears it", cells_of(run.m) == set())
for _ in range(120):
    run.frame(stick="D")
    if ram(run, "cursY") == 30:
        break
frames(run, 3)
run.frame(fire=True)
run.frame()
say("and in its second loop", cells_of(run.m) == {(30, x + 1)}, f"{sorted(cells_of(run.m))}")
run.frame(stick="D")                    # to an empty row, then paint along it
frames(run, 3)
frames(run, 60, stick="R", fire=True)
painted = cells_of(run.m) - {(30, x + 1)}
say("holding fire while moving paints a line", len(painted) > 8 and {r for r, _ in painted} == {31},
    f"{len(painted)} cells")
frames(run, 200, stick="R")
frames(run, 200, stick="U")
say("the cursor wraps at 40 columns and 38 rows", ram(run, "cursX") < COLS and ram(run, "cursY") < ROWS)

run = fresh()
before = cells_of(run.m)
hold = sym["FHOLD"]
frames(run, hold - 5, fire=True)
flipped = cells_of(run.m) ^ before
early = ram(run, "state")
frames(run, 10, fire=True)
say(f"fire held still for {hold} frames runs the game, and puts back the cell the press flipped",
    len(flipped) == 1 and early == EDIT and ram(run, "state") == RUN,
    f"{len(flipped)} cell flipped, state {early} then {ram(run, 'state')}")
frames(run, 3)
run.frame(fire=True)                        # a new press: pause
n = 0
while ram(run, "state") != EDIT and n < 60:
    run.frame(fire=True)
    n += 1
at = gencount(run.m)
frames(run, hold + 30, fire=True)           # still held from the pause
say("fire still held from the press that paused does not run it again",
    ram(run, "state") == EDIT and gencount(run.m) == at, f"state {ram(run, 'state')}")
frames(run, 3)
frames(run, hold + 30, fire=True, stick="R")
say("and fire held with the stick pushed paints, and does not run", ram(run, "state") == EDIT)

run = fresh()
run.frame(reset=True, right_a=True)
frames(run, 60, right_a=True)
say("right difficulty at A: RESET runs exactly one generation",
    gencount(run.m) == 1 and ram(run, "state") == EDIT, f"{gencount(run.m)} generations")
run = fresh()
run.frame(reset=True)
frames(run, 4)
mid = ram(run, "row")
run.frame(fire=True)
frames(run, 20)
say("fire pauses, after finishing the generation under way",
    mid != 0xFF and ram(run, "state") == EDIT and ram(run, "row") == 0xFF and gencount(run.m) >= 1,
    f"row was {mid}, state now {ram(run, 'state')}")

# 6. the title
run = fresh()
to_pattern(run, len(names) - 1)
run.frame(select=True)
frames(run, 4)
say("SELECT past the last pattern returns to the title, with 40X38 still on the menu",
    ram(run, "state") == TITLE and ram(run, "game") == 1 and cells_of(run.m) == mf.cells("logo"))
units = Units(run)
n = 0
while ram(run, "state") == TITLE and n < 1200:
    run.frame()
    n += 1
say("left alone for a few seconds, the logo comes alive", ram(run, "state") == ATTRACT, f"after {n} frames")
frames(run, 400)
cells = mf.cells("logo")
ok = len(units.done) > 20
for got in units.done[:30]:
    cells = life(cells, False)
    ok = ok and got == cells
say("and what it does is Life", ok, f"{len(units.done)} generations")
run.frame(fire=True)
frames(run, 4)
say("any button brings the logo back", ram(run, "state") == TITLE and cells_of(run.m) == mf.cells("logo"))
n = 0
while not (ram(run, "state") == TITLE and n > 700) and n < 9000:
    run.frame()
    n += 1
say("left alone again, it runs its show and comes back by itself",
    ram(run, "state") == TITLE and cells_of(run.m) == mf.cells("logo") and n < 9000, f"after {n} frames")

# 7. to the 96 by 80 game and back
run = fresh(start=False)
lines = frames(run, 30, reset=True)         # RESET held for half a second
say("with 96X80 on the menu, RESET starts the 96 by 80 game, and every frame on the way is 262 lines",
    ram(run, "slice") == HIRES and set(lines) == {262}, f"slice {ram(run, 'slice')}, {sorted(set(lines))}")
lines = frames(run, 60)
say("it loads its first pattern and runs, though RESET was still held when it began",
    ram(run, "job") == 0 and ram(run, "mode") == 1 and gencount(run.m) > 0,
    f"job {ram(run, 'job')}, mode {ram(run, 'mode')}, {gencount(run.m)} generations")
n = 0
while ram(run, "slice") == HIRES and n < 40:
    lines += frames(run, 2, select=True)
    lines += frames(run, 30)
    n += 1
hires_patterns = sym["NPAT"]
say(f"SELECT past its last pattern, the {hires_patterns}th press, returns to the title",
    ram(run, "slice") == FAST and n == hires_patterns and set(lines) == {262}, f"{n} presses, {sorted(set(lines))}")
run = fresh(start=False)
frames(run, 2, reset=True)
frames(run, 60)
for _ in range(hires_patterns - 1):
    frames(run, 2, select=True)
    frames(run, 30)
lines = frames(run, 40, select=True)        # the last press, held
frames(run, 5)
say("SELECT held across the return is not a press on the menu, which shows 96X80",
    ram(run, "slice") == FAST and ram(run, "state") == TITLE and ram(run, "game") == 0
    and cells_of(run.m) == mf.cells("logo") and set(lines) == {262},
    f"slice {ram(run, 'slice')}, game {ram(run, 'game')}")


def move_cycles(run, press, until):
    """Cycles from Restart to the new program's wait for the timer."""
    m, step, seen = run.m, run.m.step, {}

    def timed():
        if m.pc == sym["Restart"] and "from" not in seen:
            seen["from"] = m.clk
        if m.pc == sym[until] and "from" in seen and "to" not in seen:
            seen["to"] = m.clk
        step()
    m.step = timed
    frames(run, 2, **press)
    frames(run, 2)
    m.step = step
    return seen.get("to", 0) - seen.get("from", 0)


there = fresh(start=False)
out = move_cycles(there, {"reset": True}, "HiTail")
frames(there, 40)
for _ in range(hires_patterns - 1):
    frames(there, 2, select=True)
    frames(there, 30)
back = move_cycles(there, {"select": True}, "FTail")
say(f"the move takes {out} cycles to the 96 by 80 game and {back} back, inside the 3,100 of the shorter overscan",
    0 < out < 3100 and 0 < back < 3100)
say("no read of a write port, no stray write, no work past a timer",
    not run.m.bad_reads and not run.m.bad_writes and not run.m.timer_overruns,
    f"{run.m.bad_reads[:2]} {run.m.bad_writes[:2]} {run.m.timer_overruns[:2]}")

# 8. sound
run = fresh()
heard = []
run.m.on_tia = lambda line, landing, reg, value, pc: heard.append((reg, value))
frames(run, 60)
quiet = not any(reg == 0x19 and v for reg, v in heard)
heard.clear()
run.frame(reset=True)
frames(run, 200)
freqs = [v for reg, v in heard if reg == 0x17]
say("silent in edit mode, and a note after each generation while running",
    quiet and freqs and set(freqs) <= NOTES and len(freqs) >= gencount(run.m),
    f"{len(freqs)} notes for {gencount(run.m)} generations")
run = fresh(start=False)
frames(run, 2, reset=True)                  # the 96 by 80 game, running, with its notes
frames(run, 60)
loud = 0
while ram(run, "slice") == HIRES and run.frames < 2000:
    frames(run, 2, select=True)
    loud = max(loud, run.m.tia[0x19], run.m.tia[0x1A])
    frames(run, 12)
vols = []
for _ in range(20):
    run.frame()
    vols += [run.m.tia[0x19], run.m.tia[0x1A]]
say("both voices, sounding in the 96 by 80 game, are silent from the first frame of the title",
    loud > 0 and ram(run, "slice") == FAST and not any(vols), f"loudest {loud}, then {sorted(set(vols))}")

# 9. the setting
def with_limit(k, line):
    """A console on the title with the setting at value k and the menu on `line`."""
    run = Run(rom, sym)
    frames(run, 3)
    push(run, "U")
    for _ in range(k):
        push(run, "R")
    push(run, "D")                          # round to the first line
    for _ in range(line):
        push(run, "D")
    return run


run = with_limit(1, 1)
run.frame(fire=True)
frames(run, 3)
to_pattern(run, names.index("glider gun"))
run.frame(reset=True)
n = 0
while not (ram(run, "state") == EDIT and gencount(run.m) > 0) and n < 3000:
    run.frame()
    n += 1
say(f"with the setting at {mf.LIMITS[1]}, the 40 by 38 game pauses at generation {mf.LIMITS[1]}",
    gencount(run.m) == mf.LIMITS[1] and ram(run, "state") == EDIT, f"generation {gencount(run.m)}")
run.frame(reset=True)
frames(run, 120)
say("and RESET runs it on from there", gencount(run.m) > mf.LIMITS[1] and ram(run, "state") == RUN,
    f"generation {gencount(run.m)}")

run = with_limit(1, 0)
frames(run, 2, fire=True)
frames(run, 30)
n = 0
while not (ram(run, "mode") == 0 and gencount(run.m) > 0) and n < 4000:
    run.frame()
    n += 1
say(f"the 96 by 80 game pauses at generation {mf.LIMITS[1]} too",
    ram(run, "slice") == HIRES and gencount(run.m) == mf.LIMITS[1] and ram(run, "run") == 0,
    f"generation {gencount(run.m)} after {n} frames")
while ram(run, "slice") == HIRES and run.frames < 9000:
    frames(run, 2, select=True)
    frames(run, 30)
say("and back on the title the setting is as it was left", ram(run, "slice") == FAST and ram(run, "opt") == 1,
    f"opt {ram(run, 'opt')}")
run = Run(rom, sym, ram_fill="random", seed=7)
frames(run, 3)
say("a cold start with random RAM has the setting at no limit", ram(run, "opt") == 0)

print(f"check_fast: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
