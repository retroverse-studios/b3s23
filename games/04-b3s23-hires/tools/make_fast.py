#!/usr/bin/env python3
"""The title and the 40 by 38 game: the grid's layout, the ROM tables and
the patterns.

    python3 tools/make_fast.py src

writes src/fast2.inc, src/fast3.inc and src/fast4.inc, one for each of
the three slices that game is in.

The grid is 40 columns by 38 rows, 5 bytes a row, in the order the
reflected playfield wants them:

    byte 0   PF0 for both halves. Bits 4-7 are columns 0-3, leftmost in
             bit 4. Bits 3-0 are columns 36-39, leftmost in bit 3: the
             kernel shifts them up four places for the right half.
    byte 1   PF1 left, columns 4-11, leftmost in bit 7
    byte 2   PF2 left, columns 12-19, leftmost in bit 0
    byte 3   PF2 right, columns 20-27, leftmost in bit 7
    byte 4   PF1 right, columns 28-35, leftmost in bit 0

It lives in RAM page 1, from offset 3, bottom row first: row r is at
3 + 5*(37-r). The ghost row, "row 38", follows the grid at 3 + 190.

The kernel has no time to compare its index with anything, so it counts
down by 5 and stops when the index goes below zero. An index that starts
above 127 is below zero already, so the kernel draws the grid in two
loops: rows 0-24 from a base 65 bytes up, then rows 25-37. In both, a
row's index is 3 more than its offset from the base, because the kernel
reads a row's first byte after stepping the index down by 3.

The checkers import this file for the same layout.
"""
import sys

ROWS, COLS, W = 38, 40, 5
TOPROWS = 25                    # rows 0-24 are the kernel's first loop
GRID = 3                        # the grid's offset in its RAM page
GHOST = 5 * ROWS                # the ghost row's offset from the grid
SOUP_SPLIT = 95                 # soup: the loader fills from here up first, then the rest
SOUP = "soup"
TESTCARD = "testcard"

GLYPHS = {
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
}

# The title's menu, top to bottom: five characters each. A line of the
# menu is six: the first is blank, or an arrow on the line that is chosen.
GAMES = ["96X80", "40X38", "DUEL ", "QUAD ", "SETUP"]
# The slice each line's program starts in, or None for the one this slice is.
# QUAD is the four-colour game, in slice 1. SETUP is the settings screen, in slice 4.
GAME_SLICES = [0, None, 5, 1, 4]
# S is drawn with the 5's glyph.
GLYPH_CODES = {**{str(d): d for d in range(10)}, " ": 10, "X": 12, "D": 14, "U": 15, "E": 16, "L": 17,
               "T": 18, "P": 19, "S": 5, "Q": 20, "A": 21}
# The settings screen's first slider: how many generations a game runs.
# None is no limit.
LIMITS = [None, 100, 200, 300, 500, 800]
LINES = len(GAMES)              # the menu's lines
MENU_ROWS = 19                  # the title shows rows 0-18 of the grid, and the menu below them
LOGO_TOP = 3                    # the logo's first row


def logo():
    """B3/S23 in cells: each glyph 5 wide and 7 tall, every row doubled."""
    out = set()
    for i, ch in enumerate("B3/S23"):
        for r, line in enumerate(GLYPHS[ch]):
            for c, v in enumerate(line):
                if v == "#":
                    out.add((LOGO_TOP + 2 * r, 2 + 6 * i + c))
                    out.add((LOGO_TOP + 1 + 2 * r, 2 + 6 * i + c))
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
    0: range(40),               # the whole width
    2: [3, 4], 3: [11, 12], 4: [19, 20], 5: [27, 28], 6: [35, 36],   # where the bytes meet
    7: [0, 39],                 # the outer edges, both in byte 0
    9: [0], 10: [1], 11: [2], 12: [3], 13: [36], 14: [37], 15: [38], 16: [39],
    18: range(0, 40, 2),
    24: range(0, 20),           # the last row of the kernel's first loop
    25: range(20, 40),          # the first row of its second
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
    """The row's offset from the grid. Row 38 is the ghost."""
    return 5 * (ROWS - 1 - r) if r < ROWS else GHOST


