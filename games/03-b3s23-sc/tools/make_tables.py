#!/usr/bin/env python3
"""B3/S23 on a Superchip: the grid's layout, the ROM tables and the patterns.

    python3 tools/make_tables.py src

writes src/tables0.inc for bank 0 and src/tables1.inc for bank 1.

The grid is 40 columns by 38 rows, 5 bytes a row, in the order the
reflected playfield wants them:

    byte 0   PF0 for both halves. Bits 4-7 are columns 0-3, leftmost in
             bit 4. Bits 3-0 are columns 36-39, leftmost in bit 3: the
             kernel shifts them up four places for the right half.
    byte 1   PF1 left, columns 4-11, leftmost in bit 7
    byte 2   PF2 left, columns 12-19, leftmost in bit 0
    byte 3   PF2 right, columns 20-27, leftmost in bit 7
    byte 4   PF1 right, columns 28-35, leftmost in bit 0

Rows 0-24 are in the Superchip and rows 25-37 in the console's RAM. Both
are stored bottom row first, so the kernel can count its index down:
row r is at offset 5*(24-r)+3 in the Superchip, or 5*(37-r) in zgrid.
The Superchip rows start 3 bytes up because the kernel reads a row's
byte 0 after stepping its index down by 3, and an absolute address does
not wrap the way a zero-page one does. Those 3 bytes hold the generation
count. The ghost row, "row 38", sits 5 bytes before zgrid, at offset 251.

The checkers import this file for the same layout.
"""
import sys

ROWS, COLS, W = 38, 40, 5
SCROWS = 25                     # rows 0-24 are in the Superchip
SOUP = "soup"
TESTCARD = "testcard"

GLYPHS = {
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
}


def logo():
    """B3/S23 in cells: each glyph 5 wide and 7 tall, every row doubled."""
    out = set()
    for i, ch in enumerate("B3/S23"):
        for r, line in enumerate(GLYPHS[ch]):
            for c, v in enumerate(line):
                if v == "#":
                    out.add((12 + 2 * r, 2 + 6 * i + c))
                    out.add((13 + 2 * r, 2 + 6 * i + c))
    return out


def draw(parts):
    out = set()
    for top, left, pic in parts:
        for r, line in enumerate(pic.strip("\n").split("\n")):
            for c, ch in enumerate(line):
                if ch == "#":
                    out.add((top + r, left + c))
    return out


# name -> cells. The logo is pattern 0 and is the title screen.
PATTERNS = [
    ("logo", logo()),
    ("acorn", draw([(17, 16, """
.#.....
...#...
##..###
""")])),
    ("r-pentomino", draw([(17, 19, """
.##
##.
.#.
""")])),
    ("glider gun", draw([(3, 2, """
........................#...........
......................#.#...........
............##......##............##
...........#...#....##............##
##........#.....#...##..............
##........#...#.##....#.#...........
..........#.....#.......#...........
...........#...#....................
............##......................
""")])),
    ("spaceships", draw([(4, 3, """
.#.
..#
###
"""), (14, 3, """
.#..#
#....
#...#
####.
"""), (24, 3, """
..#...
#...#.
.....#
#....#
.#####
""")])),
    ("pulsar", draw([(12, 13, """
..###...###..
.............
#....#.#....#
#....#.#....#
#....#.#....#
..###...###..
.............
..###...###..
#....#.#....#
#....#.#....#
#....#.#....#
.............
..###...###..
""")])),
    ("pentadecathlon", draw([(17, 15, """
..#....#..
##.####.##
..#....#..
""")])),
    ("diehard", draw([(17, 16, """
......#.
##......
.#...###
""")])),
    (SOUP, set()),
    ("blank", set()),
]

# The test card: every row tests something about how the bytes reach the screen.
_CARD = {
    0: range(40),               # the whole width, in the Superchip
    2: [3, 4], 3: [11, 12], 4: [19, 20], 5: [27, 28], 6: [35, 36],   # where the bytes meet
    7: [0, 39],                 # the outer edges, both in byte 0
    9: [0], 10: [1], 11: [2], 12: [3], 13: [36], 14: [37], 15: [38], 16: [39],
    18: range(0, 40, 2),
    24: range(0, 20),           # the last Superchip row
    25: range(20, 40),          # the first row in the console's RAM
    27: [19, 20],
    30: range(1, 40, 2),
    37: range(40),              # the last row
}
CARD = {(r, c) for r, cs in _CARD.items() for c in cs}


