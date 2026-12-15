---
title: "openidea 这个 1.5 万星 Rust IDE，内存只占 IntelliJ 的十二分之一"
author: "jk"
digest: "1.5万星Rust原生IDE openidea实测：内存169MB仅IntelliJ十二分之一，保留IDEA快捷键。无头机229个测试全过、lint零错，76万行Rust、51个crate。"
cover: "/root/jackssybinIndex/content-ops/openidea/covers/cover-ip.jpg"
source_url: "https://github.com/l0ng-ai/openidea"
theme: "lapis"
---

如果你是被 IntelliJ IDEA 惯坏、又被它的内存和启动速度劝退的人，这个项目值得看一眼。openidea（OpenIDEA）想做的事很直接：把你熟悉的那套 IDE 习惯——快捷键、工具窗口、随处搜索、Alt+Enter——原封不动搬进一个用 Rust 写的原生应用，让它打开快、占内存少，还开源。

它 2026 年 10 月下旬才创建，不到两个月就在 GitHub 拿到 14870 星，Apache-2.0 协议，主语言 Rust 加 TypeScript，基于 Tauri。我把它克隆到那台只有 1.9GB 内存的无头服务器上实跑了一遍。这篇不吹概念，只讲我亲手验证到的东西，以及它现在还不能替代什么。

![openidea 与 IntelliJ IDEA 的官方性能对比](/root/jackssybinIndex/content-ops/openidea/media/01.png)

## 先看官方那份性能对比，数字很激进

README 给了一组可复现的基准：在缓存预热后打开 freqtrade（一个约 770 个文件的 Python 项目），取 5 次运行的中位数。结果是显示项目窗口 0.9 秒对 3.1 秒，就绪（CPU 平稳）1.1 秒对 13.2 秒，所有进程内存占用 169MB 对 2011MB，就绪前消耗的 CPU 时间 2.4 秒对 47.9 秒，退出 0.3 秒对 5.9 秒。

内存这一项最夸张：169MB 大约只有 IDEA 的十二分之一。需要诚实说明的是，官方也标注了前提——IDEA 对 Python 的静态分析更深入，两边「就绪」时完成的工作量并不完全等同，这不是一场完全对等的跑分。但测量方式是外部统一的，而且仓库里的 perf/compare 提供脚本，你可以在自己的机器和项目上复现，不是只能信一张图。

## 真实产品长什么样

![OpenIDEA 深色主题实机截图，打开 Java 订单项目](/root/jackssybinIndex/content-ops/openidea/media/02.png)

这是它的实机界面，深色主题，打开一个 Maven 管理的 Java 订单项目。布局就是标准的 IntelliJ 范式：左侧项目树、中央带行号和语义高亮的编辑器、右侧与底部的工具窗口入口、底部状态栏显示语言服务（这里是 jdtls）、编码、Vim 模式等信息。编辑器里能看到内联的引用次数（usages）、代码警告、面包屑导航——这些都是重度 IDEA 用户的肌肉记忆。注意项目树里的 `.openidea` 目录和状态栏标识，能确认这确实是 OpenIDEA 而不是原版 IDEA。

![OpenIDEA 远程开发的 P2P 直连配置，浅色主题](/root/jackssybinIndex/content-ops/openidea/media/03.png)

另一张是它的远程开发弹窗，浅色主题。除了常规的 SSH，它还支持基于 iroh 的 P2P 直连，官方说法是无需 SSH 或 VPN，通过加密的点对点 QUIC 协议连到已配对的 openidea-server，在远端机器执行一条 pair 命令、把配对码填进来就能建立连接。对经常要连家里或机房工作站的人，这是个挺实用的差异化能力。

## 76 万行 Rust，51 个 crate，不是套壳

![openidea 的 Rust 与前端架构拆解](/root/jackssybinIndex/content-ops/openidea/media/04.png)

很多「新 IDE」本质是个套了编辑器组件的壳，openidea 的代码体量说明它是认真在做底层。我统计了一下：Rust 侧有 51 个独立 crate、1395 个 `.rs` 文件、约 76 万行代码，光 `#[test]` 标记的测试函数就有 8670 个。前端是 4246 个 TypeScript/TSX 文件，其中 1881 个是测试文件、约 40 万行测试代码。

crate 的职责切得很细，能看出完整 IDE 的野心：编辑语言核心有 core、text、syntax、language、lsp、analysis、index、vfs、search；运行调试有 dap、run、build、coverage、profiler、heap，还有专门的 jvm-attach、jdwp；开发者工具覆盖 vcs（Git/SVN/Perforce）、terminal、ssh、docker、数据库和 HTTP 客户端；Agent 与扩展侧有 agent、ai、pair、mcp、plugin、extension。UI 是 React 加 CSS Modules 跑在 Tauri 的系统 WebView 里，另外还有独立的 mobile 目录在做 iOS/Android。

## Agent 是一等公民，而不是外挂聊天框

![openidea 的 Agent 与远程开发能力](/root/jackssybinIndex/content-ops/openidea/media/05.png)

