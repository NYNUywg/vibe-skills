# SFX 配方：每一下「跳」怎么发声

> **2026-12-24 通用规则**：每期写自己的 `scripts/sfx_<slug>.py` 音效包（EDL `"sfx_kit": "<slug>"`），按当期画面里的东西写配方，不跨期共用固定音效表；同一自写配方全片最多 1–2 次；**`pop` / `pop-high` / `pop-low` 全局禁用**；SFX 要响、要厚（makeup + `tanh` 软削波），drop 单独加低频。细则见 `SKILL.md`「音效包：每一期写自己的」，骨架见 `scripts/sfx_kit_template.py`。

两条来源：

1. **`media-use` 自带库**（离线可用，`~/.claude/skills/media-use/audio/assets/sfx/`）：`whoosh`、`whoosh-short`、`whoosh-cinematic`、`click-soft`、`click`、`impact-bass-1`、`impact-bass-2`、`chime`、`sparkle`、`ping`、`notification`、`riser`、`glitch-1/2/3`、`error`、`key-press`、`typing`（`pop` 族不再使用）。要更贴切的也可以 `npx hyperframes media-use resolve --type sfx --intent "…"`（走 Openverse CC0/CC BY，要留 `CREDITS.md`）。
2. **`scripts/sfx_synth.py` 基础合成器**（零依赖、确定性、可逐镜调长度/音高）：`whoosh`、`whoosh-short`、`whoosh-long`、`impact`、`impact-short`、`boom`、`tick`、`tick-high`、`chime`、`chime-low`、`sparkle`、`riser`、`riser-short`、`rip`、`glitch`。它只提供中性节奏层；**有性格的声音**写进当期 `scripts/sfx_<slug>.py` 的 `EXTRA`（用 `sfx_synth` 的 `_t/_rng/_svf_bandpass/_lp1/_hp1/_norm/_fade` 等积木，20 行左右一个配方）。

```bash
python3 ~/.claude/skills/vibe-baopu/scripts/sfx_synth.py --out assets/sfx_synth     # 全部生成
python3 ~/.claude/skills/vibe-baopu/scripts/sfx_synth.py --list                     # 列名字
```

合成时长与峰值（`sfx_synth.py` 默认）：

| 名字 | 时长 | 峰值（单声道归一） | 听感 / 用在哪 |
|---|---|---|---|
| `whoosh` | 0.26 s | −1 dB | 空气扫过；普通换景/硬切（主力，每条切点都给） |
| `whoosh-short` | 0.13 s | −1 dB | 更快更尖；闪现、元素滑入、快速切 |
| `whoosh-long` | 0.42 s | −1 dB | 低频多一点；dip 入场、慢一点的转场 |
| `impact` | 0.55 s | −0.8 dB | 子低频下潜 + 短点击；大节点、drop 每拍 |
| `impact-short` | 0.30 s | −0.8 dB | 短促重击；drop 段每拍、数字落定 |
| `boom` | 1.10 s | −0.8 dB | 长轰鸣；drop 首帧、全片最强一击 |
| `tick` | 0.035 s | −6 dB | 数字/进度步进 |
| `tick-high` | 0.028 s | −6 dB | 每 1/8 拍高频亮点（drop 段） |
| `chime` | 1.40 s | −4 dB | 钟/铃；揭示、片尾 |
| `chime-low` | 1.60 s | −4 dB | 低八度钟声；dip 结束/答案揭晓 |
| `sparkle` | 0.55 s | −7 dB | 高音碎闪；drop 点缀、光晕 |
| `riser` | 1.80 s | −4 dB | 噪声+正弦上扫，**峰值在最后一帧**；蓄力段用，终点=drop |
| `riser-short` | 0.90 s | −4 dB | 短蓄力 |
| `rip` | 0.16 s | −5 dB | 下扫撕裂；切断/劈开/裂开 |
| `glitch` | 0.18 s | −6 dB | 数字卡顿；翻转/故障/失灵 |

## 1. 动作 → 声音方向（示例，不是固定配方；`pop` 族不用）

