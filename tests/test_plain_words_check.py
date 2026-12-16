"""The Stop hook scripts/plain-words-check.py sends back, once, a "Waiting on you" list that
leans on a short name it never explains.

Built from real pushbacks (14 Dec 2026 review): the user asked "what's OUs?" and "what's AE or
DA?" about a list that used both with no plain words. HOME is a temporary folder.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "scripts" / "plain-words-check.py"


def run(text, active=False, terms=None):
    with tempfile.TemporaryDirectory() as home:
        if terms:
            (Path(home) / ".claude").mkdir()
            (Path(home) / ".claude" / "known-terms.txt").write_text(terms)
        event = {"hook_event_name": "Stop", "session_id": "s1", "last_assistant_message": text,
                 "stop_hook_active": active}
        done = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(event), text=True,
                              capture_output=True, env={"HOME": home, "PATH": "/usr/bin:/bin"})
        return done.returncode, done.stderr


class PlainWordsInTheAsk(unittest.TestCase):
    def test_an_unexplained_short_name_in_the_ask_is_sent_back(self):
        code, err = run("Done.\n\nWaiting on you: should the OUs move under the AE team? My pick is yes.")
        self.assertEqual(code, 2)
        self.assertIn('"OUs" is not explained', err)
        self.assertIn('"AE" is not explained', err)

    def test_a_short_name_explained_in_brackets_passes(self):
        self.assertEqual(run("Waiting on you: should the organisational units (OUs) move? Pick: yes.")[0], 0)

    def test_a_coined_option_label_is_sent_back(self):
        code, err = run("Waiting on you: pick A5 or B2. My pick is A5.")
        self.assertEqual(code, 2)
        self.assertIn('"A5"', err)

    def test_a_ticket_key_alone_on_its_line_is_sent_back_and_one_with_a_description_passes(self):
        self.assertEqual(run("Waiting on you:\n1. ABC-1954", terms="ABC")[0], 2)
        self.assertEqual(run("Waiting on you:\n1. ABC-1954, the outage-watch fix, needs your merge.", terms="ABC")[0], 0)

    def test_short_names_before_the_ask_or_in_code_are_not_checked(self):
        self.assertEqual(run("The OUs moved.\n\nWaiting on you: run `aws XYZ list` and tell me the count.")[0], 0)

    def test_a_reply_that_only_names_the_list_passes(self):
        """Seen on 14 Dec 2026: a reply describing the check quoted labels as examples."""
        self.assertEqual(run('The check flags a "Waiting on you" list with labels like A5 or R3.')[0], 0)

    def test_the_bold_label_form_counts_as_an_ask(self):
        self.assertEqual(run("**Waiting on you:** pick A5.")[0], 2)

    def test_a_reply_with_no_ask_passes(self):
        self.assertEqual(run("Merged. The OUs are done.")[0], 0)

    def test_the_rewrite_turn_is_not_sent_back_again(self):
        self.assertEqual(run("Waiting on you: the OUs?", active=True)[0], 0)

    def test_a_known_term_from_the_users_file_passes(self):
        self.assertEqual(run("Waiting on you: is the GRSX database read ok?", terms="GRSX")[0], 0)


if __name__ == "__main__":
    unittest.main()


def test_an_empty_waiting_list_is_sent_back():
    from importlib import util
    import pathlib
    spec = util.spec_from_file_location("pwc", pathlib.Path(__file__).parents[1] / "scripts" / "plain-words-check.py")
    mod = util.module_from_spec(spec); spec.loader.exec_module(mod)
    reply = 'Done.\n\nWaiting on you:\n1. Nothing right now.\n\nOr reply "all picks" to take every pick above (there are none).'
    assert mod.problems(reply) == ["the list is empty"]
    assert mod.problems("Waiting on you:\n1. Merge the egress PR, because it unblocks the deploy.") == []
