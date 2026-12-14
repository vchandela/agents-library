"""The two untangle helpers in skills/improve-codebase/scripts, run on a small real git repo.

co-change.py must count pairs of files changed in the same commit across folders, skip sweeping
commits, and leave out pairs that changed together only once. skeleton.py must print each source
file's classes and functions without their bodies. All names are placeholders.
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "improve-codebase" / "scripts"


def git(repo, *args):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, env=env)


def commit(repo, files, message):
    for name in files:
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(path.read_text() + "x\n" if path.exists() else "def f():\n    return 1\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


class TheCoChangeCount(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        git(self.repo, "init", "-q")

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, *args):
        p = subprocess.run([sys.executable, str(SCRIPTS / "co-change.py"), *args], cwd=self.repo,
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout.splitlines()

    def test_files_in_two_folders_changed_together_three_times_are_listed_with_their_counts(self):
        for i in range(3):
            commit(self.repo, ["check/report.py", "monitor/probe.py"], f"pair {i}")
        commit(self.repo, ["check/report.py"], "alone")
        self.assertEqual(self.run_script(), ["3 4 3 check/report.py <-> monitor/probe.py"])

    def test_a_pair_seen_once_and_a_sweeping_commit_are_left_out(self):
        commit(self.repo, ["a/one.py", "b/two.py"], "once")
        commit(self.repo, [f"c/f{i}.py" for i in range(13)] + ["a/one.py", "b/two.py"], "sweep")
        self.assertEqual(self.run_script(), [])

    def test_pairs_in_the_same_folder_show_only_when_asked(self):
        for i in range(2):
            commit(self.repo, ["app/views.py", "app/urls.py"], f"same {i}")
        self.assertEqual(self.run_script(), [])
        self.assertEqual(self.run_script("--same-folder"), ["2 2 2 app/urls.py <-> app/views.py"])


class TheSkeleton(unittest.TestCase):
    def test_a_python_file_shows_its_class_and_functions_without_bodies(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "shop.py"
            src.write_text("class Cart:\n    def add(self, item):\n        secret_body = 1\n\nasync def pay(cart):\n    return 2\n")
            p = subprocess.run([sys.executable, str(SCRIPTS / "skeleton.py"), tmp], cwd=tmp,
                               capture_output=True, text=True)
        self.assertIn("shop.py (6 lines)", p.stdout)
        self.assertIn("1: class Cart", p.stdout)
        self.assertIn("2: def add(self, item)", p.stdout)
        self.assertIn("5: async def pay(cart)", p.stdout)
        self.assertNotIn("secret_body", p.stdout)

    def test_a_typescript_file_shows_its_declaration_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "api.ts").write_text("export function list(): Item[] {\n  return [];\n}\ninterface Item { id: string }\n")
            p = subprocess.run([sys.executable, str(SCRIPTS / "skeleton.py"), tmp], cwd=tmp,
                               capture_output=True, text=True)
        self.assertIn("1: export function list(): Item[] {", p.stdout)
        self.assertIn("4: interface Item { id: string }", p.stdout)
        self.assertNotIn("return []", p.stdout)


if __name__ == "__main__":
    unittest.main()
