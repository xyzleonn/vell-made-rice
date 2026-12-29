"""What the tests of the shell share: a headless Sway with two monitors, a stand-in for Hyprland, a mouse."""
import json, os, shutil, struct, subprocess, tempfile, time, unittest, zlib
from pathlib import Path

from fake_hyprland import FakeHyprland
from fake_mouse import FakeMouse

REPO = Path(__file__).resolve().parents[2]
SHELL = REPO / "shell/out/rice-shell"
MISSING = [t for t in ("sway", "swaymsg", "grim") if not shutil.which(t)] + ([] if SHELL.exists() else ["shell/out/rice-shell"])
GROUND = (0x33, 0x55, 0x77)
# Stand-ins for the system's tools. wpctl keeps a log of what it was told.
TOOLS = {
    "wpctl": """echo "$@" >> "$HOME/wpctl.log"; [ "$1" = get-volume ] && echo "Volume: 0.45"; exit 0""",
    "nmcli": """[ "$1" = monitor ] && echo $$ >> "$HOME/helpers" && exec sleep 60; echo "wifi:connected:Home"; echo "ethernet:unavailable:" """,
    "bluetoothctl": """[ "$1" = show ] && echo "Powered: yes" || echo "Device 00:11 Mouse" """,
    "pactl": """[ "$1" = subscribe ] || exit 0; echo $$ >> "$HOME/helpers"; exec sleep 60""",
}
CONFIG = """output HEADLESS-1 resolution 1280xHEIGHT position 0 0
output HEADLESS-2 resolution 1280xHEIGHT position 1280 0
seat * hide_cursor 1
"""


def data(active=1, title="Editor", second=True):
    """What Hyprland answers. `active` is the workspace shown on the first monitor, 1 to 5."""
    names = ["DP-1", "DP-2"][:2 if second else 1]
    shown = [active, 6]
    monitors = [{"id": i, "name": n, "focused": i == 0, "activeWorkspace": {"id": shown[i], "name": str(shown[i])}} for i, n in enumerate(names)]
    spaces = [{"id": shown[i], "name": str(shown[i]), "monitor": n, "monitorID": i, "windows": 1} for i, n in enumerate(names)]
    clients = [{"title": title, "class": "x", "monitor": 0, "workspace": {"id": active, "name": str(active)}, "focusHistoryID": 0, "mapped": True, "hidden": False}]
    return monitors, spaces, clients


