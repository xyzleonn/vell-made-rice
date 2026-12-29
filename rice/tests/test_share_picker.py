import json, os, subprocess, tempfile, threading, unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "hypr/scripts/share-picker"
# stands in for rice-shell: reads the request JSON and answers through the pipe
RICE_SHELL = """#!/bin/bash
cp "$2" "$HOME/req.json"
[ -n "${ANSWER+x}" ] || exit 1
pipe=$(jq -r .pipe "$2")
(sleep 0.1; printf '%s\\n' "$ANSWER" > "$pipe") > /dev/null 2>&1 &
exit 0
"""


class SharePicker(unittest.TestCase):
    pid = os.getpid()  # of the shell that is asked

    def run_script(self, answer, *args, slurp="echo DP-1@10,20,300,200", shell=None):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            program = home / ".local/bin/rice-shell"
            program.parent.mkdir(parents=True)
            program.write_text(f"#!/bin/bash\n{shell}\n" if shell else RICE_SHELL)
            program.chmod(0o755)
            for name, body in {"pgrep": f"#!/bin/sh\necho {self.pid}\n", "slurp": f"#!/bin/sh\n{slurp}\n", "hyprland-share-picker": '#!/bin/sh\necho "[SELECTION]/old $*"\n'}.items():
                (home / name).write_text(body)
                (home / name).chmod(0o755)
            env = {"HOME": tmp, "XDG_RUNTIME_DIR": tmp, "PATH": f"{tmp}:/usr/bin", "XDPH_WINDOW_SHARING_LIST": "7[HC>]a b[HT>]c;d[HE>]9[HA>]",
                "XDPH_OUTPUT_SHARING_LIST": "4:DP-1:0:0:1:1;"} | ({} if answer is None else {"ANSWER": answer})
            out = subprocess.run([str(SCRIPT), *args], env=env, capture_output=True, text=True, timeout=10).stdout
            self.assertEqual(list(home.glob("rice-share-*")), [])
            self.req = json.loads((home / "req.json").read_text())
            return out

    def test_answers(self):
        self.assertEqual(self.run_script("/screen:DP-1"), "[SELECTION]/screen:DP-1\n")
        self.assertEqual((self.req["windows"], self.req["outputs"], self.req["allow"]), ("7[HC>]a b[HT>]c;d[HE>]9[HA>]", "4:DP-1:0:0:1:1;", False))
        self.assertEqual(self.run_script("r/window:7", "--allow-token"), "[SELECTION]r/window:7\n")
        self.assertIs(self.req["allow"], True)

    def test_area(self):
        self.assertEqual(self.run_script("r/area"), "[SELECTION]r/region:DP-1@10,20,300,200\n")
        self.assertEqual(self.run_script("/area", slurp="exit 1"), "")

    def test_cancel(self):
        self.assertEqual(self.run_script(""), "")

    def test_shell_dies_while_asking(self):
        """Nobody writes the answer then, and the app that wants to share must not wait for ever."""
        shell = subprocess.Popen(["sleep", "60"])
        self.addCleanup(shell.wait)
        self.addCleanup(shell.kill)
        self.pid = shell.pid
        threading.Timer(1, shell.kill).start()
        threading.Timer(1.1, shell.wait).start()
        self.assertEqual(self.run_script("", shell="cp \"$2\" \"$HOME/req.json\"; exit 0"), "")

    def test_without_shell(self):
        self.assertEqual(self.run_script(None, "--allow-token"), "[SELECTION]/old --allow-token\n")


if __name__ == "__main__":
    unittest.main()
