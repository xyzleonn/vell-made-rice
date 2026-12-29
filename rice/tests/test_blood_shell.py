#!/usr/bin/env python3
"""scripts/blood-shell and scripts/restart-shell, with stand-ins for the programs they start."""
import os, re, subprocess, tempfile, time, unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "hypr/scripts"


class BloodShell(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.bin = self.home / "bin"
        self.env = {**os.environ, "HOME": tmp.name, "XDG_RUNTIME_DIR": tmp.name, "PATH": f"{self.bin}:{os.environ['PATH']}"}
        self.program("bin/notify-send", 'echo "$@" >> "$HOME/told"')

    def program(self, path, text):
        f = self.home / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"#!/bin/sh\n{text}\n")
        f.chmod(0o755)

    def bar(self, end):
        self.program(".local/bin/rice-shell", f'echo x >> "$HOME/starts"\n{end}')

    def lines(self, name):
        f = self.home / name
        return f.read_text().splitlines() if f.exists() else []

    def run_it(self):
        subprocess.run([str(SCRIPTS / "blood-shell")], env=self.env, timeout=15)
        return len(self.lines("starts")), len(self.lines("told"))

    def test_normal_end(self):
        for end in ("exit 0", "exit 3", "kill -TERM $$"):
            (self.home / "starts").unlink(missing_ok=True)
            self.bar(end)
            self.assertEqual(self.run_it(), (1, 0), end)

    def test_crash_loop(self):
        self.bar("exit 1")
        self.assertEqual(self.run_it(), (5, 1))
        self.assertNotIn("rm ", self.lines("told")[0])  # there is no other bar

    def test_starts_again_after_a_crash(self):
        self.bar('[ "$(wc -l < "$HOME/starts")" -ge 3 ] && exit 0; kill -SEGV $$')
        self.assertEqual(self.run_it(), (3, 0))

    def test_missing(self):
        self.assertEqual(self.run_it(), (0, 1))

    def test_restart(self):
        self.program("bin/qs", '[ "$1" = list ] && { echo "[]"; exit; }; echo "qs" >> "$HOME/qs"')
        self.program("bin/pkill", 'echo "$@" >> "$HOME/killed"; exit 1')
        self.program("bin/mako", 'echo x >> "$HOME/mako"')
        restart = [str(SCRIPTS / "restart-shell")]
        self.bar("exit 0")
        subprocess.run(restart, env=self.env, timeout=10)
        time.sleep(0.3)
        self.assertEqual(self.lines("qs"), [])  # Blood shell runs without Quickshell
        self.assertEqual(self.lines("starts"), ["x"])
        self.assertEqual(self.lines("mako"), ["x"])
        self.assertEqual(self.lines("told"), [])

    def keys(self):
        """The commands behind the described keys of hyprland.lua, as sh gets them."""
        config = (SCRIPTS.parent / "hyprland.lua").read_text()
        start = dict(re.findall(r'^local (\w+)\s*= "(.*?)"', config, re.M))
        found = {}
        for line in config.splitlines():
            if m := re.match(r'run\(mod \.\. "[^"]*",\s*(.*),\s*"([^"]*: [^"]*)"\)', line):
                parts = m.group(1).split(" .. ")
                if all(p[0] == '"' or p in start for p in parts):
                    found[m.group(2)] = "".join(p[1:-1] if p[0] == '"' else start[p] for p in parts)
        return found

    def press(self, command, end):
        """What was asked of the old and the new shell. `end` is how rice-shell ends, None if there is none."""
        for f in ("old", "new"):
            (self.home / f).unlink(missing_ok=True)
        self.program("bin/qs", 'echo "qs $*" >> "$HOME/old"')
        self.program(".config/hypr/scripts/screenshot", 'echo "screenshot $*" >> "$HOME/old"')
        if end:
            self.program(".local/bin/rice-shell", f'echo "$@" >> "$HOME/new"\n{end}')
        else:
            (self.home / ".local/bin/rice-shell").unlink(missing_ok=True)
        subprocess.run(["sh", "-c", command], env=self.env, timeout=5, stderr=subprocess.DEVNULL)
        return self.lines("old"), self.lines("new")

    def test_keys_of_the_panels(self):
        """Every desktop keybind talks directly to rice-shell."""
        keys = self.keys()
        for name, new in (
                ("Apps: Launch an app", "launcher"),
                ("Apps: Search files", "launcher files"),
                ("Desktop: Dashboard", "quick"),
                ("Desktop: Settings", "settings"),
                ("Desktop: This overview", "settings shortcuts"),
                ("Desktop: Pick wallpaper", "settings wallpaper"),
                ("Desktop: Random wallpaper", "wallpaper random"),
                ("Desktop: Night light", "night"),
                ("Desktop: Keep awake", "awake"),
                ("Desktop: Switch sound output", "output"),
                ("Session: Lock, sleep, reboot, power off", "quick"),
                ("Tools: Clipboard history", "clipboard"),
                ("Tools: Emoji and symbols", "launcher emoji"),
                ("Tools: More screenshots", "shots"),
                ("Workspaces: Overview", "overview")):
            self.assertEqual(self.press(keys[name], "exit 0"), ([], [new]), name)

    def test_keys_of_screenshots(self):
        """A screenshot that failed is not taken a second time by the old script."""
        keys = self.keys()
        for name, mode in (("Tools: Copy screen area", "copy"), ("Tools: Copy text from the screen", "text")):
            for end, asked, new in (("exit 0", [], [f"shot {mode}"]), ("exit 1", [], [f"shot {mode}"]), (None, [f"screenshot {mode}"], [])):
                self.assertEqual(self.press(keys[name], end), (asked, new), (name, end))


if __name__ == "__main__":
    unittest.main()
