---
name: vibe-baodian
description: >
  Mid-film drop alignment (中段爆点 / 中间的重拍) and batch production for Vibe知识大赏-style
  HyperFrames episodes. Use whenever the user brings an audio file (BGM, remix, mp3,
  一段音乐) and asks whether the film needs rhythm alignment (节奏对齐 / 卡点 / 对拍 / 拍点), wants
  the drop or hardest hit in the middle of the film (爆点 / 中间的重拍 / 高潮 / drop / 鼓点 / 重音),
  asks to add the twist hit on the music's real drop, or wants several episodes processed in one go
  (批量 / 批量操作 / 批量出片 / 一次做几条). Also use when a vibe-zhishi episode must be re-timed to
  a track the user supplied, or when sound and picture drift apart. Builds on the vibe-zhishi
  skill; this skill measures the track, edits the BGM so its drop lands on the film's twist bar,
  wires the BGM and a drop flash into the composition, and renders/measures/muxes the deliveries.
---

# Vibe 爆点 · 卡点对齐与批量成片

用一份实测数据回答三件事：**这首曲子要不要调对齐、中段爆点在哪一拍、以后怎么批量做**。

vibe-zhishi 写死的 campaign 网格（B0=0.092 s，拍 1.0628 s，小节 4.2514 s：bar 4 标题、bar 18 dip、bar 22 twist = 全片最重一击、bar 37 音乐停）**只对 campaign 那一条音轨成立**。用户给的 mp3（同曲的另一版编排、remix、加长版）拍速可能一样，但**段落位置不一样**：

- 直接挂上就会"卡点对、结构错位"：画面在 76.6 s 进 dip、93.6 s 放爆点，音乐却还在主歌里，到 102.6 s 才 drop，157 s 还在响。
- **不要猜**。先 `bgm_structure.py` 量，再 `bgm_sync.py` 把曲子的 title lift / drop / outro 锁到片子的 bar 4 / bar 22 / bar 37，再 `wire_bgm.py` 挂进合成。

## v2 竖屏快剪（默认，30–60 s）的对位

从 2026-12-24 起默认成片是 1080×1920 竖屏 30–60 s 快剪（规范在 `vibe-zhishi/references/vertical-short.md`）。不用旧长片的「bar 4 标题 / bar 18 dip / bar 22 twist」框架，改成**自己裁 10 小节**：

1. 量：`bgm_structure.py`（或 `bgm_map.py`）拿到 `B0 / beat / bar`、每小节 RMS 与瞬态峰。
2. 裁：`build_audio.py`（v2 starter 自带）拼接 **6 小节最强 groove + 2 小节最安静 dip + 2 小节 drop 后两小节**；段间 6–10 ms 淡入淡出，尾部 0.6–0.9 s 淡出，−1.0 dB 峰值后再 ×0.82。
3. 落点：`卡 i = i × 2×beat`（每卡 2 拍，全片 20 卡）；**dip = 6×bar（卡 13–16）**；**drop = 8×bar（卡 17，重音 + 闪白 + 四连 SFX）**；末卡 chime 收。示例量级：56–60 BPM → beat≈1.064 s、bar≈4.256 s、全片≈42.56 s、dip 25.53 s、drop 34.04 s（每首以实测为准）。
4. 画面侧：卡 1 的 0.02 s 先给第一击；每卡第 2 拍（+0.53 s）有砸字/数字/条长；dip 段两张卡用 low 类音效、降亮度或换冷色；drop 卡用 burst/rays + 4 个 SFX 同时起。
5. 验：`ffmpeg -af ebur128=peak=true`（≈−13.5 LUFS，TP ≤ −1.5 dBTP）；ffprobe 时长 = 10×bar（±0.05 s）。
6. 切点/音效语法见 **`vibe-baopu`**：卡内每一次可见跳变都落在 1/8 拍网格上并带一记对拍音效；drop 段每拍一记低频 impact、每 1/8 拍一记轻高频亮点；成片用 `vibe-baopu/scripts/analyze_beatcut.py out.mp4 --dip <dip秒> --drop <drop秒> --qa` 验收。

