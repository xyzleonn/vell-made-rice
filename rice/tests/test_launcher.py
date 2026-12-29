import json, os, subprocess, tempfile, unittest
from pathlib import Path

CONF = Path(__file__).resolve().parents[2]
SCRIPTS = CONF / "hypr/scripts"


class Home(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("XDG_")} | {"HOME": str(self.home)}

    def run_script(self, *args, **env):
        return subprocess.run(list(map(str, [SCRIPTS / args[0], *args[1:]])), env=self.env | env, capture_output=True, text=True, timeout=30)


class Small(Home):
    def test_emoji(self):
        found = {e["text"]: e for e in json.loads(self.run_script("emoji").stdout)}
        self.assertEqual(found["❤\ufe0f"]["name"], "Red heart")
        self.assertIn("laugh", found["😂"]["words"])
        self.assertIn("Germany", found["🇩🇪"]["name"])
        self.assertTrue({"→", "ä", "€", "🚀"} <= found.keys())


if __name__ == "__main__":
    unittest.main()
