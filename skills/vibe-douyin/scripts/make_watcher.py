#!/usr/bin/env python3
"""make_watcher.py — 由 works.json 生成「全作品评论巡检」automation 的 code 文本。

用法:
  python3 make_watcher.py            # → 写 ~/.local/share/vibe-douyin/watcher_code.js，并打印摘要 + expires
  python3 make_watcher.py --print    # 同时把 code 打到 stdout

生成的 code 要做的事（每 15 分钟，无模型）:
  1. 取登记表里「发布 7 天内」的作品（works_registry.py 的 published_at ~ expires_at）。
  2. 对每个作品：复用/打开它的 admin_tab，重新加载创作者中心作品详情页 → 读「评论管理」。
  3. 找出还没回复的读者顶层评论（isAuthor=false 且 repliedByAuthor=false）。
  4. 按 (work_id|author|text) 去重并设 30 分钟冷却；有新待回评论就 send 唤醒创建它的会话去回复；
     没新评论就只更新 state 不打扰。
  5. 所有作品都过期后返回 done:true 自停。

创建/更新 automation（在 opencode 会话里）:
  tools.automation.update({ id: "<douyin-watch-all 的 id>", action: { type: "code", code: <watcher_code.js 内容> } })
"""
import argparse, json, os, re, sys
from datetime import datetime, timedelta, timezone

TZ = timezone(timedelta(hours=8))
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.environ.get("VIBE_DOUYIN_HOME") or os.path.expanduser("~/.local/share/vibe-douyin")
REG = os.path.join(HOME, "works.json")
OUT = os.path.join(HOME, "watcher_code.js")
POLL = os.path.join(SKILL_DIR, "scripts", "poll_admin_comments.js")