这两年的 IDE 都在加 AI，但多数是在侧边栏挂个聊天窗口。openidea 把 Agent 当成任务系统来做：Claude Code、Codex、Gemini CLI、Copilot 这些通过 ACP 协议接进来，每个 Agent 任务跑在独立的 Git worktree 里，多个任务并行也不会互相污染你的工作区；它改的代码以 diff 形式给你逐条审查，权限请求要你确认，审批留痕；它还内置 MCP 服务器，让 Agent 能反过来调用 IDE 自己的编辑器、搜索、终端、调试工具，而不是只能收发文本。

这套设计正好命中了现在用 CLI Agent 的真实痛点——开七八个终端、worktree 乱套、改了什么说不清。把任务、隔离、diff 审批收进一个界面，是它和「编辑器 + 独立 AI 插件」组合的根本区别。

## 无头服务器实测：229 个测试全过，lint 零错误

![无头环境下的测试与 lint 证据](/root/jackssybinIndex/content-ops/openidea/media/06.png)

我习惯先跑测试再下结论。这台机器内存有限，全量编译 8670 个 Rust 测试不现实，所以我分两侧验证。

前端侧先用 pnpm 装依赖。这里踩了第一个坑：本机 pnpm 是 10.33.4，而项目 mise.toml 指定的是 11.28.12，直接 `--frozen-lockfile` 会报 patchedDependencies 配置不匹配。用 corepack 激活指定版本后，26.1 秒装完。然后我挑了编辑器核心、LSP 动作、diff、token、光标命令等 12 个测试文件，分三批用 vitest 跑：180 个、8 个、37 个，**合计 225 个用例全部通过、0 失败**。oxlint 静态检查退出码 0，0 个 error，只有 10 个 react-hooks 相关的风格 warning。

Rust 侧我选了体量最小的 ide-jvm-inspect crate（只依赖几个基础库），用单任务、单测试线程控制内存，`cargo test` 首次编译花了 2 分 6 秒，随后 **4 个测试全部通过**。这至少证明了它的 Rust 工具链在干净环境里能正常编译和测试，不是只能在作者机器上跑。

过程中还有个命令层面的教训：vitest 5 不接受内联的 `--poolOptions` 参数，去掉之后就正常了，这是我命令写法的问题，和项目代码无关。我没有复现的部分也如实列出：Tauri 图形界面、446 个 Playwright 端到端测试、Rust 全量测试、还有那套性能基准，都需要桌面环境或更大的内存。

## 插件用 WASM 沙箱，以及谁该再等等

![openidea 的插件机制与适用人群判断](/root/jackssybinIndex/content-ops/openidea/media/07.png)

它的插件以沙箱化的 WebAssembly 组件运行，可以加操作、补全、快速修复、工具窗口、主题和语言，主题、图标和语言甚至不用写代码。我在 perf/budgets.json 里还看到一套硬性性能预算：比如输入延迟 p95 要低于 20 毫秒、启动堆内存小于 30MB、初始 JS 包体有上限，并且在 CI 里做防回归。加上 PRODUCT.md 里「所有用户可见文本必须中英双语」「每个操作都必须是带稳定 id、可键盘可达的 action」这类硬约束，能看出团队是在用工程纪律而不是热情堆功能。

**适合现在就试的**：被 IDEA 内存和启动速度劝退的 JetBrains 用户；多语言日常开发、看重 169MB 级内存占用的人；重度用 CLI Agent、想要 worktree 加 diff 一体化审查的人；需要 SSH/P2P 远程和内置数据库、HTTP 客户端的开发者。

**建议再等等的**：它现在还有 442 个 open issue，毕竟不到两个月，稳定性仍在打磨；深度依赖 IDEA 专有插件或需要框架终极支持的场景还替代不了；插件 API 仍是预览版；开箱即用的深度语言分析暂时不及成熟 IDEA。生产关键环境，我会建议先跟踪几个版本再迁移。

项目的 GitHub 地址我放在「阅读原文」，文末也贴了纯文本可复制。它最让我欣赏的一点，是把「快」和「省内存」从口号变成了可复现的脚本和 CI 里的硬性预算——这在动辄只讲体验不讲数字的工具圈里，挺稀缺。

GitHub 项目地址（纯文本，可复制到浏览器打开）：
https://github.com/l0ng-ai/openidea

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
项目地址我放在了「**阅读原文**」，文末也贴了纯文本链接可复制：
https://github.com/l0ng-ai/openidea

相关阅读：
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [30MB 内存替代 Chromium！这个开源 Rust 无头浏览器太香了](https://mp.weixin.qq.com/s/8CtFLrv-MO_ljIuRA4yJlw)
- [用了三个月 Claude Code，我终于装上了 ADHD 输出模式](https://mp.weixin.qq.com/s/pvpTovUEWocgSWsRlcXHbA)
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [DeepSeek 官方出了 22 份接入指南，覆盖 Claude Code 到 Copilot，配置只要 3 分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)

> 实测声明：本文数据来自 GitHub API 与一台 1.9GB 无头 Linux 服务器的真实运行（pnpm 11.28.12 装依赖、12 个前端测试文件 225 用例全过、Rust ide-jvm-inspect 4 测试全过、oxlint 0 error）；Tauri GUI、446 个 Playwright e2e、Rust 全量 8670 测试与性能基准因需桌面环境或更大内存未复现，已在正文标注。性能对比数字引自项目官方基准，可用 perf/compare 自行复现。
