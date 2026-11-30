#!/usr/bin/env python3
"""The four-colour game's test card in Gopher2600, checked cell by cell.

    python3 tools/check_quad_picture.py build/cardq.bin

The test card ROM starts in the four-colour game and draws the same board
every frame: QLogic in src/quad0.inc, under CARDQ. Each row's two bytes
hold the same value, which goes by the row in fours: all 16 cells, none,
and two that alternate. In a byte, bits 6 and 7 are colour 0, bits 4 and 5
colour 1, bits 2 and 3 colour 2, and bits 0 and 1 colour 3. So the middle
four columns can be red only, and the outer two each side yellow only.

A row is 8 lines: red, blue, green, yellow, and the same again. For every
one of the 320 cells, all four of its pixels on each of the 8 lines must
be its own colour on its own two lines, if it is alive, and empty on the
other six. The cells where the two halves meet, written on cycle 48, are
alive in the card on purpose. The four bars, the time bar and both
cursors are checked too.

Saves build/scenes/cardq-x4.png for looking at.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
from scenes import render, unscale  # noqa: E402
from PIL import Image  # noqa: E402

ROWS, COLS = 20, 16
CARD = [0xFF, 0x00, 0xA5, 0x5A]         # QCardRow
BARS = [16, 12, 6, 1]                   # QCardL and QCardR, in cells
CURSORS = {(4, 3), (4, 12)}             # where QNew puts them

rom = os.path.abspath(sys.argv[1])
fails = 0


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def cell(r, c):
    """The colour of the card's cell, 0 to 3, or None."""
    bit = c if c < 8 else 15 - c
    return 3 - bit // 2 if CARD[r & 3] >> bit & 1 else None


print(f"check_quad_picture: {sys.argv[1]}")
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "shot.png")
    top, bottom, total, _ = render(rom, ["BREAK FR 70", "RUN"], path)
    img = unscale(path, top, bottom)
os.makedirs("build/scenes", exist_ok=True)
img.resize((img.size[0] * 4, img.size[1] * 4), Image.NEAREST).save("build/scenes/cardq-x4.png")
px = img.load()
bg = px[0, 0]
say("Gopher2600 counts 262 lines in the frame", total == 262, f"{total}")

first = next(y for y in range(img.size[1]) if any(px[x, y] != bg for x in range(160)))
cols = [px[48, first + 3 * k] for k in range(4)]
say("four colours, all different, none the background", len(set(cols) | {bg}) == 5, f"{cols}")

got = []
for k in range(4):
    for line in (0, 1):
        y = first + 3 * k + line
        got.append(sum(px[x, y] == cols[k] for x in range(160)) / 4
                   if all(px[x, y] in (bg, cols[k]) for x in range(160))
                   and all(px[48 + x, y] == cols[k] for x in range(4 * BARS[k])) else -1)
    gap = first + 3 * k + 2
    if k < 3 and any(px[x, gap] != bg for x in range(160)):
        got.append(-2)
say("four bars from the board's left edge, two lines each and a line apart: 16 cells, 12, 6 and 1",
    got == [n for n in BARS for _ in (0, 1)], f"{got}")

bar = first + 12
y0 = bar + 1
say("the time bar is one line, the full 16 cells, straight after the bars",
    all(px[x, bar] not in (bg, *cols) for x in range(48, 112)) and px[47, bar] == bg and px[112, bar] == bg
    and all(px[x, bar - 1] == bg for x in range(160)))

wrong = []
for r in range(ROWS):
    for c in range(COLS):
        if (r, c) in CURSORS:
            continue
        want = cell(r, c)
        for line in range(8):
            y = y0 + 8 * r + line
            seen = {px[48 + 4 * c + k, y] for k in range(4)}
            if seen != {cols[want] if want == line % 4 else bg}:
                wrong.append(f"row {r} column {c} line {line}")
                break
alive = sum(cell(r, c) is not None for r in range(ROWS) for c in range(COLS))
say(f"all {ROWS * COLS - 2} cells not under a cursor show as the card draws them, {alive} of them alive: "
    f"each colour on its own two lines of the eight", not wrong, "; ".join(wrong[:6]))

outside = [(x, y) for y in range(y0, img.size[1]) for x in list(range(48)) + list(range(112, 160))
           if px[x, y] != bg]
below = [(x, y) for y in range(y0 + 8 * ROWS, img.size[1]) for x in range(160) if px[x, y] != bg]
say("nothing outside the board, with the edges wrapping, and nothing below it", not outside and not below,
    f"{len(outside)} outside, {len(below)} below")

cursors = {}
for x in range(160):
    for y in range(y0, y0 + 8 * ROWS):
        if px[x, y] not in (bg, *cols):
            cursors.setdefault(px[x, y], set()).add((x, y))
spots = sorted((min(x for x, _ in pts), max(x for x, _ in pts), (min(y for _, y in pts) - y0),
                (max(y for _, y in pts) - y0)) for pts in cursors.values())
say("two cursors: the left joystick's over column 3 and the right's over column 12, both on the 8 lines of row 4",
    spots == [(60, 63, 32, 39), (96, 99, 32, 39)], f"{spots}")

print(f"check_quad_picture: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
