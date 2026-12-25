#!/usr/bin/env python3
"""new_episode.py - scaffold a new Vibe知识大赏 episode project from the starter.

    python3 new_episode.py --slug my-episode --accent "#E8C277" --accent-hot "#FFF1CC" --title "…" --duration 161

What it does (all idempotent — never overwrites js/narration.js, js/fx.js, js/scenes.js, js/scenes-b.js if present):
  1. copies the starter from vibe-zhishi/assets/starter (index.html, js/{beats,lib,silhouettes,kit,look,narration,scenes-a,main}.js,
     assets/fonts) into videos/<slug>/, adds a js/fx.js stub (generic 2D drawing helpers: rr / glow / line / text / ink / motes / shaft / panel / vignette),
     and renames scenes-a.js → scenes.js. main.js is rewritten to load scenes.js + scenes-b.js.
  2. patches index.html to the production skeleton: HTML is kept from the starter, but
       - #root gets data-fx-chain true-peak ceiling (-1.5 dBTP)   [sound.md §4]
       - the preview-only <audio id="bgm" … data-volume="0.92"> is removed (wire_bgm.py adds the real one later)
       - the accent colour in .kw / .gold / #bloom is replaced with --accent (rgba from --accent)
       - js/fx.js, js/scenes-b.js are added to the script list
  3. makes the folders content/, sound/, publish/{covers,frames}, review/, renders/, assets/bgm/ and writes
       meta.json, package.json (pinned hyperframes 0.8.183), hyperframes.json, README.md (filled skeleton)
  4. GO.next: run `npx --yes hyperframes@0.8.183 check` inside the new folder — it passes on the starter scenes.

The starter itself stays untouched; vibe-zhishi's references/research/script/hook/visual... remain the authoring guide.
"""
import argparse
import json
import os
import re
import shutil
import stat
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

