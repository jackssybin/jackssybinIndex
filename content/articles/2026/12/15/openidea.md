---
title: "openidea 实测：1.5 万星的 Rust 原生 IDE，内存只有 IntelliJ 的十二分之一，我在无头机跑了 229 个测试"
date: 2026-12-15T18:05:00+08:00
slug: openidea
description: "实测 l0ng-ai/openidea：一个用 Rust 重写 IntelliJ IDEA 使用习惯的 Tauri 原生 IDE（Apache-2.0，14870 星，支持 60+ 语言）。在 1.9GB 无头 Linux 服务器上用 pnpm 11.28.12 装依赖，分三批跑 12 个前端测试文件 225 用例全过，oxlint 零错误，并单任务编译最小 Rust crate 跑通 4 个测试；解析其 51 个 crate、76 万行 Rust、8670 个 Rust 测试、WASM 沙箱插件、Agent worktree/MCP 任务体系与硬性性能预算。Tauri GUI、446 个 Playwright e2e、Rust 全量测试与性能基准因环境限制未复现，如实标注边界。"
keywords: ["openidea", "Rust IDE", "Tauri", "IntelliJ", "开源实测", "代码编辑器", "LSP", "AI Agent"]
categories: ["开源实测"]
tags: ["开源", "Rust", "IDE", "实操", "Tauri", "开发工具"]
cover: "/images/openidea/01-positioning.png"
---

JetBrains 的 IDE 几乎定义了现代 IDE 的交互范式：快捷键、工具窗口、随处搜索（Search Everywhere）、Alt+Enter 快速修复。但它的代价也人尽皆知——吃内存、启动慢、项目大了风扇就响。l0ng-ai 开源的 openidea（OpenIDEA）给出的答案很直接：保留这套你已经形成肌肉记忆的工作方式，但把整个 IDE 用 Rust 重写成一个原生应用。

这个项目 2026 年 10 月 21 日才创建，不到两个月就在 GitHub 拿到 14870 星、1444 fork，Apache-2.0 协议，基于 Tauri，覆盖 macOS、Windows、Linux，官网 openidea.sh。它把自己定位为「The IDE you know, rebuilt in Rust」，宣称内存占用只有 IntelliJ IDEA 的约十二分之一。我把它克隆到那台只有 1.9GB 内存、没有 GPU 的无头服务器上实跑，这篇讲清楚三件事：它的工程底子是不是真的、在低配机器上能验证到什么程度、以及现在能不能替代你的主力 IDE。

## 一、先看那份激进的性能对比，以及它的边界

![openidea 与 IntelliJ IDEA 的性能对比](/images/openidea/01-positioning.png)

README 给出的基准是：在缓存预热后打开 freqtrade（一个约 770 个文件的 Python 项目），取 5 次运行的中位数。显示项目窗口 0.9 秒对 IDEA 的 3.1 秒；就绪（CPU 平稳）1.1 秒对 13.2 秒；所有进程的内存占用（USS）169MB 对 2011MB；就绪前消耗的 CPU 时间 2.4 秒对 47.9 秒；退出 0.3 秒对 5.9 秒；空闲 CPU 为单核的 4% 对 7%。

这组数字非常亮眼，但必须同时说明官方标注的前提：测试环境是 Windows 11、32 核 AMD、62GB 内存，用的是默认设置和默认插件；更关键的是，IDEA 对 Python 的静态分析更深入，所以两边「就绪」时完成的分析工作量并不完全等同，这不是一场严格对等的跑分。不过它的测量方式是从外部统一进行的，而且仓库的 perf/compare 目录提供了可复现脚本，perf/budgets.json 还把启动、输入延迟、包体等写成了硬性预算——这种「允许你自己复现、并且在 CI 里防回归」的态度，比一张静态对比图可信得多。

## 二、真实产品界面：确实是 IntelliJ 的范式

![openidea 深色主题实机截图，打开 Java Maven 项目](/images/openidea/cases/ide-dark.png)

先看实机界面。这是深色主题下打开一个 Maven 管理的 Java 订单项目：左侧 Project 工具窗口展示完整的 Maven 层级，中央编辑器带行号、代码折叠、语义级语法高亮，方法和类上方有内联引用次数（usages）标注，右上角有代码警告，编辑器顶部是面包屑导航；底部状态栏能看到语言服务（jdtls）、文件编码、行尾符、Vim 模拟模式、缩进等信息。整套布局和交互语言就是标准的 IntelliJ 范式，项目树里的 `.openidea` 配置目录则标明了它的身份。

![openidea 远程开发的 P2P 直连配置弹窗，浅色主题](/images/openidea/cases/connect-p2p-light.png)

第二张是远程开发弹窗，浅色主题。除了常规 SSH，它支持基于 iroh 的 P2P 直连：无需 SSH 或 VPN，通过加密的点对点 QUIC 协议连接已配对的 openidea-server，在远端执行 `openidea-server pair` 拿到配对码填入即可。背景状态栏还能看到已有的 SSH 连接。对需要在笔记本和家里/机房工作站之间切换的开发者，这种免 VPN 的直连是个明确的差异化能力。

