# 抖音评论巡检与互动（vibe-douyin 的一部分）

发布只是开始。一条视频发出去后 **7 天**里，逐条回评、按数据复盘，是把流量接住的部分。
（2026-12-24 起：**不发作者自评、不置顶、不写二楼来源**；有新读者评论时按需回复即可。）
本节把这套「评论增长」写成可自动跑的流程，给出脚本、规则、opencode automation 模板和坑位。
**本文件不含任何一期节目的内容**；每期的作品登记、口径、草稿都在各自的 `publish/` 里。

## Contents
1. 机制与安全边界
2. 数据从哪读（创作者中心评论管理 = 主源）
3. 脚本与命令
4. 自动回复规则（发布 7 天内所有正常读者评论）
5. 挂定时任务：一个 watcher 管所有作品
6. 巡检报告 / 判断线
7. 回复模板（通用；每期 `publish/` 里的定制版优先）
8. 禁止事项

## 1. 机制与安全边界

系统推流看这些信号（经验排序，不是官方文档）：

| 信号 | 权重 | 你能做什么 |
|---|---|---|
| 完播率 / 平均播放时长 / 2 秒跳出率 | 最高 | 发布前做好（前 3 秒、中段爆点、片长）；发布后改不了 |
| 点赞率 | 高 | 结尾问题 + 标题/封面钩子 |
| 评论率 + 评论区互动 | 高 | 结尾问题、逐条回评（每条带追问）；不需要作者自评/置顶 |
| 分享 / 转发 | 中 | 数字/观点可截图、可站队 |
| 收藏 | 中 | 信息密度、可截图的总表 |
| 粉丝转化 | 中 | 合集、系列、主页一致 |
| 发布时间 | 低-中 | 科技/知识类 18:00–20:30（北京时间） |
| 话题 / 标题关键词 | 归类 + 搜索 | 发布页用选择器点正式话题；标题含 2–3 个搜索词 |

- 只回复**真实读者**的评论；不买评、不刷评、不用小号自评、不群发求赞。
- 回复只用**当期已核实口径**（`content/RESEARCH.md` 或 `RESEARCH.md`），不编数字、不给未公布时间表、不引战。
- 平台没有给个人创作者开放「自动回复」接口；这里的自动化 = **你电脑开着、Chrome 登录着**时，通过 `browse` 中继在你自己的创作者中心里点回复。

## 2. 数据从哪读

| 页面 | URL | 用途 |
|---|---|---|
| 创作者中心作品详情页 | `https://creator.douyin.com/creator-micro/work-management/work-detail/<work_id>?enter_from=content` | tab「总览」看指标；tab「评论管理」看评论 + **发作者回复**（主源，新评论刷新快，带 `repliedByAuthor`） |
| 公开作品页（观众视角） | `https://www.douyin.com/video/<work_id>` | 真实观众视角评论区（含作者回复）；**只能补充**：必须整页 reload 才会刷新，容易读到旧缓存 |

> 关键坑：公开页不 reload 会一直显示旧评论（作者回复也读不到）；创作者中心「评论管理」里作者回复默认折叠在「查看 N 条回复」后面，必须先点开再判断 `repliedByAuthor`。
> `work_id` 在发布后从作品列表点卡片「评论」数，新开的标签 URL 里读（`work-detail/<数字>`）。发布当天立刻登记到登记表（见 §5）。

## 3. 脚本与命令

都在 `~/.claude/skills/vibe-douyin/scripts/`：

| 脚本 | 作用 |
|---|---|
| `poll_admin_comments.js` | 在创作者中心作品详情页读「评论管理」：先点「评论管理」tab，再点开所有「查看 N 条回复」，返回 `{ n, hasMore, top:[{author,isAuthor,text,time,replies,repliedByAuthor}] }`。**巡检主源** |
| `poll_comments.js` | 公开页评论区 → JSON（含 `repliedByAuthor`）。用前必须 `browse navigate` 重新加载作品页；只做补充 |
| `poll_metrics.js` | 作品详情页「总览」五指标：plays / likes / comments / shares / favorites / completion / bounce2s / newFans |
| `reply_comment.py` | 在「评论管理」按作者 + 正文匹配评论 → 点「回复」→ 在最后一个 `.editable-input-_mF1vt` 输入 → 核对文字一致 → 点 y 最大的「发送」→ 验「回复成功」toast / 嵌套作者回复。支持 `--dry-run`；**已回复的会返回 `already_replied` 不重发**；找不到 / 改名 / 多条同名同文 → 不发送，交人工 |
| `works_registry.py` | 管理 `~/.local/share/vibe-douyin/works.json`（所有在巡检的作品）：`add / list / active / remove` |
| `make_watcher.py` | 由 `works.json` 生成全作品巡检 automation 的 `code`（写 `~/.local/share/vibe-douyin/watcher_code.js`），并打印建议 `expires` |
| `poll_once.sh` | 一次只读巡检（旧脚本，手动排查用） |

