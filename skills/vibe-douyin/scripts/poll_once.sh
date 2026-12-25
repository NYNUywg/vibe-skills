#!/bin/bash
# poll_once.sh — 一次只读巡检：公开作品页评论区 + 创作者中心指标 → 追加一行到 巡检日志.jsonl
# 用法：bash poll_once.sh [log-path]
#   标签页：环境变量 PUB_TAB（默认 dy-public）/ ADM_TAB（默认 dy-ada）——
#          用 `browse tabs new --id dy-public --url https://www.douyin.com/video/<work_id> --keepOpen` 开一次，之后一直用
#   日志：第一个参数，默认 /tmp/douyin-poll.jsonl；也可指向 videos/<slug>/publish/巡检日志.jsonl
set -uo pipefail
PUB="${PUB_TAB:-dy-public}"
ADM="${ADM_TAB:-dy-ada}"
LOG="${1:-/tmp/douyin-poll.jsonl}"
BROWSE="${BROWSE_BIN:-$HOME/.local/bin/browse}"
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

# 1) 评论区（公开页，只读）
C=$("$BROWSE" eval "$PUB" "$(cat poll_comments.js)" 2>/dev/null | python3 -c 'import sys,json; s=sys.stdin.read().strip(); 
try:
    v=json.loads(s); v=json.loads(v) if isinstance(v,str) else v; print(json.dumps(v,ensure_ascii=False))
except Exception as e:
    print(json.dumps({"error":"parse "+str(e)[:80]}))' 2>/dev/null || echo '{"error":"public tab failed"}')

# 2) 指标（创作者中心详情页，只读；先点「总览」）
M=$("$BROWSE" eval "$ADM" "$(cat poll_metrics.js)" 2>/dev/null | python3 -c 'import sys,json; s=sys.stdin.read().strip(); 
try:
    v=json.loads(s); v=json.loads(v) if isinstance(v,str) else v; print(json.dumps(v,ensure_ascii=False))
except Exception as e:
    print(json.dumps({"error":"parse "+str(e)[:80]}))' 2>/dev/null || echo '{"error":"admin tab failed"}')

python3 - "$LOG" "$C" "$M" <<'PY'
import json, sys, time, os
log, c, m = sys.argv[1], sys.argv[2], sys.argv[3]
try: c = json.loads(c)
except Exception: c = {"error": "bad comments json"}
try: m = json.loads(m)
except Exception: m = {"error": "bad metrics json"}
rec = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "metrics": m, "comments": c}
os.makedirs(os.path.dirname(log) or ".", exist_ok=True)
with open(log, "a") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
# 简明输出：最新一条
if c.get("error"): print("comments:", c["error"])
else:
    n = c.get("n", 0); top = c.get("top", [])
    new = [r["text"][:60] for t in top for r in (t.get("replies") or []) if not r.get("isAuthor")]
    print(f"comments: top={n} replies_from_viewers={len(new)}")
    for x in new[:5]: print("   -", x)
if m.get("error"): print("metrics:", m["error"])
else: print(f"metrics: plays={m.get('plays')} likes={m.get('likes')} comments={m.get('comments')} shares={m.get('shares')} favs={m.get('favorites')} completion={m.get('completion')}% bounce2s={m.get('bounce2s')}% fans={m.get('newFans')}")
print("log:", log)
PY
