#!/usr/bin/env python3
"""Anaadi YouTube numbers per video: views, engaged views, stayed-to-watch %, likes.

Needs SOCIAL_URL and SOCIAL_TOKEN in the environment (Social Media Publisher, see
docs/FAQ.md there). Usage: stats.py [--min-views N]
The API returns only the 50 newest public uploads; older ones and the retention
curve (avg view duration, % still watching at 0:30, shares) come from YouTube Studio
> video > Insights > Engagement. Put what you learn in ../LEARNINGS.md.
"""
import argparse, json, os, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--min-views", type=int, default=0)
a = ap.parse_args()
body = json.dumps({"action": "stats", "platform": "youtube", "account": "anaadi",
                   "limit": 100, "token": os.environ["SOCIAL_TOKEN"]}).encode()
d = json.load(urllib.request.urlopen(urllib.request.Request(os.environ["SOCIAL_URL"], body)))
if not d.get("ok"):
    raise SystemExit(d)
print(f"subs {d['followers']}  channel views {d['channelViews']}")
for p in d["posts"]:
    v, e = p["views"] or 0, p["engagedViews"]
    if v < a.min_views:
        continue
    pct = f"{e / v:.0%}" if e is not None and v else "-"
    print(f"{p['at'][:10]} {v:>7} {e if e is not None else '-':>6} {pct:>4} {p['likes']:>5}  {p['title'][:70]}")
