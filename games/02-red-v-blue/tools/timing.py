"""Red v Blue's kernels and their write windows, for gate 5, and the
frame lines and scripted walk for gates 3 and 4. See shared/tools/gates.py.

The board writes PF2 twice a line: the left value before the left PF2
starts at 38.7, the right on cycle 48 exactly. COLUPF changes at cycle 12
of every line, before the walls in PF0 show at 22.7. The cursors' ENAM0
and ENAM1 are written by `php` at 18 and 24, before the board at 38.7.
"""
from windows import ANY, TEXT48

EARLY = [(1, 22)]
BOARD = {"WSYNC": ANY, "PF2": [(1, 37), (48, 48)], "COLUPF": EARLY,
         "ENAM0": [(1, 37)], "ENAM1": [(1, 37)]}

KERNELS = {
    "status strip": ("Text48", "Text48End", TEXT48),
    "board setup": ("Board", "BoardLine", {
        "WSYNC": ANY, "COLUP0": ANY, "COLUP1": ANY, "NUSIZ0": ANY, "NUSIZ1": ANY, "COLUBK": ANY,
        "PF0": EARLY, "PF2": [(1, 37), (48, 48)]}),
    "board": ("BoardLine", "BoardBottom", BOARD),
    "board bottom": ("BoardBottom", "BoardSame", {
        "WSYNC": ANY, "ENAM0": EARLY, "ENAM1": EARLY, "COLUPF": EARLY, "PF0": EARLY,
        "PF2": [(1, 37)]}),            # the left PF2 starts at 38.7
    "board, same row": ("BoardSame", "BoardEnd", BOARD),
}

VBLANK_OFF = 52
VBLANK_ON = 227
STACK_RESERVED = 4              # Logic then CellAt; WORK, GenUnit then Count

WALK = [
    (30, {}),
    (60, {"stick": "U", "stick1": "D"}),
    (1, {"fire": True, "fire1": True}), (2, {}),
    (30, {"stick": "R", "stick1": "L"}),
    (1, {"fire": True, "fire1": True}), (2, {}),
    (1, {"fire": True}), (2, {}),               # red takes one back
    (1, {"reset": True}), (200, {}),
    (1, {"fire": True, "fire1": True}), (100, {"stick": "L", "stick1": "R"}),
    (1, {"fire1": True}), (1500, {"left_a": True}),   # to the end, with walls
    (60, {}),
    (1, {"reset": True}), (30, {}),
    (1, {"select": True}), (30, {}),
]
