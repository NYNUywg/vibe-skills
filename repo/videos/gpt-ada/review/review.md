# 审片记录 · 《GPT-Ada：被锁起来的最强模型》

成片：`renders/gpt-ada_2026-12-23_sfx-only.mp4`（1920×1080 · 30 fps · 161.0 s · H.264 + AAC 48 kHz 192k · 约 348 MB）
审片轮次：r1 → r2 → r3（contact sheet 在 `review/r1` `r2` `r3`）→ 终版（`review/final/sheet1.jpg` `sheet2.jpg`，36 帧）
工具：HyperFrames 0.8.183 `check`；`frame_audit.py`（`review/audit-final`）；`motion_audit.py`（`review/motion-final`）；`beat_grid.py video`；ffmpeg `ebur128`；`sfx_mix.py --report`（`sound/REPORT.md`）

## 1. 体检数据

| 项目 | 结果 | 目标 / 参照 |
|---|---|---|
| `hyperframes check` | lint 0 error / runtime 0 error / layout 0 issue / motion 0 error / contrast 13/13 | 0 error |
| 规格 | 1920×1080 · 30 fps · 161.000 s · H.264 17.9 Mbps + AAC 48 kHz 立体声 185 kbps | 1920×1080 / 30 fps / ≈161 s |
| 字幕 | 36 组 / 66 行 / 581 字；`check_narration.py` 0 error 0 warning；`beat_grid.py narration` 36/36 组起点在网格 ±70 ms | 全部落拍 |
| 画面变化卡点 | 40 个最大变化：bar 42%（随机 7%，×6.0）· half-bar 52%（×3.7）· beat 45%（×2.4）· eighth 28%（×1.1） | bar ≥25% · half-bar ≥35% ✅ |
| frame_audit（2 fps，322 帧） | 中位 struct 0.314 · peak 171 · luma 24.7 · bright 0.25% · accent 1.69%；EMPTY 0；THIN 5 帧（无连续 THIN 段）；FLOOD 22 帧（全部是金色代码塔 / 金色楼体 / 标题 bloom 等主体本身）；HOOK 1 | 中位 struct ≥0.18 ✅；无 EMPTY ✅；无 THIN 段 ✅；无 HOOK ❌（见下） |
| 首 3 s | motion 2.1（改前 0.8），参考 hit 3.2–20 | 已把开场黑场后加入 4.2 s 缓慢推近 + 金环流光，仍偏静，如实记录 |
| motion_audit（全 4830 帧） | HOLD 1（127.57 s）· JOLT 2（148.60 s 金句 swell、152.63 s 推近聊天，均为设计内的加速）· POP 222 + 缝上 7 | 见下说明 |
| 声音（ebur128 实测） | 整合响度 −32.6 LUFS · LRA 15.2 LU · 真峰值 −5.1 dBFS；stem 报告真峰值 −5.1 dBTP、RMS −34.1 dBFS；117 cue / 156 落点 | 床在 BGM 下约 20 dB、揭示音 −24…−19、唯一重音 −9 dBFS |
| 结尾 | end card 157.39 s 亮到最后 161.0 s，无淡黑（`review/final` 160.9 s 帧） | 保持亮 |

**POP 说明**：222 条 POP 里绝大多数是 1–4 个 120×120 网格、Δ 8–50 的离散小灯亮起——钢琴键由红转亮（66.5–69.5 s）、代码塔新行（49.3 s）、楼体逐格封顶（124–126 s）、印章与标签入场（18.3 s、23.9 s 等），是这套「逐格点亮」画法本身，不是开关式闪烁。唯一全屏级的是 89.50 s：s08 金色卷帘从两侧合拢，头 0.1 s 边缘 76 px 条带与竖光一次性出现（17 格 Δ53），已把原先「瞬间盖住 90% 画面」的写法（55 格 Δ68）改成从边缘向中心扫过 3.4 s，但起始条带仍有单帧出现；再修需要给卷帘加 0.35 s alpha 淡入并重渲染，留作已知项。

