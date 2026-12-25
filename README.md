# vibe-skills · Vibe知识大赏 短视频生产 Skills

给 OpenCode / Claude Code 用的一套「竖屏知识短视频」生产技能：**选题 → 研究事实 → 脚本卡拍 → 画面 → 独立音效包 → BGM 对齐 → 渲染 → QA 门禁 → 抖音发布 → 评论巡检**。

> 5 个 skill 都是**通用方法论**，不含任何一期节目的正文/成片；每期的选题、画面、配色、音效包都写在它自己的工程目录里。`repo/videos/gpt-ada/` 是一个已发布的参考工程（只当示例读）。

## 安装

```bash
git clone https://github.com/NYNUywg/vibe-skills.git ~/vibe-skills
cd ~/vibe-skills
bash install.sh            # 装到 ~/.claude/skills/ 并软链到 ~/.config/opencode/skills/；参考工程落到 ~/gpt-ada-vibe
```

`install.sh` 幂等，可重复运行。工具自检：

```bash
node -v; npx --version; ffmpeg -version | head -1; uv --version
```

- **必装**：`node`（npx）、`ffmpeg`/`ffprobe`、`uv`、`python3`
- **发布才需要**：`browse`（`browse install` 装中继 + Chrome 扩展；在 Chrome 里登录抖音创作者中心）
- HyperFrames 固定版本调用（如 `npx --yes hyperframes@0.10.63`），不要 `@latest`

## 包里有什么

| 目录 | 作用 |
|---|---|
| `skills/vibe-zhishi/` | 上游方法论：选题 / 研究 / 脚本 / 钩子 / 视觉 / 动效 / 声音 / 审片 / 封面 / 发布；`references/vertical-short.md` 是最新的**竖屏快剪 v2** 规范（20 卡 × 2 拍 ≈ 42.6 s、1080×1920、三色 + 警示色、粗黑大字、少字封面）；`topic-selection.md` 是选题与评分 |
| `skills/vibe-baopu/` | **爆点剪辑（默认风格）**：切点落拍、每个视觉跳切带对拍音效、dip → riser → drop、drop 每拍低频；`analyze_beatcut.py`（成片 QA）、`edl.py`（EDL 校验 → cues）、`sfx_synth.py`（基础音效合成）、`sfx_kit_template.py`（每期独立音效包模板）、`references/{analysis,edl-template,sfx-recipes}.md` |
| `skills/vibe-baodian/` | BGM 实测、对位、爆点闪白、批跑：`bgm_structure.py` / `bgm_sync.py` / `wire_bgm.py` / `batch.py` |
| `skills/vibe-douyin/` | 用真实 Chrome 在 creator.douyin.com 上传 / 填表 / 发布 / 回评 / 看数据；含 `poll_admin_comments.js`、`reply_comment.py`、`works_registry.py`、`make_watcher.py`（评论巡检自动化） |
| `skills/vibe-zhishi-full/` | 总控配方：`SKILL.md` + `references/full-pipeline.md` + `scripts/new_episode.py` |
| `repo/videos/gpt-ada/` | 一个已发布成片的示例工程（源码级：canvas JS、cues、封面、发布文案、审片记录）；不含 mp4 / 音频 wav |
| `install.sh` | 一键安装（幂等） |

## 2026-12 最新规则（已包含在本仓库）

