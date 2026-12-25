---
name: vibe-zhishi-full
description: >
  End-to-end recipe for producing a complete "Vibe知识大赏"-style Douyin knowledge video from
  a topic to a published post: topic card and research, script on the bar grid, visual
  directions and hook pilot, HyperFrames canvas scenes, SFX stem, BGM drop alignment, the
  mid-film 爆点, audits, covers and copy, then publishing to Douyin. Use when the user wants
  a whole new episode / 做一条新视频 / 从选题开始 / 复刻上次那套流程 / 换电脑接着做 /
  批量做几条, or asks how the whole pipeline works. It chains vibe-zhishi (method),
  vibe-baodian (BGM drop alignment) and vibe-douyin (browser publishing) into one numbered
  pipeline, with a scaffold script (scripts/new_episode.py), a full pipeline reference
  (references/full-pipeline.md), commands, gates, reference numbers and the generic pitfalls.
---

# Vibe 知识视频全流程（选题 → 抖音发布）

> **格式默认（2026-12-24 起）**：新片优先按 `vibe-zhishi/references/vertical-short.md` 做 **1080×1920 竖屏快剪 30–60 s**（20 卡、自裁 10 小节 groove→dip→drop、少字封面、短标题、发布后 7 天自动回评）。**剪辑与音效节奏按 `vibe-baopu`**：切点落 1/8 拍网格、每个视觉跳切带一记对拍音效、dip 压暗降 6 dB 后 drop 重音组合、drop 段每拍低频/每 1/8 拍亮点；**每期写自己的音效包** `scripts/sfx_<slug>.py`（EDL `"sfx_kit"`，模板 `vibe-baopu/scripts/sfx_kit_template.py`），按当期画面写材质音、不跨期共用固定音效表，自写配方全片最多 1–2 次，**`pop`/`pop-high`/`pop-low` 全局禁用**；音效要响、要有身体（归一后 makeup drive 进 `tanh` 软削波，drop 单独加低频与重击增益）；先写 `edl.json`（`make_cues.py` → `cues.json`），成片过 `analyze_beatcut.py --qa`。下面第 2 步起的长片配方（16:9 / 161 s、campaign 网格、多场景）只在用户明确要做横屏长片或歌曲模式时使用；研究/查证/审片/封面/发布的原则两种都适用。

本 skill 是**总控 / 配方**：每一步用哪个 skill、跑哪条命令、看哪些数、避开哪些坑。
方法论原文在 `vibe-zhishi`（上游，必装）；BGM 对位与爆点在 `vibe-baodian`；爆点剪辑/音效/EDL/QA 在 `vibe-baopu`；发布在 `vibe-douyin`。
**skill 里不含任何一期节目的内容**——每一期的选题、场景、音效、配色都写在它自己的 `videos/<slug>/` 里，
这里只有可复用的步骤和模板。

## 开工前（一次性）

1. 五个 skill：`vibe-zhishi`（方法论 + starter + 质量脚本）、`vibe-baodian`、`vibe-baopu`（爆点剪辑：EDL + 音效配方 + `analyze_beatcut.py` QA）、`vibe-douyin`、`vibe-zhishi-full`（本文件）。
   安装：发行包解压后 `bash install.sh`；或手动拷到 `~/.claude/skills/` 并在 `~/.config/opencode/skills/` 建同名软链
   （`ln -s ~/.claude/skills/<name> ~/.config/opencode/skills/<name>`）。
2. 工具：`node` + `npx`（HyperFrames 固定版本 `npx --yes hyperframes@0.8.183`，不要写 @latest）、`ffmpeg` + `ffprobe`、
   `uv`（`uv run --with numpy --with scipy python …`）、`python3`。浏览器发布另需 `browse`（`browse install`）。
3. 自检：`python3 ~/.claude/skills/vibe-zhishi-full/scripts/new_episode.py --help` 不报错即脚本在位。
4. 工作仓库：任意空目录，如 `~/videos-repo/`；新一集放 `videos/<slug>/`。

> 换电脑：把 `vibe-skills-*.zip` 拷过去 → 解压 → `bash install.sh`（或把 zip 里 `README-BOOTSTRAP.md` 整段粘给 opencode）。

