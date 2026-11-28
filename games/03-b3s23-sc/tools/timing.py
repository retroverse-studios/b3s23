"""B3/S23 on a Superchip: the kernel's write windows for gate 5, and the
frame lines, ROM size and scripted walk. See shared/tools/gates.py.

All 40 playfield pixels are cells, in a reflected playfield, so each line
writes PF0, PF1 and PF2 twice. The left values land before each register
starts to show: 22, 27 and 37. The right PF2 must land on cycle 48, the
right PF1 from 40 to 59, and the right PF0 from 29 to 70. ENAM0 is the
cursor, written by `php` before the picture starts.
"""
from windows import ANY, TEXT48

EARLY = [(1, 22)]
GRID = {"WSYNC": ANY, "PF0": [(1, 22), (29, 70)], "PF1": [(1, 27), (40, 59)],
        "PF2": [(1, 37), (48, 48)], "ENAM0": EARLY}

KERNELS = {
    "status strip": ("Text48", "Text48End", TEXT48),
    "grid setup": ("Grid", "GridS1", {
        "WSYNC": ANY, "COLUP0": ANY, "NUSIZ0": ANY, "COLUPF": ANY,
        "PF0": EARLY, "PF1": EARLY, "PF2": EARLY}),
    "grid": ("GridS1", "GridBottom", GRID),
    "grid bottom": ("GridBottom", "GridEnd", {
        "WSYNC": ANY, "ENAM0": EARLY, "PF0": EARLY, "PF1": [(1, 27)], "PF2": [(1, 37)]}),
}

ROM_SIZE = 8192
KERNEL_BANK = 0
VBLANK_OFF = 52
VBLANK_ON = 219
STACK_RESERVED = 6              # MainLoop calls the bank stub, GenUnit, then a row sum

WALK = [
    (60, {}),                                   # the title
    (1, {"reset": True}), (20, {}),             # start: the acorn, edit mode
    (40, {"stick": "R"}), (1, {"fire": True}), (5, {}),
    (60, {"stick": "D", "fire": True}),         # paint, down into the console's rows
    (1, {"reset": True}), (300, {}),            # run
    (1, {"fire": True}), (30, {}),              # pause
    (1, {"select": True}), (5, {}),             # r-pentomino
    (1, {"reset": True}), (200, {"left_a": True}),   # run with walls
    (1, {"reset": True}), (20, {}),
    (1, {"reset": True, "right_a": True}), (40, {"right_a": True}),  # one generation
    (1, {"select": True}), (3, {}), (1, {"select": True}), (3, {}),
    (1, {"select": True}), (3, {}), (1, {"select": True}), (3, {}),
    (1, {"select": True}), (3, {}), (1, {"select": True}), (5, {}),   # soup
    (1, {"reset": True}), (400, {}),
    (60, {"bw": True}),
    (1, {"select": True}), (3, {}), (1, {"select": True}), (30, {}),  # blank, then the title
    (700, {}),                                  # long enough for the logo to come alive
]
