# 竖屏快剪 v2（默认格式）

从 2026-12-24 起，新一集**默认**做竖屏快剪：**1080×1920、30fps、30–60 秒**，屏幕文字就是解说，没有旁白。
旧版 16:9 / 161 s 长片（`format-dna.md`、`script.md`、`beat.md`、`look.md` 等旧条目）只在用户明确要求「做长片」时使用；它们仍是找选题、查证、审片的底子，但**节奏、画幅、文案密度一律以本文件为准**。

本文件是通用规范，不含任何一期节目的内容；每期的数字、配色、主体图形全部由当期选题决定。

## 1. 为什么换（用户原话）

- 「标题太多文字了，这么做根本没用流量，换一种风格」
- 「两条要改，而且后面风格都换，skill 里面写」

结论：竖屏、快、狠。**前 2 秒靠一个反常识断言 + 巨大主体留住人**；之后每 ~2 秒一卡，每拍都有新信息或新画面；把「爆点」放在音乐真正的 drop 上；结尾落到观众本人（报坐标 / 投票 / 说你的情况）。

## 2. 规格

| 项 | 值 |
|---|---|
| 画幅 | 1080×1920 竖屏 9:16，30 fps |
| 时长 | 30–60 s（慢歌 10 小节 ≈ 42.6 s 最顺；内容多可到 12 小节 ≈ 51 s，内容少 8 小节 ≈ 34 s） |
| 结构 | 20 卡 = 每卡 2 拍（约 2.1 s） = 10 小节；卡 1–12 groove，卡 13–16 dip，卡 17–20 drop |
| 安全区 | 顶部 220 px 不放关键信息；底部 420 px 会被抖音 UI 盖住（文字/小字底 ≤ y 1460）；右侧 140 px 只放装饰 |
| 画面 | 单 `<canvas>` 1080×1920，全时间纯函数 `draw(t)`；不用视频/图片素材当主体 |
| 文字 | 屏幕文字 = 解说；Noto Sans SC 900 粗黑体 + IBM Plex Mono 700 数字/标签 |
| 音频 | `bgm.wav`（拼接：6 小节 groove + 2 小节 dip + 2 小节 drop）+ `sfx-mix.wav`；全混版 ≈ −13.5 LUFS，TP ≤ −1.5 dBTP |
| 交付 | 抖音直接发全混版竖屏 mp4；需要平台内加音乐/二创时另出 SFX-only 版（同一时间线，只 `<audio>` 换 stem，BGM data-volume 0.82） |
| 渲染 | `npx --yes hyperframes@0.10.63 render -o renders/<slug>-v2.mp4`（~25 s） |

素材：字体 `NotoSansSC-VF.ttf`（900 字重）、`NotoSerifSC-VF.ttf`（可选）、`IBMPlexMono-{400,700}.woff2`；GSAP `gsap.min.js` 本地；**SFX 每期写自己的音效包 `scripts/sfx_<slug>.py`**（模板 `vibe-baopu/scripts/sfx_kit_template.py`，EDL 写 `"sfx_kit": "<slug>"`），按当期画面自写材质音（相机、纸张、章、数字、实验室……），中性层 `whoosh / impact-short / tick / chime / sparkle / riser / glitch` 可来自 `vibe-baopu/scripts/sfx_synth.py` 或 `media-use` 库；**`pop / pop-high / pop-low` 全局禁用**（`edl.py` 报错，`sfx_synth.py` 已移除）；BGM 用已授权曲目（每期自己放 `assets/audio/`，不要跨期复用同一首写死名字）。

