#!/usr/bin/env python3
"""Run the engine spike on a cycle-exact 6507 and check it against Python.

Usage: measure.py <engine.bin> <engine.sym>

`make` in this folder assembles the engine and runs this. The 6507 is
shared/tools/vcs.py, which stops at any undocumented opcode and at any
write outside RAM.
"""
import os
import random
import sys

rom_path, sym_path = sys.argv[1:3]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "tools"))
import vcs  # noqa: E402

ROWS, COLS, W = 18, 32, 4
LINE = 76


def bit_of(col):
    """(byte in the row, mask) for a column, in reflected playfield order."""
    byte, k = divmod(col, 8)
    return byte, (0x80 >> k) if byte % 2 == 0 else (1 << k)


def pack(cells):
    out = bytearray(ROWS * W)
    for (r, c) in cells:
        byte, mask = bit_of(c)
        out[r * W + byte] |= mask
    return out


def unpack(buf):
    cells = set()
    for r in range(ROWS):
        for c in range(COLS):
            byte, mask = bit_of(c)
            if buf[r * W + byte] & mask:
                cells.add((r, c))
    return cells


def reference(cells, walls):
    """One generation of B3/S23 on 32 x 18. Edges wrap, or are walls."""
    count = {}
    for (r, c) in cells:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    rr, cc = r + dr, c + dc
                    if walls:
                        if not (0 <= rr < ROWS and 0 <= cc < COLS):
                            continue
                    else:
                        rr, cc = rr % ROWS, cc % COLS
                    count[(rr, cc)] = count.get((rr, cc), 0) + 1
    return {k for k, n in count.items() if n == 3 or (n == 2 and k in cells)}


rom = open(rom_path, "rb").read()
sym = vcs.symbols(sym_path)
GRID = sym["grid"] & 0x7F


def run_generation(cells, walls):
    """-> (new cells, CPU cycles, lowest stack pointer)."""
    m = vcs.Machine(rom)
    m.set_inputs(left_a=walls)
    m.ram[GRID:GRID + ROWS * W] = pack(cells)
    m.sp = 0xFF
    m.pc = sym["entry"]
    start = m.clk
    low = m.sp
    n = 0
    while m.pc != sym["done"]:
        m.step()
        low = min(low, m.sp)
        n += 1
        if n > 100000:
            raise SystemExit("engine did not return")
    if m.bad_writes:
        raise SystemExit(f"write outside RAM: {m.bad_writes[:3]}")
    return unpack(m.ram[GRID:GRID + ROWS * W]), m.clk - start, low


def soak(name, cells, gens, walls):
    worst = best = None
    for g in range(gens):
        want = reference(cells, walls)
        got, cyc, low = run_generation(cells, walls)
        if got != want:
            raise SystemExit(f"{name}: generation {g + 1} differs from the reference")
        worst = cyc if worst is None else max(worst, cyc)
        best = cyc if best is None else min(best, cyc)
        cells = got
    return best, worst, low


GLIDER = {(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)}
tests = [("empty", set(), 3), ("full", {(r, c) for r in range(ROWS) for c in range(COLS)}, 3)]
for dr, dc, tag in ((1, 1, "SE"), (1, -1, "SW"), (-1, 1, "NE"), (-1, -1, "NW")):
    g = {((r * dr) % ROWS, (c * dc) % COLS) for (r, c) in GLIDER}
    tests.append((f"glider {tag}, 300 generations, four laps of the torus", g, 300))
q = random.Random(2600)
for i in range(20):
    density = q.choice((0.1, 0.3, 0.5, 0.7))
    soup = {(r, c) for r in range(ROWS) for c in range(COLS) if q.random() < density}
    tests.append((f"soup {i} at {density}", soup, 100))

def report(walls):
    lo = hi = None
    total = 0
    deepest = 0xFF
    for name, cells, gens in tests:
        b, w, low = soak(name, cells, gens, walls)
        total += gens
        lo = b if lo is None else min(lo, b)
        hi = w if hi is None else max(hi, w)
        deepest = min(deepest, low)
    print(f"--- edges {'are walls' if walls else 'wrap'} ---")
    print(f"generations checked against the reference: {total}, all equal")
    print(f"cycles per generation: {lo} to {hi}")
    print(f"cycles per cell: {hi / (ROWS * COLS):.1f}")
    print(f"stack bytes used: {0xFF - deepest}")
    row = hi / ROWS
    print(f"cycles per row, average: {row:.0f}  ({row / LINE:.1f} scanlines)")
    for label, lines in (("NTSC, 37 lines of vertical blank and 30 of overscan", (37, 30)),
                         ("NTSC, the same plus 20 spare lines under a 162-line grid", (37, 30, 20))):
        # whole rows per window, 2 scanlines of each window kept for housekeeping
        rows_per_frame = sum(int((n - 2) * LINE // row) for n in lines)
        frames = -(-ROWS // rows_per_frame)
        print(f"{label}: {rows_per_frame} rows a frame, {frames} frames a generation, "
              f"{60 / frames:.0f} generations a second, {ROWS * COLS * 60 // frames} cells a second")


report(walls=False)
report(walls=True)
