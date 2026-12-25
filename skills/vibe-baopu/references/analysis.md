# 分析：一条片子是怎么被量出来的

`scripts/analyze_beatcut.py` 只依赖 `numpy` + `ffmpeg/ffprobe`，对任意 mp4 都能跑：既可以量参考片/对标片，也可以给自家成片做交付前 QA。它不判断内容，只量「画面什么时候跳、声音什么时候响、两者差多少」。

## 用法

```bash
# 1) 第一次量一条新参考片（自动估 dip / drop）
python3 ~/.claude/skills/vibe-baopu/scripts/analyze_beatcut.py ref.mp4 --json ref_metrics.json

# 2) 已知段落就用参数钉死，避免自动估计把 build 段算进 dip
python3 ~/.claude/skills/vibe-baopu/scripts/analyze_beatcut.py ref.mp4 --dip 34 --drop 48.2 --json ref_metrics.json

# 3) 给自家成片做交付 QA（全项 PASS/WARN/FAIL）
python3 ~/.claude/skills/vibe-baopu/scripts/analyze_beatcut.py renders/<slug>-v2.mp4 --qa --json review/beatcut.json

# 4) 复用一个已经量好的节拍网格，不重新拟合
python3 ~/.claude/skills/vibe-baopu/scripts/analyze_beatcut.py out.mp4 --beat 0.455 --phase 0.015 --qa
```

参数：`--dip 秒`、`--drop 秒`（不填会按 1 s RMS 自动找最安静的 8 s 窗口和其后的持续变响处）、`--beat/--phase`（不填则对全片 onset flux 做自相关 + 相位搜索）、`--json 路径`（完整指标）、`--qa`（阈值打分）。

## 每个指标怎么算

| 指标 | 算法（文件里对应函数） | 读法 |
|---|---|---|
| 画面跳切 `picture.cuts` | 视频按 160 px 宽灰度、30 fps 解码；相邻帧平均绝对差 `d`；阈值 = `median(d) + 2.2×std(d)`；`d` 超过阈值的帧记为一次切，0.12 s 内只留最大的那个（`find_cuts`） | 纯 canvas 片里，切卡、闪白、punch、shake 的第一帧都会触发。**这是「视觉重拍」而不是严格意义的镜头切**——正因为如此，它恰好能量出「观众眼里跳了一下」的次数 |
| 切点间隔 | 相邻 cut 时间差 → min/median/mean/p75/max | 中位 1.0–2.3 s 最像参考片；太短（<0.8 s 连续）会晕，太长（>2.5 s）会掉劲 |
| 节拍网格 `grid` | 22050 Hz 单声道；512 点 Hann 窗、hop 128；对数幅度正向差分求和 = onset flux；100 Hz 重采样后自相关找 0.30–0.95 s 的周期（取≥最大相关 80% 的**最小**周期，避免把 2 拍当 1 拍）；再在 ±15 ms 内以 1 ms 步长、相位 5 ms 步长做梳状搜索找相位（`fit_beat`） | 报出来的是「一个拍」的秒数和第一拍偏移；`beat/2` 就是 1/8 拍网格。**拟合不准时优先用 `vibe-baodian` 的 `bgm_structure.py` 或手工 `--beat/--phase`**（全片只有稳定鼓点时才可安全自动拟合） |
| 落拍率 `alignment` | 每个 cut 对 `phase + k×beat` 取残差，数 |残差| ≤ 60/80/120 ms 的个数；另对 `beat/2` 网格数一次 | 正拍 ±80 ms ≥ 70% 为过线；1/8 拍 ±60 ms 能看出是不是真的按网格剪 |
| 每切一响 `sync` | 对每个 cut，在 `[t−70 ms, t+100 ms]` 里取 flux / 低频(25–140 Hz) / 高频(3–11 kHz) 的最大值；`flux ≥ P80` 记为强 onset，`low ≥ P97` 记为低频重击 | 这是「视频跳动和音效匹配」的量化：`strong_onset_within_70ms / of_cuts`。参考片 40/42；自家片 ≥ 80% 算合格 |
| 低频重击 `drop_fireworks.low_impacts` | 全片低频能量超过 P98.5 的帧，0.25 s 内合并为一个事件；再数其中落在 drop 之后的 | 跟 cut 无关的独立事件，量的是 drop 段「每拍一记 kick/impact」的密度；参考片 drop 段 1.98 次/s |
| 高频亮点 `high_transients_per_s` | 高频能量超过 P96 的帧，0.12 s 内合并；只统计 drop 段 | 对应 drop 里每半拍的 sparkle/tick/hat |
| 段落 | RMS 按 1 s 统计；dip = 最安静的 8 s 窗口（自动）或 `--dip`，drop = dip 之后首次 3 s 中位响度比建置高 1 dB 的一秒（自动）或 `--drop`；`groove=[0,dip)`, `build=[dip_end,drop)` | 自动段落只用于粗看；自己的片子永远用 `--dip/--drop` 钉死 |
| 响度 | `ffmpeg -af ebur128=peak=true` 取最后一次汇总的 I / LRA / Peak | **必须用最后一次匹配**（逐帧日志里也有 `I:`，取第一条会读到 -70） |
| onset 密度 | flux 的 5 点局部最大且 >P75，相邻至少 0.09 s；数每段内个数 / 段长 | 量声音事件的「忙」程度：drop 段 / 建置段 ≥ 1.10 倍 |

## 参考片实测（2026-12-24 量的一条对标片，只取编辑语法）