**剪辑与音效语法以 `vibe-baopu` 为准**（2026-12-24 起，默认）：卡内每一次可见跳变（换景/换 art/数字变/砸字/切断/翻牌）都必须落在 `phase + k×beat/8` 网格上，并带一记被耳朵听见的音效；**音效要响、要有身体**（归一后 makeup drive 进 `tanh` 软削波），中段 dip 比建置低 ≥4 dB（做 −6~−8 dB）、切速减半；drop 首帧重音组合 + 闪白 + 震动 + RGB 分离，drop 段每拍低频 impact（增益再抬 1–2 dB、可叠低频心跳 sub）、每 1/8 拍轻高频 tick、每 2 拍切镜。**每期自己的音效包**：自写配方全片最多 1–2 次，不跨期共用固定音效表，`pop / pop-high / pop-low` 禁用。把 20 卡写成 `edl.json`（`vibe-baopu/references/edl-template.md`，含 `sfx_kit`）→ `make_cues.py` 加载本期包并调 `edl.py --cues` 出 `cues.json` → 混音和 `film.js` 都读它；成片跑 `vibe-baopu/scripts/analyze_beatcut.py out.mp4 --dip <s> --drop <s> --qa`。

## 3. 对拍：从任意曲目裁出 10 小节（groove → dip → drop）

先量，再裁，别猜：

1. 量拍：`python3 vibe-zhishi/scripts/beat_grid.py grid` 或 `vibe-baodian` 的 `bgm_structure.py` → `sound/BGM.md`，拿到 `B0`（首拍偏移）、`beat`（秒/拍）、`bar = 4×beat`、每小节的能量（dB）与 transient 峰。
2. 选段（以 `bgm_map`/`BGM.md` 的能量表为准）：
   - **groove 6 小节**：能量最高、最稳的连续 6 小节（通常第 4–9 小节；第一小节起就上重拍）。
   - **dip 2 小节**：全曲最安静、能量最低的连续 2 小节（通常 22–23 小节），让观众以为要结束/喘一口气。
   - **drop 2 小节**：dip 后第一下重击（通常 24–25 小节），transient 尖峰在那里。
   - 总长 = 10 × bar。约 56–60 BPM 的歌（bar ≈ 4.0–4.3 s）→ 40–43 s，正好；bar > 5.0 s 的歌把 groove 缩到 4 小节（总 8 小节），或把每卡拉到 4 拍。
3. 拼接：`build_audio.py` —— 逐段解码成 48 kHz stereo f32、段间 6–10 ms 淡入淡出（防爆音）、尾部 0.6–0.9 s 淡出、峰值归一到 −1.0 dB 再乘 `0.82`（HTML `data-volume`）。
4. 时间线记号：`film beat k = k × beat`；`卡 i 起点 = i × 2 × beat`；`dip 起点 = 6 × bar`；`drop = 8 × bar`（例：beat 1.064 / bar 4.256 → 卡 2.128 s、dip 25.53 s、drop 34.04 s）。**这些是量级，不是固定值**，一切以当期量到的数为准。
5. 卡内节奏：第 1 拍（lt=0）切卡 + 主体入场 + 第 1 行字；第 2 拍（lt≈0.53 s）砸第 2 行/大数字；需要时第 3 拍（lt≈1.06 s）补小字。**每一拍必须有一个可见/可听的变化**（换 art、数字滚动、条长出来、字进）。
6. 重音：`t=0.02` 第一击（impact + 闪白 0.22）；`t=dip` 轻 impact + whoosh-low；`t=drop` 最重（impact-bass-1 + whoosh-high + sparkle + chime，flash 0.42–0.46、画面 shake 20–22 px）；末卡 chime+sparkle。

## 4. 脚本结构（20 卡，四段）

