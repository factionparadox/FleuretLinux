#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Build the Fleuret GTK themes, Fleuret-Cour (light) and Fleuret-Garde (dark).

GTK's own default theme is extracted from the installed libgtk on the
machine that builds the package, every colour in it is carried through
Fleuret's palette by role (neutrals onto a paper-to-ink ramp, the blue
accent onto bleu roi or regimental red, and so on), and the ornament
layer in ornament-gtk3.css / ornament-gtk4.css goes on top. Because the
base comes from the GTK that is actually installed, the theme always
matches its widgets and never goes stale.

    python3 theme/build-theme.py --out /usr/share/themes
    python3 theme/build-theme.py --out build/themes --gtk4 /usr/lib/libgtk-4.so.1
"""

import argparse
import colorsys
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ART = os.path.join(REPO, "art")

with open(os.path.join(ART, "palette.json")) as f:
    PAL = json.load(f)
C, G = PAL["cour"], PAL["garde"]


# --------------------------------------------------------------------------
# colour maths
# --------------------------------------------------------------------------

def hex2rgb(h):
    h = h.lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
    return r, g, b, a


def rgb2hex(r, g, b):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v * 255))) for v in (r, g, b))


def luma(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ramp(stops, x):
    """Interpolate a colour from [(position, '#hex'), ...] sorted by position."""
    if x <= stops[0][0]:
        return hex2rgb(stops[0][1])[:3]
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if x <= p1:
            t = (x - p0) / (p1 - p0) if p1 > p0 else 0
            a, b = hex2rgb(c0), hex2rgb(c1)
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
    return hex2rgb(stops[-1][1])[:3]


SCHEMES = {
    "cour": {
        "dark": False,
        "neutral": [(0.0, "#140F0A"), (0.12, "#2B2118"), (0.25, "#3D3125"), (0.4, "#5E4C38"),
                    (0.55, "#857055"), (0.7, "#B49E76"), (0.8, "#D2C09A"), (0.88, "#E2D4B3"),
                    (0.93, "#ECE2C8"), (0.96, "#F1E8D2"), (0.985, "#F4ECD8"), (1.0, "#FCF8EE")],
        "accent": [(0.0, "#0B1630"), (0.35, "#17306A"), (0.5, C["bleu_roi"]), (0.62, C["bleu_france"]),
                   (0.8, "#8DA6D6"), (0.92, C["bleu_pale"]), (1.0, "#EEF2FA")],
        "danger": [(0.0, "#3A120B"), (0.45, "#8E3522"), (0.55, C["sanguine"]), (0.8, "#E3A08E"), (1.0, "#FBEAE4")],
        "warning": [(0.0, "#2E2208"), (0.45, C["or_sombre"]), (0.6, C["or_vieux"]), (0.8, C["or_clair"]), (1.0, "#FBF3DC")],
        "success": [(0.0, "#152012"), (0.45, "#4F6B45"), (0.6, "#6F8E66"), (0.85, C["celadon"]), (1.0, "#EEF4EC")],
    },
    "garde": {
        "dark": True,
        "neutral": [(0.0, "#05080F"), (0.08, "#0B1124"), (0.12, "#0F1830"), (0.15, G["habit_profond"]),
                    (0.19, "#16234A"), (0.24, G["habit"]), (0.32, "#273A70"), (0.45, "#46598F"),
                    (0.6, "#8B92AE"), (0.78, "#CBC8CE"), (0.9, "#E6E1D6"), (1.0, G["dentelle"])],
        "accent": [(0.0, "#24060A"), (0.3, "#5E1219"), (0.45, G["parement"]), (0.55, "#B8333E"),
                   (0.68, G["or_clair"]), (0.85, "#F1E2B4"), (1.0, "#FFF8E6")],
        "danger": [(0.0, "#2A0612"), (0.45, G["amarante"]), (0.6, "#B8487A"), (0.85, "#E7A9C3"), (1.0, "#FBEAF1")],
        "warning": [(0.0, "#2E2208"), (0.45, G["or_sombre"]), (0.6, G["or_vieux"]), (0.8, G["or_clair"]), (1.0, "#FBF3DC")],
        "success": [(0.0, "#0F1A12"), (0.45, "#3E5E46"), (0.6, "#5F8A6A"), (0.85, "#A9C7AE"), (1.0, "#EEF4EC")],
    },
}


def classify(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if s < 0.2 or l > 0.97 or l < 0.04:
        return "neutral"
    deg = h * 360
    if 185 <= deg <= 300:
        return "accent"
    if deg >= 330 or deg < 18:
        return "danger"
    if 18 <= deg < 70:
        return "warning"
    return "success"


def remap_rgb(r, g, b, scheme):
    sc = SCHEMES[scheme]
    kind = classify(r, g, b)
    if kind == "neutral":
        return ramp(sc["neutral"], luma(r, g, b))
    # chromatic: keep the relative lightness, take our hue family
    _, l, _ = colorsys.rgb_to_hls(r, g, b)
    return ramp(sc[kind], l)


COLOUR_RE = re.compile(
    r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b|"
    r"rgba?\(\s*[0-9.]+%?\s*,\s*[0-9.]+%?\s*,\s*[0-9.]+%?\s*(?:,\s*[0-9.]+\s*)?\)|"
    r"\b(?:white|black)\b")


def remap_css(css, scheme):
    def sub(m):
        tok = m.group(0)
        if tok == "white":
            r, g, b, a = 1, 1, 1, 1
        elif tok == "black":
            r, g, b, a = 0, 0, 0, 1
        elif tok.startswith("#"):
            r, g, b, a = hex2rgb(tok)
        else:
            nums = re.findall(r"[0-9.]+%?", tok)
            vals = []
            for n in nums[:3]:
                vals.append(float(n[:-1]) / 100 if n.endswith("%") else float(n) / 255)
            r, g, b = vals
            a = float(nums[3]) if len(nums) > 3 else 1.0
        nr, ng, nb = remap_rgb(r, g, b, scheme)
        if a >= 0.999:
            return rgb2hex(nr, ng, nb)
        return "rgba(%d, %d, %d, %.3g)" % (round(nr * 255), round(ng * 255), round(nb * 255), a)

    # leave selectors alone (a few contain words like 'white'); only touch
    # declaration blocks
    out = []
    pos = 0
    for m in re.finditer(r"\{[^{}]*\}", css):
        out.append(css[pos:m.start()])
        out.append(COLOUR_RE.sub(sub, m.group(0)))
        pos = m.end()
    out.append(css[pos:])
    text = "".join(out)
    # @define-color lines live outside blocks
    text = re.sub(r"(@define-color\s+\S+\s+)([^;]+);",
                  lambda m: m.group(1) + COLOUR_RE.sub(sub, m.group(2)) + ";", text)
    return text


# --------------------------------------------------------------------------
# extracting GTK's default theme
# --------------------------------------------------------------------------

def find_lib(name):
    for d in ("/usr/lib", "/usr/lib64", "/usr/lib/x86_64-linux-gnu", "/usr/local/lib"):
        hits = sorted(glob.glob(os.path.join(d, name + "*")))
        hits = [h for h in hits if not h.endswith(".a")]
        if hits:
            return hits[0]
    return None


def gres(lib, path):
    return subprocess.run(["gresource", "extract", lib, path], check=True,
                          capture_output=True).stdout


def gres_list(lib, prefix):
    r = subprocess.run(["gresource", "list", lib], check=True, capture_output=True, text=True)
    return [x for x in r.stdout.split() if x.startswith(prefix)]


def gtk4_base(lib, dark):
    names = gres_list(lib, "/org/gtk/libgtk/theme/")
    for cand in (("/org/gtk/libgtk/theme/Default/Default-dark.css",) if dark else
                 ("/org/gtk/libgtk/theme/Default/Default-light.css",
                  "/org/gtk/libgtk/theme/Default/gtk.css")) + \
            (("/org/gtk/libgtk/theme/Adwaita/gtk-contained-dark.css",) if dark else
             ("/org/gtk/libgtk/theme/Adwaita/gtk-contained.css",)):
        if cand in names:
            return gres(lib, cand).decode(), os.path.dirname(cand)
    sys.exit("build-theme: no default theme found in %s" % lib)


def gtk3_base(lib, dark):
    p = "/org/gtk/libgtk/theme/Adwaita/gtk-contained%s.css" % ("-dark" if dark else "")
    return gres(lib, p).decode(), "/org/gtk/libgtk/theme/Adwaita"


def copy_assets(lib, resdir, dest, scheme):
    """GTK3's Adwaita refers to url('assets/...'): bring those along,
    recoloured where they are SVG."""
    names = [n for n in gres_list(lib, resdir + "/assets/")]
    if not names:
        return
    os.makedirs(dest, exist_ok=True)
    for n in names:
        data = gres(lib, n)
        target = os.path.join(dest, os.path.basename(n))
        if n.endswith(".svg"):
            data = remap_css("{" + data.decode() + "}", scheme)[1:-1].encode()
        with open(target, "wb") as f:
            f.write(data)


# --------------------------------------------------------------------------
# assets of our own
# --------------------------------------------------------------------------

def write_assets(dest, scheme):
    os.makedirs(dest, exist_ok=True)
    png = os.path.join(ART, "png")
    want = {
        "cour": ["tile-brocart-papier.png", "tile-brocart-cour.png", "tile-marqueterie.png",
                 "corner-gilt.png", "corner-gilt@2x.png", "lys-gilt.png", "lys-gilt@2x.png"],
        "garde": ["tile-brocart-garde.png", "tile-seme-garde.png", "tile-marqueterie.png",
                  "corner-gilt.png", "corner-gilt@2x.png", "lys-gilt.png", "lys-gilt@2x.png",
                  "trophee.png"],
    }[scheme]
    for n in want:
        src = os.path.join(png, n)
        if os.path.exists(src):
            shutil.copy(src, dest)
    sys.path.insert(0, os.path.join(ART, "tools"))
    import kit
    P = kit.fleur_paths()
    order = ("left", "right", "foot_l", "foot_r", "foot_c", "centre", "band")
    for name, colour in (("check-lys-light", C["creme"]), ("check-lys-dark", C["encre"]),
                         ("check-lys-gold", C["or_clair"]), ("check-lys-blue", C["bleu_roi"])):
        body = "".join(f'<path d="{P[k]}" fill="{colour}"/>' for k in order)
        with open(os.path.join(dest, name + ".svg"), "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" '
                    f'viewBox="-6 -4 112 112">{body}</svg>')
    # a seamless paper grain tile (stitchTiles makes the noise wrap)
    tone = C["creme"] if scheme == "cour" else G["habit_profond"]
    grain = "0.08" if scheme == "cour" else "0.05"
    # 512 px with a stitched noise: the tile itself is seamless; the larger
    # size keeps renderers that filter at tile edges from drawing a grid.
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512">
<filter id="n" filterUnits="userSpaceOnUse" x="0" y="0" width="512" height="512">
<feTurbulence type="fractalNoise" baseFrequency="0.8125" numOctaves="3" stitchTiles="stitch"/>
<feColorMatrix values="0 0 0 0 0.3  0 0 0 0 0.22  0 0 0 0 0.12  0 0 0 {grain} 0"/></filter>
<rect width="512" height="512" fill="{tone}"/><rect width="512" height="512" filter="url(#n)"/></svg>'''
    with open(os.path.join(dest, "paper.svg"), "w") as f:
        f.write(svg)
    subprocess.run(["rsvg-convert", "-o", os.path.join(dest, "paper.png"),
                    os.path.join(dest, "paper.svg")], check=True)
    os.unlink(os.path.join(dest, "paper.svg"))


# --------------------------------------------------------------------------
# ornament layer
# --------------------------------------------------------------------------

def ornament(version, scheme):
    path = os.path.join(HERE, "ornament-gtk%d.css" % version)
    with open(path) as f:
        css = f.read()
    vals = dict(C) if scheme == "cour" else dict(G)
    if scheme == "cour":
        vals.update({
            "accent": C["bleu_roi"], "accent_hi": C["bleu_france"], "accent_fg": C["creme"],
            "gold": C["or_vieux"], "gold_hi": C["or_clair"], "gold_lo": C["or_sombre"],
            "paper": C["creme"], "paper_lo": C["papier"], "ink": C["encre"], "ink_soft": C["encre_douce"],
            "select": C["bleu_pale"], "danger": C["sanguine"], "brocade": "tile-brocart-papier.png",
            "headerbar_fg": C["encre"], "check": "check-lys-light.svg", "sidebar_veil": "rgba(244, 236, 216, 0.88)",
            "title_fg": C["bleu_roi"], "row_sel": "rgba(176, 141, 58, 0.24)",
        })
    else:
        vals.update({
            "accent": G["parement"], "accent_hi": "#B8333E", "accent_fg": G["dentelle"],
            "gold": G["or_vieux"], "gold_hi": G["or_clair"], "gold_lo": G["or_sombre"],
            "paper": G["habit_profond"], "paper_lo": G["habit"], "ink": G["dentelle"], "ink_soft": "#CBC8CE",
            "select": "#2D4380", "danger": G["amarante"], "brocade": "tile-brocart-garde.png",
            "headerbar_fg": G["dentelle"], "check": "check-lys-gold.svg", "sidebar_veil": "rgba(17, 27, 56, 0.86)",
            "title_fg": G["or_clair"], "row_sel": "rgba(163, 35, 46, 0.28)",
        })
    return re.sub(r"\$\{(\w+)\}", lambda m: vals[m.group(1)], css)


LIBADWAITA = """/* Fleuret colours for libadwaita apps, which ignore GTK themes.
   Linked from ~/.config/gtk-4.0/gtk.css by the fleuret-gtk-theme package. */
