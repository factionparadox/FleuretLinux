#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write the Fleuret art kit: art/src/*.svg and art/png/*.png.

    python3 art/tools/build.py            # everything
    python3 art/tools/build.py emblem     # only names containing 'emblem'

Needs rsvg-convert for the PNGs. Text is set in EB Garamond (OFL), which
the fleuret-art package ships, falling back to Linux Libertine.
"""

import os
import subprocess
import sys

import kit
import compose as cp
from kit import C, G, fmt

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
SRC = os.path.join(ART, "src")
PNG = os.path.join(ART, "png")

DEFS = kit.defs_gilt() + kit.defs_paper() + kit.defs_relief()
OUT = {}


def put(name, width, height, body, defs=DEFS, bg=None, renders=()):
    """Register an SVG and the PNG sizes to render from it.
    renders: list of (suffix, width) — height follows the aspect."""
    OUT[name] = (kit.svg(width, height, body, defs, bg), renders, width, height)


# --------------------------------------------------------------------------
# emblem and lily
# --------------------------------------------------------------------------

EW, EH = 120, 272


def emblem_set():
    for style in ("gilt", "engraved", "sanguine"):
        put("emblem-" + style, EW, EH, f'<g transform="translate(0,2)">{kit.emblem(style)}</g>',
            renders=(("", 256), ("@2x", 512)))
    # fastfetch's logo, drawn by foot as a picture: the emblem laid on each
    # dress's terminal ground, so no transparency is left to the terminal
    for dress, ground in (("cour", C["creme"]), ("garde", G["habit_profond"])):
        put("emblem-term-" + dress, EW + 16, EH + 8,
            f'<g transform="translate(8,6)">{kit.emblem("gilt")}</g>', bg=ground,
            renders=(("", 340),))
    put("emblem-gilt-noegg", EW, EH, f'<g transform="translate(0,2)">{kit.emblem("gilt", egg=False)}</g>')
    for style in ("gilt", "engraved", "sanguine"):
        put("lys-" + style, 100, 104, kit.fleur(style), renders=(("", 128), ("@2x", 256)))
    # symbolic: one flat colour, for icon themes and small sizes
    P = kit.fleur_paths()
    body = "".join(f'<path d="{P[k]}" fill="#2B2118"/>'
                   for k in ("left", "right", "foot_l", "foot_r", "foot_c", "centre", "band"))
    put("lys-symbolic", 100, 104, body)
    D = kit.dagger_paths(150)
    dag = "".join(f'<path d="{d}" fill="#2B2118"/>' for d in
                  [D["blade"], D["ricasso"], D["grip"], D["pommel"], D["shell"]] + D["guard"] + D["ferrules"])
    put("emblem-symbolic", EW, EH,
        f'<g transform="translate(0,152) scale(1.2)">{body}</g>'
        f'<g transform="translate(40,6)">{dag}</g>')


# --------------------------------------------------------------------------
# frames, corners, trophy
# --------------------------------------------------------------------------

def ornament_set():
    for style in ("gilt", "engraved", "sanguine"):
        put("cartouche-" + style, 440, 360,
            f'<g transform="translate(40,70)">{cp.cartouche(360, 240, style, inner=None)}</g>',
            renders=(("", 440), ("@2x", 880)))
        put("corner-" + style, 96, 96, cp.corner(96, style), renders=(("", 96), ("@2x", 192)))
    put("trophee", 200, 200, cp.trophee(200), renders=(("", 200), ("@2x", 400)))
    for name, x, y, size, fn in (("c-scroll", 80, 50, 140, kit.c_scroll),
                                 ("s-scroll", 90, 45, 150, kit.s_scroll)):
        put(name + "-gilt", 180, 100, fn(x, y, size))
    put("acanthus-gilt", 120, 120, kit.acanthus(20, 110, 110, -70, curl=1))
    put("shell-gilt", 140, 90, kit.rocaille_shell(70, 80, 62))
    put("garland-gilt", 320, 90, kit.garland(10, 14, 310, 14, 50, n=7, size=6))
    put("blossom", 40, 40, kit.blossom(20, 20, 16))


# --------------------------------------------------------------------------
# the shell's ornament, once for each dress
# --------------------------------------------------------------------------

DRESS = (("cour", "gilt", C["creme"], "#E9DDBF"), ("garde", "garde", G["habit"], "#22346A"))


def cubes_def(pid, name, scale=1.0):
    """The parquetry as a fill, at any scale."""
    return (f'<pattern id="{pid}" width="14" height="24" patternUnits="userSpaceOnUse" '
            f'patternTransform="scale({fmt(scale)})">{cp.cube_tile(cp.WOODS[name])}</pattern>')


def shell_set():
    def both(name, w, h, body, defs=DEFS):
        put(name, w, h, body, defs, renders=(("", w), ("@2x", w * 2)))

    for name, style, ground, figure in DRESS:
        woods = cp.WOODS[name]
        tile = cp.damask_tile(96, ground=ground, figure=figure)
        both("tile-damas-" + name, 96, 96, tile)
        both("tile-cubes-" + name, 14, 24, cp.cube_tile(woods))
        both("tile-treillage-" + name, 48, 48, cp.marquetry_tile(48, wood=woods))
        defs = DEFS + cp.pattern_def("damas", None, 96, tile) + cubes_def("cubes", name) + cubes_def("cubes-l", name, 1.5)
        fill = "url(#damas)"
        # the bar
        both("dentelle-" + name, 32, 28, f'<g transform="translate(0,2)">{cp.frieze(32, style)}</g>')
        both("apron-" + name, 500, 64,
             f'<g transform="translate(100,0)">{cp.apron(300, 22, style, inner=fill)}</g>', defs)
        both("bracket-" + name, 136, 50, cp.bracket(style))
        both("medaillon-" + name, 38, 34,
             f'<g transform="translate(19,16)">{cp.medallion(34, 28, style, inner=ground)}</g>')
        both("fleuron-" + name, 26, 14, f'<g transform="translate(13,6)">{cp.fleuron(style)}</g>')
        # panels
        both("flourish-" + name, 360, 32, f'<g transform="translate(180,14)">{cp.flourish(360, style)}</g>')
        both("crest-" + name, 136, 56, f'<g transform="translate(68,40)">{cp.crest(30, style)}</g>')
        both("coin-" + name, 104, 104, f'<g transform="translate(4,4)">{kit.relief(cp.corner(96, style))}</g>')
        # flower marquetry: the head of a panel
        both("fleurs-" + name, 412, 64, cp.bouquet(412, 64, name))
        # small parts: the shell that is every handle and the session's
        # button, and a push button in its two states (off: wood; on: the
        # ground, with a rose)
        both("coquille-" + name, 36, 32, f'<g transform="translate(18,25)">{kit.relief(kit.coquille(0, 0, 15, style, ribs=9))}</g>')
        for state, inner in (("off", woods["mid"]), ("on", ground)):
            rose = kit.relief(kit.rose_full(20, 16, 7, style, seed=2) + kit.leaf(27, 18, 8, 20, 0.34, style)
                              + kit.leaf(13, 18, 8, 160, 0.34, style)) if state == "on" else ""
            both(f"bouton-{state}-" + name, 164, 46,
                 f'<g transform="translate(8,7)">{cp.plaque(148, 30, style, inner=inner, u=0.62)}{rose}</g>')
        # cut in nine and stretched, so its ground is one plain wood; the
        # marquetry and the damask are laid inside it by the shell
        both("plaque-" + name, 184, 124,
             f'<g transform="translate(12,12)">{cp.plaque(160, 100, style, inner=woods["mid"])}</g>')
        both("launcher-" + name, 600, 760,
             f'<g transform="translate(46,116)">'
             f'{cp.panel(500, 570, style, inner=fill, crest_sc=74, u=1.9, band="url(#cubes-l)", bw=30, woods=woods, shadow=True, life=True)}</g>',
             defs)


# --------------------------------------------------------------------------
# tiling patterns (each SVG is exactly one seamless tile)
# --------------------------------------------------------------------------

def pattern_set():
    put("tile-marqueterie", 48, 48, cp.marquetry_tile(48), renders=(("", 96),))
    put("tile-brocart-cour", 96, 96, cp.brocade_tile(96), renders=(("", 192),))
    put("tile-brocart-papier", 96, 96,
        cp.brocade_tile(96, ground=C["papier"], figure="#E2D5B5"), renders=(("", 192),))
    put("tile-brocart-garde", 96, 96,
        cp.brocade_tile(96, ground=G["habit"], figure="#24366B"), renders=(("", 192),))
    put("tile-seme-garde", 60, 60, cp.seme_tile(60), renders=(("", 120),))
    put("tile-seme-cour", 60, 60, cp.seme_tile(60, ground=C["creme"], style="gilt"),
        renders=(("", 120),))


# --------------------------------------------------------------------------
# plates: the boot plate, Saint-Michel, the lock screen, wallpapers
# --------------------------------------------------------------------------

def paper(w, h, tone=None, seed=7):
    tone = tone or C["papier"]
    return (f'<rect width="{w}" height="{h}" fill="{tone}"/>'
            f'<rect width="{w}" height="{h}" fill="{tone}" filter="url(#p-grain)"/>')


def plate_rules(w, h, inset, colour=C["encre"]):
    """The double rule of a printed plate's border."""
    return (f'<rect x="{fmt(inset)}" y="{fmt(inset)}" width="{fmt(w - 2 * inset)}" height="{fmt(h - 2 * inset)}" '
            f'fill="none" stroke="{colour}" stroke-width="{fmt(h * 0.0016)}"/>'
            f'<rect x="{fmt(inset + h * 0.006)}" y="{fmt(inset + h * 0.006)}" '
            f'width="{fmt(w - 2 * inset - h * 0.012)}" height="{fmt(h - 2 * inset - h * 0.012)}" '
            f'fill="none" stroke="{colour}" stroke-width="{fmt(h * 0.0007)}"/>')


