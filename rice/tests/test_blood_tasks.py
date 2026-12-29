#!/usr/bin/env python3
"""The task manager as a whole. It sees the real processes of this machine, so `kill` is a stand-in
that only touches what the test has started."""
import os, shutil, subprocess, time, unittest

from blood_shell import GROUND, TOOLS, ShellTest, data, wait

MISSING = [t for t in ("wtype",) if not shutil.which(t)]
QUIT, FORCE = (788, 685), (906, 685)
FIRST = (600, 238)     # the first row

PROBE = f"probe{os.getpid()}"     # its own name: tests that run at the same time see each other's


@unittest.skipIf(MISSING, "missing: " + ", ".join(MISSING))
class BloodTasks(ShellTest):
    height = 800
    prefix = "rice-tasks-"
    tools = {
        **TOOLS,
        "kill": """echo "$@" >> "$HOME/kill.log"
for p in "$@"; do case "$p" in -*) ;; *) grep -qx "$p" "$HOME/mine" || exit 1 ;; esac; done
exec /usr/bin/kill "$@" """,
        "nvidia-smi": """case "$1" in
  pmon) printf '# gpu pid type sm mem enc dec jpg ofa fb ccpm command\\n# Idx # C/G %% %% %% %% %% %% MB MB name\\n    0 %s G 31 3 - - - - 205 0 x\\n' "$(cat "$HOME/mine")" ;;
  *) echo 42 ;;
esac""",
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
        return self.pixel(640, 150) != GROUND

    def open(self):
        self.assertEqual(self.tell("tasks").returncode, 0)
        self.assertTrue(wait(self.is_open, 3), "no panel")
        time.sleep(1.8)    # two readings

    def type(self, *words):
        subprocess.run(["wtype", *words], env=self.bar_env, check=True)
        time.sleep(0.3)

    def killed(self):
        log = self.home / "kill.log"
        return log.read_text().splitlines() if log.exists() else []

    def closes(self):
        return [r for r in self.hypr.requests if "window.close" in r]

    def choose_probe(self):
        self.open()
        self.type(PROBE)
        self.mouse.click(*FIRST)
        time.sleep(0.4)

    def test_shows_the_machine_and_closes_again(self):
        self.open()
        self.shot("tasks")
        self.mouse.click(780, 204)     # RAM
        time.sleep(0.4)
        self.shot("tasks-memory")
        self.type("-k", "Down", "-k", "Return")
        self.shot("tasks-open")
        self.type("-k", "Escape")
        self.assertTrue(wait(lambda: not self.is_open(), 3))
        time.sleep(0.5)
        self.assertEqual([c for c in self.children() if " load" in c], [], "it measures on after closing")

    def test_a_click_on_the_dashboard_opens_it(self):
        self.assertEqual(self.tell("quick").returncode, 0)
        self.assertTrue(wait(lambda: self.pixel(200, 300) != GROUND, 3))
        time.sleep(0.8)
        self.shot("tasks-dashboard")
        self.mouse.click(200, 253)     # CPU; no Wi-Fi and no sound here
        self.assertTrue(wait(self.is_open, 3), "no task manager")
        self.assertTrue(wait(lambda: self.pixel(200, 300) == GROUND, 3), "the dashboard is still there")

    def test_quit_asks_the_window_to_close(self):
        self.choose_probe()
        self.shot("tasks-chosen")
        self.mouse.click(*QUIT)
        self.assertTrue(wait(lambda: self.closes() == ['dispatch hl.dsp.window.close({ window = "address:0xabc1" })'], 4), self.closes())
        self.assertEqual(self.killed(), [])
        self.assertIsNone(self.probe.poll())

    def test_force_quit_wants_a_second_click(self):
        self.choose_probe()
        self.mouse.click(*FORCE)
        self.mouse.click(*FORCE)       # a double click
        time.sleep(0.7)
        self.shot("tasks-sure")
        self.assertEqual(self.killed(), [])
        self.mouse.click(*FORCE)
        self.assertTrue(wait(lambda: self.probe.poll() is not None, 5), "still there")
        self.assertEqual(self.killed(), [f"-KILL -- {self.probe.pid}"])
        self.assertEqual(self.closes(), [])

    def test_the_system_cannot_be_ended(self):
        self.open()
        self.type("systemd")
        self.mouse.click(*FIRST)
        time.sleep(0.3)
        self.shot("tasks-system")
        for place in (QUIT, FORCE, FORCE):
            self.mouse.click(*place)
            time.sleep(0.6)
        self.assertEqual((self.killed(), self.closes()), ([], []))


if __name__ == "__main__":
    unittest.main()
