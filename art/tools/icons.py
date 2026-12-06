#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fleuret's own icons: programs, places, devices and files, in both dresses.

    python3 art/tools/icons.py        # writes art/icons/Fleuret-Cour and
                                      # art/icons/Fleuret-Garde

The icons you meet everywhere (programs, folders, drives, documents) are
drawn here. Toolbar glyphs come from the Fleuret theme underneath (Papirus
in Fleuret's colours, without its program icons); a program Fleuret does
not ship and draw keeps the icon it brought with it.

One set of shapes, two dresses:
  La Cour   cream lacquer and gilt, the marks in bleu roi
  La Garde  regimental blue, red facings, gold lace, the marks in gold
A folder's front is a cartouche (its top a shallow arch, edged in gilt),
a document is a sheet with its corner turned and a gilt rule, and a
device is a lacquered case with gilt edges. Every icon is drawn on a
64 x 64 grid and kept bold enough to read at 16.
"""

import json
import math
import os
import re
import shutil

import kit

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "icons")
P = json.load(open(os.path.join(HERE, "..", "palette.json")))
C, G = P["cour"], P["garde"]

DRESS = {
    "cour": dict(
        name="Fleuret-Cour", comment="Fleuret Linux, La Cour: cream lacquer, gilt and bleu roi",
        back=(C["or_clair"], C["or_vieux"], C["or_sombre"]), front=("#FBF6EA", C["creme"], C["papier"]),
        edge=C["or_vieux"], edge_hi=C["or_clair"], mark=C["bleu_roi"], sheet_mark=C["bleu_roi"], ink=C["encre"],
        paper=("#FFFDF6", C["creme"], C["papier"]), band=C["or_vieux"],
        case=(C["creme"], C["papier"], C["papier_ombre"]), metal=("#E9ECF0", "#B9BEC6", "#8A9099"),
        tint={"pdf": C["sanguine"], "image": C["bleu_france"], "audio": C["amarante"], "video": C["bleu_roi"],
              "archive": C["or_sombre"], "sheet": "#4E7A4A", "slides": C["sanguine"], "code": C["encre_douce"],
              "font": C["encre"], "exec": C["encre_douce"], "unknown": C["encre_douce"]},
        sea=("#6E94D6", C["bleu_france"], C["bleu_roi"]), drape=("#B8507A", C["amarante"], "#5E1A38"),
        sky=("#E4ECF8", C["bleu_pale"]), hill=("#B9CFB3", C["celadon"], "#6F8F69"),
        book={"writer": C["bleu_france"], "calc": "#4E7A4A", "impress": C["sanguine"], "draw": "#B8862E",
              "base": C["amarante"], "math": C["encre_douce"]}),
    "garde": dict(
        name="Fleuret-Garde", comment="Fleuret Linux, La Garde: regimental blue, red facings and gold lace",
        back=("#C23A44", G["parement"], "#6E1720"), front=(G["habit_clair"], G["habit"], G["habit_profond"]),
        edge=G["or_vieux"], edge_hi=G["or_clair"], mark=G["or_clair"], sheet_mark=G["habit"], ink=G["encre"],
        paper=("#FFFFFF", G["dentelle"], "#E2DCCD"), band=G["parement"],
        case=(G["habit_clair"], G["habit"], G["habit_profond"]), metal=("#E9ECF0", "#B9BEC6", "#8A9099"),
        tint={"pdf": G["parement"], "image": G["habit_clair"], "audio": G["amarante"], "video": G["habit"],
              "archive": G["or_sombre"], "sheet": "#3F6B45", "slides": G["parement"], "code": G["habit"],
              "font": G["encre"], "exec": G["habit"], "unknown": G["habit"]},
        sea=("#5D7DC4", G["habit_clair"], G["habit_profond"]), drape=("#C23A44", G["parement"], "#6E1720"),
        sky=("#DCE4F4", "#A9B8DA"), hill=("#9DBB98", "#6E9468", "#3F6B45"),
        book={"writer": G["habit_clair"], "calc": "#3F6B45", "impress": G["parement"], "draw": G["or_sombre"],
              "base": G["amarante"], "math": G["habit_profond"]}),
}


def grad(gid, stops, x2="0", y2="1"):
    s = "".join('<stop offset="%s" stop-color="%s"/>' % (o, c)
                for o, c in zip(("0", "0.55", "1")[:len(stops)] if len(stops) == 3 else ("0", "1"), stops))
    return '<linearGradient id="%s" x1="0" y1="0" x2="%s" y2="%s">%s</linearGradient>' % (gid, x2, y2, s)


def defs(d):
    return "".join([
        grad("back", d["back"]), grad("front", d["front"]), grad("paper", d["paper"], x2="0.3"),
        grad("case", d["case"]), grad("metal", d["metal"], x2="1", y2="0"),
        grad("sea", d["sea"], x2="0.6"), grad("drape", d["drape"], x2="1", y2="0"),
        grad("sky", d["sky"]), grad("hill", d["hill"]),
        grad("gilt", (d["edge_hi"], d["edge"], C["or_sombre"] if d is DRESS["cour"] else G["or_sombre"])),
        '<linearGradient id="giltl" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="64">'
        '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (d["edge_hi"], d["edge"]),
        '<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" '
        'stdDeviation="1.1"/><feOffset dy="1.2"/><feComponentTransfer><feFuncA type="linear" slope="0.35"/>'
        '</feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>'])


def straight_gilt(body):
    """A gradient sized to its object has nothing to size a straight line
    by, so a level or upright gilt line would not be drawn at all: those
    take a gradient laid over the whole 64 x 64 instead."""
    def fix(m):
        e = m.group(0)
        dd = re.search(r'\bd="([^"]*)"', e)
        if dd and re.fullmatch(r"[MHV0-9.,\s-]+", dd.group(1)):
            e = e.replace('stroke="url(#gilt)"', 'stroke="url(#giltl)"')
        return e
    return re.sub(r'<path\b[^>]*stroke="url\(#gilt\)"[^>]*/>', fix, body)


def svg(d, body):
    body = straight_gilt(body)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            '<defs>%s</defs><g filter="url(#sh)">%s</g></svg>' % (defs(d), body))


# ---------------------------------------------------------------- marks
# Each mark is drawn about (0, 0) in a 24-unit box, in one colour `c`.

def stroke(c, w=2.4):
    return 'fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"' % (c, w)


def m_lys(c):
    P_ = kit.fleur_paths()
    body = "".join('<path d="%s"/>' % P_[k] for k in ("left", "right", "foot_l", "foot_r", "foot_c", "centre", "band"))
    return '<g fill="%s" transform="translate(-11,-12) scale(0.22)">%s</g>' % (c, body)


def m_docs(c):
    return ('<path d="M-7,-10 H4 L8,-6 V10 H-7 Z" %s/>' % stroke(c, 2.2) +
            '<path d="M-3,-3 H4 M-3,1.5 H4 M-3,6 H2" %s/>' % stroke(c, 2.0))


def m_download(c):
    return ('<path d="M0,-10 V3 M-6,-3 L0,3 L6,-3" %s/>' % stroke(c, 2.6) +
            '<path d="M-9,4 V9 H9 V4" %s/>' % stroke(c, 2.4))


def m_music(c):
    return ('<path d="M-3,6 V-8 L9,-10 V4" %s/>' % stroke(c, 2.2) +
            '<ellipse cx="-6" cy="6.5" rx="3.6" ry="2.8" fill="%s"/>' % c +
            '<ellipse cx="6" cy="4.5" rx="3.6" ry="2.8" fill="%s"/>' % c +
            '<path d="M-3,-4 L9,-6" %s/>' % stroke(c, 2.6))


def m_picture(c):
    return ('<rect x="-10" y="-8" width="20" height="16" rx="2" %s/>' % stroke(c, 2.2) +
            '<path d="M-9,7 L-3,0 L1,4 L4,1.5 L9,6" %s/>' % stroke(c, 2.0) +
            '<circle cx="4" cy="-3" r="2.3" fill="%s"/>' % c)


def m_video(c):
    return ('<rect x="-10" y="-8" width="20" height="16" rx="3" %s/>' % stroke(c, 2.2) +
            '<path d="M-3,-4.5 L5,0 L-3,4.5 Z" fill="%s"/>' % c)


def m_desktop(c):
    return ('<rect x="-10" y="-9" width="20" height="13" rx="1.5" %s/>' % stroke(c, 2.2) +
            '<path d="M0,4 V8 M-5,9 H5" %s/>' % stroke(c, 2.4))


def m_templates(c):
    return ('<path d="M-7,-10 H4 L8,-6 V10 H-7 Z" %s stroke-dasharray="3 2.4"/>' % stroke(c, 2.0) +
            '<path d="M0,-3 V5 M-4,1 H4" %s/>' % stroke(c, 2.2))


def m_public(c):
    return ('<circle cx="-4.5" cy="-4" r="3.2" fill="%s"/><circle cx="4.5" cy="-4" r="3.2" fill="%s"/>' % (c, c) +
            '<path d="M-10,8 C-10,2 1,2 1,8 M-1,8 C-1,2 10,2 10,8" %s/>' % stroke(c, 2.2))


def m_home(c):
    return ('<path d="M-10,0 L0,-9 L10,0" %s/>' % stroke(c, 2.4) +
            '<path d="M-7,-2 V9 H7 V-2" %s/>' % stroke(c, 2.2) +
            '<rect x="-2" y="3" width="4" height="6" fill="%s"/>' % c)


def m_globe(c):
    return ('<circle r="9.5" %s/>' % stroke(c, 2.2) +
            '<ellipse rx="4" ry="9.5" %s/>' % stroke(c, 1.8) +
            '<path d="M-9.5,0 H9.5 M-8,-5 H8 M-8,5 H8" %s/>' % stroke(c, 1.6))


def m_lines(c):
    return '<path d="M-8,-7 H8 M-8,-2 H8 M-8,3 H8 M-8,8 H3" %s/>' % stroke(c, 2.2)


def m_seal(c, d):
    return ('<circle r="9" fill="%s"/>' % c +
            '<circle r="6.4" fill="none" stroke="%s" stroke-width="1" opacity="0.6"/>' % d["paper"][0] +
            '<g transform="scale(0.62)">%s</g>' % m_lys(d["paper"][0]))


def m_box(c):
    return ('<rect x="-10" y="-6" width="20" height="15" rx="1.5" %s/>' % stroke(c, 2.2) +
            '<path d="M-10,-6 L-7,-10 H7 L10,-6" %s/>' % stroke(c, 2.0) +
            '<path d="M0,-6 V9" %s/>' % stroke(c, 2.6) +
            '<path d="M0,-6 C-5,-12 -8,-6 0,-6 C8,-6 5,-12 0,-6" %s/>' % stroke(c, 1.8))


def m_initial(c, d):
    return ('<rect x="-9" y="-9" width="8" height="8" rx="1" fill="%s"/>' % c +
            '<path d="M2,-7.5 H9 M2,-3 H9 M-9,2 H9 M-9,6.5 H6" %s/>' % stroke(c, 2.0))


def m_grid(c):
    return ('<rect x="-10" y="-8" width="20" height="16" rx="1" %s/>' % stroke(c, 2.0) +
            '<path d="M-10,-3 H10 M-10,2.5 H10 M-3.5,-8 V8 M3.5,-8 V8" %s/>' % stroke(c, 1.6))


def m_bars(c):
    return ('<path d="M-10,8 H10" %s/>' % stroke(c, 2.2) +
            '<rect x="-8" y="0" width="4" height="7" fill="%s"/><rect x="-2" y="-5" width="4" height="12" fill="%s"/>'
            '<rect x="4" y="-9" width="4" height="16" fill="%s"/>' % (c, c, c))


def m_code(c):
    return '<path d="M-5,-7 L-11,0 L-5,7 M5,-7 L11,0 L5,7 M2,-9 L-2,9" %s/>' % stroke(c, 2.4)


def m_gear(c):
    teeth = []
    for i in range(8):
        a = i * math.pi / 4
        x, y = 9.5 * math.cos(a), 9.5 * math.sin(a)
        teeth.append('<circle cx="%.2f" cy="%.2f" r="2.3" fill="%s"/>' % (x, y, c))
    return ('<circle r="7.6" fill="%s"/>' % c + "".join(teeth) +
            '<circle r="3.2" fill="#FFFFFF" opacity="0.85"/>')


def m_text(c, t, size=15, dy=5.2):
    return ('<text x="0" y="%s" font-family="EB Garamond, serif" font-weight="700" font-size="%s" '
            'text-anchor="middle" fill="%s">%s</text>' % (dy, size, c, t))


def m_disc(c):
    return ('<circle r="9.5" %s/>' % stroke(c, 2.2) + '<circle r="3" %s/>' % stroke(c, 2.0) +
            '<path d="M-6,-3 A6.6,6.6 0 0 1 -1,-6.4" %s/>' % stroke(c, 1.6))


def at(x, y, s, body):
    return '<g transform="translate(%s,%s) scale(%s)">%s</g>' % (x, y, s, body)


# ---------------------------------------------------------------- shapes

def folder(d, mark=None, open_=False):
    back = ('<path d="M5,15 Q5,10 10,10 H23 Q26,10 28,12.5 L30,14 H54 Q59,14 59,19 V50 H5 Z" '
            'fill="url(#back)" stroke="%s" stroke-width="0.8"/>' % d["edge"])
    paper = '<rect x="10" y="17" width="44" height="18" rx="1.5" fill="%s" opacity="0.95"/>' % d["paper"][0]
    top = "M3,25 C13,25 21,21 32,21 C43,21 51,25 61,25" if not open_ else "M7,25 C15,25 22,22 32,22 C42,22 49,25 57,25"
    front_d = top + (" L61,52 Q61,56 57,56 L7,56 Q3,56 3,52 Z" if not open_ else " L60,52 Q60,56 56,56 L8,56 Q4,56 4,52 Z")
    front = '<path d="%s" fill="url(#front)" stroke="url(#gilt)" stroke-width="1.8" stroke-linejoin="round"/>' % front_d
    lace = '<path d="%s" fill="none" stroke="%s" stroke-width="0.7" opacity="0.55" transform="translate(0,2.2)"/>' % (
        top.replace("M3,25", "M6,25").replace("61,25", "58,25"), d["edge_hi"])
    bead = '<circle cx="32" cy="21" r="1.7" fill="url(#gilt)"/>'
    m = at(32, 40, 0.92, (mark or m_lys)(d["mark"])) if mark is not False else ""
    return back + paper + front + lace + bead + m


def sheet(d, mark_svg):
    body = ('<path d="M13,5 H41 L52,16 V58 Q52,60 50,60 H15 Q13,60 13,58 Z" fill="url(#paper)" '
            'stroke="url(#gilt)" stroke-width="1.6" stroke-linejoin="round"/>')
    fold = ('<path d="M41,5 V14 Q41,16 43,16 H52" fill="%s" stroke="url(#gilt)" stroke-width="1.4" '
            'stroke-linejoin="round"/>' % d["paper"][2])
    band = '<path d="M17,53 H48" stroke="%s" stroke-width="2.2" stroke-linecap="round" opacity="0.85"/>' % d["band"]
    return body + fold + band + at(32.5, 34, 1.05, mark_svg)


def case(d, inner):
    return inner


def drive(d):
    return ('<rect x="6" y="18" width="52" height="30" rx="5" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<path d="M10,38 H54" stroke="%s" stroke-width="0.9" opacity="0.6"/>' % d["edge"] +
            '<circle cx="48" cy="43" r="2" fill="%s"/>' % ("#6FBF73") +
            '<rect x="12" y="41" width="22" height="3.2" rx="1.6" fill="%s" opacity="0.55"/>' % d["mark"] +
            at(20, 28, 0.42, m_lys(d["mark"])))


def usb(d):
    return ('<rect x="25" y="44" width="14" height="15" rx="1.5" fill="url(#metal)" stroke="%s" stroke-width="0.8"/>' % C["encre_douce"] +
            '<rect x="28" y="49" width="3" height="3" fill="%s"/><rect x="33" y="49" width="3" height="3" fill="%s"/>' % (C["encre_douce"], C["encre_douce"]) +
            '<rect x="19" y="5" width="26" height="41" rx="5" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            + at(32, 24, 0.62, m_lys(d["mark"])))


def sdcard(d):
    return ('<path d="M18,6 H40 L48,14 V56 Q48,58 46,58 H18 Q16,58 16,56 V8 Q16,6 18,6 Z" fill="url(#case)" '
            'stroke="url(#gilt)" stroke-width="1.8" stroke-linejoin="round"/>' +
            "".join('<rect x="%d" y="9" width="3.2" height="9" rx="0.8" fill="url(#gilt)"/>' % x for x in (21, 26, 31, 36))
            + at(32, 38, 0.6, m_lys(d["mark"])))


def disc(d):
    return ('<circle cx="32" cy="32" r="26" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<circle cx="32" cy="32" r="18" fill="none" stroke="%s" stroke-width="0.8" opacity="0.45"/>' % d["edge_hi"] +
            '<path d="M14,22 A20,20 0 0 1 28,12" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" opacity="0.6"/>'
            '<circle cx="32" cy="32" r="7.5" fill="url(#gilt)"/><circle cx="32" cy="32" r="3.2" fill="%s"/>' % d["ink"])


def laptop(d):
    return ('<rect x="10" y="10" width="44" height="31" rx="3" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<rect x="14" y="14" width="36" height="23" rx="1.2" fill="%s"/>' % d["ink"] +
            at(32, 25.5, 0.5, m_lys(d["edge_hi"])) +
            '<path d="M4,46 H60 L56,53 Q55,55 53,55 H11 Q9,55 8,53 Z" fill="url(#case)" stroke="url(#gilt)" '
            'stroke-width="1.6" stroke-linejoin="round"/><path d="M27,47.5 H37" stroke="%s" stroke-width="1.6" '
            'stroke-linecap="round" opacity="0.6"/>' % d["edge"])


def monitor(d):
    return ('<rect x="5" y="8" width="54" height="36" rx="3" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<rect x="9" y="12" width="46" height="28" rx="1" fill="%s"/>' % d["ink"] + at(32, 26, 0.55, m_lys(d["edge_hi"])) +
            '<path d="M27,44 L25,53 H39 L37,44" fill="url(#gilt)"/><path d="M18,55 H46" stroke="url(#gilt)" '
            'stroke-width="3" stroke-linecap="round"/>')


def phone(d):
    return ('<rect x="17" y="4" width="30" height="56" rx="6" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<rect x="20.5" y="10" width="23" height="40" rx="1.5" fill="%s"/>' % d["ink"] + at(32, 30, 0.5, m_lys(d["edge_hi"])) +
            '<rect x="28" y="53.5" width="8" height="2.2" rx="1.1" fill="url(#gilt)"/>')


def camera(d):
    return ('<path d="M8,20 H20 L24,13 H40 L44,20 H56 Q59,20 59,23 V50 Q59,53 56,53 H8 Q5,53 5,50 V23 Q5,20 8,20 Z" '
            'fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8" stroke-linejoin="round"/>'
            '<circle cx="32" cy="36" r="12" fill="url(#gilt)"/><circle cx="32" cy="36" r="8.5" fill="%s"/>' % d["ink"] +
            '<circle cx="29" cy="33" r="2.4" fill="#FFFFFF" opacity="0.7"/>')


def printer(d):
    return ('<rect x="17" y="6" width="30" height="18" rx="1" fill="url(#paper)" stroke="url(#gilt)" stroke-width="1.4"/>'
            '<rect x="5" y="22" width="54" height="24" rx="4" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<path d="M17,40 H47 V58 H17 Z" fill="url(#paper)" stroke="url(#gilt)" stroke-width="1.4"/>'
            '<path d="M22,46 H42 M22,51 H36" stroke="%s" stroke-width="1.8" stroke-linecap="round"/>' % d["mark"] +
            '<circle cx="51" cy="30" r="2" fill="#6FBF73"/>')


def keyboard(d):
    keys = "".join('<rect x="%.1f" y="%.1f" width="5" height="4.6" rx="0.8" fill="%s" opacity="0.8"/>'
                   % (10 + i * 6.3, 22 + j * 6.2, d["mark"]) for j in range(3) for i in range(7))
    return ('<rect x="4" y="16" width="56" height="32" rx="4" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            + keys + '<rect x="18" y="40.6" width="28" height="4.4" rx="0.8" fill="%s" opacity="0.8"/>' % d["mark"])


def mouse(d):
    return ('<path d="M32,6 C46,6 50,18 50,32 C50,48 42,58 32,58 C22,58 14,48 14,32 C14,18 18,6 32,6 Z" '
            'fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<path d="M14.5,26 H49.5 M32,6 V26" stroke="url(#gilt)" stroke-width="1.4"/>'
            '<rect x="30" y="12" width="4" height="8" rx="2" fill="%s"/>' % d["mark"])


def headphones(d):
    return ('<path d="M12,38 V30 C12,16 21,8 32,8 C43,8 52,16 52,30 V38" fill="none" stroke="url(#gilt)" '
            'stroke-width="4" stroke-linecap="round"/>'
            '<rect x="7" y="34" width="13" height="22" rx="5" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.6"/>'
            '<rect x="44" y="34" width="13" height="22" rx="5" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.6"/>')


def speaker(d):
    return ('<rect x="14" y="4" width="36" height="56" rx="5" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<circle cx="32" cy="40" r="11" fill="url(#gilt)"/><circle cx="32" cy="40" r="7.5" fill="%s"/>' % d["ink"] +
            '<circle cx="32" cy="17" r="5" fill="url(#gilt)"/><circle cx="32" cy="17" r="3" fill="%s"/>' % d["ink"])


def urn(d, full=False):
    papers = ('<path d="M20,18 L24,5 L33,8 L30,19 Z" fill="url(#paper)" stroke="url(#gilt)" stroke-width="1"/>'
              '<path d="M30,18 L38,6 L45,11 L40,20 Z" fill="url(#paper)" stroke="url(#gilt)" stroke-width="1"/>') if full else ""
    return (papers +
            '<path d="M14,19 H50 Q52,19 51,22 L46,55 Q45,59 41,59 H23 Q19,59 18,55 L13,22 Q12,19 14,19 Z" '
            'fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8" stroke-linejoin="round"/>'
            '<rect x="10" y="15" width="44" height="6" rx="2.5" fill="url(#gilt)"/>'
            '<path d="M17,30 H47 M19,48 H45" stroke="url(#gilt)" stroke-width="2"/>'
            + at(32, 39, 0.42, m_lys(d["mark"])))


# ---------------------------------------------------------------- programs
# A program is an object of the period, drawn in the same lacquer and
# gilt as the devices: the files a commode, the web a terrestrial globe,
# the terminal a slate, the player a little theatre. LibreOffice's
# programs are one bound set, each with its colour of morocco and a
# label on the cover.

def shade(hexc, k):
    """lighter for k > 0, darker for k < 0"""
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    if k > 0:
        r, g, b = (int(v + (255 - v) * k) for v in (r, g, b))
    else:
        r, g, b = (int(v * (1 + k)) for v in (r, g, b))
    return "#%02X%02X%02X" % (r, g, b)


def local_grad(gid, c):
    return ('<defs>%s</defs>' % grad(gid, (shade(c, 0.28), c, shade(c, -0.35)), x2="1", y2="0.3"))


def m_quill(c):
    return ('<path d="M-8,10 C-4,0 1,-7 9,-11 C7,-4 2,3 -5,8 Z" fill="%s"/>' % c +
            '<path d="M-9,11 L7,-8" %s/>' % stroke("#FFFFFF", 0.9).replace('stroke-linecap="round"', 'opacity="0.7"'))


def m_easel(c):
    return ('<path d="M-6,10 L-2,-4 M6,10 L2,-4 M0,-4 V10" %s/>' % stroke(c, 2.0) +
            '<rect x="-9" y="-11" width="18" height="11" rx="1" fill="%s"/>' % c +
            '<path d="M-6,-3 L-2,-7 L1,-5 L5,-8" %s/>' % stroke("#FFFFFF", 1.4))


def m_compass(c):
    return ('<circle cx="0" cy="-9" r="2.4" fill="%s"/>' % c +
            '<path d="M0,-7 L-7,10 M0,-7 L7,10" %s/>' % stroke(c, 2.4) +
            '<path d="M-10,4 Q0,-2 10,4" %s stroke-dasharray="2 2"/>' % stroke(c, 1.4))


def m_drums(c):
    out = ""
    for y in (5, -1, -7):
        out += ('<path d="M-9,%s V%s A9,3 0 0 0 9,%s V%s" fill="%s" stroke="#FFFFFF" stroke-width="0.8"/>'
                % (y - 2, y + 3, y + 3, y - 2, c) +
                '<ellipse cx="0" cy="%s" rx="9" ry="3" fill="%s" stroke="#FFFFFF" stroke-width="0.8"/>' % (y - 2, c))
    return out


def m_root(c):
    return ('<path d="M-11,1 L-7,-1 L-3,9 L3,-10 H11" %s/>' % stroke(c, 2.4) +
            '<path d="M2,-3 L9,5 M9,-3 L2,5" %s/>' % stroke(c, 2.0))


def book(d, colour, mark_svg):
    gid = "cov" + colour[1:]
    return (local_grad(gid, colour) +
            '<rect x="10" y="7" width="46" height="52" rx="2.5" fill="%s"/>' % d["paper"][2] +
            '<path d="M53,10 V56" stroke="%s" stroke-width="0.8" stroke-dasharray="1 1.4"/>' % d["edge"] +
            '<rect x="7" y="5" width="44" height="52" rx="3" fill="url(#%s)" stroke="url(#gilt)" stroke-width="1.8"/>' % gid +
            '<rect x="7" y="5" width="7" height="52" rx="2.5" fill="#000000" opacity="0.18"/>' +
            '<path d="M14,10 H46 M14,52 H46" stroke="url(#gilt)" stroke-width="1.6"/>' +
            '<ellipse cx="30.5" cy="31" rx="13" ry="15" fill="url(#paper)" stroke="url(#gilt)" stroke-width="1.6"/>' +
            at(30.5, 31, 0.78, mark_svg))


def app_office(kind, mark):
    def draw(d):
        c = d["book"][kind]
        return book(d, c, mark(c))
    return draw


def app_startcenter(d):
    return ('<rect x="10" y="7" width="46" height="52" rx="2.5" fill="%s"/>' % d["paper"][2] +
            '<rect x="7" y="5" width="44" height="52" rx="3" fill="url(#back)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<rect x="7" y="5" width="7" height="52" rx="2.5" fill="#000000" opacity="0.18"/>'
            '<rect x="17" y="13" width="27" height="36" rx="2" fill="none" stroke="url(#gilt)" stroke-width="1.4"/>'
            + at(30.5, 31, 0.8, m_lys(d["edge_hi"] if d is DRESS["garde"] else C["bleu_roi"])))


def app_globe(d):
    lands = ('<path d="M17,19 C21,15 27,14 30,17 C28,20 31,23 27,25 C24,27 25,31 22,34 C20,31 19,29 16,28 '
             'C15,25 15,22 17,19 Z" fill="%s" opacity="0.92"/>'
             '<path d="M35,22 C39,20 44,21 47,25 C48,30 45,33 43,37 C41,42 37,43 36,39 C37,35 34,33 35,29 '
             'C33,27 33,24 35,22 Z" fill="%s" opacity="0.92"/>'
             '<path d="M37,13 C40,12 43,13 44,15 C42,16 39,16 37,13 Z" fill="%s" opacity="0.92"/>'
             % (d["hill"][0], d["hill"][0], d["hill"][0]))
    return ('<path d="M10,30 A22,6.5 0 0 1 54,30" fill="none" stroke="url(#gilt)" stroke-width="2.4"/>'
            '<circle cx="32" cy="28" r="18.5" fill="url(#sea)" stroke="%s" stroke-width="0.8"/>' % d["edge"] + lands +
            '<path d="M32,9.5 A18.5,18.5 0 0 1 32,46.5 M13.5,28 H50.5" fill="none" stroke="%s" stroke-width="0.7" opacity="0.5"/>'
            % d["edge_hi"] +
            '<path d="M18,18 A16,16 0 0 1 28,11.5" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" opacity="0.5"/>'
            '<path d="M10,30 A22,6.5 0 0 0 54,30" fill="none" stroke="url(#gilt)" stroke-width="2.8"/>'
            '<path d="M32,3 A25,25 0 0 1 32,53" fill="none" stroke="url(#gilt)" stroke-width="2.4"/>'
            '<path d="M32,46 V54" stroke="url(#gilt)" stroke-width="3.4"/>'
            '<ellipse cx="32" cy="57.5" rx="13" ry="3.4" fill="url(#gilt)"/>'
            '<circle cx="32" cy="3.5" r="2" fill="url(#gilt)"/>')


def app_commode(d):
    bail = lambda x, y: ('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="url(#gilt)" stroke-width="2.2" '
                         'stroke-linecap="round"/><circle cx="%s" cy="%s" r="1.3" fill="url(#gilt)"/>'
                         '<circle cx="%s" cy="%s" r="1.3" fill="url(#gilt)"/>'
                         % (x - 5, y, x, y + 4, x + 5, y, x - 5, y, x + 5, y))
    return ('<path d="M10,50 C9,54 11,57 7,60 M54,50 C55,54 53,57 57,60" fill="none" stroke="url(#gilt)" '
            'stroke-width="3" stroke-linecap="round"/>'
            '<path d="M8,20 H56 Q61,33 55,50 Q32,55 9,50 Q3,33 8,20 Z" fill="url(#case)" stroke="url(#gilt)" '
            'stroke-width="1.8" stroke-linejoin="round"/>'
            '<path d="M7.5,35 Q32,38.5 56.5,35" fill="none" stroke="url(#gilt)" stroke-width="1.4"/>'
            '<path d="M14,47 Q32,43 50,47" fill="none" stroke="%s" stroke-width="0.9" opacity="0.6"/>' % d["edge"] +
            bail(20, 26) + bail(44, 26) + bail(20, 41) + bail(44, 41) +
            at(32, 27.5, 0.32, m_lys(d["edge"])) +
            '<rect x="4" y="14" width="56" height="7" rx="2.5" fill="url(#back)" stroke="url(#gilt)" stroke-width="1.4"/>')


def app_slate(d):
    return ('<rect x="5" y="9" width="54" height="46" rx="5" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<rect x="10" y="14" width="44" height="36" rx="2" fill="%s"/>' % d["ink"] +
            '<rect x="10" y="14" width="44" height="36" rx="2" fill="none" stroke="url(#gilt)" stroke-width="1"/>'
            '<path d="M17,24 L25,31 L17,38" fill="none" stroke="%s" stroke-width="3.4" stroke-linecap="round" '
            'stroke-linejoin="round"/>' % d["edge_hi"] +
            '<path d="M29,39 H42" stroke="%s" stroke-width="3.4" stroke-linecap="round"/>' % d["edge_hi"] +
            at(47.5, 44, 0.22, m_lys(d["edge"])) +
            '<path d="M24,9 Q32,3 40,9" fill="url(#gilt)"/><circle cx="32" cy="5.2" r="2.2" fill="url(#gilt)"/>')


def app_theatre(d):
    return ('<path d="M5,59 V19 Q5,8 16,8 H48 Q59,8 59,19 V59 Z" fill="url(#case)" stroke="url(#gilt)" '
            'stroke-width="1.8" stroke-linejoin="round"/>'
            '<path d="M11,56 V21 Q11,14 18,14 H46 Q53,14 53,21 V56 Z" fill="%s"/>' % d["ink"] +
            '<path d="M11,18 Q20,17 26,18 Q19,34 24,56 H11 Z" fill="url(#drape)"/>'
            '<path d="M53,18 Q44,17 38,18 Q45,34 40,56 H53 Z" fill="url(#drape)"/>'
            '<path d="M11,15 H53 V18 Q48,24 42.5,18 Q37,24 32,18 Q27,24 21.5,18 Q16,24 11,18 Z" fill="url(#drape)" '
            'stroke="url(#gilt)" stroke-width="0.9"/>'
            '<path d="M27.5,29 L41,37 L27.5,45 Z" fill="url(#gilt)"/>'
            '<path d="M11,52.5 H53" stroke="url(#gilt)" stroke-width="1.6"/>'
            '<path d="M24,8 Q32,1.5 40,8" fill="url(#gilt)"/><circle cx="32" cy="4" r="2.2" fill="url(#gilt)"/>')


def app_coffer(d):
    return ('<path d="M7,27 V21 Q7,10 32,10 Q57,10 57,21 V27 Z" fill="url(#case)" stroke="url(#gilt)" '
            'stroke-width="1.8" stroke-linejoin="round"/>'
            '<rect x="7" y="27" width="50" height="29" rx="2" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<path d="M17,11.5 V56 M47,11.5 V56" stroke="url(#gilt)" stroke-width="4"/>'
            '<rect x="5" y="24.5" width="54" height="5" rx="1.5" fill="url(#gilt)"/>'
            '<rect x="26" y="29" width="12" height="14" rx="2.5" fill="url(#gilt)"/>'
            '<circle cx="32" cy="34" r="2" fill="%s"/><path d="M31,35 L30,39.5 H34 L33,35 Z" fill="%s"/>' % (d["ink"], d["ink"]) +
            '<rect x="9" y="56" width="6" height="3" rx="1" fill="url(#gilt)"/>'
            '<rect x="49" y="56" width="6" height="3" rx="1" fill="url(#gilt)"/>')


def app_pascaline(d):
    def dial(x):
        spokes = "".join('<path d="M%.2f,%.2f L%.2f,%.2f" stroke="%s" stroke-width="0.9"/>'
                         % (x + 2.2 * math.cos(a), 41 + 2.2 * math.sin(a), x + 5.2 * math.cos(a), 41 + 5.2 * math.sin(a), d["ink"])
                         for a in [i * math.pi / 5 for i in range(10)])
        return ('<circle cx="%s" cy="41" r="6" fill="url(#gilt)"/>' % x + spokes +
                '<circle cx="%s" cy="41" r="1.6" fill="%s"/>' % (x, d["ink"]))
    return ('<path d="M5,24 L10,16 H54 L59,24 Z" fill="url(#gilt)"/>'
            '<rect x="5" y="23" width="54" height="29" rx="2.5" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.8"/>'
            '<rect x="9" y="26.5" width="46" height="7" rx="1.2" fill="%s"/>' % d["ink"] +
            "".join('<rect x="%s" y="27.8" width="5" height="4.4" rx="0.6" fill="%s"/>' % (x, d["paper"][0])
                    for x in (12.5, 24.5, 36.5, 48.5)) +
            dial(15) + dial(27) + dial(39) + dial(51) +
            '<rect x="8" y="52" width="6" height="4" rx="1" fill="url(#gilt)"/>'
            '<rect x="50" y="52" width="6" height="4" rx="1" fill="url(#gilt)"/>')


def app_scroll(d):
    lines = '<path d="M19,22 H45 M19,28 H45 M19,34 H41 M19,40 H44 M19,46 H33" stroke="%s" stroke-width="2" ' \
            'stroke-linecap="round" opacity="0.85"/>' % d["sheet_mark"]
    roll = lambda y: ('<rect x="9" y="%s" width="46" height="8" rx="4" fill="url(#paper)" stroke="url(#gilt)" '
                      'stroke-width="1.4"/><rect x="5" y="%s" width="5" height="6" rx="1.5" fill="url(#gilt)"/>'
                      '<rect x="54" y="%s" width="5" height="6" rx="1.5" fill="url(#gilt)"/>' % (y, y + 1, y + 1))
    return ('<rect x="13" y="11" width="38" height="43" fill="url(#paper)" stroke="url(#gilt)" stroke-width="1.2"/>'
            + lines + roll(6) + roll(51))


def app_oval(d):
    clip = '<defs><clipPath id="ov"><ellipse cx="32" cy="32" rx="18" ry="21"/></clipPath></defs>'
    scene = ('<g clip-path="url(#ov)"><rect x="10" y="8" width="44" height="48" fill="url(#sky)"/>'
             '<circle cx="39" cy="22" r="4.5" fill="%s"/>' % d["edge_hi"] +
             '<path d="M10,44 Q20,33 30,40 Q40,30 54,40 V56 H10 Z" fill="url(#hill)"/>'
             '<path d="M10,50 Q26,43 54,49 V56 H10 Z" fill="%s" opacity="0.8"/></g>' % d["hill"][2])
    return (clip +
            '<ellipse cx="32" cy="32" rx="24" ry="27" fill="url(#gilt)"/>'
            '<ellipse cx="32" cy="32" rx="21" ry="24" fill="none" stroke="%s" stroke-width="0.8" opacity="0.7"/>' % d["edge"] +
            scene +
            '<ellipse cx="32" cy="32" rx="18" ry="21" fill="none" stroke="%s" stroke-width="1" opacity="0.6"/>' % d["edge"] +
            '<path d="M25,6 Q32,-1 39,6 Q32,3 25,6 Z" fill="url(#gilt)"/>'
            '<path d="M26,58 Q32,64 38,58 Q32,61 26,58 Z" fill="url(#gilt)"/>')


def app_open_book(d):
    lines = "".join('<path d="M%s,%s Q%s,%s %s,%s" fill="none" stroke="%s" stroke-width="1.5" '
                    'stroke-linecap="round" opacity="0.7"/>'
                    % (x0, y, (x0 + x1) / 2, y - 1.5, x1, y, d["sheet_mark"])
                    for (x0, x1) in ((11, 27), (37, 53)) for y in (23, 29, 35, 41))
    return ('<path d="M3,17 V55 Q18,51 32,57 Q46,51 61,55 V17 Z" fill="url(#back)" stroke="url(#gilt)" '
            'stroke-width="1.4" stroke-linejoin="round"/>'
            '<path d="M32,16 C25,11 15,10 7,13 V51 C15,48 25,49 32,53 Z" fill="url(#paper)" stroke="url(#gilt)" '
            'stroke-width="1.4" stroke-linejoin="round"/>'
            '<path d="M32,16 C39,11 49,10 57,13 V51 C49,48 39,49 32,53 Z" fill="url(#paper)" stroke="url(#gilt)" '
            'stroke-width="1.4" stroke-linejoin="round"/>' + lines +
            '<path d="M41,50 V61 L43.5,58.5 L46,61 V49.5" fill="url(#drape)"/>')


def app_pie(d):
    cx, cy, r = 32, 32, 25
    def wedge(a0, a1, fill, pull=0):
        m = math.radians((a0 + a1) / 2)
        ox, oy = pull * math.cos(m), pull * math.sin(m)
        p0 = (cx + ox + r * math.cos(math.radians(a0)), cy + oy + r * math.sin(math.radians(a0)))
        p1 = (cx + ox + r * math.cos(math.radians(a1)), cy + oy + r * math.sin(math.radians(a1)))
        big = 1 if a1 - a0 > 180 else 0
        return ('<path d="M%.2f,%.2f L%.2f,%.2f A%s,%s 0 %d 1 %.2f,%.2f Z" fill="%s" stroke="url(#gilt)" '
                'stroke-width="1.8" stroke-linejoin="round"/>' % (cx + ox, cy + oy, p0[0], p0[1], r, r, big, p1[0], p1[1], fill))
    return (wedge(-90, 120, "url(#case)") + wedge(120, 215, "url(#back)") + wedge(215, 270, "url(#sea)", pull=4.5) +
            '<circle cx="32" cy="32" r="5" fill="url(#gilt)"/><circle cx="32" cy="32" r="2" fill="%s"/>' % d["ink"])


def app_gauge(d):
    ticks = ""
    for i in range(11):
        a = math.radians(150 + i * 24)
        r0 = 15.5 if i % 5 else 13.5
        ticks += ('<path d="M%.2f,%.2f L%.2f,%.2f" stroke="%s" stroke-width="%s" stroke-linecap="round"/>'
                  % (32 + r0 * math.cos(a), 34 + r0 * math.sin(a), 32 + 18.5 * math.cos(a), 34 + 18.5 * math.sin(a),
                     d["sheet_mark"], 2.2 if i % 5 == 0 else 1.4))
    red0, red1 = math.radians(342), math.radians(390)
    arc = ('<path d="M%.2f,%.2f A18.5,18.5 0 0 1 %.2f,%.2f" fill="none" stroke="url(#drape)" stroke-width="3.2"/>'
           % (32 + 18.5 * math.cos(red0), 34 + 18.5 * math.sin(red0), 32 + 18.5 * math.cos(red1), 34 + 18.5 * math.sin(red1)))
    na = math.radians(300)
    return ('<circle cx="32" cy="34" r="26" fill="url(#gilt)"/>'
            '<circle cx="32" cy="34" r="22" fill="url(#paper)" stroke="%s" stroke-width="0.8"/>' % d["edge"] + arc + ticks +
            '<path d="M32,34 L%.2f,%.2f" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>'
            % (32 + 17 * math.cos(na), 34 + 17 * math.sin(na), d["ink"]) +
            '<circle cx="32" cy="34" r="3.4" fill="url(#gilt)"/>'
            '<rect x="26" y="45" width="12" height="4" rx="1" fill="%s" opacity="0.8"/>' % d["sheet_mark"] +
            '<rect x="28" y="4" width="8" height="6" rx="2" fill="url(#gilt)"/>')


def app_rune(d):
    return ('<circle cx="32" cy="32" r="27" fill="url(#gilt)"/>'
            '<circle cx="32" cy="32" r="23" fill="url(#sea)"/>'
            '<circle cx="32" cy="32" r="20" fill="none" stroke="%s" stroke-width="0.8" opacity="0.6"/>' % d["edge_hi"] +
            '<path d="M23,23 L41,40 L32,48.5 V15.5 L41,24 L23,41" fill="none" stroke="%s" stroke-width="3.6" '
            'stroke-linecap="round" stroke-linejoin="round"/>' % d["paper"][0])


def app_telegraph(d):
    return ('<path d="M4,60 Q32,50 60,60 Z" fill="url(#hill)"/>'
            '<rect x="22" y="40" width="20" height="16" fill="url(#case)" stroke="url(#gilt)" stroke-width="1.6"/>'
            '<path d="M19,41 L32,32 L45,41 Z" fill="url(#back)" stroke="url(#gilt)" stroke-width="1.4" stroke-linejoin="round"/>'
            '<rect x="29" y="46" width="6" height="10" rx="3" fill="%s"/>' % d["ink"] +
            '<path d="M32,33 V10" stroke="url(#gilt)" stroke-width="3"/>'
            '<path d="M16,22 L48,14" stroke="%s" stroke-width="4.4" stroke-linecap="round"/>' % d["ink"] +
            '<path d="M16,22 L12,31 M48,14 L52,5" stroke="%s" stroke-width="3.2" stroke-linecap="round"/>' % d["ink"] +
            '<circle cx="32" cy="18" r="2.6" fill="url(#gilt)"/><circle cx="32" cy="9" r="2" fill="url(#gilt)"/>')


def app_fan(d):
    """Vesktop: a painted fan, the period's instrument of conversation."""
    px, py, R, r = 32, 50, 34, 7
    n = 10
    a0, a1 = 205, 335
    pt = lambda rad, a: (px + rad * math.cos(math.radians(a)), py + rad * math.sin(math.radians(a)))
    leaf = ""
    for i in range(n):
        u, v = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        (x0, y0), (x1, y1) = pt(R, u), pt(R, v)
        (x2, y2), (x3, y3) = pt(r + 8, v), pt(r + 8, u)
        fill = "url(#drape)" if i % 2 else "url(#paper)"
        leaf += ('<path d="M%.2f,%.2f A%s,%s 0 0 1 %.2f,%.2f L%.2f,%.2f A%s,%s 0 0 0 %.2f,%.2f Z" fill="%s" '
                 'stroke="%s" stroke-width="0.5"/>' % (x0, y0, R, R, x1, y1, x2, y2, r + 8, r + 8, x3, y3, fill, d["edge"]))
    (bx0, by0), (bx1, by1) = pt(R, a0), pt(R, a1)
    rim = ('<path d="M%.2f,%.2f A%s,%s 0 0 1 %.2f,%.2f" fill="none" stroke="url(#gilt)" stroke-width="2.4"/>'
           % (bx0, by0, R, R, bx1, by1))
    (ix0, iy0), (ix1, iy1) = pt(r + 8, a0), pt(r + 8, a1)
    inner = ('<path d="M%.2f,%.2f A%s,%s 0 0 1 %.2f,%.2f" fill="none" stroke="url(#gilt)" stroke-width="1.4"/>'
             % (ix0, iy0, r + 8, r + 8, ix1, iy1))
    sticks = ""
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        (x, y) = pt(r + 8, a)
        sticks += ('<path d="M%.2f,%.2f L%.2f,%.2f" stroke="%s" stroke-width="1.6" stroke-linecap="round"/>'
                   % (px, py, x, y, d["edge"]))
    guards = "".join('<path d="M%.2f,%.2f L%.2f,%.2f" stroke="url(#giltl)" stroke-width="3.2" stroke-linecap="round"/>'
                     % ((px, py) + pt(R + 1, a)) for a in (a0, a1))
    return (leaf + sticks + inner + rim + guards +
            at(32, 24.5, 0.42, m_lys(d["edge"] if d is DRESS["cour"] else d["edge_hi"])) +
            '<circle cx="32" cy="50" r="3.6" fill="url(#gilt)"/><circle cx="32" cy="50" r="1.4" fill="%s"/>' % d["ink"] +
            '<path d="M32,53.5 Q29,58 33,61" fill="none" stroke="url(#drape)" stroke-width="1.6" stroke-linecap="round"/>')


def app_cartouche(d):
    return ('<path d="M32,4 C38,9 46,6 50,10 C54,14 51,20 56,26 C60,31 56,38 56,42 C56,50 48,52 44,56 '
            'C40,60 35,57 32,61 C29,57 24,60 20,56 C16,52 8,50 8,42 C8,38 4,31 8,26 C13,20 10,14 14,10 '
            'C18,6 26,9 32,4 Z" fill="url(#case)" stroke="url(#gilt)" stroke-width="2" stroke-linejoin="round"/>'
            + at(32, 32, 1.05, m_lys(d["mark"] if d is DRESS["cour"] else d["edge_hi"])))


APPS = {
    "firefox": app_globe, "org.xfce.thunar": app_commode, "foot": app_slate, "mpv": app_theatre,
    "libreoffice-startcenter": app_startcenter,
    "libreoffice-writer": app_office("writer", m_quill), "libreoffice-calc": app_office("calc", m_grid),
    "libreoffice-impress": app_office("impress", m_easel), "libreoffice-draw": app_office("draw", m_compass),
    "libreoffice-base": app_office("base", m_drums), "libreoffice-math": app_office("math", m_root),
    "xarchiver": app_coffer, "galculator": app_pascaline, "org.gnome.TextEditor": app_scroll,
    "org.gnome.Loupe": app_oval, "org.gnome.Papers": app_open_book, "gparted": app_pie, "htop": app_gauge,
    "blueman": app_rune, "vesktop": app_fan, "preferences-system-network": app_telegraph, "application-default-icon": app_cartouche,
}
APP_ALIASES = {   # what desktop entries (ours and others') ask for
    "firefox": ["org.mozilla.firefox", "firefox-esr", "web-browser", "internet-web-browser", "browser"],
    "org.xfce.thunar": ["thunar", "Thunar", "system-file-manager", "file-manager", "org.gnome.Nautilus", "nautilus"],
    "foot": ["footclient", "foot-server", "org.codeberg.dnkl.foot", "utilities-terminal", "terminal",
             "org.gnome.Terminal", "Alacritty", "kitty"],
    "mpv": ["io.mpv.Mpv", "multimedia-video-player", "video-player", "multimedia-player"],
    "libreoffice-startcenter": ["libreoffice-main", "libreoffice", "office"],
    "libreoffice-writer": ["accessories-text-editor-office", "x-office-writer"],
    "xarchiver": ["org.xfce.xarchiver", "file-roller", "org.gnome.FileRoller", "ark", "archive-manager",
                  "utilities-file-archiver"],
    "galculator": ["accessories-calculator", "org.gnome.Calculator", "calculator"],
    "org.gnome.TextEditor": ["accessories-text-editor", "text-editor", "gedit", "org.gnome.gedit", "mousepad"],
    "org.gnome.Loupe": ["image-viewer", "eog", "org.gnome.eog", "multimedia-photo-viewer"],
    "org.gnome.Papers": ["org.gnome.Evince", "evince", "document-viewer", "atril"],
    "gparted": ["partitionmanager", "org.gnome.DiskUtility", "gnome-disks", "drive-partition-tool"],
    "htop": ["utilities-system-monitor", "system-monitor", "btop", "org.gnome.SystemMonitor"],
    "blueman": ["blueman-device", "blueman-manager", "bluetooth", "preferences-system-bluetooth"],
    "preferences-system-network": ["nm-connection-editor", "network-manager", "preferences-system-network-connections",
                                   "network-wired"],
    "vesktop": ["dev.vencord.Vesktop", "discord", "com.discordapp.Discord", "discord-canary", "webcord",
                "legcord", "armcord", "internet-chat"],
    "application-default-icon": ["application-x-executable-fleuret", "exec", "applications-other"],
}


# ---------------------------------------------------------------- the set

FOLDERS = {   # icon name: mark
    "folder": m_lys, "folder-documents": m_docs, "folder-download": m_download, "folder-music": m_music,
    "folder-pictures": m_picture, "folder-videos": m_video, "folder-templates": m_templates,
    "folder-publicshare": m_public, "user-desktop": m_desktop, "user-home": m_home, "folder-remote": m_globe,
}
FOLDER_ALIASES = {
    "folder": ["inode-directory", "folder-blue", "folder-visiting", "folder-drag-accept", "folder-open",
               "default-folder", "gtk-directory"],
    "folder-download": ["folder-downloads", "folder-blue-download"],
    "folder-documents": ["folder-blue-documents", "folder-text"],
    "folder-pictures": ["folder-images", "folder-photos", "folder-blue-pictures"],
    "folder-music": ["folder-sound", "folder-blue-music"],
    "folder-videos": ["folder-video", "folder-blue-videos"],
    "folder-templates": ["folder-blue-templates"],
    "folder-publicshare": ["folder-public", "folder-blue-public"],
    "user-desktop": ["folder-desktop", "desktop", "folder-blue-desktop"],
    "user-home": ["folder-home", "go-home", "user-home-symbolic-fleuret"],
    "folder-remote": ["network-workgroup", "folder-network", "network-server"],
}
DEVICES = {
    "drive-harddisk": drive, "drive-removable-media-usb": usb, "media-flash": sdcard, "media-optical": disc,
    "computer-laptop": laptop, "video-display": monitor, "phone": phone, "camera-photo": camera,
    "printer": printer, "input-keyboard": keyboard, "input-mouse": mouse, "audio-headphones": headphones,
    "audio-speakers": speaker,
}
DEVICE_ALIASES = {
    "drive-harddisk": ["drive-harddisk-solidstate", "drive-harddisk-system", "drive-harddisk-usb",
                       "drive-multidisk", "harddrive", "gnome-dev-harddisk"],
    "drive-removable-media-usb": ["drive-removable-media", "media-removable", "drive-removable-media-usb-pendrive",
                                  "media-removable-usb"],
    "media-flash": ["media-flash-sd-mmc", "media-flash-memory-stick", "drive-removable-media-flash"],
    "media-optical": ["drive-optical", "media-optical-cd", "media-optical-dvd", "media-optical-bd",
                      "application-x-cd-image", "media-optical-audio"],
    "computer-laptop": ["computer", "laptop", "system"],
    "video-display": ["display", "monitor"],
    "phone": ["phone-android", "smartphone", "multimedia-player"],
    "camera-photo": ["camera", "camera-web", "camera-video"],
    "printer": ["printer-network", "printer-local"],
    "audio-speakers": ["audio-card", "speaker"],
}
FILES = {   # icon name: (mark, tint key or None for the dress's mark colour)
    "text-x-generic": (m_lines, None), "application-pdf": ("seal", "pdf"), "image-x-generic": (m_picture, "image"),
    "audio-x-generic": (m_music, "audio"), "video-x-generic": (m_video, "video"),
    "package-x-generic": (m_box, "archive"), "x-office-document": ("initial", None),
    "x-office-spreadsheet": (m_grid, "sheet"), "x-office-presentation": (m_bars, "slides"),
    "text-x-script": (m_code, "code"), "text-html": (m_globe, None),
    "application-x-executable": (m_gear, "exec"), "font-x-generic": ("font", "font"),
    "unknown": ("unknown", "unknown"),
}
FILE_ALIASES = {
    "text-x-generic": ["text-plain", "text-x-readme", "text-markdown", "text-x-log", "application-x-zerosize"],
    "application-pdf": ["application-x-pdf", "x-office-document-pdf"],
    "image-x-generic": ["image-png", "image-jpeg", "image-webp", "image-gif", "image-svg+xml", "image-bmp",
                        "image-tiff", "image-x-xcf"],
    "audio-x-generic": ["audio-flac", "audio-mpeg", "audio-ogg", "audio-x-wav", "audio-x-vorbis+ogg", "audio-aac",
                        "audio-mp4", "audio-x-opus+ogg"],
    "video-x-generic": ["video-mp4", "video-x-matroska", "video-webm", "video-quicktime", "video-x-msvideo",
                        "video-mpeg", "video-ogg"],
    "package-x-generic": ["application-zip", "application-x-tar", "application-x-compressed-tar",
                          "application-x-xz-compressed-tar", "application-x-zstd-compressed-tar",
                          "application-x-7z-compressed", "application-vnd.rar", "application-x-rar",
                          "application-x-archive", "application-gzip", "application-x-bzip"],
    "x-office-document": ["application-vnd.oasis.opendocument.text", "application-msword",
                          "application-vnd.openxmlformats-officedocument.wordprocessingml.document",
                          "application-rtf", "text-rtf"],
    "x-office-spreadsheet": ["application-vnd.oasis.opendocument.spreadsheet", "application-vnd.ms-excel",
                             "application-vnd.openxmlformats-officedocument.spreadsheetml.sheet", "text-csv"],
    "x-office-presentation": ["application-vnd.oasis.opendocument.presentation", "application-vnd.ms-powerpoint",
                              "application-vnd.openxmlformats-officedocument.presentationml.presentation"],
    "text-x-script": ["application-x-shellscript", "text-x-python", "text-x-csrc", "text-x-chdr", "text-x-c++src",
                      "application-javascript", "application-json", "text-x-makefile", "text-x-qml",
                      "application-xml", "text-x-patch", "application-toml", "text-x-rust", "text-x-go"],
    "text-html": ["application-xhtml+xml", "text-html-generic"],
    "application-x-executable": ["application-x-sharedlib", "application-x-object", "application-x-pie-executable",
                                 "application-x-appimage"],
    "font-x-generic": ["font-ttf", "font-otf", "application-x-font-ttf", "application-x-font-otf", "font-woff2"],
    "unknown": ["application-octet-stream", "application-x-generic"],
}


def file_icon(d, name):
    mark, tint = FILES[name]
    # on paper the mark is ink-dark in both dresses: gold on lace would not show
    c = d["tint"].get(tint, d["sheet_mark"]) if tint else d["sheet_mark"]
    if mark == "seal":
        m = m_seal(c, d)
    elif mark == "initial":
        m = m_initial(c, d)
    elif mark == "font":
        m = m_text(c, "Aa", 15, 5.2)
    elif mark == "unknown":
        m = m_text(c, "?", 30, 10)
    else:
        m = mark(c)
    return sheet(d, m)


def build():
    shutil.rmtree(OUT, ignore_errors=True)
    for key, d in DRESS.items():
        root = os.path.join(OUT, d["name"])
        dirs = {"places": {}, "devices": {}, "mimetypes": {}, "apps": {}}
        for n, fn in APPS.items():
            dirs["apps"][n] = fn(d)
        for n, mk in FOLDERS.items():
            dirs["places"][n] = folder(d, mk)
        dirs["places"]["user-trash"] = urn(d)
        dirs["places"]["user-trash-full"] = urn(d, full=True)
        for n, fn in DEVICES.items():
            dirs["devices"][n] = fn(d)
        for n in FILES:
            dirs["mimetypes"][n] = file_icon(d, n)
        aliases = {"places": FOLDER_ALIASES, "devices": DEVICE_ALIASES, "mimetypes": FILE_ALIASES, "apps": APP_ALIASES}
        aliases["places"] = dict(aliases["places"], **{"user-trash": ["trashcan_empty", "emptytrash"],
                                                       "user-trash-full": ["trashcan_full"]})
        for ctx, icons in dirs.items():
            base = os.path.join(root, "scalable", ctx)
            os.makedirs(base)
            for n, body in icons.items():
                with open(os.path.join(base, n + ".svg"), "w") as f:
                    f.write(svg(d, body))
            for target, names in aliases[ctx].items():
                for a in names:
                    if not os.path.exists(os.path.join(base, a + ".svg")):
                        os.symlink(target + ".svg", os.path.join(base, a + ".svg"))
            # inode-directory is a mime type, and lives there too
            if ctx == "mimetypes":
                os.symlink("../places/folder.svg", os.path.join(base, "inode-directory.svg"))
        with open(os.path.join(root, "index.theme"), "w") as f:
            f.write("[Icon Theme]\nName=%s\nComment=%s\nInherits=Fleuret,hicolor\nExample=folder\n"
                    "Directories=scalable/apps,scalable/places,scalable/devices,scalable/mimetypes,symbolic/actions\n\n" % (d["name"], d["comment"]))
            for ctx, label in (("apps", "Applications"), ("places", "Places"), ("devices", "Devices"), ("mimetypes", "MimeTypes")):
                f.write("[scalable/%s]\nContext=%s\nSize=64\nMinSize=16\nMaxSize=512\nType=Scalable\n\n" % (ctx, label))
            f.write("[symbolic/actions]\nContext=Actions\nSize=16\nMinSize=8\nMaxSize=512\nType=Scalable\n\n")
        n = sum(len(v) for v in dirs.values())
        print("wrote %s: %d drawings" % (d["name"], n))


if __name__ == "__main__":
    build()
    import glyphs          # the toolbar glyphs, in the same themes
    glyphs.main()