FX_STUB = r'''/* Drawing helpers (canvas 2D, deterministic in t). Generic helpers: 
   a palette FX.C, rounded rect, glow, line, gold stroke, text/ink (blur-in), motes, light shaft, panel, die, vignette.
   Grow this file with whatever the episode's scenes need; every helper takes the 2D context g as first argument. */
(function () {
  const FX = (window.FX = {});
  FX.C = {
    G: ACCENT, GH: ACCENT_HOT, FG: "#EFE7D6", COOL: "#9FB9C9", RED: "#D9483B",
    DIM: "#9A9488", MUT: "#5F5B53", BG: "#07070B", STEEL: "#181720", WARM: "#B9865A",
  };
  const TAU = Math.PI * 2;
  FX.rr = function (g, x, y, w, h, r) {
    r = Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2);
    g.beginPath();
    g.moveTo(x + r, y); g.lineTo(x + w - r, y); g.quadraticCurveTo(x + w, y, x + w, y + r);
    g.lineTo(x + w, y + h - r); g.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    g.lineTo(x + r, y + h); g.quadraticCurveTo(x, y + h, x, y + h - r);
    g.lineTo(x, y + r); g.quadraticCurveTo(x, y, x + r, y); g.closePath();
  };
  FX.glow = function (g, x, y, r, rgb, a) {
    if (a <= 0 || r <= 0) return;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, `rgba(${rgb},${a})`); gr.addColorStop(0.45, `rgba(${rgb},${a * 0.38})`); gr.addColorStop(1, `rgba(${rgb},0)`);
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  };
  FX.line = function (g, pts, color, w) {
    if (pts.length < 2) return;
    g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
    g.strokeStyle = color; g.lineWidth = w; g.lineCap = "round"; g.lineJoin = "round"; g.stroke();
  };
  FX.goldStroke = function (g, x0, y0, x1, y1) {
    const gr = g.createLinearGradient(x0, y0, x1, y1);
    gr.addColorStop(0, "rgba(255,214,150,0.95)"); gr.addColorStop(0.5, ACCENT_RGB.replace(")", ",0.9)").replace("rgb(", "rgba(") ); gr.addColorStop(1, "rgba(96,64,32,0.85)");
    return gr;
  };
  FX.text = function (g, str, x, y, o) {
    o = o || {};
    const fam = { song: '"Songti SC", serif', kai: '"Kaiti SC", serif', mono: '"IBM Plex Mono", monospace', bask: 'Baskerville, serif' }[o.fam || "song"];
    g.save();
    g.font = `${o.italic ? "italic " : ""}${o.weight || 400} ${o.size || 26}px ${fam}`;
    g.textAlign = o.align || "left"; g.textBaseline = o.base || "alphabetic";
    g.letterSpacing = (o.ls || 0) + "px";
    g.fillStyle = o.color || FX.C.FG;
    if (o.shadow) { g.shadowColor = o.shadow; g.shadowBlur = o.blur || 18; }
    g.globalAlpha *= (o.a === undefined ? 1 : o.a);
    g.fillText(str, x, y);
    g.restore();
  };
  FX.ink = function (g, str, x, y, o, k) {
    if (k <= 0) return;
    const p = Math.min(1, k), e = 1 - Math.pow(1 - p, 3);
    g.save();
    g.filter = `blur(${((1 - e) * 16).toFixed(2)}px)`;
    FX.text(g, str, x, y, Object.assign({}, o, { a: (o.a === undefined ? 1 : o.a) * e }));
    g.restore();
  };
  FX.motes = function (g, t, seed, n, cx, cy, rx, ry, color, a) {
    for (let i = 0; i < n; i++) {
      const h = (k) => { const v = Math.sin(i * 127.1 + k * 311.7 + seed) * 43758.5453; return v - Math.floor(v); };
      const ang = h(1) * TAU + t * (0.05 + 0.08 * h(2));
      const rr = Math.sqrt(h(3));
      const x = cx + Math.cos(ang) * rx * rr, y = cy + Math.sin(ang) * ry * rr + Math.sin(t * 0.6 + i) * 14;
      const tw = 0.45 + 0.55 * Math.sin(t * (0.8 + h(4)) + i * 1.7);
      g.save(); g.globalAlpha *= a * Math.max(0, tw); g.fillStyle = `rgb(${color})`;
      g.beginPath(); g.arc(x, y, 1.2 + 1.8 * h(5), 0, TAU); g.fill(); g.restore();
    }
  };
  FX.shaft = function (g, x, y, w0, w1, len, ang, rgb, a) {
    g.save(); g.translate(x, y); g.rotate(ang);
    const gr = g.createLinearGradient(0, 0, 0, len);
    gr.addColorStop(0, `rgba(${rgb},${a})`); gr.addColorStop(1, `rgba(${rgb},0)`);
    g.fillStyle = gr; g.beginPath(); g.moveTo(-w0 / 2, 0); g.lineTo(w0 / 2, 0); g.lineTo(w1 / 2, len); g.lineTo(-w1 / 2, len); g.closePath(); g.fill();
    g.restore();
  };
  FX.panel = function (g, x, y, w, h, r, fill, stroke, sw) {
    FX.rr(g, x, y, w, h, r);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = sw || 2; g.stroke(); }
  };
  FX.vignette = function (g) {
    const gr = g.createRadialGradient(960, 486, 520, 960, 540, 1150);
    gr.addColorStop(0, "rgba(2,3,6,0)"); gr.addColorStop(1, "rgba(2,3,6,0.62)");
    g.save(); g.fillStyle = gr; g.fillRect(0, 0, 1920, 1080); g.restore();
  };
})();
'''

README_TPL = """# {slug}（Vibe知识大赏 格式）

用 `vibe-zhishi` + `vibe-baodian` + `vibe-douyin` 三个 skill 做的抖音知识视频。

## 规格

- 1920×1080 横屏 · 30 fps · {duration} s · 无旁白（屏幕文字即解说）
- 节拍网格：B0 = 0.092 s · 一拍 1.0628 s · 一小节 4.2514 s（campaign 网格；换曲/加爆点见 `vibe-baodian`）
  - bar 4 = 17.10 s 标题 · bar 18 = 76.62 s dip · bar 22 = 93.62 s twist（全片最重一击）· bar 35 = 148.89 s 金句 · bar 37 = 157.39 s end card
- 画面：全部 canvas 2D 程序化绘制（`js/fx.js` + `js/scenes.js` + `js/scenes-b.js`），每帧是时间 t 的纯函数
- 音效：`sound/make_cues.py` → `sound/cues.json` → `assets/sfx-mix.wav`（F 大调，程序化合成）

## 流程（每一步对应一个 skill）

1. 选题 / 研究 → `vibe-zhishi`（`references/topic-selection.md`, `research.md`）→ 写 `content/RESEARCH.md`
2. 脚本卡拍 → `references/script.md`, `hook.md`, `beat.md` → 写 `js/narration.js` → `check_narration.py` → `beat_grid.py narration --write`
3. 三个视觉方向 / 钩子试点 → `references/visual.md`；`vibe-zhishi/scripts/still.sh`、`hook_strip.sh`
4. 场景全建 → `references/build.md`、`motion.md`、`look.md`；场景写进 `js/scenes*.js`；`hyperframes check`
5. 音效 → `references/sound.md`；`sound/make_cues.py` → `sfx_mix.py`
6. BGM 对位 + 中间的爆点 → `vibe-baodian`：`bgm_structure.py` → `bgm_sync.py` → `wire_bgm.py`
7. 审片 → `references/review.md`：`frame_audit.py` / `motion_audit.py` / `beat_grid.py video` → 写 `review/review.md`
8. 封面与文案 → `references/publish.md`：`clean_frame.sh`、`make_covers.py`、`publish/发布文案.md`、`publish/抖音发布包.md`
9. 发布抖音 → `vibe-douyin`：网页版创作者中心上传、填表、发布、回评、看数据

## 成片

| 文件 | 声轨 | 用途 |
|---|---|---|
| `renders/{slug}_<date>.mp4` | BGM + stem | B站 / 小红书 / YouTube |
| `renders/{slug}_<date>_sfx-only.mp4` | 仅 stem | 抖音 / 快手 / 视频号（原声开） |
"""


