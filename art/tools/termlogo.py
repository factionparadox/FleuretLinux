#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""The unicorn for a terminal: truecolour half-block art.

Fleuret's terminal (Alacritty) draws no pictures, so fastfetch's logo is
text: every character cell is an upper half block whose foreground is
the top pixel and whose background is the bottom one. Pixels that are
mostly transparent stay as the terminal's own background, so the gold
sits on Cour's cream or Garde's blue alike.
"""

import subprocess

from PIL import Image

COLS = 38          # characters wide; rows follow (two pixels a row)
CUT = 110          # alpha below this is background


def write(png, svg, out, cols=COLS, lines=None):
    """lines, if given, sets the height in terminal lines instead, and
    the width follows the drawing's shape."""
    import os
    os.makedirs(os.path.dirname(out), exist_ok=True)
    big = png.replace(".png", "-big.png")
    if lines:
        subprocess.run(["rsvg-convert", "-h", str(lines * 16), "-o", big, svg], check=True)
    else:
        subprocess.run(["rsvg-convert", "-w", str(cols * 8), "-o", big, svg], check=True)
    im = Image.open(big).convert("RGBA")
    if lines:
        rows = lines * 2
        cols = max(1, round(im.width * rows / im.height))
    else:
        rows = cols if cols % 2 == 0 else cols + 1    # square box -> cols px tall = cols/2 rows
    im = im.resize((cols, rows), Image.LANCZOS)
    os.remove(big)
    px = im.load()

    def solid(p):
        return p[3] >= CUT

    def rgb(p):
        # un-premultiply against nothing: lift edge pixels to full gold
        return "%d;%d;%d" % p[:3]

    lines = []
    for y in range(0, rows, 2):
        line = ""
        for x in range(cols):
            top, bot = px[x, y], px[x, y + 1]
            t, b = solid(top), solid(bot)
            if t and b:
                line += "\x1b[38;2;%sm\x1b[48;2;%sm▀\x1b[0m" % (rgb(top), rgb(bot))
            elif t:
                line += "\x1b[38;2;%sm▀\x1b[0m" % rgb(top)
            elif b:
                line += "\x1b[38;2;%sm▄\x1b[0m" % rgb(bot)
            else:
                line += " "
        lines.append(line.rstrip(" ") if line.strip() else "")
    while lines and not lines[-1]:
        lines.pop()
    while lines and not lines[0]:
        lines.pop(0)
    with open(out, "w") as f:
        f.write("\n".join(lines) + "\n")
    return out
