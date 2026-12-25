---
name: vibe-zhishi
description: >
  End-to-end production of "Vibe知识大赏"-style Douyin knowledge videos. From 2026-12-24 the
  default format is vertical 9:16 fast-cut, 30–60 s, no voiceover: on-screen text is the
  narration, each card ~2 beats, hook in the first 2 s, dip then drop on the music's real
  beat, short title and few-word cover. (The older 16:9 ~161 s long format is legacy/optional,
  kept in the reference files; song mode still exists.) Covers topic selection, fact-checking,
  short vertical script, canvas-2D single-composition HyperFrames build on a spliced BGM
  (groove → dip → drop), SFX stem, QA, covers and publish kit.
  Use this whenever the user wants a new episode or a 知识视频. Also use it when they bring a 选题
  (an infographic, a post caption, a single topic word), ask for topic ideas, want a song or rap
  about a topic (Suno, 说唱, 歌词, 先出歌再做视频), bring a song to build a film on, want to revise
  an episode under videos/, or ask why their videos get little traffic (流量不行), how to improve
  the opening hook (开头/钩子/前三秒), 卡点 or BGM rhythm, or the covers (封面).
  It applies whenever they mention Vibe知识大赏 or the genre's benchmark creators (叁号暗房, 比特新语),
  even if they don't name this skill.
---

# Vibe 知识视频

This skill turns a topic into a finished, previewable video that should feel **stunning, intuitive and trustworthy**, and that people do not swipe away:
- **Stunning**: the first frame is already beautiful.
- **Gripping**: one subject the eye lands on in frame 0, a change in the first 3 s, the topic named by 8.6 s, and every change of the picture on the music's beat.
- **Intuitive**: a viewer with the sound off can say what every scene shows.
- **Trustworthy**: every claim on screen has a source.

Two episodes were made before this skill existed: `videos/world-essence` 《世界的本质》 and `videos/dao-ten-layers` 《道·十层宇宙》. The second one is the quality bar. Its first cut used abstract rings, discs and particle bands, and the user rejected it as "不够惊艳…不够直观". The illustrated ten-world tower with a camera dive is what they accepted. Most of this skill exists so the next episode starts at that bar instead of rediscovering it.

The production stack is **HyperFrames** (HTML + GSAP, deterministic, rendered frame by frame). Load the `hyperframes` skill for framework rules; this skill covers what to make and how to make it good.

## 默认格式：竖屏快剪 v2（2026-12-24 起）

用户原话：「标题太多文字了，这么做根本没用流量，换一种风格」「后面风格都换，skill 里面写」。
**所有新片默认按 `references/vertical-short.md` 做**（先读它；通用规范，不含任何一期节目内容）：1080×1920 竖屏 30 fps、30–60 s（默认 20 卡 × 2 拍 ≈ 42.6 s = 10 小节）、每 ~2.1 s 一卡、每卡一句事实 + 一个巨大 canvas 主体，硬切在拍上；音乐自己裁：6 小节强 groove → 2 小节 dip → 2 小节 drop，drop 落在 8×bar（示例量级 34.0 s）；全片一个单 `<canvas>` 时间纯函数 + 两轨 `<audio>`（bgm + sfx-mix）；粗黑体大字、三色 + 一警示色、数字巨大、对比双柱；结尾 CTA 让观众一个字/一个数字就能答（报坐标 / 投票）；封面少字（2 行重字 + 一行副标，9:16 + 3:4）；发布全混版，短标题 ≤12 字、正文 1 句 ≤30 字、话题 3–5 个（垂类固定 1–2 + 实体词 1–2 + 相关热词 0–1，无关热词最多 1 个）；**不发作者评论/不置顶/不写二楼**；发布后 7 天内按需回读者评论（`vibe-douyin`）。

