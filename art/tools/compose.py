#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Composite ornaments built from the kit: frames, corners, the trophy of
arms, tiling patterns, plates and wallpapers."""

import math
import random
import re

import kit
from kit import C, G, fmt, pt, lerp


# --------------------------------------------------------------------------
# the cartouche frame
# --------------------------------------------------------------------------

def frame_path(w, h, r, arch, dip, ox=0.0, oy=0.0):
    """Outline of a Louis XV frame: concave corners, an arched top that
    rises to a crest, a bottom with a gentle central dip."""
    s = w * 0.16
    d = (f"M0,{fmt(r)} "
            f"A{fmt(r)},{fmt(r)} 0 0 0 {fmt(r)},0 "
            f"L{fmt(w / 2 - s * 1.6)},0 "
            f"C{fmt(w / 2 - s * 0.9)},0 {fmt(w / 2 - s * 0.6)},{fmt(-arch)} {fmt(w / 2)},{fmt(-arch)} "
            f"C{fmt(w / 2 + s * 0.6)},{fmt(-arch)} {fmt(w / 2 + s * 0.9)},0 {fmt(w / 2 + s * 1.6)},0 "
            f"L{fmt(w - r)},0 "
            f"A{fmt(r)},{fmt(r)} 0 0 0 {fmt(w)},{fmt(r)} "
            f"L{fmt(w)},{fmt(h - r)} "
            f"A{fmt(r)},{fmt(r)} 0 0 0 {fmt(w - r)},{fmt(h)} "
            f"L{fmt(w / 2 + s)},{fmt(h)} "
            f"C{fmt(w / 2 + s * 0.4)},{fmt(h)} {fmt(w / 2 + s * 0.3)},{fmt(h + dip)} {fmt(w / 2)},{fmt(h + dip)} "
            f"C{fmt(w / 2 - s * 0.3)},{fmt(h + dip)} {fmt(w / 2 - s * 0.4)},{fmt(h)} {fmt(w / 2 - s)},{fmt(h)} "
            f"L{fmt(r)},{fmt(h)} "
            f"A{fmt(r)},{fmt(r)} 0 0 0 0,{fmt(h - r)} Z")
    return d


def moulding(d, band, style="gilt", prefix="g"):
    """A gilded moulding along a path: dark bed, gold band, highlight."""
    if style in ("gilt", "garde"):
        dark = C["or_sombre"] if style == "gilt" else G["or_sombre"]
        return (f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="{fmt(band * 1.25)}" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="url(#{prefix}-gold-v)" stroke-width="{fmt(band)}" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="#FFF3CF" stroke-width="{fmt(band * 0.14)}" '
                f'stroke-linejoin="round" opacity="0.75" transform="translate({fmt(-band * 0.18)},{fmt(-band * 0.18)})"/>'
                f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="{fmt(band * 0.1)}" '
                f'stroke-linejoin="round" opacity="0.7" transform="translate({fmt(band * 0.22)},{fmt(band * 0.22)})"/>')
    colour = C["encre"] if style == "engraved" else C["sanguine"]
    return (f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{fmt(band * 0.16)}" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{fmt(band * 0.08)}" '
            f'stroke-linejoin="round" transform="translate({fmt(band * 0.5)},{fmt(band * 0.5)}) '
            f'scale(1)" opacity="0.8"/>')


def cartouche(w, h, style="gilt", prefix="g", inner=None, garlands=True, seed=3):
    """A full cartouche: frame, crest shell, flanking scrolls, corner
    acanthus, bottom knot, optional garlands. (0,0) is the frame's top
    left; ornament spills outside the box, as it should."""
    rnd = random.Random(seed)
    m = min(w, h)
    r = m * 0.09
    arch = m * 0.07
    dip = m * 0.045
    band = max(2.0, m * 0.022)
    d = frame_path(w, h, r, arch, dip)
    out = []
    if inner:
        out.append(f'<path d="{d}" fill="{inner}"/>')
    # inner fillet, inset
    ins = band * 1.9
    d2 = frame_path(w - 2 * ins, h - 2 * ins, r * 0.8, arch * 0.85, dip * 0.8)
    out.append(moulding(d, band, style, prefix))
    fil = C["or_sombre"] if style in ("gilt", "garde") else (C["encre"] if style == "engraved" else C["sanguine"])
    out.append(f'<path d="{d2}" transform="translate({fmt(ins)},{fmt(ins)})" fill="none" '
               f'stroke="{fil}" stroke-width="{fmt(band * 0.22)}" opacity="0.8"/>')
    # crest: a rocaille shell with C-scrolls springing either side. The
    # right scroll is the left one mirrored, then rolled a little tighter,
    # because rococo is never quite symmetrical.
    sc = m * 0.2
    left_scroll = kit.c_scroll(w / 2 - sc * 0.82, -arch + sc * 0.02, sc, style=style, prefix=prefix,
                               angle=128, flip=True, curl=(1.25, 0.55), weight=1.0)
    right_scroll = kit.c_scroll(w / 2 - sc * 0.8, -arch + sc * 0.04, sc * 0.94, style=style,
                                prefix=prefix, angle=128, flip=True, curl=(1.1, 0.7), weight=1.0)
    out.append(left_scroll)
    out.append(f'<g transform="translate({fmt(w)},0) scale(-1,1)">{right_scroll}</g>')
    out.append(kit.acanthus(w / 2 - sc * 0.1, -arch + sc * 0.08, sc * 0.85, -128, curl=1,
                            style=style, prefix=prefix))
    out.append(kit.acanthus(w / 2 + sc * 0.1, -arch + sc * 0.08, sc * 0.85, -52, curl=-1,
                            style=style, prefix=prefix))
    out.append(kit.rocaille_shell(w / 2, -arch + sc * 0.1, sc * 0.55, style=style, prefix=prefix,
                                  asym=0.18))
    # corners: a small C-scroll hugging each concave corner, acanthus tuft
    cs = m * 0.15
    # each corner scroll lies along the frame's concave corner, rolling
    # outward at one end only, like a carved bracket
    for (cx, cy, sx, sy) in ((0, 0, 1, 1), (w, 0, -1, 1), (0, h, 1, -1), (w, h, -1, -1)):
        piece = kit.c_scroll(cs * 0.5, cs * 0.22, cs, style=style, prefix=prefix, angle=-35,
                             curl=(rnd.uniform(1.0, 1.25), 0.35), weight=0.9)
        piece += kit.acanthus(r * 0.15, r * 0.15, cs * 0.55, 45, curl=1, style=style, prefix=prefix)
        out.append(f'<g transform="translate({fmt(cx)},{fmt(cy)}) scale({sx},{sy})">{piece}</g>')
    # bottom knot: two acanthus leaves and a flower
    out.append(kit.acanthus(w / 2, h + dip, sc * 0.7, 160, curl=-1, style=style, prefix=prefix))
    out.append(kit.acanthus(w / 2, h + dip, sc * 0.7, 20, curl=1, style=style, prefix=prefix))
    out.append(kit.rose(w / 2, h + dip, sc * 0.16, style, prefix))
    if garlands:
        out.append(kit.garland(r * 1.2, r * 0.6, w * 0.3, r * 0.2, m * 0.16, style, prefix,
                               n=5, size=m * 0.018, seed=seed))
        out.append(kit.garland(w * 0.7, r * 0.2, w - r * 1.2, r * 0.6, m * 0.16, style, prefix,
                               n=5, size=m * 0.018, seed=seed + 1))
    return "\n".join(out)


def corner(size, style="gilt", prefix="g", seed=5):
    """A corner piece for the top-left of a panel, in a size x size box.
    Mirror it with transforms for the other corners."""
    s = size
    out = []
    band = s * 0.045
    d = f"M{fmt(s * 0.06)},{fmt(s)} L{fmt(s * 0.06)},{fmt(s * 0.34)} " \
        f"A{fmt(s * 0.28)},{fmt(s * 0.28)} 0 0 0 {fmt(s * 0.34)},{fmt(s * 0.06)} L{fmt(s)},{fmt(s * 0.06)}"
    out.append(moulding(d, band, style, prefix))
    out.append(kit.c_scroll(s * 0.27, s * 0.27, s * 0.42, style=style, prefix=prefix, angle=-45,
                            curl=(1.15, 0.75)))
    out.append(kit.acanthus(s * 0.2, s * 0.2, s * 0.38, 20, curl=1, style=style, prefix=prefix))
    out.append(kit.acanthus(s * 0.2, s * 0.2, s * 0.36, 70, curl=-1, style=style, prefix=prefix))
    out.append(kit.rose(s * 0.17, s * 0.17, s * 0.06, style, prefix))
    return "\n".join(out)


# --------------------------------------------------------------------------
# the trophy of arms (Garde)
# --------------------------------------------------------------------------

def flag(x, y, w, h, angle, colour, prefix="g", seed=1, mirror=False):
    """A regimental colour of the Ancien Régime on a pike: a white cross
    over a field powdered with gold lilies, fluttering."""
    rnd = random.Random(seed)
    sx = -1 if mirror else 1
    out = [f'<g transform="translate({fmt(x)},{fmt(y)}) rotate({fmt(angle)}) scale({sx},1)">']
    out.append(f'<path d="M0,0 L0,{fmt(-h * 2.4)}" stroke="{G["or_sombre"]}" stroke-width="{fmt(w * 0.05)}" stroke-linecap="round"/>')
    out.append(f'<path d="M0,{fmt(-h * 2.4)} l{fmt(-w * 0.05)},{fmt(-w * 0.16)} l{fmt(w * 0.05)},{fmt(-w * 0.1)} l{fmt(w * 0.05)},{fmt(w * 0.1)} Z" fill="url(#{prefix}-gold)"/>')
    top = -h * 2.35
    a = rnd.uniform(0.06, 0.1) * h

    def wave(t):           # vertical displacement of the cloth at x = t*w
        return a * math.sin(t * math.pi * 1.6)

    edge_top = " ".join(f"L{fmt(t * w)},{fmt(top + wave(t))}" for t in [i / 12 for i in range(13)])
    edge_bot = " ".join(f"L{fmt(t * w)},{fmt(top + h + wave(t))}" for t in [i / 12 for i in range(12, -1, -1)])
    cloth = f"M0,{fmt(top)} {edge_top} {edge_bot} Z"
    clip = f"flagclip{seed}"
    out.append(f'<clipPath id="{clip}"><path d="{cloth}"/></clipPath>')
    out.append(f'<path d="{cloth}" fill="{colour}"/>')
    # lilies powdered in the quarters, following the cloth
    sc = h / 300
    for i in range(4):
        for j in range(3):
            t = (i + 0.5) / 4
            yy = top + (j + 0.5) / 3 * h + wave(t)
            out.append(f'<g clip-path="url(#{clip})"><g transform="translate({fmt(t * w - 50 * sc)},{fmt(yy - 52 * sc)}) scale({fmt(sc)})">'
                       f'{kit.fleur("garde", prefix, detail=False)}</g></g>')
    # the white cross, square to the cloth
    vx = w * 0.5
    cross_v = f"M{fmt(vx)},{fmt(top + wave(0.5) - 2)} L{fmt(vx)},{fmt(top + h + wave(0.5) + 2)}"
    cross_h = "M0," + fmt(top + h / 2) + " " + " ".join(
        f"L{fmt(t * w)},{fmt(top + h / 2 + wave(t))}" for t in [i / 12 for i in range(13)])
    out.append(f'<g clip-path="url(#{clip})">'
               f'<path d="{cross_v}" stroke="{G["dentelle"]}" stroke-width="{fmt(h * 0.17)}"/>'
               f'<path d="{cross_h}" fill="none" stroke="{G["dentelle"]}" stroke-width="{fmt(h * 0.17)}"/></g>')
    out.append(f'<path d="{cloth}" fill="none" stroke="{G["encre"]}" stroke-width="0.6"/>')
    # gold fringe on the fly
    out.append(f'<path d="M{fmt(w)},{fmt(top + wave(1))} L{fmt(w)},{fmt(top + h + wave(1))}" '
               f'stroke="url(#{prefix}-gold)" stroke-width="{fmt(w * 0.04)}" stroke-dasharray="1.2 0.8"/>')
    out.append('</g>')
    return "\n".join(out)


def sabre(x, y, length, angle, prefix="g"):
    """A curved light-cavalry sabre with a stirrup hilt."""
    out = [f'<g transform="translate({fmt(x)},{fmt(y)}) rotate({fmt(angle)})">']
    L = length
    blade = (f"M0,0 C{fmt(L * 0.02)},{fmt(L * 0.35)} {fmt(L * 0.08)},{fmt(L * 0.7)} {fmt(L * 0.16)},{fmt(L)} "
             f"C{fmt(L * 0.11)},{fmt(L * 0.68)} {fmt(L * 0.07)},{fmt(L * 0.35)} {fmt(L * 0.045)},0 Z")
    out.append(f'<path d="{blade}" fill="url(#{prefix}-steel)" stroke="#3E444C" stroke-width="0.6"/>')
    out.append(f'<path d="M{fmt(-L * 0.06)},{fmt(-L * 0.01)} L{fmt(L * 0.1)},{fmt(-L * 0.01)}" stroke="url(#{prefix}-gold)" stroke-width="{fmt(L * 0.02)}" stroke-linecap="round"/>')
    out.append(f'<path d="M{fmt(L * 0.0)},{fmt(-L * 0.02)} L{fmt(-L * 0.005)},{fmt(-L * 0.16)}" stroke="{G["encre"]}" stroke-width="{fmt(L * 0.04)}" stroke-linecap="round"/>')
    out.append(f'<path d="M{fmt(-L * 0.06)},{fmt(-L * 0.01)} C{fmt(-L * 0.08)},{fmt(-L * 0.08)} {fmt(-L * 0.05)},{fmt(-L * 0.17)} {fmt(-L * 0.005)},{fmt(-L * 0.175)}" '
               f'fill="none" stroke="url(#{prefix}-gold)" stroke-width="{fmt(L * 0.012)}"/>')
    out.append(f'<circle cx="{fmt(-L * 0.005)}" cy="{fmt(-L * 0.18)}" r="{fmt(L * 0.018)}" fill="url(#{prefix}-gold)"/>')
    out.append('</g>')
    return "\n".join(out)


def drum(cx, cy, r, prefix="g"):
    h = r * 1.15
    out = []
    out.append(f'<rect x="{fmt(cx - r)}" y="{fmt(cy - h / 2)}" width="{fmt(2 * r)}" height="{fmt(h)}" fill="{G["habit"]}" stroke="{G["encre"]}" stroke-width="0.8"/>')
    # rope lacing
    n = 6
    for i in range(n):
        x0 = cx - r + 2 * r * i / n
        x1 = cx - r + 2 * r * (i + 0.5) / n
        x2 = cx - r + 2 * r * (i + 1) / n
        out.append(f'<path d="M{fmt(x0)},{fmt(cy - h / 2 + 3)} L{fmt(x1)},{fmt(cy + h / 2 - 3)} L{fmt(x2)},{fmt(cy - h / 2 + 3)}" fill="none" stroke="{G["dentelle"]}" stroke-width="1"/>')
    for yy in (cy - h / 2, cy + h / 2):
        out.append(f'<ellipse cx="{fmt(cx)}" cy="{fmt(yy)}" rx="{fmt(r)}" ry="{fmt(r * 0.22)}" fill="{G["parement"]}" stroke="{G["encre"]}" stroke-width="0.8"/>')
    out.append(f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy - h / 2)}" rx="{fmt(r * 0.88)}" ry="{fmt(r * 0.17)}" fill="#E9DFC9"/>')
    out.append(f'<g transform="translate({fmt(cx - 10)},{fmt(cy - 10)}) scale(0.2)">{kit.fleur("garde", prefix, detail=False)}</g>')
    return "\n".join(out)


def trophee(size, prefix="g", seed=11):
    """Trophée d'armes in a size x size box: crossed colours and sabres,
    a drum, laurel, all tied with an amaranth ribbon."""
    s = size / 200.0
    out = [f'<g transform="scale({fmt(s)})">']
    out.append(flag(100, 172, 74, 44, -36, G["habit_clair"], prefix, seed))
    out.append(flag(100, 172, 74, 44, 36, G["habit_clair"], prefix, seed + 1, mirror=True))
    out.append(sabre(62, 62, 140, -35, prefix))
    out.append(sabre(138, 62, 140, 35, prefix).replace("rotate(35)", "rotate(35) scale(-1,1)"))
    # laurel branches
    for side in (-1, 1):
        for i in range(9):
            t = i / 8
            x = 100 + side * (18 + 46 * math.sin(t * 1.3))
            y = 178 - t * 70
            out.append(kit.leaf(x, y, 15, -90 + side * (40 - t * 20), 0.3, "garde", prefix))
    out.append(drum(100, 150, 26, prefix))
    # ribbon bow
    out.append(f'<path d="M100,118 C82,104 70,112 76,124 C82,132 94,124 100,118 Z" fill="{G["amarante"]}" stroke="{G["encre"]}" stroke-width="0.7"/>')
    out.append(f'<path d="M100,118 C118,104 130,112 124,124 C118,132 106,124 100,118 Z" fill="{G["amarante"]}" stroke="{G["encre"]}" stroke-width="0.7"/>')
    out.append(f'<path d="M98,120 C92,136 86,150 80,162 L86,163 C92,150 98,138 101,121 Z" fill="{G["amarante"]}" stroke="{G["encre"]}" stroke-width="0.6"/>')
    out.append(f'<path d="M102,120 C108,136 114,150 120,162 L114,163 C108,150 102,138 99,121 Z" fill="{G["amarante"]}" stroke="{G["encre"]}" stroke-width="0.6"/>')
    out.append(f'<circle cx="100" cy="119" r="4.5" fill="{G["amarante"]}" stroke="{G["encre"]}" stroke-width="0.7"/>')
    out.append('</g>')
    return "\n".join(out)


# --------------------------------------------------------------------------
# tiling patterns
# --------------------------------------------------------------------------

def marquetry_tile(t=48, wood=None):
    """Treillage à fleurettes: a diagonal lattice of veneer strips with a
    tiny quatrefoil at each crossing. Tiles seamlessly at t x t."""
    wood = wood or {"ground": "#B9874B", "dark": "#6B4423", "strip": "#E2C690",
                    "flower": "#8E2A55", "heart": "#E3C982"}
    out = [f'<rect width="{t}" height="{t}" fill="{wood["ground"]}"/>']
    # grain: fine diagonal lines
    for i in range(-t, 2 * t, 3):
        out.append(f'<path d="M{i},0 L{i + t},{t}" stroke="{wood["dark"]}" stroke-width="0.25" opacity="0.25"/>')
    w = t * 0.09
    for (x0, y0, x1, y1) in ((0, 0, t, t), (t, 0, 0, t), (-t / 2, t / 2, t / 2, 3 * t / 2),
                             (t / 2, -t / 2, 3 * t / 2, t / 2), (t / 2, -t / 2, -t / 2, t / 2),
                             (3 * t / 2, t / 2, t / 2, 3 * t / 2)):
        out.append(f'<path d="M{fmt(x0)},{fmt(y0)} L{fmt(x1)},{fmt(y1)}" stroke="{wood["dark"]}" stroke-width="{fmt(w * 1.5)}"/>')
        out.append(f'<path d="M{fmt(x0)},{fmt(y0)} L{fmt(x1)},{fmt(y1)}" stroke="{wood["strip"]}" stroke-width="{fmt(w)}"/>')
    for (cx, cy) in ((0, 0), (t, 0), (0, t), (t, t), (t / 2, t / 2)):
        for k in range(4):
            a = math.radians(45 + 90 * k)
            px, py = cx + math.cos(a) * t * 0.06, cy + math.sin(a) * t * 0.06
            out.append(f'<circle cx="{fmt(px)}" cy="{fmt(py)}" r="{fmt(t * 0.05)}" fill="{wood["flower"]}"/>')
        out.append(f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(t * 0.035)}" fill="{wood["heart"]}"/>')
    return "\n".join(out)


def brocade_tile(t=96, ground=None, figure=None, prefix="g"):
    """A damask repeat: the lily inside an ogival lattice of acanthus,
    woven tone-on-tone. Half-drop tile, seamless at t x t."""
    ground = ground or C["bleu_roi"]
    figure = figure or "#2A4890"
    out = [f'<rect width="{t}" height="{t}" fill="{ground}"/>']

    def motif(cx, cy, sc):
        fl = kit.fleur("flat-blue", prefix, detail=False).replace(
            f'fill="{C["bleu_roi"]}"', f'fill="{figure}"')
        return f'<g transform="translate({fmt(cx - 50 * sc)},{fmt(cy - 52 * sc)}) scale({fmt(sc)})">{fl}</g>'

    # ogee lattice made of thin S-curves
    for (ox, oy) in ((0, 0), (t, 0), (0, t), (t, t), (t / 2, t / 2), (-t / 2, t / 2), (t * 1.5, t / 2),
                     (t / 2, -t / 2), (t / 2, t * 1.5)):
        d = (f"M{fmt(ox)},{fmt(oy - t / 2)} C{fmt(ox + t * 0.32)},{fmt(oy - t * 0.25)} "
             f"{fmt(ox + t * 0.32)},{fmt(oy + t * 0.25)} {fmt(ox)},{fmt(oy + t / 2)} "
             f"C{fmt(ox - t * 0.32)},{fmt(oy + t * 0.25)} {fmt(ox - t * 0.32)},{fmt(oy - t * 0.25)} {fmt(ox)},{fmt(oy - t / 2)} Z")
        out.append(f'<path d="{d}" fill="none" stroke="{figure}" stroke-width="{fmt(t * 0.02)}"/>')
    out.append(motif(t / 2, t / 2, t / 320))
    for (cx, cy) in ((0, 0), (t, 0), (0, t), (t, t)):
        out.append(motif(cx, cy, t / 320))
    # little leaves at the lattice crossings
    for (cx, cy) in ((t / 2, 0), (t / 2, t), (0, t / 2), (t, t / 2)):
        out.append(f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(t * 0.028)}" fill="{figure}"/>')
    return "\n".join(out)


def seme_tile(t=60, ground=None, prefix="g", style="garde"):
    """Semé de lis: small gold lilies powdered in a quincunx."""
    ground = ground or G["habit"]
    out = [f'<rect width="{t}" height="{t}" fill="{ground}"/>']
    sc = t / 520
    for (cx, cy) in ((t / 4, t / 4), (3 * t / 4, 3 * t / 4)):
        out.append(f'<g transform="translate({fmt(cx - 50 * sc)},{fmt(cy - 52 * sc)}) scale({fmt(sc)})">'
                   f'{kit.fleur(style, prefix, detail=False)}</g>')
    return "\n".join(out)


def pattern_def(pid, tile, t, body):
    return (f'<pattern id="{pid}" width="{fmt(t)}" height="{fmt(t)}" patternUnits="userSpaceOnUse">'
            f'{body}</pattern>')


# --------------------------------------------------------------------------
# lettering
# --------------------------------------------------------------------------

SERIF = "'Cormorant Garamond', 'EB Garamond', 'Linux Libertine O', 'Linux Libertine', Garamond, 'DejaVu Serif', serif"


def text(x, y, s, size, colour, anchor="middle", italic=False, spacing=0, weight="normal", caps=False):
    style = "italic" if italic else "normal"
    sv = "small-caps" if caps else "normal"
    return (f'<text x="{fmt(x)}" y="{fmt(y)}" font-family="{SERIF}" font-size="{fmt(size)}" '
            f'font-style="{style}" font-variant="{sv}" font-weight="{weight}" fill="{colour}" '
            f'text-anchor="{anchor}" letter-spacing="{fmt(spacing)}">{s}</text>')


# --------------------------------------------------------------------------
# the shell's ornament: grounds, lace, brackets, frames
# --------------------------------------------------------------------------

def _flat(piece, colour):
    """The outline of a kit shape, filled flat: for woven and inlaid work."""
    d = re.search(r'd="([^"]+)"', piece).group(1)
    return f'<path d="{d}" fill="{colour}"/>'


def damask_tile(t=96, ground=None, figure=None, sheen=None):
    """Damas à palmettes, woven: an ogival lattice with a palmette of
    acanthus in each compartment. The figure is satin on a twill ground,
    so it stands a thread proud and catches the light (the `silk`
    filter), and fine twill lines cross the ground. No lily: this ground
    goes under whole panels, and the lily is kept for where it means
    something. Half-drop repeat, seamless at t x t."""
    ground = ground or C["creme"]
    figure = figure or "#E9DDBF"
    sheen = sheen or "#FFFFFF"
    out = [f'<rect width="{t}" height="{t}" fill="{ground}"/>']
    for i in range(-t, t * 2, 3):       # the twill
        out.append(f'<path d="M{i},0 l{t},{t}" stroke="{figure}" stroke-width="0.5" opacity="0.4"/>')
    fig = []
    for (ox, oy) in ((0, 0), (t, 0), (0, t), (t, t), (t / 2, t / 2), (-t / 2, t / 2), (t * 1.5, t / 2),
                     (t / 2, -t / 2), (t / 2, t * 1.5)):
        for k, sw in ((0.33, 0.026), (0.27, 0.012)):
            d = (f"M{fmt(ox)},{fmt(oy - t / 2)} C{fmt(ox + t * k)},{fmt(oy - t * 0.25)} "
                 f"{fmt(ox + t * k)},{fmt(oy + t * 0.25)} {fmt(ox)},{fmt(oy + t / 2)} "
                 f"C{fmt(ox - t * k)},{fmt(oy + t * 0.25)} {fmt(ox - t * k)},{fmt(oy - t * 0.25)} {fmt(ox)},{fmt(oy - t / 2)} Z")
            fig.append(f'<path d="{d}" fill="none" stroke="{figure}" stroke-width="{fmt(t * sw)}"/>')

    def palmette(cx, cy, s):
        p = []
        for a, ln in ((-90, 1.0), (-58, 0.86), (-122, 0.86), (-26, 0.62), (-154, 0.62)):
            p.append(_flat(kit.leaf(cx, cy, s * ln, a, 0.3, "flat-cream"), figure))
        for a, ln in ((90, 0.55), (60, 0.4), (120, 0.4)):
            p.append(_flat(kit.leaf(cx, cy + s * 0.08, s * ln, a, 0.28, "flat-cream"), figure))
        for side in (-1, 1):
            p.append(_flat(kit.c_scroll(cx + side * s * 0.34, cy + s * 0.16, s * 0.5, style="flat-cream",
                                        angle=90 + side * 62, flip=side > 0, curl=(1.1, 0.5)), figure))
        p.append(f'<circle cx="{fmt(cx)}" cy="{fmt(cy + s * 0.04)}" r="{fmt(s * 0.11)}" fill="{figure}"/>')
        return "".join(p)

    s = t * 0.2
    fig.append(palmette(t / 2, t / 2 + s * 0.2, s))
    for (cx, cy) in ((0, 0), (t, 0), (0, t), (t, t)):
        fig.append(palmette(cx, cy + s * 0.2, s))
    for (cx, cy) in ((t / 2, 0), (t / 2, t), (0, t / 2), (t, t / 2)):
        fig.append(f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(t * 0.03)}" fill="{figure}"/>')
    out.append(f'<g filter="url(#silk)">{"".join(fig)}</g>')
    return "\n".join(out)


# Woods. Cour: tulipwood, kingwood and satinwood, with an amaranth
# flower. Garde: Boulle work, brass on ebony and red tortoiseshell.
WOODS = {
    "cour": {"ground": "#B9874B", "dark": "#6B4423", "strip": "#E2C690", "flower": "#8E2A55",
             "heart": "#E3C982", "light": "#E6CB95", "mid": "#B9874B", "deep": "#6B4423",
             "ebony": "#3A2616", "box": "#EAD7A4"},
    "garde": {"ground": "#2A1512", "dark": "#0E0806", "strip": "#C29A44", "flower": "#A3232E",
              "heart": "#E8D08E", "light": "#C9A24C", "mid": "#5A1F1A", "deep": "#17100D",
              "ebony": "#0E0806", "box": "#E8D08E"},
}


# Stained and natural veneers for flower marquetry. Garde: Boulle work,
# so everything is brass or pewter let into the shell.
INLAY = {
    "cour": {"stem": "#4A3220", "leaf": ("#7C8552", "#5F6B3D", "#93996A"), "rose": ("#B4614F", "#D0907A", "#ECD3B2"),
             "tulip": ("#C99A3A", "#E3C982"), "bird": ("#6F8388", "#E6CB95"), "wing": ("#EAD7A4", "#C48A5A"),
             "ribbon": "#3B5FA8", "line": "#3A2616"},
    "garde": {"stem": "#C9A24C", "leaf": ("#C9A24C", "#B58F3C", "#D9B766"), "rose": ("#BDBBB2", "#D8D6CC", "#E8D08E"),
              "tulip": ("#D9B766", "#E8D08E"), "bird": ("#BDBBB2", "#E8D08E"), "wing": ("#D9B766", "#BDBBB2"),
              "ribbon": "#A3232E", "line": "#0E0806"},
}


def _inlay_rose(cx, cy, r, tones, line, seed=1):
    """A rose cut from three veneers, darkest outside."""
    rnd = random.Random(seed)
    out = []
    for (n, rr, pr), tone in zip(((6, 0.7, 0.5), (5, 0.42, 0.4), (4, 0.18, 0.3)), tones):
        off = rnd.uniform(0, 6.28)
        for i in range(n):
            a = off + i * 2 * math.pi / n
            px, py = cx + math.cos(a) * r * rr, cy + math.sin(a) * r * rr
            out.append(f'<ellipse cx="{fmt(px)}" cy="{fmt(py)}" rx="{fmt(r * pr)}" ry="{fmt(r * pr * 0.8)}" '
                       f'transform="rotate({fmt(math.degrees(a) + 90)} {fmt(px)} {fmt(py)})" fill="{tone}" '
                       f'stroke="{line}" stroke-width="{fmt(r * 0.035)}"/>')
    out.append(f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r * 0.13)}" fill="{tones[0]}" stroke="{line}" stroke-width="{fmt(r * 0.03)}"/>')
    return "".join(out)


def _inlay_tulip(x, y, size, angle, tones, line):
    a = math.radians(angle)
    cx, cy = x + math.cos(a) * size * 0.5, y + math.sin(a) * size * 0.5
    petals = "".join(kit.recolour(kit.leaf(x, y, size, angle + d, w, "gilt"), tones[i % 2], line)
                     for i, (d, w) in enumerate(((-22, 0.42), (22, 0.42), (0, 0.46))))
    return petals


def _inlay_spray(x, y, length, angle, bend, seed, tones, leaves=8, flower="rose", scale=1.0):
    """A branch let into the ground: stem, leaves in two or three greens,
    a bud on the way and a flower at the end."""
    rnd = random.Random(seed)
    a = math.radians(angle)
    pts, px, py = [(x, y)], x, y
    n = 30
    for i in range(n):
        a += bend * 2.0 / n + 0.5 * math.sin(i / n * math.pi * 2) / n
        px += math.cos(a) * length / n
        py += math.sin(a) * length / n
        pts.append((px, py))
    line = tones["line"]
    out = [f'<path d="{kit.ribbon(pts, kit.taper(len(pts), length * 0.012, length * 0.016, length * 0.005))}" fill="{tones["stem"]}"/>']
    for k in range(leaves):
        i = int((k + 0.6) / leaves * n * 0.9)
        qx, qy = pts[i]
        ta = math.degrees(math.atan2(pts[i + 1][1] - qy, pts[i + 1][0] - qx))
        side = 1 if k % 2 else -1
        size = length * rnd.uniform(0.13, 0.19) * (1 - 0.25 * k / leaves) * scale
        if k % 4 == 2:
            out.append(_inlay_tulip(qx, qy, size * 0.9, ta + side * 50, tones["tulip"], line))
        else:
            out.append(kit.recolour(kit.leaf(qx, qy, size, ta + side * rnd.uniform(36, 58), 0.36, "gilt"),
                                    tones["leaf"][k % 3], line))
    if flower == "rose":
        out.append(_inlay_rose(px, py, length * 0.11 * scale, tones["rose"], line, seed))
    else:
        out.append(_inlay_tulip(px, py, length * 0.2 * scale, math.degrees(a), tones["tulip"], line))
    return "".join(out)


def bouquet(w, h, dress="cour"):
    """Marqueterie de fleurs: a panel of veneer with flowers let into it.
    A ribbon ties the middle; a full rose sits on the knot; branches of
    roses and tulips run out to either side, not quite alike; a bird has
    come down on the right-hand one and a butterfly is over the left.
    Two fillets of stringing frame it, and the grain runs through
    everything, as it does when it is all one surface."""
    woods, t = WOODS[dress], INLAY[dress]
    line = t["line"]
    cx, cy = w / 2, h / 2
    u = h / 60.0
    b = [f'<rect width="{w}" height="{h}" fill="{woods["mid"]}"/>',
         f'<rect x="{fmt(3 * u)}" y="{fmt(3 * u)}" width="{fmt(w - 6 * u)}" height="{fmt(h - 6 * u)}" fill="{woods["ground"]}" '
         f'stroke="{woods["ebony"]}" stroke-width="{fmt(1.2 * u)}"/>',
         f'<rect x="{fmt(5 * u)}" y="{fmt(5 * u)}" width="{fmt(w - 10 * u)}" height="{fmt(h - 10 * u)}" fill="none" '
         f'stroke="{woods["box"]}" stroke-width="{fmt(0.8 * u)}"/>']
    reach = w / 2 - 20 * u
    inside = []
    for sx, seed, bend in ((1, 4, -0.07), (-1, 9, -0.1)):
        br = _inlay_spray(10 * u, 2 * u, reach, 4, bend, seed, t, leaves=int(reach / (15 * u)), scale=0.5 * 150 * u / reach)
        br += _inlay_spray(8 * u, 2 * u, reach * 0.34, 28, -0.5, seed + 2, t, leaves=3, flower="tulip", scale=1.0)
        br += _inlay_spray(8 * u, -2 * u, reach * 0.36, -30, 0.5, seed + 5, t, leaves=3, flower="tulip", scale=1.0)
        inside.append(f'<g transform="translate({fmt(cx)},{fmt(cy)}) scale({sx},1)">{br}</g>')
    kit._ids[0] += 1
    cid = "clip%d" % kit._ids[0]
    b.append(f'<clipPath id="{cid}"><rect x="{fmt(6 * u)}" y="{fmt(6 * u)}" width="{fmt(w - 12 * u)}" height="{fmt(h - 12 * u)}"/></clipPath>'
             f'<g clip-path="url(#{cid})">{"".join(inside)}</g>')
    # the ribbon and the rose on its knot
    for sx in (1, -1):
        loop = (f"M0,2 C{6 * u},-{10 * u} {20 * u},-{12 * u} {17 * u},-{2 * u} C{15 * u},{3 * u} {7 * u},{3 * u} 0,2 Z"
                f" M{2 * u},{4 * u} C{8 * u},{10 * u} {10 * u},{18 * u} {16 * u},{21 * u} L{11 * u},{21 * u} C{6 * u},{15 * u} {3 * u},{9 * u} 0,{5 * u} Z")
        b.append(f'<g transform="translate({fmt(cx)},{fmt(cy)}) scale({sx},1)"><path d="{loop}" fill="{t["ribbon"]}" '
                 f'stroke="{line}" stroke-width="{fmt(0.5 * u)}"/></g>')
    b.append(_inlay_rose(cx, cy, 10 * u, t["rose"], line, 7))
    bird = kit.recolour(kit.bird(cx + reach * 0.62, cy + 5 * u, 26 * u, "gilt"), t["bird"][0], line)
    b.append(bird)
    b.append(kit.recolour(kit.butterfly(cx - reach * 0.6, cy - 12 * u, 15 * u, "gilt", angle=-18), t["wing"][0], line))
    return f'<g filter="url(#grain)">{"".join(b)}</g>'


def cube_tile(woods, hw=7, a=8):
    """Parquetry in tumbling blocks: each cube is three lozenges of veneer,
    light on top, mid to the left and dark to the right, so the flat
    surface reads as a field of little steps. Seamless at 2 hw x 3 a."""
    w, h = 2 * hw, 3 * a
    out = [f'<rect width="{w}" height="{h}" fill="{woods["mid"]}"/>']

    def cube(cx, cy):
        top = f"M{fmt(cx)},{fmt(cy - a)} L{fmt(cx + hw)},{fmt(cy - a / 2)} L{fmt(cx)},{fmt(cy)} L{fmt(cx - hw)},{fmt(cy - a / 2)} Z"
        left = f"M{fmt(cx - hw)},{fmt(cy - a / 2)} L{fmt(cx)},{fmt(cy)} L{fmt(cx)},{fmt(cy + a)} L{fmt(cx - hw)},{fmt(cy + a / 2)} Z"
        right = f"M{fmt(cx + hw)},{fmt(cy - a / 2)} L{fmt(cx)},{fmt(cy)} L{fmt(cx)},{fmt(cy + a)} L{fmt(cx + hw)},{fmt(cy + a / 2)} Z"
        p = [f'<path d="{top}" fill="{woods["light"]}"/>', f'<path d="{left}" fill="{woods["mid"]}"/>',
             f'<path d="{right}" fill="{woods["deep"]}"/>']
        # the grain of each veneer runs its own way
        for i in (-0.5, 0, 0.5):
            p.append(f'<path d="M{fmt(cx - hw * 0.6)},{fmt(cy - a / 2 + i * a * 0.35)} L{fmt(cx + hw * 0.6)},{fmt(cy - a / 2 + i * a * 0.35)}" '
                     f'stroke="{woods["mid"]}" stroke-width="0.3" opacity="0.5"/>')
            p.append(f'<path d="M{fmt(cx - hw * (0.5 + i * 0.5))},{fmt(cy - a * 0.2 - i * a * 0.25)} l0,{fmt(a * 0.9)}" '
                     f'stroke="{woods["deep"]}" stroke-width="0.3" opacity="0.4"/>')
        for d in (top, left, right):
            p.append(f'<path d="{d}" fill="none" stroke="{woods["ebony"]}" stroke-width="0.35" opacity="0.7"/>')
        return "".join(p)

    for (cx, cy) in ((0, 0), (w, 0), (hw, 1.5 * a), (0, 3 * a), (w, 3 * a), (hw, -1.5 * a), (hw, 4.5 * a),
                     (-hw, 1.5 * a), (w + hw, 1.5 * a)):
        out.append(cube(cx, cy))
    return f'<g filter="url(#grain)">{"".join(out)}</g>'


def frieze(p=32, style="gilt", prefix="g"):
    """Dentelle: lace to hang under a moulding, like the edge of a
    valance. A row of deep scallops, each an inverted C-scroll whose ends
    roll up to the rule; a bead and a little scallop shell hanging where two meet, a bud
    hanging from the bottom of each. Repeats every p; (0,0) is on the
    rule, and it hangs about 0.6 p below."""
    out = []
    arch = kit.c_scroll(0, 0, p * 1.04, style=style, prefix=prefix, curl=(1.0, 1.0), weight=0.8)
    for k in range(-1, 3):
        x = k * p + p / 2
        out.append(f'<g transform="translate({fmt(x)},{fmt(p * 0.36)}) scale(1,-1.45)">{arch}</g>')
        out.append(kit.leaf(x, p * 0.5, p * 0.13, 90, 0.4, style, prefix))
        out.append(kit.rose(x, p * 0.5, p * 0.05, style, prefix))
    for k in range(-1, 3):
        x = k * p
        out.append(f'<g transform="translate({fmt(x)},{fmt(p * 0.14)}) scale(1,-1)">'
                   f'{kit.coquille(0, 0, p * 0.3, style, prefix, ribs=7, spread=150)}</g>')
        out.append(kit.rose(x, p * 0.12, p * 0.07, style, prefix))
    return kit.relief("\n".join(out))


def _hook(cs, style, prefix, curl=(1.2, 0.4)):
    """The scroll and leaf that turn a frame's concave corner."""
    return (kit.c_scroll(cs * 0.42, -cs * 0.2, cs, style=style, prefix=prefix, angle=-35, curl=curl, weight=0.9)
            + kit.acanthus(1, -1, cs * 0.5, 45, curl=1, style=style, prefix=prefix))


