#!/usr/bin/env python3
"""The choice of a VPN profile, with a stand-in for threadgate."""
import os, shutil, subprocess, tempfile, unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "hypr/scripts/vpn-profile"


@unittest.skipIf(not shutil.which("rg"), "missing: rg")
class VpnProfile(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.told = self.home / "told"
        tool = self.home / ".local/bin/threadgate"
        tool.parent.mkdir(parents=True)
        tool.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$HOME/told"; exit "$(cat "$HOME/code" 2>/dev/null || echo 0)"\n')
        tool.chmod(0o755)

    def file(self, name, text="[Interface]\nAddress = 10.0.0.2\n", at=1000):
        f = self.home / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
        os.utime(f, (at, at))
        return str(f)

    def choose(self, how, typed="\n"):
        return subprocess.run([str(SCRIPT), *how], input=typed, env={**os.environ, "HOME": str(self.home)}, capture_output=True, text=True, timeout=10)

    def said(self):
        return self.told.read_text().splitlines() if self.told.exists() else None

    def test_offers_wireguard_files_the_newest_first(self):
        old, new = self.file("old.conf"), self.file("Downloads/a b/pc.conf", at=2000)
        self.file("Downloads/other.conf", "[Section]\n", at=3000)
        r = self.choose(["new"], "1\n\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.said(), ["import", new])
        self.assertNotIn("other.conf", r.stderr)
        self.choose(["new"], "2\n\n")
        self.assertEqual(self.said(), ["import", old])

    def test_takes_a_typed_path(self):
        self.file("pc.conf")
        far = self.file("a/b/c/d/e/f/far.conf")
        for typed in (far, "~/a/b/c/d/e/f/far.conf"):
            self.choose(["new"], typed + "\n\n")
            self.assertEqual(self.said(), ["import", far])
            self.told.unlink()

    def test_takes_a_typed_path_when_it_finds_none(self):
        far = self.file("a/b/c/d/e/f/far.conf")
        self.assertIn("No WireGuard file", self.choose(["new"], far + "\n\n").stdout)
        self.assertEqual(self.said(), ["import", far])

    def test_nothing_chosen(self):
        self.choose(["new"])
        self.file("pc.conf")
        for typed in ("", "7\n", "nonsense\n"):
            self.choose(["new"], typed)
        self.assertIsNone(self.said())

    def test_replacing_wants_a_yes(self):
        f = self.file("pc.conf")
        for typed in ("1\n\n", "1\nn\n", "1\n"):
            self.choose(["replace"], typed)
            self.assertIsNone(self.said(), repr(typed))
        self.choose(["replace"], "1\ny\n\n")
        self.assertEqual(self.said(), ["import", "-replace", f])

    def test_failure_is_passed_on(self):
        self.file("pc.conf")
        (self.home / "code").write_text("3")
        self.assertEqual(self.choose(["new"], "1\n\n").returncode, 3)

    def test_wrong_use(self):
        self.assertEqual(self.choose([]).returncode, 2)
        self.assertIsNone(self.said())


if __name__ == "__main__":
    unittest.main()