def kernel_x(r):
    """The kernel's index while it draws row r."""
    return 3 + 5 * ((TOPROWS if r < TOPROWS else ROWS) - 1 - r)


def row_bytes(cellset, r):
    out = bytearray(W)
    for (rr, c) in cellset:
        if rr == r:
            byte, mask = bit_of(c)
            out[byte] |= mask
    return out


def unpack(page):
    """The cells in a copy of the grid's RAM page."""
    out = set()
    for r in range(ROWS):
        o = GRID + row_off(r)
        for c in range(COLS):
            byte, mask = bit_of(c)
            if page[o + byte] & mask:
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


HEAD = "; {}: made by tools/make_fast.py. Do not edit."


def main():
    out = sys.argv[1]
    offs = [row_off(r) for r in range(ROWS + 1)]

    t2 = [HEAD.format("fast2.inc"), "",
          f"FNGAMES = {len(GAMES)}", "",
          "; a row's offset from the grid",
          "FRowOff2"] + bytes_lines(offs) + [
          "; the kernel's index while it draws a row",
          "FRowK"] + bytes_lines([kernel_x(r) for r in range(ROWS)]) + [
          "; a column's byte in its row, and its mask",
          "FColByte"] + bytes_lines([bit_of(c)[0] for c in range(COLS)], 20) + [
          "FColMask"] + bytes_lines([bit_of(c)[1] for c in range(COLS)], 20) + [
          "; the menu's lines, six characters each, as the low bytes of their glyphs' addresses",
          "FGameWord"]
    for g in GAMES:
        assert len(g) == 5
        t2.append("        .byte " + ",".join(f"<(Font+{5 * GLYPH_CODES[ch]})" for ch in " " + g) + f"     ; {g}")
    t2 += ["; where each line leads: 0 for this program, or its program's first slice and one",
           "FGameSlice .byte " + ",".join("0" if sl is None else str(sl + 1) for sl in GAME_SLICES),
           "; and back: the menu's line for the slice a program left from",
           "FFromLine .byte " + ",".join(str(GAME_SLICES.index(sl)) if sl in GAME_SLICES else "0" for sl in range(7))]
    open(f"{out}/fast2.inc", "w").write("\n".join(t2) + "\n")

    aswap = [((b << 1) & 0xEE) | ((b >> 4) & 1) | ((b & 1) << 4) for b in range(256)]
    t3 = [HEAD.format("fast3.inc"), "",
          "; byte 0 of a row shifted for its neighbours across the wrap: every bit",
          "; moves up one, except that bits 0 and 4 change places",
          "FASwap"] + bytes_lines(aswap, 16) + ["",
          "; a row's offset from the grid. Row 38 is the ghost row",
          "FRowOff3"] + bytes_lines(offs) + [""]
    open(f"{out}/fast3.inc", "w").write("\n".join(t3) + "\n")

    t4 = [HEAD.format("fast4.inc"), "",
          f"FNPAT = {len(PATTERNS)}", "",
          "FRowOff4"] + bytes_lines(offs[:ROWS]) + [""]
    total = 0
    for i, name in enumerate(names()):
        data = table(name)
        total += len(data)
        t4.append(f"FPat{i}                           ; {name}")
        t4 += bytes_lines(data)
    n = len(names())
    t4 += ["", "FPatLo  .byte " + ",".join(f"<FPat{i}" for i in range(n)),
           "FPatHi  .byte " + ",".join(f">FPat{i}" for i in range(n))]
    open(f"{out}/fast4.inc", "w").write("\n".join(t4) + "\n")
    print(f"the 40 by 38 game: {len(PATTERNS)} patterns and a test card, {total} bytes of pattern data")


if __name__ == "__main__":
    main()
