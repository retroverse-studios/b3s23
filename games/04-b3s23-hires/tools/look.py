#!/usr/bin/env python3
"""Two frames in a row from Gopher2600, laid over each other.

    python3 tools/look.py build/hires.bin out.png FRAME [COMMAND ...]

In the 96 by 80 game a frame shows half of the columns and the next
frame the other half, so one screenshot is half a picture. This renders
FRAME and the one after and keeps the brighter of the two at every
pixel, four times the size, with the lines doubled to a television's
proportions. Any COMMANDs, such as "PANEL SET P0PRO", go to Gopher2600's
debugger first.

The console starts on the title. RESET is pressed at frame 30 to start
the 96 by 80 game, unless the first COMMAND is the word title.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared", "tools"))
from scenes import render, unscale  # noqa: E402
from PIL import Image, ImageChops  # noqa: E402


START = ["BREAK FR 30", "RUN", "PANEL HOLD RESET", "STEP FRAME", "PANEL RELEASE RESET"]


def shot(rom, frame, before):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "shot.png")
        top, bottom, _, _ = render(rom, list(before) + [f"BREAK FR {frame}", "RUN"], path)
        return unscale(path, top, bottom)


def main():
    rom, out, frame = os.path.abspath(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    before = sys.argv[4:]
    before = before[1:] if before[:1] == ["title"] else before + START
    both = ImageChops.lighter(shot(rom, frame, before), shot(rom, frame + 1, before))
    both.resize((both.size[0] * 4, both.size[1] * 2), Image.NEAREST).save(out)
    print(f"{out}: frames {frame} and {frame + 1}")


if __name__ == "__main__":
    main()