## 流水线（每一步的细节 → references/full-pipeline.md）

| # | 步骤 | 用哪个 skill / 文件 | 产出 | 通过标准 |
|---|---|---|---|---|
| 1 | 选题 → 研究 | `vibe-zhishi/references/{topic-selection,research}.md` | `content/RESEARCH.md` | 每条上屏事实有原文 + 链接 + 标注 +「不能说的话」；片尾有示意声明 |
| 2 | 脚本 → 卡拍 | `references/{script,hook,beat}.md`；`beat_grid.py narration --write`；`check_narration.py` | `js/narration.js`、`content/STORYBOARD.md` | 0 error；组/行都在网格上；一行 ≤30 字（钩子 72px ≤22 字） |
| 3 | 视觉方向 + 钩子试点 | `references/visual.md`、`hook.md`；`still.sh`、`hook_strip.sh` | 3 个方向静帧 / 前 17.10 s | 钩子四问过；首 3 s motion 越大越好（参考 hit 3.2–20） |
| 4 | 脚手架 + 场景 | `new_episode.py`；`references/{build,motion,look}.md` | `videos/<slug>/` + `js/{fx,scenes,scenes-b}.js` | `npx hyperframes@0.8.183 check` 0 error；每场景抓帧看内容；主脊图贯穿 |
| 5 | 音效 stem | 长片：`references/sound.md`；`sfxlib.py`、`sfx_mix.py`。v2 快剪：`vibe-baopu` 音效包 + `sfx_kit_template.py` | `sound/make_cues.py` → `assets/sfx-mix.wav`（+ `REPORT.md`、`sound/SFX.md`） | 每条 cue 有画面原因；长片床在 BGM 下 18–26 dB、唯一重音在 bar 22 附近；v2：每期 kit、无 `pop` 族、自写配方 ≤2 次、drop 比 groove 高 ≥0 dB 且低频 ≥1.5 次/s |
| 6 | BGM 对位 + 爆点 | `vibe-baodian`：`bgm_structure.py` → `bgm_sync.py` → `wire_bgm.py` | `sound/BGM.md`、`assets/bgm-synced.wav`、`sound/bgm-plan.json` | `anchors.drop.film ≈ film_target`（bar 22 = 93.62）；title lift ≈ bar 4；闪白在 bar 22 前 0.10 s 起亮 |
| 7 | 检查 → 渲染 → 两版 | `check` → `render` → remux → ebur128 | `renders/<slug>_<date>.mp4`、`…_sfx-only.mp4`、`sound/MIX.md` | check 0 error；全混版 ≈ −14 LUFS、TP ≤ −1.5 dBTP；SFX-only 为 stem 原值；1920×1080 30fps 161.000 s |
| 8 | 审片 | `frame_audit.py`、`motion_audit.py`、`beat_grid.py video`；`references/review.md` | `review/review.md` + 报告 | EMPTY 0；THIN ≤5 且不连续；beat_grid bar ≥25%、half-bar ≥35%；写清已知项与「测不出的」 |
| 9 | 封面 / 帧 / 文案 | `clean_frame.sh`、`make_covers.py`、`references/publish.md` | `publish/covers/*`（含 `_grid.jpg`）、`publish/发布文案.md`、`publish/抖音发布包.md` | 3:4 封面大标题 ≥75% 宽；六平台文案齐 |
| 10 | 发抖音 | `vibe-douyin/SKILL.md` | 已发布作品（短标题 ≤12 字 + 1 句正文 + 热词话题 + 封面；**不发作者评论/不置顶/不写二楼**） | 作品状态正常；标题/正文/话题读回一致 |

时间参考：研究+脚本 1–2 h；十几~几十个场景 半天到一天；渲染 3–4 min/次；审片 2–3 轮。多集批跑用 `vibe-baodian/scripts/batch.py`（analyze→sync→wire→check→render→mux→measure）。

## 起手式（新的一集，复制即用）

```bash
python3 ~/.claude/skills/vibe-zhishi-full/scripts/new_episode.py \
    --slug <slug> --accent "#<主题色>" --accent-hot "#<主题色的亮版>" --title "<标题>"
cd videos/<slug> && npx --yes hyperframes@0.8.183 check    # 应 0 error
```

