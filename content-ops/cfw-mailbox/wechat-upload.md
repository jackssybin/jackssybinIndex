---
title: "不买一台服务器，把 Gmail 搬进自己的 Cloudflare"
cover: "/root/jackssybinIndex/content-ops/cfw-mailbox/media/cover-ip.jpg"
source_url: "https://github.com/Prastavna/cfw-mailbox"
---

一提自建邮箱，很多人就头大：买 VPS、装 mailcow、配反垃圾，折腾一周发出去的信还进对方垃圾箱。这次看的 cfw-mailbox 换了条路——一台服务器都不要，把完整的 Gmail 风格邮箱跑在你自己的 Cloudflare 账号里。

它 11 月 1 日才建仓，目前 34 个 Star、只有 1 位作者、还没正式 release。我把代码克隆下来装依赖、跑测试、翻文档，结论有惊喜也有一个必须提醒你的合规硬伤。

## 三种自建路线，它选了最省心的

![三种自建邮箱路线对比](/root/jackssybinIndex/content-ops/cfw-mailbox/media/01.png)

大厂邮箱零运维但数据在别人手里；mailcow 这类传统自建要 24 小时伺候一台 VPS。cfw-mailbox 走全 Serverless：用 Cloudflare 的 Email Routing 收信、Email Service 发信、Durable Object 当数据库、R2 存原始邮件，前面套一层 Access 登录。没有操作系统要管，按用量付费，而且所有资源都在你自己的 Cloudflare 账号下，数据自持是成立的。

全仓 166 个 TypeScript 文件、约 2.5 万行：React 19 写前端，Hono 写 Worker 后端。前端用了 Tailwind v4、shadcn/ui、TanStack Query 和 Tiptap 富文本编辑器，几乎是把一个现代 Gmail 前端该有的依赖都配齐了，不是那种只有几个接口的玩具项目。

## 每个邮箱一个数据库实例

![全 Cloudflare 原生组件架构](/root/jackssybinIndex/content-ops/cfw-mailbox/media/02.png)

收信时 Worker 用 postal-mime 解析，把原始 eml、附件和大 HTML 存进 R2。最关键的设计是每个邮箱对应一个独立的 Durable Object，里面跑 SQLite，天然做了租户隔离，单库上限约 9GB。

所有请求先用 jose 库在 Worker 内部校验 Cloudflare Access 的 JWT，再按 owner、member、只读 viewer 三种角色判权限。限流也细：普通接口每分钟 600 次，发信上传 30 次，AI 请求 20 次。

## 把 Gmail 的麻烦细节都做了

![收件去重会话串与发件撤销闭环](/root/jackssybinIndex/content-ops/cfw-mailbox/media/03.png)

收件在一个事务里完成，用 Message-ID 去重（邮件网关可能重复投递），再按邮件头把往来串成会话，然后才跑过滤器。

"撤销发送"的实现很巧：点发送后邮件先进发件箱，写一个 Durable Object alarm，5 到 30 秒窗口结束才真正发出，这期间点撤销就退回草稿——全程不需要常驻定时器进程，临时失败还会按 1、5、15 分钟重试。

反垃圾也不搞黑名单、不扫正文，只看认证：DMARC 失败、或 SPF 失败又没有 DKIM 背书的信，直接进垃圾箱并提示风险。搜索、贪睡、过滤器、假期自动回复、vCard 通讯录、整个邮箱导出 mbox 全都有。

这里还有两个能看出作者真在自用的细节。一是 plus addressing：发给 `user+tag@域名` 的信自动归到 user 名下，还能配置一个 webhook，把带 tag 的回信连同附件推给你自己的业务系统，用来做事务邮件的回信匹配很合适，而且这个推送失败只重试、绝不影响正常收信。二是数据可移植性：你随时能把整箱导出成标准 mbox 格式，Thunderbird、Apple Mail 直接能导入，R2 里始终留着每封来信的原始 eml，还能开 bucket lock 做留存锁定，配合 Durable Object 的 30 天时间点恢复，等于给"数据自持"上了双保险。

另外它是个可安装的 PWA：装上后有新邮件推送、没网也能读已经缓存的信，手机上支持滑动归档。推送走的是浏览器标准 Web Push，Worker 自己生成 VAPID 密钥对，你不用接任何第三方推送服务。

## 安全是我最认可的部分

![四层安全防线](/root/jackssybinIndex/content-ops/cfw-mailbox/media/04.png)

邮件天然是攻击面，这个项目把防护写进了架构而不是靠你记得配置：

- Access 没配好之前，整个 API 拒绝所有请求，默认 fail-close；无权访问的邮箱返回 404 而不是"无权限"，不暴露邮箱是否存在。
- HTML 邮件先过 DOMPurify 消毒，再放进无脚本权限的 iframe 沙箱。
- 默认拦截远程图片和字体，你手动点"显示图片"才加载，发件人没法靠追踪像素知道你何时何地打开的邮件。
- 每请求 nonce CSP、HSTS、nosniff 全套安全头；网页推送按 RFC8291 端到端加密，VAPID 密钥 Worker 自己生成，零配置。

