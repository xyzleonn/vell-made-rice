#!/usr/bin/env python3
"""The launcher finds settings and actions and ends apps. Everything that would touch this machine is a
stand-in that only writes down what it was told; `kill` touches nothing but what the test has started."""
import os, shutil, subprocess, time, unittest

from blood_shell import GROUND, TOOLS, ShellTest, data, wait

MISSING = [t for t in ("wtype",) if not shutil.which(t)]
LOG = """echo "$(basename "$0") $*" >> "$HOME/told" """

PROBE = f"probe{os.getpid()}"     # its own name: tests that run at the same time see each other's


@unittest.skipIf(MISSING, "missing: " + ", ".join(MISSING))
class BloodSpotlight(ShellTest):
    height = 800
    prefix = "rice-spotlight-"
    tools = {
        **TOOLS,
        **{name: LOG for name in ("systemctl", "loginctl", "hyprshutdown", "makoctl", "notify-send")},
        "fd": "exit 0",
        "kill": """echo "kill $*" >> "$HOME/told"
for p in "$@"; do case "$p" in -*) ;; *) grep -qx "$p" "$HOME/mine" || exit 1 ;; esac; done
exec /usr/bin/kill "$@" """,
    }

    def prepare(self):
        program = self.dir / PROBE
        shutil.copy("/usr/bin/sleep", program)
        self.probe = self.start([str(program), "300"], self.env)
        (self.home / "mine").write_text(f"{self.probe.pid}\n")
        monitors, spaces, clients = data()
        clients.append({"address": "0xabc1", "class": PROBE, "title": "Probe", "pid": self.probe.pid, "workspace": {"id": 1, "name": "1"}, "focusHistoryID": 5})
        self.hypr.set(monitors, spaces, clients)

    def is_open(self):
        return self.pixel(640, 180) != GROUND

    def search(self, *words):
        """Opens the launcher and types. One process for all: a new keyboard may lose its first keys."""
        self.assertEqual(self.tell("launcher").returncode, 0)
        self.assertTrue(wait(self.is_open, 3), "no launcher")
        self.keys(*words)

    def keys(self, *words):
        subprocess.run(["wtype", "-s", "400", "-d", "25", *words], env={**self.env, "LC_ALL": "C.UTF-8"}, check=True, timeout=20)

    def told(self):
        """What the stand-ins heard. The bar asks some of them by itself."""
        log = self.home / "told"
        lines = log.read_text().splitlines() if log.exists() else []
        return [l for l in lines if l.startswith(("systemctl", "loginctl", "hyprshutdown", "kill", "makoctl mode -t"))]

    def gone(self):
        return wait(lambda: not self.is_open(), 3)

    def test_a_setting_opens_its_page(self):
        self.search("schatten", "-s", "300")
        self.shot("spotlight-setting")
        self.keys("-k", "Return")
        self.assertTrue(wait(lambda: self.pixel(300, 400) != GROUND, 3), "no settings")
        time.sleep(0.8)
        self.shot("spotlight-settings-page")

    def test_actions(self):
        self.search("sperren", "-s", "200", "-k", "Return")
        self.assertTrue(wait(lambda: self.told() == ["loginctl lock-session"], 3), self.told())
        self.assertTrue(self.gone())
        self.search("nicht st", "-s", "200", "-k", "Return")
        self.assertTrue(wait(lambda: self.told()[1:] == ["makoctl mode -t do-not-disturb"], 3), self.told())
        self.search("taskmanager", "-s", "200", "-k", "Return")
        self.assertTrue(wait(lambda: self.pixel(640, 700) != GROUND, 3), "no task manager")

    def test_restart_wants_a_second_enter(self):
        self.search("neustart", "-s", "300", "-P", "Return", "-s", "1500", "-p", "Return")   # held
        self.shot("spotlight-sure")
        self.assertTrue(self.is_open())
        time.sleep(0.6)
        self.assertEqual(self.told(), [])
        self.keys("-k", "Return")
        self.assertTrue(wait(lambda: self.told() == ["hyprshutdown -t Rebooting --post-cmd systemctl reboot"], 4), self.told())

    def test_quit_asks_the_window_to_close(self):
        self.search(f"beende {PROBE}", "-s", "1200")
        self.shot("spotlight-quit")
        self.keys("-k", "Return")
        close = 'dispatch hl.dsp.window.close({ window = "address:0xabc1" })'
        self.assertTrue(wait(lambda: close in self.hypr.requests, 4), self.hypr.requests[-4:])
        self.assertEqual(self.told(), [])
        self.assertIsNone(self.probe.poll())

    def test_kill_ends_it_at_once(self):
        self.search(f"kill {PROBE}", "-s", "1200", "-k", "Return", "-s", "700")
        self.shot("spotlight-kill")
        self.assertEqual(self.told(), [])
        self.keys("-k", "Return")
        self.assertTrue(wait(lambda: self.probe.poll() is not None, 5), "still there")
        self.assertEqual(self.told(), [f"kill -KILL -- {self.probe.pid}"])
        self.assertTrue(wait(lambda: not self.children(), 3), self.children())

    def test_nothing_of_the_system_is_offered(self):
        self.search("kill pipewire", "-s", "1200", "-k", "Return", "-s", "700", "-k", "Return", "-s", "300")
        self.shot("spotlight-system")
        self.assertEqual(self.told(), [])


if __name__ == "__main__":
    unittest.main()
