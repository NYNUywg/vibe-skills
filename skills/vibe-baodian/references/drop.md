# 爆点（中间的 drop / 重拍）知识卡

从 vibe-zhishi 的 `references/{format-dna.md,beat.md,sound.md,song.md,hook.md}` 与若干次实测音轨沉淀而来（样例只作对照，数字以每次 `bgm-map.json` 为准）。

## 1. campaign 轨的结构（只对 campaign 那条音轨成立）

| bar | 时间 | 音乐 | 片子 |
|---|---|---|---|
| 0–3 | 0.09–17.10 | 极轻的 intro | 钩子（每小节一行） |
| 4 | 17.10 | lift +5.7 dB | 标题 |
| 4–17 | 17.10–76.62 | 主歌 A（奇偶小节高低交替） | 锚定 / 机制 |
| 18 | 76.62 | dip −4 dB | 最低点 |
| 22 | 93.62 | lift 回来 | twist：全片最重一击 |
| 22–36 | 93.62–157.39 | 主歌 B | 展开 / 回收 / 金句 |
| 37 | 157.39 | 音乐停 | end card 亮到底 |

- 重拍 = 每小节第一拍上的 kick（downbeat）。**每个段落变化都正好落在小节正拍**。
- twist 的"最重一击" = 快入 + impact 低音（约在 BGM 峰值下 3 dB 内，修到 1.5 s 防止 sub 拖尾）+ 闪白/爆光；画面密度在 dip 内每小节只变一次、更慢更暗。
- 光先于声：闪白/光的峰值落在正拍或前 ≤ 1 帧，声音峰值落在正拍或晚 1 帧（`beat.md` §5）。
- 音色：BGM 是 F 大调（intro 与 dip 带 F 小调色彩），F/C/G 全片安全，A/D 只在主歌；仪器音用 `bell` / `pluck` / `soft_piano`，一次揭示一个音，在拍上，8–12 dB 在 BGM 以下；永远不要放在空拍上（`beat.md` §6）。

## 2. 用户给的音轨：先量，再决定

同一首曲子的另一版编排 / remix / 加长版，拍速常相同，**段落位置不同**：

| 锚点 | campaign 网格 | 实测样例（一条加长编排） |
|---|---|---|
| 拍 / 小节 | 1.0628 / 4.2514 s | 1.0639 / 4.2555 s |
| B0（首个正拍） | 0.092 s | 0.4255 s（整体晚 0.35–0.40 s） |
| title lift | bar 4 @ 17.10 (+5.7 dB) | bar 4 @ 17.45 (+4.6 dB) |
| dip | bars 18–21 @ 76.62 (−4 dB) | bars 20–23 @ 85.54–102.56（−8.6 dBFS，最低 bar 23 = −10.2） |
| drop | bar 22 @ 93.62 | **bar 24 @ 102.56 (+4.0 dB；瞬态峰 102.64，20 ms −0.9 dBFS)** |
| outro | bar 37 @ 157.39 停 | bar 39 @ 166.39 起 −3.7 dB | 
| 尾音 | 止于 157.39 | 拖到 ~183 s |

结论：把这条 mp3 原样从 0 s 挂上，标题拍点会晚 0.35 s，画面 93.62 的 twist 会落在音乐的 dip 里（能量 −8.1 dB），真正的 drop 在 102.56 空响，end card 时音乐还在满音量。**需要对齐**。

## 3. 对齐的三个方案（按优先级）

1. **改音轨对齐画面**（`bgm_sync.py`，本条采用）：裁头 0.35 s，把曲子 drop 前、dip 段的 2 小节跳掉（源 76.95→85.52 s 的 8.56 s），使曲子自己的 descent（native bar 20–23）正好铺满片子的 dip（bar 18–21），drop 正拍落在 93.62；曲子 outro bar 39 正好落在 end card。**爆点不是加出来的噪点，是 BGM 自己的 drop。**
2. **改画面对齐音轨**：把片子的 twist 挪到曲子 drop 所在小节、dip 拉长到 24 小节、end card 挪到 outro（如 bar 24 / 39 / 46），需要重写场景时间线；只有当片子还在规划阶段、音轨又是固定的（如 song mode 的歌）才划算。
3. **换与 campaign 同版的音轨**：从平台音乐库 / 版权素材拿到 170.5 s 的 campaign 版；或 `song.md` §5 的 `--cut` 思路（从 drop 前一/两小节起片）不适用于这里（它改的是整片起点，不是中段）。