- **竖屏快剪 v2 为默认**：1080×1920 / 30 fps / 30–60 s / 20 卡 × 2 拍（beat 1.06388 s，CARD 2.12776 s，全长 42.555 s）；每卡一句事实 + 一个巨大 canvas 主体；C1 前 3 秒钩子；C13–C16 dip 压暗、切速减半；C17（34.04 s）drop；C20 片尾来源 + 示意声明 + 一个字/数字能答的 CTA。
- **每期独立音效包**：`sfx_<slug>.py` 写本期专属材质音（每个自写配方全片 ≤2 次），EDL 写 `sfx_kit` / `sfx_banned`；**`pop` / `pop-high` / `pop-low` 全部禁用**（`edl.py` 校验会报错）。
- **厚响混音**：`SFX_MAKEUP_DB=7.5`、`tanh` 软削波、`DROP_GAIN_DB=1.6`、`SUB_AMP=0.85`；门禁：`ebur128` 集成响度 I ∈ [−14.5, −12.5] LUFS，TP ≤ −1.5 dBTP。
- **QA 门禁**：`make_cues.py --check` 0 error；`analyze_beatcut.py --qa` 11/11 PASS（dip ≤ −4 dB、drop ≥ 0 dB、on-grid ≥ 80%、strong onset 100%、drop low impacts ≥ 1.5/s）；抽帧看 20 卡联系表 + 前 3 秒钩子帧。
- **发布规范**：短标题 ≤ 12 字（一句）、正文 1 句 ≤ 30 字、话题 3–5 个（垂类固定词 1–2 + 当期实体词 1–2 + 相关热词 0–1；无关热词最多 1 个，没有就不点；全部从下拉点选）；自主声明「内容为个人观点或见解」；合集「Vibe知识大赏」；**不发作者评论、不置顶、不写二楼**；评论由每 15 分钟 watcher 提醒并按口径回复；作品设为私密/删除后从 `works.json` 移除并停巡。
- **内容边界**：不碰政治、灾难、战争、事故伤亡、未成年、医疗建议、投资建议、真人隐私八卦；不预测；不编数据不伪造来源；事实不过关不发布。

## 装完怎么开工（直接说中文）

- 新一集：**「按 vibe-zhishi-full 的流程，给我做一个新选题的视频」** → 选题卡 → RESEARCH → 脚本卡拍 → 钩子 → 场景 → 音效 → BGM 对位 → 审片 → 封面/文案 → 发抖音
- 只换 BGM / 加爆点：**「给这条换上我给的这个 mp3，把中间的爆点对齐」** → `vibe-baodian`
- 想要更炸、每下都带音效：**「学一下这条参考片的爆点风格 / 给这条加满音效和对拍跳切」** → `vibe-baopu`
- 只发抖音：**「发抖音 / 回评论 / 看数据」** → `vibe-douyin`
- 批量：在 `~/gpt-ada-vibe/batch.json` 的 `episodes` 里加一行 `{slug, dir, audio}` → `python3 ~/.claude/skills/vibe-baodian/scripts/batch.py --manifest batch.json --dry-run`

## 从 gpt-ada 示例重出一版（可选）

`repo/videos/gpt-ada/` 已放进 `~/gpt-ada-vibe/videos/gpt-ada/`。要再出一版成片：

```bash
cd ~/gpt-ada-vibe/videos/gpt-ada
python3 sound/make_cues.py
uv run --with numpy --with scipy python .claude/skills/vibe-zhishi/scripts/sfx_mix.py sound/cues.json assets/sfx-mix.wav --report sound/REPORT.md
# 若 assets/bgm/we-never.mp3 不在（版权音频不进包）：放回原 mp3，然后
uv run --with numpy --with scipy python ~/.claude/skills/vibe-baodian/scripts/bgm_structure.py assets/bgm/we-never.mp3 --out sound/bgm-map.json --md sound/BGM.md
uv run --with numpy python ~/.claude/skills/vibe-baodian/scripts/bgm_sync.py assets/bgm/we-never.mp3 sound/bgm-map.json --out assets/bgm-synced.wav --plan sound/bgm-plan.json --film-b0 0.092 --film-bar 4.2514 --length 161 --title-bar 4 --dip-bar 18 --twist-bar 22 --end-bar 37
python3 ~/.claude/skills/vibe-baodian/scripts/wire_bgm.py --dir . --src assets/bgm-synced.wav --duration 161 --volume 0.84 --flash-bar 22 --flash-opacity 0.72
npx --yes hyperframes@0.10.63 check && npx --yes hyperframes@0.10.63 render -o renders/gpt-ada_full.mp4
```

## 边界 / 注意

- 仓库**不含**版权音频（`we-never.mp3` 因含《We Never》版权不进包）、不含成片 mp4（太大）；按上面命令重生成。
- 字体：Songti SC / Kaiti SC / Baskerville 是 macOS 自带；IBM Plex Mono 在 `assets/fonts/`（OFL 许可）。
- 抖音发布要你本人登录；扫码 / 短信验证 / 刷脸、App 内加音乐等必须手机操作。
- 技能文件装在 `~/.claude/skills/`，OpenCode 通过 `~/.config/opencode/skills/<name>` 软链读取同一份。
