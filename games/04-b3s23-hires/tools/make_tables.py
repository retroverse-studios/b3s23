#!/usr/bin/env python3
"""B3/S23 in high resolution: the grid's layout, the ROM tables, the test card.

    python3 tools/make_tables.py src/tables.inc

The grid is 96 columns by 80 rows in the cartridge's 1K of RAM, as twelve
column arrays of 80 bytes. Array k holds columns 8k to 8k+7, the leftmost
in bit 7, which is the order a sprite shows them. Row r is byte 79-r of
each array, so the kernel can count down.

Array k starts at (k // 3) * 256 + (k % 3) * 81. Three arrays to a page
of 256 means an index of 0 to 79 never crosses a page, so every read in
the kernel takes the same time. CommaVid's Video Life laid its RAM out
the same way in 1981, presumably for the same reason.

The checkers import this file for the same layout.
"""
import sys

ROWS, COLS, NCOL = 80, 96, 12

# The test card, as runs: (row, first column, how many, step)
RUNS = [(0, 0, 96, 1), (79, 0, 96, 1), (20, 0, 48, 2), (22, 1, 48, 2), (13, 0, 2, 95)]
RUNS += [(2 + k, 7 + 8 * k, 2, 1) for k in range(11)]           # where the arrays meet
RUNS += [(40 + k, 0, 1, 1) for k in range(10)]                  # the left edge
RUNS += [(40 + k, 95, 1, 1) for k in range(10)]                 # the right edge
RUNS += [(60 + k, 40 + k, 1, 1) for k in range(8)]              # a diagonal
CARD = {(r, c0 + i * step) for (r, c0, n, step) in RUNS for i in range(n)}


GUN = """
........................#...........
......................#.#...........
............##......##............##
...........#...#....##............##
##........#.....#...##..............
##........#...#.##....#.#...........
..........#.....#.......#...........
...........#...#....................
............##......................
"""


def draw(top, left, pic):
    return {(top + r, left + c) for r, line in enumerate(pic.strip("\n").split("\n"))
            for c, ch in enumerate(line) if ch == "#"}


START = draw(6, 6, GUN)                 # what the ROM starts on


def runs_of(cells):
    """Cells as runs along rows: (row, first column, how many, 1)."""
    out = []
    for r in sorted({r for r, _ in cells}):
        cs = sorted(c for rr, c in cells if rr == r)
        i = 0
        while i < len(cs):
            j = i
            while j + 1 < len(cs) and cs[j + 1] == cs[j] + 1:
                j += 1
            out.append((r, cs[i], j - i + 1, 1))
            i = j + 1
    return out


def col_off(k):
    return (k // 3) * 256 + (k % 3) * 81


def addr(r, c):
    """(offset in the 1K of RAM, mask) for a cell."""
    return col_off(c >> 3) + (ROWS - 1 - r), 0x80 >> (c & 7)


def pack(cells):
    out = bytearray(1024)
    for (r, c) in cells:
        o, m = addr(r, c)
        out[o] |= m
    return out


def unpack(buf):
    out = set()
    for r in range(ROWS):
        for c in range(COLS):
            o, m = addr(r, c)
            if buf[o] & m:
                out.add((r, c))
    return out


def main():
    lines = ["; tables.inc: made by tools/make_tables.py. Do not edit.", "",
             "; each column array's offset in the 1K of RAM",
             "OffLo   .byte " + ",".join(f"${col_off(k) & 255:02X}" for k in range(NCOL)),
             "OffHi   .byte " + ",".join(f"${col_off(k) >> 8:02X}" for k in range(NCOL)),
             "Mask8   .byte $80,$40,$20,$10,$08,$04,$02,$01", "",
             "; the starting picture: row, first column, how many, step. $FF ends it.",
             "; The test card if CARD is defined, else the glider gun",
             "Runs", "        IFCONST CARD"]
    for run in RUNS:
        lines.append("        .byte " + ",".join(str(v) for v in run))
    lines.append("        ELSE")
    for run in runs_of(START):
        lines.append("        .byte " + ",".join(str(v) for v in run))
    lines.append("        ENDIF")
    lines.append("        .byte $FF")
    open(sys.argv[1], "w").write("\n".join(lines) + "\n")
    print(f"{len(RUNS)} runs, {len(CARD)} cells in the test card")


if __name__ == "__main__":
    main()
