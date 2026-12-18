---
title: "一个月 4.6 万星：我克隆了这个纯 Rust 引擎，看它怎么让 AI 在干净室里复刻任意软件"
date: 2026-11-30T16:40:00+08:00
slug: craft-anything
description: "本地克隆实测 craft-anything：一个 33 万行纯 Rust 的逆向+干净室复刻引擎，320 个工具、5908 个测试、四步闭环让 AI 照着任意网站/App/游戏重写一个你自己的版本。讲清它与 REA/Ghidra 的差异、clean-room 的真实边界，以及本机无法编译时如何用 CI 公开记录核验。"
keywords: ["craft-anything", "Rust", "逆向工程", "clean room", "干净室", "AI 编码", "MCP", "复刻"]
categories: ["开源实测"]
tags: ["开源", "Rust", "逆向工程", "AI Agent", "MCP", "clean-room"]
cover: "/images/craft-anything/cover-zhihu.png"
related:
  - "/articles/2026/10/11/rea-agent-reverse-engineering-mcp"
  - "/articles/2026/11/05/agent-desktop-computer-use"

---

一个月拿到 4.6 万 GitHub 星是什么概念？这次读者让我看的 craft-anything，2026 年 10 月 31 日才建仓，到我克隆时已经有 45961 个 Star、9060 个 Fork、上百位贡献者，而且就在我读代码的当天，主分支还在以每几分钟一个 PR 的频率合并。它想做的事情相当激进：给任意一个网站、桌面应用、手机 App 或游戏"拍个 CT"，先用纯 Rust 的逆向引擎搞懂它怎么工作，再让编码 AI 在所谓"干净室"里给你重写一个功能相似、但版权干净、归你所有的版本。

这类"让 AI 照着做一个"的工具我见过不少，但多数是套层 prompt 的脚手架。我照例把仓库完整克隆下来，从代码规模、测试、许可证、工作流到合规设计逐层核验。需要先说清一个限制：这台机器没有 Rust 工具链、只有 1.9GB 内存，编译 33 万行 Rust 必然 OOM，所以我没有本地跑 `cargo test`，下面的测试结论来自源码里的测试统计加上 GitHub Actions 的公开运行记录，我会在文末明确区分哪些是我亲验、哪些是采信 CI。

## 它到底解决什么问题

![三类逆向/复刻工具的定位分界](/images/craft-anything/01-positioning.png)

市面上和"逆向"沾边的工具大致分两类。一类是 REA、Ghidra、Hopper 这种**逆向分析工具**，目标是帮你看懂一个已有二进制的内部结构，产出是反汇编、伪 C 代码、调用图和分析报告，但它们不负责帮你重建一个新项目——我此前实测过的 morluto/rea 就属于这一类，它是让 AI 通过 MCP 调用 Ghidra 做分析。另一类是**AI 代码脚手架**，你描述需求它套模板生成项目，它根本不研究目标，结果常常"看着像、其实不像"，而且没人替你把关相似度和版权风险。

craft-anything 卡在两者之间一个更完整的位置：它自带一套自研的纯 Rust 逆向引擎去**理解**目标，然后驱动编码 agent 去**重建**，最后还要把产物和原始目标逐项**对比**直到足够接近，并在整个过程中用干净室规则约束 AI 能看什么、不能看什么。换句话说，它卖的不是"生成"，而是"理解 → 复刻 → 校验"这条带证据的闭环。

## 四步工作流，每一步都把产物落盘

![Study→Build→Check→Ready 四步闭环与项目目录](/images/craft-anything/02-workflow.png)

它把一次复刻拆成四步。**Study（研究）** 用真实的检查工具去看目标：网页在各个宽度下的截图、可见文本、实测的布局、颜色、字体、间距，桌面应用的窗口结构等，并且每一条结论都带置信度和证据，而不是让模型凭空猜。**Build（构建）** 由你本机的编码 agent 在一个独立的 `app/` 目录里新建项目，用什么语言、框架、引擎由你在请求里指定。**Check（对照）** 把生成结果和原始目标比对：网页按三种屏幕宽度逐页比，游戏跑它自己的自测，应用看实际运行，然后列出所有还不匹配的差异。**Ready（交付）** 你可以直接打开、试玩或预览，不满意就在输入框继续提要求，它回到前面的步骤迭代收敛。

让我比较有好感的是它的项目目录设计：每个项目都包含 `craft.json`（请求、目标、状态、历史）、`capture/`（从目标记录的素材）、`app/`（生成的项目）、`checks/`（每一次对比结果）、`investigation.cany/`（证据）和 `inbox/`（需要你回答的开放问题）。整个过程不是黑盒，每一步的输入输出都能审计、能回溯，这和它"证据引擎"的定位是自洽的。

