# region-news-watch

地区新闻监测解析器：定时抓取公开频道的新帖/新视频，按地区关键词做宽召回匹配，
只把「可能与目标地区有关」的新内容报出来，再由人或下游程序判断是否真的相关。

## 组件

- `telegram_parse.py`：解析 Telegram 公开频道页 `t.me/s/<channel>`（stdin 输入 HTML）。
- `youtube_rss_parse.py`：解析 YouTube 频道 RSS（stdin 输入 XML）。
- `keywords.py`：关键词配置。默认是示例地名；用环境变量 `REGION_KEYWORDS`
  （逗号分隔）覆盖，或直接改文件。建议包含：城市名、区县名、街道名、
  机场/车站、主要商圈地标——宽召回，宁可多报不可漏报。
- `run_example.sh`：cron 调用示例（频道名与 channel_id 为占位符，替换为自己的）。

## 输出协议

两个解析器都打印 3 行：动作（`wake`/`silent`）、原因、JSON 载荷。
命中时载荷含新条目的 id、时间、链接与文本摘要；未命中时含本次检查条数。
解析失败或无条目时输出 `silent` + inconclusive，不误报。

## 状态文件

每个解析器一个 state 文件记录已见 id（每行一个），避免重复提醒。
state 文件含你的监测记录，不要提交到仓库（`.gitignore` 已忽略 `state/`）。
dry_run 传 `1` 时只报告不写 state，适合调试。

## 许可

MIT，见 LICENSE。