def emblem_at(cx, cy, height, style):
    s = height / EH
    return f'<g transform="translate({fmt(cx - EW * s / 2)},{fmt(cy - EH * s / 2)}) scale({fmt(s)})">{kit.emblem(style)}</g>'


def boot_plate(w, h):
    """The title plate shown while Fleuret boots: an engraved cartouche on
    plate paper, the emblem in it, the name and motto beneath."""
    b = [paper(w, h)]
    inset = h * 0.045
    b.append(plate_rules(w, h, inset))
    cw, ch = h * 0.52, h * 0.5
    b.append(f'<g transform="translate({fmt(w / 2 - cw / 2)},{fmt(h * 0.2)})">'
             f'{cp.cartouche(cw, ch, "engraved", inner=C["creme"], garlands=True)}</g>')
    b.append(emblem_at(w / 2, h * 0.2 + ch * 0.5, ch * 0.82, "engraved"))
    b.append(cp.text(w / 2, h * 0.83, "FLEURET", h * 0.058, C["encre"], spacing=h * 0.028))
    b.append(cp.text(w / 2, h * 0.875, "La beauté est une force", h * 0.026, C["encre_douce"], italic=True))
    small = h * 0.016
    b.append(cp.text(inset * 1.3, h - inset * 0.45, "Fleuret inv. et sculp.", small, C["encre_douce"],
                     anchor="start", italic=True))
    b.append(cp.text(w - inset * 1.3, h - inset * 0.45, "Planche I", small, C["encre_douce"],
                     anchor="end", italic=True))
    b.append(cp.text(w - inset * 1.3, inset * 0.72, "F", small, C["encre_douce"], anchor="end"))
    return "".join(b)


