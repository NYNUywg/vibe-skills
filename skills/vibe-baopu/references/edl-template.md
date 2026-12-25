# EDL 模板：先写这张表，再画一帧

一条爆点片的全部时间决策都在一张 EDL（edit decision list）里。`draw(t)`、SFX 混音、字幕换句、审片对照表**读同一张表**，任何一处改拍数，全片自动一致。

## 1. 表头（先量出来再填）

```json
{
  "bpm": 131.9,
  "beat_s": 0.455,
  "phase_s": 0.02,
  "fps": 30,
  "width": 1080, "height": 1920,
  "dur_beats": 126,
  "sfx_kit": "<slug>",
  "sfx_banned": ["pop", "pop-high", "pop-low"],
  "sections": {
    "groove": {"from_beat": 0,   "to_beat": 75},
    "dip":    {"from_beat": 75,  "to_beat": 97},
    "build":  {"from_beat": 97,  "to_beat": 106},
    "drop":   {"from_beat": 106, "to_beat": 126}
  }
}
```

- `sfx_kit` 指向**本期自己的音效包** `sfx_<slug>.py`（模板 `scripts/sfx_kit_template.py`）；`make_cues.py` / `build_audio.py` 按它加载，不沿用上期的音效表。基础层（whoosh / impact / tick / chime / sparkle / riser / glitch）可以照用；有性格的材质音写进本期的包。
- `sfx_banned` 至少写 `["pop", "pop-high", "pop-low"]`（`edl.py` 内置同一组 ban，写了也会再校验一遍）。

- 所有时间都写成 `beat`（拍，可小数，但必须是 **1/8 的整数倍**：0, 0.125, 0.25, …）。换算：`t = phase_s + beat × beat_s`。
- 慢歌（56–60 BPM，beat≈1.06 s）把**真拍**当 `beat`、`grid = 1/8 beat`；小节 = 4 拍（≈4.26 s）。这时切点间隔天然是 1–2 拍（1.06–2.12 s），正好落在中位 1.0–2.3 s 里，不需要换算法。
- 快歌（120–150 BPM）一拍 0.40–0.50 s，中位切点间隔 ≈ 3 拍（1.2–1.5 s），切点用 2、3、4 拍为主，钩子/drop 用 0.5、1、1.5 拍。
- 段落按 `vibe-baodian` 量出的能量表定：`dip` 是全曲最安静的连续 2–4 小节，`drop` 是紧接着能量最高的第一小节正拍；`groove` 到 `dip` 前为止，`build` 是 `dip` 末 1–2 小节。没有单独 build 段就令 `build.from == dip.to`。

## 2. 切点表 `cuts[]`（一个 cut 一行）

| 字段 | 含义 |
|---|---|
| `beat` | 这一跳的起点拍；必须落在 1/8 拍网格上 |
| `kind` | `hook` / `build` / `dip` / `drop` / `end` |
| `shot` | 这一镜画什么（5–12 字，给分镜/代码用） |
| `change` | 观众看到的**新东西**：换景 / 换主体 / 数字变 / 被砍断 / 翻面 / 点亮 / 字幕句切换。不允许「只是挪了 2 px」 |
| `punch` | `hard`（纯硬切）/ `punch`（缩放回弹+轻震）/ `impact`（闪白+震动+RGB 分离）/ `drop`（首帧大重音） |
| `sfx[]` | 这一跳的声音：`[{"name": "whoosh", "gain_db": -16}, ...]`；`kind: dip` 的镜头可以留空（故意无声） |

一条 EDL 片段长这样：

```json
"cuts": [
  {"beat": 0,   "kind": "hook",  "shot": "首屏断言+巨型主体", "change": "开屏第一击",     "punch": "impact", "sfx": [{"name": "impact", "gain_db": -2}, {"name": "whoosh", "gain_db": -14}]},
  {"beat": 1,   "kind": "hook",  "shot": "反常识数字放大",   "change": "数字 1→5→50",   "punch": "punch",  "sfx": [{"name": "tick", "gain_db": -12}, {"name": "<episode-number-step>", "gain_db": -9}]},
  {"beat": 2,   "kind": "hook",  "shot": "主体被斜线切开",   "change": "切断+碎屑",     "punch": "impact", "sfx": [{"name": "rip", "gain_db": -9}, {"name": "impact-short", "gain_db": -4}, {"name": "sparkle", "gain_db": -15}]},
  {"beat": 3.5, "kind": "build", "shot": "卡片翻面给名字",   "change": "翻面到位",       "punch": "punch",  "sfx": [{"name": "whoosh-short", "gain_db": -15}, {"name": "<episode-card-land>", "gain_db": -11}]},
  {"beat": 6.5, "kind": "build", "shot": "双柱对比",         "change": "柱长到 2:1",     "punch": "hard",   "sfx": [{"name": "whoosh", "gain_db": -16}]}
]
```

## 3. 段落节奏模板（把上面的行按段落排满）