| 卡 | 时间（例） | 段 | 任务 | 文案形状 |
|---|---|---|---|---|
| 1 | 0–2.1 | hook | 反常识断言 + 一个巨大主体图形，0.3 s 内可读 | 2 行：陈述 + `[3–6 字爆点]`（≤12 字） |
| 2 | 2.1–4.3 | 立对象 | 给名字/时间/地点，说清「是什么」 | 小字时间 + 大名字 + 一句身份/限制（≤12 字） |
| 3–12 | 4.3–25.5 | escalation | 每卡一个证据：数字、对比、机制、演示。数字越大越好，对比用双柱/双条 | 1 行事实 + 1 个巨大数字/对比，可加 1 行小注 |
| 13–16 | 25.5–34.0 | dip | 反转/风险/代价/「为什么」——全片最反直觉的问题放这 | 短句 + 问号 或 风险词（Critical/失败/不是…） |
| 17 | 34.0–36.2 | drop | 全片最强一击：反转金句或结论，配 burst/光芒 | 3 行：否定铺垫 → 动作 → `[爆发词]` |
| 18–19 | 36.2–40.4 | 落到观众 | 和「你」的关系 + 明确 CTA（报坐标/投票/说你的情况） | 问句 + 选项（打「A」或「B」） |
| 20 | 40.4–42.6 | end card | 一句总结 + 关注语 + 2 行来源/声明小字，亮到最后 | 标题句重复 + 来源行 |

写法硬规则：
- **每卡 ≤3 行，每行 ≤10 字（最多 2 行超长可到 18 字）**；宽度 940 px 自动缩字，不要靠缩到看不清来塞字。
- **一帧一个信息点**；主行字号 96–110 px，爆点/数字 140–222 px。小注释 56–76 px，片尾来源 ≥26 px。
- **`[方括号]` 只标 1–2 个词**（金色高亮），不要整句高亮。
- 口语、短句、有「你」。日期写「3/8」「1/5」这种短式，时间写「14:20」。数字用阿拉伯数字，大数加千分位（用 3.5 万、1,200 这类写法）。
- 钩子三选一并在第一个静帧就能读懂：① 反常识数字（「做了 X，只多 Y」）② 反差/禁令（「它被 XX 了」）③ 直接提问 + 代价。参考 `hook.md` 的八种形状，但**去掉长前缀、去掉铺垫**（具体句式由当期选题决定）。
- 每张图上出现的事实都必须能在当期 `content/RESEARCH.md` 找到原文；片尾固定两行小字：`来源：…` / `画面为程序化示意 · 音乐《…》`。
- 片尾 CTA 印刷在画面里：一个问题，观众一个词/一个数字就能答（报坐标 / 打「该」/ 打几秒）。**不在评论区发作者自评/置顶评论/二楼口径**（2026-12-24 起取消）。

## 5. 画面语言（canvas 2D）

- **背景**（每卡可微调 tint/top）：深色竖向渐变（`#0A1226 → #03060E` 一类）、90 px 细网格 5% 透明、60–90 颗闪烁微粒、中心 radial glow（intensity 0.2–0.5）、底部 `V2.scrim(760→1920, 0.74)`、轻 grain。drop 卡把 top 调暖、ga 调到 0.5。
- **art 区**：y 330–880，主体居中 `(540, ~600)`，大小 200–450 px；每卡一个**单一、巨大、可命名**的图形，每卡不同但同一套造型语言（同一个 engine 里的光晕、圆角、描边、金属/玻璃渐变）。
- **三色 + 一警示色**：`paper`（近白正文）、`gold`（重点/温度/数字）、`ice`（冷色对比/次信息），`red` 仅用于风险/禁令。每期换色，从当期主题来（例：天文用暖橙+冰蓝；AI/科技用青+琥珀+警示红）。
- **文字层**（`V2.line`）：`y=1010` 第 1 行 → `y≈1240` 爆点 → `y≈1385` 小注；左对齐不进安全区（x 居中 540，maxW 940）。自带 `[ ]` 高亮、12 px 深色描边、阴影、240 ms `eo5` 入场（scale 1.16→1 + 上移 28 px）。
- **kicker**：左上 (88, 300)，14 px 色条 + 36 px mono 标签（`时间 · 对象` / `WHY` / `所以`），只给画面一个「这是哪一段」的提示，不要写成标题。
- **每卡 art 必须随 lt 生长**（0.2–0.8 s 的 `V2.eo/V2.eo5`），并且有 1–2 个 `t` 驱动的持续生命（脉冲、转动的齿、流动的 dash、呼吸的光）。
- **转场**：拍点硬切（每卡 art 一换就是切）；卡内靠元素入场，不靠整屏淡入淡出。`SHAKES` 表（0.02 / dip / drop）与 `FLASH` 表（同上）是全局的。
- **不能做**：纯文字卡（必须有 art）、全暗帧、超过 3 个同时动的主体、把整段文字塞进一帧。