def saint_michel(w, h, grand=False):
    """The monthly plate (the 29th, or the 28th in a short February) and,
    on 29 September, the grander one with a gilt border and full motto."""
    b = [paper(w, h, C["creme"], seed=29)]
    inset = h * 0.045
    if grand:
        band = h * 0.012
        d = (f"M{fmt(inset)},{fmt(inset)} L{fmt(w - inset)},{fmt(inset)} "
             f"L{fmt(w - inset)},{fmt(h - inset)} L{fmt(inset)},{fmt(h - inset)} Z")
        b.append(cp.moulding(d, band, "gilt"))
        for (x, y, sx, sy) in ((inset, inset, 1, 1), (w - inset, inset, -1, 1),
                               (inset, h - inset, 1, -1), (w - inset, h - inset, -1, -1)):
            b.append(f'<g transform="translate({fmt(x)},{fmt(y)}) scale({sx * h / 900},{sy * h / 900})">'
                     f'{cp.corner(150, "gilt")}</g>')
    else:
        b.append(plate_rules(w, h, inset, C["or_sombre"]))
    b.append(emblem_at(w / 2, h * 0.43, h * 0.56, "gilt"))
    b.append(cp.text(w / 2, h * 0.8, "Saint-Michel", h * 0.05, C["encre"], spacing=h * 0.006, caps=True))
    if grand:
        b.append(cp.text(w / 2, h * 0.855, "La beauté est une force", h * 0.03, C["encre_douce"], italic=True))
        b.append(cp.text(w / 2, h * 0.9, "Qui ose gagne", h * 0.022, C["amarante"], spacing=h * 0.008, caps=True))
    return "".join(b)


