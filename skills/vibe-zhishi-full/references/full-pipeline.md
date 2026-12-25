# Vibe 知识视频完整制作流程（从选题到抖音发布）

把"vibe-zhishi 的方法论 + 一套在本机跑通的工程写法"整理成一条可复用的流水线。
**本文件不包含任何一期的内容**：选题、画面、文案、配色都属于那一期自己的 `videos/<slug>/`。
这里只有步骤、命令、模板、验收量级和通用的坑。每一步的方法论原文在 `vibe-zhishi/references/`。

> **默认是竖屏快剪 v2（2026-12-24 起）**：新片按 `vibe-zhishi/references/vertical-short.md` 做（9:16、30–60 s、20 卡、自裁 BGM、少字封面、短标题、7 天自动回评），剪辑与音效按 `vibe-baopu`（EDL 卡拍 → 每跳一记对拍音效 → dip/drop → `analyze_beatcut.py --qa`）；本文件的长片流程（16:9、161 s）只在明确要求横屏长片/歌曲模式时使用。选题、查证、审片、发布纪律两者通用。

四个 skill 的分工：

| skill | 管什么 | 何时用 |
|---|---|---|
| **vibe-zhishi**（上游，**必读**） | 方法论：选题 / 研究 / 脚本 / 钩子 / 视觉 / 动效 / 声音 / 审片 / 封面 / 文案；`assets/starter` 起始工程；质量脚本 | 第 1–5、7–9 步的「知识与质检」 |
| **vibe-baodian** | 任意 BGM 的 title lift / dip / drop / outro 测量；对位到片子的小节网格；中间的爆点（闪白 + 真 drop）；多集批跑 | 第 6 步与批量 |
| **vibe-baopu** | 爆点剪辑：切点落拍、每个视觉跳切一记对拍音效、dip→riser→drop、drop 每拍低频/每半拍亮点；EDL 校验→cues、合成音效库、`analyze_beatcut.py` 量参考片与成片 QA | 第 5 步（音效 cue）与第 8 步（节奏 QA）；新片默认风格 |
| **vibe-douyin** | 用真实 Chrome 在 creator.douyin.com 上传、填表、发布、回评、看数据 | 第 10 步 |

---

## 0. 一句话流水线

```
选题卡 → RESEARCH.md → 分镜/解说（卡拍）→ starter 脚手架 → 逐场景 canvas → sfx stem
      → BGM 测量/对位 + 爆点闪白 → check → render（全混版）→ remux（sfx-only）
      → frame_audit / motion_audit / beat_grid → review.md → 封面/帧 → 发布文案
      → 抖音发布（短标题/1句正文/热词话题；不发作者评论不置顶）→ 按需回评 → 数据复盘
```

---

## 1. 选题 → 研究（vibe-zhishi `references/topic-selection.md` `research.md`）

- 选题标准：**反常识的一句话事实 + 有一手来源**。先写那句「本来以为…其实…」，再去找来源。
- 产出 `content/RESEARCH.md`，每条上屏事实一行：
  - 原文引用 + 链接 + 在哪个场景/哪句话用到 + **标注**（已核实 / 推算 / 备注）+ **不能说的话**。
  - 严格口径：估算值要写「估计 / 平均」；口径不同的对比要在文案注明；用词跟来源一致（如「代码与测试」不缩成「业务代码」）。
  - **红线**：上屏每条事实有出处；片尾标注「画面为程序化示意，数据以官方发布为准」；不用官方截图/人物照片/视频素材（全部 canvas 用代码画）。
- 检查：RESEARCH.md 里每个数字都能被一句原话兜住，再进入写稿。

## 2. 脚本 → 卡拍（`references/script.md` `hook.md` `beat.md`）

- 先定 **campaign 网格**（默认）：B0 = 0.092 s，拍 1.0628 s，小节 4.2514 s；`bar n = 0.092 + 4.2514·n`。
  - 骨架：bar 0–3 钩子 → **bar 4 = 17.10 s 标题** → bar 4–17 主歌 A（锚定/机制）→ **bar 18 = 76.62 s dip（最暗）** → **bar 22 = 93.62 s twist（全片最重一击）** → bar 22–36 主歌 B（展开/回收/金句）→ **bar 37 = 157.39 s end card**。
