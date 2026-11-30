# 如何评价一个月涨到 4.6 万星的纯 Rust 复刻引擎 craft-anything？

**先给结论**：craft-anything 不是又一个套 prompt 的 AI 代码脚手架，而是把严肃的逆向工程能力和干净室（clean-room）合规流程结合起来，试图把"照着一个软件做一个自己的版本"从灰色地带变成有证据、有边界、可审计的工程。它一个月拿到 45961 星有其工程含量支撑，但目前仍是 early alpha，且我在本地未能编译验证，下面把可核验的事实和边界都讲清楚。

![craft-anything 知乎论点封面](/images/craft-anything/cover-zhihu.png)

## 一、它要解决的问题和定位

这个项目的官方描述是"理解任意软件如何工作，然后打造你自己的"。你给它一个网站、桌面应用、手机 App 或游戏，它先用真实检查工具研究目标，再让编码 agent 用你指定的技术栈重建一个新项目，最后把产物和原始目标逐项对比、迭代到足够接近。

![三类逆向/复刻工具的定位分界](/images/craft-anything/01-positioning.png)

要准确评价它，得先和两类工具区分开。其一是 Ghidra、Hopper 以及我此前实测过的 morluto/rea，它们偏**逆向分析**，产出是反汇编、调用图和分析报告，回答"它怎么工作"，但不负责重建。其二是通用 AI 脚手架，不研究目标、靠模板生成，结果相似度和版权都无人把关。craft-anything 的差异在于覆盖了"理解 → 构建 → 对照 → 收敛"的完整闭环，并内置干净室规则约束 agent 的信息来源。

## 二、四步工作流与可审计的项目结构

![Study→Build→Check→Ready 四步闭环](/images/craft-anything/02-workflow.png)

它把一次复刻拆成 Study、Build、Check、Ready 四步。Study 阶段用检查工具采集目标在不同屏宽下的截图、可见文本、布局、颜色、字体、菜单等外部表现，每条结论附带置信度和证据；Build 由本机编码 agent 在独立目录生成项目；Check 对网页按三种屏宽逐页比对、对游戏跑自测、对应用看实际运行并列出差异；Ready 阶段可直接预览或继续提要求迭代。

每个项目的目录都把 `craft.json`（请求与历史）、`capture/`（目标记录）、`app/`（生成代码）、`checks/`（对比结果）、`investigation.cany/`（证据）、`inbox/`（待确认问题）完整落盘。这种全程留痕的设计，使它更像一个工程系统而非黑盒生成器，也是它区别于普通脚手架的关键。

## 三、干净室是核心，但不是安全沙箱

![Clean room 与 Deep 模式的边界](/images/craft-anything/03-modes.png)

这是评价该项目时最需要准确理解的一点。默认的 Clean room 模式不读取目标的代码、文件或页面源码，只使用访客可见的外部表现来重实现，所有会窥探内部的工具都被拒绝；Deep 模式才启用内置引擎和可选 Ghidra 读取内部信息，且限定用于自有或已授权目标。它还默认禁止 agent 复制 logo、照片、文本，并明确不绕过 DRM、登录和反作弊。

从版权角度，干净室是真实存在的合规路径：只接触外部行为、不接触受保护源码，独立重实现可以显著降低侵权风险。但 README 有一段必须强调的澄清——**clean-room 只是"提供或拒绝哪些工具"的规则，不是操作系统沙箱**。它不隔离你的电脑，编码 agent 仍以你的用户身份运行，安装依赖时 npm、cargo 的脚本仍会执行。它的缓解手段是对未见过的命令类型先询问、支持 `npm install --ignore-scripts`。把它当合规工作流约束是准确的，当安全隔离边界则是误解。

## 四、320 个工具与 CLI/MCP 双态设计

![17 个工具集 320 个工具](/images/craft-anything/04-tools.png)

我读了它的 `docs/tools.md` 逐个统计，17 个工具集合计 311 个，加上 AI 层与 setup 层，对外宣称的 320 个口径自洽。覆盖范围包括原生程序、.NET、Java、Android、Apple、Electron/JavaScript、网站、固件、抓包、数据库、游戏存档，且解码器、反汇编器、反编译器均为自研，无需外部程序即可工作，Ghidra 只在 Deep 模式可选挂载。

更重要的是"三位一体"：每个工具在桌面 egui 应用、`craft-anything-cli` 命令行和 MCP server 中是等价的同一套能力。任意支持 MCP 的 agent 都能脱离 GUI 驱动引擎，例如 `craft-anything-cli rebuild https://example.com "Recreate this website"`。所有结果都是带 confidence、coverage、limitations 的证据记录，大结果先返回摘要再分页浏览。对于关注"AI 可调用工具"的开发者，这套设计的开放度是明显的加分项。

