#!/usr/bin/env python3
"""The test card in Gopher2600, checked cell by cell.

    python3 tools/check_picture.py build/testcard.bin build/testcard.sym

The test card ROM starts on the pattern TESTCARD_ROWS in
tools/make_patterns.py. Gopher2600 draws a frame, and every one of the
576 cells is checked: all four of its pixels on the middle line of the
cell must be the cell colour if the cell is alive, and none if not. The
cells that meet where the right PF2 is written, on cycle 48, are in the
card on purpose. The cursor is checked too: missile 0, red, over column
cursX on the nine lines of row cursY.

Saves build/scenes/testcard-x4.png for looking at.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_patterns as mp  # noqa: E402
from scenes import render, unscale  # noqa: E402
from vcs import symbols  # noqa: E402
from PIL import Image  # noqa: E402

rom = os.path.abspath(sys.argv[1])
sym = symbols(sys.argv[2])
BIG = "--big" in sys.argv
if BIG:                                 # 16 x 9 cells, 8 pixels by 18 lines
    cells = mp.cells(mp.BIG_TESTCARD)
    NROWS, NCOLS, CWID, CHT, CURSOR = mp.CROWS, mp.CCOLS, 8, 18, (0, 0)
else:
    cells = mp.cells(mp.TESTCARD)
    NROWS, NCOLS, CWID, CHT, CURSOR = mp.ROWS, mp.COLS, 4, 9, (16, 9)
fails = 0


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def shot(frame_no):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "shot.png")
        top, bottom, total, _ = render(rom, [f"BREAK FR {frame_no}", "RUN"], path)
        return unscale(path, top, bottom), top, total


print(f"check_picture: {sys.argv[1]}")
img, top, total = shot(70)
os.makedirs("build/scenes", exist_ok=True)
img.resize((img.size[0] * 4, img.size[1] * 4), Image.NEAREST).save(
    f"build/scenes/{'bigcard' if BIG else 'testcard'}-x4.png")
px = img.load()
say("Gopher2600 counts 262 lines in the frame", total == 262, f"{total}")

X_RIGHT = 16 + 4 * 31 + 2              # row 0 is full in both cards; the cursor is at the left
cell_col = px[X_RIGHT, next(y for y in range(img.size[1]) if y > 40 and px[X_RIGHT, y] != px[0, 0])]
ys = [y for y in range(img.size[1]) if px[X_RIGHT, y] == cell_col]
y0 = ys[0]
print(f"        the grid's first line is picture line {y0}, scanline {y0 + top}")
strip = next(y for y in range(img.size[1]) if any(px[x, y] not in (px[0, 0], cell_col) for x in range(160)))
say("the grid starts 12 lines below the first line of digits, as the kernel counts", y0 - strip == 12,
    f"{y0 - strip}")

wrong = []
for r in range(NROWS):
    y = y0 + CHT * r + CHT // 2
    for c in range(NCOLS):
        if BIG and (r, c) == (CURSOR[1], CURSOR[0]):
            continue                    # under the cursor
        lit = [px[16 + CWID * c + k, y] == cell_col for k in range(CWID)]
        want = (r, c) in cells
        if lit != [want] * CWID:
            wrong.append(f"row {r} column {c}: {''.join('#' if v else '.' for v in lit)}")
say(f"all the cells show as the test card draws them, {CWID} pixels each",
    not wrong, "; ".join(wrong[:6]))

outside = [(x, y) for y in range(y0, y0 + NROWS * CHT) for x in list(range(16)) + list(range(144, 160))
           if px[x, y] == cell_col]
say("nothing in the cell colour outside the grid, with the edges wrapping", not outside,
    f"{len(outside)} pixels, first {outside[:3]}")

heights = []
for (r, c) in sorted(cells):
    if (r - 1, c) in cells or (r + 1, c) in cells or (BIG and (r, c) == (CURSOR[1], CURSOR[0])):
        continue                        # a lit neighbour above or below joins on; or the cursor
    x = 16 + CWID * c + 1
    run = [y for y in range(y0 + CHT * r - 2, y0 + CHT * r + CHT + 2) if px[x, y] == cell_col]
    heights.append((len(run), run[0] - (y0 + CHT * r) if run else None))
say(f"every cell is {CHT} lines tall, on its own lines", set(heights) == {(CHT, 0)},
    f"{sorted(set(heights))}")

cx, cy = CURSOR                          # where the cursor starts
red = None
for frame_no in (70, 74, 78, 82):
    img2, _, _ = shot(frame_no) if frame_no != 70 else (img, top, total)
    p2 = img2.load()
    bg = p2[0, 0]
    pts = [(x, y) for y in range(y0, y0 + NROWS * CHT) for x in range(160)
           if p2[x, y] not in (bg, cell_col)]
    if pts:
        red = pts
        break
if red:
    xs = sorted({x for x, _ in red})
    rows = sorted({y for _, y in red})
    say(f"the cursor covers column {cx}: x {16 + CWID * cx} to {15 + CWID * (cx + 1)}",
        xs == list(range(16 + CWID * cx, 16 + CWID * (cx + 1))), f"x {xs[0]} to {xs[-1]}")
    say(f"and the {CHT} lines of row {cy}", rows == list(range(y0 + CHT * cy, y0 + CHT * (cy + 1))),
        f"lines {rows[0] - y0} to {rows[-1] - y0} of the grid")
else:
    say("the cursor shows in at least one of four frames", False)

print(f"check_picture: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
