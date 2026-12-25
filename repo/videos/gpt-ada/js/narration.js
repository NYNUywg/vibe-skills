/* Narration for GPT-Ada (Vibe知识大赏 format). On-screen text is the narration.
   [..] = accent keyword; every t/at sits on the campaign BGM grid (B0=0.092, beat=1.0628, bar=4.2514). */
window.NARRATION = [
  // ---- Hook, bars 0-3 (0.09 - 17.10) ----
  { t: 0.09, out: 4.04, in: 0.35, lines: [{ text: "OpenAI 最强的模型，" }, { at: 2.22, text: "被 [锁] 了起来。" }] },
  { t: 4.34, out: 8.29, lines: [{ text: "不是不给你用。" }, { at: 6.47, text: "是 [不敢] 随便给。" }] },
  { t: 8.59, out: 12.54, lines: [{ text: "它叫 [GPT-Ada]。" }] },
  { t: 12.85, out: 16.75, lines: [{ text: "芯片、引擎、机器人，" }, { at: 14.97, text: "它全都能干。" }] },

  // ---- Main A: anchor + chip + agents + robots + game (bars 5-17) ----
  { t: 21.35, out: 25.3, lines: [{ text: "12 月 21 日，" }, { at: 23.47, text: "OpenAI 推出 [Voyager]。" }] },
  { t: 25.6, out: 29.55, lines: [{ text: "打头阵的，就是 [GPT-Ada]。" }] },
  { t: 29.85, out: 33.8, lines: [{ text: "只给一份 [规格书]，" }, { at: 31.98, text: "它从零设计一颗 CPU。" }] },
  { t: 34.1, out: 38.05, lines: [{ text: "64 位、乱序执行，" }, { at: 36.23, text: "还要能跑通 [Linux]。" }] },
  { t: 38.35, out: 42.3, lines: [{ text: "通过的设计，" }, { at: 40.48, text: "平均吞吐是参考核的 [5 倍]。" }] },
  { t: 42.61, out: 46.61, lines: [{ text: "芯片基准 [37.1] 分，" }, { at: 44.73, text: "对手只有 15.6。" }] },

  { t: 46.86, out: 50.86, lines: [{ text: "再去看软件。" }, { at: 48.98, text: "这次，让 [一群智能体] 上。" }] },
  { t: 51.11, out: 55.1, lines: [{ text: "两天，70 个智能体，" }, { at: 53.23, text: "写下 37.5 万行代码。" }] },
  { t: 55.36, out: 59.35, lines: [{ text: "JavaScript 引擎，" }, { at: 57.49, text: "测试通过率 [98%]。" }] },
  { t: 59.61, out: 63.6, lines: [{ text: "工程师全程只写了 [2130 个词]。" }] },

  { t: 63.86, out: 67.9, lines: [{ text: "机械手打开打印机，" }, { at: 65.99, text: "稳稳取出一只 [花瓶]。" }] },
  { t: 68.11, out: 72.15, lines: [{ text: "弹错 12 个音之后，" }, { at: 70.24, text: "20 分钟内，弹对 [59 个音]。" }] },
  { t: 72.37, out: 76.41, lines: [{ text: "还有一句提示词，" }, { at: 74.49, text: "生成一整座 [3D 游戏世界]。" }] },

  // ---- Dip, bars 18-21 (76.62 - 93.62): the system card ----
  { t: 76.62, out: 80.66, in: 0.35, lines: [{ text: "但它的系统卡上，" }, { at: 78.74, text: "写着 [Critical]。" }] },
  { t: 80.87, out: 84.92, lines: [{ text: "网络安全，最高风险等级。" }] },
  { t: 85.12, out: 89.1, lines: [{ text: "生物化学、AI 自我提升，" }, { at: 87.24, text: "也都是 [High]。" }] },
  { t: 89.37, out: 93.35, lines: [{ text: "所以，它只开放给少数机构。" }] },

  // ---- Twist at bar 22 (93.62 lift) ----
  { t: 93.62, out: 97.65, in: 0.35, lines: [{ text: "可它被锁起来，" }, { at: 95.75, text: "不是为了 [永远藏起来]。" }] },
  { t: 97.87, out: 101.92, lines: [{ text: "OpenAI 说得很直白：" }, { at: 100, text: "这些合作，是为了 [所有人]。" }] },
  { t: 102.12, out: 106.1, lines: [{ text: "用合作学到的东西，" }, { at: 104.25, text: "更快更安全地推向 [所有人]。" }] },

  // ---- Main B: develop + recap + 金句 (bars 25-36) ----
  { t: 106.38, out: 110.31, lines: [{ text: "从一颗芯片，到一座游戏世界，" }, { at: 108.5, text: "这些都只是 [开始]。" }] },
  { t: 110.63, out: 114.56, lines: [{ text: "很多今天还稀有的能力，" }, { at: 112.75, text: "会慢慢走进 [大家的模型]。" }] },
  { t: 114.88, out: 118.76, lines: [{ text: "它的名字，来自一位 [数学家]。" }] },
  { t: 119.13, out: 123.1, lines: [{ text: "一台只会算数的机器，" }, { at: 121.26, text: "有一天，也能 [作曲]。" }] },

  { t: 123.38, out: 127.3, lines: [{ text: "人没有退场。" }, { at: 125.51, text: "只是从写代码，变成了 [指方向]。" }] },
  { t: 127.63, out: 131.55, lines: [{ text: "人负责 [提对问题]，" }, { at: 129.76, text: "AI 负责把它做出来。" }] },
  { t: 131.88, out: 135.8, lines: [{ text: "所以，真正该问的，" }, { at: 134.01, text: "不是它会不会 [取代我们]。" }] },
  { t: 136.14, out: 140.06, lines: [{ text: "而是：当 AI 什么都能做，" }, { at: 138.26, text: "你想去 [做什么]？" }] },

  { t: 140.39, out: 144.31, lines: [{ text: "所以，回到开头的问题：" }, { at: 142.51, text: "最强模型，为什么被 [锁起来]？" }] },
  { t: 144.64, out: 148.56, lines: [{ text: "不是不给你用。" }, { at: 146.76, text: "是还没到，能 [放心给你] 的时候。" }] },
  // 金句 on bar 35 = 148.89
  { t: 148.89, out: 152.86, lines: [{ text: "今天，它只属于 [少数人]；" }, { at: 151.02, text: "明天，它就在 [你的模型] 里。" }] },
  { t: 153.14, out: 157.06, lines: [{ text: "下一次，你打开对话框，" }, { at: 155.27, text: "也许它就在 [里面]。" }] },
  // End card from bar 37 = 157.39 lives in the scene.
];
