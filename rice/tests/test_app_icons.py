"""The tiles of hypr/scripts/app-icons in the style glow, in a home of their own."""
import json, os, shutil, subprocess, tempfile, unittest
from pathlib import Path

CONF = Path(__file__).resolve().parents[2]
SCRIPT, DRAWINGS = CONF / "hypr/scripts/app-icons", CONF / "rice/glow-icons"
LOGO = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">%s</svg>'


@unittest.skipUnless(shutil.which("magick") and shutil.which("rsvg-convert"), "needs imagemagick and librsvg")
class AppIcons(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home, self.data = Path(tmp.name) / "home", Path(tmp.name) / "share"
        for f in ("icons/hicolor/scalable/apps", "pixmaps", "applications"):
            (self.data / f).mkdir(parents=True)
        self.home.mkdir()

    def app(self, icon, name, body='<path fill="#d02020" d="M32 2 62 62H2z"/>'):
        file = Path(icon) if icon.startswith("/") else self.data / f"icons/hicolor/scalable/apps/{icon}.svg"
        file.write_text(LOGO % body)
        (self.data / f"applications/{name}.desktop").write_text(f"[Desktop Entry]\nType=Application\nName={name}\nIcon={icon}\nExec=true\n")

    def make(self):
        env = {k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "XDG_DATA_HOME")} | {"HOME": str(self.home), "XDG_DATA_DIRS": str(self.data)}
        r = subprocess.run([str(SCRIPT)], env=env, capture_output=True, text=True, check=True)
        self.theme = self.home / ".local/share/icons/RiceApps"
        return int(r.stdout)

    def color(self, file, x, y):
        return tuple(subprocess.run(["magick", file, "-crop", f"1x1+{x}+{y}", "+repage", "-depth", "8", "rgba:-"], capture_output=True, check=True).stdout)

    def test_glow(self):
        path = str(self.data / "pixmaps/vell-tile.svg")
        self.app("star", "star")
        self.app("firefox", "firefox")
        self.app(path, "path")
        self.app("full", "full", '<path fill="#2040d0" d="M0 0h64v64H0z"/>')
        self.assertEqual(self.make(), 4)
        apps = self.theme / "256x256/apps"
        for name in ("star", "firefox", "full"):
            self.assertEqual(self.color(apps / f"{name}.png", 12, 12)[3], 0, name)  # all have the same corners
        r, g, b, _ = self.color(apps / "star.png", 128, 150)
        self.assertGreater(r, g + 100)  # its own logo
        r, g, b, _ = self.color(apps / "star.png", 128, 236)
        self.assertGreater(r, g + 20)  # and the light of its color
        self.assertGreater(self.color(apps / "full.png", 40, 128)[2], 150)  # a picture fills the tile
        orange = [self.color(apps / "firefox.png", x, 128) for x in range(50, 206, 2)]
        self.assertTrue(any(r > 200 and 90 < g < 180 and b < 110 for r, g, b, _ in orange))  # the drawing, not the red logo
        # an app that names a file: found by that name, drawn by the file's own
        made = json.loads((self.theme / "paths.json").read_text())
        self.assertEqual(list(made), [path])
        self.assertGreater(min(self.color(made[path], 92, 110)[:3]), 200)
        self.assertEqual(self.make(), 0)  # nothing new
        (self.data / "applications/star.desktop").unlink()
        self.make()
        self.assertFalse((apps / "star.png").exists())

    def test_drawings_are_up_to_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            for f in ("make.py", "lucide.json"):
                shutil.copy(DRAWINGS / f, tmp)
            subprocess.run(["python3", "-B", Path(tmp) / "make.py"], check=True)
            self.assertEqual({f.name: f.read_text() for f in Path(tmp).glob("*.svg")}, {f.name: f.read_text() for f in DRAWINGS.glob("*.svg")})


if __name__ == "__main__":
    unittest.main()
