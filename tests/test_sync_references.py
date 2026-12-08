"""scripts/sync_references.py: copies the shared references each skill needs into its folder.

A skill can also keep reference files of its own, which have no copy under the root
references/ folder (marketing's register.md and standard.md). A sync must refresh the
shared copies and leave those files alone; on 8 Dec 2026 every sync deleted them.

Each test builds a small library in a temporary folder with the real scripts and runs it.
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def make_library(tmp: Path) -> Path:
    (tmp / "scripts").mkdir()
    for name in ("sync_references.py", "refgraph.py"):
        shutil.copy2(ROOT / "scripts" / name, tmp / "scripts" / name)
    (tmp / "references").mkdir()
    (tmp / "references" / "core.md").write_text("# Core\n")
    (tmp / "references" / "old.md").write_text("# Old\n")
    skill = tmp / "skills" / "demo"
    (skill / "references").mkdir(parents=True)
    (skill / "SKILL.md").write_text("Apply `references/core.md`. Read `references/own.md`.\n")
    (skill / "references" / "own.md").write_text("# The skill's own file\n")
    (skill / "references" / "core.md").write_text("# Stale copy\n")
    (skill / "references" / "old.md").write_text("# Old\n")
    return skill


def run(tmp: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(tmp / "scripts" / "sync_references.py"), *args],
                          capture_output=True, text=True, cwd=tmp)


class SyncReferences(unittest.TestCase):
    def test_sync_keeps_a_skills_own_file_refreshes_copies_and_drops_unneeded_copies(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            skill = make_library(tmp)
            result = run(tmp)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual((skill / "references" / "own.md").read_text(), "# The skill's own file\n")
            self.assertEqual((skill / "references" / "core.md").read_text(), "# Core\n")
            self.assertFalse((skill / "references" / "old.md").exists())

    def test_check_does_not_call_a_skills_own_file_extra(self):
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            make_library(tmp)
            run(tmp)
            result = run(tmp, "--check")
            self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