## 2. 评分（skill 的 10 分制）

| 维度 | 分 | 依据 |
|---|---|---|
| 惊艳 | 8 | 主脊图是「金库门里的芯片」：门 → 手机（twist）→ 手机群 → 回扣到门 → 门后光落进手机，一以贯之；金库、芯片、代码塔、机器人臂、雨夜公路、城市窗格、Ada 剪影、BRIEF 灯下工程师、楼群都是「有光的房间」；仍有个别场景偏图表（s04 规格书 / 终端、s10 成果卡） |
| 直观 | 8.5 | 每个机制都在画面里变化：芯片逐格点亮、终端 boot 逐行、机械臂 K.io 抬起花瓶、12 个红键 → 59 键依次亮、雨刷 + 路面检测、卷帘合拢、窗格一片片亮、齿轮与五线谱、楼体逐层封顶；暂停任意一帧因果同框 |
| 可信 | 9 | 每条上屏事实在 `content/RESEARCH.md` 有原文与标注；5.0× 写明「平均估计吞吐」、37.5 万行在配文注明含测试代码、安全评级写明「生物化学、AI 自我提升」并配文补全；end card 两行声明（程序化示意 + 来源）；金句/展望与公告原话分开 |
| 节奏 | 8 | bar 42% / half-bar 52% 超过目标；13 个转场都落在 downbeat 上、各带原因（bloom、光爆、推近）；首 3 s motion 2.1 仍低于参考 hit，扣分主要在此；s05 入场的 47.2–48.8 s 空环已提前 1.35 s 进环消除 THIN 段 |
| 声音 | 8 | 117 条 cue 全部注释画面原因，落点与画面事件同帧或晚 1 帧；bar 16 钢琴 = 10 个上行拨弦、bar 28 五线谱 = 8 个拨弦；dip 段无乐器；bar 22 唯一重音比 BGM 峰值低约 3 dB；电平均为测量值，**未做人耳试听**，且 BGM 未混入（本地无版权文件），故不给 9 |
| **总分** | **8.3** | |

## 3. 最值得再做的三件事（按成本）

1. **首 3 秒再加动势**（中成本，需重渲染 3–5 min）：开场 0–3 s 给金库门加更明显的机械动作（外环刻度旋转提速、锁栓收回、门缝光由细到粗的可见扩张），把 motion 从 2.1 推到 ≥3.2。
2. **s08 卷帘 0.35 s alpha 淡入**（低成本，需重渲染）：消除 89.50 s 的单帧边缘条带 POP。
3. **补 BGM 全混版并试听**（需用户提供有授权的 `bgm.m4a`）：按 `README.md` 加回 `<audio id="bgm" volume 0.62>` 重渲染，再在手机上听一遍 stem 与 BGM 相对音量、逐条确认 cue。

## 4. 帧与数据判断不了的事

- 连续运动的「手感」：推近速度是否合适、衰减是否偏重、转场是否够安静——motion audit 只能抓断裂（POP / HOLD / JOLT），判断不了速度好不好。
- 声音听感：电平是测出来的，没有耳听；请戴耳机听一遍并报时间点。
- 手机小屏可读性：已按 1/3 尺寸看过 3:4 封面（`publish/covers/_grid.jpg`），成片里最小字号（22 px mono 标签）在手机上会偏小但都是辅助标注，主字幕 52 px。
- 抖音平台侧的压缩、BGM 从 0 s 对齐后的实际相位、热点活动是否仍在进行（2026-10 页面写的截止日是 2026-11-30），需要在发布页确认。

## 5. 二轮终审：BGM 对位 + bar 22 爆点（2026-12-23，用户提供 `WE NEVER.mp3` 后）