- 钩子（前 17 s）按 `hook.md` 写 3 个版本挑最快的一个：第一句 0.5 s 内可读；每小节一行；8.59 s 亮出概念词；12.85 s 给承诺。
- 写 `js/narration.js`：`window.NARRATION = [{ t, out, in, lines: [{ text, at }] }]`；`[关键词]` 是强调色；`in: 0.35` 让该组「砸」在拍上。
  - 规模量级（一次 161 s 实测）：36 组 / 66 行 / ≈580 字（≈4 字/秒）；一行 ≤ 30 字（钩子 72 px 时 ≤ 22 字）。
  - `t` 落在小节正拍 / 半小节，`at` 落在拍上。吸附与检查：
    ```bash
    python3 .claude/skills/vibe-zhishi/scripts/beat_grid.py narration js/narration.js --write
    python3 .claude/skills/vibe-zhishi/scripts/check_narration.py js/narration.js
    ```
    通过后把 `narration.snapped.js` 换回 `narration.js`；目标全部在网格上、0 error 0 warning。
- 同时写 `content/STORYBOARD.md`：每个场景（s01…）对应小节、画面、屏幕解说组号、声音。

## 3. 视觉方向 → 钩子试点（`references/visual.md` `hook.md`）

- 三个视觉方向（各配一套配色 / 主脊图处理），用 starter 的 `still.sh` 或一页 html 出静帧；让用户选。
- 主脊图（spine image）要**成一个世界并在全片变形**：选一个能承担开头/转折/结尾的具象物，让它出现→变化→回扣。
- 钩子试点：只做前 17.10 s + 标题，渲染挑帧，对 `hook.md` §5 四问；`beat_grid.py video` 看首 3 s 的 motion（参考 hit 3.2–20，首 3 s 越动越好）。
- 用户说「按你的想法来」可以跳 Gate B，但 Gate C（钩子）要停一次，除非用户明确说不用停。

## 4. 脚手架与场景（`references/build.md` `motion.md` `look.md`）

- 新一集起步：
  ```bash
  python3 ~/.claude/skills/vibe-zhishi-full/scripts/new_episode.py --slug <slug> --accent "#<hex>" --title "<标题>"
  # → videos/<slug>/：starter 的 index.html + lib/kit/look/silhouettes/beats + fx.js 存根 + 空 scenes-b.js
  #   + meta.json/package.json/hyperframes.json/README.md + content sound publish review renders 目录
  ```
  （已处理：`#root` 加 −1.5 dBTP true-peak ceiling、去掉预览用 bgm audio、主题色替换、脚本列表加 fx.js / scenes.js / scenes-b.js）
- 按 `build.md` 逐场景写 canvas：每一帧是**全局时间 t 的纯函数**；每个场景一段
  ```js
  push("s01", 0, 17.55, (t, g) => { ... });
  ```
  不用 `Date.now()` / `Math.random()`（随机用 `VZ.rng(seed)`）。
- 通用画法（`vibe-zhishi/assets/starter/js/look.js` 内置，可直接用）：
  - `VZ.L.post(g, cv)` halation；`VZ.L.shafts / bokeh / plate / figure / loupe / band / rule / cutaway / wipe`。
  - `index.html` 的 `#vignette / #grain / #bloom / #sky` 已在；每期只换主题色和场景。
  - 新集的 `js/fx.js` 存根带了几个通用 2D 助手：`FX.rr / glow / line / goldStroke / text / ink（模糊入场）/ motes / shaft / panel / vignette` + `FX.C` 调色板；当期自己长。
- 场景时间写法：**用 `VZ.G.bar(n)` 或 `const T = { barN: VZ.G.bar(n) }`，不要写 38.4 这种小数**。
- 转场：`VZ.xfade(tl, el("prev"), el("next"), G.bar(n), { d: 1.0, blur: 18 })` 中心在小节正拍；`main.js` 负责开场、bloom→标题、所有转场、`VZ.narrate`、grain（12 Hz 跳变噪点）。
- **end card 亮到最后不淡黑**（`main.js` 不要给 `#fade` 做结尾淡出）。
- 每写 1–2 个场景：`npx --yes hyperframes@0.8.183 check` 0 error；抓帧（`hyperframes still` 或 `preview`）看内容；`frame_audit` 看 THIN/EMPTY/FLOOD，`motion_audit` 看 POP/JOLT/HOLD。
- 常见「丑」：全屏暗没光（加 halation/shafts/glow）；只用色块和标签（画成有材质的物体）；字太多（每屏 ≤ 2 行，数字才放大）；转场用滑动/硬切（用 blur crossfade 中心在 downbeat）。

