"""references/core.md stays small and keeps its twelve numbered rules."""

import unittest
from pathlib import Path

CORE = Path(__file__).resolve().parent.parent / "references" / "core.md"

# core.md is installed as ~/.claude/rules/core.md and loads in every session, and
# references/adherence.md ("Where a rule goes") says that file stays under about 15
# short rules, because every line added there costs adherence on all the others.
# On 21 Dec 2026 its failure stories moved to docs/core-rules-in-full.md, which cut
# it from 14,051 to 11,200 characters. The budget is that size rounded up to the
# next 500, so it stops core.md regrowing: a new story goes to the evidence file.
CHARACTER_BUDGET = 11_500


class CoreSize(unittest.TestCase):
    def test_core_stays_under_its_character_budget(self):
        size = len(CORE.read_text())
        self.assertLessEqual(
            size, CHARACTER_BUDGET,
            f"references/core.md is {size} characters, over its budget of {CHARACTER_BUDGET}. "
            "Move failure stories and long quotes to docs/core-rules-in-full.md.")

    def test_core_still_has_rules_one_to_twelve(self):
        lines = CORE.read_text().splitlines()
        for number in range(1, 13):
            with self.subTest(rule=number):
                self.assertTrue(any(line.startswith(f"{number}. ") for line in lines))


if __name__ == "__main__":
    unittest.main()