## 干净室是核心卖点，但别误以为是安全沙箱

![Clean room 与 Deep 两种模式的边界](/images/craft-anything/03-modes.png)

这是我认为整个项目最有价值、也最容易被误解的设计。它提供两种模式。默认的 **Clean room（干净室）** 不读取目标的任何内部代码、文件或网页源码，只使用一个"访客"能合法看到的东西：截图、可见文本、测量出来的布局、颜色、字体、间距、菜单；凡是会窥探内部的工具都会被明确拒绝，并提示你如何切换。**Deep（深度）** 模式才会动用内置引擎和可选的 Ghidra 去读程序代码、读网站 JS、监视启动页，且仅限你自己拥有或已获授权的目标。

干净室是软件版权法里一个真实存在的合规概念：通过只接触外部可见行为、不接触受保护源码来独立重实现，从而降低侵权风险。craft-anything 把这套规则做成了工具层面的"给/不给"机制，默认就把高风险路径关掉，还会告诉构建 agent 不要复制 logo、照片或文本，除非你确认拥有版权或拿到授权，并明确声明它不会绕过 DRM、登录或反作弊。

但 README 里有一段非常诚实的澄清，我认为必须原样强调：**clean-room 只是一条"提供或拒绝哪些工具"的规则，不是操作系统级沙箱**。它不隔离你的电脑，你运行的编码 agent 仍然以你的用户身份执行，能读什么、写什么、跑什么取决于 agent 自己的权限；当构建器安装依赖时，npm、cargo 的安装脚本依然会在你机器上运行代码。它对此的缓解是：遇到本项目没见过的命令类型（npm、cargo 等）会先弹窗询问，也支持用 `npm install --ignore-scripts` 跳过安装脚本。把它当成"合规工作流约束"是准确的，当成"安全隔离环境"就要出问题。

## 320 个工具，每个都是 CLI 和 MCP

![320 工具按目标形态分成 17 个工具集](/images/craft-anything/04-tools.png)

我读了它的 `docs/tools.md`，逐个工具集数了一遍：core 基础 37 个、native 原生程序 55 个、formats 文件格式 37 个、browser 网站 24 个、adb 连接手机 24 个、projects 项目 22 个、application 对比重建 17 个，加上 apple、android、javascript/Electron、frida 插桩、.NET、Java、database 等，17 个工具集合计 311 个，再加上 AI 层和 setup 层，对外宣称的 320 个工具在口径上是对得上的。

覆盖面确实广：原生二进制、.NET、Java、Android、苹果生态、Electron/JavaScript、网站、固件、网络抓包、数据库、游戏存档都在范围内，而且解码器、反汇编器、反编译器全是自研的，不依赖外部程序就能工作，只有 Deep 模式下才可选挂载 Ghidra。更关键的是它的"三位一体"设计：同一个工具，在桌面 egui 应用里能点，在命令行里是 `craft-anything-cli` 的子命令，同时又是一个 MCP tool。这意味着任何支持 MCP 的 agent 都能不经过 GUI 直接驱动同一套引擎，比如一行 `craft-anything-cli rebuild https://example.com "Recreate this website"` 就能跑完整复刻，契合我一直关注的"给 agent 用的工具"这个方向。

## AI 是可选的，而且账号始终是你自己的

![构建用的编码 agent 与分析用的模型分层](/images/craft-anything/05-ai-agents.png)

它在 AI 上的职责分离做得比较克制。**逆向检查（inspect）完全不需要 AI**，由纯 Rust 引擎在本地确定性地完成，不花 token、也不把数据发给模型；只有"写新项目"这一步才需要编码 agent。构建首选 Claude Code，而且它运行的是你本机上未修改的 `claude` 程序、用你自己的登录态，craft-anything 本身既不接触也不存储你的 Anthropic 账号。此外 GitHub Copilot CLI、Grok Build、Kimi Code 可以通过 ACP 协议接入，Codex 适配器已经写好但 README 坦白"还没在真实安装上验证过"，凡是讲 ACP 的 Gemini CLI、Qwen Code、opencode、goose、Hermes、Maki、Devin 都能按后端切换，其中 Maki 和 Devin 已实跑过。问答和分析侧则支持 Anthropic、OpenAI、OpenRouter、xAI 以及任意本地 OpenAI 兼容端点（包括 Ollama）。

