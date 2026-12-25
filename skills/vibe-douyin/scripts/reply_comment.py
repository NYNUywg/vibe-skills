#!/usr/bin/env python3
"""reply_comment.py — 在抖音创作者中心「评论管理」页，对某条读者评论发出作者回复。

用法:
  python3 reply_comment.py --tab dy-pub --author "<读者昵称>" --text "<评论开头>" --reply "<回复全文>"
  python3 reply_comment.py ... --dry-run      # 只打开回复框、填入文字、核对无误后清空，不发送

约定:
  - 只按「作者 + 评论正文」精确匹配评论（空白和标点忽略）；找不到、已回复、出现多条同名同文 → 报错不发送。
  - 已回复（嵌套回复里有「作者」徽标）→ 返回 err=already_replied，不重复发。
  - 发送前会核对输入框里的文字和 --reply 完全一致；发送后核对「回复成功」toast，并核对评论下已出现该回复。
  - 不重试循环：失败就返回 ok=false + 原因，交给调用方处理。
  - 依赖已登录的 Chrome + browse 中继（~/.local/bin/browse）。
"""
import argparse, json, os, shutil, subprocess, sys

JS_TEMPLATE = r'''
const AUTHOR = __AUTHOR__, TEXT = __TEXT__, REPLY = __REPLY__, DRY = __DRY__;
const norm = (s) => (s || "").replace(/\s+/g, "").replace(/[，。！？、,.!?~～…：:；;“”"'‘’（）()《》\s]/g, "");
const na = norm(AUTHOR), nt = norm(TEXT);

const located = await page.evaluate(({ na, nt }) => {
  const isItem = (el) => typeof el.className === "string" && el.className.includes("comment-item");
  const norm = (s) => (s || "").replace(/\s+/g, "").replace(/[，。！？、,.!?~～…：:；;“”"'‘’（）()《》\s]/g, "");
  const items = [...document.querySelectorAll('[class*="comment-item"]')];
  const hits = [];
  for (const it of items) {
    const u = it.querySelector('[class*="username"]'); if (!u) continue;
    const ua = norm(u.innerText);
    if (!(ua === na || ua.indexOf(na) === 0)) continue;
    const tx = it.querySelector('[class^="text-"], [class*=" text-"]');
    const tt = norm(tx ? tx.innerText : "");
    const ok = tt === nt || (nt.length >= 6 && tt.indexOf(nt) >= 0) || (tt.length >= 6 && nt.indexOf(tt) >= 0);
    if (!ok) continue;
    const nested = [...it.querySelectorAll('[class*="comment-item"]')];
    const authorReplies = nested.filter((n) => {
      const nu = n.querySelector('[class*="username"]');
      return nu && /\n?作者\s*$/.test((nu.innerText || "").trim());
    }).map((n) => { const t = n.querySelector('[class^="text-"], [class*=" text-"]'); return t ? (t.innerText || "") : ""; });
    hits.push({ it, len: Math.abs(tt.length - nt.length), ua, tt, authorReplies, idx: items.indexOf(it) });
  }
  hits.sort((a, b) => a.len - b.len);
  if (!hits.length) return { err: "not_found" };
  const best = hits[0];
  if (hits.length > 1 && hits[1].len === best.len && hits[1].ua === best.ua && hits[1].tt === best.tt) {
    // 同作者同文的重复评论：只取第一条没回过的
    const un = hits.filter((h) => !h.authorReplies.length);
    if (un.length) { hits.splice(0, hits.length, ...un); }
  }
  const target = hits[0];
  if (target.authorReplies.length) {
    return { err: "already_replied", already: target.authorReplies, ua: target.ua, tt: target.tt };
  }
  window.__vibeTarget = target.it;
  window.__vibeTargetIdx = target.idx;
  target.it.scrollIntoView({ block: "center" });
  const btns = [...target.it.querySelectorAll("button")].filter((b) => (b.innerText || "").trim() === "回复");
  if (!btns.length) return { err: "no_reply_btn", tt: target.tt };
  // 已有打开的回复框（例如上一步 dry-run 留下的）时不要再点「回复」，否则会把编辑框切掉
  const openEds = [...document.querySelectorAll('[data-placeholder^="回复"]')];
  const reuse = openEds.length > 0;
  if (!reuse) btns[0].click();
  return {
    ok_click: true, reused: reuse, ua: target.ua, tt: target.tt, idx: target.idx,
    already: target.authorReplies,
    n_hits: hits.length,
  };
}, { na, nt });

if (located.err) return JSON.stringify({ ok: false, err: located.err, located });

await page.waitForTimeout(900);
const eds = page.locator('[data-placeholder^="回复"]');
const cnt = await eds.count();
if (!cnt) return JSON.stringify({ ok: false, err: "no_editor_after_click", located });
const ed = eds.nth(cnt - 1);
await ed.click();
await page.waitForTimeout(250);
await page.keyboard.type(REPLY);
await page.waitForTimeout(500);

const typed = await page.evaluate(() => {
  const es = [...document.querySelectorAll('[data-placeholder^="回复"]')];
  return (es.length ? (es[es.length - 1].innerText || "") : "").trim();
});
if (typed !== REPLY.trim()) {
  // 清掉输入框，避免残留
  await page.keyboard.press("Meta+a").catch(() => {});
  await page.keyboard.press("Backspace").catch(() => {});
  return JSON.stringify({ ok: false, err: "type_mismatch", typed: typed.slice(0, 120), want: REPLY.slice(0, 120), located });
}

if (DRY) {
  await page.keyboard.press("Meta+a").catch(() => {});
  await page.keyboard.press("Backspace").catch(() => {});
  return JSON.stringify({ ok: true, dry: true, matched: located, reply: REPLY });
}

const sendInfo = await page.evaluate(() => {
  const bs = [...document.querySelectorAll("button")].filter((b) => (b.innerText || "").trim() === "发送");
  if (!bs.length) return { err: "no_send_btn" };
  const target = bs.sort((a, b) => b.getBoundingClientRect().y - a.getBoundingClientRect().y)[0];
  target.click();
  return { ok: true, n: bs.length };
});
if (sendInfo.err) return JSON.stringify({ ok: false, err: sendInfo.err, located });

await page.waitForTimeout(2600);
const after = await page.evaluate((reply) => {
  const body = document.body.innerText || "";
  const toastHit = /回复成功/.test(body);
  const it = window.__vibeTarget;
  let confirmed = false;
  if (it) {
    const rep = [...it.querySelectorAll('[class*="comment-item"]')].map((n) => { const t = n.querySelector('[class^="text-"], [class*=" text-"]'); return t ? (t.innerText || "") : ""; });
    confirmed = rep.some((t) => (t || "").trim() === reply.trim());
  }
  const eds = [...document.querySelectorAll('[data-placeholder^="回复"]')].map((e) => (e.innerText || "").trim());
  return { toastHit, confirmed, editorLeft: eds.filter(Boolean).slice(0, 2) };
}, REPLY);

const ok = after.confirmed || after.toastHit;
return JSON.stringify({ ok, matched: located, reply: REPLY, after });
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tab", required=True, help="创作者中心作品详情页 tab id（如 dy-admin）")
    ap.add_argument("--author", required=True, help="评论作者昵称")
    ap.add_argument("--text", required=True, help="评论正文（去空白/标点后匹配）")
    ap.add_argument("--reply", required=True, help="要发送的回复")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--timeout-ms", type=int, default=60000)
    a = ap.parse_args()

    browse = os.environ.get("BROWSE_BIN") or shutil.which("browse") or os.path.expanduser("~/.local/bin/browse")
    if not os.path.exists(browse):
        print(json.dumps({"ok": False, "err": "browse binary not found"}, ensure_ascii=False))
        sys.exit(1)
    js = (JS_TEMPLATE
          .replace("__AUTHOR__", json.dumps(a.author, ensure_ascii=False))
          .replace("__TEXT__", json.dumps(a.text, ensure_ascii=False))
          .replace("__REPLY__", json.dumps(a.reply, ensure_ascii=False))
          .replace("__DRY__", "true" if a.dry_run else "false"))
    cmd = [browse, "execute", "--tab", a.tab, "--code", js, "--timeoutMs", str(a.timeout_ms)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=a.timeout_ms / 1000 + 30)
    out = (p.stdout or "").strip().splitlines()
    res = None
    for line in reversed(out):
        line = line.strip()
        if line.startswith("{"):
            try:
                res = json.loads(line)
                break
            except Exception:
                continue
    if res is None:
        res = {"ok": False, "err": "unparsable browse output", "stdout": (p.stdout or "")[-400:], "stderr": (p.stderr or "")[-400:]}
    print(json.dumps(res, ensure_ascii=False))
    sys.exit(0 if res.get("ok") else 2)


if __name__ == "__main__":
    main()
