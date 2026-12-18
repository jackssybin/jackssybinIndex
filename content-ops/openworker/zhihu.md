# 如何评价 OpenWorker：一个把审批、审计和沙箱写进架构的开源 AI 同事

评价一个能操作文件和终端的 Agent，能力清单已经不是唯一指标。它如何限制权限、记录动作、处理无人值守时的批准请求，往往更决定它能不能进入真实工作流。约 2.38 万星的 OpenWorker 值得讨论，原因就在这里。

我在隔离 HOME 和空工作区运行了它的 CLI、本地 server 和测试。本文区分实际验证、源码/文档结论与没有复现的部分，不把一次健康检查说成完整 AI 任务。

## 它实际上包含三条产品线

![官方工作流示意图](/root/jackssybinIndex/content-ops/openworker/images/official-how-it-works.png)

OpenWorker 桌面 App 面向研究、写作、文件整理、代码审查和跨工具任务。React + Tauri 提供界面，Python 本地 agent server 基于 aisuite，负责模型、连接器、MCP、记忆和自动化。官方提供签名公证的 macOS 包与尚未完成代码签名的 Windows 包；README 未列出同等的 Linux 桌面下载。

harness SDK 是另一条线。它采用独立 Rust 引擎，通过 TypeScript 或 Rust SDK 向你的应用提供 agent loop、工具调用、审批、流式事件和持久化会话。npm 当前发布版为 0.1.0-beta.6，仓库为 beta.7，API 仍在演进。

WorkerBots 则面向终端里的项目团队和直接编码对话。把这三者混为一谈，容易在安装和阅读文档时走错路径。

![三种入口对比](/root/jackssybinIndex/content-ops/openworker/images/01-architecture.png)

## 治理设计比“支持自动批准”更值得关注

OpenWorker 的权限控制可以拆成四层。

第一，危险和不可逆操作有硬底线，某些自我保护规则不能被提示词或审批模式解除。源码还区分 bypass-approvals 与 dangerously-bypass-approvals，后者需要显式服务端参数，只面向一次性容器或测试机。

第二，默认交互模式逐次批准，一次批准可以逐步沉淀为可见、可撤销的常驻规则。discuss 是只读讨论，plan 增加规划契约，适合先审查方案。

第三，auto-approve 使用 reviewer model 审查原本需要人工批准的动作。它只能把 ask 变成 allow，不能把 blocked 变成 allow；重复拒绝会触发熔断。每次审查都是额外模型调用。Shadow evaluation 可以先记录 reviewer 的模拟判断而不改变实际操作。

![四层治理控制](/root/jackssybinIndex/content-ops/openworker/images/02-governance.png)

第四，审计记录工具调用及其批准来源，包括用户批准、自动批准、拒绝和 reviewer 理由。执行隔离方面，NVIDIA OpenShell 为每个 agent 提供一个容器，只挂载授权会话目录，限制网络白名单，并且不保存模型密钥或 connector token。macOS 和 Windows 也有各自的平台沙箱方案。

这里需要两个限定。reviewer 的判断不是正确性或安全性的保证，硬规则与审计才是兜底；SDK 的 application callbacks 拥有应用自身权限，并不都经过 OpenShell。local-first 也不等于离线，云端模型和第三方连接器仍会处理相应数据。

![官方 auto-approve 设置截图](/root/jackssybinIndex/content-ops/openworker/images/official-auto-approve-card.jpg)

## 最小实测：健康接口免 token，不代表会话接口无鉴权

我用 Python 3.11.6 建立独立虚拟环境并安装 `.[messaging,dev,bedrock]`。`openworker version` 返回 0.3.4；`machine status --json` 显示尚未加入远程控制器，sandbox provider 为 direct，即默认直接执行而非 OpenShell。

`python -m coworker.server.run --cwd /tmp/ow-work --port 8799 --check` 返回 ok。正式启动后，服务监听本机 8799，sidecar token 存储在隔离 HOME 的用户状态目录。