## 五、AI 职责分离与账号自持

![编码 agent 与分析模型分层](/images/craft-anything/05-ai-agents.png)

它在 AI 上做了清晰的职责切分：**逆向检查完全不需要模型**，由纯 Rust 引擎本地确定性完成，不消耗 token、不外传数据；只有构建新项目才调用编码 agent。构建首选 Claude Code，运行的是用户本机未修改的 `claude`、用用户自己的登录态，项目本身不接触账号；Copilot、Grok Build、Kimi 通过 ACP 接入，Codex 适配器官方注明尚未实机验证，Gemini CLI、Qwen Code、opencode、goose、Hermes、Maki、Devin 等可按后端切换，其中 Maki、Devin 已实跑。问答分析侧支持 Anthropic、OpenAI、OpenRouter、xAI 及本地 OpenAI 兼容端点。

外部内容会被标记为不可信数据以缓解提示词注入，AI 工具默认只读。这种"确定性分析与生成式构建分离、账号始终留在用户侧"的架构，比把代码和密钥收归云端的服务更符合自托管用户的安全预期。

## 六、我核验到的硬指标与诚实边界

![硬指标与边界](/images/craft-anything/06-evidence-limits.png)

可客观核验的事实如下。代码侧全仓 901 个 `.rs` 文件、333061 行 Rust，分为 13 个 crate 加桌面、CLI、WebAssembly 三个入口；我用脚本统计源码中的 `#[test]` 与 `#[tokio::test]`，共 **5908 个测试注解**，其中 formats 2108、engine 1052、ai 917。CI 门禁 `cargo xtask ci` 包含分层架构、锁、国际化、密钥扫描、rustfmt、`clippy -D warnings`、全 workspace 测试和 WASM 专项测试；我通过 GitHub Actions 接口核查，最近 11 个已完成 CI run 全部 success。仓库还接入 SonarCloud、CodeRabbit、cargo-deny，许可证为 MIT OR Apache-2.0 双文件齐全，提供 Windows/macOS/Linux/FreeBSD 带 SHA256 校验和的签名安装包。对比我此前实测过的某些连 LICENSE 文件都缺失的高星项目，它的工程规范度明显更高。

但有四点必须诚实说明。

**第一，本地未能编译。** 这台机器没有 Rust 工具链、内存仅 1.9GB，而项目要求 Rust 1.97+、代码 33 万行，强行 `cargo test` 会 OOM。因此"5908 个测试存在"是源码统计事实、"CI 11 连绿"是公开运行记录，但我没有亲手在本地跑过测试，这与能本地实跑的结论在可信度上有差别，不能含糊。

**第二，状态是 early alpha。** 官方自陈部分 agent 适配器"已建未实跑"、应用与游戏的行为级检查未完成、少数引擎工具只用替身测试；当前有 432 个 open issue，一个月高速迭代后仍有大量待收敛。

**第三，合规与安全边界要自己守。** 它不绕过 DRM，干净室只重布局、风格和行为，商用时素材授权仍需自行清理；且 clean-room 非沙箱，第三方依赖的安装脚本会在本机执行。

**第四，它本身不含大模型。** 复刻质量强依赖本机已安装并登录的编码 agent（目前主要是 Claude Code）与模型配额；脱离这个前提，它退回到一个强大的本地逆向/检查工具，但不会自动写代码。

## 七、适用人群与总结

适合的人群：需要快速做竞品原型的工程团队、逆向与安全研究者、希望用 MCP 把逆向能力接入现有 AI 工作流的开发者，以及重视数据自持、偏好本地引擎的自托管用户。不适合：期待开箱即用、零配置商用的团队，以及无法接受 alpha 阶段不确定性、或没有可用编码 agent 订阅的用户。

总体看，craft-anything 一个月 4.6 万星并非纯营销驱动：自研纯 Rust 逆向引擎、320 个 CLI/MCP 双态工具、近六千测试、严格 CI 与干净室合规设计，确实把"理解软件到重建软件"的后半程工程化了。它与 REA 这类分析工具是互补关系。但在它补齐行为级检查、让更多 agent 适配器真正实跑、并显著收敛 issue 之前，更稳妥的定位是"值得认真评估和技术尝鲜的新锐工具"，而非可直接承载关键业务的成熟产品。我会重点观察后续 release 质量和那 432 个 issue 的收敛速度，那才是判断它能否长跑的核心指标。

项目地址：https://github.com/storytold/craft-anything
