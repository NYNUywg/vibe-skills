// state.js — 一行读出当前抖音发布页的状态，填表前后都可用来核对。
(() => {
  const t = document.body.innerText.replace(/\n+/g, " | ");
  const ti = document.querySelector('input[placeholder*="作品标题"]');
  const ed = document.querySelector("[contenteditable=true]");
  const mentions = ed ? [...ed.querySelectorAll("[data-mention]")].map(e => (e.getAttribute("data-mention") || "") + ":" + e.innerText.trim().slice(0, 24)) : [];
  const cover = {
    heng: [...document.querySelectorAll("img")].filter(i => i.naturalWidth >= 1000 && i.naturalWidth > i.naturalHeight).map(i => i.naturalWidth + "x" + i.naturalHeight).slice(0, 2),
    shu: [...document.querySelectorAll("img")].filter(i => i.naturalWidth >= 1000 && i.naturalHeight > i.naturalWidth).map(i => i.naturalWidth + "x" + i.naturalHeight).slice(0, 2),
  };
  const checks = [...document.querySelectorAll("input[type=checkbox]")].filter(e => e.offsetParent !== null).map(e => (e.closest("label") || e.parentElement || {}).innerText.trim().slice(0, 10) + ":" + e.checked);
  const counter = (t.match(/\d+ \/ 1000/) || [""])[0];
  const uploading = /上传过程中|剩余时间|已上传：/.test(t);
  return JSON.stringify({
    url: location.href.slice(0, 120),
    title: ti ? ti.value : null,
    descLen: ed ? ed.innerText.replace(/\u200b/g, "").trim().length : -1,
    mentions,
    counter,
    cover,
    checks,
    uploading,
    status: t.slice(-260),
  });
})()
