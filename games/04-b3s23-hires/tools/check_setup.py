#!/usr/bin/env python3
"""The settings screen, on the headless 6507.

    python3 tools/check_setup.py build/hires.bin build/hires.sym

1. SETUP on the title's menu opens it, with the settings as they start.
2. With a joystick: up and down choose a row, left and right change its
   value and stop at its ends, fire goes on to the next row, and fire on
   DONE goes back to the title with the settings kept.
3. Each row's words and bar follow its value.
4. With a paddle: the console sees it, the dial reaches every value of
   every slider, a row newly lit keeps its value until the dial moves,
   and the button goes on and, on DONE, back.
5. With a joystick the console never takes it for a paddle.
6. The games obey the settings.
7. Every frame is 262 lines, with no stray write and no work past a timer.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_duel as md  # noqa: E402
import make_fast as mf  # noqa: E402
import make_setup as ms  # noqa: E402
from vcs import Run, symbols  # noqa: E402

rom = open(sys.argv[1], "rb").read()
sym = symbols(sys.argv[2])
fails = 0
TITLE, SETUP, DUEL, HIRES = 2, 4, 5, 0      # the slice each program's frame is in
SETUP_LINE = mf.GAMES.index("SETUP")
DUEL_LINE = mf.GAMES.index("DUEL ")
NONE = (None, None, None, None)
lines_seen = set()


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def z(run, name, k=0):
    return run.m.ram[(sym[name] & 0x7F) + k]


def frames(run, n, **inputs):
    for _ in range(n):
        lines_seen.add(run.frame(**inputs))


def push(run, **inputs):
    """Held for 2 frames, then let go for 2. Anything in `keep` stays."""
    keep = {k: v for k, v in inputs.items() if k == "paddles"}
    frames(run, 2, **inputs)
    frames(run, 2, **keep)


def settings(run):
    return [z(run, name) for name in ("opt", "optC", "optD", "optR", "optS", "optH")]


def to_menu_line(run, line, **keep):
    for _ in range(line):
        push(run, stick="D", **keep)


def open_setup(**keep):
    run = Run(rom, sym)
    frames(run, 3, **keep)
    to_menu_line(run, SETUP_LINE, **keep)
    push(run, fire=True, **keep)
    frames(run, 2, **keep)
    return run


GLYPH = {v: k for k, v in ms.CODES.items() if k not in "OS"}   # O is drawn with the 0, S with the 5


def rows(run):
    """The rows' words, read back from the pointers the screen keeps."""
    base = sym["sTxt"] & 0x7F
    font = sym["SFont"] & 0xFF
    out = []
    for r in range(ms.ROWS):
        codes = [((run.m.ram[base + 6 * r + c] - font) & 0xFF) // 5 for c in range(6)]
        out.append("".join(GLYPH.get(c, "?") for c in codes))
    return out


def want_rows(s):
    return [ms.row_text(r, s).replace("O", "0").replace("S", "5") for r in range(ms.ROWS)]


print(f"check_setup: {sys.argv[1]}")

# 1. opening it
run = open_setup()
say("SETUP on the menu opens the settings, with no limit, 10 cells, 3 drops, Life, SWAP on and HUE by rule, "
    "and the first row lit",
    z(run, "slice") == SETUP and settings(run) == ms.DEFAULTS and z(run, "sLit") == 0,
    f"slice {z(run, 'slice')}, settings {settings(run)}")
say("its rows read GEN---, CELL10, DROP 3, LIFE, SWAPON, HUE--- and DONE", rows(run) == want_rows(ms.DEFAULTS), f"{rows(run)}")

# 2 and 3. a joystick
seen = []
for stick in ["D"] * ms.ROWS + ["U", "U"]:
    push(run, stick=stick)
    seen.append(z(run, "sLit"))
want = [(k + 1) % ms.ROWS for k in range(ms.ROWS)] + [ms.ROWS - 1, ms.ROWS - 2]
say("down and up choose a row, and go round at both ends", seen == want, f"{seen}")
bad = []
for r, (name, words, values) in enumerate(ms.SLIDERS):
    run = open_setup()
    to_menu_line(run, r)
    for _ in range(len(values) + 2):        # left to the bottom, and two more
        push(run, stick="L")
    lows = settings(run)[r]
    got = [lows]
    for _ in range(len(values) + 1):        # right to the top, and twice more
        push(run, stick="R")
        got.append(settings(run)[r])
        s = settings(run)
        fill = z(run, "sFill", r)
        if rows(run) != want_rows(s) or fill != (0xFF00 >> ms.FILLS[r][s[r]]) & 0xFF:
            bad.append(f"{name.strip()} at {s[r]}: {rows(run)[r]!r}, bar ${fill:02X}")
    top = len(values) - 1
    if got != list(range(top + 1)) + [top, top]:
        bad.append(f"{name.strip()}: {got}")
say("left and right take each slider through every value and stop at its ends, and its words and bar follow",
    not bad, "; ".join(bad[:3]))
run = open_setup()
push(run, stick="R")
push(run, stick="R")                        # GEN at 200
for r in range(1, ms.ROWS):
    push(run, fire=True)
at_done = z(run, "sLit")
push(run, fire=True)
frames(run, 3)
say("fire goes on a row at a time, and on DONE goes back to the title, its arrow on SETUP and the settings kept",
    at_done == ms.ROWS - 1 and z(run, "slice") == TITLE and z(run, "game") == SETUP_LINE
    and settings(run) == [2] + ms.DEFAULTS[1:], f"slice {z(run, 'slice')}, settings {settings(run)}")
run = open_setup()
push(run, select=True)
frames(run, 3)
say("SELECT goes back to the title too", z(run, "slice") == TITLE)

# 4. a paddle
def pad(lines):
    return (lines, None, None, None)


def with_paddle(lines, row=0):
    """The settings open, a paddle resting at `lines` and then turned a
    little and back so that the console knows it is there, and row `row` lit."""
    run = open_setup(paddles=pad(lines))
    frames(run, 6, paddles=pad(lines))
    frames(run, 3, paddles=pad(lines + 24))     # past any row's words, where the dial is not asked
    frames(run, 3, paddles=pad(lines))
    for _ in range(row):
        push(run, pfire=(0,), paddles=pad(lines))
    return run


run = open_setup(paddles=pad(100))
frames(run, 30, paddles=pad(100))
say("a paddle that is not turned is not noticed, and changes nothing",
    z(run, "sSeen") == 0 and settings(run) == ms.DEFAULTS, f"seen {z(run, 'sSeen')}, settings {settings(run)}")
frames(run, 3, paddles=pad(124))
say("turned a little, it is noticed, and still has not changed the lit row",
    z(run, "sSeen") != 0 and settings(run) == ms.DEFAULTS, f"seen {z(run, 'sSeen')}, settings {settings(run)}")
frames(run, 3, paddles=pad(60))
say("turned further, it sets the lit row", settings(run)[0] != ms.DEFAULTS[0] and settings(run)[1:] == ms.DEFAULTS[1:],
    f"{settings(run)}")
reach = {}
for r in range(len(ms.SLIDERS)):
    run = with_paddle(100, r)
    got = set()
    for lines in range(0, 215, 2):
        frames(run, 2, paddles=pad(lines))
        got.add(settings(run)[r])
    reach[r] = got
say("turning the dial reaches every value of every slider",
    all(reach[r] == set(range(len(ms.SLIDERS[r][2]))) for r in reach), f"{reach}")
run = with_paddle(40)
frames(run, 3, paddles=pad(20))             # GEN set by the dial
frames(run, 3, paddles=pad(40))
first = settings(run)
push(run, pfire=(0,), paddles=pad(40))      # on to CELL with the dial still
frames(run, 10, paddles=pad(40))
held = settings(run)
frames(run, 4, paddles=pad(36))             # the dial moves
moved = settings(run)
say("a row newly lit keeps its value while the dial is still, and takes the dial's once it moves",
    z(run, "sLit") == 1 and held == first and moved[1] != first[1] and moved[0] == first[0],
    f"{first} then {held} then {moved}")
for r in range(1, ms.ROWS - 1):
    push(run, pfire=(0,), paddles=pad(36))
on_done = z(run, "sLit")
push(run, pfire=(0,), paddles=pad(36))
frames(run, 3)
say("the paddle's button goes on a row at a time, and on DONE goes back to the title",
    on_done == ms.ROWS - 1 and z(run, "slice") == TITLE, f"row {on_done}, slice {z(run, 'slice')}")
run = with_paddle(100)
push(run, stick="D", paddles=pad(100))
say("with a paddle in, a joystick's up and down still choose a row", z(run, "sLit") == 1)
run = open_setup(paddles=pad(100))          # an emulator that answers as a paddle that never moves
for stick in ("R", "R", "D", "L"):
    push(run, stick=stick, paddles=pad(100))
say("a count that never changes is not a paddle: right still means one more",
    z(run, "sSeen") == 0 and settings(run) == [2, 2, 3, 0, 1, 0] and z(run, "sLit") == 1, f"{settings(run)}, row {z(run, 'sLit')}")

# 5. a joystick is never taken for a paddle
run = open_setup()
for stick in ("R", "L", "D", "U", "R", "R"):
    push(run, stick=stick)
say("with a joystick the console sees no paddle, whatever is pushed", z(run, "sSeen") == 0 and z(run, "sPadHi") == 0)

# 6. the games obey the settings
def play(setting, line):
    """A console in the game on menu line `line`, with the sliders at `setting`."""
    run = open_setup()
    for r, v in enumerate(setting):
        for _ in range(len(ms.SLIDERS[r][2])):
            push(run, stick="L")
        for _ in range(v):
            push(run, stick="R")
        push(run, stick="D")
    push(run, fire=True)                    # DONE
    frames(run, 3)
    assert z(run, "slice") == TITLE and settings(run) == list(setting), (z(run, "slice"), settings(run))
    for _ in range((line - SETUP_LINE) % mf.LINES):
        push(run, stick="D")
    push(run, fire=True)
    frames(run, 3)
    return run


def d(name, k=0):
    return (sym["D" + name] & 0x7F) + k


cells_at, drops = 0, 1
run = play([0, cells_at, drops, 0, 1, 0], DUEL_LINE)
for _ in range(12):                         # red tries 12 cells down a column
    frames(run, 1, fire=True)
    frames(run, 1)
    frames(run, 1, stick="D")
    frames(run, 3)
red, blue = md.planes(run.m.e7pages[2])
want_cells = ms.SLIDERS[1][2][cells_at]
frames(run, 1, fire1=True)                  # blue places one, so that both are players
frames(run, 2)
frames(run, 1, reset=True)
frames(run, 2)
say(f"Red v Blue with CELL at {want_cells} and DROP at {drops}: a player places {want_cells} and no more, "
    f"and starts with {drops} drop", z(run, "slice") == DUEL and len(red) == want_cells
    and run.m.ram[d("drops")] == drops and run.m.ram[d("drops", 1)] == drops,
    f"{len(red)} cells, {run.m.ram[d('drops')]} drops")
gens_at = 1
run = play([gens_at, 3, 3, 0, 1, 0], DUEL_LINE)
frames(run, 1, fire=True, fire1=True)
frames(run, 2)
frames(run, 1, reset=True)
n = 0
while run.m.ram[d("state")] == 1 and n < 3000:
    frames(run, 1)
    n += 1
limit = ms.SLIDERS[0][2][gens_at]
say(f"and with GEN at {limit} a game ends after {limit} generations",
    run.m.ram[d("state")] == 2 and run.m.ram[d("gen")] == limit, f"generation {run.m.ram[d('gen')]}")
say("the title's menu and the games read the same limits as the settings screen shows",
    mf.LIMITS == ms.SLIDERS[0][2], f"{mf.LIMITS} and {ms.SLIDERS[0][2]}")

# 7. the frames
say(f"every frame of all this was 262 lines: {len(lines_seen) and sorted(lines_seen)}", lines_seen == {262})
say("no read of a write port, no stray write, no work past a timer",
    not run.m.bad_reads and not run.m.bad_writes and not run.m.timer_overruns,
    f"{run.m.bad_reads[:2]} {run.m.bad_writes[:2]} {run.m.timer_overruns[:2]}")

print(f"check_setup: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