def apron(w, h, style="gilt", prefix="g", inner=None):
    """The bar's cartouche in full dress: the apron of a console table.
    Open at the top where it joins the bar; concave corners with a scroll
    on each; a rocaille shell hanging at the dip between two acanthus
    leaves; and from each corner a swag of flowers caught up to the bar's
    rule by a knot of leaves. All of it stands in relief and throws a
    shadow, the apron itself included. (0,0) is the top left of the
    opening; ornament runs about 100 to either side and 30 below."""
    r, dip, band = 9, 5, 2.6
    s = w * 0.11
    run = (f"M0,0 L0,{fmt(h - r)} A{fmt(r)},{fmt(r)} 0 0 0 {fmt(r)},{fmt(h)} "
           f"L{fmt(w / 2 - s)},{fmt(h)} "
           f"C{fmt(w / 2 - s * 0.4)},{fmt(h)} {fmt(w / 2 - s * 0.3)},{fmt(h + dip)} {fmt(w / 2)},{fmt(h + dip)} "
           f"C{fmt(w / 2 + s * 0.3)},{fmt(h + dip)} {fmt(w / 2 + s * 0.4)},{fmt(h)} {fmt(w / 2 + s)},{fmt(h)} "
           f"L{fmt(w - r)},{fmt(h)} A{fmt(r)},{fmt(r)} 0 0 0 {fmt(w)},{fmt(h - r)} L{fmt(w)},0")
    out, carved = [], []
    for (cx, sx, seed) in ((0, 1, 3), (w, -1, 4)):
        swag = kit.garland(-88, 4, -10, 7, 13, style, prefix, n=4, size=2.5, seed=seed)
        swag += kit.acanthus(-88, 4, 14, 200, curl=-1, style=style, prefix=prefix)
        swag += kit.acanthus(-88, 4, 11, 110, curl=1, style=style, prefix=prefix)
        swag += kit.rose_full(-88, 5, 5.5, style, prefix, seed)
        swag += kit.rose_full(-49, 16, 6.5, style, prefix, seed + 4)
        carved.append(f'<g transform="translate({fmt(cx)},0) scale({sx},1)">{swag}</g>')
    out.append(kit.relief("\n".join(carved)))
    if inner:
        # the shadow the apron throws on what is behind it, then its ground
        out.append(f'<path d="{run} Z" fill="#150E06" opacity="0.5" filter="url(#flou-4)" transform="translate(1.5,4)"/>')
        out.append(f'<path d="{run} Z" fill="{inner}"/>')
        out.append(kit.inset_shadow(run + " Z", width=7, blur=2, opacity=0.35, dx=0.5, dy=-1.5))
    carved = [moulding(run, band, style, prefix)]
    for (cx, sx, curl) in ((0, 1, (1.2, 0.4)), (w, -1, (1.05, 0.5))):
        carved.append(f'<g transform="translate({fmt(cx)},{fmt(h)}) scale({sx},-1)">{_hook(27, style, prefix, curl)}</g>')
    carved.append(kit.acanthus(w / 2, h + dip - 1, 19, 152, curl=-1, style=style, prefix=prefix))
    carved.append(kit.acanthus(w / 2, h + dip - 1, 19, 28, curl=1, style=style, prefix=prefix))
    carved.append(f'<g transform="translate({fmt(w / 2)},{fmt(h + dip - 4)}) scale(1,-1)">'
                  f'{kit.coquille(0, 0, 21, style, prefix, ribs=9)}</g>')
    out.append(kit.relief("\n".join(carved)))
    return "\n".join(out)


