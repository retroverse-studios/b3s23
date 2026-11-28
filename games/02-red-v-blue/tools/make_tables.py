#!/usr/bin/env python3
"""Red v Blue's ROM tables, and its test card.

    python3 tools/make_tables.py src/tables.inc

A plane is 20 rows of 2 bytes. Byte 0 is the left PF2, leftmost cell in
bit 0. Byte 1 is the right PF2 in the reflected playfield, leftmost cell
in bit 7. tools/check_duel.py and tools/check_picture.py import this file
for the same layout.
"""
import sys

ROWS, COLS, W = 20, 16, 2
GAME_GENS = 240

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


def bar(k):
    """The time bar for gen >> 4 = k: its width falls from 16 to 0."""
    width = round(16 * (15 - k) / 15)
    return pack({(0, c) for c in range(width)})[:2]


def main():
    assert not TEST_RED & TEST_BLUE
    lines = ["; tables.inc: made by tools/make_tables.py. Do not edit.", ""]
    bars = [bar(k) for k in range(16)]
    lines.append("; the time bar, by gen >> 4, for the left and right PF2")
    lines.append("BarL    .byte " + ",".join(f"${b[0]:02X}" for b in bars))
    lines.append("BarR    .byte " + ",".join(f"${b[1]:02X}" for b in bars))
    lines.append("        SAME_PAGE BarL, BarR+15")
    lines.append("")
    lines.append("; one mask per column")
    lines.append("Mask16  .byte " + ",".join(f"${bit_of(c)[1]:02X}" for c in range(COLS)))
    lines.append("")
    lines.append("        IFCONST TESTCARD")
    for name, cells in (("TestRed", TEST_RED), ("TestBlue", TEST_BLUE)):
        data = pack(cells)
        lines.append(name)
        for k in range(0, len(data), 10):
            lines.append("        .byte " + ",".join(f"${b:02X}" for b in data[k:k + 10]))
    lines.append("        ENDIF")
    open(sys.argv[1], "w").write("\n".join(lines) + "\n")
    print("tables written")


if __name__ == "__main__":
    main()
