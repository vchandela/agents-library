"""scripts/stale-docs-check.py on a small real git repo.

A `git push` whose diff removes a name from the code (a function, a flag, a default value) is
refused while a doc the diff did not touch still mentions that name, unless a pushed commit carries a
"Docs:" trailer saying the docs were checked. All names are placeholders.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "stale-docs-check.py"


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout


class Rig:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "work"
        origin = Path(self.tmp.name) / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
        subprocess.run(["git", "clone", "-q", str(origin), str(self.repo)], check=True, capture_output=True)
        for k, v in (("user.email", "a@b.c"), ("user.name", "t")):
            git(self.repo, "config", k, v)
        git(self.repo, "checkout", "-q", "-b", "main")
        (self.repo / "tool.py").write_text('def query(grafana="control_plane"):\n    return grafana\n')
        (self.repo / "README.md").write_text("`query` uses grafana=control_plane when you leave it out.\n")
        (self.repo / "other.md").write_text("Unrelated notes.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "start")
        git(self.repo, "push", "-q", "origin", "main")
        git(self.repo, "checkout", "-q", "-b", "feature")

    def commit(self, files, message):
        for name, text in files.items():
            (self.repo / name).write_text(text)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", message)

    def push(self):
        event = {"tool_name": "Bash", "tool_input": {"command": "git push -u origin feature"}, "cwd": str(self.repo)}
        p = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event), text=True, capture_output=True)
        return p.returncode, p.stderr


DROP_DEFAULT = {"tool.py": "def query(grafana):\n    return grafana\n"}


class StaleDocs(unittest.TestCase):
    def test_removing_a_default_that_a_doc_still_names_is_refused(self):
        rig = Rig()
        rig.commit(DROP_DEFAULT, "tool: grafana is required")
        code, err = rig.push()
        self.assertEqual(code, 2)
        self.assertIn("README.md", err)
        self.assertIn("control_plane", err)

    def test_updating_the_doc_in_the_same_push_passes(self):
        rig = Rig()
        rig.commit({**DROP_DEFAULT, "README.md": "`query` needs grafana=; a call without it is refused.\n"}, "tool: grafana is required")
        self.assertEqual(rig.push()[0], 0)

    def test_a_docs_trailer_passes(self):
        rig = Rig()
        rig.commit(DROP_DEFAULT, "tool: grafana is required\n\nDocs: README.md keeps the old default for v1 users, checked")
        self.assertEqual(rig.push()[0], 0)

    def test_a_change_that_removes_no_name_passes(self):
        rig = Rig()
        rig.commit({"tool.py": 'def query(grafana="control_plane"):\n    return grafana  # same\n'}, "comment")
        self.assertEqual(rig.push()[0], 0)

    def test_a_name_no_doc_mentions_passes(self):
        rig = Rig()
        rig.commit({"tool.py": 'def query(grafana="control_plane"):\n    return grafana\n\n\ndef helper_x():\n    pass\n'}, "add")
        rig.commit({"tool.py": 'def query(grafana="control_plane"):\n    return grafana\n'}, "drop helper_x")
        self.assertEqual(rig.push()[0], 0)

    def test_any_other_command_passes(self):
        rig = Rig()
        event = {"tool_name": "Bash", "tool_input": {"command": "git status"}, "cwd": str(rig.repo)}
        p = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event), text=True, capture_output=True)
        self.assertEqual(p.returncode, 0)


if __name__ == "__main__":
    unittest.main()