def wallpaper_cour(w, h):
    """Quiet enough to work on: plate paper, a whisper of damask, and the
    engraved emblem small and low, the way a vignette sits on a page."""
    b = [paper(w, h, C["papier"], seed=11)]
    b.append(f'<rect width="{w}" height="{h}" fill="url(#brocart-papier)" opacity="0.55"/>')
    b.append(f'<rect width="{w}" height="{h}" fill="{C["papier"]}" filter="url(#p-grain)" opacity="0.5"/>')
    inset = h * 0.035
    b.append(plate_rules(w, h, inset, C["encre_douce"]))
    cw, ch = h * 0.3, h * 0.26
    b.append(f'<g transform="translate({fmt(w / 2 - cw / 2)},{fmt(h * 0.6)})" opacity="0.9">'
             f'{cp.cartouche(cw, ch, "engraved", inner=C["creme"], garlands=True)}</g>')
    b.append(emblem_at(w / 2, h * 0.6 + ch * 0.5, ch * 0.84, "engraved"))
    b.append(cp.text(w / 2, h * 0.935, "La beauté est une force", h * 0.018, C["encre_douce"], italic=True))
    return "".join(b)


def wallpaper_garde(w, h):
    b = [f'<rect width="{w}" height="{h}" fill="{G["habit"]}"/>']
    b.append(f'<rect width="{w}" height="{h}" fill="url(#brocart-garde)" opacity="0.9"/>')
    b.append(f'<radialGradient id="vign" cx="0.5" cy="0.45" r="0.75">'
             f'<stop offset="0.55" stop-color="#000" stop-opacity="0"/>'
             f'<stop offset="1" stop-color="{G["habit_profond"]}" stop-opacity="0.85"/></radialGradient>'
             f'<rect width="{w}" height="{h}" fill="url(#vign)"/>')
    s = h * 0.34
    b.append(f'<g transform="translate({fmt(w / 2 - s / 2)},{fmt(h * 0.56)})">'
             f'<g transform="scale({fmt(s / 200)})">{cp.trophee(200)}</g></g>')
    b.append(cp.text(w / 2, h * 0.94, "Qui ose gagne", h * 0.02, G["or_clair"], spacing=h * 0.006, caps=True))
    return "".join(b)


