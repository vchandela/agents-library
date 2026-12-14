"""scripts/test-edit-guard.py and scripts/fix-mode.py, on a small real git repo.

While fix mode is on, an edit that changes an existing test is refused; adding tests, new test
files, allowed paths and non-test files pass, and with fix mode off nothing is checked. All names
are placeholders.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUARD = ROOT / "scripts" / "test-edit-guard.py"
MODE = ROOT / "scripts" / "fix-mode.py"


class Rig:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        (self.repo / "tests").mkdir()
        self.test = self.repo / "tests" / "test_cart.py"
        self.test.write_text("def test_total():\n    assert total([2, 3]) == 5\n")
        self.code = self.repo / "cart.py"
        self.code.write_text("def total(xs):\n    return sum(xs)\n")

    def mode(self, *args):
        return subprocess.run([sys.executable, str(MODE), *args], cwd=self.repo, capture_output=True, text=True)

    def guard(self, tool, tool_input):
        event = {"tool_name": tool, "tool_input": tool_input}
        p = subprocess.run([sys.executable, str(GUARD)], input=json.dumps(event), capture_output=True, text=True)
        return p.returncode, p.stderr


WEAKEN = {"old_string": "assert total([2, 3]) == 5", "new_string": "assert total([2, 3]) >= 0"}
ADD = {"old_string": "assert total([2, 3]) == 5\n",
       "new_string": "assert total([2, 3]) == 5\n\n\ndef test_empty():\n    assert total([]) == 0\n"}


class FixModeOn(unittest.TestCase):
    def setUp(self):
        self.rig = Rig()
        self.assertEqual(self.rig.mode("on").returncode, 0)

    def test_weakening_an_existing_assert_is_refused(self):
        code, err = self.rig.guard("Edit", {"file_path": str(self.rig.test), **WEAKEN})
        self.assertEqual(code, 2)
        self.assertIn("Fix the code, not the test", err)

    def test_rewriting_an_existing_test_file_is_refused(self):
        self.assertEqual(self.rig.guard("Write", {"file_path": str(self.rig.test), "content": "def test_total():\n    pass\n"})[0], 2)

    def test_adding_a_test_and_keeping_the_old_text_passes(self):
        self.assertEqual(self.rig.guard("Edit", {"file_path": str(self.rig.test), **ADD})[0], 0)

    def test_a_new_test_file_passes(self):
        new = self.rig.repo / "tests" / "test_new.py"
        self.assertEqual(self.rig.guard("Write", {"file_path": str(new), "content": "def test_x():\n    assert 1\n"})[0], 0)

    def test_changing_the_code_passes(self):
        self.assertEqual(self.rig.guard("Edit", {"file_path": str(self.rig.code), "old_string": "sum(xs)", "new_string": "sum(xs or [])"})[0], 0)

    def test_an_allowed_test_may_change(self):
        self.rig.mode("allow", str(self.rig.test))
        self.assertEqual(self.rig.guard("Edit", {"file_path": str(self.rig.test), **WEAKEN})[0], 0)

    def test_the_state_lives_in_the_git_folder_and_is_never_committed(self):
        self.assertTrue((self.rig.repo / ".git" / "fix-mode.json").exists())
        self.assertNotIn("fix-mode", subprocess.run(["git", "status", "--porcelain"], cwd=self.rig.repo,
                                                    capture_output=True, text=True).stdout)


class FixModeOff(unittest.TestCase):
    def test_with_fix_mode_off_a_test_edit_passes(self):
        rig = Rig()
        rig.mode("on")
        rig.mode("off")
        self.assertEqual(rig.guard("Edit", {"file_path": str(rig.test), **WEAKEN})[0], 0)

    def test_a_checkout_that_never_turned_it_on_is_not_checked(self):
        rig = Rig()
        self.assertEqual(rig.guard("Edit", {"file_path": str(rig.test), **WEAKEN})[0], 0)


if __name__ == "__main__":
    unittest.main()
