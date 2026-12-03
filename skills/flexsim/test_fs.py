"""Unit tests for the parts of fs.py that need no FlexSim. Run: python -I -X utf8 test_fs.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fs  # noqa: E402

OLD = "# UNITS time=s\n\n## Source1 (Source) at x=0.00 y=0.00 size=2x2\n## Queue1 (Queue) at x=5.00 y=-1.50 size=2x2\n"


class LayoutDiff(unittest.TestCase):
    def test_only_added_is_ok(self):
        new = OLD + "## Sink1 (Sink) at x=9.00 y=0.00 size=2x2\n"
        self.assertEqual(fs.layout_diff(OLD, new), ([], [], ["Sink1"]))

    def test_removed_and_moved(self):
        new = "## Queue1 (Queue) at x=6.00 y=-1.50 size=2x2\n"
        self.assertEqual(fs.layout_diff(OLD, new), (["Source1"], ["Queue1"], []))


class Settings(unittest.TestCase):
    def read(self, env):
        """Settings that fs.py sees in a fresh Python with this environment."""
        code = "import fs, json; print(json.dumps([fs.EXE, fs.WORK, fs.DEFAULT_JOBS]))"
        r = subprocess.run([sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {HERE!r}); {code}"],
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_config_file_then_env_var(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = os.path.join(d, "config.json")
            json.dump({"flexsim_exe": "C:/fs/flexsim.exe", "work_dir": "C:/fswork", "jobs": 3}, open(cfg, "w"))
            env = {k: v for k, v in os.environ.items() if not k.startswith("FLEXSIM_")}
            env["FLEXSIM_CONFIG"] = cfg
            self.assertEqual(self.read(env), ["C:/fs/flexsim.exe", "C:/fswork", 3])
            env["FLEXSIM_JOBS"] = "9"  # the environment variable wins
            self.assertEqual(self.read(env)[2], 9)

    def test_seed_list(self):
        self.assertEqual(fs.seed_list("1-3,7"), [1, 2, 3, 7])


if __name__ == "__main__":
    unittest.main()