def png(color, wide=64, high=40):
    """A picture of one color."""
    def part(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    rows = (b"\0" + bytes(color) * wide) * high
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", wide, high, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(rows)) + part(b"IEND", b"")


def wait(check, seconds=8):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if check():
            return True
        time.sleep(0.1)
    return False


@unittest.skipIf(MISSING, "missing: " + ", ".join(MISSING))
class ShellTest(unittest.TestCase):
    tools = TOOLS
    height = 300
    prefix = "rice-bar-"

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix=self.prefix))
        self.addCleanup(shutil.rmtree, self.dir, True)
        run = self.dir / "run"
        run.mkdir(mode=0o700)
        self.home = home = self.dir / "home"
        (home / ".local/state/rice").mkdir(parents=True)
        self.settings = home / ".config/rice/settings.json"
        self.settings.parent.mkdir(parents=True)
        ground = self.dir / "ground.png"
        ground.write_bytes(png(GROUND))
        self.wallpaper(ground)
        (self.dir / "sway").write_text(CONFIG.replace("HEIGHT", str(self.height)))
        env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY", "SWAYSOCK")}
        env.update(XDG_RUNTIME_DIR=str(run), WLR_BACKENDS="headless", WLR_RENDERER="pixman", WLR_LIBINPUT_NO_DEVICES="1", WLR_HEADLESS_OUTPUTS="2")
        env["DBUS_SESSION_BUS_ADDRESS"] = f"unix:path={run}/bus"   # never the real one: the shell takes a name there
        env.setdefault("XDG_CACHE_HOME", str(Path.home() / ".cache"))
        soft = sorted(Path("/usr/share/vulkan/icd.d").glob("lvp*.json"))
        if soft:
            env["VK_DRIVER_FILES"] = env["VK_ICD_FILENAMES"] = str(soft[0])  # the first one counts, and the desktop may have set it
        self.start(["sway", "-c", str(self.dir / "sway")], env)
        self.assertTrue(wait(lambda: list(run.glob("sway-ipc*")) and [p for p in run.glob("wayland-*") if p.suffix != ".lock"]), "Sway did not start")
        env["SWAYSOCK"] = str(next(run.glob("sway-ipc*")))
        env["WAYLAND_DISPLAY"] = next(p.name for p in run.glob("wayland-*") if p.suffix != ".lock")
        self.env = env
        self.mouse = FakeMouse(str(run / env["WAYLAND_DISPLAY"]), 2560, self.height)
        self.addCleanup(self.mouse.close)
        self.hypr = FakeHyprland(run / "hypr/test")
        self.addCleanup(self.hypr.close)
        self.hypr.outputs = self.outputs
        self.sway("focus", "output", "HEADLESS-1")
        self.hypr.set(*data())
        self.bin, self.log = self.dir / "bin", home / "wpctl.log"
        self.bin.mkdir()
        for name, text in (self.tools or {}).items():
            (self.bin / name).write_text("#!/bin/sh\n" + text + "\n")
            (self.bin / name).chmod(0o755)
        path = f"{self.bin}:{env['PATH']}" if self.tools else str(self.bin)
        self.bar_env = {**env, "HOME": str(home), "XDG_DATA_HOME": env.get("XDG_DATA_HOME", str(Path.home() / ".local/share")), "HYPRLAND_INSTANCE_SIGNATURE": "test", "PATH": path}
        self.prepare()
        self.bar = self.start([str(SHELL)], self.bar_env)
        self.hypr.pid = self.bar.pid
        self.assertTrue(wait(lambda: self.active(1) and self.active(1, 1280)), "no bar on both monitors")
        self.assertTrue(wait(lambda: self.pixel(600, 200) == GROUND and self.pixel(1880, 200) == GROUND), "no wallpaper")

    def outputs(self):
        """The monitor of each output: 0 on the left, 1 on the right. Sway may announce the right one first."""
        got = subprocess.run(["swaymsg", "-r", "-t", "get_outputs"], env=self.env, capture_output=True, text=True).stdout
        return [o["rect"]["x"] // 1280 for o in json.loads(got) if o["active"]]

    def prepare(self):
        """For what a test needs before the shell starts."""

    def start(self, command, env):
        # rice/test runs in the background, where INT is ignored and would stay so
        p = subprocess.Popen(["/usr/bin/env", "--default-signal=INT", *command], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        def end():
            p.terminate()
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
        self.addCleanup(end)
        return p

    def wallpaper(self, picture):
        """The same one everywhere, without the widgets that would cover it."""
        self.settings.write_text(json.dumps({"primary": "DP-1", "wallpapers": {"DP-1": str(picture)},
                                             "desktopWidgets": {n: "off" for n in ("DP-1", "DP-2", "HEADLESS-1", "HEADLESS-2")}}))

    def pixel(self, x, y):
        got = subprocess.run(["grim", "-t", "ppm", "-g", f"{x},{y} 1x1", "-"], env=self.env, capture_output=True).stdout
        return tuple(got[-3:])

    def active(self, n, left=0):
        """Is workspace n the active one? Then it is a pill of 18 pixels, the others are dots of 7."""
        middle = left + 70 + (n - 1) * 21
        return all(min(self.pixel(middle + x, 32)) > 200 for x in (-7, 0, 7))

    def sway(self, *words):
        subprocess.run(["swaymsg", *words], env=self.env, check=True, capture_output=True)

    def shot(self, name):
        if os.environ.get("RICE_SHOTS"):
            subprocess.run(["grim", str(Path(os.environ["RICE_SHOTS"]) / f"{name}.png")], env=self.env, check=True)

    def children(self):
        """What the shell has started, without the programs that run as long as it does."""
        out = subprocess.run(["ps", "-o", "args=", "--ppid", str(self.bar.pid)], capture_output=True, text=True).stdout
        return [c for c in out.splitlines() if not any(w in c for w in ("nmcli", "pactl", "playerctl --follow", "gdbus monitor", "hypridle", "sleep 60", "tail -n0", "<defunct>"))]

    def ticks(self):
        f = Path(f"/proc/{self.bar.pid}/stat").read_text().rsplit(")", 1)[1].split()
        return int(f[11]) + int(f[12])

    def tell(self, *words):
        return subprocess.run([str(SHELL), *words], env=self.bar_env, capture_output=True, text=True, timeout=5)
