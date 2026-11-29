#!/usr/bin/env python3
"""B3/S23 in high resolution: the grid's layout, the ROM tables, the
patterns, the status line's letters and the test card.

    python3 tools/make_tables.py src

writes src/tables.inc for the ROM that is always mapped, src/digits.inc for
slice 0 and src/patterns.inc for slice 1.

The grid is 96 columns by 80 rows in the cartridge's 1K of RAM, as twelve
column arrays of 80 bytes. Array k holds columns 8k to 8k+7, the leftmost
in bit 7, which is the order a sprite shows them. Row r is byte 79-r of
each array, so the kernel can count down.

Array k starts at (k // 3) * 256 + (k % 3) * 81. Three arrays to a page
of 256 means an index of 0 to 79 never crosses a page, so every read in
the kernel takes the same time. CommaVid's Video Life laid its RAM out
the same way in 1981, presumably for the same reason.

The status line is drawn the way the grid is: twelve arrays, here of 5
bytes, in a page of the cartridge's other RAM. Its letters are 3 pixels
wide and 5 rows tall, two to a byte.

The checkers import this file for the same layout.
"""
import os
import random
import sys

ROWS, COLS, NCOL = 80, 96, 12
TEXT_ROWS = 5
NAME_BYTES = 6                  # a pattern's name: 12 letters
SOUP = "soup"
# soup fills the middle of the grid: these arrays, and these quarters of each
SOUP_ARRAYS = range(2, 10)
SOUP_QUARTERS = (1, 2)

# The test card, as runs: (row, first column, how many, step)
RUNS = [(0, 0, 96, 1), (79, 0, 96, 1), (20, 0, 48, 2), (22, 1, 48, 2), (13, 0, 2, 95)]
RUNS += [(2 + k, 7 + 8 * k, 2, 1) for k in range(11)]           # where the arrays meet
RUNS += [(40 + k, 0, 1, 1) for k in range(10)]                  # the left edge
RUNS += [(40 + k, 95, 1, 1) for k in range(10)]                 # the right edge
RUNS += [(60 + k, 40 + k, 1, 1) for k in range(8)]              # a diagonal
CARD = {(r, c0 + i * step) for (r, c0, n, step) in RUNS for i in range(n)}
CARD_CURSOR = (30, 50)          # where the test card puts the cursor: row, column


def draw(*parts):
    out = set()
    for top, left, pic in parts:
        for r, line in enumerate(pic.strip("\n").split("\n")):
            for c, ch in enumerate(line):
                if ch == "#":
                    out.add((top + r, left + c))
    return out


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
GLIDER = """
.#.
..#
###
"""
LWSS = """
.####
#...#
....#
#..#.
"""
MWSS = """
.#####
#....#
.....#
#...#.
..#...
"""
HWSS = """
.######
#.....#
......#
#....#.
..##...
"""
PULSAR = """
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
"""
PENTADECATHLON = """
..#....#..
##.####.##
..#....#..
"""
# One row of 39 cells that grows for ever on an endless grid.
ROW = "########.#####...###......#######.#####"

START = draw((6, 6, GUN))               # what the ROM starts on

# (name on the status line, cells). SELECT steps through them in this order.
PATTERNS = [
    ("GLIDER GUN", START),
    ("ACORN", draw((38, 44, """
.#.....
...#...
##..###
"""))),
    ("R-PENTOMINO", draw((38, 46, """
.##
##.
.#.
"""))),
    ("SPACESHIPS", draw((8, 6, GLIDER), (24, 6, LWSS), (40, 6, MWSS), (56, 6, HWSS))),
    ("OSCILLATORS", draw((12, 20, PULSAR), (16, 60, PENTADECATHLON), (50, 22, "###"),
                         (49, 44, ".###\n###."), (48, 66, "##..\n##..\n..##\n..##"))),
    ("DIEHARD", draw((38, 44, """
......#.
##......
.#...###
"""))),
    ("INFINITE ROW", draw((40, 28, ROW))),
    ("SOUP", SOUP),
    ("BLANK", set()),
]

FONT = {
    " ": "000 000 000 000 000", "-": "000 000 111 000 000",
    "0": "111 101 101 101 111", "1": "010 110 010 010 111", "2": "111 001 111 100 111",
    "3": "111 001 111 001 111", "4": "101 101 111 001 001", "5": "111 100 111 001 111",
    "6": "111 100 111 101 111", "7": "111 001 001 001 001", "8": "111 101 111 101 111",
    "9": "111 101 111 001 111",
    "A": "010 101 111 101 101", "B": "110 101 110 101 110", "C": "011 100 100 100 011",
    "D": "110 101 101 101 110", "E": "111 100 110 100 111", "F": "111 100 110 100 100",
    "G": "011 100 101 101 011", "H": "101 101 111 101 101", "I": "111 010 010 010 111",
    "J": "001 001 001 101 010", "K": "101 101 110 101 101", "L": "100 100 100 100 111",
    "M": "101 111 111 101 101", "N": "110 101 101 101 101", "O": "010 101 101 101 010",
    "P": "110 101 110 100 100", "Q": "010 101 101 111 011", "R": "110 101 110 101 101",
    "S": "011 100 010 001 110", "T": "111 010 010 010 010", "U": "101 101 101 101 111",
    "V": "101 101 101 101 010", "W": "101 101 111 111 101", "X": "101 101 010 101 101",
    "Y": "101 101 010 010 010", "Z": "111 001 010 100 111",
}
BLANK_DIGIT = 10


def glyph(ch):
    """A letter's five rows, top first, each 0 to 7."""
    return [int(bits, 2) for bits in FONT[ch].split()]


