#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""A small GTK 4 window showing the widgets a theme has to get right.

    GTK_THEME=Fleuret-Cour python3 theme/preview.py [--shot out.png]

With --shot it renders itself to a PNG and quits (needs a display; use
xvfb-run on a headless box)."""

import sys

import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, GLib, Graphene  # noqa: E402

SHOT = sys.argv[sys.argv.index("--shot") + 1] if "--shot" in sys.argv else None


def build(app):
    win = Gtk.ApplicationWindow(application=app, title="Fleuret")
    win.set_default_size(820, 560)
    hb = Gtk.HeaderBar()
    t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    tl = Gtk.Label(label="Salon de compagnie")
    tl.add_css_class("title")
    sl = Gtk.Label(label="la beauté est une force")
    sl.add_css_class("subtitle")
    t.append(tl)
    t.append(sl)
    hb.set_title_widget(t)
    b = Gtk.Button(label="Enregistrer")
    b.add_css_class("suggested-action")
    hb.pack_end(b)
    hb.pack_start(Gtk.Button(icon_name="go-previous-symbolic"))
    mb = Gtk.MenuButton(icon_name="open-menu-symbolic")
    hb.pack_end(mb)
    win.set_titlebar(hb)

    paned = Gtk.Box()
    side = Gtk.ListBox()
    side.add_css_class("navigation-sidebar")
    for n in ("Le salon", "La bibliothèque", "Le cabinet", "La garde-robe", "L'orangerie"):
        side.append(Gtk.Label(label=n, xalign=0, margin_start=8, margin_top=6, margin_bottom=6))
    side.select_row(side.get_row_at_index(1))
    side.set_size_request(200, -1)
    paned.append(side)

    main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_start=24,
                   margin_end=24, margin_top=20, margin_bottom=20, hexpand=True)
    h = Gtk.Label(label="Table d'appartement", xalign=0)
    h.add_css_class("title-2")
    main.append(h)
    e = Gtk.Entry(text="Meissonnier inv.")
    main.append(e)
    row = Gtk.Box(spacing=12)
    c1 = Gtk.CheckButton(label="Dorure", active=True)
    c2 = Gtk.CheckButton(label="Marqueterie")
    r1 = Gtk.CheckButton(label="Cour", active=True)
    r2 = Gtk.CheckButton(label="Garde", group=r1)
    sw = Gtk.Switch(active=True)
    for w in (c1, c2, r1, r2, sw):
        row.append(w)
    main.append(row)
    sc = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
    sc.set_value(62)
    main.append(sc)
    pb = Gtk.ProgressBar(fraction=0.45)
    main.append(pb)
    bb = Gtk.Box(spacing=8)
    bb.append(Gtk.Button(label="Annuler"))
    d = Gtk.Button(label="Supprimer")
    d.add_css_class("destructive-action")
    bb.append(d)
    s = Gtk.Button(label="Valider")
    s.add_css_class("suggested-action")
    bb.append(s)
    tb = Gtk.ToggleButton(label="Bascule", active=True)
    bb.append(tb)
    main.append(bb)
    lst = Gtk.ListBox()
    lst.add_css_class("boxed-list")
    for n in ("Console d'applique", "Commode en tombeau", "Bergère à oreilles"):
        lst.append(Gtk.Label(label=n, xalign=0, margin_start=10, margin_top=8, margin_bottom=8))
    lst.select_row(lst.get_row_at_index(0))
    fr = Gtk.Frame()
    fr.set_child(lst)
    main.append(fr)
    nb = Gtk.Notebook()
    for n in ("Planche I", "Planche II", "Planche III"):
        nb.append_page(Gtk.Label(label=n, margin_top=10, margin_bottom=10), Gtk.Label(label=n))
    main.append(nb)
    paned.append(main)
    win.set_child(paned)
    win.present()

    if SHOT:
        def snap():
            paint = Gtk.WidgetPaintable.new(win)
            w, hgt = win.get_width(), win.get_height()
            snapshot = Gtk.Snapshot()
            paint.snapshot(snapshot, w, hgt)
            node = snapshot.to_node()
            renderer = win.get_native().get_renderer()
            tex = renderer.render_texture(node, Graphene.Rect().init(0, 0, w, hgt))
            tex.save_to_png(SHOT)
            app.quit()
            return False
        GLib.timeout_add(1200, snap)


app = Gtk.Application(application_id="org.fleuret.preview")
app.connect("activate", build)
app.run([])
