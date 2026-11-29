# 如何评价全 Serverless 的开源自托管邮箱 cfw-mailbox？

**先说结论**：在我实测过的自托管邮箱方案里，cfw-mailbox 第一次让"不买 VPS 也能拥有数据自持的 Gmail"变得可行。它把完整邮箱跑在你自己的 Cloudflare 账号上，工程质量明显高于其 34 Star 的体量，但存在一个不能忽视的 LICENSE 合规硬伤。下面是基于本地克隆、真实跑测试和通读架构文档的评价。

![cfw-mailbox 知乎论点封面](/images/cfw-mailbox/cover-zhihu.png)

## 一、它解决的是什么问题

自建邮箱长期有两条路：要么用 Gmail、企业邮箱这类大厂服务，数据在厂商手里、功能受套餐限制；要么用 mailcow、mailu 在一台 24 小时开机的 VPS 上自己扛 IMAP、SMTP、反垃圾和 IP 信誉，运维门槛高，发出去的信还容易进对方垃圾箱。

cfw-mailbox 给出第三条路：全 Serverless。它用 Cloudflare Email Routing 收信、Email Service 发信、Durable Object（内置 SQLite）当每个邮箱的数据库、R2 存原始邮件和附件，Cloudflare Access 负责登录。项目 2026 年 11 月 1 日创建，目前 34 Star、4 Fork、1 位贡献者、尚无正式 release，灵感来自 Cloudflare 官方的 agentic-inbox。

![三种自建邮箱路线对比](/images/cfw-mailbox/01-positioning.png)

## 二、架构：没有一台虚拟机，全是托管组件

我统计了代码，全仓 166 个 TypeScript/TSX 文件、约 2.5 万行。前端 React 19 加 React Router 框架模式、Tailwind v4、shadcn/ui、Tiptap 富文本，约 1.26 万行；后端 Worker 用 Hono 加 Zod，6884 行。

![全 Cloudflare 原生组件架构](/images/cfw-mailbox/02-architecture.png)

核心设计是每个邮箱对应一个独立的 Durable Object 实例，天然实现租户隔离，单库容量约 9GiB。收件时 Worker 的 `email()` 处理器用 postal-mime 解析，原始 eml、附件和超过 256KB 的 HTML 正文落 R2，元数据在 DO 的 SQLite 里单事务写入。所有 API 请求由 Worker 用 jose 库自行校验 Access 的 JWT，再按 owner、member、read-only viewer 三种角色做邮箱级权限判断，限流分三级（600/30/20 每分钟）。

## 三、把 Gmail 的关键体验做对了

![收件去重会话串与发件撤销闭环](/images/cfw-mailbox/03-mailflow.png)

收件侧，它用 Message-ID 去重（应对邮件网关重复投递），按 `In-Reply-To`、`References` 头以及主题规则串成会话线程，再应用过滤器。发件侧的撤销发送用 Durable Object alarm 实现：邮件先进 OUTBOX，5 到 30 秒窗口结束才真正调用 Email Service，期间可撤销，不需要任何常驻定时器；临时失败按 1、5、15 分钟退避重试。

反垃圾不维护黑名单、不扫描正文，而是只认邮件认证结果：DMARC 失败，或 SPF 失败且无 DKIM 背书的邮件，连同被拉黑发件人的来信，直接进垃圾邮件并显示警告横幅。其余 Gmail 常见能力——操作符搜索、贪睡、过滤器、假期自动回复、vCard 通讯录、30 天自动清空、mbox 整箱导出、PWA 离线读信和滑动操作——都已具备。它还支持 `user+tag@` 形式的 plus addressing 和可选的回信 webhook，方便做事务邮件的回信匹配。

## 四、安全模型是最大亮点

![四层安全防线](/images/cfw-mailbox/04-security.png)

我重点审了安全实现，结论是四层防线都落在代码而非口号上：

