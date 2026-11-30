"""B3/S23 on 16K: the kernels' write windows for gate 5, and the frame
lines and ROM size. See shared/tools/gates.py.

The ROM holds three programs with a frame each: the 96 by 80 game, the
title with the 40 by 38 game, Red v Blue, and the settings screen.

The 96 by 80 game.

Six strips of eight pixels, from GRP0 and GRP1 in turn. On an even frame
they start at cycles 33.3, 38.7, 44, 49.3, 54.7 and 60, and on an odd
frame 2.67 cycles later. Each register is written before its first strip
and then between its strips. The status line and the grid are drawn the
same way.

The cursor is the ball, at pixel 33 or further right, which is cycle 33.7.
Its enable bit is written each line before that.

The walls are playfield. PF1 shows from cycle 28 and, reflected, until
cycle 71. PF2 shows from cycle 39 until cycle 60.

The title and the 40 by 38 game, in slice 2. All 40 playfield pixels are
cells, in a reflected playfield, so each line writes PF0, PF1 and PF2
twice. The left values land before each register starts to show: 22, 27
and 37. The right PF2 must land on cycle 48, the right PF1 from 40 to
59, and the right PF0 from 29 to 70. ENAM0 is the cursor, written by
`php` before the picture starts.

Red v Blue, in slice 5. The board writes PF2 twice a line: the left value
before the left PF2 starts at 38.7, the right on cycle 48 exactly. COLUPF
changes at cycle 12 of every line, before the walls in PF0 show at 22.7.
The cursors' ENAM0 and ENAM1 are written by `php` at 18 and 24, before
the board at 38.7.
"""
from windows import ANY, TEXT48

EVEN = {"WSYNC": ANY, "GRP0": [(1, 33), (37, 43), (47, 54)], "GRP1": [(1, 38), (42, 49), (53, 59)]}
ODD = {"WSYNC": ANY, "GRP0": [(1, 35), (40, 46), (50, 57)], "GRP1": [(1, 40), (45, 52), (55, 62)]}
BALL = {"ENABL": [(1, 32)]}
TOP = {"WSYNC": ANY, "GRP0": [(1, 30)], "GRP1": [(1, 30)], "PF1": [(1, 26)], "PF2": [(1, 37)],
       "COLUP0": ANY, "COLUP1": ANY}
SIDES = {"WSYNC": ANY, "PF1": [(71, 76)], "PF2": [(60, 76)]}        # the top wall has been drawn
BOTTOM = {"WSYNC": ANY, "GRP0": [(1, 30)], "GRP1": [(1, 30)], "PF1": [(1, 26)], "PF2": [(1, 37)],
          "ENABL": [(1, 30)]}

EARLY = [(1, 22)]
GRID40 = {"WSYNC": ANY, "PF0": [(1, 22), (29, 70)], "PF1": [(1, 27), (40, 59)],
          "PF2": [(1, 37), (48, 48)], "ENAM0": EARLY}

BOARD = {"WSYNC": ANY, "PF2": [(1, 37), (48, 48)], "COLUPF": EARLY,
         "ENAM0": [(1, 37)], "ENAM1": [(1, 37)]}

QBOARD = {"WSYNC": ANY, "PF2": [(1, 37), (48, 48)], "COLUPF": [(61, 76)],
          "ENAM0": [(1, 37)], "ENAM1": [(1, 37)]}

KERNELS = {
    "QUAD: the bars": ("QTop", "QTopEnd", {"WSYNC": ANY, "COLUPF": EARLY, "PF2": [(1, 37), (48, 48)]}, 1),
    "QUAD: board set-up": ("QBoard", "QL0", {
        "WSYNC": ANY, "COLUP0": ANY, "COLUP1": ANY, "NUSIZ0": ANY, "NUSIZ1": ANY, "COLUBK": ANY,
        "COLUPF": [(1, 37), (61, 76)], "PF0": EARLY, "PF2": [(1, 37), (48, 48)]}, 1),
    "QUAD: the board": ("QL0", "QBottom", QBOARD, 1),
    "QUAD: board bottom": ("QBottom", "QBoardEnd", {
        "WSYNC": ANY, "ENAM0": EARLY, "ENAM1": EARLY, "COLUPF": EARLY, "PF0": EARLY, "PF2": [(1, 37)]}, 1),
    "the settings: a strip": ("SText48", "SText48End", TEXT48, 4),
    "Red v Blue: the strip": ("DText48", "DText48End", TEXT48, 5),
    "Red v Blue: board setup": ("DBoard", "DBoardLine", {
        "WSYNC": ANY, "COLUP0": ANY, "COLUP1": ANY, "NUSIZ0": ANY, "NUSIZ1": ANY, "COLUBK": ANY,
        "PF0": EARLY, "PF2": [(1, 37), (48, 48)]}, 5),
    "Red v Blue: the board": ("DBoardLine", "DBoardBottom", BOARD, 5),
    "Red v Blue: board bottom": ("DBoardBottom", "DBoardSame", {
        "WSYNC": ANY, "ENAM0": EARLY, "ENAM1": EARLY, "COLUPF": EARLY, "PF0": EARLY,
        "PF2": [(1, 37)]}, 5),          # the left PF2 starts at 38.7
    "Red v Blue: the board, same row": ("DBoardSame", "DBoardEnd", BOARD, 5),
    "the strip": ("Text48", "Text48End", TEXT48, 2),
    "the title: the logo": ("FLogo1", "FLogoDone", GRID40, 2),
    "the title: after the logo": ("FLogoDone", "FLogoEnd", {"PF0": EARLY, "PF1": [(1, 27)], "PF2": [(1, 37)]}, 2),
    "40 by 38: grid setup": ("FGrid", "FGridS1", {
        "WSYNC": ANY, "COLUP0": ANY, "NUSIZ0": ANY, "COLUPF": ANY, "COLUBK": EARLY,
        "PF0": EARLY, "PF1": EARLY, "PF2": EARLY}, 2),
    "40 by 38: the grid": ("FGridS1", "FGridBottom", GRID40, 2),
    "40 by 38: grid bottom": ("FGridBottom", "FGridEnd", {
        "WSYNC": ANY, "ENAM0": EARLY, "PF0": EARLY, "PF1": [(1, 27)], "PF2": [(1, 37)]}, 2),
    "status line, even frame": ("StA", "StB", EVEN, 0),
    "status line, odd frame": ("StB", "StEnd", ODD, 0),
    "the top wall": ("StEnd", "StripEnd", TOP, 0),
    "the side walls": ("FarGrid", "HiA", SIDES),
    # the odd frame's write that makes the side walls sits after the even frame's loop
    "the grid, even frame": ("HiA", "HiB", dict(EVEN, PF1=[(71, 76)], **BALL)),
    "the grid, odd frame": ("HiB", "HiEnd", dict(ODD, **BALL)),
    "the bottom wall": ("HiEnd", "HiKernelEnd", BOTTOM),
}

