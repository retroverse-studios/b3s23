#!/usr/bin/env python3
"""Red v Blue's test card in Gopher2600, checked cell by cell.

    python3 tools/check_duel_picture.py build/cardd.bin build/cardd.sym

The test card ROM starts in Red v Blue, set up with TEST_RED and TEST_BLUE
from tools/make_duel.py. Gopher2600 has to recognise the cartridge as
M-Network (E7) for any of it to appear. Each row is 4 pairs of lines, red on the first of a
pair and blue on the second. For every one of the 320 cells, all four of
its pixels on a red line and on a blue line must be red, blue or empty as
the card says. The cells where the two halves meet, written on cycle 48,
are in the card on purpose. The time bar and both cursors are checked too.

Saves build/scenes/cardd-x4.png for looking at.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
sys.path.insert(0, HERE)
import make_duel as mt  # noqa: E402
from scenes import render, unscale  # noqa: E402
from PIL import Image  # noqa: E402

rom = os.path.abspath(sys.argv[1])
fails = 0


def say(label, ok, detail=""):
    global fails
    fails += not ok
    print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")


def shot(frame_no):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "shot.png")
        top, bottom, total, _ = render(rom, [f"BREAK FR {frame_no}", "RUN"], path)
        return unscale(path, top, bottom), total


print(f"check_duel_picture: {sys.argv[1]}")
img, total = shot(70)
os.makedirs("build/scenes", exist_ok=True)
img.resize((img.size[0] * 4, img.size[1] * 4), Image.NEAREST).save("build/scenes/cardd-x4.png")
px = img.load()
bg = px[0, 0]
say("Gopher2600 counts 262 lines in the frame", total == 262, f"{total}")

strip = next(y for y in range(img.size[1]) if any(px[x, y] != bg for x in range(160)))
bar = next(y for y in range(strip + 10, img.size[1]) if px[50, y] != bg)
y0 = bar + 1
red, blue = px[50, y0], px[48 + 4 * 8 + 1, y0 + 8 * 2 + 1]
say("the time bar is one line, the full 16 cells, 11 lines below the digits",
    bar - strip == 11 and all(px[x, bar] != bg for x in range(48, 112)) and px[47, bar] == bg
    and px[112, bar] == bg, f"{bar - strip} lines below")

wrong = []
under_cursors = {(10, 3), (10, 12)}      # drawn over by the cursors, checked below
for r in range(mt.ROWS):
    for c in range(mt.COLS):
        if (r, c) in under_cursors:
            continue
        want = "r" if (r, c) in mt.TEST_RED else "b" if (r, c) in mt.TEST_BLUE else "."
        for pair in range(4):
            ya, yb = y0 + 8 * r + 2 * pair, y0 + 8 * r + 2 * pair + 1
            got_a = {px[48 + 4 * c + k, ya] for k in range(4)}
            got_b = {px[48 + 4 * c + k, yb] for k in range(4)}
            ok = (got_a == {red if want == "r" else bg}) and (got_b == {blue if want == "b" else bg})
            if not ok:
                wrong.append(f"row {r} column {c} pair {pair}")
                break
say(f"all {mt.ROWS * mt.COLS - 2} cells not under a cursor show as the card draws them: red on the first line of each pair, "
    f"blue on the second", not wrong, "; ".join(wrong[:6]))

outside = [(x, y) for y in range(y0, y0 + 160) for x in list(range(48)) + list(range(112, 160))
           if px[x, y] in (red, blue)]
say("nothing in red or blue outside the board, with the edges wrapping", not outside, f"{len(outside)}")

cursors = {}
for x in range(160):
    for y in range(y0, y0 + 160):
        if px[x, y] not in (bg, red, blue):
            cursors.setdefault(px[x, y], set()).add((x, y))
spots = sorted((min(x for x, _ in pts), max(x for x, _ in pts), (min(y for _, y in pts) - y0),
                (max(y for _, y in pts) - y0)) for pts in cursors.values())
say("two cursors: red's over column 3 and blue's over column 12, both on the 8 lines of row 10",
    spots == [(60, 63, 80, 87), (96, 99, 80, 87)], f"{spots}")

print(f"check_duel_picture: {'all pass' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
