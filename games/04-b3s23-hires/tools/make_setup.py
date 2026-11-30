#!/usr/bin/env python3
"""The settings screen: its sliders, their words, and its own copy of the
shared strip.

    python3 tools/make_setup.py src ../../shared

writes src/setuptab.inc, src/setupstrip.inc and src/setupfont.inc, all for
slice 4.

A row of the screen is six characters. A slider's row is its name and its
value. RULE has no name in its row: its values are the rules' names. The
checkers import this file for the sliders and their values.
"""
import sys

import make_duel

# name, the values' words, the values. A slider's setting is an index.
SLIDERS = [
    ("GEN", ["---", "100", "200", "300", "500", "800"], [None, 100, 200, 300, 500, 800]),
    ("CELL", [" 5", " 6", " 8", "10", "12", "15", "20"], [5, 6, 8, 10, 12, 15, 20]),
    ("DROP ", [str(d) for d in range(10)], list(range(10))),
    ("", [" LIFE ", " MAZE ", "CITIES", "CORAL ", "NIGHT ", "SEEDS "], ["B3/S23", "B3/S12345", "B45678/S2345",
                                                                      "B3/S45678", "B3678/S34678", "B2/S"]),
    ("SWAP", ["--", "ON"], [False, True]),
    ("HUE", ["---", "100", "500", "1K "], [None, 100, 500, 1000]),
]
RULE = 3                        # the slider that is the 40 by 38 game's rule
SWAP, HUE = 4, 5                # the second joystick changes the rule; the Life games' colour
DEFAULTS = [0, 3, 3, 0, 1, 0]   # no limit, 10 cells, 3 drops, Life, the rule changeable, colour by rule
LAST = " DONE "
ROWS = len(SLIDERS) + 1
# scanlines of a frame on which the paddle is asked: 14 above the rows, 11
# in each row of 26, and the rest of the 206 but the first
POLLED = 14 + ROWS * 11 + (206 - 1 - 14 - ROWS * 26)
# How long each slider's bar is, out of 8, for each value.
FILLS = [[0, 2, 3, 5, 6, 8], [1, 2, 3, 4, 6, 7, 8], [0, 1, 2, 3, 4, 5, 6, 7, 8, 8], [1, 2, 4, 5, 7, 8], [0, 8], [0, 3, 5, 8]]

# The strip's font has the digits at 0-9, a blank at 10 and a pip at 11.
# These follow, in src/setup.inc. O is the 0 and S the 5.
CODES = {**{str(d): d for d in range(10)}, " ": 10, "-": 12, "G": 13, "E": 14, "N": 15, "C": 16, "L": 17,
         "D": 18, "R": 19, "O": 0, "P": 20, "I": 21, "F": 22, "M": 23, "A": 24, "T": 25, "H": 26, "Z": 27,
         "U": 28, "W": 29, "K": 30, "S": 5}


def lo(ch):
    return f"<(SFont+{5 * CODES[ch]})"


def row_text(row, settings):
    """The six characters of a row, with the sliders at `settings`."""
    if row == len(SLIDERS):
        return LAST
    name, words, _ = SLIDERS[row]
    return name + words[settings[row]]


def main():
    out, shared = sys.argv[1], sys.argv[2]
    t = ["; setuptab.inc: made by tools/make_setup.py. Do not edit.", "",
         f"SROWS = {ROWS}", f"SPOLLED = {POLLED}", "",
         f"; the {ROWS} rows as they start: six characters each, as the low bytes of their glyphs' addresses"]
    for r in range(ROWS):
        text = row_text(r, DEFAULTS)
        assert len(text) == 6, text
        t.append(("STemplate" if r == 0 else "        ") + " .byte " + ",".join(lo(ch) for ch in text) + f"   ; {text}")
    t += ["", "; each slider: its greatest value, and how many of the polled lines one step of the dial is"]
    t.append("SMax    .byte " + ",".join(str(len(v) - 1) for _, _, v in SLIDERS))
    t.append("SStep   .byte " + ",".join(str(POLLED // len(v)) for _, _, v in SLIDERS))
    t += ["", "; where each slider's value goes in its row, how many characters, and where its words start below"]
    t.append("SValAt  .byte " + ",".join(str(6 * r + len(n)) for r, (n, _, _) in enumerate(SLIDERS)))
    t.append("SValLen .byte " + ",".join(str(6 - len(n)) for n, _, _ in SLIDERS))
    starts, words = [], []
    for name, ws, _ in SLIDERS:
        starts.append(len(words))
        for w in ws:
            assert len(w) == 6 - len(name), (name, w)
            words += [lo(ch) for ch in w]
    t.append("SWordAt .byte " + ",".join(map(str, starts)))
    t.append("SWords")
    for k in range(0, len(words), 6):
        t.append("        .byte " + ",".join(words[k:k + 6]))
    assert len(words) < 256
    t += ["", "; each slider's bar, out of 8, for each value: where each slider's start, then the lengths as PF2 bytes"]
    fstarts, fills = [], []
    for f in FILLS:
        fstarts.append(len(fills))
        fills += f
    t.append("SFillAt .byte " + ",".join(map(str, fstarts)))
    t.append("SFills  .byte " + ",".join(f"${(0xFF00 >> f) & 0xFF:02X}" for f in fills))
    open(f"{out}/setuptab.inc", "w").write("\n".join(t) + "\n")
    open(f"{out}/setupstrip.inc", "w").write("\n".join(
        make_duel.strip_copy(shared, "S", "setupstrip.inc", ("text48.inc",))) + "\n")
    open(f"{out}/setupfont.inc", "w").write("\n".join(
        make_duel.strip_copy(shared, "S", "setupfont.inc", ("font.inc",))) + "\n")
    print(f"the settings screen: {len(SLIDERS)} sliders, {len(words)} bytes of words")


if __name__ == "__main__":
    main()
