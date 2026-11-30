#!/usr/bin/env python3
"""What each of the settings' rules does on the 40 by 38 grid, in Python.

    python3 tools/rule_tour.py

The manual's section 10 and its things to try describe the rules from
these runs. The grid wraps, as it does with the left difficulty at B, and
the random field is half full. tools/check_rules.py shows that the
cartridge computes the same generations as `step` here.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_fast as mf  # noqa: E402
import make_setup as ms  # noqa: E402

ROWS, COLS = mf.ROWS, mf.COLS
NAMES = [w.strip() for w in ms.SLIDERS[ms.RULE][1]]


def parse(code):
    b, s = code.split("/")
    return {int(c) for c in b[1:]}, {int(c) for c in s[1:]}


RULES = dict(zip(NAMES, (parse(c) for c in ms.SLIDERS[ms.RULE][2])))


def step(cells, rule):
    born, survive = rule
    n = {}
    for (r, c) in cells:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    k = ((r + dr) % ROWS, (c + dc) % COLS)
                    n[k] = n.get(k, 0) + 1
    return {k for k, v in n.items() if v in (survive if k in cells else born)}


def run(cells, rule, most=400):
    """Cells each generation, and where it starts to repeat, if it does."""
    pops, seen = [], {}
    for g in range(most):
        key = frozenset(cells)
        if key in seen:
            return pops, (seen[key], g - seen[key])
        seen[key] = g
        pops.append(len(cells))
        cells = step(cells, rule)
    return pops, None


def say(what, pops, cycle):
    end = f"still from generation {cycle[0]}" if cycle and cycle[1] == 1 else (
        f"repeats every {cycle[1]} from generation {cycle[0]}" if cycle else f"still changing at {len(pops)}")
    marks = {g: pops[g] for g in (0, 10, 50, 100, 200, 399) if g < len(pops)}
    print(f"  {what}: cells {marks}, {end}")


random.seed(1)
soup = {(r, c) for r in range(ROWS) for c in range(COLS) if random.random() < 0.5}
for name, rule in RULES.items():
    print(name)
    for pat in ("acorn", "r-pentomino", "glider gun"):
        say(pat, *run(mf.cells(pat), rule))
    say("a random field", *run(soup, rule))
print("Things to try")
say("MAZE, a T of four cells", *run({(19, 19), (19, 20), (19, 21), (20, 20)}, RULES["MAZE"]))
say("SEEDS, two cells side by side", *run({(19, 19), (19, 20)}, RULES["SEEDS"]))