def text_bytes(text, nbytes):
    """Text as the status line stores it: for each byte across, 5 bytes,
    the bottom row first. Two letters to a byte."""
    text = text.ljust(2 * nbytes)[:2 * nbytes]
    out = []
    for b in range(nbytes):
        left, right = glyph(text[2 * b]), glyph(text[2 * b + 1])
        for i in range(TEXT_ROWS):
            row = TEXT_ROWS - 1 - i
            out.append(left[row] << 5 | right[row] << 1)
    return out


def read_text(buf, nbytes=NCOL):
    """The other way: the status line's bytes -> text, with ? for no letter."""
    back = {tuple(glyph(ch)): ch for ch in FONT}
    out = ""
    for b in range(nbytes):
        rows = [buf[TEXT_ROWS * b + TEXT_ROWS - 1 - r] for r in range(TEXT_ROWS)]
        out += back.get(tuple(v >> 5 for v in rows), "?")
        out += back.get(tuple(v >> 1 & 7 for v in rows), "?")
    return out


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


NOISE = bytes(random.Random(1970).randrange(256) for _ in range(256))


def soup(first):
    """The soup the ROM makes when its noise index starts at `first`."""
    out = bytearray(1024)
    j = first
    for unit in range(4 * NCOL):
        k, q = unit >> 2, unit & 3
        if k in SOUP_ARRAYS and q in SOUP_QUARTERS:
            top = ROWS - 1 - 20 * q
            for x in range(19, -1, -1):             # the ROM fills its buffer from the top down
                out[col_off(k) + top - (19 - x)] = NOISE[j & 255]
                j += 1
    return unpack(out)


def byte_lines(values, per=16):
    return ["        .byte " + ",".join(f"${v:02X}" for v in values[i:i + per])
            for i in range(0, len(values), per)]


def main():
    out_dir = sys.argv[1]
    fixed = ["; tables.inc: made by tools/make_tables.py. Do not edit.", "",
             "; each column array's offset in the 1K of RAM",
             "OffLo   .byte " + ",".join(f"${col_off(k) & 255:02X}" for k in range(NCOL)),
             "OffHi   .byte " + ",".join(f"${col_off(k) >> 8:02X}" for k in range(NCOL)),
             "Mask8   .byte $80,$40,$20,$10,$08,$04,$02,$01"]
    open(os.path.join(out_dir, "tables.inc"), "w").write("\n".join(fixed) + "\n")

    font = ["; digits.inc: made by tools/make_tables.py. Do not edit.", "",
            "; The ten digits and a blank, 3 pixels wide. DigHn is buffer row n of a",
            "; digit in the left half of a byte, DigLn in the right half. Buffer row 0",
            "; is the bottom of the letter."]
    digits = [glyph(str(d)) for d in range(10)] + [glyph(" ")]
    for i in range(TEXT_ROWS):
        row = TEXT_ROWS - 1 - i
        font.append(f"DigH{i}   .byte " + ",".join(f"${g[row] << 5:02X}" for g in digits))
        font.append(f"DigL{i}   .byte " + ",".join(f"${g[row] << 1:02X}" for g in digits))
    open(os.path.join(out_dir, "digits.inc"), "w").write("\n".join(font) + "\n")

    pat = ["; patterns.inc: made by tools/make_tables.py. Do not edit.", "",
           f"NPAT    = {len(PATTERNS)}", "",
           "; where each pattern's runs are, its name, and whether it is soup"]
    pat.append("PatLo   .byte " + ",".join(f"<Pat{i}" for i in range(len(PATTERNS))))
    pat.append("PatHi   .byte " + ",".join(f">Pat{i}" for i in range(len(PATTERNS))))
    pat.append("NameLo  .byte " + ",".join(f"<Name{i}" for i in range(len(PATTERNS))))
    pat.append("NameHi  .byte " + ",".join(f">Name{i}" for i in range(len(PATTERNS))))
    pat.append("PatKind .byte " + ",".join("1" if cells == SOUP else "0" for _, cells in PATTERNS))
    pat += ["", "; runs: row, first column, how many, step. $FF ends a pattern."]
    for i, (name, cells) in enumerate(PATTERNS):
        pat.append(f"Pat{i}                            ; {name.lower()}")
        if i == 0:
            pat.append("        IFCONST CARD")
            pat += ["        .byte " + ",".join(str(v) for v in run) for run in RUNS]
            pat.append("        ELSE")
        for run in ([] if cells == SOUP else runs_of(cells)):
            pat.append("        .byte " + ",".join(str(v) for v in run))
        if i == 0:
            pat.append("        ENDIF")
        pat.append("        .byte $FF")
    pat += ["", "; names, as the status line stores them"]
    for i, (name, _) in enumerate(PATTERNS):
        pat.append(f"Name{i}")
        if i == 0:
            pat.append("        IFCONST CARD")
            pat += byte_lines(text_bytes("", NAME_BYTES), 15)
            pat.append("        ELSE")
        pat += byte_lines(text_bytes(name, NAME_BYTES), 15)
        if i == 0:
            pat.append("        ENDIF")
    pat += ["", "; 256 bytes of noise for the soup", "Noise"] + byte_lines(list(NOISE))
    open(os.path.join(out_dir, "patterns.inc"), "w").write("\n".join(pat) + "\n")
    cells = sum(len(c) for _, c in PATTERNS if c != SOUP)
    print(f"{len(PATTERNS)} patterns, {cells} cells; {len(CARD)} cells in the test card")


if __name__ == "__main__":
    main()
