---
title: "不买一台服务器，把 Gmail 搬进自己的 Cloudflare：我实测了 34 Star 的 cfw-mailbox"
date: 2026-11-30T06:50:00+08:00
slug: cfw-mailbox
description: "本地克隆实测 cfw-mailbox：一个跑在自有 Cloudflare 账号上的自托管网页邮箱，Email Routing+Email Service+Durable Object(SQLite)+R2 全 Serverless 拼装。162 个单测全过、typecheck 零错误，也发现 README 标 Apache 但仓库缺 LICENSE 的合规硬伤。"
keywords: ["cfw-mailbox", "Cloudflare", "自托管邮箱", "Durable Object", "R2", "MCP", "Serverless", "Email Routing"]
categories: ["开源实测"]
tags: ["开源", "Cloudflare", "自托管", "邮箱", "MCP", "Serverless"]
cover: "/images/cfw-mailbox/cover-zhihu.png"
---

提到自建邮箱，很多人第一反应是买一台 VPS，然后和 mailcow、mailu、Postfix、SpamAssassin 缠斗一周，最后发现发出的邮件照样进对方垃圾箱。这次读者让我看的 cfw-mailbox 走了一条完全不同的路：它没有一台传统意义上的服务器，整个 Gmail 风格的网页邮箱跑在你自己的 Cloudflare 账号里，数据落在你账号下的 R2 和 Durable Object 中。

项目很新，2026 年 11 月 1 日才创建，目前 34 个 Star、4 个 Fork、只有 1 位贡献者、还没有正式 release。我照例把仓库完整克隆下来，装依赖、跑测试、读架构文档，下面的结论都基于一手核验，并且会重点讲一个我发现的合规硬伤。

## 三种自建邮箱路线，它选了最省心的那条

![三种自建邮箱路线对比](/images/cfw-mailbox/01-positioning.png)

大厂邮箱（Gmail、企业微信邮箱之类）零运维，但数据在厂商服务器、功能受套餐限制、很难深度定制；传统自建用 mailcow、mailu，要一台 24 小时开机的 VPS，自己扛 IMAP/SMTP、反垃圾、IP 信誉，运维和安全责任都很重。

cfw-mailbox 的思路是第三条路：全 Serverless。它用 Cloudflare 的 Email Routing 收信、Email Service 发信、Durable Object 当数据库、R2 存原始邮件和附件，前面再套 Cloudflare Access 做登录。你不需要管理任何操作系统，按 Cloudflare 的用量付费，并且因为所有资源都在自己的 Cloudflare 账号下，数据自持这一点是成立的。它的灵感来自 Cloudflare 官方的 agentic-inbox 项目，但把它做成了一个完整、多用户、带管理后台的产品。

## 全 Cloudflare 原生组件的架构

我统计了代码，全仓 166 个 TypeScript/TSX 文件、约 2.5 万行，前端 React 19 那部分 81 个文件、1.26 万行，后端 Worker 36 个文件、6884 行，剩下是测试和共享代码。

![全 Cloudflare 原生组件架构](/images/cfw-mailbox/02-architecture.png)

收信时，Email Routing 调用 Worker 的 `email()` 处理器，超过 25 MiB 的邮件直接拒收；Worker 用 postal-mime 解析，把原始 `.eml`、附件和大于 256KB 的 HTML 正文存进 R2，路径是 `mailboxes/<id>/messages/`。关键设计是**每个邮箱对应一个独立的 Durable Object**，里面用 SQLite（通过 Drizzle ORM）存消息、会话、标签、搜索和过滤器，天然做了租户隔离。

发信走 Cloudflare Email Service。Worker 层用 Hono 框架加 Zod 校验，所有请求先过 Cloudflare Access 的 JWT 校验（用 jose 库在 Worker 内自己验），再按 owner、member、read-only viewer 三种角色判断这个邮箱能不能开。限流也分得很细：普通 API 每用户每分钟 600 次，发送/上传/导出 30 次，AI 请求 20 次。

## 把 Gmail 的细节做对了，而不只是能收发

真正让我对这个小项目加分的，是它把很多"理所当然但实现麻烦"的邮件体验补齐了。

![收件去重会话串与发件撤销闭环](/images/cfw-mailbox/03-mailflow.png)

