#!/usr/bin/env python3
"""Run the two-colour engine on a cycle-exact 6507 and check it against Python.

Usage: measure_immigration.py <immigration.bin> <immigration.sym>

`make` in this folder assembles the engine and runs this.
"""
import os
import random
import sys

rom_path, sym_path = sys.argv[1:3]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "tools"))
import vcs  # noqa: E402

ROWS, COLS, W = 20, 16, 2
LINE = 76
RED, BLUE = "r", "b"


def bit_of(col):
    """(byte in the row, mask): PF2 left then PF2 right, reflected."""
    byte, k = divmod(col, 8)
    return byte, (1 << k) if byte == 0 else (0x80 >> k)


def pack(cells, colour):
    out = bytearray(ROWS * W)
    for (r, c), v in cells.items():
        if v == colour:
            byte, mask = bit_of(c)
            out[r * W + byte] |= mask
    return out


def unpack(red, blue):
    cells = {}
    for r in range(ROWS):
        for c in range(COLS):
            byte, mask = bit_of(c)
            is_red, is_blue = red[r * W + byte] & mask, blue[r * W + byte] & mask
            if is_red and is_blue:
                raise SystemExit(f"cell {r},{c} is both colours")
            if is_red or is_blue:
                cells[(r, c)] = RED if is_red else BLUE
    return cells


def reference(cells, walls):
    """One generation of Immigration on 16 x 20."""
    around = {}
    for (r, c), v in cells.items():
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    rr, cc = r + dr, c + dc
                    if walls:
                        if not (0 <= rr < ROWS and 0 <= cc < COLS):
                            continue
                    else:
                        rr, cc = rr % ROWS, cc % COLS
                    around.setdefault((rr, cc), []).append(v)
    out = {}
    for k, parents in around.items():
        if k in cells:
            if len(parents) in (2, 3):
                out[k] = cells[k]
        elif len(parents) == 3:
            out[k] = RED if parents.count(RED) >= 2 else BLUE
    return out


rom = open(rom_path, "rb").read()
sym = vcs.symbols(sym_path)
R0, B0 = sym["red"] & 0x7F, sym["blue"] & 0x7F
N = ROWS * W


def run_generation(cells, walls):
    m = vcs.Machine(rom)
    m.set_inputs(left_a=walls)
    m.ram[R0:R0 + N] = pack(cells, RED)
    m.ram[B0:B0 + N] = pack(cells, BLUE)
    m.sp = 0xFF
    m.pc = sym["entry"]
    start, low, n = m.clk, m.sp, 0
    while m.pc != sym["done"]:
        m.step()
        low = min(low, m.sp)
        n += 1
        if n > 200000:
            raise SystemExit("engine did not return")
    if m.bad_writes:
        raise SystemExit(f"write outside RAM: {m.bad_writes[:3]}")
    return unpack(m.ram[R0:R0 + N], m.ram[B0:B0 + N]), m.clk - start, low


GLIDER = {(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)}
q = random.Random(1971)
tests = [("empty", {}, 2),
         ("all red", {(r, c): RED for r in range(ROWS) for c in range(COLS)}, 2),
         ("all blue", {(r, c): BLUE for r in range(ROWS) for c in range(COLS)}, 2)]
for dr, dc, tag in ((1, 1, "SE"), (1, -1, "SW"), (-1, 1, "NE"), (-1, -1, "NW")):
    for colour in (RED, BLUE):
        g = {((r * dr) % ROWS, (c * dc) % COLS): colour for (r, c) in GLIDER}
        tests.append((f"{colour} glider {tag}", g, 100))
two = {(r, c): RED for (r, c) in GLIDER}
two.update({((r * -1 + 12) % ROWS, (c * -1 + 12) % COLS): BLUE for (r, c) in GLIDER})
tests.append(("a red glider meets a blue one", two, 120))
for i in range(16):
    density = q.choice((0.15, 0.3, 0.5, 0.7))
    share = q.choice((0.2, 0.5, 0.8))
    soup = {(r, c): (RED if q.random() < share else BLUE)
            for r in range(ROWS) for c in range(COLS) if q.random() < density}
    tests.append((f"soup {i}", soup, 60))


def report(walls):
    lo = hi = None
    total, deepest, births = 0, 0xFF, 0
    for name, cells, gens in tests:
        for g in range(gens):
            want = reference(cells, walls)
            got, cyc, low = run_generation(cells, walls)
            if got != want:
                raise SystemExit(f"{name}: generation {g + 1} differs from the reference")
            births += sum(1 for k in got if k not in cells)
            lo = cyc if lo is None else min(lo, cyc)
            hi = cyc if hi is None else max(hi, cyc)
            deepest = min(deepest, low)
            cells = got
        total += gens
    print(f"--- edges {'are walls' if walls else 'wrap'} ---")
    print(f"generations checked against the reference: {total}, all equal, {births} births coloured")
    print(f"cycles per generation: {lo} to {hi}")
    print(f"cycles per cell: {hi / (ROWS * COLS):.1f}")
    print(f"stack bytes used: {0xFF - deepest}")
    half = hi / (ROWS * W)
    print(f"cycles per byte of a row: {half:.0f}  ({half / LINE:.1f} scanlines)")
    # whole bytes per window, 2 scanlines of each window kept for housekeeping
    per_frame = sum(int((n - 2) * LINE // half) for n in (37, 30))
    frames = -(-ROWS * W // per_frame)
    print(f"NTSC, 37 lines of vertical blank and 30 of overscan: {per_frame} bytes a frame, "
          f"{frames} frames a generation, {60 / frames:.1f} generations a second")


report(walls=False)
report(walls=True)