方向判断（`bgm_sync.py` 自动做）：
- `drift = (drop_native − twist_film) − (title_native − title_film)`，以小节计。
- drift > +0.3 bar → 在 dip 开头跳剪（drop 比 twist 晚）。
- |drift| ≤ 0.3 bar → 只裁头 + 结尾淡出，不剪。
- drift < −0.3 bar → 脚本退出；drop 比 twist 早，**不能靠剪接把 drop 往后推**，改片子的 twist 小节或换曲。

## 4. 拼接工艺（别毁掉 kick）

- 裁剪在 48 kHz 立体声 float 样本域做；写 16-bit WAV 前把整个文件等比缩到 `--max-peak -1.0` dBFS（浮点解码真峰值 > 0 dBFS，不缩会硬削波），把缩放写进 `sound/bgm-plan.json` 的 `file_scale_db`。
- 跳剪点放在目标小节正拍**前 20 ms**：前段尾 20 ms cos 淡出，后段从该点起 sin 淡入（等功率），这样新段的小节 kick 起振完整，前段也不会"咔"一声。不要正好切在 kick 上。
- 结尾淡出从 end card 小节（bar 37）到最后一帧做 `0.5·(1+cos(πu))`；若曲子 outro 本来就落在这里，淡出只是补尾，听感是音乐随端卡收束。
- 混音电平：`data-volume = 10^((target_gain_db − file_scale_db)/20)`，`target_gain_db = −4.2 dB` → 成片 BGM ≈ −14 LUFS；`#root` 的 `data-fx-chain` true-peak ceiling 保持 −1.5 dBTP。stem（−32.6 LUFS、TP −5.1 dBFS）叠上去整体响度基本不变。
- 跳剪是可听见的编辑：记录跳掉了源文件哪一段（秒 + 小节），并在 `review.md` 写明，不要假装是原曲直出。

## 5. 爆点的画面与声音（画面已有场景时只做加法）

1. **BGM drop**：bar 22 正拍，+4 dB 小节跳升（来源音轨真实能量）。
2. **画面**：twist 场景本身（`s09`）已在 bar 22 前 0.5 s 起亮、门在 bar 22 前 0.35 s→+0.7 s 冲开、burst 光晕在 `tb=0` 最大后按 `exp(−1.8·tb)` 衰减、背景由暗转金。额外叠一层 `#flash`：径向暖白→金、`mix-blend-mode: screen`，**bar 22 前 0.10 s 开始升到 0.72，正拍达峰，0.55 s 衰减**（`wire_bgm.py --flash-bar 22 --flash-opacity 0.72`）。
3. **声音**：stem 里的 `lift-impact`（rumble，thump 43.65 Hz，1.7 s）、`lift-settle`、F4 bell 仍在 93.62；确保 impact 峰值在 BGM 峰值下 3 dB 内或略低于它。不加 riser、whoosh、boom 堆叠（电影预告音效不属于这个品类）。
4. **避坑**：闪白别做成整屏纯白过曝——径向渐变 + 0.5–0.72 不透明度，四角保持暗；闪白帧记入 `frame_audit` 的 FLOOD，属设计内；`motion_audit` 的 JOLT/POP 会 +1/+几次，记录在 `review.md`。

## 6. 验收清单

- [ ] `bgm-map.json` / `BGM.md` 有明确 `drop`；`title_lift / dip / drop / outro` 与片子 bar 4 / 18 / 22 / 37 的映射在 `bgm-plan.json` 里可读
- [ ] `anchors.drop.film` 与 `film_target` 差 ≤ 0.05 s；`anchors.title_lift.film` 与目标差 ≤ 0.10 s
- [ ] `bgm-synced.wav` 时长 = 片长、48 kHz 立体声、文件峰值 = −1.0 dBFS；`data-volume` 按 `file_scale_db` 配套
- [ ] `hyperframes check` 0 error；`#flash` 的 `opacity` 在 bar 22 − 0.05 s ≈ 0.5、bar 22 后 0.6 s 回到 0（抽帧或读 timeline）
- [ ] 全混版 ebur128：约 −14 LUFS、TP ≤ −1.5 dBTP；SFX-only 的 stem 未被改动
- [ ] 新全混版与 SFX-only 版**画面都含闪白**（SFX-only 从新渲染 remux）
- [ ] `sound/MIX.md`、`review/review.md`、`README.md`、`publish/发布文案.md` 两版用途同步更新
- [ ] 批量：`batch.py --dry-run` 先看锚点和 volume，再真跑；`batch-report.md` 记录每集成败
