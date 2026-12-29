#!/usr/bin/env python3
"""The bar as a whole: real windows on a headless Sway, with a stand-in for Hyprland."""
import json, os, subprocess, time, unittest
from pathlib import Path

from blood_shell import GROUND, SHELL, ShellTest, data, png, wait


class BloodBar(ShellTest):
    def test_bars_and_wallpaper(self):
        self.shot("bars")
        for left in (0, 1280):
            self.assertEqual(self.pixel(left + 200, 32), (0, 0, 0), "no bar")
            self.assertEqual(self.pixel(left + 200, 100), GROUND)
            self.assertFalse(self.active(2, left))
        self.settings.write_text('{"primary": "DP')
        time.sleep(1.5)
        self.assertEqual(self.pixel(200, 100), GROUND, "broken settings were used")
        self.assertTrue(self.active(1))
        self.repaint()

    def repaint(self, seconds=6):
        """Another wallpaper shows that the shell still draws and reads its files."""
        green = self.dir / "green.png"
        green.write_bytes(png((0, 255, 0)))
        self.wallpaper(green)
        self.assertTrue(wait(lambda: self.pixel(200, 100) == (0, 255, 0), seconds), "the new wallpaper does not come")

    def test_events(self):
        self.hypr.set(*data(active=3))
        self.hypr.send("workspacev2>>3,3")
        self.assertTrue(wait(lambda: self.active(3), 1.5))
        self.assertFalse(self.active(1))
        self.hypr.requests.clear()
        self.hypr.send(*["windowtitlev2>>1,a>>b, c"] * 100)
        time.sleep(1)
        self.assertGreater(self.hypr.requests.count("j/monitors"), 0)
        self.assertLessEqual(self.hypr.requests.count("j/monitors"), 3)
        # Hyprland drops the connection, but goes on
        self.hypr.set(*data(active=4))
        self.hypr.close_events()
        self.assertTrue(wait(lambda: self.active(4), 2), "no new connection")
        self.hypr.set(*data(active=2))
        self.hypr.send("workspacev2>>2,2")
        self.assertTrue(wait(lambda: self.active(2), 2), "the new connection is not read")
        self.hypr.close()
        self.assertEqual(self.bar.wait(5), 0)

    def test_orders(self):
        self.assertEqual(self.tell("launcher").returncode, 0)
        r = self.tell("launcher", "nonsense")
        self.assertEqual((r.returncode, "usage" in r.stderr), (2, True))
        # killed, it leaves its socket behind
        self.bar.kill()
        self.bar.wait(5)
        self.assertTrue((self.dir / "run/rice-shell.sock").exists())
        began = time.monotonic()
        self.assertEqual(self.tell("launcher").returncode, 1)
        self.assertLess(time.monotonic() - began, 1.2)
        again = self.start([str(SHELL)], self.bar_env)
        self.hypr.pid = again.pid
        self.assertTrue(wait(lambda: self.tell("launcher").returncode == 0), "a left-over socket is in the way")

    def test_calculator(self):
        self.assertEqual(json.loads(self.tell("calc", "2+3").stdout.splitlines()[0])["copy"], "5")

    def test_hyprland_does_not_answer(self):
        self.hypr.silent = True
        self.hypr.send("workspacev2>>3,3")
        time.sleep(1.5)
        self.repaint(20)  # every question takes a second to give up
        self.hypr.silent = False
        self.hypr.set(*data(active=3))
        self.hypr.send("workspacev2>>3,3")
        self.assertTrue(wait(lambda: self.active(3), 3))

    def test_helpers_end_with_the_bar(self):
        def programs():
            out = subprocess.run(["ps", "-o", "pid=,args=", "--ppid", str(self.bar.pid)], capture_output=True, text=True).stdout
            return dict(line.split(None, 1) for line in out.splitlines())
        self.assertTrue(wait(lambda: any("playerctl" in p for p in programs().values()) and (self.home / "helpers").exists()))
        there = programs()
        self.bar.terminate()
        self.bar.wait(5)
        self.assertTrue(wait(lambda: not [p for p in there if Path("/proc", p).exists()], 2), f"some are left of {there}")

    def test_title_that_is_not_utf8(self):
        self.hypr.set(*data(active=3, title="old \udcff program 🎵"))
        self.hypr.send("windowtitlev2>>1,old \udcff program", "workspacev2>>3,3")
        self.assertTrue(wait(lambda: self.active(3), 1.5))
        self.shot("broken-title")

    def told(self):
        return [w for w in self.log.read_text().splitlines() if not w.startswith("get-volume")] if self.log.exists() else []

    def test_mouse(self):
        time.sleep(1)
        self.mouse.click(117, 32)  # the third dot
        go = 'dispatch hl.dsp.focus({ workspace = 3, on_current_monitor = true })'
        self.assertTrue(wait(lambda: go in self.hypr.requests, 2), self.hypr.requests[-3:])
        self.mouse.click(1280 + 96, 32)
        self.assertTrue(wait(lambda: 'dispatch hl.dsp.focus({ monitor = "DP-2" })' in self.hypr.requests, 2))
        self.mouse.wheel(1051, 32, -1)  # the volume
        self.assertTrue(wait(lambda: any(w.endswith("5%+") for w in self.told()), 2), self.told())
        self.assertEqual(self.pixel(1051, 70), GROUND)
        self.mouse.click(1051, 32)
        self.assertTrue(wait(lambda: self.pixel(1051, 70) != GROUND, 3), "the volume does not open")

    def test_monitor_comes_and_goes(self):
        self.sway("output", "HEADLESS-2", "disable")
        self.hypr.set(*data(second=False))
        self.hypr.send("monitorremovedv2>>1,DP-2,x")
        time.sleep(1.5)
        self.assertIsNone(self.bar.poll(), "the bar ended")
        self.hypr.set(*data(active=2, second=False))
        self.hypr.send("workspacev2>>2,2")
        self.assertTrue(wait(lambda: self.active(2), 2), "the first bar stopped")
        self.sway("output", "HEADLESS-2", "enable")
        self.hypr.set(*data(active=2))
        self.hypr.send("monitoraddedv2>>1,DP-2,x")
        self.assertTrue(wait(lambda: self.active(1, 1280)), "no bar on the new monitor")
        self.assertTrue(self.active(2))

    def test_all_monitors_gone(self):
        self.sway("output", "*", "disable")
        self.hypr.set([], [], [])
        self.hypr.send("monitorremovedv2>>0,DP-1,x")
        time.sleep(1.5)
        self.assertIsNone(self.bar.poll(), "the bar ended")
        self.sway("output", "*", "enable")
        self.hypr.set(*data())
        self.hypr.send("monitoraddedv2>>0,DP-1,x")
        self.assertTrue(wait(lambda: self.active(1) and self.active(1, 1280)), "no bars after waking up")

    def test_one_bar_only_and_idle(self):
        second = subprocess.run([str(SHELL)], env=self.bar_env, capture_output=True, timeout=5)
        self.assertEqual(second.returncode, 3)
        time.sleep(1)
        before = self.ticks()
        time.sleep(4)
        used = (self.ticks() - before) / os.sysconf("SC_CLK_TCK") / 4
        self.assertLess(used, 0.05)

    def test_without_display(self):
        env = {k: v for k, v in self.bar_env.items() if k != "WAYLAND_DISPLAY"}
        self.assertEqual(subprocess.run([str(SHELL)], env=env, capture_output=True, timeout=5).returncode, 2)


class WithoutTools(BloodBar):
    tools = None

    def test_runs(self):
        time.sleep(4)
        self.assertIsNone(self.bar.poll())
        self.assertTrue(self.active(1))
        self.shot("without-tools")


for name in [n for n in dir(BloodBar) if n.startswith("test_")]:
    setattr(WithoutTools, name, None)  # only its own test

if __name__ == "__main__":
    unittest.main()