具体用哪个音效由**当期画面里的东西**决定；表里是方向与量级，不是必须照抄的名字。

| 画面动作 | 主音效（峰值落在切点） | 叠层（可省） | 混音增益（相对 BGM 峰值） |
|---|---|---|---|
| 普通换景 / 硬切 | 空气扫过 whoosh 类（基础 `whoosh` 或自写空气声） | 1–2 帧 RGB 分离（画面） | whoosh −15 ~ −16 dB |
| 快速闪现 / 小元素滑入 | `whoosh-short` 或该物体的短促材质声（塑料「嗒」、木「笃」、金属「叮」…） | 轻 sparkle / 亮音 | whoosh −16 dB / 材质声 −9 ~ −11 dB |
| 主体入场 / 砸进画面 | 低频 `impact`/`boom` 类 | 材质撞击短音 | impact −2 ~ −4 dB（大节点可 0） |
| 小元素出现 | 按物体材质自写短音（纸、木、塑料、玻璃、电子提示…） | — | −8 ~ −11 dB |
| 数字步进 | 与材质相符的连续步进音（计数连点、机械 tick、电子滴声） | 末步 `chime`/`impact-short` | tick −11 ~ −13 dB / 末步 −5 dB |
| 切断 / 劈开 / 裂开 | 撕裂/撕开声（`rip` 或自写） | `impact-short` + `sparkle` | rip −9 dB / impact −4 dB |
| 翻牌 / 翻转至揭示 | 翻动 `whoosh-short` + 到位轻击（材质短音）+ `chime`/`sparkle` 或自写亮音 | — | −15 / −11 / −9 dB |
| 故障 / 失灵 / 打断 | `glitch` | `whoosh-short` | −8 dB |
| dip 入场（泄气） | 很轻的 `whoosh-long` 或一滴/一声材质轻音 | 可完全静音 | −18 ~ −20 dB |
| 蓄力段 | `riser` 终点=drop 首帧 | 切点 `whoosh` 渐强 | riser −10 → −3 dB |
| **drop 首帧** | `boom` 或 `impact`（0 dB） | 画面动作专属音（快门/闪光/玻璃碎…）+ `whoosh-short` + `sparkle` + `chime`（各层峰值错开 ≤ 40 ms） | −12 / −13 / −14 dB（低频层不压） |
| drop 段每拍 | `impact-short`（或 `impact`、库 `impact-bass-1` 裁短） | 轻 `whoosh` | 比建置的 impact 再抬 1–2 dB（约 −4 ~ −5 dB，统一软削波） |
| drop 段每 1/8 拍 | `tick-high` / `sparkle` 交替 | — | −14 ~ −16 dB（是亮点，不是主角，但要听得见） |
| 片尾 / 金句定格 | `chime-low` / `chime` + `sparkle` + 轻收尾 impact | — | −9 / −12 / −7 dB |

**增益不是绝对 dBFS**：以上是「相对当期 BGM 峰值」的口径。典型做法：BGM 峰值归一到 −1.0 dB 再乘 `<audio data-volume>`（按实测，约 1.0–1.1 区间）；SFX 轨峰值先归一到 **−5.0 dBFS**，再整体给 **+4~+5 dB makeup drive** 进 `tanh(buf/0.98)*0.98` 软削波，让每一下「身体」顶出来。混完用 `ebur128` 看整片 I / LRA / TP。

## 2. 每期音效包协议（episode SFX kit）

```
工程/
  sound/edl.json                 # "sfx_kit": "<slug>", "sfx_banned": ["pop","pop-high","pop-low"]
  v2/scripts/sfx_<slug>.py       # 当期音效包（复制 scripts/sfx_kit_template.py 改）
  v2/scripts/make_cues.py        # 读 EDL 的 sfx_kit → import 包 → ontions 注入 edl.py
  v2/scripts/build_audio.py      # 混音时 import 包并 install(sfx_synth)，用完即弃
  build/onsets.json              # 包内每个配方的峰值位置（自动算）
```

包的最小接口（见 `scripts/sfx_kit_template.py`）：

