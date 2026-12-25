# 《GPT-Ada：被锁起来的最强模型》出处

2026-12-23 从原始页面逐字核对。主要来源：

- OpenAI，*Introducing OpenAI Voyager*（2026-12-21）：https://openai.com/index/voyager/
- GPT-Ada 系统卡 / Preparedness 评测：https://deploymentsafety.openai.com/gpt-ada （片中安全等级取自上述公告正文，与系统卡一致）

片尾字幕：`来源：OpenAI Voyager 公告（2026-12-21）· GPT-Ada 系统卡 · SemiAnalysis GDPx`；`画面为程序化示意，数据以官方发布为准`。片中全部画面为 canvas 2D 代码绘制，没有人像照片、界面截图或真实视频素材。

## 发布与开放范围

- 原文："We're introducing OpenAI Voyager, a new program …" / "We named GPT-Ada …" / "Customers will be able to use it in Codex, through the OpenAI API, and through partner platforms."
- 首批合作方（公告页面列出）：AMD、Shopify、Higgsfield、Epic Games、Diode Computers。
- 开放范围：仅限受邀的 select companies and research organizations，属于邀请制 preview，不是公开上线。
- 片中用法：s01（OPENAI VOYAGER · INVITE ONLY / PREPAREDNESS: CRITICAL）；s03「12 月 21 日，OpenAI 推出 Voyager。」「打头阵的，就是 GPT-Ada。」「首个模型 · GPT-Ada」；s08「所以，它只开放给少数机构。」
- 标注：已核实

## 芯片设计（s04）

- 原文："we gave GPT-Ada a written specification and asked it to design a significantly more complex, high-performance 64-bit RISC-V CPU core from scratch. The goal was to outperform an out-of-order RISC-V reference core while staying within a fixed limit on chip area. The core had to correctly execute the standard RISC-V RV64GC instruction set … We left the microarchitecture up to the model …"
- 原文："At maximum reasoning effort, 90% of designs from our model met all three criteria, outperforming the reference core on every held-out workload."
- 原文："In simulation, the RISC‑V core designed by GPT-Ada boots Linux and passes a memory test."
- 原文："Our model's passing designs achieved an average estimated throughput of 5.0× that of the reference core. By comparison, GPT-6.3 Astra's passing designs averaged 2.1×, while GPT-6.2 Astra's averaged 1.6×."
- 原文："GPT-Ada scores 37.1 in persistent mode, more than twice Claude Fable 5.2's score of 15.6."（GDPx chip design portion，由 SemiAnalysis 开发；GPT-Ada 与 GPT-6.3 Astra 用 Persistent mode，Claude Fable 5.2 与 GPT-6.2 Astra 用 Max reasoning）
- 片中用法：规格卡 `RV64GC · 64-bit · out-of-order / area: fixed limit / target: beat the reference core / microarchitecture: up to model / output: RTL + verification`；「只给一份规格书，它从零设计一颗 CPU。」「64 位、乱序执行，还要能跑通 Linux。」「通过的设计，平均吞吐是参考核的 5 倍。」「芯片基准 37.1 分，对手只有 15.6。」
- 标注：已核实
- 备注：「RTL + verification」是对 `designs` 需通过所给验证套件并提交可综合 RTL 的概括；5.0× 是**通过设计的平均估计吞吐**（指令数 × 估计最高主频），不是实测芯片跑分；片中字幕明确写了「平均估计吞吐」「vs 参考核 1.0× · 对照 GPT-6.3 Astra 2.1×」。

## 软件工程：jillclimb JavaScript 引擎（s05）

- 原文："In two days, a fleet of ~70 GPT-Ada agents at a time collaborated over 3,000 cumulative agent-hours to build jillclimb …"
- 原文："Our engineer used only 2,130 words across 88 messages to get the engine to a >98% conformance pass rate, contributing to a total of 4,157 words across 178 messages for all the outputs described here."
- 原文："In total, agents wrote over 375,000 non-empty lines of code and tests, about 90 lines of thoroughly tested code per word of the input prompts."
- 原文："…written from scratch in safe Rust, without a standard library or external dependencies …"（已开源 github.com/openai/jillclimb）
- 片中用法：s05「再去看软件。这次，让一群智能体上。」「两天，70 个智能体，写下 37.5 万行代码。」「JavaScript 引擎，测试通过率 98%。」「工程师全程只写了 2130 个词。」左栏 `2 天 / 375,000 行 / 98% / 2,130 词`；s12「2,130 词 → 375,000 行」。
- 标注：已核实
- 备注：公告口径为 "code **and tests**"（非空行），片中「37.5 万行代码」沿用口语简称；B站/小红书文案中补注「含测试代码」；「测试通过率」对应 >98% conformance pass rate（一致性测试通过率）。

## 机器人（s06）