| 段 | 占全片 | 每镜拍数 | 切点密度 | 声音方向 | 重音 |
|---|---|---|---|---|---|
| 钩子 `hook` | 前 2–3 拍（约 1–2 s） | 0.5–1 拍 | 前 2 s 至少 3 次画面变化 | 每切一记；首帧有质感的开场音（带音高/材质，不刺耳）+ 第一下的材质声 | 首帧 `impact` 或自写开场音（闪白小版 0.25–0.3） |
| 建置 `build` | 到 dip 前（约 50–60%） | 2–3 拍（快歌）/ 1–2 拍（慢歌） | 0.7–0.9 次/s | 每切必有一记（`whoosh` 或当期材质音）；每 2–3 切插一记 `impact-short` + 当期自写材质音；数字步进 `tick` 或自写步进声 | 大节点（每 8–10 拍）单记 `impact` + 16–20 px 震动 |
| 泄气 `dip` | 连续 8–14 s（2–4 小节） | 4–5 拍 | 0.4–0.6 次/s | 很轻或空：`whoosh-long` −18~−20 dB、单记材质轻音；允许 1–2 镜完全无声 | `none`；画面整体压暗 ×0.65 |
| 蓄力 `build` | 1–2 小节（2–4 s） | 2 拍起，向 drop 收紧到 1 拍 | 0.8–1.0 次/s | `riser`（结束点=drop 首帧）+ 反向 whoosh；切点 `whoosh` 渐强 | `none`，只做内收/抖动加速 |
| 爆点 `drop` | 8–10 s（2–3 小节，慢歌 2 小节≈8.5 s） | 2 拍一切 | 0.6–0.7 次/s | 首帧：`boom`/`impact` + 画面专属音（快门/闪光/碎玻璃…）+ `whoosh-short` + `sparkle` + `chime`；之后**每拍** `impact-short`/`impact`（再抬 1–2 dB），**每 1/8 拍** `tick-high`/`sparkle`（轻） | 首帧 `drop`（闪白 0.42–0.5、震动 20–24 px、RGB 4–6 px、缩放 1.10→1、亮度 +30% 回落）；之后每拍微缩放 1.0→1.04→1.0 |
| 结尾 `end` | 1–2 拍 | 1 镜 | — | `chime-low`/`chime` + `sparkle` + 轻收尾 impact | 不硬切走，光晕呼吸、慢推 |

## 4. 标题/字幕轨 `captions[]`

```json
"captions": [
  {"from": 0, "to": 3, "text": "这里的第一个反常识断言", "hi": "反常识"},
  {"from": 3, "to": 6, "text": "补上对象/时间/地点", "hi": "对象名"}
]
```

- 每句 2–3.5 拍（快歌 1–1.6 s；慢歌 2–3 拍≈2.1–3.2 s，与 v2 的每卡 2 拍对齐）；换句尽量落在拍点，**不要让一句横跨 drop 正拍**（drop 前 1 拍收句，drop 首拍出新句）。
- 一句只高亮 1–2 个词（`hi`），不要整句高亮。

## 5. 从 EDL 生成的两份产物

`tools/make_edl.py`（或现场写在 `film.js` / `build_audio.py` 顶部）读同一份 `edl.json`：

1. **画面**：`CUTS[i].t0 = phase_s + beat × beat_s`、`t1` 取下一 cut 的 `t0`；`punch` 决定这一镜的 `flash / shake / scale / rgbSplit` 包络；`draw(t)` 按 `i = max{i : t0[i] <= t}` 选镜头。
2. **声音 `cues.json`**：对每条 `sfx` 输出 `{"name", "t": phase_s + beat × beat_s + offset_ms/1000, "gain_db"}`；混音器按 `CUE − ONSET[name]` 让音效峰值落在切点上（`ONSET` 是各音效峰值在文件内的偏移，合成音 `/` 库音：whoosh 峰值约在 55–65%，impact 峰值在 0–10%，chime/sparkle 在开头附近、riser 在末尾）。**不要手填秒数**。本期 kit 的 onset 由 `make_cues.py` 现算注入。

> 参考实现骨架见 `scripts/edl.py`：它把 `edl.json` 校验（所有 cut 在 1/8 拍网格上、每拍有音效或显式标 `silent`、drop 段每拍至少一记低频、`pop` 族与 `sfx_banned` 直接报错）并输出 `schema_cues.json`。
>
> **卡号对齐**：音效属于哪张卡，按渲染器的 `floor(t / card_len)` 算，不是按 beat 除以 2 猜。EDL 写完后打印 `card → 该卡全部 sfx`，对照 `review/contact_sheet.png` 逐卡核一遍。

## 6. 交给用户的 EDL 摘要（先看表再干活）

```markdown
| # | beat | t (s) | 段 | 画面新东西 | 音效 | 重音 |
|---|---|---|---|---|---|---|
| 1 | 0 | 0.02 | hook | 巨型主体入场 | impact + whoosh | impact 闪白 |
| … |
```

- 全片 25–45 个 cut（30–60 s）；中位间隔 1–2.5 s；dip 的 4–5 拍长镜是全片最长的镜（≤ 4 s）。
- 用户点头或直接改表上的拍数后，再写画面代码；改拍数只需改表，不用碰 `draw()`。
