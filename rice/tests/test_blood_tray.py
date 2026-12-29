#!/usr/bin/env python3
"""The system tray on a bus of its own, with a program that has an icon and a menu."""
import subprocess, sys, time, unittest
from pathlib import Path

from blood_shell import GROUND, ShellTest, wait

ITEM = Path(__file__).with_name("tray_item.py")
RIGHT, MIDDLE = 0x111, 0x112
BOX = 52 + 12 + 8 + 20      # the first row of the box
READY = subprocess.run([sys.executable, "-c", "import gi; gi.require_version('Gio', '2.0'); from gi.repository import Gio"], capture_output=True).returncode == 0


@unittest.skipUnless(READY, "needs python-gobject")
class BloodTray(ShellTest):
    height = 800
    prefix = "rice-tray-"

    def prepare(self):
        self.bus = self.bus_start()
        self.told = self.dir / "told"
        self.told.write_text("")

    def bus_start(self):
        p = self.start(["dbus-daemon", "--session", "--nofork", f"--address={self.env['DBUS_SESSION_BUS_ADDRESS']}"], self.env)
        self.assertTrue(wait(lambda: Path(self.env["DBUS_SESSION_BUS_ADDRESS"].split("=", 1)[1]).exists()), "no bus")
        return p

    def item(self, *words):
        """Starts the program and finds the arrow that opens the box: the first thing on the right half."""
        time.sleep(0.5)
        self.before = self.left()
        p = self.start([sys.executable, str(ITEM), str(self.told), *words], self.env)
        self.assertTrue(wait(lambda: self.arrow()), "no arrow")
        return p

    def left(self):
        """The first light column on the right half of the bar."""
        rows = subprocess.run(["grim", "-t", "ppm", "-g", "900,26 370x12", "-"], env=self.env, capture_output=True).stdout[-370 * 12 * 3:]
        lit = [i // 3 % 370 for i in range(0, len(rows), 3) if min(rows[i:i + 3]) > 120]
        return 900 + min(lit) if lit else 1270

    def arrow(self):
        x = self.left()
        return x + 5 if x < self.before - 20 else None

    def open_box(self):
        x = self.arrow()
        self.mouse.click(x, 32)
        self.assertTrue(wait(lambda: self.pixel(x - 24, 90) != GROUND), "no box")
        time.sleep(0.6)
        return x

    def shut(self, x):
        return wait(lambda: self.pixel(x - 24, 90) == GROUND)

    def said(self, line):
        return wait(lambda: line in self.told.read_text())

    def open_menu(self, button=RIGHT):
        """The menu takes the box's place. It is wider."""
        x = self.open_box()
        self.mouse.click(x, BOX, button)
        self.assertTrue(wait(lambda: self.pixel(x - 60, 90) != GROUND), "no menu")
        time.sleep(0.6)
        return x

    def test_box_menu_and_end(self):
        p = self.item()
        x = self.open_box()
        self.shot("tray-box")
        r, g, b = self.pixel(x, BOX)
        self.assertTrue(r == g == b and r > 120, "the green icon is gray here")
        self.mouse.wheel(x, BOX, 1)
        self.assertTrue(self.said("Scroll 120 vertical"))
        self.assertNotEqual(self.pixel(x - 24, 90), GROUND, "the wheel closes the box")
        self.mouse.click(x, BOX)
        self.assertTrue(self.said("Activate "))
        self.assertTrue(self.shut(x), "the box stays")
        x = self.open_menu()
        self.shot("tray-menu")
        # Status, then Away in the submenu: 52 + 12 + 8, rows of 34, lines of 9
        self.mouse.click(x, 72 + 34 + 9 + 17)
        time.sleep(0.6)
        self.shot("tray-submenu")
        self.mouse.click(x, 72 + 34 + 9 + 34 + 17)
        self.assertTrue(self.said("Event 5 clicked"))
        self.assertTrue(self.shut(x), "the menu stays")
        for open_it in (self.open_menu, self.open_box):
            open_it()
            self.assertEqual(self.tell("close").returncode, 0)
            self.assertTrue(self.shut(x), "an order does not close it")
        self.open_box()
        p.kill()
        self.assertTrue(self.shut(x), "an empty box stays")
        self.assertTrue(wait(lambda: not self.arrow()), "the arrow without any program")

    def test_menu_only_passive_and_a_new_bus(self):
        self.item("menu-only")
        x = self.open_menu(0x110)      # a plain click: there is nothing else it could do
        self.mouse.click(300, 500)    # beside it
        self.assertTrue(self.shut(x))
        self.open_box()
        self.mouse.click(x, BOX, MIDDLE)
        self.assertTrue(self.said("SecondaryActivate "))
        self.assertTrue(wait(lambda: not self.arrow()), "a passive one is shown")
        self.bus.kill()
        self.bus.wait()
        self.bus_start()
        self.assertTrue(wait(lambda: subprocess.run(["busctl", f"--address={self.env['DBUS_SESSION_BUS_ADDRESS']}", "status", "org.kde.StatusNotifierWatcher"], capture_output=True).returncode == 0, 12), "not back after the bus has gone")
        self.item()

    def test_a_shell_that_starts_later_gets_the_icons(self):
        self.item()
        self.bar.kill()
        self.bar.wait()
        self.told.write_text("")
        self.bar = self.start([str(__import__("blood_shell").SHELL)], self.bar_env)
        self.hypr.pid = self.bar.pid
        self.assertTrue(self.said("registered"))
        self.assertTrue(wait(lambda: self.arrow()), "no arrow after a restart")


if __name__ == "__main__":
    unittest.main()