def copy_if_missing(src, dst):
    if not os.path.exists(dst):
        shutil.copy2(src, dst)
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--root", default=os.path.expanduser("~/videos-repo"))
    ap.add_argument("--accent", default="#E8C277")
    ap.add_argument("--accent-hot", default="#FFF1CC")
    ap.add_argument("--duration", type=float, default=161)
    ap.add_argument("--title", default="")
    ap.add_argument("--starter", default="", help="vibe-zhishi/assets/starter dir (default: search ~/.claude and <root>/.claude)")
    a = ap.parse_args()
    # locate vibe-zhishi's starter
    cands = [a.starter] if a.starter else []
    cands += [os.environ.get("VIBE_ZHISHI_DIR", ""),
              os.path.expanduser("~/.claude/skills/vibe-zhishi"),
              os.path.join(a.root, ".claude", "skills", "vibe-zhishi"),
              os.path.expanduser("~/.config/opencode/skills/vibe-zhishi")]
    STARTER = next((p for p in (a.starter, os.environ.get("VIBE_ZHISHI_DIR", ""), os.path.expanduser("~/.claude/skills/vibe-zhishi"), os.path.join(a.root, ".claude", "skills", "vibe-zhishi"), os.path.expanduser("~/.config/opencode/skills/vibe-zhishi"))
                    for p in [os.path.join(p, "assets", "starter") if p and not p.endswith("starter") else p]
                    if p and os.path.isdir(p)), None)
    if not STARTER:
        sys.exit("vibe-zhishi starter not found; pass --starter /path/to/vibe-zhishi/assets/starter or install vibe-zhishi")
    dst = os.path.join(a.root, "videos", a.slug)
    os.makedirs(dst, exist_ok=True)
    for sub in ("js", "assets/fonts", "content", "sound", "publish/covers", "publish/frames", "review", "renders", "assets/bgm"):
        os.makedirs(os.path.join(dst, sub), exist_ok=True)

    # 1. starter files
    copy_if_missing(os.path.join(STARTER, "index.html"), os.path.join(dst, "index.html"))
    for f in ("beats.js", "lib.js", "silhouettes.js", "kit.js", "look.js", "narration.js", "main.js"):
        copy_if_missing(os.path.join(STARTER, "js", f), os.path.join(dst, "js", f))
    copy_if_missing(os.path.join(STARTER, "js", "scenes-a.js"), os.path.join(dst, "js", "scenes.js"))
    for f in os.listdir(os.path.join(STARTER, "assets", "fonts")):
        copy_if_missing(os.path.join(STARTER, "assets", "fonts", f), os.path.join(dst, "assets", "fonts", f))

    # 2. js/fx.js stub with the episode accent
    fx_p = os.path.join(dst, "js", "fx.js")
    if not os.path.exists(fx_p):
        hexc = a.accent.lstrip("#")
        r, g, b = int(hexc[0:2], 16), int(hexc[2:4], 16), int(hexc[4:6], 16)
        s = FX_STUB.replace("ACCENT_RGB", f"rgb({r},{g},{b})").replace("ACCENT_HOT", json.dumps(a.accent_hot)).replace("ACCENT", json.dumps(a.accent))
        # goldStroke middle stop
        s = s.replace('ACCENT_RGB.replace(")", ",0.9)").replace("rgb(", "rgba(") )', f'"rgba({r},{g},{b},0.9)"')
        with open(fx_p, "w") as fh:
            fh.write(s)

    # 3. index.html patches (idempotent)
    hp = os.path.join(dst, "index.html")
    html = open(hp).read()
    hexc = a.accent.lstrip("#")
    r, g, b = int(hexc[0:2], 16), int(hexc[2:4], 16), int(hexc[4:6], 16)
    # accent colours
    html = html.replace("#E8C277", a.accent).replace("#FFF1CC", a.accent_hot)
    html = html.replace("rgba(232, 194, 119,", f"rgba({r}, {g}, {b},").replace("rgba(232, 194, 119,", f"rgba({r}, {g}, {b},")
    html = re.sub(r"rgba\(232, *194, *119,", f"rgba({r}, {g}, {b},", html)
    # true-peak ceiling + no preview-only bgm audio + script list
    if "data-fx-chain" not in html:
        html = html.replace('data-height="1080">', 'data-height="1080" data-fx-chain="{&quot;version&quot;:1,&quot;nodes&quot;:[{&quot;type&quot;:&quot;truepeak&quot;,&quot;id&quot;:&quot;m1&quot;,&quot;label&quot;:&quot;Delivery ceiling&quot;,&quot;params&quot;:{&quot;ceiling&quot;:-1.5,&quot;lookahead&quot;:3,&quot;release&quot;:80}}]}">', 1)
    html = re.sub(r'\s*<audio id="bgm"[^>]*></audio>', "", html, count=1)
    html = html.replace('<script src="js/scenes-a.js"></script>', '<script src="js/fx.js"></script>\n    <script src="js/scenes.js"></script>\n    <script src="js/scenes-b.js"></script>') if 'js/scenes-a.js' in html else html
    if 'js/scenes-b.js' not in html:
        html = html.replace('<script src="js/scenes.js"></script>', '<script src="js/scenes.js"></script>\n    <script src="js/scenes-b.js"></script>') if 'js/scenes.js' in html else html
    html = html.replace('data-duration="161"', f'data-duration="{a.duration:g}"')
    open(hp, "w").write(html)

    # 4. main.js rewrite: load both scene files (starter main.js references only the sample scenes)
    mp = os.path.join(dst, "js", "main.js")
    main_src = open(mp).read()
    if "window.SCENE_FILES" not in main_src:
        # the starter main.js is generic: it builds window.SCENES from whichever files are loaded. Keep it.
        pass
    # 5. empty scenes-b.js so the script tag never 404s
    sb = os.path.join(dst, "js", "scenes-b.js")
    if not os.path.exists(sb):
        open(sb, "w").write("/* Second half of the scenes (develop / recap / quote / end card), same shape as js/scenes.js. */\n")

    # 6. project metadata
    for fn, body in (("meta.json", {"id": a.slug, "name": a.slug}),):
        p = os.path.join(dst, fn)
        if not os.path.exists(p):
            json.dump(body, open(p, "w"), ensure_ascii=False)
    pkg = os.path.join(dst, "package.json")
    if not os.path.exists(pkg):
        json.dump({"name": a.slug, "private": True, "type": "module",
                   "scripts": {"dev": "npx --yes hyperframes@0.8.183 preview", "check": "npx --yes hyperframes@0.8.183 check",
                               "render": "npx --yes hyperframes@0.8.183 render", "publish": "npx --yes hyperframes@0.8.183 publish"}},
                  open(pkg, "w"), ensure_ascii=False, indent=2)
    hf = os.path.join(dst, "hyperframes.json")
    if not os.path.exists(hf):
        json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                   "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
                   "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
                   "media": {"autoProxy": True}, "authoringSkill": "general-video"}, open(hf, "w"), indent=2)
    rp = os.path.join(dst, "README.md")
    if not os.path.exists(rp):
        open(rp, "w").write(README_TPL.format(slug=a.slug, duration=f"{a.duration:g}", title=a.title or a.slug))
    ap2 = os.path.join(dst, "AGENTS.md")
    if not os.path.exists(ap2):
        open(ap2, "w").write("# HyperFrames Composition Project\n\n- 这个项目由 vibe-zhishi starter 生成；发布类流程见 vibe-douyin skill。\n- 改完任何 html/js 先跑 `npx --yes hyperframes@0.8.183 check`（0 error 再继续）。\n")
    print(f"scaffolded {dst}")
    print("next: cd", dst, "&& npx --yes hyperframes@0.8.183 check")


if __name__ == "__main__":
    main()
