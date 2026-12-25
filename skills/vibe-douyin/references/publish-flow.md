# 抖音发布实跑记录模板（每期照着填）

这里只留**流程与 DOM 选择器**，具体标题、作品 id、话题、账号都写在当期的 `publish/抖音发布包.md` 里。

> **竖屏快剪 v2（默认）**：视频 `v2/renders/<slug>-v2.mp4`（1080×1920，全混版直接发）；封面传竖封面 3:4 框（用 9:16 图 `cover_9x16.jpg`）；只设竖封面时发布页可能提示「横封面缺失」（不阻塞；想补就再设 4:3 横封面）；**标题 ≤ 12 字一句；正文 1 句 ≤ 30 字；话题 3–5 个（垂类固定 1–2 + 实体词 1–2 + 相关热词 0–1，无关热词最多 1 个）；不发作者评论、不置顶、不写二楼**；封面/文案/回评口径见 `references/vertical-short.md` 与 `comment-growth.md`。下表步骤与选择器不变。
每次发布完，把下面这份表填一份存到 `videos/<slug>/publish/发布记录.md`（不要改本 skill）。

## 本次发布（填写）

| 项 | 值 |
|---|---|
| 作品 id | `<work_id>`（manage 页 `fetch` `janus/douyin/creator/pc/work_list?...` → `aweme_list[0].aweme_id`，见步骤 10） |
| 详情页 | `https://creator.douyin.com/creator-micro/work-management/work-detail/<work_id>?enter_from=content` |
| 发布时间 | `<YYYY-MM-DD HH:MM>`（作品卡片上显示的时间） |
| 时长 | `<mm:ss>`（作品卡片左上角） |
| 账号 | 当期登录的账号昵称 |
| 视频文件 | `videos/<slug>/renders/<slug>_<date>.mp4`（全混版）或 `…_sfx-only.mp4` |
| 音乐标签 | 有 / 无（网页版「添加音乐→使用」是否生效） |

## 真实操作顺序（通用）

1. Chrome 里用 `browse`（中继 + browse 扩展）开 `https://creator.douyin.com/creator-micro/content/upload`，标签组 `douyin-publish`。
2. 视频 > 50 MB → `browse.upload` 报 `at most 50 MB per call`。改为：本机起 `serve_cors.py`（8766 端口）→ 页面内
   `fetch("http://127.0.0.1:8766/<file>.mp4")` 拿 Blob → `new File` → 塞进 `input[type=file]` → dispatch change。
   几百 MB 约 0.5 s 取完，上传 40–60 s，出现「极速上传成功」。
3. 标题：`browse fill` 到 `input[placeholder*="作品标题"]`，≤ 30 字（页面有 30/30 计数），**线上写 ≤ 12 字一句**（如「黄金为什么是金色的？」）。
4. 正文：`browse fill` 到 `[contenteditable=true]`，**只写 1 句 ≤ 30 字**（不换行、不分段、不写 CTA/口径）；例：「相对论让金吃掉蓝紫光，剩下金色。」
5. 话题：结尾 `type(" #话题名")` 等下拉 → 点 `[class*=tag-dVUDkJ]` 第一行（坐标 `r.x+w/2, r.y+h/2`）；逐个来，
   每加一个核对 `[data-mention]`。**3–5 个 = 垂类固定词 1–2 + 当期实体词 1–2 + 真相关热词 0–1；无关热词最多 1 个，没有就不点**；点错行就 `Meta+Z` 撤销，等 2 s 重新 snapshot 再点。
6. 封面：点 `div[class*="coverControl"]` 第 0 个框「竖封面3:4」→ 弹层 `.dy-creator-content-modal-content`（标题「设置竖封面」）→
   先把封面 `cp` 到 `/private/tmp/...`，`browse upload <tab> /private/tmp/...jpg --selector '.dy-creator-content-modal-content .semi-upload-hidden-input >> nth=1'` →
   等 3–4 s 读回弹层预览 `<img>` 的 `naturalWidth/Height` 核对 → 点弹层「完成」。想同时设横封面就点第 1 个框「横封面4:3」按同样方式传 4:3 图；
   只设竖封面时发布页右侧会提示「横封面缺失」，不阻塞发布（列表/合集缩略图正常）。