## 5. 音效 stem（`references/sound.md` + `sfxlib.py` + `sfx_mix.py`）

> **v2 竖屏快剪（2026-12-24 起的默认）走 `vibe-baopu` 的音效包规则**：每期 `scripts/sfx_<slug>.py`（EDL `"sfx_kit"`，模板 `vibe-baopu/scripts/sfx_kit_template.py`），按当期画面自写材质音，不跨期共用固定音效表；自写配方全片最多 1–2 次；`pop/pop-high/pop-low` 全局禁用（`edl.py` 报错）；SFX 归一后 +4~+5 dB makeup drive 进 `tanh` 软削波，drop 段加低频/重击增益与 sub 心跳，dip 压到比 groove 低 6–8 dB。下面长片的「轻床 + 唯一重音」做法只用于 16:9 长片/歌曲模式。

- `sound/make_cues.py`：每条 `cue(id, at, gen, gain, dur, pan, args=...)`，**名字写清画面原因**；位置用和场景相同的数字（`bar(n)`），做到「同一刻或晚 1 帧」（光先于声）。
- 生成器（`sfxlib.py`）：`room_tone, hum, wind, brass_tick, settle, bell, soft_piano, pluck, chord, swell, scratch, dust, gliss_noise, rumble, crackle, modal, karplus, additive…`。
- 电平（BGM 音量 0.62 时）：床 18–26 dB under BGM（约 −42…−33 dB gain）；揭示音 −24…−19；tick −34…−28；**唯一重音**（bar 22 的 `rumble` + settle + 钟音）峰值约 BGM 峰值下 3 dB。`make_cues.py` 顶部 `SHIFT` / `EXTRA` 集中调平。
- 调性：用 BGM 的调（campaign 轨是 F 大调，`note_hz("F4")` 等）；`[关键词]`/揭示音用同调音名。
- 跑：
  ```bash
  python3 sound/make_cues.py
  uv run --with numpy --with scipy python ../../.claude/skills/vibe-zhishi/scripts/sfx_mix.py sound/cues.json assets/sfx-mix.wav --report sound/REPORT.md
  ```
  量级：100+ cue / 150+ 落点 / 真峰值 ≈ −5 dBTP / RMS ≈ −34 dBFS（每期按报告为准）。

## 6. BGM：测量、对位、爆点（`vibe-baodian`）

若用 campaign 原版配乐从 0 s：网格已内建，可跳过测量；**用户给了别的 mp3 / remix / 加长版就必须先量**：

```bash
# 量：网格 + title_lift / dip / drop / outro → sound/BGM.md + bgm-map.json
uv run --with numpy --with scipy python ~/.claude/skills/vibe-baodian/scripts/bgm_structure.py \
    videos/<slug>/assets/bgm/<track>.mp3 --out videos/<slug>/sound/bgm-map.json --md videos/<slug>/sound/BGM.md
# 对位：裁头/跳剪/淡出/缩放 → assets/bgm-synced.wav + sound/bgm-plan.json
uv run --with numpy python ~/.claude/skills/vibe-baodian/scripts/bgm_sync.py \
    videos/<slug>/assets/bgm/<track>.mp3 videos/<slug>/sound/bgm-map.json \
    --out videos/<slug>/assets/bgm-synced.wav --plan videos/<slug>/sound/bgm-plan.json \
    --film-b0 0.092 --film-bar 4.2514 --length 161 --title-bar 4 --dip-bar 18 --twist-bar 22 --end-bar 37
# 挂进合成 + 爆点闪白（bar 22 前 0.10 s 起亮 / 0.72 峰 / 0.55 s 衰减）
python3 ~/.claude/skills/vibe-baodian/scripts/wire_bgm.py --dir videos/<slug> --src assets/bgm-synced.wav \
    --duration 161 --volume <10^((target_gain_db - file_scale_db)/20)> --flash-bar 22 --flash-opacity 0.72
```

