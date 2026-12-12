import os
# 示例关键词：替换为你关注的地区地名（区县、街道、商圈地标等）。
# 也可用环境变量 REGION_KEYWORDS 覆盖，逗号分隔，例如：
#   REGION_KEYWORDS="临江,江北区,临江机场" python3 telegram_parse.py state.txt 0 < page.html
DEFAULT_KEYWORDS = ["临江", "江北区", "江南区", "临江机场", "江北商圈"]
KEYWORDS = [k.strip() for k in os.environ.get("REGION_KEYWORDS", "").split(",") if k.strip()] or DEFAULT_KEYWORDS
