#!/usr/bin/python3
# SPDX-License-Identifier: GPL-3.0-or-later
# A program that asks for a place in the tray and offers a menu, for the
# session test: a tick, a rule, a menu within the menu. It speaks the
# StatusNotifierItem and dbusmenu protocols by hand so the test needs no
# tray library in the image.
from gi.repository import Gio, GLib

ITEM = """<node><interface name="org.kde.StatusNotifierItem">
<property name="Category" type="s" access="read"/><property name="Id" type="s" access="read"/>
<property name="Title" type="s" access="read"/><property name="Status" type="s" access="read"/>
<property name="IconName" type="s" access="read"/><property name="ItemIsMenu" type="b" access="read"/>
<property name="Menu" type="o" access="read"/>
<method name="Activate"><arg type="i" direction="in"/><arg type="i" direction="in"/></method>
<method name="SecondaryActivate"><arg type="i" direction="in"/><arg type="i" direction="in"/></method>
<method name="ContextMenu"><arg type="i" direction="in"/><arg type="i" direction="in"/></method>
<method name="Scroll"><arg type="i" direction="in"/><arg type="s" direction="in"/></method>
<signal name="NewIcon"/><signal name="NewStatus"><arg type="s"/></signal>
</interface></node>"""
MENU = """<node><interface name="com.canonical.dbusmenu">
<property name="Version" type="u" access="read"/><property name="Status" type="s" access="read"/>
<property name="TextDirection" type="s" access="read"/><property name="IconThemePath" type="as" access="read"/>
<method name="GetLayout"><arg type="i" direction="in"/><arg type="i" direction="in"/><arg type="as" direction="in"/>
<arg type="u" direction="out"/><arg type="(ia{sv}av)" direction="out"/></method>
<method name="GetGroupProperties"><arg type="ai" direction="in"/><arg type="as" direction="in"/><arg type="a(ia{sv})" direction="out"/></method>
<method name="GetProperty"><arg type="i" direction="in"/><arg type="s" direction="in"/><arg type="v" direction="out"/></method>
<method name="Event"><arg type="i" direction="in"/><arg type="s" direction="in"/><arg type="v" direction="in"/><arg type="u" direction="in"/></method>
<method name="EventGroup"><arg type="a(isvu)" direction="in"/><arg type="ai" direction="out"/></method>
<method name="AboutToShow"><arg type="i" direction="in"/><arg type="b" direction="out"/></method>
<method name="AboutToShowGroup"><arg type="ai" direction="in"/><arg type="ai" direction="out"/><arg type="ai" direction="out"/></method>
<signal name="ItemsPropertiesUpdated"><arg type="a(ia{sv})"/><arg type="a(ias)"/></signal>
<signal name="LayoutUpdated"><arg type="u"/><arg type="i"/></signal>
</interface></node>"""

V = GLib.Variant
PROPS = {
    0: {"children-display": V("s", "submenu")},
    1: {"label": V("s", "_Ouvrir la fenêtre")},
    2: {"label": V("s", "Au démarrage"), "toggle-type": V("s", "checkmark"), "toggle-state": V("i", 1)},
    3: {"label": V("s", "Indisponible"), "enabled": V("b", False)},
    4: {"type": V("s", "separator")},
    5: {"label": V("s", "Davantage"), "children-display": V("s", "submenu")},
    6: {"label": V("s", "À propos")},
    7: {"label": V("s", "Quitter")},
}
KIDS = {0: [1, 2, 3, 4, 5, 7], 5: [6]}


def layout(i, depth):
    kids = [] if depth == 0 else [layout(k, depth - 1) for k in KIDS.get(i, [])]
    return V("(ia{sv}av)", (i, PROPS[i], kids))


def item_get(conn, sender, path, iface, name):
    return {"Category": V("s", "ApplicationStatus"), "Id": V("s", "fleuret-test"), "Title": V("s", "Essai"),
            "Status": V("s", "Active"), "IconName": V("s", "preferences-system"), "ItemIsMenu": V("b", False),
            "Menu": V("o", "/MenuBar")}[name]


def menu_get(conn, sender, path, iface, name):
    return {"Version": V("u", 3), "Status": V("s", "normal"), "TextDirection": V("s", "ltr"),
            "IconThemePath": V("as", [])}[name]


def menu_call(conn, sender, path, iface, method, args, inv):
    a = args.unpack()
    if method == "GetLayout":
        depth = a[1] if a[1] >= 0 else 9
        kids = [] if depth == 0 else [layout(k, depth - 1) for k in KIDS.get(a[0], [])]
        inv.return_value(V("(u(ia{sv}av))", (1, (a[0], PROPS[a[0]], kids))))
    elif method == "GetGroupProperties":
        inv.return_value(V("(a(ia{sv}))", ([(i, PROPS[i]) for i in (a[0] or PROPS) if i in PROPS],)))
    elif method == "GetProperty":
        inv.return_value(V("(v)", (PROPS[a[0]][a[1]],)))
    elif method == "Event":
        print("tray-item: %s on %d" % (a[1], a[0]), flush=True)
        inv.return_value(None)
        if a[0] == 7 and a[1] == "clicked":
            loop.quit()
    elif method == "EventGroup":
        inv.return_value(V("(ai)", ([],)))
    elif method == "AboutToShow":
        inv.return_value(V("(b)", (False,)))
    elif method == "AboutToShowGroup":
        inv.return_value(V("(aiai)", ([], [])))


def item_call(conn, sender, path, iface, method, args, inv):
    inv.return_value(None)


bus = Gio.bus_get_sync(Gio.BusType.SESSION)
bus.register_object("/StatusNotifierItem", Gio.DBusNodeInfo.new_for_xml(ITEM).interfaces[0], item_call, item_get, None)
bus.register_object("/MenuBar", Gio.DBusNodeInfo.new_for_xml(MENU).interfaces[0], menu_call, menu_get, None)
try:
    bus.call_sync("org.kde.StatusNotifierWatcher", "/StatusNotifierWatcher", "org.kde.StatusNotifierWatcher",
                  "RegisterStatusNotifierItem", V("(s)", (bus.get_unique_name(),)), None, 0, -1, None)
except GLib.Error as e:
    print("tray-item: no tray to ask (%s)" % e.message, flush=True)
loop = GLib.MainLoop()
loop.run()
