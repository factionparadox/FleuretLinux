#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Fleuret art kit — the ornament as code.

Every motif is a function returning SVG markup in its own coordinate
space, so the same shapes can be inked two ways:

  gilt      old gold with a burnished gradient and a dark edge (Cour UI)
  engraved  ink line work with hatching, on cream paper (plates)
  sanguine  red chalk line on paper (the drawing mood)
  garde     gold on regimental blue, with amaranth accents

Run `python3 art/tools/build.py` to write art/src/*.svg and art/png/*.png.
"""

import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "..", "palette.json")) as f:
    PALETTE = json.load(f)
C = PALETTE["cour"]
G = PALETTE["garde"]


# --------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------

def fmt(v):
    s = "%.2f" % v
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pt(x, y):
    return "%s,%s" % (fmt(x), fmt(y))


def mirror_path(d, cx):
    """Mirror an absolute-coordinate path (M/C/L/Q/Z only) about x=cx."""
    return transform_path(d, lambda x, y: (2 * cx - x, y))


def transform_path(d, fn):
    out = []
    tokens = re.findall(r"[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?", d)
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t.isalpha():
            out.append(t)
            i += 1
            continue
        x, y = fn(float(tokens[i]), float(tokens[i + 1]))
        out.append(pt(x, y))
        i += 2
    return " ".join(out)


def catmull(points, closed=False):
    """Smooth path through points (Catmull-Rom -> cubic Bézier)."""
    if len(points) < 2:
        return ""
    pts = list(points)
    if closed:
        pts = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        pts = [pts[0]] + pts + [pts[-1]]
    d = "M" + pt(*pts[1])
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += " C" + pt(*c1) + " " + pt(*c2) + " " + pt(*p2)
    if closed:
        d += " Z"
    return d


def ribbon(spine, widths, cap_round=True):
    """A filled, tapering stroke along a polyline spine.

    spine: list of (x, y); widths: list of half-widths, same length.
    Returns a closed smooth path — the basis of every scroll and stem,
    because engraved ornament swells and thins like a burin cut.
    """
    left, right = [], []
    n = len(spine)
    for i in range(n):
        x, y = spine[i]
        if i == 0:
            dx, dy = spine[1][0] - x, spine[1][1] - y
        elif i == n - 1:
            dx, dy = x - spine[i - 1][0], y - spine[i - 1][1]
        else:
            dx = spine[i + 1][0] - spine[i - 1][0]
            dy = spine[i + 1][1] - spine[i - 1][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = widths[i]
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    pts = left + right[::-1]
    return catmull(pts, closed=True)


def spiral(cx, cy, r0, r1, a0, a1, steps=40):
    """Points of a logarithmic-ish spiral from radius r0 at angle a0 to r1 at a1."""
    out = []
    for i in range(steps + 1):
        t = i / steps
        a = a0 + (a1 - a0) * t
        r = r0 * (r1 / r0) ** t
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def lerp(a, b, t):
    return a + (b - a) * t


def taper(n, w0, wmax, w1, peak=0.45):
    """Half-widths that swell from w0 to wmax at `peak` then thin to w1."""
    out = []
    for i in range(n):
        t = i / max(1, n - 1)
        if t <= peak:
            u = t / peak
            out.append(lerp(w0, wmax, math.sin(u * math.pi / 2)))
        else:
            u = (t - peak) / (1 - peak)
            out.append(lerp(wmax, w1, 1 - math.cos(u * math.pi / 2)))
    return out


# --------------------------------------------------------------------------
# inks (fills, strokes and defs)
# --------------------------------------------------------------------------

def defs_gilt(prefix="g"):
    return f"""
  <linearGradient id="{prefix}-gold" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#F7E7B4"/>
    <stop offset="0.28" stop-color="{C['or_clair']}"/>
    <stop offset="0.55" stop-color="{C['or_vieux']}"/>
    <stop offset="0.8" stop-color="#94742C"/>
    <stop offset="1" stop-color="{C['or_sombre']}"/>
  </linearGradient>
  <linearGradient id="{prefix}-gold-v" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#F7E7B4"/>
    <stop offset="0.4" stop-color="{C['or_clair']}"/>
    <stop offset="0.7" stop-color="{C['or_vieux']}"/>
    <stop offset="1" stop-color="{C['or_sombre']}"/>
  </linearGradient>
  <linearGradient id="{prefix}-steel" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#8E959E"/>
    <stop offset="0.42" stop-color="#F4F6F8"/>
    <stop offset="0.5" stop-color="#C8CCD2"/>
    <stop offset="1" stop-color="#6B727B"/>
  </linearGradient>
  <filter id="{prefix}-emboss" x="-10%" y="-10%" width="120%" height="120%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="0.6" result="b"/>
    <feSpecularLighting in="b" surfaceScale="2.2" specularConstant="0.9"
        specularExponent="22" lighting-color="#FFF6D8" result="s">
      <feDistantLight azimuth="225" elevation="48"/>
    </feSpecularLighting>
    <feComposite in="s" in2="SourceAlpha" operator="in" result="s2"/>
    <feComposite in="SourceGraphic" in2="s2" operator="arithmetic" k1="0" k2="1" k3="0.55" k4="0"/>
  </filter>
  <filter id="{prefix}-shadow" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="1.4"/>
    <feOffset dx="0.8" dy="1.4" result="o"/>
    <feComponentTransfer><feFuncA type="linear" slope="0.45"/></feComponentTransfer>
    <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>"""


def _relief_filter(fid, k):
    """Gilt bronze, not gold paint. The height map is the shape's alpha
    weighted by its own lightness, so every line drawn darker on a piece
    (a leaf's vein, the groove between two ribs of a shell) is a groove
    in the metal, and a fine noise mats the surface the way chased gilt
    is matted. That relief is lit from the upper left, given a glint,
    and throws a soft shadow down and to the right. k scales it for
    bigger carving."""
    return f"""
  <filter id="{fid}" x="-20%" y="-60%" width="140%" height="230%" color-interpolation-filters="sRGB">
    <feColorMatrix in="SourceGraphic" type="matrix"
      values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.33 0.5 0.17 0 0" result="lum"/>
    <feComposite in="lum" in2="SourceAlpha" operator="in" result="h0"/>
    <feComposite in="h0" in2="SourceAlpha" operator="arithmetic" k1="0" k2="0.75" k3="0.25" k4="0" result="h1"/>
    <feTurbulence type="fractalNoise" baseFrequency="{fmt(1.1 / k)}" numOctaves="2" seed="5" result="noise"/>
    <feColorMatrix in="noise" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0.22 0 0 0 0" result="pits"/>
    <feComposite in="h1" in2="pits" operator="arithmetic" k1="-1" k2="1" k3="0" k4="0" result="h2"/>
    <feGaussianBlur in="h2" stdDeviation="{fmt(0.75 * k)}" result="bump"/>
    <feDiffuseLighting in="bump" surfaceScale="{fmt(5.5 * k)}" diffuseConstant="1.1" lighting-color="#FFFFFF" result="diff">
      <feDistantLight azimuth="225" elevation="50"/></feDiffuseLighting>
    <feComposite in="SourceGraphic" in2="diff" operator="arithmetic" k1="0.9" k2="0.3" k3="0" k4="0" result="lit"/>
    <feSpecularLighting in="bump" surfaceScale="{fmt(5.5 * k)}" specularConstant="0.6" specularExponent="24" lighting-color="#FFF4CC" result="spec">
      <feDistantLight azimuth="225" elevation="50"/></feSpecularLighting>
    <feComposite in="spec" in2="SourceAlpha" operator="in" result="specIn"/>
    <feComposite in="lit" in2="SourceAlpha" operator="in" result="litIn"/>
    <feGaussianBlur in="SourceAlpha" stdDeviation="{fmt(1.8 * k)}" result="sb"/>
    <feOffset in="sb" dx="{fmt(1.5 * k)}" dy="{fmt(2.6 * k)}" result="so"/>
    <feFlood flood-color="#150E06" flood-opacity="0.6"/><feComposite in2="so" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="litIn"/><feMergeNode in="specIn"/></feMerge>
  </filter>"""


def defs_relief():
    """Filters for depth: relief and relief-2 for carving, ombre for the
    shadow a flat piece throws, flou-N to blur a shape into a shadow."""
    out = _relief_filter("relief", 1.0) + _relief_filter("relief-2", 1.9)
    out += """
  <filter id="ombre" x="-30%" y="-10%" width="170%" height="125%">
    <feGaussianBlur in="SourceAlpha" stdDeviation="3.2" result="sb"/><feOffset in="sb" dx="2.4" dy="4.2" result="so"/>
    <feFlood flood-color="#150E06" flood-opacity="0.5"/><feComposite in2="so" operator="in" result="shadow"/>
    <feMerge><feMergeNode in="shadow"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>"""
    # veneer: the grain of the wood, laid over a tile (it repeats with it)
    out += """
  <filter id="grain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
    <feTurbulence type="fractalNoise" baseFrequency="0.04 0.9" numOctaves="3" seed="11" stitchTiles="stitch" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.16  0 0 0 0 0.09  0 0 0 0 0.03  0.9 0 0 0 -0.28" result="g"/>
    <feComposite in="g" in2="SourceAlpha" operator="in" result="gi"/>
    <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="gi"/></feMerge>
  </filter>
  <filter id="silk" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB">
    <feGaussianBlur in="SourceAlpha" stdDeviation="0.6" result="b"/>
    <feDiffuseLighting in="b" surfaceScale="0.55" diffuseConstant="1.0" lighting-color="#FFFFFF" result="d">
      <feDistantLight azimuth="225" elevation="66"/></feDiffuseLighting>
    <feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="0.5" k2="0.55" k3="0" k4="0" result="lit"/>
    <feComposite in="lit" in2="SourceAlpha" operator="in"/>
  </filter>"""
    for n in (2, 4, 8, 14):
        out += (f'\n  <filter id="flou-{n}" x="-30%" y="-30%" width="160%" height="160%">'
                f'<feGaussianBlur stdDeviation="{n}"/></filter>')
    return out


def relief(body, big=False):
    return f'<g filter="url(#relief{"-2" if big else ""})">{body}</g>'


_ids = [0]


def inset_shadow(d, width=10, blur=4, opacity=0.5, dx=1.5, dy=2.5):
    """The shadow a raised frame throws onto the ground inside it: the
    outline d, stroked dark, blurred, shifted and kept inside d."""
    _ids[0] += 1
    cid = "clip%d" % _ids[0]
    return (f'<clipPath id="{cid}"><path d="{d}"/></clipPath>'
            f'<g clip-path="url(#{cid})"><path d="{d}" fill="none" stroke="#150E06" stroke-opacity="{opacity}" '
            f'stroke-width="{fmt(width)}" filter="url(#flou-{blur})" transform="translate({fmt(dx)},{fmt(dy)})"/></g>')


def defs_paper(prefix="p", tone=None, seed=7):
    tone = tone or C["papier"]
    return f"""
  <filter id="{prefix}-grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="{seed}" result="n"/>
    <feColorMatrix in="n" type="matrix"
      values="0 0 0 0 0.35  0 0 0 0 0.27  0 0 0 0 0.15  0 0 0 0.10 0" result="g"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="2" seed="{seed + 3}" result="m"/>
    <feColorMatrix in="m" type="matrix"
      values="0 0 0 0 0.45  0 0 0 0 0.33  0 0 0 0 0.16  0 0 0 0.16 -0.02" result="mottle"/>
    <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="mottle"/><feMergeNode in="g"/></feMerge>
  </filter>
  <filter id="{prefix}-chalk" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="1.6" numOctaves="2" seed="{seed}" result="t"/>
    <feDisplacementMap in="SourceGraphic" in2="t" scale="1.6" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feTurbulence type="fractalNoise" baseFrequency="2.4" numOctaves="1" seed="{seed + 1}" result="t2"/>
    <feColorMatrix in="t2" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.6 1.25" result="mask"/>
    <feComposite in="d" in2="mask" operator="in"/>
  </filter>
  <linearGradient id="{prefix}-shade-g" x1="0" y1="0" x2="1" y2="0.35">
    <stop offset="0.38" stop-color="#000"/>
    <stop offset="0.75" stop-color="#fff"/>
  </linearGradient>
  <mask id="{prefix}-shade" maskContentUnits="objectBoundingBox">
    <rect width="1" height="1" fill="url(#{prefix}-shade-g)"/>
  </mask>
  <pattern id="{prefix}-hatch" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(38)">
    <line x1="0" y1="0" x2="0" y2="3" stroke="{C['encre']}" stroke-width="0.55"/>
  </pattern>
  <pattern id="{prefix}-hatch-fine" width="2.2" height="2.2" patternUnits="userSpaceOnUse" patternTransform="rotate(-52)">
    <line x1="0" y1="0" x2="0" y2="2.2" stroke="{C['encre']}" stroke-width="0.35"/>
  </pattern>"""


def ink(style, prefix="g", weight=1.0):
    """Paint attributes for a filled ornament shape."""
    if style == "gilt":
        return (f'fill="url(#{prefix}-gold)" stroke="{C["or_sombre"]}" '
                f'stroke-width="{0.9 * weight}" stroke-linejoin="round"')
    if style == "gilt-v":
        return (f'fill="url(#{prefix}-gold-v)" stroke="{C["or_sombre"]}" '
                f'stroke-width="{0.9 * weight}" stroke-linejoin="round"')
    if style == "engraved":
        return (f'fill="{C["creme"]}" stroke="{C["encre"]}" '
                f'stroke-width="{0.85 * weight}" stroke-linejoin="round"')
    if style == "sanguine":
        return (f'fill="{C["papier"]}" stroke="{C["sanguine"]}" '
                f'stroke-width="{1.1 * weight}" stroke-linejoin="round" stroke-linecap="round"')
    if style == "garde":
        return (f'fill="url(#{prefix}-gold)" stroke="{G["or_sombre"]}" '
                f'stroke-width="{0.9 * weight}" stroke-linejoin="round"')
    if style == "flat-gold":
        return f'fill="{C["or_vieux"]}" stroke="none"'
    if style == "flat-ink":
        return f'fill="{C["encre"]}" stroke="none"'
    if style == "flat-blue":
        return f'fill="{C["bleu_roi"]}" stroke="none"'
    if style == "flat-cream":
        return f'fill="{C["creme"]}" stroke="none"'
    raise ValueError(style)


# --------------------------------------------------------------------------
# motifs
# --------------------------------------------------------------------------

def fleur_paths():
    """The fleur-de-lis on a 100 x 120 box, centre x = 50.

    Drawn as heraldry draws it: a lance-shaped centre petal, two outer
    petals that rise, roll over and curl back inward, a banded tie and
    three short feet below. Returns a list of closed paths.
    """
    centre = ("M50,3 C53.5,10 60.5,20 62,33 C63.5,46 58.5,56 55.5,64 "
              "L44.5,64 C41.5,56 36.5,46 38,33 C39.5,20 46.5,10 50,3 Z")
    # right outer petal: springs from the tie, sweeps out and up, rolls
    # over at the crown and curls back in to a pointed volute.
    right = ("M56,66 C58,52 64,40 74,34 C83,29 94,31 97,41 "
             "C99.5,49 95,57 88,58 C83,58.5 80.5,55 82,51.5 "
             "C83.5,48.5 88,48.5 89.5,51 C91,46 87.5,40.5 81,41 "
             "C72.5,41.5 64,52 61,67 Z")
    left = mirror_path(right, 50)
    band = ("M31,63 C38,61 44,61 50,61 C56,61 62,61 69,63 "
            "C70.5,63.5 70.5,71.5 69,72 C62,74 56,74 50,74 "
            "C44,74 38,74 31,72 C29.5,71.5 29.5,63.5 31,63 Z")
    # feet: a centre drop and two little outward curls
    foot_c = ("M45.5,74 C46,82 47.5,90 50,99 C52.5,90 54,82 54.5,74 Z")
    foot_r = ("M57,74 C60,80 66,83 73,82 C78,81.5 80,86 77,89 "
              "C75,91 71.5,90 71.5,87.5 C71.5,86 73,85 74.5,86 "
              "C73,84.5 68,86.5 62,85 C59,84 57,80 56,75 Z")
    foot_l = mirror_path(foot_r, 50)
    return {"centre": centre, "right": right, "left": left, "band": band,
            "foot_c": foot_c, "foot_r": foot_r, "foot_l": foot_l}


def shade(paths, fine=False, opacity=0.8):
    """Engraver's hatching on the shadow side of a group of shapes."""
    pat = "p-hatch-fine" if fine else "p-hatch"
    inner = "".join(f'<path d="{d}" fill="url(#{pat})"/>' for d in paths)
    return f'<g mask="url(#p-shade)" opacity="{opacity}">{inner}</g>'


def fleur(style="gilt", prefix="g", detail=True):
    P = fleur_paths()
    a = ink(style, prefix)
    parts = []
    for k in ("left", "right", "foot_l", "foot_r", "foot_c", "centre", "band"):
        parts.append(f'<path d="{P[k]}" {a}/>')
    if style == "engraved":
        parts.append(shade([P[k] for k in ("left", "right", "centre", "foot_c", "foot_l", "foot_r")]))
    if detail and style in ("gilt", "gilt-v", "garde", "engraved"):
        line = C["or_sombre"] if style != "engraved" else C["encre"]
        op = "0.55" if style != "engraved" else "0.9"
        # midrib of the centre petal and the band's beading
        parts.append(f'<path d="M50,10 C51,24 51.5,40 50,61" fill="none" stroke="{line}" '
                     f'stroke-width="0.7" opacity="{op}" stroke-linecap="round"/>')
        parts.append(f'<path d="M74,38 C68,44 63,54 60,64" fill="none" stroke="{line}" '
                     f'stroke-width="0.6" opacity="{op}" stroke-linecap="round"/>')
        parts.append(f'<path d="M26,38 C32,44 37,54 40,64" fill="none" stroke="{line}" '
                     f'stroke-width="0.6" opacity="{op}" stroke-linecap="round"/>')
        for x in (36, 43, 50, 57, 64):
            parts.append(f'<circle cx="{x}" cy="67.5" r="1.5" fill="none" stroke="{line}" '
                         f'stroke-width="0.55" opacity="{op}"/>')
    return "\n".join(parts)


def dagger_paths(length=150):
    """A dagger pointing down, in a 40 x length box, tip at (20, length).

    Blade with a central fuller, a crossguard whose quillons droop and
    roll into small scrolls, a shell escutcheon at the centre of the
    guard, a wire-bound grip and an urn pommel crowned by a bud.
    """
    L = length
    grip_top, grip_bot = 17, 43
    guard_y = 47
    blade_top = 51
    blade = (f"M13.5,{blade_top} C13.8,{blade_top + 30} 15.8,{L - 40} 20,{L} "
             f"C24.2,{L - 40} 26.2,{blade_top + 30} 26.5,{blade_top} Z")
    fuller = f"M20,{blade_top + 5} C20,{blade_top + 40} 20,{L - 50} 20,{L - 28}"
    edge_l = f"M15.6,{blade_top + 3} C16,{blade_top + 32} 17.4,{L - 42} 19.6,{L - 6}"
    edge_r = f"M24.4,{blade_top + 3} C24,{blade_top + 32} 22.6,{L - 42} 20.4,{L - 6}"
    g = guard_y
    # one half of the guard (right), mirrored for the left
    guard_r = (f"M20,{g - 2.5} C27,{g - 3} 33,{g - 2.5} 37,{g - 0.5} "
               f"C41,{g + 1.5} 42.5,{g + 6} 40.5,{g + 9} "
               f"C38.8,{g + 11.4} 35.5,{g + 10.6} 35.6,{g + 8.2} "
               f"C35.7,{g + 6.4} 37.8,{g + 5.9} 38.6,{g + 7.2} "
               f"C39.2,{g + 4.6} 37,{g + 2.6} 33.5,{g + 2.4} "
               f"C29,{g + 2.2} 24,{g + 3.2} 20,{g + 3.4} Z")
    guard_l = mirror_path(guard_r, 20)
    shell = (f"M20,{g - 6} C23.5,{g - 5.6} 25.5,{g - 2.5} 25,{g + 1.5} "
             f"C24.6,{g + 4.6} 22.4,{g + 6.6} 20,{g + 7.2} "
             f"C17.6,{g + 6.6} 15.4,{g + 4.6} 15,{g + 1.5} "
             f"C14.5,{g - 2.5} 16.5,{g - 5.6} 20,{g - 6} Z")
    shell_ribs = [f"M20,{g + 6} L{20 + dx},{g - 4.6 + abs(dx) * 0.35}" for dx in (-3.6, -1.8, 0, 1.8, 3.6)]
    ricasso = (f"M13.5,{g + 3} L26.5,{g + 3} L26.5,{blade_top + 1} L13.5,{blade_top + 1} Z")
    grip = (f"M16.8,{grip_top} C15.6,{grip_top + 9} 15.6,{grip_bot - 8} 16.6,{grip_bot} "
            f"L23.4,{grip_bot} C24.4,{grip_bot - 8} 24.4,{grip_top + 9} 23.2,{grip_top} Z")
    ferrule_lo = f"M15.2,{grip_bot - 1} L24.8,{grip_bot - 1} L25.6,{g - 3} L14.4,{g - 3} Z"
    ferrule_hi = f"M15.6,{grip_top - 3} L24.4,{grip_top - 3} L23.6,{grip_top + 1} L16.4,{grip_top + 1} Z"
    pommel = (f"M20,1.5 C21.8,1.5 22.6,3.2 22.2,4.6 C25.8,5 27.6,8 27.4,10.8 "
              f"C27.2,13.6 24.8,{grip_top - 2.6} 20,{grip_top - 2.4} "
              f"C15.2,{grip_top - 2.6} 12.8,13.6 12.6,10.8 C12.4,8 14.2,5 17.8,4.6 "
              f"C17.4,3.2 18.2,1.5 20,1.5 Z")
    wraps = [f"M16.3,{y} C18,{y + 0.4} 22,{y + 1.6} 23.7,{y + 2.2}"
             for y in range(grip_top + 1, grip_bot - 2, 2)]
    return {"blade": blade, "fuller": fuller, "edges": [edge_l, edge_r],
            "guard": [guard_l, guard_r], "shell": shell, "shell_ribs": shell_ribs,
            "ricasso": ricasso, "grip": grip, "ferrules": [ferrule_lo, ferrule_hi],
            "pommel": pommel, "wraps": wraps, "length": L}


def dagger(style="gilt", prefix="g", length=150):
    D = dagger_paths(length)
    engraved = style in ("engraved", "sanguine")
    gold = ink(style if engraved else "gilt", prefix)
    if engraved:
        blade_ink = ink(style, prefix)
        line = C["encre"] if style == "engraved" else C["sanguine"]
    else:
        blade_ink = (f'fill="url(#{prefix}-steel)" stroke="#3E444C" stroke-width="0.8" '
                     f'stroke-linejoin="round"')
        line = "#5E646C"
    out = [f'<path d="{D["blade"]}" {blade_ink}/>']
    for e in D["edges"]:
        out.append(f'<path d="{e}" stroke="{line}" stroke-width="0.4" opacity="0.55" fill="none"/>')
    out.append(f'<path d="{D["fuller"]}" stroke="{line}" stroke-width="1.1" opacity="0.6" fill="none"/>')
    if style == "engraved":
        out.append(shade([D["blade"]], fine=True))
    out.append(f'<path d="{D["ricasso"]}" {gold}/>')
    out.append(f'<path d="{D["grip"]}" {gold}/>')
    wrap_c = C["or_sombre"] if not engraved else line
    for w in D["wraps"]:
        out.append(f'<path d="{w}" stroke="{wrap_c}" stroke-width="0.6" opacity="0.85" fill="none"/>')
    for f_ in D["ferrules"]:
        out.append(f'<path d="{f_}" {gold}/>')
    for gq in D["guard"]:
        out.append(f'<path d="{gq}" {gold}/>')
    out.append(f'<path d="{D["shell"]}" {gold}/>')
    rib_c = C["or_sombre"] if not engraved else line
    for r_ in D["shell_ribs"]:
        out.append(f'<path d="{r_}" stroke="{rib_c}" stroke-width="0.45" opacity="0.8" fill="none"/>')
    out.append(f'<path d="{D["pommel"]}" {gold}/>')
    out.append(f'<path d="M14,10 C17,11.6 23,11.6 26,10" stroke="{rib_c}" stroke-width="0.5" opacity="0.7" fill="none"/>')
    return "\n".join(out)


def blossom(cx, cy, r, style="gilt", prefix="g", petals=5, rot=-90):
    """A small five-petalled flower (the One in a Million's flower)."""
    out = []
    if style in ("gilt", "garde"):
        fill = f'fill="#F3E3E6" stroke="{C["amarante"]}" stroke-width="{0.12 * r}"'
        heart = f'fill="url(#{prefix}-gold)"'
    elif style == "engraved":
        fill = f'fill="{C["creme"]}" stroke="{C["encre"]}" stroke-width="{0.1 * r}"'
        heart = f'fill="{C["encre"]}"'
    else:
        fill = f'fill="none" stroke="{C["sanguine"]}" stroke-width="{0.12 * r}"'
        heart = f'fill="{C["sanguine"]}"'
    for i in range(petals):
        a = math.radians(rot + i * 360 / petals)
        px, py = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55
        out.append(f'<ellipse cx="{fmt(px)}" cy="{fmt(py)}" rx="{fmt(r * 0.42)}" ry="{fmt(r * 0.3)}" '
                   f'transform="rotate({fmt(math.degrees(a))} {fmt(px)} {fmt(py)})" {fill}/>')
    out.append(f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r * 0.22)}" {heart}/>')
    return "\n".join(out)


def leaf(x, y, length, angle, width=0.32, style="gilt", prefix="g", lobes=0):
    """A pointed leaf from (x, y) along `angle` (degrees)."""
    a = math.radians(angle)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    pts_l, pts_r = [], []
    steps = 14
    for i in range(steps + 1):
        t = i / steps
        w = math.sin(math.pi * t) ** 0.8 * width * length * (1 - 0.15 * t)
        if lobes:
            w *= 1 + 0.18 * math.sin(t * math.pi * lobes * 2)
        bend = 0.12 * length * math.sin(math.pi * t) * t
        cx = x + ux * t * length + nx * bend
        cy = y + uy * t * length + ny * bend
        pts_l.append((cx + nx * w, cy + ny * w))
        pts_r.append((cx - nx * w * 0.85, cy - ny * w * 0.85))
    d = catmull(pts_l + pts_r[::-1][1:-1], closed=True)
    vein_end = (x + ux * length * 0.85 + nx * 0.1 * length * 0.6,
                y + uy * length * 0.85 + ny * 0.1 * length * 0.6)
    line = C["or_sombre"] if style in ("gilt", "garde") else (
        C["encre"] if style == "engraved" else C["sanguine"])
    return (f'<path d="{d}" {ink(style, prefix, 0.8)}/>'
            f'<path d="M{pt(x, y)} Q{pt(x + ux * length * 0.5 + nx * length * 0.06, y + uy * length * 0.5 + ny * length * 0.06)} '
            f'{pt(*vein_end)}" fill="none" stroke="{line}" stroke-width="0.5" opacity="0.6"/>')


def curl_curve(length, kappa, steps=160):
    """Integrate a curve of the given length whose curvature at parameter
    t in [0, 1] is kappa(t) (radians per unit length). Starts at the
    origin heading along +x. Returns the list of points."""
    ds = length / steps
    x = y = 0.0
    heading = 0.0
    pts = [(x, y)]
    for i in range(steps):
        t = (i + 0.5) / steps
        heading += kappa(t) * ds
        x += math.cos(heading) * ds
        y += math.sin(heading) * ds
        pts.append((x, y))
    return pts


def place(pts, x, y, angle=0.0, scale=1.0, flip=False, centre=True):
    """Move a curve so its midpoint (or start) sits at (x, y), rotated."""
    if centre:
        mx, my = pts[len(pts) // 2]
        ax, ay = pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]
        base = math.atan2(ay, ax)
    else:
        mx, my = pts[0]
        base = 0.0
    a = math.radians(angle) - base
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for px, py in pts:
        px, py = (px - mx) * scale, (py - my) * scale
        if flip:
            py = -py
        out.append((x + px * ca - py * sa, y + px * sa + py * ca))
    return out


def _fit(pts, size):
    xs = [p_[0] for p_ in pts]
    ys = [p_[1] for p_ in pts]
    w = max(max(xs) - min(xs), max(ys) - min(ys)) or 1
    k = size / w
    return [(px * k, py * k) for px, py in pts]


def c_scroll(x, y, size, flip=False, style="gilt", prefix="g", weight=1.0,
             angle=0.0, curl=(1.0, 0.8)):
    """A rococo C-scroll centred on (x, y), about `size` across.

    Curvature is gentle in the middle and grows exponentially toward each
    end, so the stem arches and both ends roll inward into volutes, the
    way a carver cuts them. `curl` sets how far each end rolls (rococo
    likes them unequal); `flip` turns the C over.
    """
    L = 100.0
    a, b = curl

    def kappa(t):
        u = 2 * t - 1
        end = a if u < 0 else b
        return 1.6 / L + end * 92.0 / L * math.exp(4.2 * (abs(u) - 1))

    pts = _fit(curl_curve(L, kappa, 240), size)
    pts = place(pts, x, y, angle, 1.0, flip)
    n = len(pts)
    widths = []
    for i in range(n):
        u = abs(2 * i / (n - 1) - 1)
        widths.append(0.3 + size * 0.06 * weight * (1 - u ** 1.6) ** 1.2)
    return f'<path d="{ribbon(pts, widths)}" {ink(style, prefix, weight)}/>'


def s_scroll(x, y, size, style="gilt", prefix="g", weight=1.0, angle=0.0,
             flip=False, curl=(1.0, 0.85)):
    """An S-scroll: curvature changes sign along the stem, so the two
    volutes roll to opposite sides."""
    L = 100.0
    a, b = curl

    def kappa(t):
        u = 2 * t - 1
        end = a if u < 0 else b
        sgn = 1 if u >= 0 else -1
        return sgn * (0.8 / L + end * 88.0 / L * math.exp(4.2 * (abs(u) - 1)))

    pts = _fit(curl_curve(L, kappa, 240), size)
    pts = place(pts, x, y, angle, 1.0, flip)
    n = len(pts)
    widths = [0.3 + size * 0.05 * weight * (1 - abs(2 * i / (n - 1) - 1) ** 2.2) ** 1.3
              for i in range(n)]
    return f'<path d="{ribbon(pts, widths)}" {ink(style, prefix, weight)}/>'


def acanthus(x, y, length, angle, curl=1, style="gilt", prefix="g", lobes=4):
    """An acanthus leaf: lobed blade along a curving spine, tip rolled over."""
    a0 = math.radians(angle)
    spine = []
    steps = 40
    for i in range(steps + 1):
        t = i / steps
        a = a0 + curl * t * t * 2.2
        if i == 0:
            spine.append((x, y))
        else:
            px, py = spine[-1]
            seg = length / steps
            spine.append((px + math.cos(a) * seg, py + math.sin(a) * seg))
    left, right = [], []
    for i, (px, py) in enumerate(spine):
        t = i / steps
        if i == 0:
            dx, dy = spine[1][0] - px, spine[1][1] - py
        elif i == steps:
            dx, dy = px - spine[i - 1][0], py - spine[i - 1][1]
        else:
            dx, dy = spine[i + 1][0] - spine[i - 1][0], spine[i + 1][1] - spine[i - 1][1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        env = math.sin(math.pi * min(1, t * 1.15)) ** 0.7 * (1 - t * 0.55)
        lobe = 0.55 + 0.45 * abs(math.sin(t * math.pi * lobes))
        w = length * 0.22 * env * lobe
        left.append((px + nx * w * curl, py + ny * w * curl))
        right.append((px - nx * w * 0.6 * curl, py - ny * w * 0.6 * curl))
    d = catmull(left + right[::-1][1:], closed=True)
    line = C["or_sombre"] if style in ("gilt", "garde") else (
        C["encre"] if style == "engraved" else C["sanguine"])
    veins = catmull(spine[2:-3])
    return (f'<path d="{d}" {ink(style, prefix, 0.85)}/>'
            f'<path d="{veins}" fill="none" stroke="{line}" stroke-width="0.6" opacity="0.6"/>')


def rocaille_shell(cx, cy, r, style="gilt", prefix="g", ribs=9, asym=0.25):
    """An asymmetric rocaille shell: ribs fanning from a hinge, flame edge."""
    out = []
    pts = []
    n = ribs * 2
    for i in range(n + 1):
        t = i / n
        a = math.pi * (1.05 + t * 0.9) + asym * math.sin(t * math.pi) * 0.6
        rr = r * (0.78 + 0.22 * (i % 2)) * (1 + asym * (t - 0.5))
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.92))
    body = "M" + pt(cx, cy) + " " + catmull(pts)[1:].replace("M", "L", 1) + " Z"
    out.append(f'<path d="{body}" {ink(style, prefix)}/>')
    line = C["or_sombre"] if style in ("gilt", "garde") else (
        C["encre"] if style == "engraved" else C["sanguine"])
    for i in range(1, n, 2):
        x, y = pts[i]
        mx, my = lerp(cx, x, 0.5), lerp(cy, y, 0.5) - r * 0.04
        out.append(f'<path d="M{pt(cx, cy)} Q{pt(mx, my)} {pt(x, y)}" fill="none" '
                   f'stroke="{line}" stroke-width="0.7" opacity="0.7"/>')
    out.append(f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{fmt(r * 0.16)}" ry="{fmt(r * 0.1)}" {ink(style, prefix)}/>')
    return "\n".join(out)


def garland(x1, y1, x2, y2, sag, style="gilt", prefix="g", n=9, size=6, seed=1):
    """A swag of flowers and leaves hanging between two points: a leafy
    rope first, then roses and small flowers set along it."""
    import random
    rnd = random.Random(seed)
    out = []

    def at(t):
        return (lerp(x1, x2, t), lerp(y1, y2, t) + math.sin(math.pi * t) * sag)

    def slope(t):
        dx = (x2 - x1)
        dy = (y2 - y1) + math.cos(math.pi * t) * math.pi * sag
        return math.degrees(math.atan2(dy, dx))

    leaves = n * 5
    for i in range(leaves + 1):
        t = i / leaves
        x, y = at(t)
        thick = 0.55 + 0.45 * math.sin(math.pi * t)
        base = slope(t)
        for k in (-1, 1):
            out.append(leaf(x, y, size * 2.9 * thick, base + k * rnd.uniform(35, 70)
                            + (0 if k > 0 else 180) * 0,
                            0.3, style, prefix))
    for i in range(n + 1):
        t = i / n
        x, y = at(t)
        r = size * (0.7 + 0.55 * math.sin(math.pi * t)) * rnd.uniform(0.85, 1.1)
        if i % 2 == 0:
            out.append(rose(x, y, r, style, prefix))
        else:
            out.append(blossom(x, y + r * 0.2, r * 1.05, style, prefix, rot=rnd.uniform(0, 72)))
    return "\n".join(out)


def rose(cx, cy, r, style="gilt", prefix="g"):
    a = ink(style, prefix, 0.7)
    line = C["or_sombre"] if style in ("gilt", "garde") else (
        C["encre"] if style == "engraved" else C["sanguine"])
    return (f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" {a}/>'
            f'<path d="M{pt(cx - r * 0.55, cy)} A{fmt(r * 0.55)},{fmt(r * 0.55)} 0 1 1 {pt(cx + r * 0.3, cy + r * 0.45)}" '
            f'fill="none" stroke="{line}" stroke-width="{fmt(r * 0.12)}" opacity="0.75"/>'
            f'<path d="M{pt(cx - r * 0.2, cy - r * 0.05)} A{fmt(r * 0.25)},{fmt(r * 0.25)} 0 1 0 {pt(cx + r * 0.22, cy)}" '
            f'fill="none" stroke="{line}" stroke-width="{fmt(r * 0.1)}" opacity="0.75"/>')


# --------------------------------------------------------------------------
# composites
# --------------------------------------------------------------------------

def emblem(style="gilt", prefix="g", egg=True):
    """The regimental mark: a dagger, point down, balanced on the lily.

    Box 120 x 270. The dagger's point rests on the tip of the lily's
    centre petal. Behind the guard, very small, a single flower.
    """
    out = []
    # lily, scaled 1.2, placed at the bottom
    out.append(f'<g transform="translate(0,150) scale(1.2)">{fleur(style, prefix)}</g>')
    # the lily's tip is at (50*1.2, 3*1.2+150) = (60, 153.6); dagger tip must touch it
    length = 150
    out_d = f'<g transform="translate(40,{153.6 - length + 0.4})">'
    if egg:
        # the flower tucked behind the guard, peeping out on the left
        # tucked behind the left quillon: it reads as part of the scroll
        # until you look closely
        out_d += leaf(5, 46.5, 8, 200, 0.3, style, prefix)
        out_d += blossom(1.2, 46.2, 3.4, style, prefix, rot=-40)
    out_d += dagger(style, prefix, length) + "</g>"
    out.append(out_d)
    return "\n".join(out)


def svg(width, height, body, defs="", bg=None, view=None):
    view = view or "0 0 %s %s" % (fmt(width), fmt(height))
    bgrect = f'<rect width="100%" height="100%" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:xlink="http://www.w3.org/1999/xlink" width="{fmt(width)}" height="{fmt(height)}" '
            f'viewBox="{view}">\n<defs>{defs}\n</defs>\n{bgrect}\n{body}\n</svg>\n')


# --------------------------------------------------------------------------
# shells and living things
# --------------------------------------------------------------------------

def recolour(piece, fill, line, opacity=None):
    """A gilt piece again in another material: every gold fill becomes
    `fill` and every outline `line`. For inlay and for woven figures."""
    piece = re.sub(r'fill="url\(#[^"]+\)"', f'fill="{fill}"', piece)
    piece = re.sub(r'stroke="#[0-9A-Fa-f]{6}"', f'stroke="{line}"', piece)
    return piece


def coquille(cx, cy, r, style="gilt", prefix="g", ribs=11, spread=156, turn=0.0):
    """A scallop shell, hinge at (cx, cy), fanning upward: fluted ribs
    that each end in a rounded lobe, so the rim is scalloped; a groove
    between every two; growth rings across; an ear either side of the
    hinge. In relief each rib catches the light along its crest."""
    dark = G["or_sombre"] if style == "garde" else C["or_sombre"]
    out = []
    a0 = math.radians(-90 - spread / 2 + turn)
    step = math.radians(spread) / ribs

    def reach(a):       # longer in the middle, like a real valve
        u = (a - math.radians(-90 + turn)) / math.radians(spread / 2)
        return r * (1.0 - 0.2 * u * u)

    for side in (-1, 1):
        ex, ey = cx + side * r * 0.36, cy - r * 0.02
        out.append(f'<path d="M{pt(cx, cy + r * 0.05)} L{pt(ex, ey + r * 0.07)} L{pt(ex - side * r * 0.03, ey - r * 0.13)} '
                   f'L{pt(cx + side * r * 0.1, cy - r * 0.2)} Z" {ink(style, prefix, 0.7)}/>')
    for i in range(ribs):
        a1, a2 = a0 + i * step, a0 + (i + 1) * step
        am = (a1 + a2) / 2
        r1, r2, rm = reach(a1), reach(a2), reach(am) * 1.07
        p1 = (cx + math.cos(a1) * r1, cy + math.sin(a1) * r1)
        p2 = (cx + math.cos(a2) * r2, cy + math.sin(a2) * r2)
        pm = (cx + math.cos(am) * rm * 1.06, cy + math.sin(am) * rm * 1.06)
        out.append(f'<path d="M{pt(cx, cy)} L{pt(*p1)} Q{pt(*pm)} {pt(*p2)} Z" {ink(style, prefix, 0.6)}/>')
        crest = (cx + math.cos(am) * rm * 0.96, cy + math.sin(am) * rm * 0.96)
        base = (cx + math.cos(am) * r * 0.2, cy + math.sin(am) * r * 0.2)
        out.append(f'<path d="M{pt(*base)} L{pt(*crest)}" stroke="#FFF6D6" stroke-width="{fmt(r * 0.05)}" '
                   f'stroke-linecap="round" opacity="0.8"/>')
        out.append(f'<path d="M{pt(cx, cy)} L{pt(*p1)}" stroke="{dark}" stroke-width="{fmt(r * 0.035)}" opacity="0.9"/>')
    for f in (0.5, 0.74):
        pts = [(cx + math.cos(a0 + j * step / 2) * reach(a0 + j * step / 2) * f,
                cy + math.sin(a0 + j * step / 2) * reach(a0 + j * step / 2) * f) for j in range(ribs * 2 + 1)]
        out.append(f'<path d="{catmull(pts)}" fill="none" stroke="{dark}" stroke-width="{fmt(r * 0.022)}" opacity="0.55"/>')
    out.append(f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy + r * 0.02)}" rx="{fmt(r * 0.17)}" ry="{fmt(r * 0.1)}" {ink(style, prefix, 0.7)}/>')
    return "\n".join(out)


def rose_full(cx, cy, r, style="gilt", prefix="g", seed=1):
    """A rose seen from the front, fully open: three rings of petals
    overlapping like tiles, and the heart still rolled."""
    import random
    rnd = random.Random(seed)
    out = []
    for ring, (n, rr, pr) in enumerate(((6, 0.72, 0.5), (5, 0.44, 0.4), (4, 0.2, 0.3))):
        off = rnd.uniform(0, 6.28)
        for i in range(n):
            a = off + i * 2 * math.pi / n
            px, py = cx + math.cos(a) * r * rr, cy + math.sin(a) * r * rr
            out.append(f'<ellipse cx="{fmt(px)}" cy="{fmt(py)}" rx="{fmt(r * pr)}" ry="{fmt(r * pr * 0.8)}" '
                       f'transform="rotate({fmt(math.degrees(a) + 90)} {fmt(px)} {fmt(py)})" {ink(style, prefix, 0.6)}/>')
    out.append(rose(cx, cy, r * 0.24, style, prefix))
    return "\n".join(out)


def bud(x, y, length, angle, style="gilt", prefix="g"):
    """A closed bud on its calyx."""
    a = math.radians(angle)
    tx, ty = x + math.cos(a) * length * 0.55, y + math.sin(a) * length * 0.55
    return (leaf(x, y, length * 0.55, angle - 28, 0.3, style, prefix) + leaf(x, y, length * 0.55, angle + 28, 0.3, style, prefix)
            + f'<ellipse cx="{fmt(tx)}" cy="{fmt(ty)}" rx="{fmt(length * 0.3)}" ry="{fmt(length * 0.19)}" '
              f'transform="rotate({fmt(angle)} {fmt(tx)} {fmt(ty)})" {ink(style, prefix, 0.6)}/>')


def spray(x, y, length, angle, style="gilt", prefix="g", bend=0.5, seed=1, bloom=True, leaves=7, scale=1.0):
    """A flowering branch from (x, y): a stem that bends as it goes,
    leaves to either side, a bud or two, and an open rose at the tip."""
    import random
    rnd = random.Random(seed)
    a = math.radians(angle)
    pts, px, py = [(x, y)], x, y
    n = 30
    for i in range(n):
        a += bend * 2.0 / n
        px += math.cos(a) * length / n
        py += math.sin(a) * length / n
        pts.append((px, py))
    out = [f'<path d="{ribbon(pts, taper(len(pts), length * 0.016, length * 0.02, length * 0.006))}" {ink(style, prefix, 0.5)}/>']
    for k in range(leaves):
        i = int((k + 0.6) / leaves * n * 0.9)
        qx, qy = pts[i]
        ta = math.degrees(math.atan2(pts[i + 1][1] - qy, pts[i + 1][0] - qx))
        side = 1 if k % 2 else -1
        size = length * rnd.uniform(0.15, 0.22) * (1 - 0.3 * k / leaves) * scale
        if k % 4 == 2 and length > 30:
            out.append(bud(qx, qy, size * 1.1, ta + side * 52, style, prefix))
        else:
            out.append(leaf(qx, qy, size, ta + side * rnd.uniform(38, 60), 0.34, style, prefix, lobes=0))
    if bloom:
        out.append(rose_full(px, py, length * 0.13 * scale, style, prefix, seed))
    else:
        out.append(bud(px, py, length * 0.16 * scale, math.degrees(a), style, prefix))
    return "\n".join(out)


def palm(x, y, length, angle, style="gilt", prefix="g", bend=0.4, n=11):
    """A palm frond: a curving rib with a row of narrow leaflets either
    side, longest in the middle. Two of them cross under a shell."""
    a = math.radians(angle)
    out, px, py = [], x, y
    pts = [(x, y)]
    steps = 24
    for i in range(steps):
        a += bend * 1.6 / steps
        px += math.cos(a) * length / steps
        py += math.sin(a) * length / steps
        pts.append((px, py))
    for k in range(1, n + 1):
        i = int(k / (n + 1) * steps)
        qx, qy = pts[i]
        ta = math.degrees(math.atan2(pts[i + 1][1] - qy, pts[i + 1][0] - qx))
        size = length * 0.3 * math.sin(math.pi * (k / (n + 1)) ** 0.8) + length * 0.06
        for side in (-1, 1):
            out.append(leaf(qx, qy, size, ta + side * 48, 0.2, style, prefix))
    out.append(leaf(px, py, length * 0.14, math.degrees(a), 0.22, style, prefix))
    out.append(f'<path d="{ribbon(pts, taper(len(pts), length * 0.022, length * 0.02, length * 0.006))}" {ink(style, prefix, 0.5)}/>')
    return "\n".join(out)


def bird(x, y, size, style="gilt", prefix="g", flip=False):
    """A small songbird (a finch, more or less) perched at (x, y), seen
    from the side: round head and short conical bill, a full breast, the
    wing folded along the back with its coverts and flight feathers
    marked, three long tail feathers, feet closed on the perch. `size`
    is its length from bill to tail tip."""
    dark = G["or_sombre"] if style == "garde" else C["or_sombre"]
    s = size / 64.0
    i6, i5 = ink(style, prefix, 0.6), ink(style, prefix, 0.5)
    b = []
    for ang, ln in ((24, 23), (31, 21), (17, 20)):                    # tail
        b.append(leaf(15, -11, ln, ang, 0.17, style, prefix))
    b.append('<path d="M-21,-27 C-20,-34 -11,-36 -7,-30 C-3,-26 4,-22 10,-17 C14,-15 17,-13 19,-11 '
             'C14,-7 8,-4 2,-3.5 C-6,-2 -15,-5 -17,-13 C-18,-19 -19,-23 -21,-25 Z" %s/>' % i6)      # body and head
    b.append('<path d="M-21,-27.4 L-28.5,-25.6 L-21,-24.4 Z" %s/>' % i5)                           # bill
    b.append('<path d="M-10,-22 C-2,-25.5 8,-19 17,-9.5 C8,-8.5 -2,-9.5 -8,-13.5 C-11,-16.5 -11.5,-20 -10,-22 Z" %s/>' % i6)   # wing
    b.append(f'<path d="M-8,-19 C-3,-20.5 3,-18 8,-14 M-8,-16.5 C-3,-17.5 4,-15 11,-11.5 M-6,-14 C0,-14 7,-12.5 14,-10" '
             f'fill="none" stroke="{dark}" stroke-width="0.55"/>')
    b.append(f'<path d="M-9,-21 q2.4,1.6 0.6,3.6 M-6.5,-21.8 q2.6,1.6 0.8,3.8 M-4,-22.2 q2.8,1.6 1,4" fill="none" stroke="{dark}" stroke-width="0.45"/>')
    b.append(f'<path d="M-15,-12 q1.6,1.8 3.4,0.2 M-13.5,-8.6 q1.8,1.6 3.6,0 M-9.5,-6 q1.8,1.4 3.6,-0.2 M-15.6,-16 q1.4,1.6 3,0.2" '
             f'fill="none" stroke="{dark}" stroke-width="0.4" opacity="0.8"/>')                       # breast feathers
    b.append(f'<circle cx="-15.6" cy="-29.6" r="1.25" fill="{dark}"/><circle cx="-16" cy="-30" r="0.4" fill="#FFF6D6"/>')
    b.append(f'<path d="M-19.5,-27 C-17,-26 -14,-26.5 -12,-28" fill="none" stroke="{dark}" stroke-width="0.4" opacity="0.7"/>')
    for lx in (-4, 2):                                                                                # legs and toes
        b.append(f'<path d="M{lx},-3.6 L{lx - 0.6},0 M{lx - 3.2},0.6 Q{lx - 0.6},-1.4 {lx + 2.6},0.6" fill="none" '
                 f'stroke="{dark}" stroke-width="0.9" stroke-linecap="round"/>')
    return f'<g transform="translate({fmt(x)},{fmt(y)}) scale({fmt(-s if flip else s)},{fmt(s)})">{"".join(b)}</g>'


def butterfly(x, y, size, style="gilt", prefix="g", angle=0):
    """A butterfly at rest with its wings open, seen from above: two
    pointed forewings, two rounder hindwings each with a short tail,
    veins from the body to the margin, an eye on every wing, a jointed
    body and clubbed antennae. `size` is its wingspan."""
    dark = G["or_sombre"] if style == "garde" else C["or_sombre"]
    s = size / 44.0
    i5 = ink(style, prefix, 0.5)
    half = ('<path d="M1,-2 C5,-15 20,-19 22,-10 C22.5,-4 13,0.5 1,0 Z" %s/>' % i5
            + '<path d="M1,0 C10,0.5 18,4.5 15,10.5 C14,12.5 12.5,12 12,15.5 C9,11 4,8 1,2 Z" %s/>' % i5
            + f'<path d="M1.5,-1.5 L19,-14 M1.5,-1.2 L21.5,-9 M1.5,-0.8 L18,-3 M1.5,0.8 L14.5,9 M1.5,1 L8.5,9.5 M1.5,0.6 L16,5" '
              f'fill="none" stroke="{dark}" stroke-width="0.4" opacity="0.85"/>'
            + f'<path d="M17,-17 C21,-15 22.5,-12 22,-9" fill="none" stroke="{dark}" stroke-width="1.3" opacity="0.6"/>'
            + f'<circle cx="15.5" cy="-10" r="2.3" fill="none" stroke="{dark}" stroke-width="0.7"/><circle cx="15.5" cy="-10" r="0.9" fill="{dark}"/>'
            + f'<circle cx="10.5" cy="6" r="1.7" fill="none" stroke="{dark}" stroke-width="0.6"/><circle cx="10.5" cy="6" r="0.6" fill="{dark}"/>')
    body = (f'<ellipse cx="0" cy="2" rx="1.2" ry="6.5" {i5}/><ellipse cx="0" cy="-4" rx="1.6" ry="2.4" {i5}/>'
            f'<circle cx="0" cy="-7.2" r="1.3" {i5}/>'
            f'<path d="M-1,0 h2 M-1,2.4 h2 M-0.9,4.8 h1.8" stroke="{dark}" stroke-width="0.35"/>'
            f'<path d="M-0.4,-8.2 C-2,-12 -4.5,-14 -6.5,-14.6 M0.4,-8.2 C2,-12 4.5,-14 6.5,-14.6" fill="none" stroke="{dark}" stroke-width="0.5"/>'
            f'<circle cx="-6.8" cy="-14.8" r="0.8" fill="{dark}"/><circle cx="6.8" cy="-14.8" r="0.8" fill="{dark}"/>')
    return (f'<g transform="translate({fmt(x)},{fmt(y)}) rotate({fmt(angle)}) scale({fmt(s)})">{half}'
            f'<g transform="scale(-1,1)">{half}</g>{body}</g>')


# --------------------------------------------------------------------------
# the unicorn: the distribution's small mark
# --------------------------------------------------------------------------

def flame(x, y, length, angle, bend, width, style="gilt", prefix="g", flick=0.0):
    """A pen stroke as calligraphers cut it: thick at the root, swelling,
    then drawn out to a hair-fine point. `bend` is how far it curves
    (radians over its length, + turns clockwise), `flick` an extra turn
    at the very tip."""
    def kappa(t):
        return (bend + flick * 6.0 * max(0.0, t - 0.75) / 0.25) / length
    pts = curl_curve(length, kappa, 80)
    pts = place(pts, x, y, angle, 1.0, centre=False)
    n = len(pts)
    widths = taper(n, width * 0.55, width, 0.15, peak=0.18)
    return f'<path d="{ribbon(pts, widths)}" {ink(style, prefix, 0.8)}/>'


def flame(x, y, length, angle, bend=-1.0, width=4.0, style="gilt", prefix="g", weight=1.0):
    """One stroke of the mane: a pen stroke that leaves the crest full,
    sweeps back and thins to a point, its tip turning over like a flame.
    `bend` is how hard (and which way) the tip turns."""
    def kappa(t):
        return bend * (0.15 + 3.6 * t ** 2.4) / length
    pts = curl_curve(length, kappa, 60)
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    pts = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]
    widths = taper(len(pts), width * 0.55, width, 0.15, peak=0.22)
    return f'<path d="{ribbon(pts, widths)}" {ink(style, prefix, weight)}/>'


def unicorn(style="gilt", prefix="g", detail=True):
    """A unicorn's head in profile, facing left, on a 200 x 200 box.

    The small mark, where the emblem is too fine to read (fastfetch, a
    start-here icon). Drawn the way a writing master flourishes: a fine
    dished head on a high, arched neck, a slender spiral horn, and a mane
    of long pen strokes that leave the crest full, sweep back and thin to
    flame-points. The neck ends in a swept cut, as a bust ends, not on a
    plinth. `detail` adds the chasing that only shows at larger sizes.
    """
    dark = G["or_sombre"] if style == "garde" else (
        C["encre"] if style == "engraved" else C["or_sombre"])
    out = []

    # the mane, behind the neck: strokes rooted along the crest
    crest = [(124, 50), (134, 58), (143, 70), (150, 86), (155, 103), (158, 121),
             (160, 140), (161, 158), (161, 174)]
    lengths = (42, 58, 48, 64, 50, 58, 42, 48, 34)   # unequal, as rococo likes
    # a second, shorter rank behind, curling the other way, for depth
    for i in range(len(crest) - 1):
        (ax, ay), (bx, by) = crest[i], crest[i + 1]
        out.append(flame((ax + bx) / 2 - 8, (ay + by) / 2, lengths[i] * 0.7, -2 + i * 11,
                         bend=1.8, width=4.6, style=style, prefix=prefix))
    for i, ((cx, cy), ln) in enumerate(zip(crest, lengths)):
        ang = -16 + i * 11           # the top strokes stream back, the low ones fall
        out.append(flame(cx - 6, cy, ln, ang, bend=(-2.0, -2.8, -2.2, -3.0, -2.4, -2.6, -2.0, -2.9, -2.2)[i],
                         width=6.4 - i * 0.3, style=style, prefix=prefix))

    # horn: slender, rising forward from the brow, with its spiral
    tip = (66, 4)
    horn = catmull([(98, 62), (88, 44), (77, 24), tip, (80, 20), (93, 38), (110, 56)], closed=True)
    out.append(f'<path d="{horn}" {ink(style, prefix)}/>')
    for i in range(1, 9):
        t = i / 9
        ax, ay = lerp(98, tip[0], t), lerp(62, tip[1], t)
        bx, by = lerp(110, tip[0], t), lerp(56, tip[1], t)
        out.append(f'<path d="M{pt(ax, ay)} Q{pt(lerp(ax, bx, 0.6) + 2, lerp(ay, by, 0.6) + 3.5)} {pt(bx, by)}" '
                   f'fill="none" stroke="{dark}" stroke-width="{fmt(1.3 - t)}" stroke-linecap="round"/>')

    # ear: a pointed leaf, pricked forward
    ear = catmull([(114, 54), (113, 34), (120, 16), (128, 32), (127, 52)], closed=True)
    out.append(f'<path d="{ear}" {ink(style, prefix)}/>')

    # head and neck: dished face, round jowl, high arched crest
    head = catmull([
        (122, 46), (106, 58), (92, 70), (80, 86), (70, 102), (60, 118), (50, 130), (45, 139),
        (48, 147), (57, 151), (68, 150), (82, 148), (96, 146), (108, 140), (116, 132),
        (120, 140), (124, 154), (130, 170), (138, 186), (144, 194),
        (152, 189), (160, 193), (164, 184), (164, 164), (162, 140), (157, 112), (149, 86), (138, 64), (130, 52),
    ], closed=True)
    out.append(f'<path d="{head}" {ink(style, prefix, 1.2)}/>')

    # forelock: two strokes falling forward over the brow
    out.append(flame(118, 52, 30, 158, bend=1.4, width=4.6, style=style, prefix=prefix))
    out.append(flame(122, 56, 24, 140, bend=1.2, width=3.6, style=style, prefix=prefix))

    # eye (an almond along the line of the face), nostril, mouth
    out.append(f'<path d="M80,98 C85,91 94,89 99,93 C95,99 86,102 80,98 Z" fill="{dark}"/>')
    out.append(f'<circle cx="93" cy="94.5" r="1.5" fill="#FFF6D6"/>')
    out.append(f'<path d="M52,132 C49,127 54,123 58,127 C59,130 56,132 54,130" fill="none" '
               f'stroke="{dark}" stroke-width="1.9" stroke-linecap="round"/>')
    out.append(f'<path d="M47,143 C53,144 59,143 64,141" fill="none" stroke="{dark}" '
               f'stroke-width="1.5" stroke-linecap="round"/>')

    if detail:
        # the jowl: one rocaille curl
        out.append(f'<path d="M114,132 C110,116 96,110 88,117 C82,123 88,132 95,129 C99,127 97,121 93,122" '
                   f'fill="none" stroke="{dark}" stroke-width="1.4" stroke-linecap="round"/>')
        # the dish of the face and the brow
        out.append(f'<path d="M78,92 C84,86 94,84 102,88" fill="none" stroke="{dark}" stroke-width="1.0" '
                   f'stroke-linecap="round" opacity="0.75"/>')
        out.append(f'<path d="M70,108 C62,118 56,124 52,128" fill="none" stroke="{dark}" stroke-width="0.9" '
                   f'stroke-linecap="round" opacity="0.55"/>')
        # the throat and the crest's muscle, chased
        out.append(f'<path d="M121,146 C126,160 132,174 139,186" fill="none" stroke="{dark}" stroke-width="0.9" '
                   f'stroke-linecap="round" opacity="0.5"/>')
        out.append(f'<path d="M134,62 C146,82 152,110 155,150" fill="none" stroke="{dark}" stroke-width="0.9" '
                   f'stroke-linecap="round" opacity="0.5"/>')
        # the swept cut at the foot of the neck
        out.append(f'<path d="M144,192 C150,186 156,188 162,192" fill="none" stroke="{dark}" stroke-width="1.0" '
                   f'stroke-linecap="round" opacity="0.7"/>')
    return "\n".join(out)