def bracket(style="gilt", prefix="g"):
    """A carved bracket for the end of the bar. It springs from the bar's
    rule at (0,0) and fills the corner beneath it: a scallop shell in
    the angle with a palm behind it, a scroll turning under it, and a
    branch of roses running in along the rule. Drawn for the left end;
    mirror it for the right. About 130 x 40."""
    out = [kit.palm(18, 4, 44, 28, style, prefix, bend=0.5, n=8),
           kit.spray(40, 6, 84, 4, style, prefix, bend=0.12, seed=6, leaves=6),
           f'<g transform="translate(46,2) scale(-1.5,-1.5)">{_hook(22, style, prefix)}</g>',
           f'<g transform="translate(21,2) scale(1,-1)">{kit.coquille(0, 0, 19, style, prefix, ribs=9)}</g>']
    return kit.relief("\n".join(out))


def _crest(sc, style, prefix):
    out = [kit.palm(-sc * 0.05, 0, sc * 1.0, -138, style, prefix, bend=-0.55, n=9),
           kit.palm(sc * 0.05, 0, sc * 0.92, -42, style, prefix, bend=0.55, n=9)]
    for sx, k in ((1, 1.0), (-1, 0.9)):
        piece = kit.s_scroll(sc * 1.05 * k, -sc * 0.1, sc * 1.35 * k, style=style, prefix=prefix,
                             weight=0.85, angle=-12, curl=(1.1, 0.9))
        piece += kit.leaf(sc * 1.72 * k, -sc * 0.2, sc * 0.3, -40, 0.32, style, prefix)
        piece += kit.leaf(sc * 1.72 * k, -sc * 0.2, sc * 0.26, 30, 0.32, style, prefix)
        piece += kit.rose_full(sc * 1.66 * k, -sc * 0.22, sc * 0.2, style, prefix, 3 + sx)
        out.append(f'<g transform="scale({sx},1)">{piece}</g>')
    out.append(kit.coquille(0, sc * 0.12, sc * 0.72, style, prefix, ribs=11))
    return "\n".join(out)