7. 自主声明：点「请选择自主声明」→ 选对应项（个人解读/评论选「内容为个人观点或见解」；纯 AI 生成选「内容由AI生成」）→ 确定。
8. 发布设置：不同时发布到其他平台 · 公开 · 允许保存 · 立即发布 · 不选位置/章节/热点 · 合集有现成的才选。
9. 点「发布」→ 可能弹账号安全验证（短信/刷脸/扫码三选一）→ 选最方便的交给用户本人 → 验证后页面自动跳
   `content/manage?enter_from=publish`。作品列表第一条就是新视频（作品数 +1）。
10. 拿作品 id：列表页可能还没刷出新作品，先 `location.reload()` 等 ~6 s（作品数 +1，第一条是新视频；「审核中」是暂时的）。
   点卡片「评论」数**不一定**会开新标签；可靠做法是在 manage 页里：
   `fetch('https://creator.douyin.com/janus/douyin/creator/pc/work_list?status=0&count=12&max_cursor=0&scene=star_atlas&device_platform=android&aid=1128',{credentials:'include'})`
   → `aweme_list[0].aweme_id`（最新一条；用 `create_time` 核对发布时间，`status.in_reviewing` 看审核）。拿到后直接把 admin tab 跳到
   `https://creator.douyin.com/creator-micro/work-management/work-detail/<work_id>?enter_from=content`，点「评论管理」读评论数。
11. **不发作者评论、不置顶、不写二楼**（2026-12-24 起）。评论区只用于回复读者（`reply_comment.py` / `comments_state.js`）。

## 当天的数（模板）

- 发布后 N 分钟：播放 `<n>`、点赞 `<n>`、评论 `<n>`、分享 `<n>`、收藏 `<n>`、完播率 `<n%>`、2 秒跳出率 `<n%>`。
- 作品状态：`正常` / `审核中` / `仅自己可见` 等（详情页标题下方）。
- 评论区：作者评论 **不写**；读者评论 `<n>` 条（按需回复）。

## 与预期的差异（模板）

- 音乐标签：有 / 无；原因（网页版「添加音乐→使用」是否生效、App 是否选了曲）。
- 验证：未触发 / 短信 / 刷脸 / 扫码。

## 改已发布作品的标题 / 封面（编辑作品，不重发视频）

适用：只换短标题或少字封面、视频本身不动。每件作品最多修改 5 次，别反复提交。

1. `browse navigate 'https://creator.douyin.com/creator-micro/content/manage'` → 等作品卡片 `article.creator-work-card-iYKGor` 出现。
2. 找到目标卡片：`page.locator('article.creator-work-card-iYKGor:has-text("<标题里的词>")').first()` → `hover()` → 等 0.6 s → 点卡片里 `编辑作品`。
   跳转到 `content/post/video?mid=<work_id>&enter_from=edit_item`。
3. 改标题：`input[placeholder*="作品标题"]` 点击 → `Meta+a` → `fill("<≤12 字短标题>")` → 读 `inputValue()` 和计数器（`n/30`）。
4. 改封面（先横后竖）：
   - 把 `设置封面` 滚到视口中间；`div[class*="coverControl"]` 两个框，第 0 个是横封面 4:3、第 1 个是竖封面 3:4；用中心坐标 `page.mouse.click(x, y)`。
   - 弹层标题是「设置横封面」/「设置竖封面」。`browse.upload` 的文件根目录受限：先把图片 `cp` 到 `/tmp/dy_covers/`。
   - 传文件：`page.locator('div[class*="selectArea"] input[type=file]').first().setInputFiles('<绝对路径>')`（弹层里可见的「上传封面」按钮不会触发 Playwright filechooser；hidden input 可用）。等 3–4 s，截图确认预览已是新封面。
   - 点弹层右下 `完成`（`page.getByText('完成', { exact: true }).last().click()`）→ 等 `div[class*="wrap-M2gxoq"]` 消失 → 再点另一个比例重复。
5. 点底部 `提交修改` → 等跳回 `content/manage` 且页面出现「提交修改成功」。
6. 验收：`page.reload()` 后卡片标题应为新标题（列表有缓存，不 reload 会看到旧字）；再刷新 `www.douyin.com/video/<work_id>` 看公开页标题；封面以重新打开「编辑作品」时两个缩略图为准。
7. 把新标题/新封面路径/旧值补进 `publish/发布记录.md`（保留旧值一行，方便回滚）。
