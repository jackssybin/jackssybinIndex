---
title: "AI 想动你的文件怎么办？OpenWorker 把审批、审计和沙箱写进了架构"
date: 2026-12-18T09:55:00+08:00
slug: openworker
description: "实测 andrewyng/openworker：2.38 万星的开源 AI 同事，包含 Python 桌面 Agent、Rust harness SDK 与 WorkerBots。详解硬底线、渐进授权、auto-approve 审查器、审计记录和 NVIDIA OpenShell 沙箱，并给出 macOS/Windows 桌面安装、源码后端、本地模型与 SDK 上手路径。隔离环境运行 CLI 0.3.4、server --check、本地 8799 服务与 token 鉴权对照；后端首轮 6030 passed/66 skipped/1 failed，唯一失败定位为 HOME 路径缩写断言差异，非授权逻辑问题，test_run_cli.py 随后 34 项全过；TypeScript SDK 32 项测试全过。未调用付费模型、未完成端到端会议纪要任务，桌面 App、OpenShell 和第三方连接器未安装复现。"
keywords: ["OpenWorker", "AI Agent", "权限管理", "OpenShell", "本地模型", "harness SDK", "Claude Code", "开源实测"]
categories: ["开源实测"]
tags: ["AI Agent", "开源", "实操", "安全", "本地模型"]
cover: "/images/openworker/official-how-it-works.png"
---

让 AI 读文件、跑命令、连接 Slack 和 GitHub 之后，真正让人睡不着的往往不是它不够聪明，而是它某次「自作主张」：改错文件、把目录写到工作区外，或者把网页里的恶意指令当成你的要求。

OpenWorker 值得看的地方就在这里。这个仓库目前约 2.38 万星、3379 个 fork，采用 MIT 协议。它把自己描述为「可治理的 AI 同事」：你可以带自己的云端或本地模型，让它做调研、写文档、审查代码、整理文件夹，同时决定哪些动作必须经过你批准。

我没有直接拿真实工作账号做试验，而是在隔离 HOME 和空工作区里跑了 CLI、本地服务、鉴权对照和测试套件。先说边界：这次没有调用付费模型，也没有完成「会议笔记生成 brief.md」的完整模型任务；桌面 App、OpenShell 沙箱和 Slack 等连接器没有安装复现。下面会把实际验证到的部分和官方能力分开讲。

## 一、先分清三个产品入口，别装错文档

![OpenWorker 官方工作流：用户提问，本地运行的 OpenWorker 选择模型并连接工具，再以聊天、Slack、Markdown、PDF 或图片返回结果](/images/openworker/official-how-it-works.png)

*上图来自仓库 docs/assets/how-it-works.png，是官方工作方式示意图，不是我本机截图。*

OpenWorker 仓库里其实有三条产品线，README 前半部分主要讲桌面 App，容易让人误以为 SDK 也是同一套实现。

![桌面 App、harness SDK 与 WorkerBots 三种入口对比](/images/openworker/01-architecture.png)

**桌面 App 面向日常办公。** 原生界面使用 React + Tauri，本地 agent server 是 Python，基于 aisuite，负责模型 provider、工具、连接器、MCP、记忆和定时任务。官方提供 macOS Apple Silicon 安装包，以及 Windows 10/11 x64 安装包。macOS 包经过签名和公证，Windows 包目前尚未完成代码签名，安装时 SmartScreen 可能提示。README 的显著位置没有提供 Linux 桌面下载；仓库虽有 `build_linux.sh`，也不能直接等同于官方已放出同等体验的 Linux 桌面版本。

**harness SDK 面向开发者。** 你可以用 TypeScript SDK 或 Rust SDK 把 agent loop、模型调用、工具、审批、流式事件和持久化会话嵌进自己的桌面、Web 或本地工具。它的核心是独立的 Rust 引擎。npm 上当前发布版本为 `0.1.0-beta.6`，仓库 `package.json` 显示 `0.1.0-beta.7`，仍在快速演进。

**WorkerBots 面向终端里的编码协作。** `workerbots` 用来启动项目团队，`workerbots solo` 则是直接的编码对话。它和桌面办公 App、SDK 也是不同入口。

所以，如果你只是想让 AI 整理资料，应看桌面安装和 Python server 文档；如果你想给自己的产品加 agent，应看 `harness/README.md`，不要照着桌面启动命令去找 Rust 引擎。

## 二、权限不是一个开关，而是四层控制

![OpenWorker 的四道治理控制：硬底线、渐进授权、自动审查、审计与沙箱](/images/openworker/02-governance.png)

这是我认为项目最有参考价值的部分。它没有把「安全」简化成一个只读模式，也没有把 auto-approve 宣传成无人值守万能开关。

