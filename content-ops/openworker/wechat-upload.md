---
title: "AI 想动你的文件怎么办？OpenWorker 把审批、审计和沙箱写进了架构"
author: "jk"
digest: "2.38万星OpenWorker实测：CLI与本地服务鉴权对照，后端6030项通过、1项路径断言差异定位，SDK 32项全过；讲清审批、审计、OpenShell沙箱与安装边界。"
cover: "/root/jackssybinIndex/content-ops/openworker/covers/cover-ip.jpg"
source_url: "https://github.com/andrewyng/openworker"
theme: "lapis"
---

如果你也担心 AI 帮你整理文件夹、跑命令、回复 Slack 时自作主张，最让人不放心的是哪一刻？不是它答不上来，而是你发现它准备把导出目录写到工作区外，或者要运行一个刚从网页下载的脚本，而你已经点了好几次「允许」。

逐次批准吧，一次任务可能弹出几十次确认；全部放开吧，又等于把 home、SSH 密钥和浏览器登录态一起交给一段并不总是可靠的模型输出。OpenWorker 想解决的就是这个矛盾。它在 GitHub 上约 2.38 万星，MIT 开源，允许你带自己的模型密钥，也能接 Ollama 等本地模型。它把审批、审计和沙箱放进了核心架构，而不是事后补一个「危险操作请小心」的提示。

我在隔离环境跑了它的命令行、本地服务和测试。没有调用付费模型，也没有登录真实工作账号；这篇会把跑通的部分和没复现的部分说清楚。

![OpenWorker 官方工作流示意图](/root/jackssybinIndex/content-ops/openworker/media/01.png)

## 先别装错：它有三个入口

OpenWorker 不是单一桌面软件。

![桌面 App、Rust SDK 与 WorkerBots 三种入口](/root/jackssybinIndex/content-ops/openworker/media/02.png)

日常办公用桌面 App，界面是 React + Tauri，本地后端是 Python，基于 aisuite。官方提供 macOS 和 Windows 安装包，Windows 安装包暂未完成代码签名。README 没有给出同等的 Linux 桌面下载，Linux 用户不要把仓库里的构建脚本等同于官方桌面版。

想给自己的产品加 Agent，用 harness SDK。它是独立的 Rust 引擎，提供 TypeScript 和 Rust 接口，负责模型调用、工具、审批、流式事件和持久化会话。npm 当前发布版是 beta.6，仓库里是 beta.7，API 仍在变化。

还有 WorkerBots 终端，`workerbots` 启动项目团队，`workerbots solo` 用于直接编码对话。三条线的文档和启动方式不能混用。

它和 Claude Code、Codex 这类编码 Agent 也不是完全替代关系。WorkerBots 才直接面向编码协作；桌面 App 的重心是会议纪要、调研、文档、文件夹和跨工具任务。harness SDK 则更像一套让你自己做 Agent 产品的底座，而不是给终端用户直接聊天的成品。把它理解成「带审批后台的 AI 同事工作台」，比理解成另一个编程助手更准确。

## 自动批准，不等于关掉安全规则

OpenWorker 的权限设计分了几层。

![硬底线、渐进授权、自动审查、审计和沙箱](/root/jackssybinIndex/content-ops/openworker/media/03.png)

默认交互模式会逐次询问。你可以先从只读的 discuss 或 plan 模式开始，也可以把一次批准逐步沉淀成可见、可撤销的常驻规则。

危险和不可逆操作有硬底线，不能靠一句提示词绕过。auto-approve 则让一个 reviewer 模型先判断常规动作：能放行的放行，可疑的仍来问你。源码里有个关键限制，reviewer 只能把「询问」改成「允许」，不能把「已阻止」改成允许。每次审查还会多调用一次模型，产生额外费用。

![官方 auto-approve 设置截图](/root/jackssybinIndex/content-ops/openworker/media/04.jpg)

这里容易看错：勾选 Enable Auto-approve mode 只是让这个模式出现在选择器里，还要手动切换。想先观察它的判断，可以开 Shadow evaluation，只记录「本来会批准还是拒绝」，不改变你的实际操作。

审计会记录每次工具调用的批准来源。沙箱则是另一道墙：NVIDIA OpenShell 可以让每个 agent 运行在独立容器里，只挂载授权目录，只允许访问网络白名单，模型密钥和连接器 token 不进入容器。

但别因此理解成「所有工具都被隔离」。SDK 的应用回调仍运行在你自己的应用权限下。local-first 也不等于全离线，云端模型和 SaaS 连接器照样会收到相应数据。

## 我实际跑了什么

我用 Python 3.11 建了独立虚拟环境，按 CI 安装依赖，然后验证命令行：

```bash
openworker version
openworker machine status --json
```

实际版本是 0.3.4，机器状态显示尚未加入远程控制器，sandbox provider 是 direct，也就是命令默认直接执行，并未启用 OpenShell。

接着在空工作区启动本地 server。`--check` 返回 ok，正式运行后监听本机 8799 端口。独立 server 会生成 sidecar token，受保护接口要带 `X-OpenWorker-Token` 请求头。

