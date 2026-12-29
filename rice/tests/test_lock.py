import json, os, subprocess, tempfile, time, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "hypr/scripts"


class Lock(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        for d in ("bin", "run", ".config/hypr", ".config/rice"):
            (self.home / d).mkdir(parents=True)
        self.log = self.home / "log"
        self.log.touch()
        self.env = {**os.environ, "HOME": str(self.home), "XDG_RUNTIME_DIR": str(self.home / "run"),
                    "PATH": f"{self.home}/bin:{os.environ['PATH']}"}
        self.env.pop("WAYLAND_DISPLAY", None)  # apply-idle must not touch the real hypridle
        self.fake("hyprlock", "exit 0")
        self.locked("false")

    def locked(self, now, monitors=("DP-1", "DP-2")):
        there = json.dumps([{"name": m} for m in monitors])
        (self.home / "bin/hyprctl").write_text(f"""#!/bin/sh
case "$*" in '-j locked') echo '{{"locked": {now}}}' ;; '-j monitors') echo '{there}' ;; esac
""")
        (self.home / "bin/hyprctl").chmod(0o755)

    def fake(self, name, does):
        f = self.home / "bin" / name
        f.write_text(f'#!/bin/sh\necho "{name} $*" >> "{self.log}"\n{does}\n')
        f.chmod(0o755)

    def started(self):
        return [line.split()[0] for line in self.log.read_text().splitlines()]

    def test_starts_hyprlock(self):
        subprocess.run([SCRIPTS / "lock"], check=True, env=self.env)
        self.assertEqual(self.started(), ["hyprlock"])

    def test_only_one_at_a_time(self):
        self.fake("hyprlock", "sleep 1")
        first = subprocess.Popen([SCRIPTS / "lock"], env=self.env)
        while not self.started():
            time.sleep(0.02)
        subprocess.run([SCRIPTS / "lock"], check=True, env=self.env)
        self.assertEqual(self.started(), ["hyprlock"])
        first.wait()

    def config(self, primary):
        """What hyprlock reads as its config, with this main monitor in the settings."""
        (self.home / ".config/rice/settings.json").write_text(json.dumps({"primary": primary}))
        subprocess.run([SCRIPTS / "apply-lock"], check=True, env=self.env)
        self.fake("hyprlock", f'[ "$1" = -c ] || set -- -c "$HOME/.config/hypr/hyprlock.conf"; cp "$2" "{self.home}/seen"')
        subprocess.run([SCRIPTS / "lock"], check=True, env=self.env)
        blocks = (self.home / "seen").read_text().split("\n}")
        found = {}
        for b in blocks:
            if "monitor =" in b:
                name = b.split(" {")[0].split()[-1]
                found.setdefault(name, set()).add(b.split("monitor =")[1].split("\n")[0].strip())
        return found

    def test_only_the_main_monitor_asks_for_the_password(self):
        found = self.config("DP-2")
        self.assertEqual(found.pop("background"), {""})
        self.assertEqual(found["input-field"], {"DP-2"})
        self.assertEqual(set.union(*found.values()), {"DP-2"})

    def test_every_monitor_asks_when_the_main_one_is_not_there(self):
        for primary in ("DP-9", "", None):
            self.assertEqual(set.union(*self.config(primary).values()), {""}, primary)

    def test_a_crash_does_not_leave_the_screen_without_a_locker(self):
        self.locked("true")
        self.fake("hyprlock", f'[ "$(wc -l < "{self.log}")" -ge 3 ] && exit 0; sleep 1.2; kill -ABRT $$')
        self.assertEqual(subprocess.run([SCRIPTS / "lock"], env=self.env, timeout=20).returncode, 0)
        self.assertEqual(len(self.started()), 3)

    def test_a_crash_after_the_password_does_not_lock_again(self):
        self.fake("hyprlock", "sleep 1.2; kill -ABRT $$")
        subprocess.run([SCRIPTS / "lock"], env=self.env, timeout=20)
        self.assertEqual(self.started(), ["hyprlock"])

    def test_gives_up_on_one_that_never_works(self):
        self.fake("hyprlock", "exit 1")
        self.assertEqual(subprocess.run([SCRIPTS / "lock"], env=self.env, timeout=20).returncode, 1)
        self.assertEqual(len(self.started()), 5)

    def test_hypridle_uses_it(self):
        (self.home / ".config/rice/settings.json").write_text(json.dumps({"lockAfter": 5}))
        subprocess.run([SCRIPTS / "apply-idle"], check=True, env=self.env)
        self.assertIn("lock_cmd = ~/.config/hypr/scripts/lock\n", (self.home / ".config/hypr/hypridle.conf").read_text())
        self.assertNotIn("suspend", (self.home / ".config/hypr/hypridle.conf").read_text())

    def test_the_watcher_of_the_shell_stays(self):
        """The shell runs a second hypridle, to see whether somebody is there."""
        (self.home / ".config/rice/settings.json").write_text("{}")
        runs = [subprocess.Popen(["hypridle", *words], executable="/usr/bin/tail", stdin=subprocess.PIPE) for words in ([], ["-q", "-c", "1"])]
        for p in runs:
            self.addCleanup(p.wait)
            self.addCleanup(p.kill)
            self.addCleanup(p.stdin.close)
        # the real pkill, but it only sees these two
        self.fake("pkill", f"""shift 2; for p in {runs[0].pid} {runs[1].pid}; do
  case " $* " in *" -f"*|*" -xf "*) got=$(tr '\\0' ' ' < /proc/$p/cmdline | sed 's/ $//') ;; *) got=hypridle ;; esac
  [ "$got" != hypridle ] || kill $p; done""")
        self.fake("setsid", "exit 0")
        subprocess.run([SCRIPTS / "apply-idle"], check=True, env={**self.env, "WAYLAND_DISPLAY": "none"})
        self.assertEqual(runs[0].wait(3), -15)
        self.assertIsNone(runs[1].poll(), "the watcher ended too")

    def test_sleep(self):
        (self.home / ".config/rice/settings.json").write_text(json.dumps({"suspendAfter": 30}))
        subprocess.run([SCRIPTS / "apply-idle"], check=True, env=self.env)
        self.assertIn("timeout = 1800\n    on-timeout = systemctl suspend\n", (self.home / ".config/hypr/hypridle.conf").read_text())


if __name__ == "__main__":
    unittest.main()
