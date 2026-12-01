#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Composite ornaments built from the kit: frames, corners, the trophy of
arms, tiling patterns, plates and wallpapers."""

import math
import random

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


def pendant(w, h, style="gilt", prefix="g", inner=None, u=1.0):
    """A cartouche for a bar: it hangs from the bar's lower edge like the
    apron of a console table. Open at the top, where it joins the bar;
    concave corners below with a scroll on each, and a dip in the middle
    with a knot of acanthus. (0,0) is the top left of the opening; `u`
    scales the ornament without changing the opening."""
    r = 9 * u
    dip = 5 * u
    s = w * 0.11
    band = 2.4 * u
    run = (f"M0,0 L0,{fmt(h - r)} A{fmt(r)},{fmt(r)} 0 0 0 {fmt(r)},{fmt(h)} "
           f"L{fmt(w / 2 - s)},{fmt(h)} "
           f"C{fmt(w / 2 - s * 0.4)},{fmt(h)} {fmt(w / 2 - s * 0.3)},{fmt(h + dip)} {fmt(w / 2)},{fmt(h + dip)} "
           f"C{fmt(w / 2 + s * 0.3)},{fmt(h + dip)} {fmt(w / 2 + s * 0.4)},{fmt(h)} {fmt(w / 2 + s)},{fmt(h)} "
           f"L{fmt(w - r)},{fmt(h)} A{fmt(r)},{fmt(r)} 0 0 0 {fmt(w)},{fmt(h - r)} L{fmt(w)},0")
    out = []
    if inner:
        out.append(f'<path d="{run} Z" fill="{inner}"/>')
    out.append(moulding(run, band, style, prefix))
    cs = 24 * u
    for (cx, sx, curl) in ((0, 1, (1.2, 0.4)), (w, -1, (1.05, 0.5))):
        piece = kit.c_scroll(cs * 0.42, -cs * 0.2, cs, style=style, prefix=prefix, angle=-35,
                             curl=curl, weight=0.9)
        piece += kit.acanthus(r * 0.12, -r * 0.12, cs * 0.5, 45, curl=1, style=style, prefix=prefix)
        out.append(f'<g transform="translate({fmt(cx)},{fmt(h)}) scale({sx},-1)">{piece}</g>')
    k = 14 * u
    out.append(kit.acanthus(w / 2, h + dip, k, 158, curl=-1, style=style, prefix=prefix))
    out.append(kit.acanthus(w / 2, h + dip, k, 22, curl=1, style=style, prefix=prefix))
    out.append(kit.rose(w / 2, h + dip, k * 0.26, style, prefix))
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
