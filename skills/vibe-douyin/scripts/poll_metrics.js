// poll_metrics.js — 在创作者中心作品详情页读「总览」指标，返回 JSON（只读）。
// 用法：browse eval dy-admin "$(cat poll_metrics.js)"   （或 browse execute --tab dy-ada --code ...）
// 会先自动点「总览」tab（如果当前停在评论管理等其它 tab）。
(() => {
  const tab = [...document.querySelectorAll("*")].filter(e => e.children.length === 0 && (e.innerText || "").trim() === "总览")[0];
  if (tab) tab.click();
  return new Promise((resolve) => {
    setTimeout(() => {
      const t = (document.body.innerText || "").replace(/\s+/g, " ");
      const num = (label) => {
        const m = t.match(new RegExp(label + "\\s+(-?[\\d,.]+)"));
        return m ? parseFloat(m[1].replace(/,/g, "")) : null;
      };
      const status = (t.match(/作品状态\s*(\S+)/) || [])[1] || null;
      const head = t.slice(0, 600);
      const title = (head.match(/04:|02:|03:|\d\d:\d\d\s+(.+?)\s+「/) || [])[1] || null;
      resolve(JSON.stringify({
        url: location.href.slice(0, 140),
        status,
        plays: num("播放量"),
        likes: num("点赞量"),
        comments: num("评论量"),
        shares: num("分享量"),
        favorites: num("收藏量"),
        danmaku: num("弹幕量"),
        completion: num("完播率"),
        bounce2s: num("2s跳出率"),
        newFans: num("涨粉量"),
      }));
    }, 1800);
  });
})()
