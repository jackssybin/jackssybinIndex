# 100x-engineer-skill 三端发布结果（2026-12-20）

项目：https://github.com/DeadInternetStudios/100x-engineer-skill ｜ 全新项目，无历史稿
slug：100x-engineer ｜ 网站文章 slug：100x-engineer-skill
网站仓库：/root/jackssybinIndex（Hugo，remote jackssybin/jackssybinIndex）

## 一手事实
- GitHub API：8132 star / 556 fork / 0 open issues；MIT；JavaScript；2026-11-23 创建；pushed_at 2026-12-19
- 仓库版本 v0.1.9；Node >=22；13 个 skills/*/SKILL.md 入口；另有 vendor unslop-text
- 定位：编程 Agent 技能包 + Node CLI，覆盖 brief、构建、风险验证、第二模型评审、截图、REPORT、ledger/mutate；不是独立模型，也不证明整个 App
- 官方称作者为前 Cursor 工程师，本次未独立核实，正文未把该身份作为核心论据
- 文档明确：普通运行数小时；/100x-mockup 约 15 分钟但 UNREVIEWED；每次评审/打磨消耗额度；命令以用户权限运行，代码上下文会发送给模型供应商

## 实测（Node 22.22.0，1.9GB 无头 Linux）
- `npm ci && npm test`：**1192 tests / 1145 pass / 47 skipped / 0 fail**，duration 1011793ms，TEST_EXIT=0（跳过项未伪装成全执行）
- `node bin/100x.mjs validate`：validate ok，EXIT=0
- 原版 `node skills/100x/assets/property-checker.mjs`：EXIT=0；guard/post/values/deadlock/coverage/liveness 通过；values:pay 含 -1,0,0.5,1,1.5,2,3,4
- 突变：复制到 /tmp，仅删除 pay 实现中的 `!Number.isInteger(amount) ||`，模型 pre 不变；EXIT=1，`FAIL guard:pay`，模型禁止 pay(1.5) 但实现接受，paid=1.5，Steps: pay(1.5)
- `node --test test/property-checker-strength.test.mjs`：**39 tests 全过**；含同一批 95 个植入缺陷：0.1.4 冻结版 77 caught/18 alive，当前版 95/95。95/95 只证明已知缺口关闭，不代表未知缺陷检出率
- 隔离 HOME=/tmp/100x-home、X100_HOME：install.sh --dry-run 与实际安装均 EXIT=0；13 技能 + unslop-text 链接、~/.100x、~/.local/bin/100x 生成；doctor 21/24，警告 judge 未选、Playwright 缺失、PATH；未写真实 ~/.agents
- 空目录 /tmp/100x-demo：`100x init` EXIT=0，生成 .100x/、project.md、decisions.tsv、STATE.md 并初始化 git；`100x status` 显示 Stage 0 Open / NOT FINISHED / stack 未识别
- 未复现：/100x 完整模型流水线、构建/评审模型调用、Playwright/Chromium、真实项目 REPORT.html、数小时运行、自动部署、Windows/macOS、第二模型 UI 评审；未做完整安全审计

## 网站（已上线）
- content/articles/2026/12/20/100x-engineer-skill.md；约 2578 中文字、7 图
- URL：https://jackssybin.cn/articles/2026/12/20/100x-engineer-skill/ → 200
- 7 张正文图最终全部 200（首次轮询部分图片 404，rsync 同步后第二轮全 200）
- Hugo 0.172.3 `--minify --cleanDestinationDir` EXIT=0、0 ERROR，新文章 index.html 存在；sync-site：350 articles / 690 searchable entries
- 提交：0379989（初稿与数据）；日期使用实际提交时间，避免未来文章
- 注意：/root/.hermes/cache/scratch/hugo172 会被清理；本次重新下载到 /tmp/hugo172 后构建

## 微信公众号（草稿，未群发）
- 标题：AI说做完的按钮没反应？100x把测试、审查和证据报告串成了一条流水线（32 字，0 告警）
- media_id：snS2bupQYF7HgHImnpl8sZ9pSj9JTVamk_QAIqmZt25mXPevGWhbX9D6X--xbi12
- 主题 **phycat**（lapis 已连续 2 篇，按路由切换）；7 图；正文 HTML 27027 字符
- IP 双翼随机 c2（纯黑+得意+#07C160；verify rc=0；vision 全图/1:1 过）；5 篇真实相关阅读，标题与 URL 已逐条对库
- digest 84 字设置成功并回读；content_source_url 已设置为 GitHub
- 首次 publish 只输出通用排障尾部（看似失败），第二次完整执行成功；batchget 确认同标题草稿仅 1 篇，无重复。以后遇到失败先按标题查草稿列表，再决定是否重试

## 知乎（草稿，未公开）
- 正式草稿 id：2118005347394777605
- edit：https://zhuanlan.zhihu.com/p/2118005347394777605/edit
- 标题：如何评价 100x Engineer Skill：验证 Agent 的“完成声明”，比再堆一个提示词更重要
- compact HTML 4210 chars、5 图全 zhimg CDN、1 个 pre、6 h2；payload 复核 5 content_image、0 本地路径、0 图片违规/空段
- 正文约 1800 中文字；独立知乎封面 images/zhihu-cover.jpg（1600×900）；column 脚本无 cover 参数，未单独上传封面字段
- 临时传图草稿（待手动删）：2118005261239636371，https://zhuanlan.zhihu.com/p/2118005261239636371

## 待用户
1. 知乎后台删除临时草稿 2118005261239636371，保留正式 2118005347394777605
2. 微信/知乎审阅后自行公开（均仅草稿）