## 6. 音频（`build_audio.py` 一套出两条）

- `assets/audio/bgm.wav`：按 §3 拼好，峰值 −1.0 dB，再乘 0.82 写进 HTML `data-volume`。
- `assets/audio/sfx-mix.wav`：读 `CUES` 表 → 每个 SFX 按 onset 对齐（`CUE - ONSET[name]`），单声道相加到 stereo，峰值先归一到 −5.0 dB，再给 **+4~+5 dB makeup drive 进 `tanh(buf/0.98)*0.98` 软削波**（峰值仍 <1.0，但每一下更厚更响），尾部 0.6 s 淡出；drop 段再叠每 1/4 拍一记低频心跳 sub（不让位给其他 cue），drop 的 BGM 比 groove 高约 +1.5 dB。
- **SFX 每期自己写**：`scripts/sfx_<slug>.py` 提供本期材质音（相机→快门/变焦/对焦音；纸→翻纸/盖章；数字→计数连点/落定铃；实验室→落针/骰子/玻璃/水滴……），EDL 写 `"sfx_kit": "<slug>"` 与 `"sfx_banned": ["pop", "pop-high", "pop-low"]`；`make_cues.py` 自动加载并现算 onset，`build_audio.py` 调 `install(sfx_synth)`。自写配方全片最多 1–2 次（重复物体换 seed/音高/时长），中性层 `whoosh / impact-short / tick / chime / sparkle / riser / glitch` 可按拍重复。**`pop` 族禁用**。更细的写法、混音骨架与自检清单见 `vibe-baopu/references/sfx-recipes.md`，模板 `vibe-baopu/scripts/sfx_kit_template.py`。
- **卡号对齐**：音效属于哪张卡按渲染器 `floor(t / card_len)` 算（不是按 beat/2 猜）；写完打印 `card → sfx` 对照 `contact_sheet` 逐卡核，防止整段错后一格。
- 检查：`ffmpeg -nostats -i out.mp4 -af ebur128=peak=true -f null -` → I ∈ [−14.5, −12.5] LUFS，TP ≤ −1.5 dBTP，LRA 2–4。若 TP 过冲在 remux 时 `-af volume=-0.3dB` 并同步降 `data-volume`。

## 7. 工程接线（HyperFrames 0.10.63）

```
v2/
  index.html            # #root data-composition-id="main" data-start="0" data-duration="42.555" data-width="1080" data-height="1920" data-fx-chain=…(-1.5 dBTP)
                        #   <canvas id="stage" width="1080" height="1920" data-layout-allow-occlusion>
                        #   <audio id="bgm" src="assets/audio/bgm.wav" data-start="0" data-duration="…" data-track-index="10" data-volume="0.82">
                        #   <audio id="sfx" src="assets/audio/sfx-mix.wav" data-start="0" data-duration="…" data-track-index="11" data-volume="1">
                        #   gsap.min.js → js/engine.js → js/film.js → const tl = window.V2_BUILD(); window.__timelines["main"]=tl; tl.seek(0);
  js/engine.js          # 通用：V2.rr/glow/rich/line/kicker/scrim/grain/hash/eo/eo5/clamp/lerp（可整个复用）
  js/film.js            # 当期：20 卡 CARDS[{tint,ga,top,kicker,art,lines[]}] + 每卡 art 函数 + SHAKES/FLASH + V2_BUILD
  build_audio.py        # 拼 BGM + 混 SFX（CUES 表）
  make_cover.py         # clean art 帧 + HTML 排版 → 9:16 与 3:4 封面；cover.json 配文字
  still.sh              # 单帧：./still.sh <t> out.png（内部 tl.seek(t,false)）
  package.json / hyperframes.json
  assets/{fonts,vendor/gsap.min.js,audio/{bgm.wav,sfx-mix.wav,*.mp3}}
  renders/  review/  publish/covers/
```

