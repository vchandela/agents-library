import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/marketing/scripts/seo-check.py"
GOOD = {
    "/": "<html><head><title>Shop</title></head><body>Fresh bread daily</body></html>",
    "/robots.txt": "User-agent: GPTBot\nDisallow: /\n\nUser-agent: *\nAllow: /\n",
    "/sitemap.xml": "<urlset></urlset>",
}


def run(pages, headers=None, soft_404=False):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            body = pages.get(self.path)
            if body is None and soft_404:
                body = pages["/"]
            self.send_response(404 if body is None else 200)
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write((body or "gone").encode())

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/"
        return subprocess.run(
            [sys.executable, str(SCRIPT), url, "--expect", "Fresh bread daily"],
            capture_output=True, text=True, timeout=60,
        )
    finally:
        server.shutdown()
        server.server_close()


class SeoCheckTest(unittest.TestCase):
    def test_a_healthy_site_passes_and_names_the_blocked_training_bot(self):
        result = run(GOOD)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("training bot GPTBot: blocked", result.stdout)

    def test_text_drawn_only_by_script_fails(self):
        page = "<html><body><script>document.write('Fresh bread daily')</script></body></html>"
        result = run({**GOOD, "/": page})
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL text without JavaScript", result.stdout)

    def test_noindex_in_meta_or_header_fails(self):
        page = '<meta content="noindex" name="robots"><body>Fresh bread daily</body>'
        for result in (run({**GOOD, "/": page}), run(GOOD, headers={"X-Robots-Tag": "noindex"})):
            self.assertEqual(result.returncode, 1)
            self.assertIn("FAIL noindex", result.stdout)

    def test_blocking_every_bot_fails_on_the_search_bots(self):
        result = run({**GOOD, "/robots.txt": "User-agent: *\nDisallow: /\n"})
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL search bot OAI-SearchBot", result.stdout)

    def test_missing_sitemap_and_soft_404_fail(self):
        no_sitemap = {k: v for k, v in GOOD.items() if k != "/sitemap.xml"}
        self.assertIn("FAIL sitemap", run(no_sitemap).stdout)
        self.assertIn("FAIL missing page", run(GOOD, soft_404=True).stdout)


if __name__ == "__main__":
    unittest.main()