- 原文："we asked GPT-Ada to operate a robot to open a 3D printer, remove a freshly printed vase, and close the door."（BEHAVIOR-1K 实验）
- 原文："In one passage, the robot went from missing 12 of 59 notes to playing all 59 correctly in less than 20 minutes."
- 片中用法：s06「机械手打开打印机，稳稳取出一只花瓶。」「弹错 12 个音之后，20 分钟内，弹对 59 个音。」`3D PRINTER · PICK & PLACE`、`PIANO · 59 / 59`。
- 标注：已核实

## 游戏与 3D 世界（s07）

- 原文："a candidate model for Voyager built a 3D scene of a rally car on a wet forest road using Blender. … it wrote a physics simulation that checks the road beneath each tire 480 times a second."
- 原文："a small team at OpenAI, working alongside the CRITTERZ team … used GPT-Ada to turn CRITTERZ Island into a playable game in Unreal Engine."
- 片中用法：s07 画面（雨夜公路、拉力车、B 样演示）与「还有一句提示词，生成一整座 3D 游戏世界。」提示词卡 `雨夜森林公路，拉力赛车，可玩 3D 世界` 是本片为概括公告内容写的**演示用提示词**，非公告逐字原文。
- 标注：已核实（画面与提示词为示意）

## 安全等级（s08）

- 原文："Like GPT-6.3 Astra, GPT-Ada meets the Critical threshold for cybersecurity and the High thresholds for biological and chemical capabilities and AI self-improvement under our Preparedness Framework."
- 片中用法：s08「但它的系统卡上，写着 Critical。」「网络安全，最高风险等级。」「生物化学、AI 自我提升，也都是 High。」风险条：网络安全 CRITICAL / 生物化学 HIGH / AI 自我提升 HIGH。
- 标注：已核实
- 备注：公告原文是 biological **and chemical** 两个方向各自达到 High；片中合写为「生物化学」为口语压缩，配文补全为「生物与化学」。等级是 Preparedness Framework 下的能力阈值评级，不等于已发生事故或已被武器化。

## 命名：Ada Lovelace（s11）

- 原文："We named GPT-Ada after Ada Lovelace, the 19th-century mathematician who imagined that a machine designed to do arithmetic could one day compose music."
- 片中用法：s11 标题 `Ada Lovelace`，生卒 `1815 – 1852`，`MATHEMATICIAN · LONDON`，英文引文 “a machine designed to do arithmetic could one day compose music.” 出处 `— OpenAI, on the name`；「它的名字，来自一位数学家。」「一台只会算数的机器，有一天，也能作曲。」画面标 `ANALYTICAL ENGINE · 1843`。
- 标注：已核实（引文为公告原句改写为小写嵌入引号；头像为代码绘制的剪影，非历史肖像）；1843 年她翻译并注释 Menabrea 的 Analytical Engine 论文，注释中提出机器可处理符号、乃至作曲的设想。

## 开放意图与引文（s09 / s14 / 金句）

- 原文："We'll use what we learn across these partnerships to advance the models we make available to everyone as quickly and safely as we can."
- 原文："We also plan to bring many of these capabilities to our broadly available models." / "What we learn together will inform how we think about expanding access to these capabilities in the future."
- 片中用法：s09 英文引文 + 中文翻译（屏幕同时给出原文与出处）；s14「不是不给你用。是还没到，能放心给你的时候。」「今天，它只属于少数人；明天，它就在你的模型里。」「下一次，你打开对话框，也许它就在里面。」s10 `BROADLY AVAILABLE MODELS · 所有人的模型`，手机画面「正在来到你身边」。
- 标注：已核实（引文、计划）；金句与「正在来到你身边」是本片基于公告"先经伙伴验证、再尽快安全带给所有人"的**释义与展望**，不是 OpenAI 的发布时间承诺。
- 备注：公告没有给出 GPT-Ada 进入大众版模型的时间表；片中所有「会走进」「明天」均以「计划」「未来」语气呈现，未给日期。

## 不能说的话

- 「GPT-Ada 已向公众开放 / 已上线 ChatGPT」——不对：目前仅限受邀请企业与合作方，通过 Codex、API 和合作方平台提供。
- 「两天写了 37.5 万行纯产品代码」——公告口径是「非空的代码与测试行」，含测试；且由约 70 个智能体完成，不是单模型一次输出。
- 「单颗芯片实测吞吐 5 倍 / 跑分 37.1 是综合能力分」——5.0× 为通过设计的平均**估计**吞吐；37.1 是 GDPx 芯片设计部分 persistent 模式得分，对手 15.6。
- 「20 分钟造出引擎」——20 分钟是机器人学弹钢琴的一段；引擎是「两天」。
- 「被锁起来 = 永久封存 / 阴谋」——公告明确说目的是经由合作评估风险、再把能力尽快安全地带给所有人；片中 s09 已给出原文。
- 「已发生网络安全灾难」——Critical 是 Preparedness 阈值评级，不是事故记录。
- 「Ada Lovelace 写出了第一段代码 / 第一个程序员」——本片未用此流行说法，只说她是 19 世纪数学家、想象机器能作曲。
