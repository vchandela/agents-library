#!/usr/bin/env python3
"""Five search and AI-search checks on a live site, with no API key. Read only.

Usage: seo-check.py https://example.com/ --expect "words a visitor sees on the page"
Exit 0 when every check passes, 1 when one fails, 2 when the site cannot be reached.
"""
import argparse
import sys
import urllib.error
import urllib.request
import uuid
from html.parser import HTMLParser
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

SEARCH_BOTS = ("Googlebot", "Bingbot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot")
TRAINING_BOTS = ("GPTBot", "ClaudeBot", "Google-Extended")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []
        self.noindex = False
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("script", "style", "template"):
            self.hidden += 1
        if tag == "meta" and (attrs.get("name") or "").lower() in ("robots", "googlebot"):
            self.noindex |= "noindex" in (attrs.get("content") or "").lower()

    def handle_endtag(self, tag):
        if tag in ("script", "style", "template"):
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.text.append(data)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "seo-check"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, response.headers, response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        return error.code, error.headers, ""


def squash(text):
    return " ".join(text.split()).lower()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--expect", required=True, help="words a visitor sees on this page")
    args = parser.parse_args()

    try:
        status, headers, body = fetch(args.url)
        robots_status, _, robots_text = fetch(urljoin(args.url, "/robots.txt"))
        missing_status = fetch(urljoin(args.url, f"/missing-{uuid.uuid4().hex}"))[0]
        robots = RobotFileParser()
        robots.parse(robots_text.splitlines())
        sitemaps = robots.site_maps() or [urljoin(args.url, "/sitemap.xml")]
        sitemap_statuses = [fetch(sitemap)[0] for sitemap in sitemaps]
    except OSError as error:
        print(f"cannot reach {args.url}: {error}", file=sys.stderr)
        return 2

    if status != 200:
        print(f"FAIL page: {args.url} answered {status}")
        return 1
    if robots_status >= 500 or robots_status in (401, 403):
        print(f"FAIL robots.txt: answered {robots_status}, so the bot checks cannot be read")
        return 1
    page = Page()
    page.feed(body)
    header_noindex = "noindex" in ", ".join(headers.get_all("X-Robots-Tag") or []).lower()

    results = [
        ("text without JavaScript", squash(args.expect) in squash(" ".join(page.text))),
        ("noindex absent", not (page.noindex or header_noindex)),
        *[(f"search bot {bot} allowed", robots.can_fetch(bot, args.url)) for bot in SEARCH_BOTS],
        ("sitemap answers 200", all(code == 200 for code in sitemap_statuses)),
        (f"missing page answers 404 (got {missing_status})", missing_status == 404),
    ]
    for name, passed in results:
        print(f"{'PASS' if passed else 'FAIL'} {name}")
    for bot in TRAINING_BOTS:
        state = "allowed" if robots.can_fetch(bot, args.url) else "blocked"
        print(f"INFO training bot {bot}: {state} (the owner's choice)")
    return 0 if all(passed for _, passed in results) else 1


if __name__ == "__main__":
    sys.exit(main())
