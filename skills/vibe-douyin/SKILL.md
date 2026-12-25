---
name: vibe-douyin
description: >
  Publish a finished episode from the user's computer to Douyin (抖音) through the real Chrome
  browser and the Douyin Creator Centre (creator.douyin.com) — upload the video, fill title,
  body, hashtags, cover, declaration, visibility, publish, then reply to comments and watch the
  data. Use whenever the user says 发抖音 / 发布到抖音 / 上传抖音 / 帮我发这条 / 抖音发布,
  or asks to reply to comments (回评论 / 看评论 / 评论区), check the work's data, or repeat
  the Douyin publishing flow for the next episode. Default style is vertical 9:16, 30–60 s
  fast-cut, short title, few-word cover (see `references/vertical-short.md`). Works with the
  `browse` browser relay + the user's logged-in Chrome; every step that needs the user's phone
  (QR / SMS / 2FA) is handed off, not guessed.
  Hard rules (2026-12-24): title ≤ 12 chars; body = ONE short sentence (≤ 30 chars, no paragraph,
  no CTA/口径 essay); NO author self-comment, NO pinned comment, NO second-floor source reply
  (don't obsess over pinning); topics = 3–5, built from 1–2 vertical tags (e.g. #冷知识 #科普)
  + 1–2 episode-entity tags + 0–1 truly relevant hot tags; at most ONE unrelated hot tag
  (none is fine) — all picked from the dropdown, never typed raw (2026-12-24).
---

# Vibe 抖音发布（浏览器实操）

把 `publish/抖音发布包.md` 里的文案真正填进抖音创作者中心、发出去、回评、看数据。全部通过用户的真实 Chrome
（`browse` 中继）操作；登录态、扫码、短信验证码由用户本人完成。

## 前置检查（每次开工）

```bash
# 1) 浏览器中继活着，且 Chrome 已登录抖音创作者中心
browse status | grep -E "Relay|Extension|Browser"
browse tabs list          # 找到/新建一个 douyin-publish 组的标签页

# 2) 素材齐全
ls v2/renders/<slug>-v2.mp4
ls publish/covers/cover_{9x16,3x4}.jpg   # 竖屏 9:16 主封面 + 3:4 网格封面
cat  videos/<slug>/publish/publish-kit.md        # ≤12字标题 / 1句正文 / 热词话题 / 回复口径
# 新默认：1080×1920 / 30–60 s / 短标题（≤12 字，不带栏目前缀）/ 少字封面（画面 ≤ 6 字 + 钩子 ≤ 12 字）

# 3) 上传大视频要一个本机 CORS 服务（browse.upload 单次 ≤ 50 MB，350 MB 过不去）
python3 ~/.claude/skills/vibe-douyin/scripts/serve_cors.py videos/<slug>/renders 8766 &
curl -sI http://127.0.0.1:8766/<slug>_<date>.mp4 | head -3
```

- `browse status` 里 `browserConnected=false` 或没有 Chrome：让用户打开 Chrome、确认 browse 扩展在跑，再继续。
- 收尾时把 `serve_cors.py` 停掉（`pkill -f serve_cors.py`），并关闭自己开的标签页（`browse tabs close --group douyin-publish`）。

## 第 1 步：上传视频（绕开 50 MB 限制）

1. 打开 `https://creator.douyin.com/creator-micro/content/upload`（`browse navigate`，不带 tab 会开新标签并返回 `tab`）。
2. 用 `$T eval <tab>` 执行 `scripts/upload_video.js`（顶部把 `URL` / `NAME` 改成实际文件）：
   页面 `fetch` 本地 CORS 服务拿 Blob → `new File` → 塞进 `input[type=file]` → dispatch `change`。
3. 等页面跳到 `…/content/post/video?enter_from=publish_page`，轮询 body 文本直到「上传过程中/剩余时间」消失。
   350 MB 约 40–60 s；底部会出现「极速上传成功」。之后显示「预览转码中，请稍后」也可以继续填表。

> 如果上传页弹出「你还有上次未发布的视频，是否继续编辑？ / 继续编辑 / 放弃」：这条是上次没发完的草稿，
> 继续编辑会带出旧的标题/正文但**不带视频**；重传就点「放弃」。点错就回上传页重来。

## 第 2 步：填表（顺序固定，每一步后用 `state.js` 核对）

1. **标题**：`browse fill` 到 `input[placeholder*="作品标题"]`。字数 ≤ 30，但**线上就写 ≤ 12 字**（当前实测：标题越长越没流量）。竖屏快剪默认一句能独立成立的短问句/短断言（例：`黄金为什么是金色的？`），不带「栏目名｜」前缀、不写「最强/第一」等绝对词、不堆关键词；具体见当期发布包和 `references/vertical-short.md`。
2. **正文**：`browse fill` 到 `[contenteditable=true]`。**只写 1 句短话（≤ 30 字，最多一行），不写第二段、不写长口径、不写 CTA、不写来源小字**（来源在片尾画面里）。例：`相对论让金吃掉蓝紫光，剩下金色。` 不加换行；多行只用于例外情况（用户明确要长文时），用 `\n` 一次 fill。
3. **话题（必须是下拉选择器点选的正式话题；按固定配比，不凑无关热词）**：
   - 选词：3–5 个 = 垂类固定词 1–2 个（`#冷知识` `#科普` 等）+ 当期内容实体词 1–2 个（人物/物品/事件/地点）+ 最近 1–3 天真相关的热词 0–1 个；**无关热词最多 1 个，没有就不点**（来源：`~/vibe-topics/<date>.md` 或下拉热度）。词太冷/没进下拉就换一个相关词，别硬凑长尾问句。
   - 先把光标放到正文末尾（`contenteditable` 聚焦 + 折叠 selection 到末尾）。
   - `browse type` 输入 `" #<当期话题>"`（话题清单在当期 `publish/抖音发布包.md`）；用 `eval` 等 `.mention-suggest-item-container-TVOZMl` 出现且含目标文本；
   - 用 `browse click` 点 **第一条候选** 的坐标：`row = container.querySelector('[class*=tag-dVUDkJ]')`，取 `r.x + r.width/2, r.y + r.height/2`。
   - 核对 `[data-mention]` 已出现对应话题，再重复下一个。**不要用 `browse.snapshot` 拿 "使用" 按钮或面板坐标**——面板在 iframe/portal，snap 的 ref 可能指向别的元素导致点错。
   - 候选面板第一行就是你刚输入的词的前缀匹配；如果候选里没有目标词条（首行可能只是前缀相近的别的话题），等 1–2 s 重新 snapshot，或改用 `browse.hover` 再点它自己的按钮，别将就点首行。
   - 话题最多 5 个；页面「官方活动」里推荐的专题活动话题**不要**顺手点——活动可能已结束、蹭错更伤。
4. **封面**：
   - 点「选择封面」（横封面那个 `coverControl` 框；用 `browse click` 到含「选择封面」文本的元素，或取它 `.coverControl` 父框的中心坐标）。
   - 弹层 `.dy-creator-content-modal-content` 出现后，`browse upload` 到选择器
     `.dy-creator-content-modal-content .semi-upload .semi-upload-hidden-input >> nth=1`
     （nth=1 是「点击上传文件或拖拽文件到这里」那个，nth=0 是 AI 参考图，别用）。
   - 竖屏快剪（v2）：传竖封面 `publish/covers/cover_9x16.jpg`（全屏）和 `publish/covers/cover_3x4.jpg`（主页网格）；弹层里按页面提示选「设置竖封面 / 完成」。旧横屏流程：传 `cover_16x9.jpg` →「设置竖封面」→ 再传 `cover_3x4.jpg` →「完成」。
   - 弹层关闭后页面显示「横封面4:3 | 竖封面3:4 | 封面效果检测通过」；偶尔会留一个「完成」按钮在页面底部，点掉即可。
   - 如果走 `browse.upload` 传封面被拒（>50 MB 不可能，图片都小），检查选择器是否匹配了 2 个元素，用 `>> nth=1`。
5. **自主声明**：点「请选择自主声明」→ 弹窗「对作品内容添加声明」→ 选 **「内容为个人观点或见解」**（视频含个人解读与评论时用这个；若是纯 AI 生成内容改选「内容由AI生成」）→ 点「确定」。核对下拉显示已选文字。
6. **合集**：没有现成合集时下拉只有「不选择合集」；先在手机/创作中心建一个固定合集（如系列名），下次就能选。**不要**为了选合集去点「请选择合集」后瞎点。
7. **发布设置**（默认值通常已对，核对即可）：
   - 同时发布：**不同时发布**（不勾「同时发布到」其他平台）
   - 谁可以看：**公开**
   - 保存权限：**允许**
   - 发布时间：**立即发布**
   - 位置：不选；扩展信息/视频章节/关联热点：不填。

## 第 3 步：发布 + 验证（要用户本人）

- 点 **「发布」**（ref 或按坐标均可；列表里按钮的 y 可能在 1200–1600，先 `scrollIntoView` 或直接用 snapshot 的 ref 点）。
- 可能出现**账号安全验证**（有时因为换账号/异地/频繁操作）：
  - 弹窗「正在发布 → 接收短信验证码 / 刷脸验证 / 扫码验证」。
  - **不要重试或绕**。先选最方便用户的：「选择其他验证方式」→ 「扫码验证」显示二维码（`img` 在页面中间 180×180），
    或选「接收短信验证」让用户收短信，或「刷脸验证」。
  - 用 `browse.handoff` 告诉用户「用抖音 App 扫屏幕上的二维码确认登录」；用户扫完会在页面上自动跳转。
  - 用户说「扫码了」之后，用 `browse tabs list` 看当前 URL：成功会跳到
    `https://creator.douyin.com/creator-micro/content/manage?enter_from=publish`（作品管理）。
- 发布后**立刻核对**：作品列表第一条应该是新视频（时长 02:41、当前日期时间、无「私密」标记）。
- 记录作品 id：点作品卡片左侧「评论」数字会打开新标签
  `https://creator.douyin.com/creator-micro/work-management/work-detail/<work_id>?enter_from=content…`
  （`work-detail/<数字 id>`，id 每条形不同，从新开的标签页 URL 里读）。之后直接 navigate 这个 URL 即可进入作品详情。

## 第 4 步：评论区（不发作者评论、不置顶、不写二楼）

**2026-12-24 起：发布后不要自己发评论，不要置顶评论，也不要二楼来源回复。** 网页版没有置顶按钮，手机端也别纠结——把精力花在标题/正文/话题和视频本身。来源清单只留在片尾画面与 `content/RESEARCH.md`。

作品详情页有 tab：总览 | 流量分析 | 观众分析 | 评论热词 | **评论管理**。点「评论管理」只看读者评论、按需回复：

- **即时查看**：`scripts/comments_state.js` 读出所有「回复/删除/举报」按钮坐标与页面尾部文本；
  但**按钮可能是懒加载，滚动到评论区后才会进 DOM**——`eval` 前先 `document.querySelector('...').scrollIntoView()` 或
  `browse scroll`。
- **回评**：用户说「看评论/回评论」→ 打开作品详情页 → 评论管理 → `comments_state.js` 看有没有「没有更多评论」以外的条目。
  有读者评论时，按 `publish/publish-kit.md` 的回复模板逐条回复（带一个追问的口语化短句），不要复制粘贴同一句。
  每次回完一条重新读一遍状态再继续。
- 评论区里作者回复会立刻出现在评论下（缩进显示「<账号昵称> 作者 刚刚」）。

## 第 5 步：看数据

- 作品详情页「总览」：播放量 / 点赞量 / 评论量 / 分享量 / 收藏量；标题下方显示「作品状态正常」。
- 作品管理列表每张卡片有：播放、点赞、评论、分享、收藏、完播率、2秒跳出率、吸粉量（发布后 1–2 小时才有数）。
- 统计延迟：数据中心每天 12 点更新一次汇总，实时数看作品卡片。
- 一条视频的健康阈值（经验值）：完播 ≥ 8%，平均播放 ≥ 35–45 s，点赞率 ≥ 3%，评论率 ≥ 0.5%，收藏率 ≥ 1%，转发 ≥ 0.3%。

## 第 6 步：评论区巡检与互动（发布 7 天内全自动回评）

完整机制、判断线、回复规则见 `references/comment-growth.md`；脚本在 `scripts/`：

| 脚本 | 作用 |
|---|---|
| `scripts/poll_admin_comments.js` | **主源**：在创作者中心作品详情页读「评论管理」（自动点 tab、展开折叠回复）→ `{ n, top:[{author,isAuthor,text,time,replies,repliedByAuthor}] }` |
| `scripts/poll_comments.js` | 公开作品页评论区（只读补充；**必须先 `browse navigate` reload**，否则一直是旧评论） |
| `scripts/reply_comment.py` | 在「评论管理」按作者+正文匹配 → 点回复 → 输入 → 核对 → 发送 → 验「回复成功」。`--dry-run` 预演；已回复返回 `already_replied` |
| `scripts/poll_metrics.js` | 作品详情页「总览」：播放/点赞/评论/分享/收藏/完播率/2s跳出率/涨粉 |
| `scripts/works_registry.py` | 管理 `~/.local/share/vibe-douyin/works.json`（所有作品 + 7 天窗口 + 标签/路径） |
| `scripts/make_watcher.py` | 由 `works.json` 生成全作品 watcher 的 code（`~/.local/share/vibe-douyin/watcher_code.js`） |
| `scripts/poll_once.sh` | 旧的一次性只读巡检（手动排查用） |

- **一个 automation 管所有作品**：`douyin-watch-all`（code 型，不烧模型，cron `*/15 * * * *` Asia/Shanghai）
  每 15 分钟重载每个发布 7 天内作品的创作者中心页 → 跑 `poll_admin_comments.js` → 有未回读者评论才 `send.send` 唤醒会话 → 会话写回复并用 `reply_comment.py` 发送。
  新作品发布后：`works_registry.py add ...` → `make_watcher.py` → `automation.update` 更新同一个 watcher 的 `code`（新建才用 `automation.create`）。
  **作品设为私密或删除后**：不再回评、不再监控——`works_registry.py remove --slug <slug>` → `make_watcher.py` → `automation.update` 更新 watcher 的 `code` → 关掉该作品的 admin 标签页；私密作品不在 `works.json` 保留（2026-12-25 用户定）。
- **自动回复范围**：发布 7 天内**所有正常读者评论**都回（每条口语化中文 ≤ 45 字 + 一个追问，只按当期已核实口径，不贴链接，不复读同一句）；
  广告 / 辱骂 / 敏感 / 引战不自动发，只在 `publish/评论草稿.md` 记录原因并汇报。
- 回复后补一行到当期 `publish/评论草稿.md` 的「已发出的回复」表，并把新读者评论写入草稿。
- **不要发作者自评 / 置顶评论 / 二楼来源**（用户明确：没流量跟评论没关系，别纠结这些；见第 4 步）。
- 指标判断线：2s 跳出 < 40% 好 / 40–55% 正常；点赞率 ≥ 3%；评论率 ≥ 0.5%；收藏率 ≥ 1%；转发率 ≥ 0.3%；完播率竖屏 30–60s 健康线 ≥ 20–30%、长横屏 ≥ 8%。
- 数据读取注意：作品详情页默认可能停在「评论管理」tab，`poll_metrics.js` 会先点「总览」再等 1.8 s。

## 坑位速查（实跑踩过的通用坑）

| 现象 | 原因 / 处理 |
|---|---|
| `browse upload … at most 50 MB per call` | 中继只拷贝 ≤50 MB 的本地文件。走 `serve_cors.py` + `upload_video.js`（页面 fetch Blob 塞 input），或让用户手动拖文件 |
| `upload … outside the file roots` | `browse.upload` 只能读 `/private/tmp`、`/private/var/folders/.../T`；视频不要走它 |
| 页面在 `/creator-micro/home` 但「下一页内容」是旧的 | 中继导航会等 30 s 超时后继续；用 `browse eval` 读 `location.href` + 文本确认页面真的换了，再操作 |
| 点「添加音乐」→「使用」后没出现曲名 | 创作者中心网页版的「添加音乐」只改作品底部音乐标签、不影响声音；点了「使用」后页面未保留（曲名不出现）。**不要反复点**——要么接受「原声」发布（全混版已经对好 BGM），要么在手机 App 里发/编辑时选音乐 |
| 「请选择合集」只有「不选择合集」 | 账号还没有合集；先建合集，下次再选 |
| 点「选择封面」后出现的是带 AI 封面/模板的编辑器 | 这就是官方封面编辑器；「上传封面」在右侧，用 `nth=1` 的 hidden input |
| 弹层「完成」按钮在视口外点不到 | `browse.snapshot` 拿 `button "完成"` 的 ref 点击，或 `scrollIntoView` 后用坐标 |
| 点元素报 `… is on top of it at (x,y)` | 上方有 toast/guide（如「通知中心搬到这里啦」）或其它元素；用 `browse snapshot` 找到遮挡物的关闭按钮/「我知道了」先关掉，再点 |
| 填完正文后话题不是蓝色链接 | 只输入了文本没选下拉项；删掉文本重新 `type` → 等候选 → 点第一行 |
| 点「发布」弹出短信/扫码/刷脸 | 必须用户本人在手机上完成；用 `browse.handoff` 或口头告诉用户 |
| 扫码后「页面没动静」 | 等 2–3 s，`browse tabs list` 看 URL 是否已到 `content/manage?enter_from=publish`；浏览器中继被其它扩展抢 debugger 时 `eval` 会报错，重试一次即可 |
| 「CORS 请求失败」 | `serve_cors.py` 没起或被 `pkill` 了；重起并 `curl -sI` 验证 |
| 中继被别的扩展抢断（`Runtime.callFunctionOn was cut off`） | 等 1 s 重试同一个 eval；不要在循环里连续 eval |
| 评论读出来 `text` / `time` 为空、或回复时报 `no_editor_after_click` | 创作者中心用的是构建期 hash 类名（`text-*` / `time-*` / `editable-input-*`），改版会变。`poll_admin_comments.js` 与 `reply_comment.py` 已改前缀匹配（`[class^="text-"]`、`[data-placeholder^="回复"]`）；改完 `make_watcher.py` 后 `automation.update` 更新 watcher。已打开回复框时不要再点「回复」（会 toggle 关闭） |

## 每次发布的固定顺序（TL;DR）

```
1. serve_cors.py renders 8766 &
2. navigate upload 页 → upload_video.js → 等上传完/转码中
3. fill 标题（≤12 字，一句）→ fill 正文（1 句 ≤30 字）→ 逐个点选 3–5 个话题（垂类固定 1–2 + 实体词 1–2 + 相关热词 0–1，无关热词最多 1 个）→ 封面(竖屏: 9:16+3:4) → 自主声明 → 核对发布设置
4. 点「发布」→ 有验证就叫用户（扫码/短信/刷脸）→ 用户说好了就 tabs list 确认到 content/manage
5. 作品列表核对第一条 + 点评论数拿 work_id → 作品详情（不发作者评论、不置顶、不写二楼）
6. 登记作品 + 更新 watcher；之后只在用户要看/回时处理读者评论
7. 看数据：总览 + 作品卡片；把结果告诉用户，附一条/两小时复盘建议
8. pkill -f serve_cors.py；关掉自己开的标签
```

## 文件

- `scripts/serve_cors.py` — 本地 CORS 静态服务（上传大视频用）。
- `scripts/upload_video.js` — 页面内 fetch + 塞 `input[type=file]`（在已打开上传页的 tab 里 eval）。
- `scripts/state.js` — 一行读完发布页状态（标题/正文字数/话题/封面/勾选项/是否在上传）。
- `scripts/comments_state.js` — 作品详情页评论管理：按钮坐标、是否「没有更多评论」。
- `scripts/poll_comments.js` · `poll_metrics.js` · `poll_once.sh` — 只读巡检（公开页评论区 / 创作者中心指标 / 一次跑两个并写日志）。
- `references/publish-flow.md` — 发布记录模板（每期填到 `videos/<slug>/publish/发布记录.md`）：操作顺序、DOM 选择器、坑；不含任何当期内容
- `references/comment-growth.md` — 评论区巡检与互动：流量机制、判断线、全作品 7 天自动回复规则、`works_registry` + 单 watcher 模板、禁止事项。
- `references/vertical-short.md` — 新默认风格：竖屏 9:16 · 30–60s 快节奏 · 短标题 · 少字封面（v2 规范，写脚本/封面/发布文案前先读）。
- `scripts/poll_admin_comments.js` · `scripts/reply_comment.py` · `scripts/works_registry.py` · `scripts/make_watcher.py` — 主源巡检、发送回复、作品登记、生成 watcher。
- 文案与回复模板：`videos/<slug>/publish/抖音发布包.md`（由 `vibe-baodian`/`vibe-zhishi` 产出）。