def cells(name):
    return CARD if name == TESTCARD else dict(PATTERNS)[name]


def bit_of(col):
    """(byte in the row, mask) for a column."""
    if col < 4:
        return 0, 0x10 << col
    if col < 12:
        return 1, 0x80 >> (col - 4)
    if col < 20:
        return 2, 1 << (col - 12)
    if col < 28:
        return 3, 0x80 >> (col - 20)
    if col < 36:
        return 4, 1 << (col - 28)
    return 0, 0x08 >> (col - 36)


def row_off(r):
    """The row's offset inside its region. Row 38 is the ghost."""
    if r < SCROWS:
        return 5 * (SCROWS - 1 - r) + 3
    if r < ROWS:
        return 5 * (ROWS - 1 - r)
    return 251


def row_bytes(cellset, r):
    out = bytearray(W)
    for (rr, c) in cellset:
        if rr == r:
            byte, mask = bit_of(c)
            out[byte] |= mask
    return out


def pack(cellset):
    """-> (the 128 Superchip bytes, the 65 zgrid bytes)."""
    sc, zp = bytearray(128), bytearray((ROWS - SCROWS) * W)
    for r in range(ROWS):
        b = row_bytes(cellset, r)
        if r < SCROWS:
            sc[row_off(r):row_off(r) + W] = b
        else:
            zp[row_off(r):row_off(r) + W] = b
    return sc, zp


def unpack(sc, zp):
    out = set()
    for r in range(ROWS):
        src = sc if r < SCROWS else zp
        o = row_off(r)
        for c in range(COLS):
            byte, mask = bit_of(c)
            if src[o + byte] & mask:
                out.add((r, c))
    return out


def table(name):
    if name == SOUP:
        return [0xFE]
    cs = cells(name)
    for r, c in cs:
        assert 0 <= r < ROWS and 0 <= c < COLS, (name, r, c)
    out = []
    for r in range(ROWS):
        b = row_bytes(cs, r)
        if any(b):
            out += [r] + list(b)
    return out + [0xFF]


def names():
    return [n for n, _ in PATTERNS] + [TESTCARD]


def bytes_lines(data, per=12):
    return ["        .byte " + ",".join(f"${b:02X}" for b in data[k:k + per]) for k in range(0, len(data), per)]


def main():
    out = sys.argv[1]
    t0 = ["; tables0.inc: made by tools/make_tables.py. Do not edit.", "",
          f"NPATTERNS = {len(PATTERNS)}", "",
          "; a row's offset inside its region. Row 38 is the ghost row",
          "RowOff"] + bytes_lines([row_off(r) for r in range(ROWS + 1)]) + ["",
          "; a column's byte in its row, and its mask",
          "ColByte"] + bytes_lines([bit_of(c)[0] for c in range(COLS)], 20) + [
          "ColMask"] + bytes_lines([bit_of(c)[1] for c in range(COLS)], 20) + [""]
    total = 0
    for i, name in enumerate(names()):
        data = table(name)
        total += len(data)
        t0.append(f"Pat{i}                            ; {name}")
        t0 += bytes_lines(data)
    n = len(names())
    t0 += ["", "PatLo   .byte " + ",".join(f"<Pat{i}" for i in range(n)),
           "PatHi   .byte " + ",".join(f">Pat{i}" for i in range(n))]
    open(f"{out}/tables0.inc", "w").write("\n".join(t0) + "\n")

    aswap = [((b << 1) & 0xEE) | ((b >> 4) & 1) | ((b & 1) << 4) for b in range(256)]
    t1 = ["; tables1.inc: made by tools/make_tables.py. Do not edit.", "",
          "; byte 0 of a row shifted for its neighbours across the wrap: every bit",
          "; moves up one, except that bits 0 and 4 change places",
          "ASwap"] + bytes_lines(aswap, 16) + ["",
          "RowOff1"] + bytes_lines([row_off(r) for r in range(ROWS + 1)]) + [""]
    open(f"{out}/tables1.inc", "w").write("\n".join(t1) + "\n")
    print(f"{len(PATTERNS)} patterns and a test card, {total} bytes of pattern data")


if __name__ == "__main__":
    main()