def scaled_fill(w, h, pid, k, opacity=1.0):
    """a pattern laid at k times its size, whatever the plate's size"""
    return (f'<g transform="scale({fmt(k)})" opacity="{opacity}">'
            f'<rect width="{fmt(w / k + 1)}" height="{fmt(h / k + 1)}" fill="url(#{pid})"/></g>')


def vignette(w, h, colour, strength=0.85, vid="vign"):
    return (f'<radialGradient id="{vid}" cx="0.5" cy="0.45" r="0.78">'
            f'<stop offset="0.5" stop-color="#000" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{colour}" stop-opacity="{strength}"/></radialGradient>'
            f'<rect width="{w}" height="{h}" fill="url(#{vid})"/>')


def wallpaper_cour_seme(w, h):
    """Cream powdered with small gilt lilies, like the endpapers of a
    royal binding; a cartouche with the motto low down."""
    b = [paper(w, h, C["creme"], seed=17)]
    b.append(scaled_fill(w, h, "seme-cour", h / 540, 0.5))
    b.append(f'<rect width="{w}" height="{h}" fill="{C["creme"]}" filter="url(#p-grain)" opacity="0.45"/>')
    b.append(plate_rules(w, h, h * 0.035, C["or_sombre"]))
    b.append(cp.text(w / 2, h * 0.935, "La beauté est une force", h * 0.018, C["encre_douce"], italic=True))
    return "".join(b)


def wallpaper_cour_azur(w, h):
    """Azure, semé de lis or: the old arms of France as a ground, the gilt
    emblem lit above a quiet motto."""
    b = [f'<rect width="{w}" height="{h}" fill="{C["bleu_roi"]}"/>']
    b.append(scaled_fill(w, h, "seme-azur", h / 600, 0.9))
    b.append(vignette(w, h, "#0B1736", 0.8, "vign-azur"))
    b.append(plate_rules(w, h, h * 0.035, C["or_vieux"]))
    b.append(lit_emblem(w / 2, h * 0.46, h * 0.36))
    b.append(cp.text(w / 2, h * 0.9, "La beauté est une force", h * 0.02, C["or_clair"], italic=True))
    return "".join(b)


def wallpaper_garde_parement(w, h):
    """The regiment's red facings, woven, under a gilt rule; the motto in
    gold."""
    b = [f'<rect width="{w}" height="{h}" fill="{G["parement"]}"/>']
    b.append(scaled_fill(w, h, "brocart-parement", h / 700))
    b.append(vignette(w, h, "#3A0A10", 0.85, "vign-parement"))
    b.append(plate_rules(w, h, h * 0.035, G["or_vieux"]))
    b.append(cp.text(w / 2, h * 0.94, "Qui ose gagne", h * 0.02, G["or_clair"], spacing=h * 0.006, caps=True))
    return "".join(b)


def wallpaper_garde_nuit(w, h):
    """The camp at night: the deepest blue, a powdering of lilies, and the
    emblem lit as if by a lantern."""
    b = [f'<rect width="{w}" height="{h}" fill="{G["habit_profond"]}"/>']
    b.append(scaled_fill(w, h, "seme-garde", h / 520, 0.3))
    b.append(f'<radialGradient id="lantern" cx="0.5" cy="0.42" r="0.4">'
             f'<stop offset="0" stop-color="{G["or_clair"]}" stop-opacity="0.16"/>'
             f'<stop offset="1" stop-color="{G["or_clair"]}" stop-opacity="0"/></radialGradient>'
             f'<rect width="{w}" height="{h}" fill="url(#lantern)"/>')
    b.append(vignette(w, h, "#05080F", 0.9, "vign-nuit"))
    b.append(lit_emblem(w / 2, h * 0.42, h * 0.42))
    b.append(cp.text(w / 2, h * 0.9, "Qui ose gagne", h * 0.02, G["or_vieux"], spacing=h * 0.006, caps=True))
    return "".join(b)