def crest(sc=40, style="gilt", prefix="g"):
    """The crest of a frame, to set on any panel's top edge: a scallop
    shell before two crossed palms, and an S-scroll running out along
    the edge on either side, the right one a little shorter, each ending
    in a rose. (0,0) is the middle of the edge; it stands about 1.0 sc
    above it and runs 1.9 sc to either side."""
    return kit.relief(_crest(sc, style, prefix), big=sc > 55)


def flourish(w=360, style="gilt", prefix="g"):
    """A rule with a life of its own: a small shell in the middle, an
    S-scroll leaving it on either side and thinning to a hair, a leaf or
    two on the way. (0,0) is the middle; about 22 high."""
    out = []
    half = w / 2
    for sx in (1, -1):
        n = 60
        spine = [(16 + (half - 18) * i / n, 2.0 * math.sin(i / n * math.pi * 2.0) * (1 - i / n)) for i in range(n + 1)]
        widths = [0.25 + 1.5 * (1 - i / n) ** 1.6 for i in range(n + 1)]
        piece = f'<path d="{kit.ribbon(spine, widths)}" {kit.ink(style, prefix, 0.6)}/>'
        piece += kit.s_scroll(34, -1, 46, style=style, prefix=prefix, weight=0.75, angle=-10, curl=(1.1, 0.9))
        piece += kit.leaf(66, 0, 11, -28, 0.3, style, prefix)
        piece += kit.leaf(half * 0.62, 0.5, 8, 24, 0.3, style, prefix)
        piece += kit.rose(half - 4, 0, 1.7, style, prefix)
        out.append(f'<g transform="scale({sx},1)">{piece}</g>')
    out.append(kit.acanthus(0, 3, 13, 150, curl=-1, style=style, prefix=prefix))
    out.append(kit.acanthus(0, 3, 13, 30, curl=1, style=style, prefix=prefix))
    out.append(kit.coquille(0, 7, 11, style, prefix, ribs=7))
    return kit.relief("\n".join(out))


