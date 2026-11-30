#!/usr/bin/env python3
"""Does the browser player run the ROM? A check in headless Chrome.

    python3 shared/tools/check_page.py [--out build/page]

It serves the repository on 127.0.0.1 only, for as long as the check
takes, opens play/index.html in headless Chrome three times, and looks at
a screenshot of each:

1. Powered on and left for 6 seconds: the title. A picture must be there.
2. RESET pressed after 2.5 seconds, 9 seconds in all: the 96 by 80 game,
   which the emulator has to recognise as an M-Network (E7) cartridge.
3. The same with the Walls box ticked: two tall lines, the side walls,
   that were not there in 2. That proves the box works the left
   difficulty switch the right way round.
4. The same with Black and white ticked: the cells, green in 2, have no
   colour.
5. The settings screen, reached and worked with the arrow keys: down
   four times and fire to open it, right twice, down, left. The second
   row must be the lit one. If the emulator were answering as a paddle,
   the screen would take "right" for the paddle's button and the last
   row would be lit: the player page turns the emulator's paddles off.

A headless browser takes its screenshot when the page has loaded. So the
page is opened inside a frame, beside an image this server holds back for
the wanted number of seconds.

Needs Google Chrome, looked for in $CHROME and then in the usual place on
macOS. It is a check a person runs, not part of `make`.
"""
import argparse
import http.server
import os
import subprocess
import sys
import threading
import time

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
PORT = 8765
W, H = 1000, 800
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
OUTER = """<!DOCTYPE html><html><body style="margin:0;background:#000">
<iframe src="/play/index.html?{query}" style="width:{w}px;height:{h}px;border:0;display:block"></iframe>
<img src="/__slow?{wait}" width="1" height="1"></body></html>"""


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=REPO, **k)

    def do_GET(self):
        if self.path.startswith("/__slow?"):
            time.sleep(float(self.path.split("?")[1]))
            self.send_response(204)
            self.end_headers()
        elif self.path.startswith("/__outer?"):
            wait, query = self.path.split("?", 1)[1].split("&", 1)
            body = OUTER.format(query=query, wait=wait, w=W, h=H).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()

    def log_message(self, *a):
        pass


def shot(path, wait, query):
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", f"--window-size={W},{H}",
                    "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required",
                    f"--screenshot={path}", f"http://127.0.0.1:{PORT}/__outer?{wait}&{query}"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    return Image.open(path).convert("RGB")


def picture(img):
    """The emulator's picture: the box the player page draws it in."""
    width = min(W, (H - 150) * 4 // 3)
    left = (W - width) // 2
    return img.crop((left, 0, left + width, width * 3 // 4))


def lit(px):
    return max(px) > 70


def lit_share(img):
    data = list(img.getdata())
    return sum(1 for px in data if lit(px)) / len(data)


def coloured_share(img):
    """Of the lit pixels, the share that have a colour."""
    data = [px for px in img.getdata() if lit(px)]
    return sum(1 for px in data if max(px) - min(px) > 40) / max(1, len(data))


def text_rows(img):
    """The rows of words in a picture: (top, bottom, brightest pixel), for
    each band of lit scanlines tall enough to be words and not a bar."""
    w, h = img.size
    px = img.load()
    peak = [max(max(px[x, y]) for x in range(0, w, 2)) for y in range(h)]
    bands, start = [], None
    for y in range(h + 1):
        on = y < h and peak[y] > 70
        if on and start is None:
            start = y
        elif not on and start is not None:
            if y - start >= 14:
                bands.append((start, y, max(peak[start:y])))
            start = None
    return bands


def tall_lines(img):
    """Columns of the picture lit over more than half their height."""
    w, h = img.size
    px = img.load()
    return [x for x in range(w) if sum(1 for y in range(h) if lit(px[x, y])) > h / 2]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=os.path.join(REPO, "build", "page"))
    args = ap.parse_args()
    if not os.path.exists(CHROME):
        sys.exit(f"Chrome not found at {CHROME}. Set $CHROME.")
    os.makedirs(args.out, exist_ok=True)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    fails = 0

    def say(label, ok, detail=""):
        nonlocal fails
        fails += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(' - ' + detail) if detail else ''}")

    print("check_page: play/index.html in headless Chrome")
    try:
        title = picture(shot(os.path.join(args.out, "title.png"), 6, "autostart=1"))
        share = lit_share(title)
        say("powered on, the title shows: between 3% and 40% of the picture is lit", 0.03 < share < 0.40, f"{share:.1%}")
        game = picture(shot(os.path.join(args.out, "game.png"), 9, "autostart=1&press=reset"))
        share = lit_share(game)
        say("after RESET the 96 by 80 game shows, with far less lit than the title: 0.2% to 3%",
            0.002 < share < 0.03, f"{share:.1%}")
        plain = tall_lines(game)
        walls = tall_lines(picture(shot(os.path.join(args.out, "walls.png"), 9, "autostart=1&press=reset&walls=1")))
        say("with Walls ticked there are tall lines at both sides of the grid, and without it none",
            not plain and walls and min(walls) < game.size[0] * 0.3 and max(walls) > game.size[0] * 0.7,
            f"{len(walls)} lit columns with walls, {len(plain)} without")
        grey = picture(shot(os.path.join(args.out, "bw.png"), 9, "autostart=1&press=reset&bw=1"))
        say("the cells have a colour, and with Black and white ticked they have none",
            coloured_share(game) > 0.05 and coloured_share(grey) < 0.02 and lit_share(grey) > 0.002,
            f"{coloured_share(game):.0%} of lit pixels coloured, then {coloured_share(grey):.0%}")
        setup = picture(shot(os.path.join(args.out, "setup.png"), 9,
                             "autostart=1&keys=down,down,down,down,fire,right,right,down,left"))
        bands = text_rows(setup)
        lit = [k for k, b in enumerate(bands) if b[2] > 190]
        say("the settings screen opens and takes the arrow keys as a joystick: seven rows of words, the second lit",
            len(bands) == 7 and lit == [1], f"{len(bands)} rows, lit {lit}, brightness {[b[2] for b in bands]}")
    finally:
        server.shutdown()
    print(f"check_page: {'all pass' if not fails else str(fails) + ' FAILED'}. Screenshots are in {args.out}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