def tablets(w, h, name, style):
    """The lock screen's two tablets, one either side of the emblem like
    the supporters of a shield: the shell writes the hour in the left
    one and the date in the right. Their centres are 0.37 h from the
    middle, at the emblem's height; each is 0.317 h by 0.187 h. Cabinet
    work: a marquetry border, then damask sunk inside it."""
    k = h / 600
    pw, ph = 190, 112
    out = []
    for side in (-1, 1):
        x = w / 2 + side * 0.37 * h - pw * k / 2
        y = 0.40 * h - ph * k / 2
        out.append(f'<g transform="translate({fmt(x)},{fmt(y)}) scale({fmt(k)})">'
                   f'{cp.panel(pw, ph, style, inner="url(#damas-" + name + ")", crest_sc=30, swags=False, band="url(#cubes-" + name + ")", bw=10, woods=cp.WOODS[name], shadow=True)}</g>')
    return "".join(out)


def lit_emblem(cx, cy, height):
    """The gilt emblem with the shadow it throws on the plate."""
    s = height / EH
    return (f'<g transform="translate({fmt(cx - EW * s / 2)},{fmt(cy - EH * s / 2)}) scale({fmt(s)})">'
            f'<g filter="url(#ombre)">{kit.emblem("gilt")}</g></g>')


def lock_garde(w, h):
    """The military lock screen: the emblem on the regimental blue, the
    motto on a ribbon, amaranth used once."""
    b = [f'<rect width="{w}" height="{h}" fill="{G["habit_profond"]}"/>',
         f'<rect width="{w}" height="{h}" fill="url(#seme-garde)" opacity="0.35"/>']
    b.append(lit_emblem(w / 2, h * 0.4, h * 0.5))
    b.append(tablets(w, h, "garde", "garde"))
    rw = h * 0.5
    y = h * 0.72
    ribbon = (f"M{fmt(w / 2 - rw / 2)},{fmt(y)} C{fmt(w / 2 - rw / 4)},{fmt(y - h * 0.02)} "
              f"{fmt(w / 2 + rw / 4)},{fmt(y - h * 0.02)} {fmt(w / 2 + rw / 2)},{fmt(y)} "
              f"L{fmt(w / 2 + rw / 2 + h * 0.03)},{fmt(y + h * 0.05)} L{fmt(w / 2 + rw / 2 - h * 0.01)},{fmt(y + h * 0.045)} "
              f"C{fmt(w / 2 + rw / 4)},{fmt(y + h * 0.025)} {fmt(w / 2 - rw / 4)},{fmt(y + h * 0.025)} "
              f"{fmt(w / 2 - rw / 2 + h * 0.01)},{fmt(y + h * 0.045)} L{fmt(w / 2 - rw / 2 - h * 0.03)},{fmt(y + h * 0.05)} Z")
    b.append(f'<path d="{ribbon}" fill="#150E06" opacity="0.35" transform="translate({fmt(h * 0.003)},{fmt(h * 0.007)})"/>')
    b.append(f'<path d="{ribbon}" fill="{G["amarante"]}" stroke="{G["or_sombre"]}" stroke-width="{fmt(h * 0.002)}"/>')
    b.append(cp.text(w / 2, y + h * 0.028, "Qui ose gagne", h * 0.026, G["dentelle"], spacing=h * 0.005, caps=True))
    return "".join(b)