def medallion(w=34, h=28, style="gilt", prefix="g", inner=None):
    """A small oval frame for one numeral: a gilt ring round a ground of
    its own, a shell on top, a knot of leaves beneath. (0,0) is its
    centre."""
    dark = C["or_sombre"] if style == "gilt" else G["or_sombre"]
    rx, ry = w / 2 - 4, h / 2 - 5
    out = []
    if inner:
        out.append(f'<ellipse rx="{fmt(rx)}" ry="{fmt(ry)}" fill="{inner}"/>')
        out.append(f'<ellipse rx="{fmt(rx - 1)}" ry="{fmt(ry - 1)}" fill="none" stroke="#150E06" stroke-opacity="0.35" '
                   f'stroke-width="2.5" filter="url(#flou-2)" transform="translate(0.6,1.2)"/>')
    carved = [f'<ellipse rx="{fmt(rx)}" ry="{fmt(ry)}" fill="none" stroke="{dark}" stroke-width="2.6"/>',
              f'<ellipse rx="{fmt(rx)}" ry="{fmt(ry)}" fill="none" stroke="url(#{prefix}-gold-v)" stroke-width="1.8"/>',
              kit.leaf(0, ry, 6, 150, 0.34, style, prefix), kit.leaf(0, ry, 6, 30, 0.34, style, prefix),
              kit.rose(0, ry, 1.6, style, prefix),
              kit.coquille(0, -ry + 2.5, 6, style, prefix, ribs=5)]
    out.append(kit.relief("\n".join(carved)))
    return "\n".join(out)