- 时间线用 GSAP 暂停 timeline 推一个 proxy：`tl.fromTo(p,{t:0},{t:LEN,duration:LEN,ease:"none",onUpdate:()=>draw(p.t)},0)`；`draw(t)` 只读 t，不读 Date/random。
- `window.V2_NOTEXT=true` 时 `draw` 不画 kicker 和文字（只留 art + 背景），`make_cover.py` 用它拍「干净底图」。
- 自检：`npx --yes hyperframes@0.10.63 check` → 0 error；`render -o renders/<slug>-v2.mp4`；用 `ffmpeg -ss <卡中心> -i mp4 -frames:v 1` 抽 20 帧拼 5×4 contact sheet 逐卡读；再对 `review/` 里首 3 s 的单帧做可读性检查。
- 字体加载：HTML `@font-face` + `document.fonts.load(...)`，`V2.rich` 用 `"Noto Sans SC"` / `"IBM Plex Mono"`；不要依赖系统字体（换电脑会变）。

## 8. 封面与发布（详见 `vibe-douyin/references/vertical-short.md`）

- 封面两种：**9:16（1080×1920）** 与 **3:4（1080×1440）**，同版式；少字：2 行重字（每行 ≤6 字，136–210 px）+ 一行 ≤18 字副标（1 个高亮词）+ 顶部一个小标签；背景用当期最「有戏」的 clean art 帧 + 底部深色渐变。
- 短标题 **≤ 12 字**（5–12 字最佳），去长前缀；**正文只写 1 句 ≤ 30 字**；话题 3–5 个，**垂类固定词 1–2 + 当期实体词 1–2 + 真相关热词 0–1，无关热词最多 1 个（没有就不点）**；**不发作者评论、不置顶、不写二楼**。
- 成片直接发全混版；发布后 `works_registry.py add` 登记 7 天窗口。

## 9. 检查清单

- [ ] 首帧就能看出主体 + 反常识断言；前 3 s 至少 1 次切卡/砸字/重音
- [ ] 每卡 ≤3 行、每行 ≤10 字（超长行已缩字且仍 ≥60 px）；没字被底部 420 px 遮住
- [ ] 每拍都有可见变化（切卡 / 入场 / 数字 / bar）；dip 与 drop 落在能量最低/最高处
- [ ] 20 卡每卡有独立 art，没有纯文字卡；每卡有 lt 生长 + t 生命
- [ ] 所有数字/名词能在 `content/RESEARCH.md` 找到原文；片尾两行来源 + 示意 + 音乐名
- [ ] 音频：I ∈ [−14.5, −12.5] LUFS、TP ≤ −1.5 dBTP；SFX 每个都对应画面事件；无爆音；EDL 无 `pop` 族；自写配方每个 ≤2 次；drop 段每拍低频 + sub 心跳
- [ ] 爆点 QA：`python3 ~/.claude/skills/vibe-baopu/scripts/analyze_beatcut.py renders/<slug>-v2.mp4 --dip <dip秒> --drop <drop秒> --qa` 全 PASS（中位切点间隔 1.0–2.3 s、±80 ms 落拍 ≥70%、每切有强 onset ≥80%、dip ≤−4 dB、drop ≥0 dB、drop 低频 ≥1.5 次/s、LRA 4–9.5、TP ≤ −1.5、I −15.5~−11.5）
- [ ] `hyperframes check` 0 error；mp4 实测 1080×1920 / 30 fps / 时长 = 10×bar
- [ ] 封面 9:16 + 3:4；短标题 ≤12 字；正文 1 句 ≤30 字；话题 3–5 个（垂类固定 1–2 + 实体词 1–2 + 相关热词 0–1，无关热词最多 1 个）；不写置顶评论/作者自评
