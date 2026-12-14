"""scripts/memory-index-guard.py, run the way Claude Code runs a PreToolUse hook.

The memory index (MEMORY.md in the auto-memory folder) is loaded into every session, but only its
first 200 lines or 25,000 bytes. The guard refuses an edit that would push it past a smaller
limit, or that adds an index line over 200 characters, and refuses a shell write to it, since a
shell write cannot be checked. Every test runs the real script with HOME in a temporary folder.
All names are placeholders.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "memory-index-guard.py"


class Rig:
    def __init__(self, index="- [a](a.md) — first\n"):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.memory = self.home / ".claude" / "memory"
        self.memory.mkdir(parents=True)
        self.index = self.memory / "MEMORY.md"
        self.index.write_text(index)

    def run(self, tool, tool_input):
        env = {**os.environ, "HOME": str(self.home)}
        p = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(
            {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": tool_input}),
            env=env, capture_output=True, text=True)
        return p.returncode, p.stderr


class AnEditToTheIndex(unittest.TestCase):
    def test_a_short_new_line_passes(self):
        rig = Rig()
        code, _ = rig.run("Edit", {"file_path": str(rig.index), "old_string": "- [a](a.md) — first\n",
                                   "new_string": "- [a](a.md) — first\n- [b](b.md) — second\n"})
        self.assertEqual(code, 0)

    def test_a_new_line_over_200_characters_is_refused_with_its_length(self):
        rig = Rig()
        long_line = "- [b](b.md) — " + "x" * 200
        code, err = rig.run("Edit", {"file_path": str(rig.index), "old_string": "- [a](a.md) — first\n",
                                     "new_string": "- [a](a.md) — first\n" + long_line + "\n"})
        self.assertEqual(code, 2)
        self.assertIn(f"{len(long_line)} characters", err)

    def test_an_old_long_line_left_alone_does_not_block_a_short_addition(self):
        old_long = "- [z](z.md) — " + "y" * 220
        rig = Rig(old_long + "\n")
        code, _ = rig.run("Edit", {"file_path": str(rig.index), "old_string": old_long + "\n",
                                   "new_string": old_long + "\n- [b](b.md) — short\n"})
        self.assertEqual(code, 0)

    def test_an_index_pushed_over_the_byte_limit_is_refused(self):
        rig = Rig("".join(f"- [m{i}](m{i}.md) — " + "w" * 150 + "\n" for i in range(140)))
        code, err = rig.run("Edit", {"file_path": str(rig.index), "old_string": "- [m0](m0.md)",
                                     "new_string": "- [m0](m0.md) — extra words here, then the old " })
        self.assertEqual(code, 2)
        self.assertIn("bytes", err)

    def test_an_index_pushed_over_the_line_limit_is_refused(self):
        rig = Rig("".join(f"- [m{i}](m{i}.md) — x\n" for i in range(190)))
        code, err = rig.run("Write", {"file_path": str(rig.index),
                                      "content": "".join(f"- [m{i}](m{i}.md) — x\n" for i in range(191))})
        self.assertEqual(code, 2)
        self.assertIn("lines", err)

    def test_a_write_to_another_memory_file_is_not_checked(self):
        rig = Rig()
        code, _ = rig.run("Write", {"file_path": str(rig.memory / "b.md"), "content": "x" * 30000})
        self.assertEqual(code, 0)


class AShellWriteToTheIndex(unittest.TestCase):
    def test_an_append_with_echo_is_refused_and_points_at_edit(self):
        rig = Rig()
        code, err = rig.run("Bash", {"command": 'echo "- [b](b.md) — x" >> ~/.claude/memory/MEMORY.md'})
        self.assertEqual(code, 2)
        self.assertIn("Edit", err)

    def test_reading_the_index_in_a_shell_passes(self):
        rig = Rig()
        self.assertEqual(rig.run("Bash", {"command": "wc -c ~/.claude/memory/MEMORY.md"})[0], 0)


if __name__ == "__main__":
    unittest.main()