def fleuron(style="gilt", prefix="g"):
    """The shell's punctuation mark: a bud between two leaves. (0,0) is
    its centre; about 22 x 9."""
    return kit.relief("\n".join([kit.leaf(-2, 0, 9, 180, 0.34, style, prefix), kit.leaf(2, 0, 9, 0, 0.34, style, prefix),
                                 kit.rose(0, 0, 2.3, style, prefix)]))


def plaque(w, h, style="gilt", prefix="g", inner=None, u=1.0, band=None, bw=0.0, woods=None, shadow=False):
    """A frame whose corners carry the carving. (0,0) is its top left;
    the corner scrolls spill about 12 u outside it. `u` scales the
    carving for bigger panels.

    Plain, with a flat `inner`, it can be cut in nine and stretched
    (BorderImage). With `band` (a marquetry fill) and `bw` it becomes a
    piece of cabinet work: a border of marquetry inside the gilt frame,
    two fillets of stringing, then the `inner` ground sunk within them,
    each layer shadowed by the one above. `shadow` adds the shadow the
    whole piece throws on what is behind it."""
    r, bd = 12 * u, 2.8 * u
    d = frame_path(w, h, r, 0, 0)
    out = []
    if shadow:
        out.append(f'<path d="{d}" fill="#150E06" opacity="0.55" filter="url(#flou-{14 if u > 1.4 else 8})" '
                   f'transform="translate({fmt(4 * u)},{fmt(9 * u)})"/>')
    if band:
        woods = woods or WOODS["cour"]
        out.append(f'<path d="{d}" fill="{band}"/>')
        out.append(kit.inset_shadow(d, width=9 * u, blur=4, opacity=0.55, dx=1.2 * u, dy=2 * u))
        fd = frame_path(w - 2 * bw, h - 2 * bw, r * 0.7, 0, 0)
        field = f'transform="translate({fmt(bw)},{fmt(bw)})"'
        out.append(f'<g {field}><path d="{fd}" fill="{inner}"/>{kit.inset_shadow(fd, width=12 * u, blur=4, opacity=0.5, dx=1.5 * u, dy=2.5 * u)}'
                   f'<path d="{fd}" fill="none" stroke="{woods["ebony"]}" stroke-width="{fmt(1.5 * u)}"/>'
                   f'<path d="{frame_path(w - 2 * bw + 3 * u, h - 2 * bw + 3 * u, r * 0.7, 0, 0)}" transform="translate({fmt(-1.5 * u)},{fmt(-1.5 * u)})" '
                   f'fill="none" stroke="{woods["box"]}" stroke-width="{fmt(0.9 * u)}"/></g>')
    elif inner:
        out.append(f'<path d="{d}" fill="{inner}"/>')
        out.append(kit.inset_shadow(d, width=9 * u, blur=4, opacity=0.4, dx=1.2 * u, dy=2 * u))
    carved = [moulding(d, bd, style, prefix)]
    cs = 24 * u
    rnd = random.Random(9)
    for (cx, cy, sx, sy) in ((0, 0, 1, 1), (w, 0, -1, 1), (0, h, 1, -1), (w, h, -1, -1)):
        piece = kit.c_scroll(cs * 0.5, cs * 0.22, cs, style=style, prefix=prefix, angle=-35,
                             curl=(rnd.uniform(1.0, 1.25), 0.35), weight=0.9)
        piece += kit.acanthus(r * 0.15, r * 0.15, cs * 0.55, 45, curl=1, style=style, prefix=prefix)
        piece += kit.acanthus(r * 0.15, r * 0.15, cs * 0.45, 100, curl=-1, style=style, prefix=prefix)
        carved.append(f'<g transform="translate({fmt(cx)},{fmt(cy)}) scale({sx},{sy})">{piece}</g>')
    out.append(kit.relief("\n".join(carved), big=u > 1.4))
    return "\n".join(out)


