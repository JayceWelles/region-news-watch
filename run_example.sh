#!/bin/bash
# 示例：每 15 分钟由 cron 调用一次，检查一个 Telegram 频道和一个 YouTube 频道。
# 把频道名、channel_id、关键词换成自己的；state 文件放在仓库外或已被 .gitignore 忽略。
set -e
cd "$(dirname "$0")"
export REGION_KEYWORDS="临江,江北区,江南区,临江机场"
mkdir -p state
curl -s "https://t.me/s/example_channel" | python3 telegram_parse.py state/telegram_seen.txt 0
curl -s "https://www.youtube.com/feeds/videos.xml?channel_id=UCxxxxxxxxxxxxxxxxxxxxxx" \
  | python3 youtube_rss_parse.py state/youtube_seen.txt 0
