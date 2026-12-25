// upload_video.js — 把 >50 MB 的视频交给抖音创作者中心的上传 input。
// 用法（先起 CORS 服务）：python3 scripts/serve_cors.py <renders目录> 8766
// 在已打开 https://creator.douyin.com/creator-micro/content/upload 的标签页里 eval 本文件，
// 把顶部的 URL / NAME 改成实际文件（任意 <slug>_<date>.mp4）。300–400 MB 大约 0.5 s 取完，上传约 40–60 s。
(async () => {
  const URL = "http://127.0.0.1:8766/<slug>_<date>.mp4";   // ← 改成实际文件名
  const NAME = "<slug>_<date>.mp4";                        // ← 改（只用于显示）
  const inp = document.querySelector('input[type=file]');
  if (!inp) return "no input[type=file] on page";
  const r = await fetch(URL);
  if (!r.ok) return "fetch status " + r.status;
  const blob = await r.blob();
  const f = new File([blob], NAME, { type: "video/mp4", lastModified: Date.now() });
  const dt = new DataTransfer();
  dt.items.add(f);
  inp.files = dt.files;
  inp.dispatchEvent(new Event("change", { bubbles: true }));
  return JSON.stringify({ fetched: blob.size, name: f.name });
})()