## 三、76 万行 Rust、51 个 crate，是认真在做底层

![openidea 的 Rust crate 与前端架构拆解](/images/openidea/02-architecture.png)

判断一个「新 IDE」是不是套壳，看代码组织最直接。我统计了仓库：Rust 侧有 51 个独立 crate、1395 个 `.rs` 文件、约 76 万行代码，其中 `#[test]`/`#[tokio::test]` 标记的测试函数有 8670 个；前端是 4246 个 TypeScript/TSX 文件，测试文件 1881 个、约 40 万行测试代码。

crate 的职责切分覆盖了一个完整 IDE 应有的所有层面。编辑与语言核心包括 ide-core、ide-text、ide-syntax、ide-language、ide-lsp、ide-analysis、ide-index、ide-vfs、ide-search、ide-spell 等；运行与调试包括 ide-dap（调试适配器协议）、ide-run、ide-build、ide-coverage、ide-profiler、ide-heap，以及专门面向 JVM 的 ide-jvm-attach、ide-jdwp、ide-jvm-inspect；开发者工具包括 ide-vcs（同时支持 Git、SVN、Perforce）、ide-terminal、ide-ssh、ide-docker、ide-db（数据库客户端）、ide-http（HTTP 客户端）、ide-github、ide-notebook；Agent 与扩展侧则有 ide-agent、ide-ai、ide-pair、ide-mcp、ide-plugin、ide-extension。前端 React 加 CSS Modules 运行在 Tauri 的系统 WebView 中，另有独立 mobile 目录在做 iOS/Android，以及 sdk、java、wit（WebAssembly 接口定义）等目录。

值得一提的是 PRODUCT.md 里写死的几条硬约束：默认快捷键和交互习惯必须与 IDEA 保持一致；所有用户可见文本必须中英双语；WebKit 兼容下限是 Safari 15.4（启动代码禁用 regex lookbehind 等新特性，并有脚本强制检查）；设计 token 是插件的公共主题 API，组件只能用 token 不能写字面色值；每个用户操作都必须是带稳定 id、可从键盘和 Find Action 触达的 action。这些约束解释了它为什么能在快速迭代中保持一致性。

## 四、Agent 是任务系统，不是外挂聊天框

![openidea 的 Agent 与远程开发能力](/images/openidea/03-agent-remote.png)

AI 编程助手是这代 IDE 的标配，但多数实现是在侧边栏挂一个聊天窗口。openidea 把 Agent 当作 IDE 的一等公民来设计，核心是一套任务体系：Claude Code、Codex、Gemini CLI、Copilot 等通过 ACP（Agent Client Protocol）接入，每个 Agent 任务运行在独立的 Git worktree 中，多个任务并行也不会互相污染当前工作区；Agent 的改动以 diff 形式呈现，权限请求需要开发者逐条确认，审批记录可追溯；IDE 还内置 MCP 服务器，把自身的编辑器、搜索、终端、调试工具暴露给 Agent 调用，而不是让 Agent 局限在一个文本框里。

这套设计精准对应了重度 CLI Agent 用户的真实痛点：终端开一堆、worktree 互相打架、AI 到底改了什么讲不清。把任务隔离、diff 审查和授权收拢到一个界面，是它和「编辑器加独立 AI 插件」组合的本质区别。远程侧则通过 openidea-server 后端支持 SSH 与 dev container，并额外提供前面提到的 iroh P2P 直连。

## 五、无头服务器实测：前端 225 + Rust 4 个测试全过

![无头环境下的测试、lint 与 Rust 编译证据](/images/openidea/04-test-evidence.png)

我习惯先跑测试再下结论。这台机器可用内存只有 675MB 左右，全量编译 8670 个 Rust 测试不现实，因此分两侧、按代表性抽样验证。

前端侧第一个坑是包管理器版本：本机 pnpm 是 10.33.4，而项目 mise.toml 明确要求 11.28.12，直接 `pnpm install --frozen-lockfile` 会报 patchedDependencies 与 lockfile 不匹配。用 corepack 激活 11.28.12 后，frozen 安装 26.1 秒成功。随后我选取编辑器核心（baseKeymap、caretCommands、clipboard、bracketParsing）、光标与加载逻辑（caretRow、angularLoading、alignScrollOnWayland）、LSP 动作、diff 启动、lineTokens、光标移动与分屏动作等共 12 个测试文件，分三批用 vitest 运行，结果分别是 180、8、37 个用例，**合计 225 个全部通过、0 失败**。静态检查 oxlint 退出码为 0，0 个 error，仅有 10 个 react-hooks 相关的风格 warning（如 exhaustive-deps），不阻断。