**剪辑语法统一走 `vibe-baopu`**（爆点剪辑，2026-12-24 起；用户原话「这种视频会有很多音效，以及视频跳动和音效匹配…后面的风格尽量用这种」）：切点只能落在 `phase + k×beat/8` 网格上；**每个视觉跳切都要有一记对拍音效**（`whoosh` 换景 / `impact` 砸入 / `tick` 数字 / `rip` 切断 / `chime` 揭示）；全片 55–70% 处给 8–14 s 的 dip（压暗、BGM 压 −6 dB、切速减半），末 1–2 小节 riser，drop 正拍用 `boom + whoosh-short + sparkle + chime` 四连 + 闪白 + 震动 + RGB 分离；drop 段每拍一记低频 impact、每 1/8 拍一记轻高频亮点、每 2 拍切一镜。先写 `edl.json`（`vibe-baopu/references/edl-template.md` 的格式，`vibe-baopu/scripts/edl.py` 校验并生成 `cues.json`），再写画面；成片必须过 `vibe-baopu/scripts/analyze_beatcut.py --qa`（切点落拍 ≥70%、每切有强 onset ≥80%、dip ≤−4 dB、drop ≥+0 dB、drop 低频 ≥1.5 次/s；I −13.5±0.7 LUFS、TP ≤ −1.5 dBTP）。

默认工作流（每个 Gate 才停下问用户，其余直接做完）：

1. **选题 → 研究**：`references/topic-selection.md`、`research.md` → `content/RESEARCH.md`（原文 + 标注 + 不能说的话；数字口径以它为准）。
2. **脚本 → 20 卡**：按 `references/vertical-short.md` §4 写卡片表（每卡 kicker / art / ≤3 行字 / 拍点）→ 第一版先写卡 1–2 与 17–20（钩子 + drop + CTA）给用户过目（Gate A）。
3. **搭 v2 工程**：新建 `v2/`（结构见 `references/vertical-short.md` §7：`index.html` 单 `<canvas>` + 两轨 `<audio>`、`js/engine.js` 通用绘图原语、`js/film.js` 当期 20 卡、`build_audio.py`、`make_cover.py`、`still.sh`；字体/GSAP 从旧工程或 `assets/starter/assets` 复制）→ 写 `js/film.js`（CARDS 的 art + lines）→ `build_audio.py` 拼 BGM/混 SFX → `npx --yes hyperframes@0.10.63 check`。旧的 `vibe-zhishi-full/scripts/new_episode.py` 仍只生成 16:9 长片 starter（legacy）。
4. **审片**：先写 `edl.json`（`vibe-baopu`：每镜拍数、每跳音效、dip/drop 位置）→ `edl.py --cues` 出 SFX 时间表，混音、画面都读它 → `render -o renders/<slug>-v2.mp4`（~25 s）→ 每卡抽一帧拼 5×4 联络表 + 读前 3 s 单帧 → 修字/遮/暗/节奏 → `analyze_beatcut.py out.mp4 --dip <s> --drop <s> --qa` 过阈值 + 量 `ebur128`（≈ −13.5 LUFS，TP ≤ −1.5 dBTP）。
5. **封面与发布包**：`make_cover.py` 出 9:16 + 3:4 少字封面；写 `v2/publish/publish-kit.md`（≤12 字标题 / 1 句正文 / 热词话题 / 回复口径 / 来源；不写置顶）→ 发布走 `vibe-douyin`（`references/vertical-short.md`）→ 登记作品 + 更新 `douyin-watch-all` 巡检。

## 旧长片格式（legacy，仅在用户明确要做 16:9 长片或歌曲模式时用）

以下关于 16:9 / 161 s / campaign 网格 / 17 s 钩子试点 / 三个视觉方向 / FrameVelo 的内容都保留为长片方法与素材库；做竖屏快剪时不需要走这些 Gate，只借它们的选题、查证、审片和素材。

- 1920×1080, 30fps, about 161s. On-screen Chinese text is the narration; there is no voiceover.
- Sound: the campaign BGM plus a sound-effects stem: ambience for each world and exact sounds on what the picture does, measured and placed under the music. Method in `references/sound.md`.
- Music: 用户在 `videos/<slug>/assets/bgm/` 自备一首已授权的曲目（skill 不内置任何音乐）。长片用固定网格（B0=0.092 s，一拍 1.0628 s，一小节 4.2514 s：bar 4 标题、bar 18 dip、bar 22 twist、bar 37 end card）或先量曲子的拍/能量图（`scripts/bgm_map.py`、`vibe-baodian`）；歌曲模式见 `references/song.md`（歌词即解说、日式/逐字卡拉 OK 字幕、长度随歌；不要从 intro 起，从第一句歌词前一拍或 drop 前 1–2 小节起，并告诉用户起点偏移）。
- 不要烧账号名；发布文案见 `references/publish.md`（旧横屏模板）与新默认 `vibe-douyin/references/vertical-short.md`。
- 用户审片与渲染：长片按旧法（Studio 预览 / `scripts/render.sh` 或 `npx hyperframes render`，全混 + SFX-only 两版）。

