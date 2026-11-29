#!/usr/bin/env python3
"""The 40 by 38 game's test card in Gopher2600, checked cell by cell.

    python3 tools/check_fast_picture.py build/card40.bin

The test card ROM starts in the 40 by 38 game on CARD from
tools/make_fast.py, in edit mode. Gopher2600 has to recognise the
cartridge as M-Network (E7) for any of it to appear. All 1,520 cells are
checked on each of their four lines: all four pixels lit for a live cell,
none for a dead one. The card has the cells that meet at every byte
boundary, both ends of byte 0, and the last row of the kernel's first
loop beside the first row of its second. The cursor is checked too:
missile 0 over column 20 on the four lines of row 19.

Saves build/scenes/card40-x4.png for looking at.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_fast as mt  # noqa: E402
from scenes import render, unscale  # noqa: E402
from PIL import Image  # noqa: E402

rom = os.path.abspath(sys.argv[1])
cells = mt.CARD
fails = 0
CW, CH = 4, 4


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def shot(frame_no):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "shot.png")
        top, bottom, total, _ = render(rom, [f"BREAK FR {frame_no}", "RUN"], path)
        return unscale(path, top, bottom), total


print(f"check_fast_picture: {sys.argv[1]}")
img, total = shot(70)
os.makedirs("build/scenes", exist_ok=True)
img.resize((img.size[0] * 4, img.size[1] * 4), Image.NEAREST).save("build/scenes/card40-x4.png")
px = img.load()
bg = px[0, 0]
say("Gopher2600 counts 262 lines in the frame", total == 262, f"{total}")

strip = next((y for y in range(img.size[1]) if any(px[x, y] != bg for x in range(160))), None)
X_PROBE = 4 * 30 + 1                    # row 0 is full; the cursor is at column 20
y0 = next((y for y in range((strip or 0) + 10, img.size[1]) if px[X_PROBE, y] != bg), None)
if y0 is None:
    say("the grid appears at all", False, "nothing drawn below the strip: is the cartridge recognised as E7?")
    sys.exit(1)
cell_col = px[X_PROBE, y0]
say("the grid starts 12 lines below the first line of digits", y0 - strip == 12, f"{y0 - strip}")

wrong = []
for r in range(mt.ROWS):
    for line in range(CH):
        y = y0 + CH * r + line
        for c in range(mt.COLS):
            if (r, c) == (19, 20):
                continue                # under the cursor
            lit = [px[CW * c + k, y] == cell_col for k in range(CW)]
            if lit != [(r, c) in cells] * CW:
                wrong.append(f"row {r} line {line} column {c}: {''.join('#' if v else '.' for v in lit)}")
say(f"all {mt.ROWS * mt.COLS - 1} cells not under the cursor show as the card draws them, on all four lines",
    not wrong, f"{len(wrong)} wrong; " + "; ".join(wrong[:5]))

below = [(x, y) for y in range(y0 + CH * mt.ROWS, min(img.size[1], y0 + CH * mt.ROWS + 6)) for x in range(160)
         if px[x, y] != bg]
say("nothing is drawn below the last row, with the edges wrapping", not below, f"{len(below)} pixels")

red = None
for frame_no in (70, 74, 78, 82):
    im2 = img if frame_no == 70 else shot(frame_no)[0]
    p2 = im2.load()
    pts = [(x, y) for y in range(y0, y0 + CH * mt.ROWS) for x in range(160) if p2[x, y] not in (bg, cell_col)]
    if pts:
        red = pts
        break
if red:
    xs, ys = sorted({x for x, _ in red}), sorted({y for _, y in red})
    say("the cursor covers column 20: x 80 to 83", xs == [80, 81, 82, 83], f"x {xs[0]} to {xs[-1]}")
    say("and the four lines of row 19", ys == list(range(y0 + 76, y0 + 80)), f"lines {ys[0] - y0} to {ys[-1] - y0}")
else:
    say("the cursor shows in at least one of four frames", False)

print(f"check_fast_picture: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
