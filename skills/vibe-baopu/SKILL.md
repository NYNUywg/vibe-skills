---
name: vibe-baopu
description: >
  Boom-cut editing for Vibe知识大赏-style knowledge videos: dense sound effects on every
  picture jump, cuts quantized to the music's beat grid, quiet dip then loud drop, visual
  punch + shake + flash + RGB split synced to each hit. Each episode builds its own SFX kit
  (recipes written for that episode's on-screen objects, never a shared fixed SFX table);
  the `pop` family is banned. Use whenever the user says 爆点 / 音效 / 音效包 / 很多音效 / 切点卡拍 / 跳切 / 视频跳动和音效匹配 / 节奏 / drop / 剪辑更炸 / 学这种风格,
  or wants a reference clip analysed and its edit grammar reused. Ships an analyser + QA
  script (`scripts/analyze_beatcut.py`), the EDL tool, a base synth and a kit template. Generic: no episode content.
  Pairs with vibe-zhishi (topic/script/art) and vibe-baodian (BGM drop alignment).
---

# Vibe 爆点剪辑（baopu-cut）

> 2026-12-24 起，**后续新片尽量都用这套剪辑语法**：切点落拍（卡点）、每个画面跳动都有一记音效、中间压暗/抽掉声音再在 drop 炸回来。参考片实测数据来自一条 57 s 的对标视频（只取编辑语法，不取它的画面/文案/曲目）。

一句话：**BGM 的拍先量出来 → 画面只在拍点上跳 → 每次跳都带一记能被耳朵听见的音效 → 中段泄一口气（dip）→ 最后 8–9 s 每拍一记低频 + 每半拍一记高频，画面跟着连跳。**

## 参考片实测（怎么量见 `references/analysis.md`；用 `scripts/analyze_beatcut.py` 可复现）

| 指标 | 实测 | 说明 |
|---|---|---|
| 片长 / 画幅 | 57.28 s / 1920×1080 / 30 fps | 横屏；同一套语法直接搬到竖屏 1080×1920 |
| 节拍 | **131.9 BPM**，beat 0.455 s，eighth 0.2275 s | 切点几乎都在 1/8 拍网格上 |
| 画面跳切 | **42 次**，中位间隔 **1.37 s**（≈3 拍），最少 0.13 s，最多 3.63 s | 全是硬切，没有叠化/淡入淡出 |
| 落拍 | 36/42 在正拍 ±60 ms 内，**38/42 在 ±80 ms 内**（90%），40/42 在 1/8 拍 ±60 ms 内 | 切点 = 整数个 1/8 拍 |
| 每切一响 | **40/42（95%）** 的跳切 ±70 ms 内有一记强音频 onset | 没带音的 2 次都在 dip 里（故意留白） |
| 字幕节奏 | 23 句，中位每句 **2.27 s** | 一句话跨 1–2 个镜头，关键字金色 |
| 四段结构 | 0–34 s 建置 → 34–44 s dip → 44–48 s 蓄力 → **48.2 s drop** → 57.3 s | 画面切速：0.79 → 0.5 → 0.81 → 0.66 次/s |
| 响度 | 整体 **−12.6 LUFS**，LRA **6.5 LU**，TP +1.2 dBFS | 我们交付必须压到 −13.5 LUFS / TP ≤ −1.5 dBTP |
| 段落 RMS（相对建置） | dip **−7.2 dB**，drop **+2.2 dB** | 先明显变安静，drop 再明显变响 |
| 音频事件密度 | 建置 6.2 onset/s，dip 3.1，drop **8.6**（×1.39） | drop 里低频 impact **1.98 次/s**（≈每拍一记，18 次），高频 transient 4.2 次/s（≈每 8 分音符一记） |
| 低频重击 | 全片 20 次，其中 18 次在 drop；另外 3 次落在 3.67 / 11.85 / 21.76 s 的大节点 | 大节点单记 impact，drop 连发 |

## 六条铁律

1. **先量拍，再写分镜。** 拿到 BGM 先跑 `vibe-baodian` 的 `bgm_structure.py`（或 `scripts/analyze_beatcut.py` 的 beat fit），拿到 `beat / phase / 段落能量`。切点时间是 `phase + k × (beat/2)`（整数个 1/8 拍），不是凭感觉估。
2. **每个跳切都必须有声音。** 换景/换构图 → 空气扫过的 whoosh 类；对象出现/砸落 → 与该物体材质相符的短促撞击（木头、金属、玻璃、纸、电子「滴」……按画面写，不套固定音效名）；数字滚动 → 每步一记与材质相符的 tick/步进；切断/裂开 → 撕裂 + 短冲击；揭示/翻牌 → 翻动声 + 到位轻击 + 亮音。**听不到音效的跳切 = 白跳**，审片时算命中率（目标 ≥ 80%，参考 95%）。**`pop` / `pop-high` / `pop-low` 禁止使用**（见下节）。
3. **每次跳都必须带来新信息或新状态。** 换景、换主体、数字变、物体被砍断/翻面/点亮、字幕句切换；不要为了跳而跳（同一画面轻微挪 2 px 不算）。
4. **硬切，不叠化。** 镜头之间用 1 帧硬切；卡内靠元素 0.15–0.3 s 入场。叠化只允许出现在 dip 进入时（0.3–0.6 s 压暗）和片尾。
5. **先泄气再炸。** 全片 55–70% 处给 dip：BGM 抽鼓/降编曲或直接把 BGM 压 −6 dB，切速降到 0.4–0.6 次/s，少音效（密度约为建置一半）；dip 末端 1–2 小节加 riser/反向 whoosh，然后在 **drop 正拍** 一次炸回来（画面闪白 + 震动 + RGB 分离 + 4 连音效）。
6. **drop 段是“每拍一记、半拍一记亮点”。** 低频 impact 每拍（或每 2 拍）一次、高频 transient 每 1/8 拍一次、画面每 2 拍左右跳一次（延续 8–10 s）；响度比建置高 1–3 dB，onset 密度 ≥ 建置的 1.1–1.4 倍。

## 音效包：每一期写自己的（通用规则，2026-12-24 确定）

> 这些是通用原则，**不规定必须用某个音效**；用到什么声音由当期画面里的东西决定。

1. **每期一个专属音效包（episode SFX kit），不跨期共用一张固定音效表。**
   - 工程里写 `scripts/sfx_<slug>.py`（模板：`scripts/sfx_kit_template.py`），EDL 里用 `"sfx_kit": "<slug>"` 声明；`make_cues.py` / `build_audio.py` 按这个字段自动加载，并现算每个配方的 onset 写进 `build/onsets.json`。
   - 配方从**当期画面里的具体东西**来：相机 → 快门/连拍/变焦马达/对焦提示；登机牌 → 翻纸/盖章；数据 → 计数器滚动/落定的铃；实验室 → 落针/骰子/玻璃杯/水滴……每个配方都能指着画面说出原因。
   - `scripts/sfx_synth.py` 只是**基础合成器**（whoosh / impact / boom / tick / chime / sparkle / riser / glitch 这类中性层），不是某一期的音效包；上期的 `sfx_<slug>.py` 只作参考实现，不直接拿来当本期音效表。
   - 基础层（whoosh / impact / tick / chime / sparkle / riser / glitch）可以被各期当节奏层复用；**「有性格」的音效必须每期新写**。
2. **同一条片子里同一个音效不反复出现。**
   - 每个自写配方全片最多用 **1–2 次**；同一个物体动作要重复时，换 seed / 音高 / 时长做变体，而不是把同一段音频贴第二遍。
   - 只有中性的节奏层（whoosh、impact-short、tick）可以按拍出现；某个名字占全片显式 cue 的 **> 8%** 就该停下来换或拆。
   - 交付前数一遍：`distinct / total`、出现次数前五名、每个自写配方的次数，写进 `sound/SFX.md`。
3. **`pop` / `pop-high` / `pop-low` 全局禁用。**
   - 三者都属于同一个气泡「啵」音色，用户明确要求全片、全局不用。
   - 三层拦截：`edl.py` 的 `BANNED_SFX` 校验报错（并读 EDL 的 `sfx_banned`）；`sfx_synth.py` 已把这三个配方移除；kit 的 `install()` 也会把它们从合成器里删掉。
   - 名字里带 pop 但**音色完全不同**的自写配方（例如塑料标签「嗒」、问句「嗯？」、鼓泡声）不受此限——除非用户听过之后也说不要。
4. **要响、要厚，drop 要「炸」得出来。**
   - SFX 轨归一之后给 makeup 增益（实测约 **+4~+5 dB** 的 raw drive）再进 `tanh(buf / 0.98) * 0.98` 软削波：峰值仍 < 1.0，但每一下的「身体」被顶起来；只抬峰值不软削波，听起来还是轻。
   - **drop 段单独加料**：首帧多叠一记低频 impact；drop 里每拍 `impact-short` / `impact` 的增益再抬 1–2 dB；drop 的 BGM 增益比 groove 高一点（如 +1.5 dB 左右）；drop 的低频心跳 sub 不再给其他 cue 让位（叠加后统一软削波）。
   - **dip 要真的安静**（比 groove 低 6–8 dB），落差越大，drop 越震撼。
   - **开屏第一声**选有音高、有质感的（铃、拨弦、木击……），别用刺耳噪声或重低音硬砸；第一拍之后的落字声同理。
   - 混完必须用 `analyze_beatcut.py --qa` 的 dip/drop、drop low impacts、onset density 和 `ebur128` 的 I / LRA / TP 复核（目标见 QA 表）。
5. **音效的拍点 → 卡号以渲染器实际公式为准。**
   - 卡是 `floor(t / card_len)`（卡长常见是 2 拍），不是「beat 2 就是第 2 张卡的第一拍」——beat 0.5 的 cut 仍在第 1 张卡里。改 EDL 前先看渲染器里的 `CARD` / `CARDS` 与 `Math.floor(t / CARD)`，再对照 `review/contact_sheet.png` 逐卡核对音效有没有配错对象。
   - 典型翻车：把 beat 2/2.5 当成下一张卡，结果计数器声落在「一圈手机」上、快门群声落在「纸飞机」上——每张卡都错后一格。写完用脚本打印 `card = floor(beat / 卡拍数) + 1 → 这一卡的全部 sfx`，和成片逐卡对一遍。
6. **试听件跟成片一起交付。** `sound/SFX.md` 记录：kit 名、配方清单（自写/基础）、逐卡 cue 表、被禁列表、重复次数、电平参数、QA 数值；另出 `review/sfx-only-listen.wav`（只有 SFX）和开头各 cut 的单条试听，方便用户只听声音就判断。

## 动作 → 声音方向（示例，不是固定配方；`pop` 族不用）

| 画面动作 | 声音方向（按物体材质选或自写配方） | 音画时间关系 | 画面伴随 |
|---|---|---|---|
| 普通换景 / 换构图（硬切） | 空气扫过 whoosh 类，0.18–0.32 s，−14~−18 dB | 音效峰值在切点前 10–20 ms 起，切点后 60–120 ms 收 | 纯硬切；可加 1–2 帧 RGB 分离 |
| 主体入场 / 砸到画面里 | 低频 impact/boom 类（0.3–0.5 s）+ 与物体材质相符的短音 | 低频峰值与落点同帧（±20 ms） | 缩放 1.06→1 回弹 0.18 s + 震动 8–20 px 衰减 0.2 s + 闪白 2–3 帧 |
| 数字滚动（1→5→50→500→5000） | 与材质相符的连续步进音（机械 tick / 计数连点 / 电子声），末步 chime 或短 impact | 每步落在 1/8 拍（0.20–0.25 s 一步），最后一步给重音 | 数字逐位变长 + 末尾放大 1.08→1 + 闪金 2 帧 |
| 切断 / 劈开 / 撕裂 | 撕裂声 + 短冲击 + 高频碎屑 sparkle 类 | 切割线出现与 whoosh 同帧，impact 落在断开的瞬间 | 刀光/斜线 2–3 帧、碎屑粒子 0.4 s、震动 16–22 px、RGB 分离 3–4 px |
| 翻牌 / 卡片翻转 / 揭示 | 翻动 whoosh 短音 + 到位轻击（材质短音）+ 亮音（chime/sparkle 或自写铃/拨弦） | 翻 0.25–0.35 s，亮起在翻完那一拍 | 卡片 rotateY/scale，光晕从 0→满 0.2 s |
| 爆点 drop 首帧 | 长 boom/impact（低频）+ 高频 flash + 亮音（+ 滤镜/快门等画面动作的专属音），峰值错开 ≤ 40 ms | 全落在 drop 正拍 | 闪白 0.42–0.5、震动 20–24 px、镜头 1.10→1、RGB 分离 4–6 px、亮度 +30% 后 0.3 s 回落 |
| drop 段每拍重击 | 短低频 impact 类 1.8–2.0 次/s | 压着曲子 kick 的拍点 | 每拍一次微缩放 1.0→1.04→1.0 或切一帧新画面 |
| drop 段每半拍亮点 | 轻 sparkle / 高频短 tick 4.2 次/s（很轻） | 落在 8 分音符 | 光点/粒子闪一下、条长一格 |
| 蓄力（dip 末 1–2 小节） | riser（扫频 0.6–1.5 s，渐强 6–10 dB）+ 反向 whoosh | 结束点 = drop 正拍前一帧 | 画面逐渐压暗、元素内收/抖动加快 |
| dip 开场 / 留白 | 很轻的 whoosh-long / 单一材质轻音，甚至完全静音 0.3–0.8 s | 在 dip 第一拍前 1–2 帧 | 切到最暗/最静的一卡，BGM 抽掉鼓或降 −6 dB |
| 片尾定格 / 金句 | 低钟/柔和收束音 + sparkle + 一记轻收尾 | 末卡第 1 拍 | 缓慢缩放/光晕呼吸，不硬切走 |

> 表里的 whoosh / impact / boom / tick / chime / sparkle / riser 是基础合成器与公共库里的中性层；**其余声音都按当期画面自写**（写法见 `references/sfx-recipes.md` 与 `scripts/sfx_kit_template.py`）。素材名以 `media-use` 的 `resolve --type sfx --intent "..."` 实际返回为准，或用 `scripts/sfx_synth.py` 合成；没有的就自己在 `sfx_<slug>.py` 里写 numpy 配方。

## 节拍与镜头长度词汇（132 BPM 示例：beat 0.455 s，eighth 0.2275 s，bar 1.82 s）

- **切点只能落在 1/8 拍网格上**：`t = phase + n × beat/2`。
- **镜头长度用拍数写，不写秒**：`0.5`（闪现/闪切）、`1`（快切）、`2`、`3`（中位）、`4`（一小节）、`5`、`8`（长镜，最多 1–2 次/片，通常给 dip）。
- **节奏模板（30–60 s）**：
  - `0–4 s` 钩子：0.5–1 拍一切（卡片翻面/连切/数字闪现），每切一响，前 2 s 至少 3 次跳；
  - `4–55%` 建置：每 2–3 拍一切（0.9–1.4 s），每切带 whoosh，每 2–3 切插一次 impact / 当期材质重音；
  - `55–70%` dip：切速减半（每 4–5 拍一切），音量先掉 −5~−8 dB，音效减到 1–2 记轻的；
  - `70–82%` 蓄力：切回每 2 拍一切 + riser，画面压暗；
  - `82–100%` drop：每 2 拍切一次 + 每拍低频 + 每半拍亮点，持续 8–10 s；末卡 chime 收。
- 整片掉拍容忍：**≤ 10% 的切点可以不在正拍**（留给 dip 的呼吸），其余必须命中。

## 音频配方（BGM + SFX 两层，全都压在同一个网格上）

1. **BGM**：选 120–150 BPM、有明显“鼓 → breakdown → drop”结构的曲（或 56–60 BPM 的慢曲把 bar 当 beat 用）。用 `vibe-baodian` 量出 `B0 / beat / bar / 每小节 RMS 与瞬态峰`，裁成 `建置 → dip（最安静 2–4 小节）→ drop（最猛 2–4 小节）`；drop 正拍必须落在曲子真正的重拍/dawn 上；每期的段落选择与上一期不同。
2. **SFX 轨（独立 stem，每期自己的 kit）**：每条 cue 写 `{t, name, gain_db, pan}`，时间全部由 EDL 的 `cut_beat × beat/2` 算出来（不要手填秒）；名字先在当期 `scripts/sfx_<slug>.py` 里定义，EDL 写 `"sfx_kit": "<slug>"`。切点的 whoosh 放在 cut 前 10–20 ms 起；impact 峰值与 cut 同帧；数字 tick 间隔 = beat/2。`pop` / `pop-high` / `pop-low` 不写进任何 EDL。
3. **混音（要响、有身体）**：SFX 峰值比 BGM 高 2–4 dB（drop 里 impact 可 +4~+6 dB）；整条 SFX 轨归一后加 **+4~+5 dB makeup drive 进 `tanh` 软削波**（峰值仍 < 1.0），把每一下的厚度顶起来；drop 的 BGM 增益再 +1.5 dB 左右，drop 低频心跳/重击不被其他层压掉；dip 段 BGM 压 −6 dB 或抽鼓，留 0.3–0.8 s 真空白更炸。impact 处 BGM 可做 1–2 dB 侧链/手动画包络（80–150 ms 恢复）。
4. **响度交付**（全混版）：`I = −13.5 ± 0.7 LUFS`、`LRA 5–8 LU`、`TP ≤ −1.5 dBTP`（参考片 TP +1.2 dBFS 是过载的，别抄）；SFX-only 版保持 stem 原值（给 `review/sfx-only-listen.wav` 试听用）。
5. **自检**：`ffmpeg -nostats -i out.mp4 -af ebur128=peak=true -f null -` 看 I / LRA / TP；`python3 scripts/analyze_beatcut.py out.mp4 --qa` 看切点命中率、每切一响比例、dip/drop 响度差和 onset 密度；再跑一遍 EDL 的音效统计：禁用名 0 条、自写配方重复 ≤ 2、单名占比 ≤ 8%（节奏层除外）、逐卡对象对齐。

## 画面跳动（HTML canvas 2D / HyperFrames 实现要点）

- **时间线**：所有切点和 SFX 都从同一张 EDL 生成（`CUTS = [{beat, kind, sfx}]`），`draw(t)` 只读 `t`，不读 `Date/random`。GSAP paused timeline 推一个 `{t}` proxy。
- **硬切**：`if (t >= cut[i].t && t < cut[i+1].t) drawShot(i, t)`；不要交叉淡入。
- **切点重音组合（impact 类）**：`flash`（全屏白/金色 alpha 0.42→0，2–4 帧）+ `shake`（dx/dy 随机但确定性：hash(i) 生成，幅度 8–24 px，指数衰减 0.15–0.25 s）+ `punch`（画布 scale 1.08→1.0，ease-out 0.2 s）+ `rgbSplit`（对重音层画 3 份红/绿/蓝偏移 2–5 px，持续 2–3 帧）。
- **切点重音组合（whoosh 类）**：不闪白，只做 1–2 帧 2–3 px RGB 分离 + 画面横向 4–8 px 滑入；保持克制，不然整片都在抖。
- **数字滚动**：每步只改数字 + 轻微 scale bump（1.06→1，80 ms）+ 该步 tick 音效；步数 3–5 步，间隔 = 1/8 拍，最后一步加大重音。
- **刀光/切割/粒子**：斜线 2–3 帧从一端划到另一端 → 断口两侧错位 6–10 px 0.12 s 回位 → 粒子 12–20 颗 0.4 s 衰减；对应 whoosh + impact + sparkle。
- **dip 暗场**：整体亮度 ×0.6–0.7、BGM 压 −6 dB、切速减半、只留轻 SFX；进入下一段前 1–2 小节用 riser + 画面微微内收/抖动加速。
- **drop 首帧**：全屏闪白 0.42–0.5 → 画面 1.10→1.0 回弹 + 震动 20–24 px → RGB 分离 4–6 px 持续 3 帧 → 亮度 +30% 回落；同时 4 连 SFX（impact + whoosh-high + sparkle + chime）。
- **字幕/关键词**：每句 2–3.5 拍，句内关键词用金色/暖色；换句也尽量落在拍点或 1/8 拍；不要和切点重音同时改两句。

## 工作流（默认接在 vibe-zhishi 的选题/研究/脚本之后）

1. **量参考/量曲子**：`python3 ~/.claude/skills/vibe-baopu/scripts/analyze_beatcut.py <ref.mp4> --dip <s> --drop <s>`（新曲就只用它的 beat fit + `vibe-baodian` 的 `bgm_structure.py` 拿段落能量）。
2. **写 EDL**：按 `references/edl-template.md` 填 `cut_beat / 拍数 / 画面跳动 / 音效 / 重音类型 / 字幕`，先给用户看这张表（比看分镜快）。规则：切点都在 1/8 拍网格，每个跳切对应一个音效，dip/drop 位置固定。
3. **做画面**：按 `vibe-zhishi` 的视觉方向画 canvas 场景；每个 cut 至少换一个元素/数字/状态，impact 处加 punch/shake/flash/RGB split。
4. **做声音**：从 EDL 直接生成 `cues.json` → `build_audio.py` 混 `bgm.wav` + `sfx-mix.wav`（配方见 `references/sfx-recipes.md`）。
5. **审片**：`npx --yes hyperframes@0.10.63 check` → `render` → 每 0.8–1 s 抽一帧拼 6×5 联络表看“每次跳是不是有新东西” → `analyze_beatcut.py out.mp4 --qa` 过阈值 → `ebur128` 看 I/LRA/TP → 改到达标。
6. **交付**：全混版直接发（抖音/快手/视频号/小红书皆可），SFX-only 另出给需要平台内加音乐/二创的版本；发布后按 `vibe-douyin` 登记作品 + 7 天自动回评。

## QA 阈值（`analyze_beatcut.py --qa` 会逐项打 PASS/WARN/FAIL）

| 检查 | 目标 | 参考片实测 |
|---|---|---|
| 中位切点间隔 | 1.0–2.3 s | 1.37 s |
| 最大切点间隔 | ≤ 5.0 s | 3.63 s |
| 切点落在正拍 ±80 ms | ≥ 70% | 90% |
| 切点 ±70 ms 内有强 onset | ≥ 80% | 95% |
| dip RMS 比建置低 | ≤ −4 dB | −7.2 dB |
| drop RMS 比建置高 | ≥ 0 dB | +2.2 dB |
| drop onset 密度 / 建置 | ≥ 1.10× | 1.39× |
| drop 低频 impact | ≥ 1.5 次/s | 1.98 次/s |
| LRA | 4–9.5 LU | 6.5 LU |
| 真峰值 | ≤ −1.5 dBTP | +1.2（不抄） |
| 整合响度 | −15.5 ~ −11.5 LUFS（交付目标 −13.5） | −12.6 |

## 常见坑

- **跨期共用同一套固定音效表**：每期的 `sfx_<slug>.py` 按当期画面重写；上期的包只作参考实现，不照搬。
- **同一个音效从头用到尾**：自写配方全片最多 1–2 次，重复的物体动作换 seed/音高/时长做变体。
- **用了 `pop` / `pop-high` / `pop-low`**：全局禁用；`edl.py` 会直接报错，`sfx_synth.py` 已移除。
- **音效太轻、没有「身体」**：只抬峰值没用；归一后加 makeup drive 进 `tanh` 软削波，drop 段再单独加低频层、抬重击增益。
- **音效配错卡**：按 `floor(t / card_len)` 算卡号，写脚本打 `card → sfx` 对照表，再和成片的 20 卡图逐一对。
- **开屏第一声刺耳**：首拍用有音高、有质感的音（铃/拨弦/木击…），别拿噪声或重低音硬砸。
- **只给切点配 whoosh、不给 drop 排重击**：会像普通快剪；drop 段必须低/高频分层按拍连发。
- **音效比画面早/晚超过 1 帧**：`impact` 的峰值对齐 cut 帧（±1 帧 = 33 ms）；whoosh 可以提前 10–20 ms 起，但峰值别离开切点。
- **全片都在抖/闪**：闪白只在 drop 首帧和 1–3 个 大节点；普通切只给 2 px RGB 或 4–8 px 滑入。震动只给 impact 类。
- **dip 只是把画面变暗、声音没降**：耳朵靠响度差感知“憋气”；dip 必须比建置低 4–8 dB 且音效明显变少。
- **切点不落在网格上**：`draw()` 里用秒数手写切点，一旦 beat 是 0.454 不是 0.45 就会越到后面越飘；一切从 `beat × n` 算。
- **字幕换句不跟拍**：字幕句长按 2–3 拍写，避免一句横跨 dip 入口或 drop 正拍。
- **抄参考片的 TP +1.2 dBFS**：平台会削波/限流；交付压到 −1.5 dBTP。
- **把参考片的题材/画面/文案一起抄进 skill**：本 skill 只保留编辑语法和通用数值；每期内容写在自己工程里。