脚本说明：v2 的裁切与混音是一个 `build_audio.py`（读 `CUES` 表按 onset 对齐，numpy + ffmpeg，不需要 scipy）；下面旧长片的 `bgm_sync.py / wire_bgm.py` 只用于 16:9 长片。

## 测量第一（`scripts/bgm_structure.py`）

```bash
uv run --with numpy --with scipy python ~/.claude/skills/vibe-baodian/scripts/bgm_structure.py \
    videos/<slug>/assets/bgm/<track>.mp3 --out videos/<slug>/sound/bgm-map.json --md videos/<slug>/sound/BGM.md
```

输出：拟合的拍/小节网格（onset flux，5 ms 网格）、每小节 RMS / 低频 / 跳变，以及四个锚点——

| 锚点 | 定义 | 成片里对应 |
|---|---|---|
| `title_lift` | 前 1/4 里最大的小节跳升 | 标题 bar 4（17.10 s） |
| `dip` | drop 之前最安静的连续 4 小节 | dip bar 18–21（76.62 s 起） |
| `drop` | title 之后、1/4 之后最大的小节跳升（+ 20 ms 瞬态峰值 `onset`） | 爆点 / twist bar 22（93.62 s） |
| `outro` | drop 后首个比前两小节低 > 3 dB 的小节 | end card bar 37（157.39 s） |

判断口径：
- Δ 只有 ±1 dB 的交替高低是主歌的强弱拍，不是段落；**title lift 和 drop 的特征是 +3.5 dB 以上**。
- 拍速相同 ≠ 网格相同：campaign `B0=0.092`，实测这份 mp3 `B0≈0.4255`、`BAR≈4.2555`，整体晚 **0.35–0.40 s**，头部必须裁掉这么多再对齐。
- 实测样例（一条 189.86 s 的加长编排）：title lift bar 4 @ 17.45（+4.6 dB），dip bar 20–23（85.54–102.56），drop bar 24 @ 102.56（+4.0 dB，瞬态峰 102.64），outro bar 39 @ 166.39，尾音到 ~183 s——**它的 drop 比成片的 twist 晚 2.02 小节**。别的曲子数字各不相同，以 `bgm-map.json` 为准。

## 对齐（`scripts/bgm_sync.py`）

```bash
uv run --with numpy python ~/.claude/skills/vibe-baodian/scripts/bgm_sync.py \
    videos/<slug>/assets/bgm/<track>.mp3 videos/<slug>/sound/bgm-map.json \
    --out videos/<slug>/assets/bgm-synced.wav --plan videos/<slug>/sound/bgm-plan.json \
    --film-b0 0.092 --film-bar 4.2514 --length 161 \
    --title-bar 4 --dip-bar 18 --twist-bar 22 --end-bar 37
```

脚本按片子的 bar 网格重新"摆"这条音轨，全程在 48 kHz 立体声样本域裁剪，输出长度 = 片长：
1. **头对齐**：裁掉/延迟到曲子的 title lift 落在片子的 bar 4 正拍前 ≤ 1 帧。
2. **尾对齐**：曲子的 drop 落在片子的 bar 22（twist）正拍。若 drop 比 twist 晚 N 小节（本例 +2 bars），**在 dip 开头跳剪**：片子的 dip 4 小节放的是曲子 drop 前真正的下沉段（native bar 20→23），然后 drop 正好踩在 twist 上。跳剪点放在 dip 正拍前 20 ms，20 ms 等功率交叉淡化，不切掉小节第一拍的 kick。**"加的爆点"不需要新造音效——是把 BGM 自己最重的那一拍搬到片子的 twist 上。**
3. **end card**：曲子 outro 的小节边界落在 bar 37 附近时正合适——音乐在端卡亮起时自然回落；从 bar 37 到最后一帧在文件里做余弦淡出，补到完全静音。
4. **电平**：浮点音轨 brickwall 真峰值 > 0 dBFS，写 16-bit WAV 前统一缩到 `--max-peak -1.0` dBFS（记录 `file_scale_db`）；合成里的 `data-volume = 10^((target_gain_db − file_scale_db)/20)`，`target_gain_db` 默认 −4.2 dB → 全片 BGM 约 **−14 LUFS**，真峰值留 2 dB 给 true-peak ceiling（−1.5 dBTP）。硬砖母带（真峰值 +2~3 dBFS）直接按 vibe-zhishi 用 `0.62`。
5. **方向**：drift > 0.3 bar（drop 晚于 twist）→ 跳剪；|drift| ≤ 0.3 bar → 只裁头/淡出，不剪；drift < 0（drop 早于 twist）→ 脚本退出 2，**改片子的 twist 小节或换 drop 位置**，不要硬剪。`--lead 0.02` 可让 drop 抢在画面前一帧（光先于声）。

