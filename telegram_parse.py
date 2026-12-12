#!/usr/bin/env python3
"""Parse a Telegram public channel page (t.me/s/<channel>) from stdin.

Usage:
  curl -s https://t.me/s/<your-channel> | python3 telegram_parse.py <state_file> <dry_run 0/1>

Prints 3 lines: action (wake/silent), reason, payload JSON.
Match rule (broad recall): any new post mentioning a configured keyword
(see keywords.py / REGION_KEYWORDS) is a candidate; a human or downstream
agent judges whether it is really about the target area.
State file stores seen post ids, one per line; keep it out of version control.
"""
import sys, os, re, json, html
from keywords import KEYWORDS

state_file = sys.argv[1]
dry_run = sys.argv[2] == "1"
raw = sys.stdin.read()

posts = []
for block in re.split(r'<div class="tgme_widget_message ', raw)[1:]:
    m_id = re.search(r'data-post="([A-Za-z0-9_]+/\d+)"', block)
    m_time = re.search(r'<time datetime="([^"]+)"', block)
    m_text = re.search(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>', block, re.S)
    if not m_id:
        continue
    text = ""
    if m_text:
        text = re.sub(r"<[^>]+>", "", m_text.group(1))
        text = html.unescape(text)
        text = re.sub(r"\s+", " ", text).strip()
    posts.append({
        "id": m_id.group(1),
        "time": m_time.group(1) if m_time else "",
        "text": text,
    })

if not posts:
    print("silent")
    print("no posts parsed, inconclusive")
    print("{}")
    sys.exit(0)

seen = set()
if os.path.exists(state_file):
    with open(state_file, encoding="utf-8") as f:
        seen = {line.strip() for line in f if line.strip()}

matches = []
for p in posts:
    if p["id"] in seen:
        continue
    if any(k in p["text"] for k in KEYWORDS):
        matches.append({
            "id": p["id"],
            "time": p["time"],
            "link": "https://t.me/" + p["id"],
            "text": p["text"][:300],
        })

if not dry_run:
    all_ids = seen | {p["id"] for p in posts}
    tmp = state_file + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(all_ids)) + "\n")
    os.replace(tmp, state_file)

if matches:
    print("wake")
    print("new possible region-related post")
    print(json.dumps({"matches": matches}, ensure_ascii=False))
else:
    print("silent")
    print("no new region-related posts")
    print(json.dumps({"checked": len(posts)}, ensure_ascii=False))