def panel(w, h, style="gilt", prefix="g", inner=None, crest_sc=40, u=1.0, swags=True, life=False, **cabinet):
    """A whole framed panel: the plaque (see there for the marquetry
    border), a crest on its top edge with a swag of flowers hung from it
    to each corner, a flowering branch climbing each side from the
    bottom corner, and a scallop shell hanging beneath between two
    leaves. With `life`, a bird sits on the crest and a butterfly has
    found the flowers. For work of a fixed size (the launcher, the lock
    screen's two tablets). (0,0) is the frame's top left; allow crest_sc
    above and half of it below."""
    k = crest_sc * 0.42
    out = [plaque(w, h, style, prefix, inner, u, **cabinet)]
    carved = []
    if swags:
        for sx, seed in ((1, 21), (-1, 22)):
            sw = kit.garland(w * 0.06, 13 * u, w * 0.5 - crest_sc * 1.2, 6 * u, crest_sc * 0.5, style, prefix,
                             n=6, size=2.6 * u, seed=seed)
            sw += kit.rose_full(w * 0.17, 13 * u + crest_sc * 0.46, 6.5 * u, style, prefix, seed)
            carved.append(f'<g transform="translate({fmt(w / 2)},0) scale({sx},1) translate({fmt(-w / 2)},0)">{sw}</g>')
    carved += [f'<g transform="translate({fmt(w / 2)},0)">{_crest(crest_sc, style, prefix)}</g>',
               kit.acanthus(w / 2, h, k * 1.2, 152, curl=-1, style=style, prefix=prefix),
               kit.acanthus(w / 2, h, k * 1.2, 28, curl=1, style=style, prefix=prefix),
               f'<g transform="translate({fmt(w / 2)},{fmt(h - 2)}) scale(1,-1)">'
               f'{kit.coquille(0, 0, k * 1.25, style, prefix, ribs=9)}</g>']
    reach = min(h * 0.55, 190 * u)
    for (x, sx, seed) in ((0, 1, 31), (w, -1, 37)):
        br = kit.spray(-3 * u, h - 12 * u, reach, -100, style, prefix, bend=0.34, seed=seed, leaves=11, scale=0.5)
        br += kit.spray(-3 * u, h - 12 * u, reach * 0.5, -76, style, prefix, bend=-0.5, seed=seed + 1, leaves=6,
                        scale=0.8, bloom=False)
        carved.append(f'<g transform="translate({fmt(x)},0) scale({sx},1)">{br}</g>')
    if life:
        carved.append(kit.bird(w / 2 + crest_sc * 1.02, -crest_sc * 0.42, crest_sc * 0.62, style, prefix, flip=True))
        carved.append(kit.butterfly(w * 0.2, 13 * u + crest_sc * 0.9, crest_sc * 0.3, style, prefix, angle=-25))
    out.append(kit.relief("\n".join(carved), big=u > 1.4))
    return "\n".join(out)
