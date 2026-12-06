#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fleuret's toolbar and status glyphs: the small one-colour icons in
header bars, menus, buttons and status areas (close, menu, search, back,
volume, network...), so that none of them is Papirus's.

They are drawn on a 16 grid with a pen 1.5 wide and round ends, and the
dots of the set are lozenges, as in the art kit. GTK recolours a
symbolic icon by filling its shapes with the text colour, and a stroke
would keep whatever colour it was drawn in: so every stroke here is
turned into the outline of a shape (skia does it) before it is written.

    python3 art/tools/glyphs.py     # writes art/icons/Fleuret-*/symbolic

Run once by hand when a glyph changes; the result is committed. Needs
skia-python (pip install skia-python).
"""
import math
import os

import skia

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "icons")
PEN = 1.5
FG = "#2e3436"


class Glyph:
    def __init__(self):
        self.solid = skia.Path()
        self.faint = skia.Path()      # drawn at a third: the levels not reached

    def _add(self, p, faint=False):
        tgt = "faint" if faint else "solid"
        setattr(self, tgt, skia.Op(getattr(self, tgt), p, skia.PathOp.kUnion_PathOp))

    def _stroke(self, p, w=PEN, faint=False, square=False):
        paint = skia.Paint(StrokeWidth=w, Style=skia.Paint.kStroke_Style,
                           StrokeCap=skia.Paint.kSquare_Cap if square else skia.Paint.kRound_Cap,
                           StrokeJoin=skia.Paint.kRound_Join)
        f = skia.Path()
        paint.getFillPath(p, f)
        self._add(f, faint)

    # ------------------------------------------------------------ pen
    def line(self, *pts, w=PEN, closed=False, faint=False):
        p = skia.Path()
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        if closed:
            p.close()
        self._stroke(p, w, faint)

    def curve(self, start, *segs, w=PEN, faint=False):
        """segs: (c1, c2, end) cubic or (c, end) quadratic"""
        p = skia.Path()
        p.moveTo(*start)
        for s in segs:
            if len(s) == 3:
                p.cubicTo(*s[0], *s[1], *s[2])
            else:
                p.quadTo(*s[0], *s[1])
        self._stroke(p, w, faint)

    def arc(self, cx, cy, r, a0, sweep, w=PEN, faint=False):
        p = skia.Path()
        p.addArc(skia.Rect(cx - r, cy - r, cx + r, cy + r), a0, sweep)
        self._stroke(p, w, faint)

    def ring(self, cx, cy, r, w=PEN, faint=False):
        p = skia.Path()
        p.addCircle(cx, cy, r)
        self._stroke(p, w, faint)

    def box(self, x0, y0, x1, y1, r=1.5, w=PEN, faint=False):
        p = skia.Path()
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r))
        self._stroke(p, w, faint)

    # ------------------------------------------------------------ fill
    def poly(self, *pts, faint=False):
        p = skia.Path()
        p.addPoly([skia.Point(*q) for q in pts], True)
        self._add(p, faint)

    def disc(self, cx, cy, r, faint=False):
        p = skia.Path()
        p.addCircle(cx, cy, r)
        self._add(p, faint)

    def lozenge(self, cx, cy, r=1.35, faint=False):
        self.poly((cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy), faint=faint)

    def rect(self, x0, y0, x1, y1, r=0.6, faint=False):
        p = skia.Path()
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r))
        self._add(p, faint)

    def cut(self, p_builder):
        """take a shape away (a gap around a slash, a hole)"""
        p = skia.Path()
        p_builder(p)
        self.solid = skia.Op(self.solid, p, skia.PathOp.kDifference_PathOp)
        self.faint = skia.Op(self.faint, p, skia.PathOp.kDifference_PathOp)

    def slash(self):
        """the line through: a gap cut first, so it reads at 16 pixels"""
        def gap(p):
            paint = skia.Paint(StrokeWidth=PEN + 2.4, Style=skia.Paint.kStroke_Style,
                               StrokeCap=skia.Paint.kRound_Cap)
            s = skia.Path()
            s.moveTo(2.5, 2.5)
            s.lineTo(13.5, 13.5)
            paint.getFillPath(s, p)
        self.cut(gap)
        self.line((2.5, 2.5), (13.5, 13.5))

    def lys(self, cx, cy, s=1.0, faint=False):
        """a small fleur-de-lis, filled"""
        def P(x, y):
            return (cx + x * s, cy + y * s)
        p = skia.Path()
        # the middle petal
        p.moveTo(*P(0, -6))
        p.cubicTo(*P(1.9, -3.8), *P(1.9, -1.2), *P(0.9, 1.2))
        p.lineTo(*P(-0.9, 1.2))
        p.cubicTo(*P(-1.9, -1.2), *P(-1.9, -3.8), *P(0, -6))
        p.close()
        # the side petals, curling outward
        for sign in (1, -1):
            q = skia.Path()
            q.moveTo(*P(sign * 0.8, 1.0))
            q.cubicTo(*P(sign * 1.0, -2.0), *P(sign * 4.8, -3.6), *P(sign * 5.6, -1.2))
            q.cubicTo(*P(sign * 5.9, 0.4), *P(sign * 4.6, 1.3), *P(sign * 3.6, 0.3))
            q.cubicTo(*P(sign * 4.6, 0.0), *P(sign * 4.7, -1.6), *P(sign * 3.6, -1.6))
            q.cubicTo(*P(sign * 2.4, -1.6), *P(sign * 1.8, 0.4), *P(sign * 1.9, 1.6))
            q.close()
            p = skia.Op(p, q, skia.PathOp.kUnion_PathOp)
        # the band and the foot
        band = skia.Path()
        band.addRRect(skia.RRect.MakeRectXY(skia.Rect(*P(-3.2, 1.4), *P(3.2, 2.8)), 0.5 * s, 0.5 * s))
        foot = skia.Path()
        foot.moveTo(*P(-0.9, 2.8)); foot.lineTo(*P(0.9, 2.8)); foot.lineTo(*P(0, 5.6)); foot.close()
        for extra in (band, foot):
            p = skia.Op(p, extra, skia.PathOp.kUnion_PathOp)
        self._add(p, faint)

    # ------------------------------------------------------------ out
    @staticmethod
    def d(path):
        out = []
        it = skia.Path.Iter(path, False)
        last = None
        while True:
            verb, pts = it.next()
            if verb == skia.Path.Verb.kDone_Verb:
                break
            f = lambda q: "%s,%s" % (round(q.x(), 3), round(q.y(), 3))
            if verb == skia.Path.Verb.kMove_Verb:
                out.append("M" + f(pts[0])); last = pts[0]
            elif verb == skia.Path.Verb.kLine_Verb:
                out.append("L" + f(pts[1])); last = pts[1]
            elif verb == skia.Path.Verb.kQuad_Verb:
                out.append("Q%s %s" % (f(pts[1]), f(pts[2]))); last = pts[2]
            elif verb == skia.Path.Verb.kConic_Verb:
                quads = skia.Path.ConvertConicToQuads(pts[0], pts[1], pts[2], it.conicWeight(), 2)
                for i in range(1, len(quads) - 1, 2):
                    out.append("Q%s %s" % (f(quads[i]), f(quads[i + 1])))
                last = pts[2]
            elif verb == skia.Path.Verb.kCubic_Verb:
                out.append("C%s %s %s" % (f(pts[1]), f(pts[2]), f(pts[3]))); last = pts[3]
            elif verb == skia.Path.Verb.kClose_Verb:
                out.append("Z")
        return "".join(out)

    @staticmethod
    def rule(path):
        # what skia merges often comes back even-odd, and SVG fills nonzero
        # unless told
        return ' fill-rule="evenodd"' if path.getFillType() in (
            skia.PathFillType.kEvenOdd, skia.PathFillType.kInverseEvenOdd) else ""

    def svg(self):
        body = ""
        if not self.faint.isEmpty():
            body += '<path d="%s"%s fill="%s" opacity="0.35"/>' % (self.d(self.faint), self.rule(self.faint), FG)
        body += '<path d="%s"%s fill="%s"/>' % (self.d(self.solid), self.rule(self.solid), FG)
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">'
                + body + '</svg>\n')


GLYPHS = {}


def glyph(*names):
    def reg(fn):
        for n in names:
            GLYPHS[n] = fn
        return fn
    return reg


def make(fn, *args):
    g = Glyph()
    fn(g, *args)
    return g


# ---------------------------------------------------------------- windows
@glyph("window-close-symbolic")
def _(g):
    g.line((4, 4), (12, 12)); g.line((12, 4), (4, 12))


@glyph("window-minimize-symbolic")
def _(g):
    g.line((3.5, 11.5), (12.5, 11.5)); g.lozenge(8, 11.5, 1.6)


@glyph("window-maximize-symbolic")
def _(g):
    g.box(3.5, 3.5, 12.5, 12.5)


@glyph("window-restore-symbolic")
def _(g):
    g.box(2.75, 5.75, 10.25, 13.25)
    g.line((5.75, 3.5), (12.5, 3.5), (12.5, 10.25))


@glyph("open-menu-symbolic", "application-menu-symbolic")
def _(g):
    for y in (4, 8, 12):
        g.lozenge(3.2, y, 1.4); g.line((6, y), (13, y))


@glyph("view-more-symbolic")
def _(g):
    for y in (3.5, 8, 12.5):
        g.lozenge(8, y, 1.75)


@glyph("view-more-horizontal-symbolic")
def _(g):
    for x in (3.5, 8, 12.5):
        g.lozenge(x, 8, 1.75)


@glyph("sidebar-show-symbolic", "view-sidebar-symbolic")
def _(g):
    g.box(2.25, 3.25, 13.75, 12.75)
    g.line((6.5, 3.5), (6.5, 12.5))


# ---------------------------------------------------------------- going
def arrow(g, angle):
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    R = lambda x, y: (8 + x * c - y * s, 8 + x * s + y * c)
    g.line(R(-5, 0), R(5, 0))
    g.line(R(0.5, -4.5), R(5, 0), R(0.5, 4.5))


@glyph("go-next-symbolic")
def _(g): arrow(g, 0)


@glyph("go-previous-symbolic")
def _(g): arrow(g, 180)


@glyph("go-down-symbolic")
def _(g): arrow(g, 90)


@glyph("go-up-symbolic")
def _(g): arrow(g, 270)


def chevron(g, angle):
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    R = lambda x, y: (8 + x * c - y * s, 8 + x * s + y * c)
    g.poly(R(-1.8, -4.2), R(2.6, 0), R(-1.8, 4.2), R(-0.6, 0))


@glyph("pan-end-symbolic")
def _(g): chevron(g, 0)


@glyph("pan-start-symbolic")
def _(g): chevron(g, 180)


@glyph("pan-down-symbolic")
def _(g): chevron(g, 90)


@glyph("pan-up-symbolic")
def _(g): chevron(g, 270)


@glyph("go-home-symbolic", "user-home-symbolic")
def _(g):
    # a pavilion: a dome on a body, an arched door
    g.curve((2.5, 7.5), ((5, 6.5), (6, 2.5), (8, 2.5)), w=PEN)
    g.curve((13.5, 7.5), ((11, 6.5), (10, 2.5), (8, 2.5)), w=PEN)
    g.line((3.75, 7.25), (3.75, 13.25), (12.25, 13.25), (12.25, 7.25))
    g.curve((6.5, 13.25), ((6.5, 9.2), (8, 9.2)))
    g.curve((9.5, 13.25), ((9.5, 9.2), (8, 9.2)))
    g.lozenge(8, 1.6, 1.1)


@glyph("list-add-symbolic", "add-symbolic")
def _(g):
    g.line((8, 3), (8, 13)); g.line((3, 8), (13, 8))


@glyph("list-remove-symbolic", "remove-symbolic")
def _(g):
    g.line((3, 8), (13, 8))


@glyph("object-select-symbolic", "emblem-ok-symbolic", "checkbox-checked-symbolic")
def _(g):
    g.line((3, 8.5), (6.5, 12), (13, 4.5))


@glyph("process-stop-symbolic", "action-unavailable-symbolic")
def _(g):
    g.ring(8, 8, 5.75)
    g.line((5.5, 5.5), (10.5, 10.5)); g.line((10.5, 5.5), (5.5, 10.5))


@glyph("view-refresh-symbolic", "emblem-synchronizing-symbolic")
def _(g):
    g.arc(8, 8, 5.25, -60, 300)
    g.poly((13.9, 1.6), (14.2, 6.6), (9.4, 5.2))


# ---------------------------------------------------------------- finding
def lens(g, cx=6.5, cy=6.5, r=4.25):
    g.ring(cx, cy, r)
    g.line((cx + r * 0.72, cy + r * 0.72), (13.5, 13.5), w=2.1)


@glyph("edit-find-symbolic", "system-search-symbolic", "search-symbolic")
def _(g): lens(g)


@glyph("zoom-in-symbolic")
def _(g):
    lens(g); g.line((6.5, 4.5), (6.5, 8.5), w=1.2); g.line((4.5, 6.5), (8.5, 6.5), w=1.2)


@glyph("zoom-out-symbolic")
def _(g):
    lens(g); g.line((4.5, 6.5), (8.5, 6.5), w=1.2)


@glyph("zoom-original-symbolic", "zoom-fit-best-symbolic")
def _(g):
    lens(g); g.lozenge(6.5, 6.5, 1.6)


# ---------------------------------------------------------------- editing
def sheet(g, x0, y0, x1, y1, fold=3.0):
    g.line((x0, y0), (x1 - fold, y0), (x1, y0 + fold), (x1, y1), (x0, y1), closed=True)


@glyph("edit-copy-symbolic")
def _(g):
    g.line((2.75, 10.5), (2.75, 2.75), (9.5, 2.75))
    g.box(5.25, 5.25, 13.25, 13.75, r=1)


@glyph("edit-paste-symbolic")
def _(g):
    g.line((5.5, 3.25), (3.25, 3.25), (3.25, 14.25), (12.75, 14.25), (12.75, 3.25), (10.5, 3.25))
    g.rect(5.5, 1.5, 10.5, 4.5, 0.8)
    g.line((5.75, 8), (10.25, 8), w=1.2); g.line((5.75, 11), (9, 11), w=1.2)


@glyph("edit-cut-symbolic")
def _(g):
    g.ring(4.75, 11.75, 2); g.ring(11.25, 11.75, 2)
    g.line((6, 10.2), (11.5, 2.5)); g.line((10, 10.2), (4.5, 2.5))


def urn(g, full):
    # an urn with its lid
    g.line((2.5, 4.25), (13.5, 4.25))
    g.line((6.25, 4), (6.75, 2.25), (9.25, 2.25), (9.75, 4))
    g.line((4, 4.5), (5, 14), (11, 14), (12, 4.5))
    if full:
        g.lozenge(8, 9.25, 2.2)
    else:
        g.line((6.9, 7), (7.1, 11.5), w=1.1); g.line((9.1, 7), (8.9, 11.5), w=1.1)


@glyph("edit-delete-symbolic", "user-trash-symbolic")
def _(g): urn(g, False)


@glyph("user-trash-full-symbolic")
def _(g): urn(g, True)


def turn(g, back):
    if back:
        g.curve((5.5, 6), ((10.5, 6), (13, 7.5), (13, 10)), ((13, 12.5), (10.5, 13.5), (8.5, 13.5)))
        g.line((7.5, 2.5), (4, 6), (7.5, 9.5))
    else:
        g.curve((10.5, 6), ((5.5, 6), (3, 7.5), (3, 10)), ((3, 12.5), (5.5, 13.5), (7.5, 13.5)))
        g.line((8.5, 2.5), (12, 6), (8.5, 9.5))


@glyph("edit-undo-symbolic")
def _(g): turn(g, True)


@glyph("edit-redo-symbolic")
def _(g): turn(g, False)


@glyph("edit-clear-symbolic", "edit-clear-all-symbolic")
def _(g):
    g.line((5.5, 3.25), (14, 3.25), (14, 12.75), (5.5, 12.75), (1.5, 8), closed=True)
    g.line((7.75, 5.75), (11.25, 10.25), w=1.3); g.line((11.25, 5.75), (7.75, 10.25), w=1.3)


@glyph("edit-select-all-symbolic")
def _(g):
    for x0, y0, x1, y1 in ((3, 3, 6, 3), (10, 3, 13, 3), (3, 13, 6, 13), (10, 13, 13, 13),
                           (3, 3, 3, 6), (3, 10, 3, 13), (13, 3, 13, 6), (13, 10, 13, 13)):
        g.line((x0, y0), (x1, y1))
    g.lozenge(8, 8, 1.8)


@glyph("document-new-symbolic", "tab-new-symbolic")
def _(g):
    sheet(g, 3.25, 1.75, 12.75, 14.25)
    g.line((8, 6), (8, 11), w=1.3); g.line((5.5, 8.5), (10.5, 8.5), w=1.3)


@glyph("document-edit-symbolic", "edit-symbolic", "document-properties-symbolic")
def _(g):
    # a quill
    g.curve((3, 13), ((5, 9), (9, 4.5), (13.5, 2.5)), w=1.3)
    g.curve((13.5, 2.5), ((12.5, 6.5), (9, 9.5), (6, 10.5)), w=1.3)
    g.line((2.5, 13.5), (5, 11), w=1.6)


@glyph("document-open-symbolic", "folder-open-symbolic")
def _(g):
    g.line((2.25, 12.5), (2.25, 3.25), (6.25, 3.25), (7.5, 4.75), (12.25, 4.75), (12.25, 6.75))
    g.line((2.25, 12.75), (4.5, 7.25), (14.25, 7.25), (12, 12.75), closed=True)


@glyph("document-save-symbolic")
def _(g):
    g.line((8, 2), (8, 9.5)); g.line((4.75, 6.5), (8, 9.75), (11.25, 6.5))
    g.line((2.5, 10), (2.5, 13.5), (13.5, 13.5), (13.5, 10))


@glyph("document-save-as-symbolic")
def _(g):
    GLYPHS["document-save-symbolic"](g)
    g.lozenge(12.6, 3.2, 1.6)


@glyph("document-send-symbolic", "mail-send-symbolic", "send-to-symbolic")
def _(g):
    # a letter under its seal
    g.box(1.75, 3.75, 14.25, 12.25, r=1)
    g.line((2, 4.25), (8, 9), (14, 4.25))
    g.disc(8, 9.25, 2.2)


@glyph("document-print-symbolic", "printer-symbolic")
def _(g):
    g.line((4.5, 5.5), (4.5, 1.75), (11.5, 1.75), (11.5, 5.5))
    g.line((4.5, 11.75), (2, 11.75), (2, 5.75), (14, 5.75), (14, 11.75), (11.5, 11.75))
    g.box(4.5, 9.25, 11.5, 14.25, r=0.5)
    g.lozenge(11.75, 8, 0.9)


# ---------------------------------------------------------------- places
def folder(g):
    g.line((1.75, 12.75), (1.75, 3.25), (6, 3.25), (7.5, 4.75), (14.25, 4.75), (14.25, 12.75), closed=True)
    g.line((2, 7), (14, 7), w=1.2)


@glyph("folder-symbolic", "inode-directory-symbolic")
def _(g): folder(g)


@glyph("folder-new-symbolic")
def _(g):
    folder(g)
    g.line((8, 8.5), (8, 11.5), w=1.2); g.line((6.5, 10), (9.5, 10), w=1.2)


@glyph("view-grid-symbolic", "view-app-grid-symbolic")
def _(g):
    for x, y in ((2.5, 2.5), (9, 2.5), (2.5, 9), (9, 9)):
        g.box(x + 0.25, y + 0.25, x + 4.25, y + 4.25, r=0.8)


@glyph("view-list-symbolic", "view-list-bullet-symbolic")
def _(g):
    for y in (3.5, 8, 12.5):
        g.lozenge(3, y, 1.4); g.line((6, y), (13.5, y))


@glyph("view-sort-ascending-symbolic")
def _(g):
    g.line((4, 2.5), (4, 13.5)); g.line((1.75, 11), (4, 13.5), (6.25, 11))
    for i, x1 in enumerate((10, 12, 14)):
        g.line((8.5, 4 + i * 4), (x1, 4 + i * 4))


@glyph("view-sort-descending-symbolic")
def _(g):
    g.line((4, 2.5), (4, 13.5)); g.line((1.75, 11), (4, 13.5), (6.25, 11))
    for i, x1 in enumerate((14, 12, 10)):
        g.line((8.5, 4 + i * 4), (x1, 4 + i * 4))


def eye(g):
    g.curve((1.5, 8), ((4, 4), (12, 4), (14.5, 8)))
    g.curve((1.5, 8), ((4, 12), (12, 12), (14.5, 8)))
    g.disc(8, 8, 2.2)


@glyph("view-reveal-symbolic")
def _(g): eye(g)


@glyph("view-conceal-symbolic")
def _(g):
    eye(g); g.slash()


# ---------------------------------------------------------------- sound and image
@glyph("media-playback-start-symbolic")
def _(g):
    g.poly((4.5, 2.5), (13, 8), (4.5, 13.5))


@glyph("media-playback-pause-symbolic")
def _(g):
    g.rect(3.75, 2.75, 6.75, 13.25); g.rect(9.25, 2.75, 12.25, 13.25)


@glyph("media-playback-stop-symbolic")
def _(g):
    g.rect(3.5, 3.5, 12.5, 12.5, 1)


@glyph("media-skip-forward-symbolic")
def _(g):
    g.poly((2.5, 3), (8, 8), (2.5, 13)); g.poly((8, 3), (13.5, 8), (8, 13))
    g.rect(12.75, 3, 14.25, 13, 0.3)


@glyph("media-skip-backward-symbolic")
def _(g):
    g.poly((13.5, 3), (8, 8), (13.5, 13)); g.poly((8, 3), (2.5, 8), (8, 13))
    g.rect(1.75, 3, 3.25, 13, 0.3)


def speaker(g):
    g.poly((1.5, 5.75), (4.25, 5.75), (8, 2.5), (8, 13.5), (4.25, 10.25), (1.5, 10.25))


@glyph("audio-volume-high-symbolic")
def _(g):
    speaker(g); g.arc(8, 8, 3, -50, 100); g.arc(8, 8, 5.75, -55, 110)


@glyph("audio-volume-medium-symbolic")
def _(g):
    speaker(g); g.arc(8, 8, 3, -50, 100); g.arc(8, 8, 5.75, -55, 110, faint=True)


@glyph("audio-volume-low-symbolic")
def _(g):
    speaker(g); g.arc(8, 8, 3, -50, 100, faint=True); g.arc(8, 8, 5.75, -55, 110, faint=True)


@glyph("audio-volume-muted-symbolic")
def _(g):
    speaker(g); g.line((10.5, 6), (14.5, 10)); g.line((14.5, 6), (10.5, 10))


@glyph("display-brightness-symbolic", "weather-clear-symbolic")
def _(g):
    g.disc(8, 8, 3)
    for i in range(8):
        a = math.radians(i * 45)
        g.lozenge(8 + 5.8 * math.cos(a), 8 + 5.8 * math.sin(a), 1.15)


@glyph("night-light-symbolic", "weather-clear-night-symbolic")
def _(g):
    p = skia.Path(); p.addCircle(8, 8, 6)
    q = skia.Path(); q.addCircle(11, 5.5, 5)
    g._add(skia.Op(p, q, skia.PathOp.kDifference_PathOp))


# ---------------------------------------------------------------- favour and notice
def fleuron_star(g, filled):
    pts = []
    for i in range(10):
        r = 6.5 if i % 2 == 0 else 2.9
        a = math.radians(-90 + i * 36)
        pts.append((8 + r * math.cos(a), 8.4 + r * math.sin(a)))
    if filled:
        g.poly(*pts)
    else:
        g.line(*pts, w=1.3, closed=True)


@glyph("starred-symbolic")
def _(g): fleuron_star(g, True)


@glyph("non-starred-symbolic")
def _(g): fleuron_star(g, False)


@glyph("emblem-favorite-symbolic", "emblem-default-symbolic")
def _(g): g.lys(8, 8.3, 1.15)


def stroke_letter(g, kind):
    if kind == "i":
        g.lozenge(8, 4.75, 1.3); g.line((8, 7.25), (8, 11.5), w=1.7)
    elif kind == "!":
        g.line((8, 4), (8, 8.75), w=1.8); g.lozenge(8, 11.5, 1.3)
    elif kind == "?":
        g.curve((5.6, 6.2), ((5.6, 3.6), (10.4, 3.6), (10.4, 6.1)), ((10.4, 7.8), (8, 7.8), (8, 9.6)), w=1.6)
        g.lozenge(8, 12, 1.2)


@glyph("dialog-information-symbolic", "help-about-symbolic", "info-symbolic")
def _(g):
    g.ring(8, 8, 6.25); stroke_letter(g, "i")


@glyph("dialog-question-symbolic", "help-browser-symbolic", "help-contents-symbolic")
def _(g):
    g.ring(8, 8, 6.25); stroke_letter(g, "?")


@glyph("dialog-warning-symbolic")
def _(g):
    g.line((8, 1.75), (14.5, 13.75), (1.5, 13.75), closed=True)
    g.line((8, 6), (8, 9.5), w=1.6); g.lozenge(8, 11.75, 1.05)


@glyph("dialog-error-symbolic")
def _(g):
    oct_ = [(8 + 6.4 * math.cos(math.radians(22.5 + i * 45)), 8 + 6.4 * math.sin(math.radians(22.5 + i * 45)))
            for i in range(8)]
    g.line(*oct_, closed=True)
    g.line((5.75, 5.75), (10.25, 10.25)); g.line((10.25, 5.75), (5.75, 10.25))


# ---------------------------------------------------------------- the machine
@glyph("preferences-system-symbolic", "emblem-system-symbolic", "settings-symbolic",
       "applications-system-symbolic", "preferences-other-symbolic")
def _(g):
    # a rosette of eight lobes, pierced
    p = skia.Path()
    p.addCircle(8, 8, 4.5)
    for i in range(8):
        a = math.radians(i * 45)
        q = skia.Path(); q.addCircle(8 + 4.6 * math.cos(a), 8 + 4.6 * math.sin(a), 1.75)
        p = skia.Op(p, q, skia.PathOp.kUnion_PathOp)
    h = skia.Path(); h.addCircle(8, 8, 2)
    g._add(skia.Op(p, h, skia.PathOp.kDifference_PathOp))


@glyph("system-shutdown-symbolic", "system-log-out-symbolic")
def _(g):
    g.arc(8, 8.5, 5.5, -60, 300, w=1.6); g.line((8, 1.75), (8, 7.5), w=1.6)


@glyph("system-reboot-symbolic")
def _(g):
    GLYPHS["view-refresh-symbolic"](g)


def padlock(g, open_):
    g.rect(3, 7, 13, 14.5, 1.2)
    if open_:
        g.curve((5.5, 7), ((5.5, 2), (10.75, 1.5), (11, 4.5)))
    else:
        g.curve((5.25, 7.25), ((5.25, 1.75), (10.75, 1.75), (10.75, 7.25)))
    g.cut(lambda p: p.addCircle(8, 10.5, 1.2))


@glyph("system-lock-screen-symbolic", "changes-prevent-symbolic", "channel-secure-symbolic")
def _(g): padlock(g, False)


@glyph("changes-allow-symbolic", "channel-insecure-symbolic")
def _(g): padlock(g, True)


def waves(g, level):
    # the fan of a wireless signal: a lozenge and three arcs
    g.lozenge(8, 12.5, 1.6, faint=level < 1)
    for i, r in enumerate((4.25, 7.25, 10.25)):
        g.arc(8, 13, r, 225, 90, w=1.6, faint=level < i + 2)


for name, lv in (("excellent", 4), ("good", 3), ("ok", 2), ("weak", 1), ("none", 0)):
    GLYPHS["network-wireless-signal-%s-symbolic" % name] = (lambda lv: lambda g: waves(g, lv))(lv)
GLYPHS["network-wireless-symbolic"] = GLYPHS["network-wireless-signal-excellent-symbolic"]
GLYPHS["network-wireless-connected-symbolic"] = GLYPHS["network-wireless-signal-excellent-symbolic"]


@glyph("network-wireless-offline-symbolic", "network-wireless-disabled-symbolic", "network-offline-symbolic")
def _(g):
    waves(g, 0); g.slash()


@glyph("network-wired-symbolic", "network-transmit-receive-symbolic")
def _(g):
    g.box(5.5, 1.75, 10.5, 5.75, r=0.8)
    g.box(1.25, 10.25, 6.25, 14.25, r=0.8); g.box(9.75, 10.25, 14.75, 14.25, r=0.8)
    g.line((8, 5.75), (8, 8), (3.75, 8), (3.75, 10.25)); g.line((8, 8), (12.25, 8), (12.25, 10.25))


@glyph("bluetooth-active-symbolic", "bluetooth-symbolic")
def _(g):
    g.line((4, 4.5), (11.5, 11), (8, 14.25), (8, 1.75), (11.5, 5), (4, 11.5), w=1.6)


@glyph("bluetooth-disabled-symbolic")
def _(g):
    GLYPHS["bluetooth-active-symbolic"](g); g.slash()


@glyph("computer-symbolic", "video-display-symbolic")
def _(g):
    g.box(1.75, 2.25, 14.25, 11, r=1)
    g.line((5, 14), (11, 14)); g.line((8, 11), (8, 14))


@glyph("drive-harddisk-symbolic")
def _(g):
    g.box(1.75, 4.5, 14.25, 11.5, r=1.5); g.lozenge(11.5, 8, 1.1); g.line((4, 8), (8, 8), w=1.2)


@glyph("media-removable-symbolic", "drive-removable-media-symbolic")
def _(g):
    g.box(4.25, 6, 11.75, 14.25, r=1); g.line((5.75, 6), (5.75, 1.75), (10.25, 1.75), (10.25, 6))
    g.line((7, 3.75), (7, 4.5), w=1.1); g.line((9, 3.75), (9, 4.5), w=1.1)


@glyph("camera-photo-symbolic")
def _(g):
    g.line((1.75, 5), (5, 5), (6.25, 3), (9.75, 3), (11, 5), (14.25, 5), (14.25, 13), (1.75, 13), closed=True)
    g.ring(8, 8.75, 2.6)


@glyph("input-keyboard-symbolic")
def _(g):
    g.box(1.25, 4, 14.75, 12, r=1)
    for x in (4, 6.66, 9.33, 12):
        g.lozenge(x, 6.75, 0.8)
    g.line((4.5, 9.5), (11.5, 9.5), w=1.2)


@glyph("mark-location-symbolic", "find-location-symbolic")
def _(g):
    g.curve((8, 14.5), ((5, 10.5), (3, 8.5), (3, 6.25)), ((3, 3.25), (5.25, 1.5), (8, 1.5)), w=1.5)
    g.curve((8, 14.5), ((11, 10.5), (13, 8.5), (13, 6.25)), ((13, 3.25), (10.75, 1.5), (8, 1.5)), w=1.5)
    g.lozenge(8, 6.25, 1.6)


@glyph("avatar-default-symbolic", "system-users-symbolic", "user-info-symbolic")
def _(g):
    g.ring(8, 5.25, 3)
    g.curve((2.5, 14.5), ((2.5, 10.5), (5, 9.25), (8, 9.25)), ((11, 9.25), (13.5, 10.5), (13.5, 14.5)))


@glyph("image-x-generic-symbolic", "image-symbolic")
def _(g):
    g.box(1.75, 2.75, 14.25, 13.25, r=1)
    g.line((2, 12), (6, 8), (9, 11), (11, 9), (14, 12))
    g.lozenge(10.5, 5.75, 1.3)


@glyph("text-x-generic-symbolic", "x-office-document-symbolic")
def _(g):
    sheet(g, 3.25, 1.75, 12.75, 14.25)
    for y in (6.5, 9, 11.5):
        g.line((5.5, y), (10.5 if y < 11 else 8.5, y), w=1.2)


@glyph("emblem-documents-symbolic", "folder-documents-symbolic")
def _(g):
    sheet(g, 3.25, 1.75, 12.75, 14.25); g.lys(8, 8.6, 0.55)


@glyph("emblem-shared-symbolic", "emblem-important-symbolic")
def _(g):
    g.lozenge(8, 8, 6)
    g.cut(lambda p: p.addPoly([skia.Point(8, 4.5), skia.Point(11.5, 8), skia.Point(8, 11.5), skia.Point(4.5, 8)], True))


@glyph("appointment-soon-symbolic", "alarm-symbolic", "preferences-system-time-symbolic")
def _(g):
    g.ring(8, 8, 6.25); g.line((8, 4.25), (8, 8), (10.75, 9.75))


@glyph("x-office-calendar-symbolic", "office-calendar-symbolic")
def _(g):
    g.box(1.75, 3, 14.25, 14.25, r=1); g.line((2, 6.5), (14, 6.5))
    g.line((5, 1.5), (5, 4.25)); g.line((11, 1.5), (11, 4.25)); g.lozenge(8, 10.25, 1.6)


def main():
    # the same glyphs in both dresses: they take the dress's ink from GTK
    for theme in ("Fleuret-Cour", "Fleuret-Garde"):
        d = os.path.join(OUT, theme, "symbolic", "actions")
        if os.path.isdir(d):
            for f in os.listdir(d):
                os.unlink(os.path.join(d, f))
        os.makedirs(d, exist_ok=True)
        for name, fn in GLYPHS.items():
            with open(os.path.join(d, name + ".svg"), "w") as f:
                f.write(make(fn).svg())
    print("wrote %d glyphs to each dress" % len(GLYPHS))


if __name__ == "__main__":
    main()