第一层是硬底线。危险、不可逆的操作始终需要人来处理；即使进入某些绕过审批的模式，仍有一部分自我保护规则不会开放。源码的 `Mode` 枚举还区分了 `bypass-approvals` 与 `dangerously-bypass-approvals`，后者需要服务端显式参数，只适合一次性容器或测试机，不会出现在桌面模式选择器里。

第二层是渐进授权。默认模式 `interactive` 会逐次询问。一次批准可以进一步沉淀成常驻规则或配置允许清单，但这些授权应当可见、可撤销。讨论模式 `discuss` 只读，计划模式 `plan` 在只读基础上增加探索和规划契约，适合先让它把方案讲清楚。

第三层是 auto-approve 的审查模型。它用一个 reviewer model 判断原本需要批准的常规动作，可疑操作仍然交给人。源码注释写得很明确：reviewer 只能把「询问」变成「允许」，不能把「已阻止」变成允许；重复拒绝还会触发熔断，把控制权交还给人。每次审查都会多一次模型调用，这部分费用不能忽略。

![官方 Auto-approve 设置截图：启用后只是把自动批准入口加入模式选择器，Shadow evaluation 只记录模拟判断，不改变实际操作](/images/openworker/official-auto-approve-card.jpg)

*官方设置截图。勾选 Enable Auto-approve mode 后，还需要在模式选择器中切换；Shadow evaluation 可先观察 reviewer 会怎么判。*

第四层是审计和执行隔离。每次工具调用都会记录批准来源，是自动批准、用户批准还是拒绝，reviewer 的理由也会随会话保存。沙箱方面，Linux 或带 Docker Desktop 的 Mac 可以配置 NVIDIA OpenShell：每个 agent 一个容器，只挂载被授权的会话目录，网络使用允许清单，模型密钥和 connector token 不放进沙箱。命令即使被提示词注入控制，也只能接触盒子里的少量文件。macOS 还可使用系统自带沙箱，Windows 使用隐藏本地账户限制对用户 profile 的访问。

这里仍要保留两个疑问。其一，reviewer 的判断不是安全保证，硬规则和审计才是兜底；其二，SDK 的应用回调工具运行在应用自己的权限下，并不自动等于进入 OpenShell。官方架构图也明确把 application callbacks 和隔离的 shell/file tools 分开画。

## 三、本机最小实测：CLI、服务和 token 鉴权

我在服务器上用 Python 3.11.6 建了独立 `.venv`，按 CI 的方式安装：

```bash
python3.11 -m venv .venv
.venv/bin/pip install -e ".[messaging,dev,bedrock]"
```

安装完成后，CLI 能正常运行：

```text
$ openworker version
openworker 0.3.4

$ openworker machine status --json
version: 0.3.4
joined: false
sandbox.provider: direct
```

`joined: false` 表示这台机器没有加入任何远程控制器；`sandbox.provider: direct` 表示命令默认直接执行，而不是已经启用 OpenShell。这两个状态比「支持沙箱」这句话更值得在安装后亲自确认。

随后在隔离的 `/tmp/ow-home` 和空 `/tmp/ow-work` 下做服务检查：

```bash
python -m coworker.server.run \
  --cwd /tmp/ow-work --port 8799 --check
```

返回 `ok`。正式启动后，Uvicorn 只监听本机 `127.0.0.1:8799`。独立 server 会把本次启动的 token 写入用户状态目录的 `sidecar-8799.token`，Vite 开发服务器读取这个文件；请求受保护接口时使用 `X-OpenWorker-Token` 请求头。

我做了两组对照，没有打印 token：

| 请求 | 无 token | 带正确 token |
|---|---|---|
| `GET /v1/health` | 200，仅 `{"status":"ok"}` | 200，可返回工作区、模型等状态 |
| `GET /v1/sessions` | **401** | **200，`{"sessions":[]}`** |

这里有个容易误判的细节：`/v1/health` 在 `tokenless_paths` 里，无 token 返回最小健康状态是有意设计，不代表整个服务没有鉴权。继续检查 `/v1/sessions` 才能验证真正的访问控制。

## 四、测试结果与那个路径显示失败

后端测试命令与 CI 基本一致：

```bash
.venv/bin/pytest tests -q
```

首轮完整运行约 9 分 36 秒，结果为 **6030 passed、66 skipped、1 failed**。唯一失败是 `test_a_folder_request_is_asked_and_yes_gives_the_folder`。断言期待提示语里出现完整路径，实际输出把 `/root/...` 显示成了 `~/...`；同一测试中真正的目录授权返回值已经正确。

我用两组最小对照确认了原因：

```text
HOME=/root，TMPDIR 位于 /root 下：该用例失败
HOME=/tmp/ow-home，其余不变：同一用例通过
```

