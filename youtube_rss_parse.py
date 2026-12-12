#!/usr/bin/env python3
"""Parse a YouTube channel RSS feed from stdin.

Usage:
  curl -s "https://www.youtube.com/feeds/videos.xml?channel_id=<CHANNEL_ID>" \
    | python3 youtube_rss_parse.py <state_file> <dry_run 0/1>

Prints 3 lines: action (wake/silent), reason, payload JSON.
Match rule (broad recall): any new video whose title or description mentions
a configured keyword (see keywords.py / REGION_KEYWORDS) is a candidate.
State file stores seen video ids, one per line; keep it out of version control.
"""
import sys, os, re, json, html
import xml.etree.ElementTree as ET
from keywords import KEYWORDS

NS = {"a": "http://www.w3.org/2005/Atom",
      "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}

state_file = sys.argv[1]
dry_run = sys.argv[2] == "1"
raw = sys.stdin.read()

videos = []
try:
    root = ET.fromstring(raw)
    for e in root.findall("a:entry", NS):
        vid = e.find("yt:videoId", NS)
        title = e.find("a:title", NS)
        pub = e.find("a:published", NS)
        link = e.find("a:link", NS)
        desc = e.find("media:group/media:description", NS)
        if vid is None:
            continue
        text = (title.text or "") + " " + (desc.text or "")
        text = html.unescape(re.sub(r"\s+", " ", text)).strip()
        videos.append({
            "id": "youtube/" + vid.text,
            "time": pub.text if pub is not None else "",
            "link": link.get("href") if link is not None else
                    "https://www.youtube.com/watch?v=" + vid.text,
            "text": text,
        })
except ET.ParseError:
    print("silent")
    print("RSS parse failed, inconclusive")
    print("{}")
    sys.exit(0)

if not videos:
    print("silent")
    print("no videos parsed, inconclusive")
    print("{}")
    sys.exit(0)

seen = set()
if os.path.exists(state_file):
    with open(state_file, encoding="utf-8") as f:
        seen = {line.strip() for line in f if line.strip()}

matches = []
for v in videos:
    if v["id"] in seen:
        continue
    if any(k in v["text"] for k in KEYWORDS):
        matches.append({
            "id": v["id"],
            "time": v["time"],
            "link": v["link"],
            "text": v["text"][:300],
        })

if not dry_run:
    all_ids = seen | {v["id"] for v in videos}
    tmp = state_file + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(all_ids)) + "\n")
    os.replace(tmp, state_file)

if matches:
    print("wake")
    print("new possible region-related video")
    print(json.dumps({"matches": matches}, ensure_ascii=False))
else:
    print("silent")
    print("no new region-related videos")
    print(json.dumps({"checked": len(videos)}, ensure_ascii=False))
