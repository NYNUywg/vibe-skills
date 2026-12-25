# 《GPT-Ada：被锁起来的最强模型》分镜与节拍表

- 规格：1920×1080 横屏 · 30 fps · 161.0 s · 无旁白（屏幕文字即解说）· 音效 stem + 平台 BGM《We Never (Remix)》从 0 s 起
- 节拍网格：B0 = 0.092 s，一拍 1.0628 s，一小节 4.2514 s；`bar n = 0.092 + 4.2514·n`
- 关键骨架：bar 4 = 17.10 s 标题 · bar 18 = 76.62 s dip · bar 22 = 93.62 s twist（门开、唯一重音）· bar 35 = 148.89 s 金句 · bar 37 = 157.39 s end card，亮到最后不淡黑
- 画面：全部 canvas 2D 程序化绘制（`js/fx.js` + `js/scenes.js` + `js/scenes-b.js`），每帧是全局时间 t 的纯函数，无随机、无时间戳
- 文字：36 组 / 66 行 / 581 字（平均 4.07 字/秒），全部落在拍点上（beat_grid 36/36，±70 ms）；`check_narration.py` 0 error 0 warning

## 结构总览

| 段落 | 小节 / 时间 | 场景 id | 画面 | 屏幕解说（组号） |
|---|---|---|---|---|
| Hook | bar 0–3（0.09–17.10） | s01 | 锁着的金库门与发光芯片；红光 PREPAREDNESS 环（bar 1）；「GPT-Ada」大字（bar 2）；门缝漏光（bar 3）；结尾 bloom 涌入标题 | 1–4 |
| Title | bar 4（17.10–21.35） | s02 | 金辉绽放，「GPT-Ada / 被锁起来的最强模型 / THE MODEL BEHIND THE DOOR」，红印「限」 | （bar 2 已点名） |
| Anchor | bar 5–6（21.35–29.85） | s03 | `2026.12.21` 发布日、OpenAI Voyager 邀请制卡片、五位首批合作方绕轨（AMD / Shopify / Higgsfield / Epic Games / Diode Computers）；bar 6 亮出「首个模型 · GPT-Ada」 | 5–6 |
| 芯片 | bar 7–10（29.85–46.86） | s04 | 规格书打字 → 芯片逐格点亮 → 仿真终端 boot Linux → `5.0×` → GDPx 条形图 37.1 vs 15.6 | 7–10 |
| 智能体 | bar 11–14（46.86–63.86） | s05 | 70 个光点环绕、代码之塔升起；左栏数字 2 天 / 375,000 行 / 98% / 2,130 词 | 11–14 |
| 机器人 | bar 15–16（63.86–72.36） | s06 | 机械臂从 3D 打印机取出花瓶；钢琴 12 个红键错音 → 59 键依次点亮、音符飘起 | 15–16 |
| 游戏 | bar 17（72.36–76.61） | s07 | 雨夜森林公路、网格落日、拉力车、雨丝；PROMPT 卡逐字打出 | 17 |
| Dip | bar 18–21（76.62–93.62） | s08 | 转入冷红色调：锁与 `CRITICAL`；风险条 网络安全 CRITICAL / 生物化学 HIGH / AI 自我提升 HIGH；金光从两侧合拢，封门 | 18–21 |
| Twist | bar 22–24（93.62–106.38） | s09 | bar 22 光爆、门成为亮着的手机形；英文原文逐字打出 + 出处；bar 24 金色中译；城市窗格一片片亮起 | 22–24 |
| Develop | bar 25–26（106.38–114.88） | s10 | 四张成果卡（芯片 / 软件 / 机器人 / 游戏）流入主手机；bar 26 四部副本手机出现、主手机亮起「GPT-Ada for everyone」，`BROADLY AVAILABLE MODELS · 所有人的模型` | 25–26 |
| Ada Lovelace | bar 27–28（114.88–123.38） | s11 | 椭圆剪影肖像（代码绘制）+ 姓名生卒；OpenAI 命名原句；齿轮与打孔卡带；bar 28 五线谱上 8 个音符依次亮起 | 27–28 |
| 人机分工 | bar 29–31（123.38–136.14） | s12 | 工程师在灯下写 BRIEF（goal / tests / limits → 红印「向」）；光点流向六座由代码层堆起的楼；右上 `2,130 词 → 375,000 行` | 29–30 |
| 提问 | bar 32（136.14–140.39） | s13 | PROMPT 输入框打出「我想做……」，三个建议词「一个游戏 / 一颗芯片 / 一首曲子」 | 31–32 |
| 回扣 | bar 33–34（140.39–148.89） | s14 前段 | 回到开头那扇门（BACK TO THE DOOR / PREPAREDNESS: CRITICAL）；bar 34 门开，芯片飞出 | 33–34 |
| 金句 | bar 35（148.89–153.14） | s14 中段 | 门退到右侧成光晕；左边三部小手机（少数人），右边大手机亮起「GPT-Ada 正在来到你身边」；`TODAY / TOMORROW · EVERYONE` | 35 |
| 对话 | bar 36（153.14–157.39） | s14 后段 | 推近成大手机聊天界面：「在吗？」→ 输入中… → 「在。」 | 36 |
| End card | bar 37–末（157.39–161.0） | s15 | `GPT-Ada / 被锁起来的最强模型 / THE MODEL BEHIND THE DOOR`；「致每一个，被 AI 推着往前跑的人。」；互动条「最强模型被锁起来，该不该？评论区，打「该」或「不该」」；来源与示意声明两行；保持亮着到最后一帧 | （无旁白） |