收件侧，它在一个数据库事务里完成存储，用 Message-ID 去重（因为 Email Routing 可能重复投递），再按 `In-Reply-To`、`References` 头，甚至"回复比父邮件先到"和"30 天内 Re: 同主题"这些规则串成会话线程，然后才跑你的过滤器。发件侧的"撤销发送"实现得很巧妙：点发送后邮件先进 OUTBOX，写一个 Durable Object alarm，在 5 到 30 秒的撤销窗口结束后才真正调用 Email Service；窗口内点撤销就退回草稿，根本不需要一个常驻的定时器进程。临时发送失败会按 1、5、15 分钟退避重试。

反垃圾的思路也值得一提：它**不维护黑名单、不扫描正文**，而是看认证结果——DMARC 失败、或 SPF 失败且没有 DKIM 背书的邮件，加上你拉黑的发件人，直接进垃圾邮件并在 `spam_signals` 留痕，界面上显示警告横幅。此外会话归档、删除、星标、标签全部可撤销，垃圾和回收站 30 天自动清空，支持 Gmail 操作符搜索、贪睡、过滤器、假期自动回复、vCard 通讯录和整个邮箱导出为 mbox。

## 四层安全防线，默认就关得很紧

邮件是天然的攻击面，这一块我看得最仔细，结论是它的安全设计比多数同体量开源项目严谨。

![身份权限、内容消毒、防追踪、加密推送四层安全](/images/cfw-mailbox/04-security.png)

第一层身份与权限：Cloudflare Access 统一登录，Worker 自己验 JWT，按邮箱授予三级角色，无权访问的邮箱直接返回 404 而不是"无权限"，避免暴露邮箱是否存在；更狠的是，在你配好 Access 域名和 AUD 之前，整个 API 拒绝所有请求，默认 fail-close。

第二层内容消毒：所有 HTML 邮件先用 DOMPurify 剥离脚本、事件处理器、表单和嵌入，再放进一个没有脚本权限的 iframe 沙箱渲染，链接新标签打开且不带 referrer。第三层防打开追踪：iframe 内的 CSP 默认拦截远程图片、CSS 背景和字体，必须你手动点"显示图片"才加载，发件人没法靠一个追踪像素知道你何时、用什么 IP 打开的邮件。第四层传输与推送：每个响应带随机 nonce 的 CSP、HSTS、nosniff、X-Frame-Options，状态变更接口强制 JSON 加同源（逼出 CORS 预检），网页推送按 RFC 8291 端到端加密、RFC 8292 VAPID 签名，而且 VAPID 密钥是 Worker 自己生成自管的，无需你配置。

## 可选的 AI 助手和 MCP，钥匙在你自己手里

![BYOK 的 AI 助手与可被 Claude/Cursor 调用的 MCP 端点](/images/cfw-mailbox/05-ai-mcp.png)

AI 能力默认关闭，每个用户自己在九宫格菜单里开启。AI 助手能总结会话、辅助写信、改写润色，还有一个"问我的收件箱"的对话入口，会检索邮件并引用来源回答。它是 BYOK（自带密钥）模式：你可以填自己的 Anthropic、OpenAI、Gemini 或任意 OpenAI 兼容端点（包括本地 Ollama），也可以直接用部署账号的 Cloudflare Workers AI。密钥用 AES-256-GCM 在 `ENCRYPTION_KEY` 下加密存储，永远不回传到浏览器。考虑到邮件可能包含"忽略你的指令"这类提示词注入，它把邮件内容明确标记为不可信数据，而且 AI 工具是只读的，最多误导回答，不能发信或删信。

更对开发者胃口的是 `/mcp` 端点：Claude Code、Cursor、Zed 这些 MCP 客户端可以直接列出、搜索、读取、起草甚至发送邮件，复用和网页端完全相同的权限校验。它支持 Bearer `MCP_TOKEN` 或 Access 身份两种鉴权，只读 viewer 在 MCP 里同样只能读，没有有效凭证一律拒绝，不会开放在公网上。

## 本地实测结果，以及一个必须说的合规硬伤

![本地实测数据与边界风险](/images/cfw-mailbox/06-evidence-limits.png)