这种"引擎中立、账号自持、确定性工作与生成式工作分离"的架构，比那种把你的代码和密钥都收走的云端 AI 服务更让人安心，也符合自托管用户的偏好。外部内容（比如目标软件里可能夹带的提示词注入文本）会被标记为不可信数据，AI 助手的工具默认只读，最多误导回答而不能擅自发信或删改。

## 我核验到的硬指标，以及必须说清的边界

![硬指标与诚实边界](/images/craft-anything/06-evidence-limits.png)

先列我能从仓库和 GitHub 客观核验的数字。代码侧，全仓 901 个 `.rs` 文件、333061 行 Rust，拆成 13 个 crate（engine、disasm、analysis、formats、ai、mcp、ui-egui 等）加三个应用入口（桌面、CLI、编译成 WebAssembly 的 web 版）和 xtask 构建工具。我用脚本统计了源码里的 `#[test]` 和 `#[tokio::test]`，一共 **5908 个测试注解**，其中 formats 一个 crate 就占 2108 个、engine 1052 个、ai 917 个，测试密度相当高。

质量基建方面，它的 CI 门禁 `cargo xtask ci` 是一整套：分层架构检查、锁检查、国际化覆盖、密钥扫描、rustfmt 校验、`clippy -D warnings`（把警告当错误）、全 workspace 测试，再单独构建测试 WASM 插件特性，外加工具/schema 校验。我通过 GitHub Actions 接口查了最近的运行记录，**已完成的 11 次 CI run 结论全部是 success**，而且当天 main 和多个 bugfix 分支都在持续绿。仓库还接了 SonarCloud 静态扫描、CodeRabbit 的 AI 代码审查、cargo-deny 依赖审计。许可证也规范：`LICENSE-MIT` 和 `LICENSE-APACHE` 双文件齐全，采用 Rust 生态标准的 MIT OR Apache-2.0 双许可，还附带 NOTICE 和 ATTRIBUTION——这点和我上次实测的 cfw-mailbox（README 写 Apache 却没有 LICENSE 文件）形成鲜明对比，成熟度肉眼可见。分发上它提供 Windows x64/arm64、macOS universal（签名并公证）、Linux、FreeBSD 的安装包，每个 release 都带 SHA256 校验和。

接下来是诚实的边界。**第一，本机我没能编译**。这台机器没有 Rust 工具链、内存只有 1.9GB，而项目要求 Rust 1.97+、代码 33 万行，强行 `cargo test` 几乎肯定 OOM。所以"5908 个测试存在"是我从源码逐个统计的事实，"CI 11 连绿"是 GitHub 公开的运行结论，但我没有亲手在本地把这些测试跑一遍——这与我在内存够大的项目里能本地实跑的可信度是有差别的，需要你知晓。

**第二，它仍是 early alpha**。README 自己列了"部分完成"清单：部分编码 agent 适配器是"已构建但未实机运行"，应用和游戏的行为级检查还没做完，少数引擎工具只针对替身（stand-in）测过；432 个 open issues 也说明一个月狂飙之后有大量待收敛的问题。

**第三，合规边界要自己守**。它不绕过 DRM、登录、反作弊，clean-room 只重布局、风格和行为，但你若要把复刻产物商用，logo、文案、素材的授权仍得自己清；而且如前所述，clean-room 不是沙箱，第三方依赖的安装脚本会在你机器上执行。

**第四，它本身不含大模型**。能不能真正"复刻得像"，强依赖你本机装好并登录的编码 agent（目前主要是 Claude Code）以及你给的模型配额，脱离这个前提，它退回到一个很强的本地逆向/检查工具，但不会自动写代码。

项目地址：[https://github.com/storytold/craft-anything](https://github.com/storytold/craft-anything)，官网 getartcraft.com，各平台安装包在 Releases 页。

我的总体判断：在一个月 4.6 万星的热度背后，这个项目确实有与之匹配的工程含量——自研纯 Rust 逆向引擎、320 个 CLI/MCP 双态工具、近六千个测试、严格的 CI 门禁、规范的双许可和干净室合规设计，把"照着做一个软件"这件长期处于灰色地带的事，往"有证据、有边界、可审计"的方向推进了一大步。它和 REA 这类分析工具不是替代关系，而是补上了"从理解到重建"的后半程。但 early alpha 的自我定位、对外部编码 agent 的强依赖、以及 clean-room 并非安全沙箱这三点都决定了：现在它更适合技术尝鲜者、逆向爱好者和需要快速做竞品原型的团队谨慎自用，离"无脑商用的成熟产品"还有一段距离。我会持续关注它后续的 release 和那 432 个 issue 的收敛速度——那才是检验这波明星项目能否长跑的真正指标。