用户提供了《WE NEVER.mp3》（189.86 s），问是否需要节奏对齐、能否加"中间的爆点"。实测（`sound/BGM.md`）：与 campaign 同拍速（拍 1.0639 s，小节 4.2555 s）但整体晚 0.35 s，**真正下沉段 85.54–102.56 s、drop 在 102.56 s（比片子 twist 晚 2.02 小节）、outro 在 166.39 s 才起**。因此做了 BGM 对位（`assets/bgm-synced.wav`）：裁头 0.35 s，在 dip 开头跳剪 2 小节（源 76.95–85.52 s，20 ms 等功率交叉淡化），片子 dip 改放曲子自己的下沉段，**曲子 drop 正拍落在 bar 22 = 93.62 s**（`sound/bgm-plan.json`：`anchors.drop.film 93.623 = film_target 93.623`；title lift 17.098 = 17.098；outro 157.456 ≈ end card 157.394），端卡淡出到 161.0 s。画面在 bar 22 增补 `#flash`（暖白径向闪白，0.10 s 前起亮、正拍达峰 0.72、0.55 s 衰减），与场景原有 burst / 开门 / stem 的 `lift-impact` 同拍叠加。

| 二轮项目 | 实测 | 判定 |
|---|---|---|
| 成片（全混版） | `renders/gpt-ada_2026-12-23.mp4` · 161.0 s · 366 MB · H.264 1080p30 + AAC 256k | 通过 |
| 全混版电平 | **−14.3 LUFS · LRA 1.9 · 真峰值 −1.7 dBTP**（`sound/MIX.md`） | 目标 −14 LUFS、≤ −1.5 dBTP |
| SFX-only 电平 | −32.6 LUFS · LRA 15.2 · 真峰值 −5.1 dBTP（未变） | 通过 |
| 爆点能量 | 成片 0.25 s 窗 93.25–93.50 s 约 −19 dB → 93.50–93.75 s 约 −9 dB；bar 21→bar 22 小节 RMS **+4.6 dB** | 爆点成立（音轨真实 drop + 画面 + impact 三合一） |
| check | 0 error / 0 warning；contrast 13/13 | 通过 |
| frame_audit（322 帧） | median struct 0.315 · EMPTY 0 · THIN 5 · FLOOD 22（全为主体金色，闪白未触发 FLOOD 阈值）· HOOK 1 | 与一轮一致，通过 |
| motion_audit（4830 帧） | HOLD 2（127.57、130.70 s）· JOLT 3（**93.57 s 闪白起亮**、148.60、152.63 s，均设计内）· POP 230（一轮 222 + 闪白 8） | 通过，新增 JOLT 为爆点闪白 |
| beat_grid video | bar 40% · half-bar 50% · beat 45% · eighth 28% | 与一轮同量级（bar 42→40 / half 52→50 为闪白新增一个非拍点变化） |
| 视觉抽帧 | `review/drop/drop_strip.jpg`：93.43 s 暗金 → 93.60 s 光起 → 93.67 s 暖白泛光达峰（门形仍可辨）→ 94.2–95.3 s 衰减回金色放射 | 通过 |

**二轮已知项**：① BGM 跳剪丢掉了原曲 2 小节（源 76.95–85.52 s），是 20 ms 等功率拼接，不是原曲直出；② 端卡淡出 3.6 s 覆盖了曲子原本更长的 17 s 尾音（161.0 s 片长所限）；③ 闪白使 motion_audit 多 1 条 JOLT（93.57 s）与 8 条 POP，属爆点设计；④ 所有电平面仍为测量值、**未做人耳试听**——请重点听 76.6 s 跳剪处与 93.6 s 爆点的听感。

**爆点方法已固化为专门的 skill**：`~/.claude/skills/vibe-baodian/`（仓库镜像 `.claude/skills/vibe-baodian/`），含 `bgm_structure.py` / `bgm_sync.py` / `wire_bgm.py` / `batch.py` 与 `references/drop.md`；以后给一份音轨 + 一个清单即可批量对位、加闪白、渲染、remux、测量（`batch.json` → `batch-report.md`）。