def lock_cour(w, h):
    """The court's lock screen: the gilt emblem on damask paper, the motto
    on a ribbon of bleu roi. The same composition as the Garde's, so the
    shell lays the clock and the prompt out once."""
    b = [paper(w, h, C["papier"], seed=13),
         f'<rect width="{w}" height="{h}" fill="url(#brocart-papier)" opacity="0.7"/>',
         f'<rect width="{w}" height="{h}" fill="{C["papier"]}" filter="url(#p-grain)" opacity="0.5"/>',
         plate_rules(w, h, h * 0.035, C["encre_douce"])]
    b.append(lit_emblem(w / 2, h * 0.4, h * 0.5))
    b.append(tablets(w, h, "cour", "gilt"))
    rw = h * 0.56
    y = h * 0.72
    ribbon = (f"M{fmt(w / 2 - rw / 2)},{fmt(y)} C{fmt(w / 2 - rw / 4)},{fmt(y - h * 0.02)} "
              f"{fmt(w / 2 + rw / 4)},{fmt(y - h * 0.02)} {fmt(w / 2 + rw / 2)},{fmt(y)} "
              f"L{fmt(w / 2 + rw / 2 + h * 0.03)},{fmt(y + h * 0.05)} L{fmt(w / 2 + rw / 2 - h * 0.01)},{fmt(y + h * 0.045)} "
              f"C{fmt(w / 2 + rw / 4)},{fmt(y + h * 0.025)} {fmt(w / 2 - rw / 4)},{fmt(y + h * 0.025)} "
              f"{fmt(w / 2 - rw / 2 + h * 0.01)},{fmt(y + h * 0.045)} L{fmt(w / 2 - rw / 2 - h * 0.03)},{fmt(y + h * 0.05)} Z")
    b.append(f'<path d="{ribbon}" fill="#150E06" opacity="0.35" transform="translate({fmt(h * 0.003)},{fmt(h * 0.007)})"/>')
    b.append(f'<path d="{ribbon}" fill="{C["bleu_roi"]}" stroke="{C["or_sombre"]}" stroke-width="{fmt(h * 0.002)}"/>')
    b.append(cp.text(w / 2, y + h * 0.028, "La beauté est une force", h * 0.026, C["creme"], spacing=h * 0.004, caps=True))
    return "".join(b)


def grub_background(w, h):
    """GRUB's screen: the emblem small at the head of the plate, the name,
    and an engraved cartouche below that the boot menu sits inside."""
    b = [paper(w, h)]
    inset = h * 0.045
    b.append(plate_rules(w, h, inset))
    b.append(emblem_at(w / 2, h * 0.2, h * 0.26, "engraved"))
    b.append(cp.text(w / 2, h * 0.42, "FLEURET", h * 0.05, C["encre"], spacing=h * 0.024))
    b.append(cp.text(w / 2, h * 0.462, "La beauté est une force", h * 0.022, C["encre_douce"], italic=True))
    cw, ch = w * 0.42, h * 0.3
    b.append(f'<g transform="translate({fmt(w / 2 - cw / 2)},{fmt(h * 0.55)})">'
             f'{cp.cartouche(cw, ch, "engraved", inner=C["creme"], garlands=False)}</g>')
    small = h * 0.016
    b.append(cp.text(inset * 1.3, h - inset * 0.45, "Fleuret inv. et sculp.", small, C["encre_douce"],
                     anchor="start", italic=True))
    b.append(cp.text(w - inset * 1.3, h - inset * 0.45, "Planche I", small, C["encre_douce"],
                     anchor="end", italic=True))
    return "".join(b)


def isolinux_splash(w, h):
    b = [paper(w, h)]
    b.append(plate_rules(w, h, h * 0.04))
    b.append(emblem_at(w * 0.5, h * 0.2, h * 0.28, "engraved"))
    b.append(cp.text(w / 2, h * 0.43, "FLEURET", h * 0.06, C["encre"], spacing=h * 0.02))
    return "".join(b)