随后做了两组 HTTP 对照。`/v1/health` 无 token 返回 200 和最小的 `{"status":"ok"}`，这是 `tokenless_paths` 中的有意设计；`/v1/sessions` 无 token 返回 401，携带 `X-OpenWorker-Token` 后返回 200 和空会话列表。由此可见，不能仅凭 health 接口判断服务裸露，也不能因为有 token 文件就忽略其保存权限。

## 测试结果与一个路径显示差异

后端首轮完整 pytest 用时约 9 分 36 秒，结果为 6030 passed、66 skipped、1 failed。失败用例是目录授权提示中期待完整绝对路径，而 CLI 将 `/root/...` 显示成 `~/...`；授权数据结构本身已经返回正确结果。

对照实验显示，`HOME=/root` 时该用例失败，`HOME=/tmp/ow-home` 时通过。随后在后者环境重跑整个 `test_run_cli.py`，34 项全部通过。更合理的解释是测试对 home 缩写的假设与当前机器布局不同，而非目录授权逻辑失效。这个结论只针对该失败项，不能据此声称全量套件在所有环境无问题。

TypeScript SDK 在 `npm ci && npm test` 后构建成功，32 项测试全部通过。测试覆盖配置、传输、输出和 mailroom 等模块，不等于真实模型端到端运行。

## 上手成本和适用边界

桌面用户先配置云端或本地模型，再选择一个小型工作目录。本地模型可接 Ollama、LM Studio、llama.cpp、vLLM 等，但模型需要支持工具调用。源码后端要求 Python 3.10+，GUI 开发需要 Node 20+，Tauri 桌面壳还需要 Rust 工具链。

![三条上手路径](/root/jackssybinIndex/content-ops/openworker/images/03-quickstart.png)

第一个任务建议使用复制的会议笔记，并明确要求保留原文件、写入前询问。这样可以在不连接 Slack、邮箱和 GitHub 的情况下观察计划、工具调用、批准和产物。开发者则可从 npm 安装 harness SDK，按 Harness.start、setModelProvider、createAgent、newSession、run 的顺序构建无工具 Agent。

本次没有调用付费模型，因此没有生成完整 brief.md；也没有安装桌面 App、配置 OpenShell、验证 Slack 委派、语音或本地模型。这些都属于未复现范围，不能由 CLI 与 HTTP 检查替代。

![官方 SDK 架构](/root/jackssybinIndex/content-ops/openworker/images/official-sdk-architecture.png)

## 它在同类工具中的位置

Claude Code、Codex 等工具首先解决编码任务中的读写、测试和终端操作，OpenWorker 桌面端则把更多精力放在办公资料、研究和跨应用协作上；真正与编码团队直接对应的是 WorkerBots。Dify、LangGraph 一类框架更偏向让开发者编排模型流程，OpenWorker harness 的差异是把 agent loop、持久会话、审批、工具和恢复机制打包成 Rust 运行时。和普通聊天客户端相比，它又多了本地工具执行和权限层。

这种定位意味着它的竞争对手不只是某个 AI 客户端，还包括企业内部的 Agent 平台。个人用户是否需要这么重的治理层，取决于它实际接触多少文件和账号。如果只是让模型总结一段粘贴进来的文字，审批、审计和沙箱大概率属于过度配置；一旦让它直接操作工作目录、执行命令或读取 Slack，这些机制就有了实际价值。

## 结论

OpenWorker 适合三类需求：希望自带模型和密钥的个人或小团队；需要把文件、GitHub、Slack 等工作流纳入统一审批与审计的组织；以及想用 Rust/TypeScript SDK 开发受控 Agent 应用的开发者。

如果期待 Linux 一键桌面、完全离线、auto-approve 后彻底无人值守，或者不能接受 beta API 变动和额外 reviewer 调用成本，建议先做小规模试点。它最有价值的部分不是模型数量，而是把权限模式、审查、审计和隔离放进了同一套实现。评估时也应亲自检查工作区范围、sandbox 状态、连接器权限和每次工具记录，而不是把“可治理”三个字当成自动安全证明。

#AIAgent #开源项目 #OpenWorker #AI安全 #本地模型