之后按上表 1→10。配色、主脊图、场景、音效全部由**当期**的选题决定，不要沿用别的期。
发行包 `repo/` 里的样例工程只作**参考实现**读（`js/fx.js` 助手、`js/scenes*.js` 写法、`js/main.js` 时间线、`sound/make_cues.py`），
它的主题、颜色、场景、文案都不是模板。

## 面板数字（一次真实 161 s 片子的实测，只作量级参照，不是硬指标）

- 网格：B0=0.092 · 拍 1.0628 · 小节 4.2514 · bar 4=17.097 标题 · bar 18=76.614 dip · bar 22=93.619 twist · bar 35=148.89 金句 · bar 37=157.39 end card（亮到最后不淡黑）。
- 解说规模：36 组 / 66 行 / 581 字；check_narration 0 error；beat_grid narration 36/36。
- beat_grid video：bar 40–42% · half-bar 50–52% · beat 45% · eighth 28%（目标 bar≥25 / half≥35）。
- frame_audit（2 fps，322 帧）：median struct ≈0.31 · EMPTY 0 · THIN 5（不连续）· FLOOD 22（主体自身发亮）· HOOK 1（首 3 s motion 2.1）。
- motion_audit：HOLD 1–2 · JOLT 2–3（爆点闪白、金句 swell 属设计内）· POP 220+（逐格点亮画法本身）。
- 全混版：≈ −14.3 LUFS · TP −1.7 dBTP · LRA 1.9 · AAC 256k；SFX-only：≈ −32.6 LUFS · TP −5.1 dBTP · LRA 15.2 · AAC 192k。
- 发布：标题 30/30 字、正文 597 字、话题 4 个、横 16:9 + 竖 3:4 封面、自主声明「内容为个人观点或见解」。
  这些数字**每期都不同**；skill 里只给量级，具体值以当期的 `sound/MIX.md`、`review/review.md` 为准。

## 坑位速查（通用，详见 `references/full-pipeline.md` §12）

- 画面：别停在全暗/色块；用 `FX.glow / FX.shaft / FX.motes` + `VZ.L.post` halation；每个机制「活」起来；转场 blur crossfade 中心在小节正拍。
- 爆点：BGM 的真 drop 用 `bgm_sync.py` 搬到 bar 22，不要另造 riser；闪白径向渐变 + screen + 0.5–0.72 峰，别整屏白；它会让 motion_audit 多 1 条 JOLT（设计内）。
- 渲染后 AAC 过冲：全混版若 TP > −1.5 dBTP，remux 时 `-af volume=-0.36dB` 并同步调 `data-volume`。
- 音效（v2 通用规则）：每期 `scripts/sfx_<slug>.py` 按画面自写、不跨期共用；自写配方全片 ≤2 次；`pop/pop-high/pop-low` 禁用（`edl.py` 直接报错）；音效要厚要响（makeup + `tanh` 软削波，drop 加低频/重击）；音效卡号按渲染器 `floor(t / card_len)` 对齐，别按 beat/2 猜。
- 抖音网页版：>50 MB 视频不能走 `browse.upload` → `vibe-douyin/scripts/serve_cors.py` + `upload_video.js`；「添加音乐→使用」不生效（以原声发）；不发作者评论/不置顶/不写二楼；发布可能触发扫码/短信验证（handoff 给用户）。
- 别擅自删稿重发；别写 `@latest`；别把 `Date.now()/Math.random()` 写进场景。

## 文件

- `SKILL.md` — 本总控。
- `references/full-pipeline.md` — 11 步详表 + 12 条坑 + 文件地图。
- `scripts/new_episode.py` — 从 `vibe-zhishi/assets/starter` 生成新集目录（幂等）：fx.js 存根、主题色替换、truepeak ceiling、去预览 bgm、脚本列表、meta/package/README。
- `README-BOOTSTRAP.md` — 给另一台电脑上的 opencode 的安装+开工说明（可整段粘贴）。
- 安装：`install.sh`（在发行包顶层，随 zip 一起）。
