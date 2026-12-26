#!/usr/bin/env python3
"""Read-only numbers for video ideas, from the official YouTube and Instagram APIs.

  ideas.py --config C score [--out FILE] yt:@handle yt:UCid ig:username ...
  ideas.py --config C comments VIDEO_ID [VIDEO_ID ...]

`score` compares each recent video with the usual (median) views of the same account and the
same kind of video, and lists the breakouts. `comments` prints up to 100 top comments a video.
It sends only GET requests, apart from refreshing the sign-in. It prints no token and no
commenter's name.

The config is a small private JSON file kept outside any repo. It holds paths, not secrets:
  {"youtube_client": "~/.config/x/client.json", "youtube_token": "~/.config/x/token.json",
   "youtube_comments_token": "~/.config/x/token-comments.json",
   "instagram_token": "~/.config/x/instagram-token.txt", "instagram_user_id": "1784..."}
"""
import argparse, datetime as dt, json, os, re, ssl, statistics, sys
import urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

YT = "https://www.googleapis.com/youtube/v3/"
GRAPH = "https://graph.facebook.com/v23.0/"
MIN_VIDEOS = 8     # fewer than this and a median says little
SETTLED_DAYS = 3   # newer videos are still collecting views, so they stay out of the median


def context():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()


def get(url, token=None, form=None):
    req = urllib.request.Request(
        url, data=urllib.parse.urlencode(form).encode() if form else None,
        headers={"Authorization": "Bearer " + token} if token else {})
    try:
        with urllib.request.urlopen(req, timeout=30, context=context()) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error")
        except ValueError:
            err = None
        msg = err.get("message") if isinstance(err, dict) else err
        return {"failed": f"{e.code} {str(msg or 'no reason given')[:200]}"}


def read(file):
    with open(os.path.expanduser(file)) as f:
        return f.read()


def path(cfg, key):
    if not cfg.get(key):
        sys.exit(f"the config has no {key}")
    return cfg[key]


def youtube_login(cfg, key="youtube_token"):
    client = json.loads(read(path(cfg, "youtube_client")))
    client = client.get("installed") or client.get("web") or client
    r = get("https://oauth2.googleapis.com/token", form={
        "client_id": client["client_id"], "client_secret": client["client_secret"],
        "refresh_token": json.loads(read(path(cfg, key)))["refresh_token"], "grant_type": "refresh_token"})
    if "access_token" not in r:
        sys.exit("YouTube sign-in failed: " + str(r.get("failed")))
    return r["access_token"]


def youtube(ep, token, **params):
    return get(YT + ep + "?" + urllib.parse.urlencode(params), token)


def read_youtube(who, token):
    find = {"id": who} if who.startswith("UC") else {"forHandle": who}
    r = youtube("channels", token, part="snippet,statistics", **find)
    if not r.get("items"):
        return [], r.get("failed", "no such channel")
    ch, rows, failed = r["items"][0], [], None
    # UUSH and UULF are the channel's own playlists of Shorts and of long videos.
    # They keep the two kinds apart, which one mixed upload list does not.
    for prefix, kind in (("UUSH", "YouTube Short"), ("UULF", "YouTube video")):
        p = youtube("playlistItems", token, part="contentDetails", playlistId=prefix + ch["id"][2:], maxResults=50)
        if p.get("failed") and not p["failed"].startswith("404"):
            failed = p["failed"]
        ids = ",".join(i["contentDetails"]["videoId"] for i in p.get("items", []))
        if not ids:
            continue
        v = youtube("videos", token, part="snippet,statistics", id=ids)
        failed = v.get("failed") or failed
        for i in v.get("items", []):
            s = i["statistics"]
            if "viewCount" in s:
                rows.append({"kind": kind, "account": ch["snippet"]["title"],
                             "followers": int(ch["statistics"].get("subscriberCount", 0)),
                             "title": i["snippet"]["title"], "posted": i["snippet"]["publishedAt"],
                             "views": int(s["viewCount"]), "likes": int(s["likeCount"]) if "likeCount" in s else None,
                             "comments": int(s.get("commentCount", 0)), "url": "https://youtu.be/" + i["id"]})
    return rows, failed


def read_instagram(who, token, user_id):
    if not re.fullmatch(r"[A-Za-z0-9._]+", who):
        return [], "not an Instagram username"
    fields = (f"business_discovery.username({who}){{followers_count,media.limit(50){{caption,like_count,"
              "comments_count,view_count,media_product_type,timestamp,permalink}}")
    r = get(GRAPH + user_id + "?" + urllib.parse.urlencode({"fields": fields}), token)
    d = r.get("business_discovery")
    if not d:
        return [], r.get("failed", "no data")
    return [{"kind": "Instagram reel", "account": who, "followers": d["followers_count"],
             "title": re.sub(r"\s+", " ", m.get("caption", "")), "posted": m["timestamp"].replace("+0000", "Z"),
             "views": m["view_count"], "likes": m.get("like_count") or None,  # 0 or missing means hidden
             "comments": m.get("comments_count", 0), "url": m["permalink"]}
            for m in d.get("media", {}).get("data", [])
            if m.get("media_product_type") == "REELS" and m.get("view_count") is not None], None


