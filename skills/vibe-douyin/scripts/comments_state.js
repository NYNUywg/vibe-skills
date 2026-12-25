// comments_state.js — 作品详情页「评论管理」标签下的评论 + 回复按钮坐标。
// 用法：在 creator.douyin.com/creator-micro/work-management/work-detail/<id> 页面 eval。
(() => {
  const out = [];
  // 注释区的「回复/删除/举报」是 <button class="operation-*">，但通常要滚动到评论区后才进入 DOM —— 先滚到底
  document.querySelectorAll('[class*=comment]').forEach(e => { if (e.scrollHeight > e.clientHeight) e.scrollTop = e.scrollHeight; });
  window.scrollTo(0, document.documentElement.scrollHeight);
  for (const b of document.querySelectorAll("button, [role=button], span, div")) {
    if (b.children.length !== 0) continue;
    const txt = (b.innerText || "").trim();
    if (!/^(回复|删除|举报|置顶|收起|发送)$/.test(txt)) continue;
    const r = b.getBoundingClientRect();
    out.push({ txt, tag: b.tagName, vis: b.offsetParent !== null, x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2) });
  }
  const t = document.body.innerText.replace(/\n+/g, " | ");
  return JSON.stringify({
    tab: (t.match(/(总览|流量分析|观众分析|评论热词|评论管理)/g) || []).slice(0, 6),
    hasMore: t.includes("没有更多评论"),
    btns: out.slice(0, 20),
    tail: t.slice(-500),
  });
})()