def plate_set():
    pdefs = DEFS + cp.pattern_def("brocart-papier", None, 96,
                                  cp.brocade_tile(96, ground=C["papier"], figure="#E2D5B5"))
    pdefs += cp.pattern_def("brocart-garde", None, 96,
                            cp.brocade_tile(96, ground=G["habit"], figure="#22346A"))
    pdefs += cp.pattern_def("seme-garde", None, 60, cp.seme_tile(60))
    pdefs += cp.pattern_def("seme-cour", None, 60, cp.seme_tile(60, ground=C["creme"], style="gilt"))
    pdefs += cp.pattern_def("seme-azur", None, 60, cp.seme_tile(60, ground=C["bleu_roi"], style="gilt"))
    pdefs += cp.pattern_def("brocart-parement", None, 96,
                            cp.brocade_tile(96, ground=G["parement"], figure="#8A1B26"))
    for name, _style, ground, figure in DRESS:
        pdefs += cp.pattern_def("damas-" + name, None, 96, cp.damask_tile(96, ground=ground, figure=figure))
        pdefs += cubes_def("cubes-" + name, name)
    put("grub-background", 1920, 1080, grub_background(1920, 1080), pdefs, renders=(("", 1920),))
    put("isolinux-splash", 640, 480, isolinux_splash(640, 480), pdefs, renders=(("", 640),))
    put("grub-select", 40, 36,
        f'<rect x="0" y="0" width="40" height="36" fill="{C["bleu_roi"]}" opacity="0.12"/>'
        f'<rect x="0" y="0" width="40" height="1.5" fill="{C["or_vieux"]}"/>'
        f'<rect x="0" y="34.5" width="40" height="1.5" fill="{C["or_vieux"]}"/>',
        renders=(("", 40),))
    for (w, h, tag) in ((1920, 1080, "1080p"), (2880, 1920, "framework")):
        put(f"plate-boot-{tag}", w, h, boot_plate(w, h), pdefs, renders=(("", w),))
        put(f"plate-saint-michel-{tag}", w, h, saint_michel(w, h), pdefs, renders=(("", w),))
        put(f"plate-saint-michel-grand-{tag}", w, h, saint_michel(w, h, True), pdefs, renders=(("", w),))
        put(f"wallpaper-cour-{tag}", w, h, wallpaper_cour(w, h), pdefs, renders=(("", w),))
        put(f"wallpaper-garde-{tag}", w, h, wallpaper_garde(w, h), pdefs, renders=(("", w),))
        # more to choose from (fleuret-tableau, or the cabinet's Réglages)
        put(f"wallpaper-cour-2-{tag}", w, h, wallpaper_cour_seme(w, h), pdefs, renders=(("", w),))
        put(f"wallpaper-cour-3-{tag}", w, h, wallpaper_cour_azur(w, h), pdefs, renders=(("", w),))
        put(f"wallpaper-garde-2-{tag}", w, h, wallpaper_garde_parement(w, h), pdefs, renders=(("", w),))
        put(f"wallpaper-garde-3-{tag}", w, h, wallpaper_garde_nuit(w, h), pdefs, renders=(("", w),))
        put(f"lock-garde-{tag}", w, h, lock_garde(w, h), pdefs, renders=(("", w),))
        put(f"lock-cour-{tag}", w, h, lock_cour(w, h), pdefs, renders=(("", w),))


# --------------------------------------------------------------------------

def main(argv):
    emblem_set()
    ornament_set()
    shell_set()
    pattern_set()
    plate_set()
    want = argv[1:] if len(argv) > 1 else None
    os.makedirs(SRC, exist_ok=True)
    os.makedirs(PNG, exist_ok=True)
    n = 0
    for name, (svg, renders, w, h) in sorted(OUT.items()):
        if want and not any(x in name for x in want):
            continue
        path = os.path.join(SRC, name + ".svg")
        with open(path, "w") as f:
            f.write(svg)
        for suffix, width in renders:
            out = os.path.join(PNG, name + suffix + ".png")
            subprocess.run(["rsvg-convert", "-w", str(width), "-o", out, path], check=True)
        n += 1
    print("wrote %d pieces into art/src and art/png" % n)


if __name__ == "__main__":
    main(sys.argv)
