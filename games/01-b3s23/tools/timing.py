"""B3/S23's kernels and their write windows, for gate 5, and the frame
lines and scripted walk for gates 3 and 4. See shared/tools/gates.py.

The grid writes PF1 and PF2 twice a line. In the reflected playfield the
left PF1 shows from cycle 28 to 38.7 and the right one from 60, so its
right value lands in 40 to 59. The right PF2 starts the instant the left
one ends, so its right value must land on cycle 48 exactly. ENAM0 is
written by `php`, and must land before the grid starts at cycle 28.
"""
from windows import ANY, TEXT48

EARLY = [(1, 22)]
GRID = {"WSYNC": ANY, "PF1": [(1, 27), (40, 59)], "PF2": [(1, 37), (48, 48)], "ENAM0": EARLY}

KERNELS = {
    "status strip": ("Text48", "Text48End", TEXT48),
    "grid setup": ("Grid", "GridLine", {
        "WSYNC": ANY, "COLUP0": ANY, "NUSIZ0": ANY, "COLUPF": ANY,
        "PF0": EARLY, "PF1": EARLY, "PF2": EARLY}),
    "big grid": ("BigLine", "BigSame", {**GRID, "PF1": [(1, 27), (40, 59)]}),
    "big grid, same row": ("BigSame", "BigEnd", GRID),
    "grid": ("GridLine", "GridBottom", GRID),
    "grid bottom": ("GridBottom", "GridSame", {
        "WSYNC": ANY, "ENAM0": EARLY, "PF0": EARLY, "PF1": EARLY, "PF2": EARLY}),
    "grid, same row": ("GridSame", "GridEnd", GRID),
}

VBLANK_OFF = 52
VBLANK_ON = 229
STACK_RESERVED = 4              # Logic, then CellAddr; or WORK, GenUnit, then HSum

WALK = [
    (60, {}),                                   # power on: acorn, edit mode
    (40, {"stick": "R"}), (1, {"fire": True}), (5, {}),
    (20, {"stick": "D", "fire": True}),         # paint
    (1, {"reset": True}), (300, {}),            # run
    (1, {"fire": True}), (30, {}),              # pause
    (1, {"select": True}), (5, {}),             # r-pentomino
    (1, {"reset": True}), (200, {"left_a": True}),   # run with walls
    (1, {"reset": True}), (10, {}),             # pause
    (1, {"reset": True, "right_a": True}), (30, {"right_a": True}),  # one generation
    (1, {"select": True}), (1, {}), (1, {"select": True}), (1, {}),
    (1, {"select": True}), (1, {}), (1, {"select": True}), (1, {}),
    (1, {"select": True}), (1, {}), (1, {"select": True}), (5, {}),   # soup
    (1, {"reset": True}), (600, {}),
    (60, {"bw": True}),
    (1, {"select": True}), (1, {}), (1, {"select": True}), (1, {}),   # to the big glider
    (1, {"select": True}), (5, {}),
    (20, {"stick": "R"}), (1, {"fire": True}), (5, {}),
    (1, {"reset": True}), (300, {"left_a": True}),
    (1, {"fire": True}), (30, {}),
]
