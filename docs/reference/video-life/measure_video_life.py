#!/usr/bin/env python3
"""Measure how CommaVid's Video Life draws its grid, by running its ROM.

Usage: measure_video_life.py <Video Life.bin>

The ROM is not in this repository. It is a 2,048-byte image of a commercial
cartridge from 1981 or 1982, and you need your own copy.

The cartridge is in CommaVid's format: 2K of ROM at $1800-$1FFF, and 1K of
RAM that is read at $1000-$13FF and written at $1400-$17FF. This adds that
RAM to shared/tools/vcs.py, runs the ROM from power-on, and watches two
frames: which TIA registers each scanline writes, which bytes of cartridge
RAM each scanline reads, and how the two sprites are positioned.
"""
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared", "tools"))
import vcs  # noqa: E402

GRAPHICS = {0x0D: "PF0", 0x0E: "PF1", 0x0F: "PF2", 0x1B: "GRP0", 0x1C: "GRP1"}
SETUP = {0x04: "NUSIZ0", 0x05: "NUSIZ1", 0x10: "RESP0", 0x11: "RESP1", 0x20: "HMP0", 0x21: "HMP1", 0x2A: "HMOVE"}


class CommaVid(vcs.Machine):
    def __init__(self, rom2k):
        super().__init__(bytes(2048) + bytes(rom2k))
        self.cart_ram = bytearray(1024)
        self.reads = []                 # (scanline, address) while watching
        self.watch = False

    def read(self, addr):
        a = addr & 0x1FFF
        if 0x1000 <= a < 0x1400:
            if self.watch:
                self.reads.append((self.line(), a & 0x3FF))
            return self.cart_ram[a & 0x3FF]
        return super().read(addr)

    def write(self, addr, v):
        a = addr & 0x1FFF
        if 0x1400 <= a < 0x1800:
            self.cart_ram[a & 0x3FF] = v
            return
        super().write(addr, v)


rom = open(sys.argv[1], "rb").read()
print(f"ROM: {len(rom)} bytes")
if len(rom) != 2048:
    raise SystemExit("expected a 2,048-byte image")
m = CommaVid(rom)
while len(m.vsync_lines) < 200:         # past the power-on sweep
    m.step()

columns = []
for k in range(2):
    m.reads.clear()
    m.writes.clear()
    m.watch = m.logging = True
    start, first = len(m.vsync_lines), m.line()
    while len(m.vsync_lines) == start:
        m.step()
    m.watch = m.logging = False
    lines = m.vsync_lines[-1] - m.vsync_lines[-2]

    per_line = defaultdict(list)
    for (line, landing, reg, value, pc) in m.writes:
        if reg in GRAPHICS:
            per_line[line].append(GRAPHICS[reg])
    kernel = Counter(tuple(v) for v in per_line.values()).most_common(1)[0]

    by_line = defaultdict(list)
    for line, a in m.reads:
        by_line[line].append(a)
    drawn = [line for line, v in per_line.items() if tuple(v) == kernel[0]]
    # the simulation also reads the grid during vertical blank: keep the kernel's reads only
    six = {line: v for line, v in by_line.items() if len(v) == 6 and min(drawn) - 1 <= line <= max(drawn)}
    top, bottom = six[min(six)], six[max(six)]
    rows = len({tuple(v) for v in six.values()})
    moves = sum(1 for (line, landing, reg, value, pc) in m.writes if reg == 0x2A)
    nusiz = sorted({value for (line, landing, reg, value, pc) in m.writes if reg in (0x04, 0x05)})
    columns += top

    print(f"frame {k}: {lines} scanlines")
    print(f"  {kernel[1]} scanlines write: {' '.join(kernel[0])}")
    print(f"  {len(six)} scanlines read six bytes of cartridge RAM, in {rows} different sets: {len(six) // rows} scanlines a row")
    print(f"  top row reads bytes {top}, bottom row reads {bottom}")
    print(f"  HMOVE strobes: {moves}. NUSIZ values written: {[f'{v:02X}' for v in nusiz]}")

columns.sort()
print(f"column arrays, left to right: {columns}")
print(f"grid: {len(columns) * 8} columns by {rows} rows, {len(columns) * 8 * rows} cells, in {len(columns) * rows} bytes")
print("each frame draws half of the columns, so each cell is lit every other frame")
