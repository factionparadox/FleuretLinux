#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the Fleuret icon theme from the Papirus that is installed.

    python3 theme/build-icons.py --papirus /usr/share/icons/Papirus \\
        --logo art/src/lys-gilt.svg --out $PKG/usr/share/icons

Like the GTK themes, it is made on the target from what is really there,
so it always matches the installed Papirus. Papirus draws its folders in
four colours; Fleuret's folders are French blue with a bleu-roi back,
the paper inside is cream and the mark on the front (documents, music,
pictures...) is old gold. Documents' paper turns cream as well. The rest
of Papirus (toolbar glyphs, status icons, emblems) is linked in as it is,
but not its program icons and not by inheritance: a program's icon comes
from Fleuret-Cour or Fleuret-Garde, which draw their own, or else from
the program itself (hicolor). The start-here and distributor logos are
the gilt fleur-de-lis.
"""

import argparse
import configparser
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "art", "tools"))

# Papirus colour -> Fleuret colour, per context
PLACES = {
    "#5294e2": "#2E5AAC",   # folder front: bleu de France
    "#4877b1": "#1F3A7A",   # folder back: bleu roi
    "#1d344f": "#E3C982",   # the mark on the front: or clair
    "#e4e4e4": "#F4ECD8",   # paper: crème
}
PAPER = {
    "#e4e4e4": "#F4ECD8",
}
CONTEXTS = {"places": PLACES, "mimetypes": PAPER}


GILT = "#B08D3A"


def gild(text):
    """A hairline of old gold round the folder's front, like the gilt
    edge on a bound book. Only where the icon is big enough to show it."""
    m = re.search(r'<svg[^>]*\bwidth="(\d+)"', text)
    size = int(m.group(1)) if m else 16
    if size < 32:
        return text
    w = "%.2g" % (size / 56.0)
    out = []
    for el in re.finditer(r'<(rect|path)\b[^>]*fill:#2E5AAC[^>]*/>', text):
        e = el.group(0)
        e = re.sub(r'style="[^"]*"', 'style="fill:none;stroke:%s;stroke-width:%s;stroke-linejoin:round"' % (GILT, w), e)
        out.append(e)
    if not out:
        return text
    return text.replace("</svg>", " " + "\n ".join(out) + "\n</svg>")


def recolour(text, table):
    def sub(m):
        return table.get(m.group(0).lower(), m.group(0))
    return re.sub(r"#[0-9A-Fa-f]{6}\b", sub, text)


def read_index(path):
    cp = configparser.RawConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    with open(path) as f:
        cp.read_file(f)
    return cp


def split(v):
    return [d for d in (x.strip() for x in v.split(",")) if d]


def build(papirus, logo, out, name="Fleuret"):
    theme = os.path.join(out, name)
    shutil.rmtree(theme, ignore_errors=True)
    os.makedirs(theme)
    idx = read_index(os.path.join(papirus, "index.theme"))
    head = idx["Icon Theme"]
    keep, keep_scaled = [], []
    linked = set()
    for key, bucket in (("Directories", keep), ("ScaledDirectories", keep_scaled)):
        for d in split(head.get(key, "")):
            size, _, ctx = d.partition("/")
            if ctx == "apps" or idx.has_section(d) and idx[d].get("Context") == "Applications":
                continue                           # programs: never Papirus's
            src_size = os.path.join(papirus, size)
            if not os.path.isdir(os.path.join(papirus, d)):
                continue
            bucket.append(d)
            if os.path.islink(src_size):           # 64x64@2x -> 64x64
                if size not in linked:
                    os.symlink(os.readlink(src_size), os.path.join(theme, size))
                    linked.add(size)
                continue
            if ctx in CONTEXTS:
                copy_context(os.path.join(papirus, d), os.path.join(theme, d), CONTEXTS[ctx])
            else:                                  # as Papirus has it, linked
                os.makedirs(os.path.join(theme, size), exist_ok=True)
                os.symlink(os.path.abspath(os.path.join(papirus, d)), os.path.join(theme, d))

    # drop links that point outside what this theme draws: Papirus has them
    for root, _, files in os.walk(theme):
        for f in files:
            p = os.path.join(root, f)
            if os.path.islink(p) and not os.path.exists(p):
                os.remove(p)

    # the lily as the distribution's logo
    apps = os.path.join(theme, "scalable", "apps")
    os.makedirs(apps)
    for n in ("start-here", "distributor-logo", "distributor-logo-fleuret",
              "start-here-symbolic", "distributor-logo-symbolic"):
        src = logo
        if n.endswith("-symbolic"):
            src = logo.replace("lys-gilt.svg", "lys-symbolic.svg")
        shutil.copyfile(src, os.path.join(apps, n + ".svg"))

    lines = ["[Icon Theme]", "Name=%s" % name,
             "Comment=Fleuret Linux: Papirus dressed in French blue, cream and old gold",
             "Inherits=hicolor", "Example=folder", "FollowsColorScheme=true"]
    for k in ("DesktopDefault", "DesktopSizes", "ToolbarDefault", "ToolbarSizes",
              "MainToolbarDefault", "MainToolbarSizes", "SmallDefault", "SmallSizes",
              "PanelDefault", "PanelSizes", "DialogDefault", "DialogSizes"):
        if k in head:
            lines.append("%s=%s" % (k, head[k]))
    lines.append("Directories=%s" % ",".join(keep + ["scalable/apps"]))
    if keep_scaled:
        lines.append("ScaledDirectories=%s" % ",".join(keep_scaled))
    for d in keep + keep_scaled:
        lines.append("")
        lines.append("[%s]" % d)
        for k, v in idx[d].items():
            lines.append("%s=%s" % (k, v))
    lines += ["", "[scalable/apps]", "Context=Applications", "Size=64",
              "MinSize=16", "MaxSize=512", "Type=Scalable", ""]
    with open(os.path.join(theme, "index.theme"), "w") as f:
        f.write("\n".join(lines))
    return theme


def copy_context(src, dst, table):
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(src):
        s, d = os.path.join(src, f), os.path.join(dst, f)
        if os.path.islink(s):
            os.symlink(os.readlink(s), d)
        elif f.endswith(".svg"):
            with open(s, encoding="utf-8", errors="surrogateescape") as fh:
                text = fh.read()
            new = recolour(text, table)
            if table is PLACES:
                new = gild(new)
            if new == text:                    # unchanged: link Papirus's own
                os.symlink(os.path.abspath(s), d)
                continue
            with open(d, "w", encoding="utf-8", errors="surrogateescape") as fh:
                fh.write(new)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--papirus", default="/usr/share/icons/Papirus")
    ap.add_argument("--logo", default=os.path.join(HERE, "..", "art", "src", "lys-gilt.svg"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t = build(a.papirus, a.logo, a.out)
    n = sum(len(fs) for _, _, fs in os.walk(t))
    print("wrote %s (%d files)" % (t, n))


if __name__ == "__main__":
    main()