## AI 助手和 MCP，钥匙在你手里

![BYOK 的 AI 助手与 MCP 端点](/root/jackssybinIndex/content-ops/cfw-mailbox/media/05.png)

AI 默认关闭、自己开启。它是自带密钥模式：你填自己的 Anthropic、OpenAI、Gemini 或本地 Ollama 地址，也能用部署账号的 Workers AI。密钥用 AES-256-GCM 加密存，永远不回传浏览器。考虑到邮件里可能有"忽略你指令"这类注入，邮件内容被标记为不可信数据，而且 AI 只读，最多误导回答，不能发信删信。

"问我的收件箱"这个功能我觉得实用性最高：它像一个能读你全部邮件的搜索助手，你问"上周客户提到的报价是多少"，它会去检索相关会话、给出答案并附上引用来源，点一下就能跳到原邮件。因为底层工具全是只读的，不用担心它自作主张回复或删除任何东西。

更对开发者胃口的是 /mcp 端点：Claude Code、Cursor、Zed 可以直接搜索、读取、起草、发邮件，复用和网页端一模一样的权限校验，没有有效凭证一律拒绝。想象一个场景：你在 Cursor 里写代码，顺口让它"帮我看看这周有没有关于支付接口的邮件并起草个回复"，它直接通过 MCP 进你的邮箱操作，全程受同一套角色权限约束，只读成员的 token 连草稿都改不了。这种把邮箱变成 AI 可调用工具的设计，比单纯加个聊天助手有想象力得多。

## 实测结果和那个合规硬伤

![本地实测数据与边界风险](/root/jackssybinIndex/content-ops/cfw-mailbox/media/06.png)

我在本地真实跑了：pnpm test 的结果是 20 个测试文件、162 个用例全部通过，107 秒，退出码 0；typecheck 零类型错误。测试覆盖收信、发信、反垃圾、MCP、角色权限、安全加固、推送这些核心模块。

e2e 我也试了，这台 1.9GB 内存的机器并发跑 18 个浏览器 spec 时本地 dev server 资源不足崩了（ECONNREFUSED），8 过 18 失败——是环境瓶颈不是代码 bug，而且项目自己的 CI 本来就只跑单测和构建、不含 e2e。这点如实交代。

**但有个硬伤必须说**：README 白纸黑字写着 Apache 2.0，可整个仓库没有 LICENSE 文件，package.json 也没有 license 字段，GitHub 因此把协议标为空。按版权默认规则，没有 LICENSE 就等于"保留所有权利"，你可以 fork 学习，但严格讲并没有被授予商用和再分发的权利。想拿去商用或二开，一定先提 issue 让作者补正式 LICENSE，别只信 README 那一句话。

其他边界也要看清：单人项目、0 release、34 Star，长期维护有不确定性；强绑 Cloudflare，单邮箱约 9GB、发信有配额；配置要依次接 R2、DO、Access、Email Routing、Email Service，文档虽全但不是五分钟能搞定。

部署本身有一键按钮，会自动 fork 仓库、建 R2 桶和 Durable Object 再发布 Worker，但之后你仍要手动开 Access 保护、填管理员邮箱和加密密钥、给每个域名开 Email Routing 的 catch-all 和 Email Service 发信权限。好消息是在 Access 配好之前整个 API 一律拒绝请求，意味着你不太可能误把一个裸奔的邮箱暴露在公网。

项目地址：https://github.com/Prastavna/cfw-mailbox
想先看界面可以玩官方 demo，纯浏览器假数据，刷新就重置：https://prastavna.github.io/cfw-mailbox/

我的判断：这是个工程素养远超 Star 数的项目，证明了"自托管邮箱不必伺候 VPS"这条 Serverless 路线真能走通，还把邮箱变成了能被 AI 客户端调用的工具。但在 LICENSE 补齐、有更多贡献者和正式 release 之前，适合认真评估和自用，别急着押上生产业务。

如果你已经在用 Cloudflare、又恰好想要一个数据完全在自己账号下、还能接 AI 的域名邮箱，它值得花一个周末照着部署文档跑一遍；如果追求开箱即用或需要官方商业支持，那现阶段继续用成熟大厂邮箱会更稳妥。技术上它最打动人的，是让"我的邮件数据只属于我自己"这件事，第一次变得不用再养一台服务器。

---

我是 jk，一个只信自己跑过的开源/AI 工具实测派，关注我，少踩坑、多上手。如果这篇对你有用，欢迎点个「在看」，并给公众号加个星标，免得下次更新刷不到。

点击文末「阅读原文」，可直接跳转到这个 GitHub 项目主页。

相关阅读：更多开源实测与 Cloudflare、自托管工具拆解，可以在公众号主页查看历史文章。
