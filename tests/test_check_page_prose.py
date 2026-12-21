"""scripts/check_page_prose.py fails a page whose diagram labels carry explanations.

The box cap comes from references/visuals.md, "Diagram quality" (user, 21 Dec 2026:
"diagrams should have less text with explanations at bottom"): a label holds 8 words at
most, and the explanation goes in the numbered key under the diagram. The older prose
checks must keep working beside it.
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check_page_prose.py"

LONG = "the queue reader stores every request it receives on a raw event row"


def run(page, suffix=".html", *args):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / f"page{suffix}"
        path.write_text(page, encoding="utf-8")
        done = subprocess.run([sys.executable, str(SCRIPT), str(path), *args],
                              text=True, capture_output=True)
        return done.returncode, done.stdout


class DiagramLabels(unittest.TestCase):
    def test_short_svg_labels_pass(self):
        code, out = run('<p>One short line.</p><svg><text x="1">1 queue reader</text>'
                        '<text><tspan>2</tspan> <tspan>raw events</tspan></text></svg>')
        self.assertEqual((code, out), (0, ""))

    def test_long_svg_text_fails_and_is_printed(self):
        code, out = run(f'<svg><text x="1">{LONG}</text></svg>')
        self.assertEqual(code, 1)
        self.assertIn("diagram label over 8 words (13): " + LONG, out)

    def test_long_label_split_over_tspans_counts_as_one_label(self):
        code, out = run('<svg><text><tspan>one two three four five</tspan>'
                        '<tspan>six seven eight nine</tspan></text></svg>')
        self.assertEqual(code, 1)
        self.assertIn("diagram label over 8 words (9)", out)

    def test_long_mermaid_node_in_html_fails(self):
        page = f'<pre class="mermaid">flowchart LR\n  A[client] --> B["{LONG}"]\n</pre>'
        code, out = run(page)
        self.assertEqual(code, 1)
        self.assertIn("diagram label over 8 words (13): " + LONG, out)
        self.assertNotIn("client", out)

    def test_long_mermaid_node_in_markdown_fence_fails(self):
        page = f"# Page\n\n```mermaid\nflowchart TD\n  A(({LONG})) --> B{{ok?}}\n```\n"
        code, out = run(page, ".md")
        self.assertEqual(code, 1)
        self.assertIn("diagram label over 8 words (13)", out)

    def test_mermaid_br_counts_as_a_space(self):
        page = '<div class="mermaid">flowchart LR\n  A[one two three<br/>four five six seven eight]\n</div>'
        code, out = run(page)
        self.assertEqual((code, out), (0, ""))

    def test_edge_labels_and_plain_arrows_are_not_node_labels(self):
        page = (f'<pre class="mermaid">flowchart LR\n  A -->|{LONG}| B\n  B --> C\n</pre>')
        code, out = run(page)
        self.assertEqual((code, out), (0, ""))

    def test_label_cap_is_a_flag(self):
        code, _ = run('<svg><text>one two three four</text></svg>', ".html", "--max-label-words", "3")
        self.assertEqual(code, 1)


class OlderChecksStillHold(unittest.TestCase):
    def test_em_dash_still_fails(self):
        code, out = run("<p>One thing — another.</p>")
        self.assertEqual(code, 1)
        self.assertIn("em dash found", out)

    def test_long_sentence_still_fails(self):
        code, out = run("<p>" + " ".join(["word"] * 26) + ".</p>")
        self.assertEqual(code, 1)
        self.assertIn("sentence over 25 words (26)", out)

    def test_four_sentence_block_still_fails(self):
        code, out = run("<p>One. Two. Three. Four.</p>")
        self.assertEqual(code, 1)
        self.assertIn("block over 3 sentences (4)", out)

    def test_clean_page_exits_zero(self):
        self.assertEqual(run("<p>A short, plain sentence.</p>"), (0, ""))


if __name__ == "__main__":
    unittest.main()