## Workflow and gates

> 以下 Gate 与步骤是**旧长片**的流程；默认竖屏快剪按上一节的 5 步走（Gate A 只过一次脚本，成片后直接审片）。

1. **Topic → Gate A.** Follow `references/topic-selection.md`. Start from what is proven hot: top #Vibe知识大赏 videos and viral 图文 diagrams. Then generate candidate cards, or run a topic the user brought through the same card. Topics are never tied to an account name. Present the top 3 and let the user pick. A user-brought topic still gets a card: its spine image, twist and the claims in its source material that can't be used.
2. **Research.** Follow `references/research.md`. Write `content/RESEARCH.md`. Check every quote word for word against a primary text, label every claim, and list what must not be said.
3. **Script.** Follow `references/script.md`, and `references/hook.md` for the first 17 s: write three hooks in three of its shapes and keep the fastest. Fit the narration to the BGM grid and choose the 锚词. Write `js/narration.js`, run `scripts/check_narration.py`, then `scripts/beat_grid.py narration … --write` to put every group on a beat.
4. **Three visual directions → Gate B.** Follow `references/visual.md`, section "Three directions". Make three stills of the opening shot, each with its own palette, rendering style and spine-image treatment. Show them together with the script, and let the user pick a direction or fix lines.
5. **Hook pilot → Gate C.** Build the first 17 s (hook and title) properly, on the beat, with the BGM. Render it (`scripts/render.sh videos/<slug> --frames 510`, under a minute), make the hook strip next to a reference hit (`scripts/hook_strip.sh`) and answer the four questions in `hook.md` §5 before showing it in Studio. The hook decides retention: our first four episodes were beautiful and still lost viewers in these seconds.
6. **Full build.** Follow `references/build.md`. Work scene by scene, with every scene change, entrance and mechanism event timed from `VZ.G` (`references/beat.md`). After each scene, snapshot and read the contact sheet. Finish with `hyperframes check` at 0 errors, then open the preview (Gate D).
7. **Revise** on the user's notes, then three passes before export:
   - **Look pass** (`references/look.md`): every world becomes a lit room — halation on every canvas scene (`VZ.L.post`), a painted backdrop with parallax, light shafts and motes, lens bokeh, real materials (brass, hot iron, paper, cloth, water at night, membranes with fibres, brass rules with true ticks, bone), a world inside something cut open lengthwise, people as lit silhouettes with period cues and gestures, a loupe for whatever is too small to see, the hook's promise paid in 3 s. 傅里叶's first cut had 52 thin and 9 empty frames out of 322; after this pass, 13 and 1; after a second round on the sparsest stretches of the per-second table (night water, a loupe, a membrane over a rule), 6 and 0.
   - **Motion pass** (`references/motion.md`): every mechanism shown changing live (the thread peels, the circle arrives and bends the trace, the square sharpens while drawn), newcomer flashes, cooling trails, ambient life per world, three to five transitions with a cause. The first cut of 傅里叶 told the story; the user called its maths "不够生动" until this pass.
   - **Sound pass** (`references/sound.md`): recordings from Openverse for the world's sounds, the foley library for what follows the picture, instrument notes in the BGM's key on the reveals (`beat.md` §6), a cue sheet computed from the scene code's own easings, one stem next to the BGM, levels set by numbers.
