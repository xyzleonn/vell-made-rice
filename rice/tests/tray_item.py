#!/usr/bin/env python3
"""A program with a tray icon, for test_blood_tray.py. Writes down what the tray asks of it.
tray_item.py LOG [menu-only]"""
import sys

import gi
gi.require_version("Gio", "2.0")
from gi.repository import Gio, GLib

LOG, MENU_ONLY = sys.argv[1], "menu-only" in sys.argv
ABOUT = """<node><interface name="org.kde.StatusNotifierItem">
<method name="Activate"><arg type="i" direction="in"/><arg type="i" direction="in"/></method>
<method name="SecondaryActivate"><arg type="i" direction="in"/><arg type="i" direction="in"/></method>
<method name="Scroll"><arg type="i" direction="in"/><arg type="s" direction="in"/></method>
<property name="Id" type="s" access="read"/><property name="Title" type="s" access="read"/><property name="Status" type="s" access="read"/>
<property name="IconPixmap" type="a(iiay)" access="read"/><property name="Menu" type="o" access="read"/>
<signal name="NewStatus"><arg type="s"/></signal></interface>
<interface name="com.canonical.dbusmenu">
<method name="AboutToShow"><arg type="i" direction="in"/><arg type="b" direction="out"/></method>
<method name="GetLayout"><arg type="i" direction="in"/><arg type="i" direction="in"/><arg type="as" direction="in"/><arg type="u" direction="out"/><arg type="(ia{sv}av)" direction="out"/></method>
<method name="Event"><arg type="i" direction="in"/><arg type="s" direction="in"/><arg type="v" direction="in"/><arg type="u" direction="in"/></method>
</interface></node>"""
state = {"status": "Active"}


def log(*words):
    with open(LOG, "a") as f:
        f.write(" ".join(map(str, words)) + "\n")


def node(number, props, children=()):
    return GLib.Variant("(ia{sv}av)", (number, props, list(children)))


def text(s):
    return GLib.Variant("s", s)


def layout():
    return node(0, {"children-display": text("submenu")}, [
        node(1, {"label": text("_Open")}),
        node(2, {"type": text("separator")}),
        node(3, {"label": text("Status"), "children-display": text("submenu")}, [
            node(4, {"label": text("Online"), "toggle-type": text("radio"), "toggle-state": GLib.Variant("i", 1)}),
            node(5, {"label": text("Away"), "toggle-type": text("radio"), "toggle-state": GLib.Variant("i", 0)})]),
        node(6, {"label": text("Not now"), "enabled": GLib.Variant("b", False)}),
        node(7, {"label": text("Quit")})])


def call(bus, sender, path, interface, member, args, back):
    args = args.unpack()
    if member == "GetLayout":
        back.return_value(GLib.Variant.new_tuple(GLib.Variant("u", 1), layout()))
    elif member == "AboutToShow":
        back.return_value(GLib.Variant("(b)", (False,)))
    elif member == "Activate" and MENU_ONLY:
        back.return_dbus_error("org.freedesktop.DBus.Error.UnknownMethod", "only a menu")
    else:
        log(member, *args)
        back.return_value(None)
        if member == "SecondaryActivate":
            state["status"] = "Passive"
            bus.emit_signal(None, path, interface, "NewStatus", GLib.Variant("(s)", ("Passive",)))


def get(bus, sender, path, interface, name):
    # a green square, alpha first
    return {"Id": text("test"), "Title": text("Test"), "Status": text(state["status"]), "Menu": GLib.Variant("o", "/Menu"),
            "IconPixmap": GLib.Variant("a(iiay)", [(24, 24, bytes([255, 0, 200, 0]) * 24 * 24)])}[name]


def register(bus, name, owner):
    bus.call_sync(name, "/StatusNotifierWatcher", name, "RegisterStatusNotifierItem", GLib.Variant("(s)", ("/StatusNotifierItem",)), None, 0, 3000, None)
    log("registered")


bus = Gio.bus_get_sync(Gio.BusType.SESSION)
item, menu = Gio.DBusNodeInfo.new_for_xml(ABOUT).interfaces
bus.register_object("/StatusNotifierItem", item, call, get, None)
bus.register_object("/Menu", menu, call, None, None)
Gio.bus_watch_name_on_connection(bus, "org.kde.StatusNotifierWatcher", 0, register, None)
GLib.MainLoop().run()