```bash
# 读创作者中心评论（--tab 用登记表里的 admin_tab）
browse eval dy-admin "$(cat ~/.claude/skills/vibe-douyin/scripts/poll_admin_comments.js)"
# 发回复（先 --dry-run 预演，再删掉 --dry-run 发送）
python3 ~/.claude/skills/vibe-douyin/scripts/reply_comment.py --tab dy-admin \
  --author "读者昵称" --text "读者评论原文" --reply "回复正文" --dry-run
python3 ~/.claude/skills/vibe-douyin/scripts/reply_comment.py --tab dy-admin \
  --author "读者昵称" --text "读者评论原文" --reply "回复正文"
# 登记 / 查看作品
python3 ~/.claude/skills/vibe-douyin/scripts/works_registry.py list
python3 ~/.claude/skills/vibe-douyin/scripts/works_registry.py active
```

## 4. 自动回复规则（发布 7 天内所有正常读者评论）

发布后 **7 天内**（`published_at ≤ now < expires_at`）的**所有正常读者顶层评论**都要回，不再只限投票/短评；仍然一块一块排除高风险评论：

| 评论 | 处理 |
|---|---|
| 正常评论（提问、质疑数字但语气正常、共鸣、投票、短评、求来源） | **自动回**：口语化中文 ≤ 45 字，**必须带一个追问**（让对话继续），每条单独写，不复读同一句；能对上当期已核实事实的只用已核实口径 |
| 广告 / 引流 / 辱骂 / 敏感 / 引战 / 提到别的品牌拉踩 | **不自动发**：只在当期 `publish/评论草稿.md` 记下来 + 原因，会话里告诉用户 |
| 作者自己的评论（若历史遗留） | 永远不回；`repliedByAuthor` 只看嵌套回复里带「作者」徽标的条目 |

硬规则：
1. **每条只回一次**：`repliedByAuthor=true` 的不回；`reply_comment.py` 对已回复返回 `already_replied`；watcher 的 `remind` 冷却 30 分钟内不重复提醒。
2. **不发链接**：回复里不贴 URL（来源留在片尾画面与 `content/RESEARCH.md`，不发二楼）。
3. **不编造**：只引用当期 `RESEARCH.md` / `content/RESEARCH.md` 里核实过的数字、日期、引文；没有时间表就说没有。
4. **频率**：watcher 每 15 分钟跑一次；一次最多提醒回复 5 条（超出的留到下一次），不刷屏。
5. **语言**：中文口语短句，50 字以内最稳；至少带一个问号。
6. 回复写完后，在对应 `publish/评论草稿.md` 的「已发出的回复」表补一行（时间 / 读者 / 评论 / 回复 / 谁发的）。
7. 回复失败（找不到评论、输入不一致、toast 没出现）→ **不要循环重试**，记下原因告诉用户处理。

## 5. 挂定时任务：一个 watcher 管所有作品

不要每条视频各挂一个 automation。用**一张登记表 + 一个 watcher**：

1. 发布后登记作品（把 `published_at` / `expires_at` 写成北京时间 ISO，如 `2026-01-01T18:00:00+08:00`；`expires_at` = 发布 + 7 天）：
   ```bash
   python3 ~/.claude/skills/vibe-douyin/scripts/works_registry.py add \
     --slug <slug> --work-id <work_id> --title "<标题>" --author "<昵称>" \
     --published-at "YYYY-MM-DDTHH:MM:00+08:00" \
     --admin-tab <admin标签id> --public-tab <公开页标签id> \
     --project <工程目录> --guide <发布包.md> --draft <评论草稿.md>
   ```
2. 生成 code：
   ```bash
   python3 ~/.claude/skills/vibe-douyin/scripts/make_watcher.py   # → ~/.local/share/vibe-douyin/watcher_code.js
   ```
   code 的行为：读内嵌的 WORKS（由 `works.json` 生成）→ 过滤 `published_at ≤ now < expires_at` → 对每个作品重新导航到它的作品详情页（`admin_tab` 不存在就新建）→ 等 ~2.8 s → 跑内嵌的 `POLL_EXPR`（`poll_admin_comments.js`）→ 找 `isAuthor=false && !repliedByAuthor` 的顶层评论 → 按 `work_id|author|text` 去重且 30 分钟冷却 → 有新评论才 `return { state, send: { prompt } }` 唤醒创建它的会话；没有新评论只更新 state 静默返回；所有作品都过期返回 `done:true` 自停。