```python
EXTRA = {}                      # name -> zero-arg callable returning mono float64 @48k
BANNED = ("pop", "pop-high", "pop-low")

def install(sx):                # sx = sfx_synth module
    sx.RECIPES.update(EXTRA)
    for n in BANNED:
        sx.RECIPES.pop(n, None)

def onsets():                   # name -> seconds of argmax(|x|)
    ...
```

- 包内配方从 `sfx_synth` 的积木（`_t/_rng/_svf_bandpass/_lp1/_hp1/_norm/_fade`）或 `media-use` 库文件来；每个配方带一个固定 `seed`，保证逐样本可复现。
- 包内名字不要和基础合成器重名（会覆盖基础层）。
- `edl.py` 的 `ONSET_S` 只含基础层；包内名字的 onset 由 `make_cues.py` 现算后通过 `--onsets` 注入，否则会被判 `unknown sfx`。
- `pop` / `pop-high` / `pop-low`：基础合成器已删、`edl.py` 校验直接报错、各期 `install()` 再删一次——三层都挡住。

## 3. 混音骨架（`build_audio.py` 可以照这段重写）

```python
import numpy as np, json, wave
from sfx_synth import render, SR   # 或自己用 ffmpeg 把库文件解成 48k mono float

LEN = 42.56
SFX_PEAK_DB = -5.0      # 归一峰值
SFX_MAKEUP_DB = 7.5     # 归一后再 +7.5 dB raw drive（约等于净 +4.5 dB）
DROP_SUB_AMP = 0.85     # drop 段每 1/4 拍一记低频心跳（例：76 Hz，指数衰减）
DROP_GAIN_DB = 1.6      # drop 段 BGM 相对 groove 的额外增益

sfx = np.zeros((int(LEN * SR), 2), dtype=np.float64)

ONSET = {...}            # 基础层 onset；包内配方由 onsets() 现算，用 cue['t'] 直接落点

cues = json.load(open("build/cues.json"))["cues"]     # 由 edl.py 生成，t 已扣过 onset
for q in cues:
    x = render(q["name"])                              # mono float
    start = max(0, int(round(q["t"] * SR)))
    g = 10 ** (q["gain_db"] / 20.0)
    end = min(len(sfx), start + len(x))
    seg = x[: end - start] * g
    sfx[start:end, 0] += seg * 0.7071
    sfx[start:end, 1] += seg * 0.7071

# 1) 归一 → makeup → 软削波（让每一下有身体，峰值仍 < 1.0）
peak = np.max(np.abs(sfx)) + 1e-9
sfx *= (10 ** (SFX_PEAK_DB / 20.0)) / peak
sfx *= 10 ** (SFX_MAKEUP_DB / 20.0)
sfx = np.tanh(sfx / 0.98) * 0.98

# 2) drop 段加低频心跳：每 1/4 拍一记（不要按 cue 让位；整体再软削波一次）
#    例：76 Hz 正弦 * 快起指数衰减（~180 ms），幅度 DROP_SUB_AMP
#    sfx[s:e] += amp * sin(2π F (t-t0)) * env
# sfx = np.tanh(sfx / 0.98) * 0.98

# 3) BGM：按段包络。groove=1.0；dip=0.5（−6 dB）；drop=10**(DROP_GAIN_DB/20)；尾部淡出
#    在 drop 正拍前 ~50 ms 用 smoothstep 过渡，避免咔哒声
```

要点：

