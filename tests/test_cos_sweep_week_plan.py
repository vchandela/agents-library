"""cos-sweep's week_plan_gap: the coordinator is told when the weekly plan file has no section
for the current week, or when that section banks no work ahead. A week once passed with no plan
written and nobody noticed (24 Dec 2026)."""

import datetime
import importlib.machinery
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "chief-of-staff" / "scripts" / "cos-sweep"


def load():
    loader = importlib.machinery.SourceFileLoader("cos_sweep", str(SCRIPT))
    spec = importlib.util.spec_from_loader("cos_sweep", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


TODAY = datetime.date(2026, 12, 24)


class WeekPlanGap(unittest.TestCase):
    def gap(self, text):
        sweep = load()
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "week.md"
            path.write_text(text)
            return sweep.week_plan_gap(str(path), TODAY)

    def test_only_last_weeks_section_is_a_gap(self):
        text = "# Weekly plan\n\n## Week of Wed 16 Dec to Wed 23 Dec 2026\nFocus: search\n"
        self.assertIn("no section for this week", self.gap(text))

    def test_the_end_day_belongs_to_the_next_week(self):
        text = "## Week of Wed 23 Dec to Wed 30 Dec 2026\nFocus: search\nBanked: ticket 15\nRunway drafted 24 Dec\n"
        self.assertEqual("", self.gap(text))
        sweep = load()
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "week.md"
            path.write_text(text)
            self.assertIn("no section", sweep.week_plan_gap(str(path), datetime.date(2026, 12, 30)))

    def test_a_section_that_banks_nothing_is_a_gap(self):
        text = "## Week of Wed 23 Dec to Wed 30 Dec 2026\nFocus: search\n\n## Week of Wed 16 Dec to Wed 23 Dec 2026\nBanked: old\n"
        self.assertIn("banks no work", self.gap(text))

    def test_a_week_across_the_year_end(self):
        text = "## Week of Wed 30 Dec 2026 to Wed 6 Jan 2027\nBanked: x\nRunway drafted 31 Dec\n"
        sweep = load()
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "week.md"
            path.write_text(text)
            self.assertEqual("", sweep.week_plan_gap(str(path), datetime.date(2027, 1, 2)))

    def test_a_stale_runway_is_a_gap(self):
        text = "## Week of Wed 23 Dec to Wed 30 Dec 2026\nBanked: x\nRunway drafted 21 Dec\n"
        self.assertIn("runway", self.gap(text))
        self.assertIn("runway", self.gap("## Week of Wed 23 Dec to Wed 30 Dec 2026\nBanked: x\n"))

    def test_a_missing_file_is_a_gap(self):
        sweep = load()
        self.assertIn("no weekly plan", sweep.week_plan_gap("/nonexistent/week.md", TODAY))


if __name__ == "__main__":
    unittest.main()
