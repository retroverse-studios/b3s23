#!/usr/bin/env python3
"""Draw what each display mode covers on a television.

Usage: draw_modes.py <out.png>

Each panel is the 160 colour clocks by 192 scanlines a 2600 game normally
uses. A colour clock is drawn 12/7 as wide as a scanline is tall, which is
the NTSC shape. Every grid runs the same rule from a random field for 60
generations on its own torus, so the panels show typical Life, not the
same picture.

The red and blue panel draws solid cells. On a television each of those
cells is lit on alternate scanlines, so it looks dimmer than this.
"""
import random
import sys
from PIL import Image, ImageDraw, ImageFont

SX, SY = 12, 7                    # sub-pixels per colour clock and per scanline
DOWN = 3                          # then shrink by this
BG, FRAME, CELL, DIM, INK, SOFT = (8, 10, 14), (40, 46, 56), (236, 176, 64), (150, 112, 44), (232, 232, 226), (150, 156, 166)
REDC, BLUEC = (214, 84, 72), (84, 132, 232)

# name, columns, rows, clocks per cell, lines per cell, RAM for one plane, note
MODES = [
    ("The 2013 program", 32, 16, 4, 8, "64 bytes, Superchip", "playfield, 512 cells"),
    ("Plain 4K, measured", 32, 18, 4, 9, "72 bytes, no chip", "playfield, 576 cells"),
    ("Red v Blue, plain 4K, measured", 16, 20, 4, 8, "80 bytes, no chip", "playfield, 320 cells"),
    ("40-column playfield", 40, 21, 4, 9, "126 bytes, Superchip", "playfield, 840 cells"),
    ("48-pixel sprite window", 48, 48, 1, 2, "288 bytes, 1K of cartridge RAM", "sprites, 2,304 cells"),
    ("Video Life: 96 pixels, flicker", 96, 80, 1, 2, "960 bytes, 1K of cartridge RAM", "sprites, 7,680 cells"),
]


def life(cols, rows, gens, seed):
    q = random.Random(seed)
    g = {(r, c) for r in range(rows) for c in range(cols) if q.random() < 0.35}
    for _ in range(gens):
        n = {}
        for (r, c) in g:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr or dc:
                        k = ((r + dr) % rows, (c + dc) % cols)
                        n[k] = n.get(k, 0) + 1
        g = {k for k, v in n.items() if v == 3 or (v == 2 and k in g)}
    return g


def immigration(cols, rows, gens, seed):
    """Two colours. A birth takes the colour most of its three parents have."""
    q = random.Random(seed)
    g = {(r, c): ("r" if c < cols // 2 else "b")
         for r in range(rows) for c in range(cols) if q.random() < 0.4}
    for _ in range(gens):
        n = {}
        for (r, c), v in g.items():
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr or dc:
                        n.setdefault(((r + dr) % rows, (c + dc) % cols), []).append(v)
        nxt = {}
        for k, par in n.items():
            if k in g:
                if len(par) in (2, 3):
                    nxt[k] = g[k]
            elif len(par) == 3:
                nxt[k] = "r" if par.count("r") >= 2 else "b"
        g = nxt
    return g


def panel(mode, seed):
    name, cols, rows, cw, ch, ram, note = mode
    im = Image.new("RGB", (160 * SX, 192 * SY), BG)
    d = ImageDraw.Draw(im)
    x0 = (160 - cols * cw) // 2
    y0 = (192 - rows * ch) // 2
    d.rectangle([x0 * SX - 3, y0 * SY - 3, (x0 + cols * cw) * SX + 2, (y0 + rows * ch) * SY + 2], outline=FRAME, width=3)
    gap = 1 if cw > 1 else 0          # a hairline between big cells so they read as cells
    if name.startswith("Red v Blue"):
        cells = {k: (REDC if v == "r" else BLUEC) for k, v in immigration(cols, rows, 12, seed).items()}
    else:
        colour = DIM if "flicker" in name else CELL
        cells = {k: colour for k in life(cols, rows, 60, seed)}
    for (r, c), colour in cells.items():
        d.rectangle([(x0 + c * cw) * SX + gap, (y0 + r * ch) * SY + gap,
                     (x0 + (c + 1) * cw) * SX - 1 - gap, (y0 + (r + 1) * ch) * SY - 1 - gap], fill=colour)
    return im.resize((160 * SX // DOWN, 192 * SY // DOWN), Image.LANCZOS)


def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


pw, ph = 160 * SX // DOWN, 192 * SY // DOWN
PER_ROW, pad, text_h = 3, 32, 132
rows_of_panels = -(-len(MODES) // PER_ROW)
W = pad + PER_ROW * (pw + pad)
H = pad + rows_of_panels * (ph + text_h + pad)
out = Image.new("RGB", (W, H), (20, 23, 29))
d = ImageDraw.Draw(out)
big, small = font(34), font(26)
for i, mode in enumerate(MODES):
    x = pad + (i % PER_ROW) * (pw + pad)
    y = pad + (i // PER_ROW) * (ph + text_h + pad)
    out.paste(panel(mode, 2600 + i), (x, y))
    d.rectangle([x - 1, y - 1, x + pw, y + ph], outline=FRAME)
    name, cols, rows, cw, ch, ram, note = mode
    d.text((x, y + ph + 12), name, fill=INK, font=big)
    d.text((x, y + ph + 56), f"{cols} x {rows}, {note}", fill=SOFT, font=small)
    d.text((x, y + ph + 90), ram, fill=SOFT, font=small)
out.save(sys.argv[1])
print(out.size)