我做了一个鉴权对照：

- `/v1/health` 无 token 也返回 200，但只有最小的 `{"status":"ok"}`。这是源码里的有意设计。
- `/v1/sessions` 无 token 返回 **401**，带正确 token 返回 **200**，会话列表为空。

所以，看到 health 接口不需要 token，不要误判成整个服务裸奔；真正的会话接口有鉴权。

## 测试 6030 项通过，唯一失败我查了原因

后端首轮全量测试跑了约 9 分 36 秒，结果是 **6030 passed、66 skipped、1 failed**。

失败出现在目录授权提示的断言里：测试期待完整 `/root/...` 路径，CLI 却把 `/root` 缩写成了 `~/...`。真正的授权返回值已经正确。

我把 HOME 换成 `/tmp/ow-home` 后，同一个用例通过；随后重跑整个 `test_run_cli.py`，**34 项全部通过**。这更像测试对 home 路径显示的假设不同，而不是批准逻辑坏了。我没有把它写成「全部绿灯」，也没有把这个红色失败直接定性成项目 bug。

SDK 那边执行 `npm ci && npm test`，构建成功，**32 项测试全部通过**。这些结果证明的是本地引擎和接口契约可运行，不代表真实模型已经完成了一次任务。

## 第一个任务，先整理一份会议笔记

第一次使用，建议只复制几份无关紧要的 Markdown 笔记，不要一上来授权整个 home，也先别连接邮箱和 Slack。

![桌面、源码后端和 SDK 三条上手路径](/root/jackssybinIndex/content-ops/openworker/media/05.png)

桌面用户在 Settings → Models & Keys 里配置模型，然后选择工作文件夹。模型要支持工具调用，只能聊天的小模型未必能完成 Agent 任务。接 Ollama、LM Studio、llama.cpp 或 vLLM 时，还要核对上下文长度和工具调用模板；服务能启动，不代表它一定能正确执行多步任务。第一次测试可以先不接外部账号，只给一个复制出来的小目录。

源码用户可以这样启动：

```bash
bash packaging/setup_dev_env.sh
.venv/bin/python -m coworker.server.run --cwd ~/some/project --port 8765
```

另开终端，在 `surfaces/gui` 里执行 `npm install && npm run dev`。要启动 Tauri 桌面壳，则用 `npm run tauri dev`。

第一个任务可以直接复制这段：

```text
读取这个文件夹里的会议笔记，生成一页 brief.md，列出关键决策、
未决问题、下一步和负责人。不要修改原始笔记；写入前先问我。
```

然后检查每次工具活动，最后打开 brief.md 核对内容。开发者则可以从 `npm install @openworkerai/harness-sdk` 开始，按 `Harness.start`、`setModelProvider`、`createAgent`、`newSession().run` 的顺序跑一个无工具 Agent。

## 谁适合，谁再等等

![官方 SDK 架构图](/root/jackssybinIndex/content-ops/openworker/media/06.png)

适合现在试的人，是需要多模型、自带密钥，又关心批准记录和权限边界的个人或小团队；以及想把 Agent 嵌进自己产品的开发者。

如果你只有 Linux 桌面需求、期待完全离线、希望 auto-approve 后彻底不管，或者无法接受 beta 版本和额外审查调用成本，建议先小规模观察。OpenShell、第三方连接器、Slack 委派、语音和真实模型任务，这次我都没有安装复现。

我的判断是：OpenWorker 最值得借鉴的不是又接了多少模型，而是把「AI 什么时候可以动手、谁批准的、事后怎么查」做成了产品的一部分。先在小目录里把这条链路跑顺，再考虑扩大权限，比一上来全自动稳妥得多。

点击文末「**阅读原文**」可直达 GitHub，下面也有纯文本地址。

https://github.com/andrewyng/openworker

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
点击「**阅读原文**」直达项目 GitHub，文末也有纯文本地址：
https://github.com/andrewyng/openworker

相关阅读：
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [30MB内存替代Chromium！这个开源Rust无头浏览器太香了](https://mp.weixin.qq.com/s/8CtFLrv-MO_ljIuRA4yJlw)
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [别再到处找 AI 赚钱项目了，这 5 个 GitHub 仓库才是真正的副业地图](https://mp.weixin.qq.com/s/GrcxJAVwfslAuzkB1Du_sA)
- [用了三个月 Claude Code，我终于装上了 ADHD 输出模式](https://mp.weixin.qq.com/s/pvpTovUEWocgSWsRlcXHbA)

> 实测声明：环境为 1.9GB 内存的无头 Linux，Python 3.11.6、Node 22、隔离 HOME 与空工作区。后端首轮 6030 passed、66 skipped、1 failed，失败经 HOME 对照定位为路径显示断言差异，test_run_cli.py 单独重跑 34 项全过；TypeScript SDK 32 项测试全过。未调用付费模型，未完成端到端 brief 生成，桌面 App、OpenShell、连接器和语音未复现。官方示意图与设置截图来自仓库，非本机桌面截图。