实测样例：一条 189.86 s 的加长编排与 campaign 同拍速但整体晚 0.35 s、dip 在 85.5–102.6 s、drop 在 102.56 s（比 twist 晚 2.02 小节）、outro 166.4 s → 裁头 0.35 s + dip 处跳剪 8.56 s（20 ms 等功率交叉淡化）→ drop 落 93.62 s。**每首曲子数字不同，判断树与细节在 vibe-baodian `SKILL.md` / `references/drop.md`。**

## 7. 检查 → 渲染 → 两个成片

```bash
cd videos/<slug>
npx --yes hyperframes@0.8.183 check                                   # 必须 0 error，contrast 全过
npx --yes hyperframes@0.8.183 render -o renders/<slug>_<date>.mp4      # ~3–4 min，全混版
ffmpeg -y -i renders/<slug>_<date>.mp4 -i assets/sfx-mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest \
       renders/<slug>_<date>_sfx-only.mp4                               # SFX-only（画面复制再换声轨）
ffmpeg -i renders/<slug>_<date>.mp4 -af ebur128=peak=true -f null -    # 记到 sound/MIX.md
```
- 验收量级：全混版 ≈ −14 LUFS、真峰值 ≤ −1.5 dBTP；SFX-only 为 stem 原值；`ffprobe` 1920×1080 30fps 161.000 s（片长以当期为准）。
- 注意真峰值：AAC 编码后会过冲；若渲染值 > −1.5 dBTP，remux 时 `-af volume=-0.36dB` 并把 `data-volume` 同步调小。
- 渲染产物约 350–370 MB（x264 ≈ 18 Mbps）；`render.log` 留档。

## 8. 审片（`references/review.md`）

```bash
uv run --with numpy python ../../.claude/skills/vibe-zhishi/scripts/frame_audit.py renders/<full>.mp4 --out review/audit-final
uv run --with numpy python ../../.claude/skills/vibe-zhishi/scripts/motion_audit.py renders/<full>.mp4 --out review/motion-final
uv run --with numpy python ../../.claude/skills/vibe-zhishi/scripts/beat_grid.py video renders/<full>.mp4
```
- 判读与目标（经验值）：`frame_audit` EMPTY 0、THIN ≤ 5 且不连续、FLOOD 落在主体发亮可接受、HOOK 记实际 motion；`motion_audit` HOLD 越少越好、JOLT 只允许设计内的（爆点闪白、金句 swell）、POP 多为逐格点亮属画法本身；`beat_grid video` 目标 **bar ≥ 25% · half-bar ≥ 35%**。
- 写 `review/review.md`：逐项实测表 + 5 维评分（惊艳/直观/可信/节奏/声音）+ **已知项** +「测试判断不了的事」（手感、听感、小屏可读性、平台侧压缩）。
- 审片 2–3 轮，每轮报告目录保留在 `review/`。

## 9. 封面、干净帧、发布文案（`references/publish.md`）

- 干净帧：`../../.claude/skills/vibe-zhishi/scripts/clean_frame.sh`（或 hyperframes still 指定无字幕的 t）。
- 封面：`scripts/make_covers.py` 生成 16:9、4:3、3:4、9:16、1:1、yt 六张 + `_grid.jpg`（手机主页网格实测）；**先设计 3:4**：2–4 字大标题占 ≥75% 宽、一句钩子（一个问题或一句听起来不对的话，一个词用强调色）、一个亮主体；16:9 / 3:4 常用双联画面。
- `publish/发布文案.md`：抖音 / 快手 / 视频号 / 小红书 / B站 / YouTube 的标题、正文、标签、来源声明。
- `publish/publish-kit.md`（直接可复制）：发前检查、发布页逐项、≤12 字标题、1 句 ≤30 字正文、3–5 个话题（垂类固定 1–2 + 实体词 1–2 + 相关热词 0–1，无关热词最多 1 个）、读者回复模板、2 h/24 h SOP、健康阈值、一页速查。不发作者评论/不置顶/不写二楼。
- 各平台：抖音/快手/视频号发 SFX-only（原声开 + App 音乐库同曲从 0 s）或全混版（音乐库版本节奏对不上时）；B站/小红书/YouTube 发全混版。