@define-color accent_bg_color ${accent};
@define-color accent_fg_color ${accent_fg};
@define-color accent_color ${accent_text};
@define-color destructive_bg_color ${danger};
@define-color destructive_fg_color ${accent_fg};
@define-color window_bg_color ${paper};
@define-color window_fg_color ${ink};
@define-color view_bg_color ${view};
@define-color view_fg_color ${ink};
@define-color headerbar_bg_color ${paper_lo};
@define-color headerbar_fg_color ${ink};
@define-color headerbar_border_color ${gold};
@define-color sidebar_bg_color ${paper_lo};
@define-color sidebar_fg_color ${ink};
@define-color card_bg_color ${view};
@define-color card_fg_color ${ink};
@define-color popover_bg_color ${view};
@define-color popover_fg_color ${ink};
@define-color dialog_bg_color ${paper};
@define-color dialog_fg_color ${ink};
:root {
  --accent-bg-color: ${accent};
  --accent-fg-color: ${accent_fg};
  --accent-color: ${accent_text};
  --destructive-bg-color: ${danger};
  --window-bg-color: ${paper};
  --window-fg-color: ${ink};
  --view-bg-color: ${view};
  --view-fg-color: ${ink};
  --headerbar-bg-color: ${paper_lo};
  --headerbar-fg-color: ${ink};
  --sidebar-bg-color: ${paper_lo};
  --sidebar-fg-color: ${ink};
  --card-bg-color: ${view};
  --popover-bg-color: ${view};
  --dialog-bg-color: ${paper};
}
headerbar { box-shadow: inset 0 -1px ${gold}; }
"""


def libadwaita(scheme):
    if scheme == "cour":
        v = dict(accent=C["bleu_roi"], accent_fg=C["creme"], accent_text=C["bleu_roi"],
                 danger=C["sanguine"], paper=C["creme"], paper_lo=C["papier"], view="#FCF8EE",
                 ink=C["encre"], gold=C["or_vieux"])
    else:
        v = dict(accent=G["parement"], accent_fg=G["dentelle"], accent_text=G["or_clair"],
                 danger=G["amarante"], paper=G["habit_profond"], paper_lo=G["habit"], view="#0F1830",
                 ink=G["dentelle"], gold=G["or_vieux"])
    return re.sub(r"\$\{(\w+)\}", lambda m: v[m.group(1)], LIBADWAITA)


# --------------------------------------------------------------------------

def build(out, gtk3lib, gtk4lib):
    for scheme, name in (("cour", "Fleuret-Cour"), ("garde", "Fleuret-Garde")):
        dark = SCHEMES[scheme]["dark"]
        root = os.path.join(out, name)
        if os.path.isdir(root):
            shutil.rmtree(root)
        os.makedirs(root)
        with open(os.path.join(root, "index.theme"), "w") as f:
            f.write("[Desktop Entry]\nType=X-GNOME-Metatheme\nName=%s\n"
                    "Comment=Fleuret Linux — %s\nEncoding=UTF-8\n\n"
                    "[X-GNOME-Metatheme]\nGtkTheme=%s\nIconTheme=Adwaita\nCursorTheme=Adwaita\n"
                    % (name, "la cour, in cream and bleu roi" if scheme == "cour"
                       else "la garde, regimental blue and gold", name))
        if gtk4lib:
            d = os.path.join(root, "gtk-4.0")
            os.makedirs(d)
            css, resdir = gtk4_base(gtk4lib, dark)
            copy_assets(gtk4lib, resdir, os.path.join(d, "assets"), scheme)
            write_assets(os.path.join(d, "assets"), scheme)
            with open(os.path.join(d, "gtk.css"), "w") as f:
                f.write("/* Fleuret %s for GTK 4 — generated by build-theme.py from the\n"
                        "   installed GTK's default theme, then ornamented. */\n\n" % name)
                f.write(remap_css(css, scheme))
                f.write("\n\n/* ---- Fleuret ornament ---- */\n")
                f.write(ornament(4, scheme))
            if dark:
                shutil.copy(os.path.join(d, "gtk.css"), os.path.join(d, "gtk-dark.css"))
            with open(os.path.join(d, "libadwaita.css"), "w") as f:
                f.write(libadwaita(scheme))
        if gtk3lib:
            d = os.path.join(root, "gtk-3.0")
            os.makedirs(d)
            css, resdir = gtk3_base(gtk3lib, dark)
            copy_assets(gtk3lib, resdir, os.path.join(d, "assets"), scheme)
            write_assets(os.path.join(d, "assets"), scheme)
            with open(os.path.join(d, "gtk.css"), "w") as f:
                f.write("/* Fleuret %s for GTK 3 — generated by build-theme.py. */\n\n" % name)
                f.write(remap_css(css, scheme))
                f.write("\n\n/* ---- Fleuret ornament ---- */\n")
                f.write(ornament(3, scheme))
            if dark:
                shutil.copy(os.path.join(d, "gtk.css"), os.path.join(d, "gtk-dark.css"))
        print("built", root)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(REPO, "build", "themes"))
    ap.add_argument("--gtk3", default=None, help="path to libgtk-3.so")
    ap.add_argument("--gtk4", default=None, help="path to libgtk-4.so")
    a = ap.parse_args()
    gtk3 = a.gtk3 or find_lib("libgtk-3.so.0")
    gtk4 = a.gtk4 or find_lib("libgtk-4.so.1")
    if not (gtk3 or gtk4):
        sys.exit("build-theme: no libgtk found")
    build(a.out, gtk3, gtk4)


if __name__ == "__main__":
    main()
