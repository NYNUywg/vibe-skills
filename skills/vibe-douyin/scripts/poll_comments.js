// poll_comments.js — 在公开作品页 https://www.douyin.com/video/<id> 上读取评论区（只读，不需要登录）。
// 注意：读之前必须让标签页重新加载（browse navigate / 刷新），否则看到的是旧评论。
// 用法：browse navigate --tab <tab> --url https://www.douyin.com/video/<id>  再  browse eval <tab> "$(cat poll_comments.js)"
// 返回 JSON：{ url, n, top: [{ author, isAuthor, text, time, replies: [...], repliedByAuthor }] }
(() => {
  const list = document.querySelector('[data-e2e="comment-list"]');
  if (!list) return JSON.stringify({ error: "no comment-list", n: 0, top: [] });
  const BADGES = ["作者", "互相关注", "朋友", "粉丝", "置顶", "热评"];
  const isTop = (el) => {
    let p = el.parentElement;
    while (p) { if (p.getAttribute && p.getAttribute("data-e2e") === "comment-item") return false; p = p.parentElement; }
    return true;
  };
  const parseItem = (it) => {
    const spans = [...it.querySelectorAll("span")].filter(s => s.children.length === 0 && (s.innerText || "").trim()).map(s => s.innerText.trim());
    let i = 0;
    const author = spans[i++] || "";
    let isAuthor = false;
    while (i < spans.length && BADGES.includes(spans[i])) { if (spans[i] === "作者") isAuthor = true; i++; }
    const parts = [];
    while (i < spans.length && !/分钟前|小时前|刚刚|天前|昨天|月前|年前|·/.test(spans[i])) {
      if (spans[i] !== "..." && !BADGES.includes(spans[i])) parts.push(spans[i]);
      i++;
    }
    return { author, isAuthor, text: parts.join("\n").trim(), time: spans[i] || "" };
  };
  const top = [...list.querySelectorAll('[data-e2e="comment-item"]')].filter(isTop).map(it => {
    const base = parseItem(it);
    const replies = [...it.querySelectorAll('[data-e2e="comment-item"]')].map(parseItem);
    return { ...base, replies, repliedByAuthor: replies.some(r => r.isAuthor) };
  });
  return JSON.stringify({ url: location.href.slice(0, 140), n: top.length, top });
})()