3. 在 opencode 里创建 / 更新 automation（code 型，不烧模型）：
   ```js
   // 首次
   tools.automation.create({
     name: "douyin-watch-all",
     trigger: { type: "cron", cron: "*/15 * * * *", tz: "Asia/Shanghai" },
     action: { type: "code", code: <watcher_code.js 内容> },
     timeout: "3 minutes",
     expires: "<make_watcher.py 打印的 expires，最晚作品 expires + 1 天>"
   })
   // 以后新增作品 / 改了 poll 脚本：重新 make_watcher.py，然后 update 同一个 automation
   tools.automation.update({ id: "<douyin-watch-all 的 id>", action: { type: "code", code: <新 watcher_code.js> } })
   ```
   - 已有 `douyin-watch-all` 时**只 update 它的 code**，不要重建（保留 state / 历史）。
   - 作品新增后也要同步把 `expires` 往后延（`automation.update` 支持 `expires`，或到点前重新创建前先看 `automation.list`）。
   - 标签页：`admin_tab` 供 watcher 用；建议 `browse tabs new --id <admin-tab> --url "https://creator.douyin.com/..." --keepOpen` 预开一个，未开时 watcher 会自己新建。`--keepOpen` 防止 10 分钟空闲被 browse 关闭。
4. 收到 `send.prompt` 的会话自己按 prompt 处理：读对应作品发布包口径 → 写回复 → `reply_comment.py --dry-run` → 发送 → 补 `评论草稿.md` → 1–2 行汇报。
5. 自测：`automation.create` 一个 1 分钟后的 `at` 任务跑同一段 code，看 `automation.list()` 里的 `state.last.status`（应显示每个作品 `n/reader/unreplied/ok`）与是否 `lastOutput: Prompted ...`；测完删掉。

> 备选：方式 B（`action: { type: "prompt" }`）每 30 分钟唤醒会话自己 bash 调 `reply_comment.py`，烧模型、慢，只在不方便用 code 型时用。
> 方式 C：`launchd` 定时 `browse eval` 写日志——只能只读，不能起草回复。

## 6. 巡检报告 / 判断线

每条作品每次结果（watcher `state.last.status`）：

```json
{"slug":"<slug>","n":2,"reader":1,"unreplied":0,"ok":true}
```

- `n` 评论管理里看到的顶层评论数；`reader` 读者评论数；`unreplied` 其中还没被作者回复的。
- 指标判断线（经验值）：2s 跳出 < 40% 好 / 40–55% 正常 / > 55% 说明前 3 秒没抓住人；完播率（竖屏 30–60s 可 ≥ 20–30% 为健康，长横屏 ≥ 8%）；点赞率 ≥ 3%；评论率 ≥ 0.5%；收藏率 ≥ 1%；转发率 ≥ 0.3%。
- 1 小时内播放到几百 → 进同赛道池；卡在几十 → 检查标题绝对词、限流通知、是否被判低质。
- 24 小时复盘只改**下一条**：哪项最低补哪项（封面/钩子/时长/结尾 CTA）。

## 7. 回复模板（通用；每期 `publish/` 里的定制版优先）

| 评论类型 | 回复方向 |
|---|---|
| 投「该」/「不该」 | 接住立场 + 追问：`为什么？你觉得该先给谁用？` / `那你觉得到什么程度才算可以给所有人？` |
| 「好/帅/学到了」 | `谢谢，你觉得哪一段最有用？` |
| 「真的假的 / 吹的吧」 | 报当期已核实出处名（不贴链接）+ `哪一条你想我单独展开？` |
| 问「什么时候」 | 按公告口径：只说已公布的计划/原话，没时间表就明说 + 追问 |
| 问「为什么没有官方画面」 | 说明画面是程序化示意，片尾有标注 + 追问 |
| 问「配乐 / 数据哪来的」 | 只说当期来源名（不放链接） |
| 提到别的品牌 / 拉踩 | 不接战：`只聊这条片子说的事。` 或按高风险记录 |

## 8. 禁止事项

- 不买评、不刷评、不用小号自评、不群发求赞。
- 同一条回复不复制粘贴给所有人。
- 回复里不塞链接、不蹭已结束活动话题。
- 不删稿重发（丢冷启动）；收到「不适宜公开」先申诉。
- 广告 / 辱骂 / 敏感 / 引战不自动发，只记录并报告。
- 回复失败不循环重试，交人工。
