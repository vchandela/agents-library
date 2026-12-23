"""scripts/suite-slot.py and scripts/suite-slot-guard.py, run as a session runs them, with HOME in a
temporary folder. suite-slot must hand the command a capped worker count, wait when every slot is
held, and give up after its named wait; the guard must refuse a broad pytest run that skips it and
let a focused one through. All names are placeholders.
"""

import fcntl
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLOT = ROOT / "scripts" / "suite-slot.py"
GUARD = ROOT / "scripts" / "suite-slot-guard.py"
SHOW = [sys.executable, "-c", "import os; print(os.environ['PYTEST_XDIST_AUTO_NUM_WORKERS'])"]


class Rig:
    def __init__(self, slots=2, keep_free=0):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        (self.home / ".claude").mkdir()
        (self.home / ".claude" / "suite-slots.json").write_text(json.dumps({"slots": slots, "keep_free": keep_free}))
        self.env = {**os.environ, "HOME": str(self.home)}

    def slot(self, *args):
        return subprocess.run([sys.executable, str(SLOT), *args], env=self.env, capture_output=True, text=True)

    def guard(self, command):
        event = {"tool_name": "Bash", "tool_input": {"command": command}}
        p = subprocess.run([sys.executable, str(GUARD)], input=json.dumps(event), env=self.env,
                           capture_output=True, text=True)
        return p.returncode, p.stderr

    def hold_all(self, slots):
        folder = self.home / ".claude" / "state" / "suite-slots"
        folder.mkdir(parents=True, exist_ok=True)
        handles = []
        for i in range(slots):
            h = open(folder / f"slot-{i}.lock", "a+")
            fcntl.flock(h, fcntl.LOCK_SH | fcntl.LOCK_NB)  # any holder, shared or not, must block a new run
            h.write('{"cwd": "/work/other-thread"}')
            h.flush()
            handles.append(h)
        return handles


class TheSlotRunner(unittest.TestCase):
    def test_the_command_gets_cores_minus_kept_free_divided_by_slots(self):
        rig = Rig(slots=2, keep_free=0)
        p = rig.slot("--", *SHOW)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stdout.strip(), str(max(1, (os.cpu_count() or 1) // 2)))

    def test_the_commands_exit_code_comes_back(self):
        rig = Rig()
        self.assertEqual(rig.slot("--", sys.executable, "-c", "raise SystemExit(3)").returncode, 3)

    def test_with_every_slot_held_it_names_the_holders_and_gives_up_after_its_wait(self):
        rig = Rig(slots=2)
        held = rig.hold_all(2)
        p = rig.slot("--wait-seconds", "0.3", "--", *SHOW)
        for h in held:
            h.close()
        self.assertEqual(p.returncode, 75)
        self.assertIn("all 2 slots busy", p.stderr)
        self.assertIn("/work/other-thread", p.stderr)

    def test_a_slot_freed_by_a_closed_holder_is_taken(self):
        rig = Rig(slots=1)
        held = rig.hold_all(1)
        held[0].close()
        self.assertEqual(rig.slot("--wait-seconds", "1", "--", *SHOW).returncode, 0)


class TheGuard(unittest.TestCase):
    def setUp(self):
        self.rig = Rig(slots=4, keep_free=2)

    def test_a_broad_pytest_run_is_refused_and_told_the_wrapper_command(self):
        code, err = self.rig.guard("uv run pytest -q -p no:warnings")
        self.assertEqual(code, 2)
        self.assertIn("suite-slot.py --", err)

    def test_a_wrapped_or_prefixed_run_is_still_seen(self):
        self.assertEqual(self.rig.guard("cd /work/app && timeout 3600 uv run --with x pytest -q")[0], 2)
        self.assertEqual(self.rig.guard("CI=1 .venv/bin/pytest")[0], 2)

    def test_a_directory_run_counts_as_broad(self):
        self.assertEqual(self.rig.guard(".venv/bin/python -m pytest tests/infra")[0], 2)

    def test_a_single_file_or_a_k_selection_passes_with_a_worker_cap(self):
        self.assertEqual(self.rig.guard("uv run pytest -n 2 tests/infra/test_prompt_file.py")[0], 0)
        self.assertEqual(self.rig.guard("pytest tests/x.py::test_one -q -n 0")[0], 0)
        self.assertEqual(self.rig.guard("PYTEST_XDIST_AUTO_NUM_WORKERS=2 pytest -k loopback")[0], 0)

    def test_a_focused_run_without_a_cap_is_refused(self):
        # 23 Dec 2026: a run naming one file plus folders inherited -n auto and started 18 workers.
        code, err = self.rig.guard("uv run pytest -q tests/orchestrator/routes/api tests/infra/test_x.py")
        self.assertEqual(code, 2)
        self.assertIn("-n 2", err)
        self.assertEqual(self.rig.guard("uv run pytest -n 3 tests/infra/test_x.py")[0], 2)

    def test_a_run_through_the_wrapper_passes(self):
        self.assertEqual(self.rig.guard(f"python3 {SLOT} -- uv run pytest -q")[0], 0)

    def test_an_explicit_worker_count_above_the_cap_is_refused(self):
        cap = max(1, ((os.cpu_count() or 1) - 2) // 4)
        code, err = self.rig.guard(f"pytest tests/x.py -n {cap + 1}")
        self.assertEqual(code, 2)
        self.assertIn("above the per-run cap", err)

    def test_commands_that_only_mention_pytest_pass(self):
        self.assertEqual(self.rig.guard("grep -n pytest pyproject.toml")[0], 0)
        self.assertEqual(self.rig.guard("cat pytest.ini")[0], 0)


if __name__ == "__main__":
    unittest.main()