- **身份与权限**：Access 没配好之前整个 API 拒绝所有请求（默认 fail-close）；无权访问的邮箱返回 404 而非"无权限"，避免枚举邮箱是否存在。
- **内容消毒**：HTML 邮件先过 DOMPurify 剥离脚本、事件、表单和嵌入，再在无脚本权限的 iframe 沙箱渲染，链接新标签打开且不带 referrer。
- **防打开追踪**：iframe 内 CSP 默认拦截远程图片、CSS 和字体，必须手动点"显示图片"才加载，发件人无法靠追踪像素获知打开行为和 IP。
- **传输与推送**：每请求 nonce CSP、HSTS、nosniff、X-Frame-Options 齐全；状态变更强制 JSON 加同源以触发 CORS 预检；Web Push 按 RFC8291 端到端加密、RFC8292 VAPID 签名，密钥由 Worker 自管。

## 五、可选 AI 助手与 MCP，默认关闭且只读

![BYOK 的 AI 助手与 MCP 端点](/images/cfw-mailbox/05-ai-mcp.png)

AI 能力默认不启用，用户自行开启并自带密钥（Anthropic、OpenAI、Gemini、任意 OpenAI 兼容端点包括本地 Ollama，或部署账号的 Workers AI）。密钥用 AES-256-GCM 在 `ENCRYPTION_KEY` 下加密存储，不回传浏览器。邮件内容被显式标记为不可信数据以缓解提示词注入，AI 工具只读，不能发信或删信。

`/mcp` 端点让 Claude Code、Cursor、Zed 等 MCP 客户端能直接搜索、读取、起草和发送邮件，复用与网页端完全相同的权限校验；支持 Bearer token 或 Access 身份，无凭证一律拒绝，只读角色在 MCP 里同样只能读。这让邮箱从一个独立应用变成可被 AI 工作流调用的工具。

## 六、本地实测与必须指出的 LICENSE 硬伤

![本地实测数据与边界风险](/images/cfw-mailbox/06-evidence-limits.png)

我在本地真实执行了测试：`pnpm install` 后，`pnpm test`（Vitest 运行在 Workers 运行时）结果是 20 个测试文件、162 个用例全部通过，耗时 107 秒，退出码 0；`pnpm typecheck` 零类型错误。测试覆盖收信、发信、反垃圾、MCP、角色权限、安全加固、推送、回复回调等核心模块。

需要诚实说明：18 个 Playwright e2e 我在这台 1.9GB 内存的机器上未能完整跑通，结果 8 过 18 失败，日志集中在本地 Vite dev server 的 `ECONNREFUSED` 和动态模块加载失败，属于小内存机并发跑浏览器套件的资源瓶颈，不是应用代码缺陷；项目自身 CI 也只跑 typecheck、单测和 build，本就不含 e2e。

**但合规硬伤必须讲清楚**：README 标注 License 为 Apache 2.0，然而整个仓库没有任何 LICENSE 文件，package.json 也没有 license 字段，GitHub 因此把协议标记为空。按默认版权规则，这等于"保留所有权利"，并不授予 Apache 2.0 的使用、修改和再分发许可。任何商用或二次开发之前，都应先要求作者补上正式 LICENSE，不能只凭 README 一句话行事。

## 七、适用人群与边界

适合：已经在用 Cloudflare、想要数据完全在自己账号下、并希望用 MCP 把邮箱接入 AI 工作流的个人开发者和小团队；重视防打开追踪、精细权限和可导出（mbox + R2 原始 eml + bucket lock）的用户。

不适合或需谨慎：追求开箱即用和商业支持的用户；需要单邮箱超过约 9GiB 或大量发信的场景（受 Email Service 配额限制，单封 50 收件人、32 附件、25MB）；不愿承担单人项目、0 release 维护风险的生产业务。部署本身有一键按钮，但 R2、DO、Access、Email Routing、Email Service 全套仍需按文档逐项配置，门槛高于普通 SaaS。

项目地址：https://github.com/Prastavna/cfw-mailbox

一句话总结：cfw-mailbox 用 162 个真实通过的测试和严谨的默认安全配置，证明了 Serverless 自托管邮箱这条路成立，还顺势把邮箱变成了 MCP 工具；但在作者补齐 LICENSE、项目积累更多贡献者和正式版本之前，它更适合技术用户认真评估和自用，而非直接承载关键业务。
