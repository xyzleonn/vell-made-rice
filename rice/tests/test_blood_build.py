#!/usr/bin/env python3
"""shell/build on a machine that has Blood but no downloaded packages yet."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Refuses to build before "pkg fetch", as Blood does with an empty package cache.
FAKE_BLOOD = """#!/bin/sh
case "$1" in
--version) echo "blood 0.0.23" ;;
pkg) [ "$2" = fetch ] && touch "$HOME/fetched" ;;
build)
    [ -e "$HOME/fetched" ] || { echo "run blood pkg fetch" >&2; exit 1; }
    while [ "$1" != -o ]; do shift; done
    printf '#!/bin/sh\\n' > "$2" && chmod +x "$2" ;;
esac
"""


@unittest.skipUnless(Path("/usr/local/share/rice/wgpu-native").exists(), "shell/build would ask for sudo")
class Build(unittest.TestCase):
    def test_packages_are_fetched_before_building(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            blood = home / ".local/blood/blood"
            blood.parent.mkdir(parents=True)
            blood.write_text(FAKE_BLOOD)
            blood.chmod(0o755)
            shutil.copy(ROOT / "shell/build", home / "build")
            run = subprocess.run(
                [str(home / "build"), "--no-install"],
                env={**os.environ, "HOME": tmp}, capture_output=True, text=True,
            )
            self.assertEqual(run.returncode, 0, run.stderr)


class Setup(unittest.TestCase):
    def test_a_shell_that_does_not_build_changes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            for name, body in {"sudo": 'exec "$@"', "pacman": ":"}.items():
                f = home / "bin" / name
                f.parent.mkdir(exist_ok=True)
                f.write_text(f"#!/bin/sh\n{body}\n")
                f.chmod(0o755)
            (home / "rice").mkdir()
            for name in ("setup", "packages.txt"):
                shutil.copy(ROOT / "rice" / name, home / "rice" / name)
            build = home / "shell/build"
            build.parent.mkdir()
            build.write_text("#!/bin/sh\nexit 1\n")
            build.chmod(0o755)
            run = subprocess.run(
                [str(home / "rice/setup")], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                env={"HOME": tmp, "PATH": f"{tmp}/bin:/usr/bin", "RICE_ETC_DIR": f"{tmp}/etc", "RICE_DRM_DIR": f"{tmp}/drm"},
            )
            self.assertNotEqual(run.returncode, 0)
            self.assertIn("shell could not be built", run.stderr)
            self.assertFalse((home / ".config").exists())


if __name__ == "__main__":
    unittest.main()