脚本会打印落位表并存 `sound/bgm-plan.json`（`segments`、`anchors`、`offsets`、`warnings`）——把 `anchors.drop.film ≈ twist_bar`、`anchors.title_lift.film ≈ title_bar` 当成验收条件。

## 挂进合成 + 爆点闪白（`scripts/wire_bgm.py`）

```bash
python3 ~/.claude/skills/vibe-baodian/scripts/wire_bgm.py --dir videos/<slug> \
    --src assets/bgm-synced.wav --duration 161 --volume 0.875 \
    --flash-bar 22 --flash-opacity 0.72        # --no-flash / --remove-flash 可关掉
```

幂等，带标记注释 `vz:drop-flash`，重复运行是替换不是追加：
- `index.html`：在 `<audio id="sfx">` 前插入/替换 `<audio id="bgm" src="assets/bgm-synced.wav" data-start="0" data-duration="161" data-track-index="10" data-volume="0.875">`；`#root` 的 `data-duration` 同步。
- `index.html`：`#flash` 覆盖层（径向暖白 → 金，`mix-blend-mode: screen`，在 vignette 之上 grain 之下），并保证 `#root` 已有 `data-fx-chain` true-peak ceiling（−1.5 dBTP）。
- `js/main.js`：在 `// living grain` 前插入两段 tween——**爆点闪白在 bar 22 前 0.10 s 起亮（光先于声），在正拍上到达峰值 0.72，再 0.55 s 指数式衰减**；与场景自己的 doorway burst / glow 叠加，而不是替换它们。

爆点的"重击"由三件事同时落在 bar 22 正拍：曲子的 drop（bgm-synced.wav 里 93.62 s 处 bar 24 的 kick + 能量 +4 dB）、stem 里已有的 `lift-impact` rumble + settle + F4 bell（vibe-zhishi `sound.md`：impact 峰值约在 BGM 峰值下 3 dB 内）、画面 burst + 闪白。**不要另加 riser/whoosh 之类电影预告音效**（vibe-zhishi `sound.md` §3 禁止）。

改完先 `npx --yes hyperframes@0.8.183 check`（0 error），再 render。**加了 flash 之后画面变了，SFX-only 版必须从新渲染 remux，不能复用旧文件。**

## 出片与测量

```bash
cd videos/<slug>
npx --yes hyperframes@0.8.183 render -o renders/<slug>_<date>.mp4            # ~3 min, BGM+stem 全混版
ffmpeg -y -i renders/<slug>_<date>.mp4 -i assets/sfx-mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest renders/<slug>_<date>_sfx-only.mp4
ffmpeg -i renders/<slug>_<date>.mp4 -af ebur128=peak=true -f null -        # 记 LUFS / LRA / true peak 到 sound/MIX.md
```

- 全混版 = B站 / 小红书 / YouTube / 西瓜；SFX-only = 抖音 / 快手 / 视频号（原声开，App 音乐库从 0 s 选同曲）。`publish/发布文案.md` 标明两版用途。
- 验收数值：全混版 **约 −14 LUFS**（−13~−16 可接受）、true peak **≤ −1.5 dBTP**、SFX-only 仍为 stem 原值；`beat_grid.py video` 四项命中率不降；爆点前后 1 s 内 BGM 小节 RMS 跳升 ≥ +3 dB（在 `bgm-plan.json` 里有 `anchors.drop`）。
- 已知代价要写进 `review/review.md`：跳剪丢掉了曲子 2 小节（源文件 77.0–85.5 s），是 20 ms 等功率拼接；端卡 fade 3.6 s；闪白帧会进 frame_audit 的 FLOOD 计数（设计内，记录帧数）。

## 批量（`scripts/batch.py`）

清单 `batch.json` 放在视频仓库根（如 `~/videos-repo/batch.json`）：

