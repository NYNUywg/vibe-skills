# GPT-Ada：被锁起来的最强模型（Vibe知识大赏 格式）

用 GitHub 上的 [`gnipbao/vibe-zhishi`](https://github.com/gnipbao/vibe-zhishi) skill（本地副本 `.claude/skills/vibe-zhishi/`）做的抖音知识视频：Vibe知识大赏 / We Never（若如初见，Hi Noise/秋成，网友叫「开智小曲」）风格。

## 规格

- 1920×1080 横屏 · 30 fps · 161.0 s · 无旁白（屏幕文字即解说）· 36 组 / 66 行 / 581 字
- 节拍网格：B0 = 0.092 s · 一拍 1.0628 s · 一小节 4.2514 s
  - bar 4 = 17.10 s 标题 · bar 18 = 76.62 s dip · bar 22 = 93.62 s twist（唯一重音）· bar 35 = 148.89 s 金句 · bar 37 = 157.39 s 音乐停 + end card（亮到最后不淡黑）
- 画面：全部 canvas 2D 程序化绘制（`js/fx.js` + `js/scenes.js` + `js/scenes-b.js`），每帧是时间 t 的纯函数，无随机、无时间戳、无外部素材
- 音效：`sound/make_cues.py` → `sound/cues.json` → `assets/sfx-mix.wav`（117 条 cue / 156 个落点，F 大调，程序化合成，无第三方采样）
- BGM：用户提供的《WE NEVER.mp3》经 `bgm_structure.py` 实测、`bgm_sync.py` 对位为 `assets/bgm-synced.wav`（与 campaign 同拍速、不同编排；drop 对齐 bar 22 = 93.62 s）

## 成片

| 文件 | 声轨 | 电平（ebur128 实测） | 用途 |
|---|---|---|---|
| `renders/gpt-ada_2026-12-23.mp4` | BGM（对齐剪辑）+ 音效 stem，AAC 256k | −14.3 LUFS · TP −1.7 dBTP · LRA 1.9 | **B站 / 小红书 / YouTube / 西瓜** 全混版 |
| `renders/gpt-ada_2026-12-23_sfx-only.mp4` | 仅音效 stem，AAC 192k | −32.6 LUFS · TP −5.1 dBTP · LRA 15.2 | **抖音 / 快手 / 视频号**：原声打开，App 音乐库选《We Never (Remix)》从 0 s 对齐 |

两版画面完全相同（含 bar 22 的爆点闪白）；SFX-only 是从全混版 `-c:v copy` remux 出来的，不是第二次渲染。

## BGM 对齐与中间的爆点（新）

用户提供的 `~/Downloads/WE NEVER.mp3`（189.86 s，已复制到 `assets/bgm/we-never.mp3`）跟 campaign 轨**拍速几乎一样**（拍 1.0639 s vs 1.0628 s，小节 4.2555 s vs 4.2514 s），但**段落错位**：

| 锚点 | campaign 轨 / 片子网格 | 《WE NEVER.mp3》实测（`sound/BGM.md`） |
|---|---|---|
| 标题 lift | bar 4 @ 17.10 s | bar 4 @ **17.45 s**（晚 0.35 s） |
| dip | bars 18–21 @ 76.62–93.62 | bars 20–23 @ **85.54–102.56**（avg −8.6 dBFS） |
| 爆点 drop | bar 22 @ 93.62 | bar 24 @ **102.56 s**（+4.0 dB；瞬态峰 102.64） |
| outro | bar 37 @ 157.39（停） | bar 39 @ **166.39 s**（−3.7 dB，尾音拖到 ~183 s） |

所以原样从 0 s 挂上会"卡点对、结构错"（twist 落在音乐最暗处，真正的 drop 在 102.56 s 空响）。`assets/bgm-synced.wav`（161.00 s，48 kHz 立体声 16-bit，文件峰值 −1.0 dBFS）是 `bgm_sync.py` 对位后的版本：

- 头部裁 0.35 s → 曲子 title lift 落在 17.098 s（= 片子 bar 4）；
- 在 dip 开头跳剪掉曲子 8.56 s（源 76.95–85.52 s ≈ 2 小节；20 ms 等功率交叉淡化，切点在小节正拍前 20 ms，不伤 kick）→ 片子 dip（76.62–93.62 s）放的是曲子自己的下沉段（native bar 20–23），**曲子 drop 正拍落在 93.62 s = 片子 twist**（`sound/bgm-plan.json`：`anchors.drop.film 93.623 = film_target 93.623`）；
- 曲子 outro bar 39 落在 157.456 s = end card（bar 37），从 bar 37 到 161.0 s 余弦淡出到静音；
- 成片里 `data-volume="0.84"`（`file_scale_db = −3.04 dB`，净增益约 −4.5 dB），`#root` 保留 −1.5 dBTP true-peak ceiling。最终音频另在 remux 时 −0.36 dB 编码 AAC 256k（让 AAC 过冲后真峰值仍 ≤ −1.5 dBTP）。

**爆点（中间的重拍）= 三件事同时落在 bar 22 正拍**：① BGM 自己的 drop（小节 RMS 由 −13.2 跳到 −9.1，+4.1 dB）；② `s09` 场景原有的 burst 光晕 + 开门 + 门后光；③ 新增 `#flash` 暖白闪白（`js/main.js` 的 `vz:drop-flash` 块：bar 22 前 0.10 s 起亮、正拍达峰 0.72、0.55 s 衰减）。stem 里 93.62 s 的 `lift-impact`（rumble，thump 43.65 Hz）+ settle + F4 bell 不变。成片实测：bar 21（89.37–93.62）→ bar 22（93.62–97.87）RMS 跳升 **+4.6 dB**；0.25 s 窗 93.25–93.5 s 约 −19 dB → 93.5–93.75 s 约 −9 dB。

> 跳剪是可听见的编辑（不是原曲直出），已在 `publish/发布文案.md` 与 `review/review.md` 写明。原曲版权归 Hi Noise / 秋成。

## 专门的 skill：`vibe-baodian`（爆点卡点 + 批量）

- 位置：`~/.claude/skills/vibe-baodian/`（仓库镜像 `.claude/skills/vibe-baodian/`）
- 内容：`SKILL.md`、`references/drop.md`（爆点知识卡）、4 个脚本：
  - `bgm_structure.py` 任意音轨 → 网格 + title_lift / dip / drop / outro（`sound/bgm-map.json`、`sound/BGM.md`）
  - `bgm_sync.py` → 按片子 bar 网格裁/跳剪/淡出/缩放（`assets/bgm-synced.wav`、`sound/bgm-plan.json`）
  - `wire_bgm.py` → 幂等写入 `<audio id="bgm">` 与 `#flash` + tween
  - `batch.py` → 清单驱动批量：analyze → sync → wire → check → render → mux → measure，写 `batch-report.md`
- 用法（在仓库根 `/Users/sm3246/gpt-ada-vibe`）：

```bash
python3 ~/.claude/skills/vibe-baodian/scripts/batch.py --manifest batch.json --dry-run
python3 ~/.claude/skills/vibe-baodian/scripts/batch.py --manifest batch.json --only gpt-ada --steps sync,wire,check
python3 ~/.claude/skills/vibe-baodian/scripts/batch.py --manifest batch.json     # 全部步骤，含 3–4 min 渲染
```

新一集只需在 `batch.json` 的 `episodes` 里加一行 `{slug, dir, audio}`；干跑会先打印量出的锚点和自动算出的 volume，确认 `anchors` 再真跑。

## 发布到抖音（浏览器实操）

- 专门的 skill：`~/.claude/skills/vibe-douyin/`（仓库镜像 `.claude/skills/vibe-douyin/`）——`SKILL.md` + `scripts/{serve_cors.py, upload_video.js, state.js, comments_state.js}` + `references/publish-flow.md`（本次 2026-12-23 GPT-Ada 实跑记录，作品 id `7722437480351370496`）。
- 用法：说「发抖音 / 回评论 / 看数据」即可；需要用户手机的一步（扫码/短信验证码、置顶评论、App 内加音乐）会明确交给你手动完成。
- 本次已发布：2026-12-23 18:01，作品状态正常，标题/正文/4 个话题/横竖封面/自主声明已填；作者置顶评论 + 二楼来源已发（二楼由电脑端评论管理回复）。
- **未挂音乐标签**：创作者中心网页版「添加音乐」→「使用」未生效，作品以「原声」发布（声音 = 已对齐 93.6 s 爆点的全混版）；置顶评论需在手机 App 长按完成。

## 目录

- `index.html` · `js/` — HyperFrames 合成（`main.js` 时间线，`fx.js`/`scenes.js`/`scenes-b.js` 绘制，`narration.js` 屏幕解说）
- `content/RESEARCH.md` — 每条上屏事实的出处与「不能说的话」
- `content/STORYBOARD.md` — 分镜、节拍、声音设计
- `sound/` — cue 表生成脚本、cue sheet、混音报告；`BGM.md` / `bgm-map.json`（音轨实测）、`bgm-plan.json`（对位方案）、`MIX.md`（两版成片实测电平）
- `publish/抖音发布包.md` — 抖音一键照做：发前检查、发布页逐项、标题/正文/话题、置顶评论、回复模板、2h/24h SOP、流量阈值
- `publish/发布文案.md` — 抖音 / 快手 / 视频号 / 小红书 / B站 / YouTube 标题、正文、标签、声明
- `publish/covers/` — 16:9 / 4:3 / 3:4 / 9:16 / 1:1 / YouTube 封面与主页网格实测图
- `publish/frames/` — 无字幕干净的封面底帧（3840×2160）
- `review/` — 审片记录（`review.md`）、三轮 contact sheet、frame audit / motion audit / beat grid 报告；`audit-drop/`、`motion-drop/`、`drop/drop_strip.jpg`（BGM 对位后二轮终审）
- `../../batch.json` · `../../batch-report.md` — 批量清单与本次批跑报告；专门的 skill 在 `~/.claude/skills/vibe-baodian/`（仓库镜像 `.claude/skills/vibe-baodian/`）

## 复现

```bash
# 1) BGM 测量与对位（等价于 batch.py 的 analyze + sync + wire）
uv run --with numpy --with scipy python ~/.claude/skills/vibe-baodian/scripts/bgm_structure.py assets/bgm/we-never.mp3 --out sound/bgm-map.json --md sound/BGM.md
uv run --with numpy python ~/.claude/skills/vibe-baodian/scripts/bgm_sync.py assets/bgm/we-never.mp3 sound/bgm-map.json --out assets/bgm-synced.wav --plan sound/bgm-plan.json --film-b0 0.092 --film-bar 4.2514 --length 161 --title-bar 4 --dip-bar 18 --twist-bar 22 --end-bar 37
python3 ~/.claude/skills/vibe-baodian/scripts/wire_bgm.py --dir . --src assets/bgm-synced.wav --duration 161 --volume 0.84 --flash-bar 22 --flash-opacity 0.72

# 2) 检查、渲染全混版、remux SFX-only（画面复制，只换声轨）
npx --yes hyperframes@0.8.183 check
npx --yes hyperframes@0.8.183 render -o renders/gpt-ada_2026-12-23.mp4
ffmpeg -y -i renders/gpt-ada_2026-12-23.mp4 -i assets/sfx-mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest renders/gpt-ada_2026-12-23_sfx-only.mp4

# 3) 测量与审片
ffmpeg -i renders/gpt-ada_2026-12-23.mp4 -af ebur128=peak=true -f null -   # 结果见 sound/MIX.md
uv run --with numpy python ../../.claude/skills/vibe-zhishi/scripts/beat_grid.py video renders/gpt-ada_2026-12-23.mp4
uv run --with numpy python ../../.claude/skills/vibe-zhishi/scripts/frame_audit.py renders/gpt-ada_2026-12-23.mp4 --out review/audit-drop
uv run --with numpy python ../../.claude/skills/vibe-zhishi/scripts/motion_audit.py renders/gpt-ada_2026-12-23.mp4 --out review/motion-drop

# 4) 音效 stem 的源（仅在改 cue 后才需要重跑）
python3 sound/make_cues.py
uv run --with numpy --with scipy python ../../.claude/skills/vibe-zhishi/scripts/sfx_mix.py sound/cues.json assets/sfx-mix.wav --report sound/REPORT.md
```

> 交付的全混版在 HyperFrames 渲染之后多了一步 remux：解码渲染出的声轨 → `volume=-0.36dB` → 编码 AAC 256k 并 `-c:v copy`（因为 `data-volume=0.875` 渲染时 AAC 过冲后真峰值为 −1.2 dBTP；减 0.36 dB 后 −1.7 dBTP）。`index.html` 里的 volume 已同步改为 `0.84`，用 composition 直接再渲染结果一致（−14.3 LUFS / −1.7 dBTP 左右）。
