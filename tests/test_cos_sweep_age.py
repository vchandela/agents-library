"""cos-sweep's transcript_age: a thread's idle time comes from its last assistant turn, not
from the file's mtime, which an idle compaction or the harness's bookkeeping rows also bump."""

import importlib.machinery
import importlib.util
import json
import os
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "chief-of-staff" / "scripts" / "cos-sweep"


def load():
    loader = importlib.machinery.SourceFileLoader("cos_sweep", str(SCRIPT))
    spec = importlib.util.spec_from_loader("cos_sweep", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class TranscriptAge(unittest.TestCase):
    def test_an_idle_compaction_does_not_reset_the_age(self):
        sweep = load()
        with tempfile.TemporaryDirectory() as home:
            os.environ["HOME"] = home
            rec = {"cwd": "/work/repo", "sessionId": "s1"}
            path = Path(sweep.transcript_path(rec))
            path.parent.mkdir(parents=True)
            turn = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 40 * 60))
            rows = [{"type": "assistant", "timestamp": turn},
                    {"type": "user", "isCompactSummary": True, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                    {"type": "system", "subtype": "informational"},
                    {"type": "last-prompt"}]
            path.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
            age = sweep.transcript_age(rec)
            self.assertGreater(age, 39 * 60)
            self.assertLess(age, 41 * 60)


if __name__ == "__main__":
    unittest.main()