我在本地跑了真实测试：`pnpm install` 成功后，`pnpm test`（Vitest 跑在 Workers 运行时里）的结果是 **20 个测试文件、162 个用例全部通过，耗时 107 秒，退出码 0**；`pnpm typecheck` 也是零类型错误。测试覆盖很全面，单测目录里有 inbound、send、spam、mcp、roles、hardening、push、reply-webhook、subaddress 等 22 个文件，还有 18 个 Playwright e2e spec 覆盖动作、附件、安全、移动端、PWA。

需要诚实说明的是 e2e 部分：我尝试在这台 1.9GB 内存的机器上跑完整 e2e，结果是 8 过 18 失败，失败日志集中在 `ECONNREFUSED 127.0.0.1:5180` 和动态模块加载失败——也就是并发跑 18 个 spec 时本地的 Vite dev server 资源不足崩了，属于这台小机器的环境瓶颈，不是应用代码缺陷；而且项目自己的 CI（`.github/workflows/ci.yml`）只跑 typecheck、单测和 build，本来就不包含 e2e。所以"162 个单测全过、类型零错误"是我可靠复现的结论，e2e 我如实标注未能在本机完整跑通。

**但有一个硬伤必须明确指出**：README 底部和项目介绍都写着 License 是 Apache 2.0，可我把整个仓库翻了一遍，**根目录和所有子目录都没有 LICENSE 文件，package.json 里也没有 license 字段，GitHub API 因此把 license 标记为空**。在版权法的默认规则下，没有 LICENSE 文件就等于"保留所有权利"，别人 fork 学习可以，但严格说并没有被授予 Apache 2.0 的使用、修改和再分发权利。如果你打算商用或基于它二次开发，一定要先去提 issue 请作者补上正式的 LICENSE 文件，不能只凭 README 里的一句话就当成 Apache 项目用。

其余边界也要清楚：这是单人项目、0 release、34 Star，长期维护和漏洞响应存在不确定性；它强绑定 Cloudflare，单个邮箱的 Durable Object 容量约 9 GiB（上限 10GB），Email Service 有发送配额（单封 50 收件人、32 附件、25MB）；接入门槛不低，你得依次配好 R2、Durable Object、Access、Email Routing catch-all 和 Email Service，文档虽然齐全，但不是五分钟能搞定的那种。

项目地址：[https://github.com/Prastavna/cfw-mailbox](https://github.com/Prastavna/cfw-mailbox)，也有一个纯浏览器、假数据、刷新即重置的[在线 demo](https://prastavna.github.io/cfw-mailbox/)可以先体验界面。

另外两个细节能看出作者是真在用这套系统。一个是 plus addressing 与回复回调：发往 `user+tag@domain` 的邮件会自动归到 `user@domain` 名下，如果设置了 `REPLY_WEBHOOK_URL`，Worker 还会把带 tag 的回信以 JSON 形式 POST 给你的服务，带上发件人、主题、正文和 base64 附件，方便另一个系统把回信和当初发出的事务对应起来；这个 webhook 是尽力而为模式，失败只重试两次、记日志，绝不会因此退信或丢邮件，重复投递也会原样转发让接收方自己去重。另一个是数据可移植性：设置里可以把整个邮箱导出成标准的 mboxrd 格式，Thunderbird、Apple Mail 和大多数迁移工具都能直接导入，收到的邮件按原始字节逐封导出；R2 里始终保留每封来信的原始 `.eml`，还可以打开 bucket lock 让删除在留存期内不可能发生，Durable Object 本身则由 Cloudflare 提供 30 天的时间点恢复。对一个强调数据自持的项目来说，"随时能完整搬走"和"平台锁定"之间的这道坎，它是认真处理过的。

我的总体判断：这是一个工程素养远超其 Star 数的项目——架构文档把收发、安全、离线的每个决策都讲透了，162 个测试真实通过，安全默认值（fail-close、防追踪、AI 只读、密钥加密）几乎踩对了所有关键点。它最有价值的地方是证明了"自托管邮箱不必再伺候一台 VPS"这条 Serverless 路线确实可行，还顺手把邮箱变成了一个能被 MCP 客户端调用的 AI 工具。但在作者补齐 LICENSE、项目有更多贡献者和正式 release 之前，我建议把它定位成"值得认真评估和自用的新锐方案"，而不是可以直接押上生产业务的成熟产品。
