"""B3/S23 in high resolution: the kernel's write windows for gate 5, and
the frame lines and ROM size. See shared/tools/gates.py.

Six strips of eight pixels, from GRP0 and GRP1 in turn. On an even frame
they start at cycles 33.3, 38.7, 44, 49.3, 54.7 and 60, and on an odd
frame 2.67 cycles later. Each register is written before its first strip
and then between its strips.
"""
from windows import ANY

KERNELS = {
    "even frame": ("HiA", "HiB", {
        "WSYNC": ANY, "GRP0": [(1, 33), (37, 43), (47, 54)], "GRP1": [(1, 38), (42, 49), (53, 59)]}),
    "odd frame": ("HiB", "HiEnd", {
        "WSYNC": ANY, "GRP0": [(1, 35), (40, 46), (50, 57)], "GRP1": [(1, 40), (45, 52), (55, 62)]}),
    "after the grid": ("HiEnd", "HiKernelEnd", {"WSYNC": ANY, "GRP0": [(1, 22)], "GRP1": [(1, 22)]}),
}

ROM_SIZE = 16384
KERNEL_BANK = None              # the kernel is in ROM that is always mapped
VBLANK_OFF = 60
VBLANK_ON = 221
STACK_RESERVED = 4              # the engine unit, then a row's sums

WALK = [
    (600, {}),
    (300, {"left_a": True}),
    (300, {}),
]