## 10. 抖音发布与运营（`vibe-douyin`）

- 用 `~/.claude/skills/vibe-douyin/SKILL.md`：`serve_cors.py` 起本地 CORS → 页面内 `upload_video.js` 塞几百 MB 视频 → `state.js` 核对 → 填标题/正文（`\n` 多行一次 fill）→ 话题逐个 type + 点 `tag-dVUDkJ` 首行 → 封面 16:9 + 3:4 → 自主声明 → 发布。
- 需要用户手机的一步（扫码/短信/刷脸）用 handoff，不猜；成功后页面跳 `content/manage?enter_from=publish`，作品列表第一条就是新视频。
- 作品 id：点作品卡片的「评论」数 → 新标签 `work-detail/<id>` →「评论管理」tab。
- 不发作者评论、不置顶、不写二楼（2026-12-24 起）。评论区只用于回复读者。
- 数据：总览五指标；作品卡片有完播率、2 秒跳出率、吸粉量；健康线见 `publish/抖音发布包.md` 的复盘一节。

## 11. 批量（`vibe-baodian/scripts/batch.py`）

清单 `batch.json`（视频仓库根）：
```json
{
  "defaults": {"target_gain_db": -4.2, "length": 161, "film_b0": 0.092, "film_bar": 4.2514,
               "title_bar": 4, "dip_bar": 18, "twist_bar": 22, "end_bar": 37, "flash_opacity": 0.72},
  "episodes": [{"slug": "episode-a", "dir": "videos/episode-a", "audio": "videos/episode-a/assets/bgm/track.mp3"}]
}
```
```bash
python3 ~/.claude/skills/vibe-baodian/scripts/batch.py --manifest batch.json --dry-run
python3 ~/.claude/skills/vibe-baodian/scripts/batch.py --manifest batch.json --only <slug> --steps sync,wire,check
python3 ~/.claude/skills/vibe-baodian/scripts/batch.py --manifest batch.json      # analyze→sync→wire→check→render→mux→measure
```
`batch.py` 只管 BGM 对位→合成→渲染→交付这一段；新集的研究/脚本/场景/stem 仍是本文件 1–6 步。每集开工前确认 `assets/sfx-mix.wav` 是该集终版 stem。

---

## 12. 踩过的坑与解决（通用）

| # | 坑 | 处理 |
|---|---|---|
| 1 | 图片/视频生成工具不可用 | 全部画面 canvas 2D 程序化（真实约束，不是降级）；`FX` + `VZ.L` 足够做「有光的房间」 |
| 2 | 首 3 s motion 偏低（HOOK） | 开场就动：缓慢推近 + 环上流光 + 一个在动的主体；`hook.md` 的四问逐条对 |
| 3 | 某个全屏级 POP（大面积元素单帧出现） | 改成从边缘向中心扫 / 加 0.35 s alpha 淡入；残留记为已知项而不是假装没有 |
| 4 | 渲染后 AAC 真峰值 > −1.5 dBTP | remux 时 `volume=-0.36dB` 并把 `data-volume` 同步调小 |
| 5 | 用户给的 mp3 拍速对但结构错位 | `bgm_structure.py` 量，`bgm_sync.py` 裁头 + dip 处跳剪；不可反向（drop 早于 twist 时脚本退出 2） |
| 6 | `browse.upload` 不能传 >50 MB | `serve_cors.py` + 页面内 fetch/Blob/DataTransfer/change 事件 |
| 7 | `browse.type` 逐字打长中文超时 | 长文本用 `browse.fill`（一次 `\n` 多行）；只有话题 tag 用 `type` 触发下拉 |
| 8 | `execCommand('insertHTML'/'insertParagraph')` 不可靠（Ace 编辑器只认 4 个 .ace-line / 内容重复） | 直接 `fill` 到 `[contenteditable=true]`；话题用 `type` + 点下拉候选 |
| 9 | 点话题候选点错行（点到前缀相近的别的话题） | `Meta+Z` 撤销，等 2 s 重新 snapshot，再点 `tag-dVUDkJ` 第一行并核对 `[data-mention]` |
| 10 | 发布触发账号安全验证 | 「选择其他验证方式」→「扫码验证」→ 用户手机扫码；绝不循环重试 |
| 11 | 网页版「添加音乐→使用」不生效 | 以「原声」发布（全混版已对好 BGM）；音乐标签去手机 App 操作 |
| 12 | 网页版评论管理无置顶 | 不做置顶/作者自评/二楼；只按需回复读者 |
| 13 | 评论管理里按钮要先滚动才进 DOM | `comments_state.js` 先 `scrollIntoView`/滚到底再查 |
| 14 | 场景里引用别期的配色/文案 | 每期配色由 `new_episode.py --accent` 定；场景内容只写当期的 |