ROM_SIZE = 16384
KERNEL_BANK = None              # each kernel says where it is
VBLANK_LINES = [(48, 221), (52, 219), (52, 227), (26, 232)]     # 96 by 80, the title and 40 by 38, Red v Blue, the settings
STACK_RESERVED = 12             # six calls deep: the loader plotting a cell

SELECT = [(1, {"select": True}), (3, {})]

WALK = [
    (60, {}),                                   # the title
    (2, {"stick": "U"}), (5, {}),               # the menu: up, round to the last line, SETUP
    (2, {"fire": True}), (20, {}),              # the settings
    (2, {"stick": "R"}), (5, {}), (2, {"stick": "R"}), (5, {}),     # 200 generations
    (2, {"stick": "D"}), (5, {}), (2, {"stick": "L"}), (5, {}),     # 8 cells
    (2, {"stick": "U"}), (5, {}), (2, {"stick": "U"}), (5, {}),     # round to DONE
    (2, {"fire": True}), (20, {}),              # the title again, on SETUP
    (2, {"stick": "D"}), (5, {}),               # down, round to the first
    (2, {"stick": "D"}), (5, {}),               # 40 by 38
    (1, {"reset": True}), (20, {}),             # start: the acorn, edit mode
    (40, {"stick": "R"}), (1, {"fire": True}), (5, {}),
    (60, {"stick": "D", "fire": True}),         # paint, down into the second loop's rows
    (1, {"reset": True}), (200, {}),            # run
    (1, {"fire": True}), (30, {}),              # pause
    *SELECT,                                    # r-pentomino
    (1, {"reset": True}), (120, {"left_a": True}),   # run with walls
    (1, {"reset": True}), (20, {}),
    (1, {"reset": True, "right_a": True}), (40, {"right_a": True}),  # one generation
    *SELECT * 6,                                # soup
    (1, {"reset": True}), (200, {}),
    (40, {"bw": True}),
    *SELECT * 2, (30, {}),                      # blank, then the title
    *SELECT,                                    # the menu: 96 by 80
    (5, {"reset": True}),                       # start: the glider gun, running
    (60, {}),
    (5, {"reset": True}),                       # pause
    (40, {}),
    (30, {"stick": "R"}),
    (30, {"stick": "D", "fire": True}),
    (3, {"select": True}),
    (40, {}),
    (3, {"reset": True}),                       # run
    (200, {}),
    (200, {"left_a": True}),
    (100, {}),
    *[(2, {"select": True}), (30, {})] * 8,     # every pattern, then the title
    (2, {"stick": "U"}), (5, {}), (2, {"stick": "U"}), (5, {}),     # the menu: up and round, past SETUP to DUEL
    (2, {"fire": True}), (30, {}),              # Red v Blue, setting up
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
    (1, {"select": True}), (30, {}),            # the title again
    (2, {"stick": "D"}), (5, {}),               # the menu: QUAD
    (2, {"fire": True}), (30, {}),              # the four-colour game, setting up
    (1, {"fire": True, "fire1": True}), (2, {}),
    (40, {"stick": "D", "stick1": "D"}),
    (1, {"fire": True, "fire1": True}), (2, {}),
    (1, {"reset": True}), (300, {}),            # the joysticks against two consoles
    (1, {"fire": True, "fire1": True}), (300, {"stick": "R", "stick1": "L", "left_a": True}),
    (1, {"select": True}), (20, {}),            # a new setup
    (1, {"reset": True}), (600, {}),            # four consoles
    (1, {"select": True}), (20, {}), (1, {"select": True}), (30, {}),   # the title again
    (700, {}),                                  # long enough for the logo to come alive
]