```json
{
  "defaults": {"target_gain_db": -4.2, "length": 161, "film_b0": 0.092, "film_bar": 4.2514,
               "title_bar": 4, "dip_bar": 18, "twist_bar": 22, "end_bar": 37, "flash_opacity": 0.72},
  "episodes": [
    {"slug": "episode-a", "dir": "videos/episode-a", "audio": "videos/episode-a/assets/bgm/track.mp3"},
    {"slug": "next-episode", "dir": "videos/next-episode", "audio": "audio/track.mp3", "no_flash": false}
  ]
}
```

```bash
python3 ~/.claude/skills/vibe-baodian/scripts/batch.py --manifest batch.json --dry-run     # 先干跑看命令和锚点
python3 ~/.claude/skills/vibe-baodian/scripts/batch.py --manifest batch.json --only episode-a --steps sync,wire,check
python3 ~/.claude/skills/vibe-baodian/scripts/batch.py --manifest batch.json                # 全部：analyze→sync→wire→check→render→mux→measure
```

每集依次：`analyze`（bgm-map.json / BGM.md）→ `sync`（bgm-synced.wav / bgm-plan.json，自动按 `file_scale_db` 算 volume）→ `wire`（BGM + drop flash）→ `check` → `render`（全混版）→ `mux`（SFX-only）→ `measure`（`sound/MIX.md` + 根目录 `batch-report.md`）。单集失败只记录、不拖累后面的集。`--skip-render` 只做校准不渲染。

脚本只负责"音频 → 爆点对齐 → 渲染 → 交付"这一段；新选题的 research / 脚本 / 场景 / 音效 stem 仍按 vibe-zhishi 的流程做（本 skill 不替代它）。每集开工前确认 `assets/sfx-mix.wav` 已是该集终版 stem，否则 mux 出来的 SFX-only 是旧音效。

## 文件

- `scripts/bgm_structure.py` — 任意音轨 → 网格 + 锚点（JSON + Markdown）。依赖：`uv run --with numpy --with scipy`。
- `scripts/bgm_sync.py` — 按片子 bar 网格裁/拼/淡出 / 电平缩放 → `assets/bgm-synced.wav` + `sound/bgm-plan.json`。依赖：`uv run --with numpy`。
- `scripts/wire_bgm.py` — 幂等写入 `<audio id="bgm">` 与 `#flash` + 两段 tween。纯标准库。
- `scripts/batch.py` — 清单驱动批量跑全链路，写 `batch-report.md`。
- `references/drop.md` — 爆点的知识出处、物理规则、落位与验收清单。
- 每集产出：`videos/<slug>/sound/{BGM.md,bgm-map.json,bgm-plan.json,MIX.md}`；批跑写 `batch-report.md`。

## 排查

| 现象 | 原因 / 处理 |
|---|---|
| 挂上后拍点错半拍/整体晚 0.3–0.5 s | 没裁头。`bgm_sync.py` 的 `offsets.title` 就是该裁的秒数；手动挂原文件必须 `-ss 0.35` 或前面补静音 |
| 爆点在画面 twist 之后才响（或提前） | 跑了 `--no-splice` 或没跑 `sync`；看 `bgm-plan.json` 的 `anchors.drop.film` 是否等于 `film_target` |
| 全混版响度太低/太高 | 看 `file_scale_db` 和 `data-volume` 是否配套（净增益应 ≈ `target_gain_db`）；以 ebur128 实测为准，目标 −14 LUFS |
| 闪白像整屏过曝 / 进 FLOOD 太多 | 降 `--flash-opacity`（0.5–0.72），或改径向 stop，让四角保持暗 |
| 听感上跳剪处"断"了一下 | 跳剪必须在小节线前 20 ms 且用等功率交叉淡化；不要在正拍上硬切 kick。`--xfade 0.03` 可放宽到 30 ms |
| 曲子的 drop 在 twist 之前 | 脚本会退出 2：把片子的 twist 挪到该 drop 对应的小节（改 `--twist-bar` 并重排场景），或换曲目，不要反向拼接 |
| SFX-only 版画面没有闪白 | 它来自旧渲染。加了 flash 之后重渲染全混版再 remux |
