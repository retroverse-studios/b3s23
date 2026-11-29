#!/usr/bin/env python3
"""The high-resolution test card: first on the headless 6507, then in
Gopher2600, cell by cell.

    python3 tools/check_picture.py build/card.bin build/card.sym

A frame shows six of the twelve column arrays, as six strips of eight
pixels, and the next frame shows the other six. So two frames in a row
are rendered. For every one of the 7,680 cells, on both of its lines:
the pixel is lit in the frame that shows its strip if the cell is alive,
and never lit in the other frame. Gopher2600 has to recognise the
cartridge as M-Network (E7) for anything to appear.

The test card also shows the cursor, still, on a dead cell. It must be
one pixel on both of that cell's lines, in both frames.

Then the same two frames with the left difficulty switch at A: the walls
must be a box round the grid, and nothing else may change.

Saves build/scenes/card-even-x4.png, card-odd-x4.png, card-both-x4.png
and card-walls-x4.png.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_tables as mt  # noqa: E402
from scenes import render, unscale  # noqa: E402
from vcs import Run, symbols  # noqa: E402
from PIL import Image, ImageChops  # noqa: E402

rom_path = os.path.abspath(sys.argv[1])
sym = symbols(sys.argv[2])
fails = 0
X0 = 32


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


print(f"check_picture: {sys.argv[1]}")
run = Run(open(rom_path, "rb").read(), sym)
lines = [run.frame() for _ in range(60)]        # the card takes a few frames to load
say("the headless console runs it: every frame 262 lines", set(lines) == {262}, f"{sorted(set(lines))}")
say("and the test card is in the 1K of RAM as drawn", mt.unpack(run.m.e7ram) == mt.CARD,
    f"{len(mt.unpack(run.m.e7ram))} cells, want {len(mt.CARD)}")
say("with no read of a write port and no stray write", not run.m.bad_reads and not run.m.bad_writes,
    f"{run.m.bad_reads[:2]} {run.m.bad_writes[:2]}")


def shot(frame_no, before=()):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "shot.png")
        top, bottom, total, _ = render(rom_path, list(before) + [f"BREAK FR {frame_no}", "RUN"], path)
        return unscale(path, top, bottom), total


a, total_a = shot(70)
b, total_b = shot(71)
say("Gopher2600 counts 262 lines in both frames", (total_a, total_b) == (262, 262), f"{total_a}, {total_b}")
os.makedirs("build/scenes", exist_ok=True)
for name, im in (("even", a), ("odd", b), ("both", ImageChops.lighter(a, b))):
    im.resize((im.size[0] * 4, im.size[1] * 4), Image.NEAREST).save(f"build/scenes/card-{name}-x4.png")
pa, pb = a.load(), b.load()
bg = pa[0, 0]
lit_rows = [y for y in range(a.size[1]) if any(pa[x, y] != bg or pb[x, y] != bg for x in range(160))]
if not lit_rows:
    say("anything is drawn at all", False, "is the cartridge recognised as E7?")
    sys.exit(1)
y0 = lit_rows[0]
# which frame shows the even strips? row 0 is full, so look at x = X0
even, odd = (pa, pb) if pa[X0, y0] != bg else (pb, pa)
cell_colour = even[X0, y0]
cur_r, cur_c = mt.CARD_CURSOR
cursor = {(X0 + cur_c, y0 + 2 * cur_r), (X0 + cur_c, y0 + 2 * cur_r + 1)}

wrong = []
for r in range(mt.ROWS):
    for line in (0, 1):
        y = y0 + 2 * r + line
        for c in range(mt.COLS):
            if (r, c) == mt.CARD_CURSOR:
                continue
            mine, other = (even, odd) if (c >> 3) % 2 == 0 else (odd, even)
            x = X0 + c
            want = (r, c) in mt.CARD
            if (mine[x, y] == cell_colour) != want or other[x, y] != bg or mine[x, y] not in (bg, cell_colour):
                wrong.append((r, line, c, mine[x, y] != bg, other[x, y] != bg))
say(f"all {mt.ROWS * mt.COLS - 1} cells but the cursor's: lit on both lines in their own frame, dark in the other",
    not wrong, f"{len(wrong)} wrong, first (row, line, column, own, other): {wrong[:6]}")
ball = {pa[x, y] for (x, y) in cursor} | {pb[x, y] for (x, y) in cursor}
say(f"the cursor is one pixel on both lines of row {cur_r}, column {cur_c}, in both frames, in a colour of its own",
    len(ball) == 1 and not ball & {bg, cell_colour}, f"colours there: {sorted(ball)}")


def strays(p, q, allowed):
    return [(x, y) for y in range(a.size[1]) for x in range(160)
            if (p[x, y] != bg or q[x, y] != bg) and (x, y) not in allowed
            and not (X0 <= x < X0 + 96 and y0 <= y < y0 + 160)]


stray = strays(pa, pb, set())
say("nothing is drawn outside the grid", not stray, f"{len(stray)} pixels, first {stray[:4]}")

# the walls: the left difficulty switch at A
wa, _ = shot(70, ["PANEL SET P0PRO"])
wb, _ = shot(71, ["PANEL SET P0PRO"])
ImageChops.lighter(wa, wb).resize((640, wa.size[1] * 4), Image.NEAREST).save("build/scenes/card-walls-x4.png")
qa, qb = wa.load(), wb.load()
box = {(x, y) for y in range(y0 - 1, y0 + 161) for x in list(range(X0 - 4, X0)) + list(range(X0 + 96, X0 + 100))}
box |= {(x, y) for y in (y0 - 1, y0 + 160) for x in range(X0 - 4, X0 + 100)}
wall = {qa[x, y] for (x, y) in box} | {qb[x, y] for (x, y) in box}
say("with walls: a box round the grid, four pixels thick at the sides and a line above and below, "
    "touching it, in the cursor's colour", wall == ball, f"colours there: {sorted(wall)}")
stray = strays(qa, qb, box)
say("with walls: nothing else is drawn outside the grid", not stray, f"{len(stray)} pixels, first {stray[:4]}")
inside = [(x, y) for y in range(y0, y0 + 160) for x in range(X0, X0 + 96)
          if qa[x, y] != pa[x, y] or qb[x, y] != pb[x, y]]
say("with walls: the grid is drawn as before", not inside, f"{len(inside)} pixels, first {inside[:4]}")

print(f"check_picture: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
