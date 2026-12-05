#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""The Fleuret cursor theme: old gold, edged in ink, with a soft shadow.

    python3 art/tools/cursors.py     # writes art/cursors/Fleuret-cursors

The arrow is plain so it is quick to read; the hand that points at links
is the fleur-de-lis, its centre petal the point; the busy cursor is a
ring of gilt beads with one catching the light as it goes round.
Every shape is drawn on a 32-unit box and rendered at each size, then
packed with xcursorgen. The built theme is kept in the repository, so
the package needs nothing to install it.
"""

import math
import os
import shutil
import subprocess
import tempfile

import kit
from kit import C, fmt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "cursors", "Fleuret-cursors")
SIZES = (24, 32, 40, 48, 64, 96)
INK = C["encre"]

DEFS = f"""
  <linearGradient id="cg" x1="0" y1="0" x2="0.35" y2="1">
    <stop offset="0" stop-color="#FBEFC6"/><stop offset="0.35" stop-color="{C['or_clair']}"/>
    <stop offset="0.75" stop-color="{C['or_vieux']}"/><stop offset="1" stop-color="#8C6C26"/>
  </linearGradient>
  <filter id="cs" x="-30%" y="-30%" width="170%" height="170%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="0.9"/><feOffset dx="0.7" dy="1.1"/>
    <feComponentTransfer><feFuncA type="linear" slope="0.45"/></feComponentTransfer>
    <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>"""
GOLD = f'fill="url(#cg)" stroke="{INK}" stroke-width="1.25" stroke-linejoin="round" stroke-linecap="round"'
THIN = f'fill="none" stroke="#FFF6D8" stroke-width="0.6" stroke-linecap="round" opacity="0.8"'


def doc(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">'
            f'<defs>{DEFS}</defs><g filter="url(#cs)">{body}</g></svg>')


ARROW = "M3.5,2.5 L3.5,24 L8.8,19 L12.6,27.6 L16.2,26 L12.5,17.6 L19.8,17.6 Z"


def arrow(extra=""):
    return (f'<path d="{ARROW}" {GOLD}/>'
            f'<path d="M5,6 L5,19.5" {THIN}/>' + extra)


def double_arrow(angle):
    """A two-headed resize arrow through the centre, turned by angle."""
    d = ("M16,3.5 L22,10 L18.2,10 L18.2,22 L22,22 L16,28.5 L10,22 L13.8,22 "
         "L13.8,10 L10,10 Z")
    return f'<g transform="rotate({fmt(angle)} 16 16)"><path d="{d}" {GOLD}/></g>'


def four_way():
    arm = "M16,3 L20.5,8 L17.6,8 L17.6,14.4 L24,14.4 L24,11.5 L29,16 L24,20.5 L24,17.6 L17.6,17.6 L17.6,24 L20.5,24 L16,29 L11.5,24 L14.4,24 L14.4,17.6 L8,17.6 L8,20.5 L3,16 L8,11.5 L8,14.4 L14.4,14.4 L14.4,8 L11.5,8 Z"
    return f'<path d="{arm}" {GOLD}/><circle cx="16" cy="16" r="1.4" fill="{INK}"/>'


def lys():
    """The fleur-de-lis, tip up: the pointing hand."""
    P = kit.fleur_paths()
    body = "".join(f'<path d="{P[k]}" {GOLD.replace("1.25", "2.6")}/>'
                   for k in ("left", "right", "foot_l", "foot_r", "foot_c", "centre", "band"))
    # 100 x 100 lily, tip (50,3) -> (16,2)
    return f'<g transform="translate(16,2) scale(0.27) translate(-50,-3)">{body}</g>'


def ibeam():
    d = ("M10.5,4 C13,4 15,4.6 16,6 C17,4.6 19,4 21.5,4 L21.5,6.2 C19,6.2 17.2,6.8 17.2,9 "
         "L17.2,23 C17.2,25.2 19,25.8 21.5,25.8 L21.5,28 C19,28 17,27.4 16,26 C15,27.4 13,28 10.5,28 "
         "L10.5,25.8 C13,25.8 14.8,25.2 14.8,23 L14.8,9 C14.8,6.8 13,6.2 10.5,6.2 Z")
    return f'<path d="{d}" {GOLD.replace("1.25", "1.0")}/>'


def cross():
    d = ("M14.8,3 L17.2,3 L17.2,14.8 L29,14.8 L29,17.2 L17.2,17.2 L17.2,29 L14.8,29 "
         "L14.8,17.2 L3,17.2 L3,14.8 L14.8,14.8 Z")
    return f'<path d="{d}" {GOLD.replace("1.25", "1.0")}/>'


def beads(cx, cy, r, bead, lit, n=8):
    out = []
    for i in range(n):
        a = -math.pi / 2 + i * 2 * math.pi / n
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        k = (i - lit) % n
        fill = "#FFF3C4" if k == 0 else ("url(#cg)" if k < 3 else C["or_sombre"])
        rr = bead * (1.25 if k == 0 else 1.0)
        out.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(rr)}" fill="{fill}" stroke="{INK}" stroke-width="0.9"/>')
    return "".join(out)


def forbidden():
    return (f'<circle cx="16" cy="16" r="11" fill="none" stroke="{INK}" stroke-width="5.2"/>'
            f'<circle cx="16" cy="16" r="11" fill="none" stroke="{C["sanguine"]}" stroke-width="3"/>'
            f'<path d="M8.3,8.3 L23.7,23.7" stroke="{INK}" stroke-width="5.2"/>'
            f'<path d="M8.3,8.3 L23.7,23.7" stroke="{C["sanguine"]}" stroke-width="3"/>')


def badge(inner):
    """A small medallion beside the arrow (help, copy, link...)."""
    return (f'<circle cx="23" cy="23" r="6.6" fill="{C["bleu_roi"]}" stroke="{C["or_vieux"]}" stroke-width="1.3"/>'
            + inner)


def text(t, x=23, y=26.6, size=9.5):
    return (f'<text x="{x}" y="{y}" font-family="EB Garamond, serif" font-weight="700" '
            f'font-size="{size}" text-anchor="middle" fill="{C["or_clair"]}">{t}</text>')


# name: (svg body or list of frames, hotspot in 32 units, frame delay ms)
def shapes():
    S = {
        "default": (arrow(), (3.5, 2.5)),
        "pointer": (lys(), (16, 2)),
        "text": (ibeam(), (16, 16)),
        "vertical-text": (f'<g transform="rotate(90 16 16)">{ibeam()}</g>', (16, 16)),
        "crosshair": (cross(), (16, 16)),
        "move": (four_way(), (16, 16)),
        "not-allowed": (forbidden(), (16, 16)),
        "ns-resize": (double_arrow(0), (16, 16)),
        "ew-resize": (double_arrow(90), (16, 16)),
        "nesw-resize": (double_arrow(45), (16, 16)),
        "nwse-resize": (double_arrow(-45), (16, 16)),
        "help": (arrow(badge(text("?"))), (3.5, 2.5)),
        "copy": (arrow(badge(text("+", y=27.2, size=12))), (3.5, 2.5)),
        "alias": (arrow(badge(text("↗", y=26.4, size=8.5))), (3.5, 2.5)),
        "context-menu": (arrow(badge(f'<path d="M19.8,20.6 H26.2 M19.8,23 H26.2 M19.8,25.4 H26.2" '
                                     f'stroke="{C["or_clair"]}" stroke-width="1.2"/>')), (3.5, 2.5)),
        "zoom-in": (f'<circle cx="13" cy="13" r="8.5" {GOLD}/><circle cx="13" cy="13" r="5.6" fill="{C["creme"]}" stroke="{INK}" stroke-width="0.9"/>'
                    f'<path d="M19.2,19.2 L27.5,27.5" stroke="{INK}" stroke-width="4.4" stroke-linecap="round"/>'
                    f'<path d="M19.2,19.2 L27.5,27.5" stroke="{C["or_vieux"]}" stroke-width="2.4" stroke-linecap="round"/>'
                    f'<path d="M10,13 H16 M13,10 V16" stroke="{INK}" stroke-width="1.4"/>', (13, 13)),
        "zoom-out": (f'<circle cx="13" cy="13" r="8.5" {GOLD}/><circle cx="13" cy="13" r="5.6" fill="{C["creme"]}" stroke="{INK}" stroke-width="0.9"/>'
                     f'<path d="M19.2,19.2 L27.5,27.5" stroke="{INK}" stroke-width="4.4" stroke-linecap="round"/>'
                     f'<path d="M19.2,19.2 L27.5,27.5" stroke="{C["or_vieux"]}" stroke-width="2.4" stroke-linecap="round"/>'
                     f'<path d="M10,13 H16" stroke="{INK}" stroke-width="1.4"/>', (13, 13)),
    }
    S["wait"] = ([beads(16, 16, 10, 2.6, i) for i in range(8)], (16, 16), 90)
    S["progress"] = ([arrow(beads(23.5, 23.5, 5.2, 1.5, i)) for i in range(8)], (3.5, 2.5), 90)
    return S


# every name programs ask for, CSS and X11, and which shape draws it
ALIASES = {
    "default": ["left_ptr", "arrow", "top_left_arrow", "left_arrow", "right_ptr", "x-cursor", "X_cursor", "pirate", "draft_large", "draft_small"],
    "pointer": ["hand", "hand1", "hand2", "pointing_hand", "grab", "openhand", "grabbing", "closedhand", "dnd-move", "dnd-none", "fleur-de-lis",
                "9d800788f1b08800ae810202380a0822", "e29285e634086352946a0e7090d73106", "fleur_ptr"],
    "text": ["xterm", "ibeam", "text-cursor"],
    "vertical-text": [],
    "crosshair": ["cross", "cross_reverse", "tcross", "diamond_cross", "cell", "plus", "color-picker"],
    "move": ["fleur", "all-scroll", "size_all", "4498f0e0c1937ffe01fd06f973665830", "9081237383d90e509aa00f00170e968f"],
    "not-allowed": ["no-drop", "forbidden", "circle", "crossed_circle", "dnd-no-drop", "03b6e0fcb3499374a867c041f52298f0"],
    "ns-resize": ["n-resize", "s-resize", "row-resize", "v_double_arrow", "sb_v_double_arrow", "top_side", "bottom_side",
                  "size_ver", "split_v", "00008160000006810000408080010102", "double_arrow"],
    "ew-resize": ["e-resize", "w-resize", "col-resize", "h_double_arrow", "sb_h_double_arrow", "left_side", "right_side",
                  "size_hor", "split_h", "028006030e0e7ebffc7f7070c0600140"],
    "nesw-resize": ["ne-resize", "sw-resize", "fd_double_arrow", "top_right_corner", "bottom_left_corner", "size_bdiag",
                    "fcf1c3c7cd4491d801f1e1c78f100000"],
    "nwse-resize": ["nw-resize", "se-resize", "bd_double_arrow", "top_left_corner", "bottom_right_corner", "size_fdiag",
                    "c7088f0f3e6c8088236ef8e1e3e70000"],
    "help": ["question_arrow", "whats_this", "left_ptr_help", "d9ce0ab605698f320427677b458ad60b", "5c6cd98b3f3ebcb1f9c7f1c204630408"],
    "copy": ["dnd-copy", "1081e37283d90000800003c07f3ef6bf", "6407b0e94181790501fd1e167b474872", "08ffe1cb5fe6fc01f906f1c063814ccf"],
    "alias": ["link", "dnd-link", "3085a0e285430894940527032f8b26df", "640fb0e74195791501fd1ed57b41487f", "a2a266d0498c3104214a47bd64ab0fc8"],
    "context-menu": [],
    "zoom-in": [],
    "zoom-out": [],
    "wait": ["watch", "clock"],
    "progress": ["left_ptr_watch", "half-busy", "00000000000000020006000e7e9ffc3f", "08e8e1c95fe2fc01f976f1e063a24ccd",
                 "3ecb610c1bf2410f44200f48c40d3599"],
}


def build():
    shutil.rmtree(OUT, ignore_errors=True)
    cdir = os.path.join(OUT, "cursors")
    os.makedirs(cdir)
    tmp = tempfile.mkdtemp()
    for name, spec in shapes().items():
        frames = spec[0] if isinstance(spec[0], list) else [spec[0]]
        hx, hy = spec[1]
        delay = spec[2] if len(spec) > 2 else 0
        cfg = []
        for fi, body in enumerate(frames):
            svgp = os.path.join(tmp, f"{name}-{fi}.svg")
            with open(svgp, "w") as f:
                f.write(doc(body))
            for s in SIZES:
                png = os.path.join(tmp, f"{name}-{fi}-{s}.png")
                subprocess.run(["rsvg-convert", "-w", str(s), "-h", str(s), "-o", png, svgp], check=True)
                k = s / 32.0
                line = f"{s} {int(round(hx * k))} {int(round(hy * k))} {png}"
                if delay:
                    line += f" {delay}"
                cfg.append(line)
        cfgp = os.path.join(tmp, name + ".cfg")
        with open(cfgp, "w") as f:
            f.write("\n".join(cfg) + "\n")
        subprocess.run(["xcursorgen", cfgp, os.path.join(cdir, name)], check=True)
        for a in ALIASES.get(name, []):
            os.symlink(name, os.path.join(cdir, a))
    with open(os.path.join(OUT, "index.theme"), "w") as f:
        f.write("[Icon Theme]\nName=Fleuret-cursors\nComment=Fleuret Linux: old gold, edged in ink\nInherits=Adwaita\n")
    # a contact sheet for the docs and for checking by eye
    sheet = os.path.join(HERE, "..", "..", "docs", "screenshots", "cursors.png")
    cells = []
    for name, spec in shapes().items():
        body = spec[0][0] if isinstance(spec[0], list) else spec[0]
        cells.append((name, body))
    W, cols, cell = 96, 6, 110
    rows = (len(cells) + cols - 1) // cols
    parts = []
    for i, (name, body) in enumerate(cells):
        x, y = (i % cols) * cell + 7, (i // cols) * (cell + 16) + 8
        parts.append(f'<g transform="translate({x},{y}) scale(3)"><g filter="url(#cs)">{body}</g></g>'
                     f'<text x="{x + 48}" y="{y + 112}" font-family="EB Garamond" font-size="13" text-anchor="middle" fill="{INK}">{name}</text>')
    sv = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{cols * cell}" height="{rows * (cell + 16) + 8}">'
          f'<defs>{DEFS}</defs><rect width="100%" height="100%" fill="{C["creme"]}"/>{"".join(parts)}</svg>')
    sp = os.path.join(tmp, "sheet.svg")
    with open(sp, "w") as f:
        f.write(sv)
    subprocess.run(["rsvg-convert", "-o", sheet, sp], check=True)
    shutil.rmtree(tmp)
    print("wrote", os.path.normpath(OUT), len(os.listdir(cdir)), "cursor names")


if __name__ == "__main__":
    build()