8. **Score it, then export.** Follow `references/review.md`: run `scripts/frame_audit.py` (what is in each frame), `scripts/motion_audit.py` (what happens between frames) and `scripts/beat_grid.py video` (how many of the biggest changes land on the beat) on the render, score the five dimensions with evidence, and tell the user what none of them can judge. Nothing in the film may switch on or off in one frame: 傅里叶's first motion audit found six lights that did, none visible in a still (`motion.md` §2).
9. **Export and publish kit.** Follow `references/publish.md`.
   - Verify the newest render in `renders/` with ffprobe; the user often exports from Studio.
   - Grab clean frames with `scripts/clean_frame.sh` and generate every platform's cover with `scripts/make_covers.py`. Design the 3:4 first (the profile grid): a heavy 2–4 字 title across ≥ 75% of the width, a hook line that is a question or a claim that sounds wrong with one word in orange, one bright subject. Read `covers/_grid.jpg` (`publish.md` §3).
   - Write `publish/发布文案.md`: title, body and tags for 抖音, 快手, 视频号, 小红书, B站 and YouTube, in the user's caption voice, with sources and credits.

**In song mode** (`references/song.md`), steps 2–3 become: research → lyrics and the Suno prompt (Gate S1: the user approves them before credits are spent) → generate two takes and let the user pick one (Gate S2) → map the song with `scripts/song_map.py` (beats, the cut, the length, the lyric timing), whose karaoke draft becomes `js/narration.js`. Steps 4–9 are the same, timed to the song's beats.

When the user delegates ("按你的想法来", "直接做"), you may skip Gate B. Still stop at Gate C unless they explicitly say to finish without stopping. Show the hook first, then build on.

## What makes it stunning (read `references/visual.md` before designing anything)

1. **Open on the money shot as one big subject, and pay the hook's promise in 3 s.** Frame 1 is the most spectacular, recognizable image of the topic, one thing in the middle that the eye lands on, with something already changing; the words say what the picture shows, readable by 0.5 s; the topic's word lands big on 8.59 s. Not a black screen, a title card, thin lines, a busy panorama or a mechanism part. `references/hook.md` has the measured comparison with the hits and the four-question test.
2. **One spine image that transforms.** Use a single world the film keeps returning to and changing: 37 windows → their lamps → stars; the tower → forming → ranked → falling water → its reflection. It makes 160 seconds feel like one place.
3. **Every named thing gets a concrete picture.** Gods, palaces, animals, a town, fire — not colored swatches, dots or labels alone. Run the muted-viewer test on every scene.
4. **Mechanisms become physical transformations.** Qi became clouds, mountains and a person, then pines, deer and a river. Layers condensed from the top down, the top ones floating and the bottom ones heavy and still.
5. **A continuous camera through one world, on the music**: dives, push-ins, pull-backs, starting on a beat and arriving on a downbeat. Scene changes are soft blur crossfades centred on downbeats, not slide cuts. Every change of the picture sits on the BGM's grid (卡点, `references/beat.md`).
6. **Designed light, in a room.** A dark ground; one accent color that belongs to the key concept; backlit silhouettes with small bright accents; halation on everything that glows; a dim room behind every mechanism (`references/look.md`). Give each episode its own palette.
7. **Ambient life.** Something is always moving: rays, birds, smoke, flames, water. Every motion is a pure function of time.

## Writing rules (details in `references/script.md`)

- Aim for ≤16 characters per line (18 at most), ≤2 lines on screen, about 2–3.5s per line and 4–5 字/秒. Mark one gold keyword per line with `[ ]`.
- 句号 is normal in this genre; the reference videos use it on 25–68% of lines. Keep 破折号 rare (≤3 per film). Use 分号 only inside a parallel pair.
- Hooks speak to "你": a life moment, or a question the viewer instantly answers in their head. The first line carries the film's contrarian point (「你以为……」 → 「但它从来不是」), not a mood or a hypothetical: DOU+ graded our first two episodes C 级 for exactly that (`hook.md` §6). Eight proven shapes are in `references/hook.md` §3; no date, name or term before the concept word.
- Put the twist on the 93.62 s downbeat (the lift), and source it.
- In song mode the lyrics are the narration: their rules (claim first, cold, homophones for 多音字, the section shape) are in `references/song.md` §3.
- End on a short parallel 金句. Optionally add a dedication "致每一个，……的人。", which is the series sign-off. Then a comment prompt on the end card that anyone can answer with a number or a word (「你在第几层？评论区，打一个数字。」), with the last frame left lit. No self-help "明天做一件小事" endings on philosophy topics.