def strip_js_comments(s):
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    return "\n".join(l for l in s.splitlines() if not l.strip().startswith("//"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", action="store_true")
    a = ap.parse_args()
    if not os.path.exists(REG):
        raise SystemExit("no works.json; run works_registry.py add first")
    works = json.load(open(REG, encoding="utf-8")).get("works", [])
    poll_expr = strip_js_comments(open(POLL, encoding="utf-8").read()).strip()
    compact = json.dumps(poll_expr, ensure_ascii=False)

    wl = []
    for w in works:
        wl.append({k: w.get(k, "") for k in
                   ("slug", "work_id", "title", "author", "published_at", "expires_at",
                    "admin_tab", "public_tab", "guide", "draft")})
    code = r'''const WORKS = __WORKS__;
const POLL_EXPR = __POLL__;
const now = (typeof input !== "undefined" && input.now) ? input.now : Date.now();
const st = (typeof input !== "undefined" && input.state && typeof input.state === "object") ? input.state : {};
const remind = Object.assign({}, st.remind || {});
const active = WORKS.filter(w => Date.parse(w.published_at) <= now && now < Date.parse(w.expires_at));
const sleepTab = async (tab, ms) => { try { await tools.browse.eval({ tab, expression: "new Promise(r => setTimeout(() => r(1), " + ms + "))" }); } catch (e) {} };
const status = [], notify = [];
const COOLDOWN = 30 * 60 * 1000;
for (const w of active) {
  const url = "https://creator.douyin.com/creator-micro/work-management/work-detail/" + w.work_id + "?enter_from=content";
  let t = null;
  try {
    const tabs = (await tools.browse.tabs({})).tabs || [];
    let hit = tabs.find(x => x.id === w.admin_tab) || tabs.find(x => (x.url || "").indexOf("work-detail/" + w.work_id) >= 0);
    if (hit) { t = hit.tab; await tools.browse.navigate({ tab: t, url }); }
    else { const nt = await tools.browse.tabs({ action: "new", id: w.admin_tab, url, keepOpen: true }); t = nt && (nt.tab || nt.id); }
    if (!t) { status.push({ slug: w.slug, err: "no_tab" }); continue; }
    await sleepTab(t, 2800);
    const r = await tools.browse.eval({ tab: t, expression: POLL_EXPR });
    let data = r && r.value !== undefined ? r.value : r;
    if (typeof data === "string") data = JSON.parse(data);
    const top = (data && data.top) || [];
    let reader = 0, unreplied = 0;
    for (const c of top) {
      if (!c.isAuthor) {
        reader++;
        if (!c.repliedByAuthor) {
          unreplied++;
          const key = w.work_id + "|" + c.author + "|" + (c.text || "").replace(/\s+/g, " ").slice(0, 30);
          if (!remind[key] || now - remind[key] >= COOLDOWN) {
            remind[key] = now;
            notify.push({ w, c, key });
          }
        }
      }
    }
    status.push({ slug: w.slug, n: top.length, reader, unreplied, ok: true });
  } catch (e) {
    status.push({ slug: w.slug, ok: false, err: String(e && e.message ? e.message : e).slice(0, 160) });
  }
}
// 清理：已不在待回集合里的 remind 键（已回复或已过期作品）保留 48h 后删掉
for (const k of Object.keys(remind)) { if (now - remind[k] > 48 * 3600 * 1000) delete remind[k]; }
const state = { remind, runs: ((st.runs || 0) + 1), last: { at: new Date(now).toISOString(), status } };
const failed = status.filter(s => !s.ok);
if (!active.length && WORKS.length) return { state, done: true };
if (notify.length) {
  const lines = notify.map(n => {
    const day = Math.floor((now - Date.parse(n.w.published_at)) / 86400000) + 1;
    return "- 作品「" + n.w.slug + "」(" + n.w.work_id + "，发布第 " + day + " 天) 读者「" + n.c.author + "」：" + JSON.stringify((n.c.text || "").slice(0, 120)) + "（" + (n.c.time || "") + "）\n  口径/模板：" + n.w.guide + " ｜ 登记：追加到 " + n.w.draft + " ｜ 回复命令用 --tab " + n.w.admin_tab;
  }).join("\n");
  const prompt = "[抖音巡检] 有 " + notify.length + " 条读者评论还没回复（发布 7 天内要逐条回）：\n" + lines +
    "\n请立刻处理：先读对应作品的 guide / 回复模板与已核实口径 → 给每条写一句口语化中文回复（不超过 45 字，必须带一个追问，不编造、不引战、不贴链接、不复读同一句）→ 用 `python3 ~/.claude/skills/vibe-douyin/scripts/reply_comment.py --tab <admin_tab> --author 作者 --text 评论原文 --reply 回复 --dry-run` 预演一次再删掉 --dry-run 发送 → 返回 ok 后在对应 draft 的「已发出的回复」表补一行。广告/辱骂/敏感/引战评论不发，只在 draft 记下原因并告诉我。全部处理完用 1-2 行汇报。" +
    (failed.length ? "\n另外这些作品这次没巡检成功，请检查标签页和 Chrome 扩展：" + JSON.stringify(failed) : "");
  return { state, send: { prompt } };
}
return { state };
'''
    code = code.replace("__WORKS__", json.dumps(wl, ensure_ascii=False, indent=0)).replace("__POLL__", compact)
    os.makedirs(HOME, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(code)
    max_exp = None
    for w in works:
        try:
            e = datetime.fromisoformat(w["expires_at"])
            max_exp = e if max_exp is None or e > max_exp else max_exp
        except Exception:
            pass
    exp_txt = ""
    if max_exp:
        e2 = (max_exp + timedelta(days=1)).astimezone(TZ)
        exp_txt = e2.strftime("%Y-%m-%dT%H:%M")
    print(json.dumps({"out": OUT, "works": len(works), "code_chars": len(code), "expires": exp_txt}, ensure_ascii=False))
    if a.print:
        print(code)


if __name__ == "__main__":
    main()