## 13. 文件地图

**可复用 skill**
- `~/.claude/skills/vibe-zhishi/` — 方法论 + starter + 质量脚本（frame_audit / motion_audit / beat_grid / check_narration / sfx_mix / sfxlib / bgm_map / bgm_key / song_map / make_covers / clean_frame / still / hook_strip / render）
- `~/.claude/skills/vibe-baodian/` — `SKILL.md` + `bgm_structure.py` `bgm_sync.py` `wire_bgm.py` `batch.py` + `references/drop.md`
- `~/.claude/skills/vibe-douyin/` — `SKILL.md` + `serve_cors.py` `upload_video.js` `state.js` `comments_state.js` + `references/publish-flow.md`
- `~/.claude/skills/vibe-zhishi-full/` — 本文件 + `SKILL.md` + `scripts/new_episode.py`

**一期节目的产物（每个 `videos/<slug>/`）**
- `js/` — `fx.js`（2D 助手，当期自长）· `lib.js kit.js look.js silhouettes.js beats.js`（starter 带）· `scenes.js` + `scenes-b.js`（当期场景）· `narration.js`（当期解说）· `main.js`（bloom/转场/narrate/grain/flash）· `index.html`
- `content/RESEARCH.md`、`content/STORYBOARD.md`
- `sound/make_cues.py`、`sound/cues.json`、`sound/REPORT.md`、`sound/BGM.md`、`sound/bgm-map.json`、`sound/bgm-plan.json`、`sound/MIX.md`
- `publish/covers/`（6 张 + `_grid.jpg`）、`publish/frames/`、`publish/发布文案.md`、`publish/抖音发布包.md`
- `review/review.md` + `review/audit-*`、`motion-*`
- `renders/<slug>_<date>.mp4`（全混版）、`renders/<slug>_<date>_sfx-only.mp4`

**仓库根**：`batch.json`、`batch-report.md`

**发行包里自带的 `repo/`**：一份曾经的成品工程，**只当参考实现读**（`js/fx.js` 的助手清单、`scenes*.js` 的 `push(...)` 写法、`main.js` 的时间线结构、`sound/make_cues.py` 的 cue 组织），它的主题、颜色、场景、文案都不是模板。

## 14. 新一集的起手式（复制即用）

1. `python3 ~/.claude/skills/vibe-zhishi-full/scripts/new_episode.py --slug <slug> --accent "#<hex>" --title "<标题>"`
2. 读 `vibe-zhishi/SKILL.md` 的 Gate A/B/C 与 `references/*`，写 `content/RESEARCH.md` → `js/narration.js`（`beat_grid.py narration --write` + `check_narration.py` 0 error）
3. 按 `js/scenes.js` 的 `push(...)` 模板逐场景写；每场景 `check` + 抓帧；主脊图统一
4. `sound/make_cues.py` + `sfx_mix.py` → `assets/sfx-mix.wav` + `REPORT.md`
5. 有自定义音轨就 `bgm_structure.py` → `bgm_sync.py` → `wire_bgm.py`（爆点闪白 bar 22）；没有就按 campaign 网格直挂 `assets/bgm.m4a`（volume 0.62）
6. `check` → `render` → remux sfx-only → ebur128 → `frame_audit` / `motion_audit` / `beat_grid video` → `review/review.md`
7. `clean_frame.sh` + `make_covers.py` + `publish/发布文案.md` + `publish/抖音发布包.md`
8. `vibe-douyin`：发抖音（短标题/1句正文/热词话题）→ 按需回评 → 看数据