- **峰值对齐**：`cue_t = cut_t + offset_ms/1000 − ONSET[name]`。`edl.py --cues` 已经按 `ONSET_S` 算好 `t`，混音端直接 `start = t × SR`，不要再减一次。
- **要响**：只把 SFX 归一到 −1 dB 是不够的——峰值已经顶到天花板，听感还是轻。归一后加 makeup drive 进 `tanh` 软削波，响度（RMS）真正上去，峰值仍被压在 1.0 以内。
- **drop 段加料**：drop 正拍多叠一记低频 impact；drop 里每拍 `impact-short` 增益比建置重 1–2 dB；drop 的低频心跳/重击不让位给普通 cue；drop 的 BGM 再抬一点。dip 要真的安静（比 groove 低 6–8 dB），有落差 drop 才炸。
- **侧链/手画包络**：对 BGM 在 `impact` 处压 1.5–2 dB、80–150 ms 恢复（`bgm *= 1 − 0.18 × env(t − t_impact)`），重击会更「顶」出来。
- **dip 段**：BGM 直接乘 0.5（−6 dB）或把 BGM 换成纯鼓少的段落，SFX 只留 1–2 记很轻的材质音或 whoosh-long；留 0.3–0.8 s 真空白更炸。
- **drop 段**：每拍一记 `impact-short` 是密度的来源；每 1/8 拍的高频亮点要轻（−14 dB 以下），它只是「闪一下」，不能盖过 kick。
- **两版交付**：全混版 `I = −13.5 ± 0.7 LUFS / TP ≤ −1.5 dBTP / LRA 5–8 LU`；SFX-only 版 = 同时间线、`<audio id="bgm" data-volume="0">`（或直接只带 sfx 混音），另存一份 `review/sfx-only-listen.wav` 供试听。

## 4. 自检

```bash
ffmpeg -nostats -i renders/<slug>-v2.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12
python3 ~/.claude/skills/vibe-baopu/scripts/analyze_beatcut.py renders/<slug>-v2.mp4 --dip <dip秒> --drop <drop秒> --qa
```

- `I` 必须在 −14.5 ~ −12.5 LUFS（目标 −13.5），`TP` ≤ −1.5 dBTP，`LRA` 4–9.5 LU（目标 5–8）；TP 过冲就降 BGM 的 `data-volume` 或 master 的 truepeak ceiling，别靠砍 SFX。
- `cut has strong onset` ≥ 80%：对着 `sync.cuts[]` 里没命中的时间回 EDL 补音效。
- `drop low impacts` ≥ 1.5 次/s、drop 比 groove 高 ≥ 0 dB（做到 +1 dB 左右更稳）、dip 比 groove 低 ≤ −4 dB（做到 −7 dB 左右更稳）。
- 听觉验收：戴耳机听一遍 drop 段——每拍能听到「咚」，每半拍能看到画面/光点闪但不吵；听一遍 dip 段——比前面明显安静，甚至有一瞬只剩画面。
- 清单验收：
  - [ ] EDL 里没有 `pop` / `pop-high` / `pop-low`
  - [ ] 每个自写配方出现 ≤ 2 次；没有单个名字占显式 cue > 8%（节奏层除外）
  - [ ] 逐卡核对：`card = floor(beat / 卡拍数) + 1 → 该卡的 sfx`，与成片 20 卡图一致
  - [ ] `sound/SFX.md` 写了：kit 名、配方清单、逐卡 cue、禁用列表、重复统计、电平参数、QA 数值
  - [ ] `review/sfx-only-listen.wav` 与成片已同步更新

## 5. 自己写新配方时

- 采样率固定 48 kHz；单声道合成，混音时再按 `pan`（等功率，±0.707）进 stereo。
- 峰值处 `t=0` 或很靠近 0（除 riser 这类蓄力音：峰值在末尾）；这样 `ONSET` 好记、对齐不飘。
- 任何效果首尾 1–12 ms 淡入淡出，避免爆音；衰减用指数（`exp(−t·k)`）不要线性截断。
- 全部随机用 `np.random.default_rng(seed)` 固定种子，同一份 EDL 每次渲染逐样本一致。
- 低频重击（impact/boom）的基频下潜到 36–45 Hz，但时长 ≤ 0.6 s 的不做超长低频，避免手机小喇叭听不见还拖累 TP。
- 配方「像画面里的那个东西」比「听起来酷」重要：纸是带通噪声的开合，章是低频下潜 + 短纸响，玻璃是非谐波泛音，骰子是带低通 body 的多次点击，快门是两次带通 click……
- 一个物体如果要出现多次，给配方加参数（`seed` / `f` / `dur`），每次用不同参数调用，而不是重复贴同一段。
