#!/usr/bin/env python3
"""The settings page of the graphics card against a stand-in for the LACT service: no test touches the real card."""
import json, os, socket, subprocess, threading, time, unittest

from blood_shell import GROUND, SHELL, ShellTest, wait

LESS, COOL = (950, 480), (947, 533)


class FakeLact:
    """Speaks LACT's protocol: a line of JSON each way. A change only stays once it is confirmed."""
    def __init__(self, path):
        self.path, self.log, self.config, self.pending, self.refuse = path, [], None, None, False
        self.socket = socket.socket(socket.AF_UNIX)
        self.socket.bind(path)
        self.socket.listen(8)
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        while True:
            try:
                c, _ = self.socket.accept()
            except OSError:
                return
            threading.Thread(target=self.talk, args=(c,), daemon=True).start()

    def talk(self, c):
        with c, c.makefile("rw") as f:
            for line in f:
                f.write(json.dumps(self.answer(json.loads(line))) + "\n")
                f.flush()

    def answer(self, order):
        what, args = order["command"], order.get("args", {})
        self.log.append(what)
        ok = lambda data=None: {"status": "ok", "data": data}
        if what == "list_devices":
            return ok([{"id": "card0", "name": "Test RTX", "device_type": "Dedicated"}])
        if what == "device_stats":
            c = self.config or {}
            fan = {"control_enabled": c.get("fan_control_enabled", False), "pwm_current": 76, "speed_current": 998}
            if s := c.get("fan_control_settings"):
                fan |= {"control_mode": s["mode"], "static_speed": s["static_speed"], "curve": s["curve"]}
            return ok({"fan": fan, "clockspeed": {"gpu_clockspeed": 1725}, "vram": {"total": 8 << 30, "used": 3 << 30}, "busy_percent": 42,
                       "power": {"current": 87.4, "cap_current": c.get("power_cap") or 220.0, "cap_max": 240.0, "cap_min": 100.0, "cap_default": 220.0},
                       "temps": {"GPU": {"current": 61.0, "crit": 98.0}}})
        if what == "get_gpu_config":
            return ok(self.config)
        if what == "set_gpu_config" and not self.refuse:
            self.pending = args["config"]
            return ok(5)
        if what == "confirm_pending_config" and self.pending is not None:
            self.config, self.pending = self.pending, None
            return ok()
        return {"status": "error", "data": {"description": "no"}}


class BloodGraphics(ShellTest):
    height = 800
    prefix = "rice-graphics-"

    def prepare(self):
        self.lact = FakeLact(str(self.dir / "lact.sock"))
        self.addCleanup(self.lact.socket.close)
        self.bar_env["RICE_LACT"] = self.lact.path

    def card(self, *words):
        return subprocess.run([str(SHELL), "card", *words], env=self.bar_env, capture_output=True, text=True)

    def open(self):
        self.assertEqual(self.tell("settings graphics").returncode, 0)
        self.assertTrue(wait(lambda: self.pixel(640, 400) != GROUND, 3), "no window")
        self.assertTrue(wait(lambda: "device_stats" in self.lact.log, 3), "the card was not read")
        time.sleep(0.8)

    def test_page_shows_and_changes_the_card(self):
        self.open()
        self.shot("graphics")
        self.mouse.click(*LESS)
        self.assertTrue(wait(lambda: (self.lact.config or {}).get("power_cap") == 210.0, 4), self.lact.log)
        self.mouse.click(*COOL)
        self.assertTrue(wait(lambda: self.lact.config.get("fan_control_enabled"), 4), self.lact.log)
        self.assertEqual(self.lact.config["power_cap"], 210.0, "the fan has undone the limit")
        self.assertEqual(self.lact.config["fan_control_settings"]["curve"]["80"], 1.0)
        time.sleep(2.5)
        self.shot("graphics-changed")

    def test_quick_clicks_end_at_the_last_one_even_if_the_window_closes(self):
        self.open()
        for _ in range(4):
            self.mouse.click(*LESS)
        self.tell("close")
        self.assertTrue(wait(lambda: (self.lact.config or {}).get("power_cap") == 180.0, 5), self.lact.config)

    def test_orders_on_the_command_line(self):
        self.assertEqual(self.card("power", "300").returncode, 2)
        self.assertEqual(self.card("power", "0").returncode, 2)
        self.assertEqual(self.card("fan", "off").returncode, 2)
        self.assertNotIn("set_gpu_config", self.lact.log)
        self.assertEqual(self.card("power", "150").stdout, "ok\n")
        self.assertEqual(self.card("power", "default").returncode, 0)
        self.assertIsNone(self.lact.config["power_cap"])
        self.lact.refuse = True
        self.assertEqual(self.card("power", "150").returncode, 1)

    def test_without_the_service(self):
        self.lact.socket.close()
        os.unlink(self.lact.path)
        self.assertEqual(self.card().returncode, 1)
        self.assertEqual(self.tell("settings graphics").returncode, 0)
        time.sleep(1.5)
        self.shot("graphics-none")
        self.assertIsNone(self.bar.poll())


if __name__ == "__main__":
    unittest.main()