Rust 侧我选择依赖最少、体量最小的 ide-jvm-inspect crate（约 408 行，只依赖 futures、serde 等基础库），用 `CARGO_BUILD_JOBS=1` 和单测试线程压低内存峰值。首次编译耗时 2 分 6 秒，随后 4 个单元测试（boxed_types、signatures_to_display_names、string_length_follows_coder、value_json_shape）**全部通过**。这证明它的 Rust 工具链在干净环境中可正常编译与测试，并非只能在维护者机器上运行。

过程中的命令层教训也如实记录：vitest 5 不接受内联的 `--poolOptions` 参数，去掉后即正常，这是我命令写法的问题，与项目代码无关。我没有复现的部分包括：Tauri 图形界面、446 个 Playwright 端到端测试、Rust 全量 8670 个测试，以及需要桌面环境的性能基准——这些都受限于无 GUI 和内存，结论边界需要讲清楚。

## 六、WASM 沙箱插件与硬性性能预算

![openidea 的插件机制与适用人群判断](/images/openidea/05-plugins-verdict.png)

插件体系是它区别于封闭 IDE 的关键。openidea 的插件以沙箱化的 WebAssembly 组件运行，可以添加操作、补全、快速修复、工具窗口、自定义编辑器、主题、文件图标和语言；其中主题、图标主题和语言甚至不需要写代码，可用 `openidea-plugin new` 脚手架创建。插件 API 目前仍是预览版。

更能体现工程纪律的是性能预算机制。perf/budgets.json 把一系列指标设为带回归容忍度的硬上限，例如启动 ready 小于 400ms、启动堆内存小于 30MB、输入延迟 p95 小于 20ms、单帧最大 33ms、初始 JS 包体小于 850KB，Rust 侧还有 criterion 基准预算（含插件运行时），并在 CI 中强制防回归。结合前面提到的双语强制、键盘可达性强制、WebKit 兼容脚本，这个项目是在用一套可执行的约束体系来守护「快」和「一致」，而不是停留在口号。

## 七、适用边界与结论

**适合现在就尝试的人**：被 IDEA 的内存占用和启动速度劝退、但又舍不得那套交互习惯的 JetBrains 用户；做多语言日常开发、看重 169MB 级内存占用的开发者；重度使用 CLI Agent、需要 worktree 隔离加 diff 一体化审查的人；需要 SSH/P2P 远程开发以及内置数据库、HTTP 客户端的人；愿意参与 Beta、能接受快速迭代的团队。

**建议再等等的情况**：项目当前有 442 个 open issue，年龄不到两个月，稳定性仍在打磨；深度依赖 IDEA 专有插件或需要特定框架终极（ultimate）支持的场景还无法替代；Rust 全量自建有门槛，插件 API 仍是预览版；开箱即用的深度语义分析暂时不及成熟 IDEA。对于生产关键环境，理性的做法是先跟踪几个版本、观察 issue 收敛速度再迁移。

总体看，openidea 最稀缺的不是「又一个 AI IDE」的概念，而是把性能和工程质量做成可复现脚本、可执行预算和海量测试的态度。我在无头机上验证到的 225 个前端测试、4 个 Rust 测试与零错误 lint，加上 76 万行 Rust 的模块化结构，足以说明它是一个认真的工程产品而非演示玩具；但它依然年轻，能否真正接住 IDEA 用户的完整工作流，还要看下一阶段的稳定性与生态成熟度。

## 八、几个能看出项目性格的细节

翻仓库时还有几个侧面值得一提。其一是语言覆盖的组织方式：languages 目录下有 109 个 `.toml` 语言配置，从常见的 Java、Python、Rust、TypeScript 到 Godot 的 gdscript、游戏着色器 gdshader、方舟 ArkTS、JSP、Freemarker 都在列，编辑器语法则基于 CodeMirror 的 lezer 文法生成，仓库里能看到大量 `gen:*grammar` 脚本——语言支持是工程化批量生产的，而不是一个个手写硬编码。

其二是工作流的完整度。仓库同时包含 e2e（446 个 Playwright 规格）、smoke（驱动真实 openidea-server 和真实工具链的后端冒烟测试）、evals（带 golden 文件和测量机的评估套件）、perf（性能预算与对比）四层质量体系，CI 工作流还细分了 pr-check、nightly、language-smoke、mobile、homebrew、插件索引等多条流水线。一个两个月的项目能把测试金字塔搭到这个程度，说明核心成员有成熟的大型工具链经验，这比单纯的 star 增速更能预判它的走向。

其三是商业化的克制。产品本体 Apache-2.0 开源、源码构建不发遥测，README 里的赞助来自第三方算力服务商和个人二维码，而不是把核心功能关进付费墙。当然也应看到，open issue 高达 442 个、插件 API 还在预览，这种高速迭代期意味着早期用户需要承担一定的踩坑成本，参与社区（Discord、QQ 群、微信群都已建立）和关注 changelog 会是现阶段使用它的必要配套。

项目地址：https://github.com/l0ng-ai/openidea