| 项 | 数值 |
|---|---|
| 规格 | 57.28 s / 1920×1080 / 30 fps / 131.9 BPM（beat 0.455 s，1/8 拍 0.2275 s；首拍在 0.02 s 左右——自动拟合会把相位报成 0.425 s，那是 0.455 − 0.03，同一个网格） |
| 画面跳切 | 42 次（0.73 次/s）；中位间隔 1.37 s（≈3 拍）；p25 0.53 s；最长 3.63 s |
| 落拍 | 正拍 ±60 ms 36/42，±80 ms 38/42（90%），±120 ms 37/42；1/8 拍 ±60 ms 40/42 |
| 每切一响 | 40/42（95%）；2 次无声的都在 dip 段故意留白 |
| 低频重击 | 全片 20 次：18 次在 drop（1.98/s，≈每拍一记），另 3 次单独落在大节点（3.67 / 11.85 / 21.76 s 附近） |
| 高频亮点 | drop 段 4.2 次/s（≈每 1/8 拍） |
| 字幕 / 句子 | 换句 23 次，中位句长 2.27 s（≈5 拍）；句内关键词高亮 |
| 段落 | 0–34 s 建置（cut 0.79/s，onset 6.2/s，RMS −11.7 dB）→ 34–44 s dip（cut 0.5/s，onset 3.1/s，RMS −18.8 dB，−7.2 dB）→ 44–48.2 s 蓄力（cut 0.81/s，onset 3.1/s，−14.5 dB）→ **48.2 s drop**（cut 0.66/s，onset 8.6/s，+1.39×，RMS −9.4 dB，+2.2 dB） |
| 响度 | I −12.6 LUFS / LRA 6.5 LU / TP +1.2 dBFS（参考片过载，**交付不抄 TP**） |

> 这组数是「这类风格」的标尺，不是要逐位复刻的模板：时长、画幅、段位置都可按当期曲子变，QA 只看**关系**（切点是否落拍、每个切是否有声、dip/drop 是否有响度差、drop 是否更忙）。

## 阈值（`--qa` 里写死的那张表）

| 检查 | 目标 | 参考片 |
|---|---|---|
| 中位切点间隔 median cut interval | 1.0–2.3 s | 1.37 s ✓ |
| 最大切点间隔 max cut gap | ≤ 5.0 s | 3.63 s ✓ |
| 切点落正拍 ±80 ms | ≥ 70% | 90% ✓ |
| 切点 ±70 ms 内有强 onset | ≥ 80% | 95% ✓ |
| dip RMS 相对建置 | ≤ −4 dB | −7.2 dB ✓ |
| drop RMS 相对建置 | ≥ 0 dB | +2.2 dB ✓ |
| drop onset 密度 / 建置 | ≥ 1.10× | 1.39× ✓ |
| drop 低频重击 | ≥ 1.5 次/s | 1.98 次/s ✓ |
| LRA | 4.0–9.5 LU | 6.5 LU ✓ |
| 真峰值 | ≤ −1.5 dBTP | +1.2（不抄）✗ |
| 整合响度 | −15.5 ~ −11.5 LUFS（交付目标 −13.5） | −12.6 ✓ |

> 参考片按这张表能过 10/11 项（它自己的 TP 是红的，正好验证表不是「照着参考片倒推的满分表」）。自家新片按**交付目标**做：`I = −13.5 ± 0.7 LUFS`、`TP ≤ −1.5 dBTP`、`LRA 5–8 LU`。

## 读报告时先看这 4 个数

1. `on_beat_80ms / cuts` 没到 70% → 切点没吃住网格（或 beat 拟合错了，先查 `grid`）。
2. `strong onset at cut` 没到 80% → 有白跳：对照 `sync.cuts[]` 里 `kind == "other"` 或 `strong_onset == false` 的时间，回 EDL 补音效或删这一跳。
3. `dip` 和 `groove` 的 RMS 差没到 −4 dB → 耳朵听不出「憋气」，drop 也不会炸。
4. `drop` 的 `low_impacts_per_s` / `high_transients_per_s` / `onset_density_per_s` 偏低 → drop 段只有画面在动、声音没跟上，按 `SKILL.md` 的 drop 配方补低频与高频。

## 注意与坑

- **自动 beat 拟合在慢歌（56–60 BPM）上会锁到 2 倍速**（把半小节当拍）：`grid.bpm` 报 115–120 左右而实际约 58。用 `vibe-baodian/scripts/bgm_structure.py` 量出的 `beat` 通过 `--beat` 传进来。
- **自动段落（不传 `--dip/--drop`）只适合粗看**：自动 drop 用 3 s 中位响度与建置中位数比，若 drop 前有较长的 riser/蓄力会被提前当成 drop。正式 QA 一律显式传段。
- **纯 canvas 片里持续的大幅运动**（粒子爆发、全屏扫光）会造成假 cut：看 `cut_times` 里有没有和 EDL 对不上的时间；如有，把 `find_cuts` 的 `k` 从 2.2 调高到 2.6–3.0 再跑。
- **无音轨的片子**会直接退出：先合上音轨再做同步分析。
- 分析脚本把源视频按 30 fps 解码；非 30 fps 的参考片（25/60）切点时间仍可读，但帧级误差 ±1 帧（33 ms）内不要过度解读。
- 跑一遍 57 s 的视频约 3–5 s（ffmpeg 解码 + Python 循环），可以放进每轮审片。