## 场景切换（blur crossfade 中心落在 downbeat，d = 1.0 s，dip 入口 d = 1.6 s）

21.35（bar 5）· 29.85（bar 7）· 46.86（bar 11）· 63.86（bar 15）· 72.36（bar 17）· 76.62（bar 18）· 93.62（bar 22）· 106.38（bar 25）· 114.88（bar 27）· 123.38（bar 29）· 136.14（bar 32）· 140.39（bar 33）· 157.39（bar 37）

## 声音设计（`sound/make_cues.py` → `sound/cues.json` → `assets/sfx-mix.wav`）

117 条 cue / 156 个落点，F 大调（F3 = 174.61 Hz），每条 cue 都有画面原因，落点与画面事件同一时刻或晚 1 帧：

- 环境床（-34…-27 dBFS 峰值，BGM 下方约 20 dB）：金库房噪与 48 Hz 嗡鸣（hook、回扣段）、芯片段房噪、智能体段 55 Hz 机鸣、实验室房噪、雨夜风声 + 70 Hz 引擎、dip 段压低到 1800 Hz 的房噪与 41 Hz 低鸣、develop 段通铺房噪。
- 揭示音：概念词 bar 2（bell C5 + settle）、标题 bar 4（bell F4 + soft piano C5 + settle）、bar 9 `5.0×`（bell C5）、bar 12/53.2/57.49/59.92 四行数字（F3 / C5 / C4 / F5）、bar 16 钢琴完成（C5）、bar 25 四张成果卡（F3/C4/F4/G4）、bar 26「所有人的模型」（F5）、bar 27（soft piano F4）、bar 29 BRIEF settle、bar 32（F4）、bar 34 门开（C5 + F–C–F 和弦）、bar 35 金句（settle + soft piano F4/C5 + bell F5）、bar 37 end card（settle + F4/C5/F5）。
- 画面即声音：bar 16 钢琴键点亮 = 10 个上行拨弦（F4 G4 A4 C5 D5 F5 G5 A5 C6 F4，随机种子轮换）；bar 28 五线谱 8 个音符依次亮起 = 8 个拨弦（F4 G4 A4 C5 D5 F5 G5 C6，左右声像随 x 移动）。
- 机械音：金库环（bar 1）、红印与 PASS 印章（brass tick）、规格书/提示词/引文/对话的书写与打字（scratch）、机械臂（gliss_noise 260→480 Hz）、门合（420→90 Hz）与芯片飞出（260→640 Hz）、齿轮 4 次棘轮、楼体首层 6 次轻 tick。
- 唯一重音：bar 22 = 93.62 s 的 `rumble`（-9 dBFS 峰值，比 BGM 峰值低约 3 dB）+ settle + 钟音，前置 1.25 s 的上升 swell；dip 期间不放任何乐器音，只用低鸣、棘轮和关门声。
- 电平：stem 真峰值 -5.1 dBTP、整体 RMS -34.1 dBFS（`sound/REPORT.md` 列出全部 156 个落点的放置峰值）；`index.html` 根节点带 −1.5 dBTP true-peak ceiling。成片 AAC 声轨 ebur128 实测：整合响度 −32.6 LUFS，LRA 15.2 LU，真峰值 −5.1 dBFS（测量值，未做耳听）。
- 卡点：`beat_grid.py video` 对成片 40 个最大画面变化测得 bar 42%（随机 7%，×6.0）、half-bar 52%（×3.7）、beat 45%（×2.4），超过 skill 目标（bar ≥25%、half-bar ≥35%）。
- 画面体检（`frame_audit.py`，2 fps / 322 帧）：中位 struct 0.314、peak 171、luma 24.7、bright 0.25%、accent 1.69%；EMPTY 0 帧；THIN 5 帧（无连续 THIN 段）；FLOOD 22 帧（全部落在金色代码塔 / 金色楼体 / 标题 bloom 等主体本身）；HOOK 1 条（首 3 s motion 2.1，已由开黑后缓慢推近 + 金环流光把 0.8 提到 2.1，仍低于参考 hit 的 3.2–20，如实记录）。

## 交付

| 文件 | 音频 | 用途 |
|---|---|---|
| `renders/gpt-ada_2026-12-23.mp4` | BGM（`assets/bgm-synced.wav`，对齐剪辑）+ 音效 stem（366 MB） | B站 / 小红书 / YouTube / 西瓜 全混版 |
| `renders/gpt-ada_2026-12-23_sfx-only.mp4` | 仅音效 stem（AAC 192k；348 MB） | 抖音 / 快手 / 视频号：原声打开，在平台音乐库选《We Never (Remix)》从 0 s 对齐 |
| BGM 对位 | `WE NEVER.mp3` 裁头 0.35 s、dip 前跳剪 2 小节（8.56 s）；曲子 drop 正拍落在 bar 22 = 93.62 s；端卡淡出到 161.0 s（见 `sound/bgm-plan.json`） | 全混版；bar 22 另叠 `#flash` 暖白闪白（0.10 s 起亮 / 0.72 峰 / 0.55 s 衰减） |
