import contextlib
import datetime as dt
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "skills/video-content-pipeline/scripts/ideas.py"
spec = importlib.util.spec_from_file_location("ideas", SCRIPT)
ideas = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ideas)
NOW = dt.datetime(2026, 12, 26, tzinfo=dt.timezone.utc)


def video(views, posted="2026-12-01T00:00:00Z", kind="Instagram reel", likes=5000, comments=100, account="a"):
    return {"account": account, "kind": kind, "views": views, "posted": posted, "likes": likes, "comments": comments}


class ScoreTest(unittest.TestCase):
    def test_a_hit_is_measured_against_the_account_own_usual_views(self):
        scored, small = ideas.score([video(1000) for _ in range(9)] + [video(50000)], NOW)
        best = ideas.breakouts(scored, 5, 20000, 365)
        self.assertEqual([(r["views"], r["usual"], r["times"]) for r in best], [(50000, 1000, 50.0)])
        self.assertEqual(small, [])

    def test_shorts_and_long_videos_are_scored_apart(self):
        rows = [video(100, kind="YouTube video") for _ in range(8)] + [video(30000, kind="YouTube Short") for _ in range(8)]
        scored, _ = ideas.score(rows, NOW)
        self.assertEqual(ideas.breakouts(scored, 5, 20000, 365), [])

    def test_a_video_two_days_old_stays_out_of_the_usual_views(self):
        rows = [video(1000) for _ in range(8)] + [video(9, "2026-12-24T12:00:00Z") for _ in range(20)]
        scored, _ = ideas.score(rows, NOW)
        self.assertEqual({r["usual"] for r in scored}, {1000})

    def test_too_few_videos_is_reported_not_scored(self):
        scored, small = ideas.score([video(1000) for _ in range(7)], NOW)
        self.assertEqual((scored, small), ([], [("a", "Instagram reel", 7)]))

    def test_an_old_or_small_hit_is_not_a_breakout(self):
        rows = [video(100) for _ in range(9)] + [video(19999), video(90000, "2025-12-01T00:00:00Z")]
        scored, _ = ideas.score(rows, NOW)
        self.assertEqual(ideas.breakouts(scored, 5, 20000, 365), [])

    def test_many_views_with_little_reaction_is_marked_to_check(self):
        self.assertTrue(ideas.looks_paid(video(574172, likes=387, comments=8)))
        self.assertFalse(ideas.looks_paid(video(1200949, likes=10356, comments=66)))
        self.assertTrue(ideas.looks_paid(video(90000, likes=None, comments=0)))
        self.assertFalse(ideas.looks_paid(video(104556, likes=None, comments=613)))


class RunTest(unittest.TestCase):
    def run_score(self, answer, *accounts):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "ig.txt").write_text("secret-token")
            cfg = Path(d) / "c.json"
            cfg.write_text(json.dumps({"instagram_token": str(Path(d) / "ig.txt"), "instagram_user_id": "1"}))
            out = io.StringIO()
            with mock.patch.object(ideas, "get", side_effect=answer), contextlib.redirect_stdout(out), \
                    mock.patch("sys.argv", ["ideas.py", "--config", str(cfg), "score", *accounts]), \
                    self.assertRaises(SystemExit) as stop:
                ideas.main()
        return stop.exception.code, out.getvalue()

    def reels(self, url, token=None, form=None):
        if "missing" in url:
            return {"failed": "400 Invalid user id"}
        when = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=20)).strftime("%Y-%m-%dT%H:%M:%S+0000")
        base = {"media_product_type": "REELS", "timestamp": when, "permalink": "https://x/1", "caption": "hi"}
        return {"business_discovery": {"followers_count": 5, "media": {"data":
                [{**base, "view_count": 1000, "like_count": 50}] * 8 + [{**base, "view_count": 40000, "like_count": 0, "comments_count": 90}]}}}

    def test_one_failed_account_is_named_and_the_rest_still_scored(self):
        code, out = self.run_score(self.reels, "ig:good", "ig:missing")
        self.assertEqual(code, 0)
        self.assertIn("FAILED ig:missing: 400 Invalid user id", out)
        self.assertIn("ACCOUNTS 2, FAILED 1, VIDEOS SCORED 9, BREAKOUTS 1", out)
        self.assertIn("40.0x | 40000 views | likes hidden | 90 comments", out)
        self.assertNotIn("secret-token", out)

    def test_every_account_failing_exits_non_zero(self):
        code, _ = self.run_score(self.reels, "ig:missing")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