随后在 `HOME=/tmp/ow-home`、`TMPDIR=/tmp` 下重跑整个 `tests/test_run_cli.py`，**34 项全部通过**。为了排除单文件重跑的偶然性，我又在这一环境执行了一次完整测试，最终 **6031 passed、66 skipped、0 failed，退出码 0**，用时约 9 分 22 秒。首轮那个失败与 home 路径显示有关的判断由此得到进一步支持；它不是目录授权逻辑失效，也不是全量套件在所有机器上都必然出现的问题。

SDK 侧的验证更简单。进入 `harness/typescript-sdk`，执行 `npm ci && npm test`，TypeScript 构建成功，**32 项测试全部通过，0 失败、0 跳过**。这些测试覆盖配置、传输、输出、mailroom 等模块，但不等于真实模型端到端对话。

## 五、怎么安装和开始第一个任务

普通用户建议直接使用官方桌面安装包。打开后进入 **Settings → Models & Keys**，连接 OpenAI、Anthropic、Gemini、OpenRouter 等云服务，或者配置 Ollama、LM Studio、llama.cpp、vLLM 等本地服务。模型必须支持工具调用；只支持聊天的小模型未必能完成 agent 任务。

本地模型的地址因实现而异：Ollama 和 llama.cpp 常用 `http://localhost:11434` 与 `http://localhost:8080`，LM Studio 默认 `http://localhost:1234`，vLLM 默认 `http://localhost:8000`。具体以官方 `docs/local-servers.md` 和你的启动参数为准。

从源码运行桌面后端的官方步骤是：

```bash
git clone https://github.com/andrewyng/openworker
cd openworker
bash packaging/setup_dev_env.sh

.venv/bin/python -m coworker.server.run --cwd ~/some/project --port 8765
```

另开终端启动 Web UI：

```bash
cd surfaces/gui
npm install
npm run dev
```

如果要启动 Tauri 桌面壳，则在同一目录执行 `npm run tauri dev`。完整桌面开发还需要 Node 20+ 和 Rust 工具链。

第一个任务最好使用一份复制出来的会议笔记，不要直接授权整个 home。可以这样写：

```text
读取这个文件夹里的会议笔记，生成一页 brief.md，列出关键决策、
未决问题、下一步和负责人。不要修改原始笔记；写入 brief.md 前先问我。
```

然后逐项查看工具活动和批准请求。任务结束后打开 `brief.md`，核对决策是否有来源、下一步是否都有负责人。这个流程不需要连接 Slack、邮箱或 GitHub，能把变量控制在最小范围。

开发者安装 SDK：

```bash
npm install @openworkerai/harness-sdk
```

官方示例的核心顺序是 `Harness.start()` → `setModelProvider()` → `createAgent()` → `newSession()` → `session.run()`。真实模型调用需要你自己的密钥或本地 endpoint。也可以在自己的项目里运行：

```bash
npx @openworkerai/openworker-harness-builder --agent claude --project .
```

让 Claude Code、Codex 等编码工具读取经过版本匹配的 SDK 构建说明。

## 六、适合谁，以及先别急着期待什么

![官方 harness SDK 架构：TypeScript/Rust SDK 共用 Rust 运行时，应用回调与 OpenShell 隔离工具是两条不同执行路径](/images/openworker/official-sdk-architecture.png)

*来源：官方 `docs/harness/assets/architecture.svg`。*

**适合现在尝试的人**：已经在用多家模型、希望自带密钥的个人或小团队；想把文件、GitHub、Slack、邮件等工作流交给同一个 agent，但又要求批准记录和撤销能力的人；以及需要用 SDK 开发受控 agent 应用的开发者。

**需要再等等或先做小规模试点的情况**：只有 Linux 桌面需求且希望获得与 macOS/Windows 相同的一键安装体验；期待完全离线却选择云端模型和 SaaS 连接器；希望 auto-approve 后彻底无人值守；或者所在组织无法接受 beta 软件、额外模型审查费用和较长的测试/渲染时间。

还有一点容易被市场话术掩盖：local-first 指 agent loop、会话、connector token 和模型密钥主要留在本机，不等于所有数据都不出本机。你调用云端模型时，相关上下文会发给模型供应商；使用 Slack、GitHub、OAuth 服务时，数据也会经过对应服务。官方说明里仍有一个小型云服务负责连接器 OAuth 握手，只是可以不登录账号、改用自己创建的凭据。

## 结语

OpenWorker 的价值不只是「又一个能接多家模型的 AI 助手」。它把权限模式、审查器、审计、沙箱和无人值守审批收件箱放到了同一张架构图里，并且有 6000 多个后端测试和独立 Rust SDK 支撑。对想认真评估 agent 落地风险的团队，这些实现比演示视频更有参考意义。

我的建议是：先在一个无关紧要的小目录里跑通只读讨论或笔记整理，确认每一次批准和工具记录；需要自动化时再评估 shadow evaluation、OpenShell 和连接器权限。不要一开始就授权整个 home，也不要把 reviewer 的每次放行当成正确性证明。

项目地址：https://github.com/andrewyng/openworker
