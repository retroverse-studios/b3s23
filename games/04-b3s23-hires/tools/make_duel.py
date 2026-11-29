#!/usr/bin/env python3
"""Red v Blue in the 16K cartridge: its ROM tables, its test card, and its
own copy of the shared strip.

    python3 tools/make_duel.py src ../../shared

writes src/dueltab.inc and src/duelstrip.inc for slice 5, and
src/dueltab6.inc for slice 6.

A plane is 20 rows of 2 bytes. Byte 0 is the left PF2, leftmost cell in
bit 0. Byte 1 is the right PF2 in the reflected playfield, leftmost cell
in bit 7. Red's plane is at offset RED in RAM page 2 and blue's is BLUE
bytes after the start of the page, each followed by a ghost row of 2
bytes. tools/check_duel.py and tools/check_duel_picture.py import this
file for the same layout.

The strip of six characters, its font and the routine that places an
object are in shared/ and are already in slice 2 for the title. A slice
cannot reach another slice's code, and one assembly cannot hold two
labels of one name. So this writes a copy for slice 5 with a D in front
of every name.
"""
import re
import sys

ROWS, COLS, W = 20, 16, 2
PLANE = ROWS * W
RED = 0                         # the planes' offsets in RAM page 2
BLUE = PLANE + W
GAME_GENS = 240

# The four sets of ten cells the console starts with when it plays a
# colour, as src/duel.inc stores them: 8 rows, a bit for each of red's
# columns 0 to 7. Blue gets the mirror image.
SEEDS = [[0x06, 0x03, 0x02, 0x00, 0x10, 0x20, 0x38, 0x00],
         [0x02, 0x08, 0x73, 0x00, 0x00, 0x1C, 0x00, 0x00],
         [0x06, 0x03, 0x02, 0x00, 0x60, 0x30, 0x20, 0x00],
         [0x02, 0x04, 0x07, 0x00, 0x20, 0x40, 0x70, 0x00]]


def seed_cells(k, top, blue):
    """Set k with its first row at `top`, as cells on the board."""
    out = set()
    for r, byte in enumerate(SEEDS[k]):
        for c in range(8):
            if byte >> c & 1:
                out.add((top + r, 15 - c if blue else c))
    return out

# The test card: (row, column) per colour. It tests where the two
# halves meet, the outer edges, and red and blue side by side.
TEST_RED = {(0, c) for c in range(16)} | {(2, 7), (3, 0), (4, 15), (6, 6), (6, 9),
                                         (19, 0), (19, 2), (19, 4)} | {(9 + k, k) for k in range(8)}
TEST_BLUE = {(2, 8), (3, 15), (4, 0), (6, 7), (6, 8), (19, 1), (19, 3), (19, 5)} | \
            {(9 + k, 15 - k) for k in range(8)}


def bit_of(col):
    """(byte in the row, mask) for a column."""
    return (0, 1 << col) if col < 8 else (1, 0x80 >> (col - 8))


def pack(cells):
    out = bytearray(ROWS * W)
    for r, c in cells:
        byte, mask = bit_of(c)
        out[r * W + byte] |= mask
    return out


def unpack(plane):
    return {(r, c) for r in range(ROWS) for c in range(COLS) if plane[r * W + bit_of(c)[0]] & bit_of(c)[1]}


def planes(page):
    """(red cells, blue cells) in a copy of RAM page 2."""
    return unpack(page[RED:RED + PLANE]), unpack(page[BLUE:BLUE + PLANE])


def bar(k):
    """The time bar for gen >> 4 = k: its width falls from 16 to 0."""
    width = round(16 * (15 - k) / 15)
    return pack({(0, c) for c in range(width)})[:2]


RENAME = re.compile(r"(?<![\w.])(PosObject|T48\w+|Text48\w*|Font\w*)(?![\w])")


def strip_copy(shared):
    """pos.inc, text48.inc and font.inc with a D before every name of theirs.
    The glyph numbers and the TEXT48_STRIP macro are left out: they are
    defined once, by the first copy."""
    out = ["; duelstrip.inc: made by tools/make_duel.py from shared/pos.inc, text48.inc", "; and font.inc. Do not edit.", ""]
    for name in ("pos.inc", "text48.inc", "font.inc"):
        skipping = False
        for line in open(f"{shared}/{name}").read().split("\n"):
            if line.strip().startswith("MAC "):
                skipping = True
            if not skipping and not re.match(r"GLYPH_\w+\s*=", line):
                out.append(RENAME.sub(lambda m: "D" + m.group(1), line))
            if line.strip() == "ENDM":
                skipping = False
    return out


def main():
    out, shared = sys.argv[1], sys.argv[2]
    assert not TEST_RED & TEST_BLUE
    head = "; {}: made by tools/make_duel.py. Do not edit."
    bars = [bar(k) for k in range(16)]
    masks = ",".join(f"${bit_of(c)[1]:02X}" for c in range(COLS))
    lines = [head.format("dueltab.inc"), "",
             "; the time bar, by gen >> 4, for the left and right PF2",
             "DBarL   .byte " + ",".join(f"${b[0]:02X}" for b in bars),
             "DBarR   .byte " + ",".join(f"${b[1]:02X}" for b in bars),
             "        SAME_PAGE DBarL, DBarR+15", "",
             "; one mask per column",
             "DMask16 .byte " + masks, "",
             "        IFCONST CARDD"]
    for name, cells in (("DTestRed", TEST_RED), ("DTestBlue", TEST_BLUE)):
        data = pack(cells)
        lines.append(name)
        for k in range(0, len(data), 10):
            lines.append("        .byte " + ",".join(f"${b:02X}" for b in data[k:k + 10]))
    lines.append("; the card's counts in BCD, so that the game takes both colours as placed by players")
    lines.append(f"DTEST_RED = ${len(TEST_RED):02d}")
    lines.append(f"DTEST_BLUE = ${len(TEST_BLUE):02d}")
    lines.append("        ENDIF")
    open(f"{out}/dueltab.inc", "w").write("\n".join(lines) + "\n")
    open(f"{out}/dueltab6.inc", "w").write("\n".join([head.format("dueltab6.inc"), "",
                                                      "; one mask per column, again for slice 6",
                                                      "DMask166 .byte " + masks]) + "\n")
    open(f"{out}/duelstrip.inc", "w").write("\n".join(strip_copy(shared)) + "\n")
    print("Red v Blue: tables, a test card and a copy of the strip")


if __name__ == "__main__":
    main()