## Non-negotiables

- **Facts.** Never put a fabricated or unverified claim on screen, and don't use superlatives ("人类史上最早") without a source. Footnote anything illustrative, e.g. "＊十层为示意". Source material the user brings often contains errors, so check it rather than trust it.
- **Reference images are inspiration only.** Never mention the image, "这张图" or "保存慢慢看" in the film.
- **No 提灯人 brand character** (dropped 2026-10-22). Don't reuse the previous episode's palette or spine image by default.
- **Deterministic code.** Use `VZ.rng`, never Math.random or Date. Ambient motion is a pure function of t. GSAP from-states must be explicit.

## Bundled resources

Paths are relative to this skill's directory, which is `.claude/skills/vibe-zhishi/` from the workspace root when the skill is installed in the workspace; commands in the references assume that layout, with episodes in `videos/<slug>/`. Paths to particular episodes (`videos/dao-ten-layers/`, `videos/fourier/`, …) and the folders `参考/`, `analysis/`, `教程拆解/` and `topics/` are the author's own material and are not shipped with the skill: read them as worked examples.

| Path | Use it for |
|---|---|
| `references/vertical-short.md` | **默认 v2 竖屏快剪规范**：9:16 30–60 s、20 卡、对拍裁 BGM、四段结构、画面语言、音频、工程接线、封面、检查清单；剪辑/音效节奏配 `vibe-baopu` |
| `vibe-baopu`（独立 skill） | **爆点剪辑（默认风格）**：切点落 1/8 拍网格、每个视觉跳切带一记对拍音效、dip → riser → drop、drop 段每拍低频/每半拍亮点；`scripts/analyze_beatcut.py`（量参考片 + 成片 QA）、`scripts/edl.py`（EDL 校验 → cues.json）、`scripts/sfx_synth.py`（18 个确定性合成音效）、`references/{analysis,edl-template,sfx-recipes}.md` |
| `references/format-dna.md` | 旧长片：Measured numbers from 10 reference videos and the BGM beat map |
| `references/hook.md` | The first 17 s: what the hits do in their first seconds and ours did not (measured), six picture rules, eight word shapes, the DOU+ diagnosis, the hook on the grid, the hook strip and four questions for Gate C |
| `references/beat.md` | 卡点: the evidence, the BGM grid (beat, bar, sections), what goes on which beat, `VZ.G` in code, how a change lands, instrument notes in key, the checks |
| `references/topic-selection.md` | Topic sources, the four gates, the topic card, scoring, accounts are not lanes, worked examples |
| `references/research.md` | Claim labels, primary-source checking, the RESEARCH.md template, known traps |
| `references/script.md` | Beat sheet on the BGM, line rules, hook/twist/ending patterns, narration.js format |
| `references/publish.md` | After export: verify the render, cover sizes for every platform, cover design, the user's caption voice, per-platform copy, credits |
| `references/look.md` | The look pass: halation, rooms as painted plates with parallax, worlds inside something cut open, shafts/motes/bokeh/mist, materials (night water, membranes, rules, bone), people, documents, the hook's 3 s, per-world recipes |
| `references/motion.md` | The motion pass: mechanisms changing live, memory and cooling, ambient life per world, transitions with a cause, the canvas kit |
| `references/review.md` | Score the film before the user does: the 10-point rubric, the frame audit and its targets, what frames cannot show, the hand-off note |
| `references/sound.md` | The sound pass: rules, what gets a sound, sourcing (Openverse, the foley library), the cue sheet and stem, measured levels, the two delivered films |
| `references/visual.md` | The stunning-and-intuitive principles with examples, technique catalog, three-directions gate, palettes, typography, bans |
| `references/build.md` | Project scaffold, starter API, scene pattern, camera, determinism and SVG pitfalls, QA loop, preview |
| `references/song.md` | Song mode: what changes, topics that sing, lyrics and the Suno prompt, picking a take, mapping the song (cut, length, beats, lyric timing), karaoke subtitles, sound and score, publishing |
| `assets/starter/` | Starter files to copy into a new project: index.html, js/beats.js (empty: the campaign grid; a song's measured beats in song mode), js/lib.js (incl. `VZ.G`, the beat grid, and `VZ.narrate` with karaoke `sing` and word-by-word `parts`), js/silhouettes.js, js/kit.js (canvas scenes, camera, red-hot lines, strings), js/look.js (halation, plates, shafts, bokeh, figures, the manuscript page, moonlit water, the loupe, material bands, brass rules, cutaways, wipes), sample scenes, fonts |
| `scripts/bgm_map.py` | Measure any music file's energy map (`python3 scripts/bgm_map.py song.m4a`) |
| `scripts/check_narration.py` | Lint narration.js: line length, reading speed, overlaps, dash count; for sung lines, whether they fit and whether their karaoke times match and finish before they fade |
| `scripts/song_map.py` | Song mode: Suno's saved `audio-analysis` and `audio-lyrics-alignment` (or `--measure` on any song file) → `assets/beatmap.json`, `js/beats.js`, `content/lyric_timing.json`, a karaoke draft `js/narration.song.js`, the cut song `assets/bgm.wav`; checks the file against the beat map; `--clicks` writes a click track to check by ear |
| `scripts/beat_grid.py` | The BGM grid: `grid` (every bar), `snap 17,94.1`, `narration js/narration.js [--write]` (each group against the grid; writes a snapped copy), `video render.mp4` (the 卡点 score of a render, with the biggest changes off the grid; needs `uv run --with numpy`); `--beatmap assets/beatmap.json` puts grid, snap and video on a song's measured beats |
| `scripts/hook_strip.sh` | Six frames of the first 8.6 s in a row, stacked with a reference hit, for Gate C (`hook_strip.sh out.jpg film.mp4 参考/hit.mp4`) |
| `scripts/fetch_classic.py` | Fetch Chinese classics from Wikisource for word-for-word quote checks (ctext blocks bots) |
| `scripts/render.sh` | Render an episode with a local FrameVelo checkout, found through `FRAMEVELO_DIR` (GPU capture, hardware encoder; 1.6–4× faster than `hyperframes render`; without one, use `npx hyperframes render`): `render.sh videos/<slug>` → `renders/<slug>_<date>.mp4`; `--frames`, `--start`, `--duration`, `--quality draft` for slices (`_part`); every FrameVelo option passes through; the result JSON is kept next to the MP4 |
| `scripts/still.sh` | Screenshot an HTML still at 1920×1080 with headless Chrome (for keyframes and component tests) |
| `scripts/clean_frame.sh` | A clean 2× still of the built film at time t, with no narration, notes or HUD (`clean_frame.sh videos/<slug> 22.6 out.png`) |
| `scripts/make_covers.py` | All platform covers (16:9, 4:3, 3:4, 9:16, 1:1, YouTube) from one `cover.json`: one or two panels or a side layout, a heavy title (`font`: song/kai/wei/xing/hei; `fill`: cream/gold), `[ ]` for the orange keyword, `\n` breaks; prints sizes and warns on a weak 3:4; writes `covers/_grid.jpg` (the 3:4 in a profile grid at phone size, and squinted) |
| `scripts/frame_audit.py` | Frame-by-frame audit of a render: detail, luma, bright and accent coverage, motion; flags EMPTY, DARK, HOOK, FROZEN, FLOOD; writes a report and a contact sheet of flagged frames |
| `scripts/motion_audit.py` | Every-frame motion audit at 30 fps (grain cancelled): flags CUT, POP (a one-frame switch), HOLD (a repeated frame), JOLT, FLASH, STILL; writes a report with pace per segment, a motion curve and strips (ten frames a second) of the windows you name |
| `scripts/sfxlib.py` | Procedural foley (numpy + scipy via `uv run --with numpy --with scipy`): pen hiss, sparks, fire, sea, wind, brass ticks, plucked wires, a sine growing into a square, swells, rumbles; instrument notes by name in the BGM's key (`bell`, `pluck`, `soft_piano`, `note_hz`) |
| `scripts/sfx_mix.py` | Cue sheet (`sound/cues.json`) → one stereo stem (`assets/sfx-mix.wav`) plus a report of every placement's peak |
