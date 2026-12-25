// poll_admin_comments.js — 在创作者中心作品详情页读「评论管理」列表（含作者回复），只读。
// 用法：browse eval <admin-tab> "$(cat poll_admin_comments.js)"
// 返回 JSON：{ n, hasMore, top: [{ author, isAuthor, text, time, replies: [{author, isAuthor, text, time}], repliedByAuthor }] }
// 说明：
//   - 先点「评论管理」tab 再等 1.5 s（页面默认可能停在「总览」）。
//   - 新的回复默认折叠（「查看 N 条回复」），脚本会先点开所有折叠再读，否则 repliedByAuthor 会误判为 false。
//   - 这个列表新评论出现得比公开页快；公开页 www.douyin.com/video/<id> 不重新加载就一直是旧评论。
(() => {
  const tab = [...document.querySelectorAll("*")].filter(e => e.children.length === 0 && (e.innerText || "").trim() === "评论管理")[0];
  if (tab) tab.click();
  const expandAll = () => {
    const ex = [...document.querySelectorAll('button[class*="load-reply"]')].filter(e => /^查看\s*\d+\s*条回复/.test((e.innerText || "").trim()));
    for (const e of ex) { try { e.click(); } catch (err) {} }
    return ex.length;
  };
  return new Promise((resolve) => {
    setTimeout(() => {
      const nExp = expandAll();
      setTimeout(() => {
        const isItem = (el) => typeof el.className === "string" && el.className.includes("comment-item");
        const all = [...document.querySelectorAll('[class*="comment-item"]')];
        const isTop = (el) => { let p = el.parentElement; while (p) { if (isItem(p)) return false; p = p.parentElement; } return true; };
        const byPrefix = (root, prefix) => root.querySelector('[class^="' + prefix + '"], [class*=" ' + prefix + '"]');
        const parse = (it) => {
          const u = it.querySelector('[class*="username"]');
          const tx = byPrefix(it, "text-");
          const tm = byPrefix(it, "time-");
          let rawAuthor = u ? (u.innerText || "").trim() : "";
          const isAuthor = /\n?作者\s*$/.test(rawAuthor) || rawAuthor.split(/\n/).includes("作者");
          const author = rawAuthor.split(/\n/).map(s => s.trim()).filter(s => s && s !== "作者").join(" ");
          return {
            author,
            isAuthor,
            text: tx ? (tx.innerText || "").trim() : "",
            time: tm ? (tm.innerText || "").trim() : "",
          };
        };
        const top = all.filter(isTop).map(it => {
          const base = parse(it);
          const replies = [...it.querySelectorAll('[class*="comment-item"]')].map(parse);
          return Object.assign(base, { replies, repliedByAuthor: replies.some(r => r.isAuthor) });
        });
        const t = (document.body.innerText || "");
        resolve(JSON.stringify({ n: top.length, hasMore: !/没有更多/.test(t), expanded: nExp, top }));
      }, 900);
    }, 1500);
  });
})()