def looks_paid(row):
    """Many views with almost no reaction. A reason to look, never a verdict."""
    if row["likes"] is not None:
        return row["likes"] < row["views"] * 0.003
    return row["comments"] < row["views"] / 5000


def score(rows, now):
    """Adds usual views and times usual. Returns the scored rows and the groups too small to score."""
    groups, scored, small = {}, [], []
    for r in rows:
        r["age_days"] = (now - dt.datetime.fromisoformat(r["posted"].replace("Z", "+00:00"))).days
        groups.setdefault((r["account"], r["kind"]), []).append(r)
    for key, group in groups.items():
        settled = [r["views"] for r in group if r["age_days"] >= SETTLED_DAYS]
        if len(settled) < MIN_VIDEOS:
            small.append((*key, len(settled)))
            continue
        usual = max(statistics.median(settled), 1)
        for r in group:
            r.update(usual=round(usual), videos=len(settled), times=round(r["views"] / usual, 1), check_paid=looks_paid(r))
            scored.append(r)
    return scored, small


def breakouts(rows, times, views, days):
    return sorted((r for r in rows if r["times"] >= times and r["views"] >= views and r["age_days"] <= days),
                  key=lambda r: -r["times"])


def cmd_score(cfg, a):
    bad = [x for x in a.accounts if not x.startswith(("yt:", "ig:"))]
    if bad:
        sys.exit("write accounts as yt:@handle, yt:UCid or ig:username, not " + ", ".join(bad))
    yt = youtube_login(cfg) if any(x.startswith("yt:") for x in a.accounts) else None
    ig = read(path(cfg, "instagram_token")).strip() if any(x.startswith("ig:") for x in a.accounts) else None

    def one(x):
        kind, who = x.split(":", 1)
        return (x, *(read_youtube(who, yt) if kind == "yt" else read_instagram(who, ig, cfg["instagram_user_id"])))

    rows, failures = [], 0
    with ThreadPoolExecutor(4) as pool:
        for x, got, failed in pool.map(one, a.accounts):
            rows += got
            if failed:
                failures += 1
                print(f"FAILED {x}: {failed}")
    scored, small = score(rows, dt.datetime.now(dt.timezone.utc))
    for account, kind, n in small:
        print(f"too few videos to score: {account} | {kind} | {n}")
    for account, kind in dict.fromkeys((r["account"], r["kind"]) for r in scored):
        r = next(r for r in scored if (r["account"], r["kind"]) == (account, kind))
        print(f"{account} | {kind} | {r['followers']} followers | usual {r['usual']} over {r['videos']} videos")
    if a.out:
        with open(a.out, "w") as f:
            json.dump(scored, f, ensure_ascii=False)
    best = breakouts(scored, a.times, a.views, a.days)
    print(f"ACCOUNTS {len(a.accounts)}, FAILED {failures}, VIDEOS SCORED {len(scored)}, BREAKOUTS {len(best)}")
    for r in best:
        likes = "likes hidden" if r["likes"] is None else f"{r['likes']} likes"
        print(f"{r['times']}x | {r['views']} views | {likes} | {r['comments']} comments | {r['kind']} | {r['account']} | "
              f"{r['posted'][:10]} | {r['title'][:110]} | {r['url']}{' | CHECK: may be paid' if r['check_paid'] else ''}")
    return 1 if failures == len(a.accounts) else 0


def cmd_comments(cfg, a):
    token, failures = youtube_login(cfg, "youtube_comments_token"), 0
    for v in a.videos:
        r = youtube("commentThreads", token, part="snippet", videoId=v, maxResults=100, order="relevance", textFormat="plainText")
        items = r.get("items", [])
        failures += "failed" in r
        print(f"## {v} | {len(items)} comments" + (f" | FAILED {r['failed']}" if "failed" in r else ""))
        for i in items:
            s = i["snippet"]["topLevelComment"]["snippet"]
            text = " ".join(s["textDisplay"].split())
            print(f"- {s['likeCount']} likes, {i['snippet']['totalReplyCount']} replies | {text[:300]}")
    return 1 if failures == len(a.videos) else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", required=True)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score")
    s.add_argument("accounts", nargs="+")
    s.add_argument("--out")
    s.add_argument("--times", type=float, default=5, help="least times usual (default 5)")
    s.add_argument("--views", type=int, default=20000, help="least views (default 20000)")
    s.add_argument("--days", type=int, default=365, help="oldest video in days (default 365)")
    s.set_defaults(run=cmd_score)
    c = sub.add_parser("comments")
    c.add_argument("videos", nargs="+")
    c.set_defaults(run=cmd_comments)
    a = p.parse_args()
    sys.exit(a.run(json.loads(read(a.config)), a))


if __name__ == "__main__":
    main()
