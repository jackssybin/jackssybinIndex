---
title: "一个月涨到 1 万星：我把 Mika 的 42 万行 Kotlin 克隆下来，看手机 Agent 到底怎么自己点 App"
date: 2026-11-29T20:30:00+08:00
slug: mika
description: "本地克隆实测 Mika：一个月 10233 Star 的 Android on-device AI 智能体，在独立后台屏幕操作任意 App。42 万行 Kotlin、9731 个测试注解、三层安全护栏与 8 类评测，拆解它的感知-决策-行动闭环和真实边界。"
keywords: ["Mika", "手机Agent", "Android", "AI智能体", "无障碍", "computer use", "Kotlin", "MCP"]
categories: ["开源实测"]
tags: ["开源", "AI Agent", "Android", "手机自动化", "MCP"]
cover: "/images/mika/cover-zhihu.png"
related:
  - "/articles/2026/11/05/agent-desktop-computer-use"
  - "/articles/2026/10/27/openbot-local-multiagent-workspace"

---

电脑上的 computer use 你可能已经看腻了，但手机上真正能自己点开 App、刷群、下单、填表的开源智能体还很少见。这次读者让我看的 Mika，是一个 Android 上的 on-device AI 智能体：你说一句话，它在一个独立的后台屏幕里把整段任务做完，而你照常用自己的手机。它 10 月 29 日才创建，一个月左右拿到 10233 个 Star、2287 个 Fork，还冲上了 Trendshift Kotlin 日榜和周榜第一。

我把整个仓库克隆下来逐目录拆了一遍。这是我目前实测过体量最大的项目：全仓 2781 个 Kotlin 文件、42.4 万行代码，测试文件就有 1259 个。下面的结论都基于本地核验，不是照抄 README。

## 它和聊天机器人的本质区别

普通手机助手停留在「告诉你怎么做」：给你一段文案、一个建议，然后你自己跳到各个 App 手动操作。Mika 是执行体，它自己完成动作。

![聊天机器人与手机执行体的定位差异](/images/mika/01-positioning.png)

它最关键的设计是**独立后台屏幕**。Mika 在一个不占用你当前界面的后台屏幕上打开 App、点击、输入、滑动，主屏幕你可以继续刷视频或回消息，想看进度就点开小悬浮窗围观。这和那种必须停在前台、你只能干等的自动化脚本是两种体验。

另一个关键取舍是它**不依赖任何 App 的官方 API**，也不做逐应用的私有集成。它像人一样看屏幕：截图加 UI 树理解当前界面，找到对应按钮再操作。理论上手机里任何 App 和网页都能操作，内置的使用知识只是让热门应用走得更稳。

## 双模块架构：42 万行代码怎么拆

我统计了 Gradle 结构，工程只有两个主模块，但职责切得很干净。

![Gradle 双模块与原生 proot 沙箱架构](/images/mika/02-architecture.png)

`app` 模块有 1671 个 Kotlin 文件、约 27 万行，基于 Jetpack Compose，负责界面、无障碍服务、悬浮胶囊、前台服务和 12 种界面语言的资源。`core` 模块 1108 个文件、约 15.4 万行，是智能体内核：agent 决策、screen 屏幕理解、safety 安全护栏、learn 技能学习、mcp 协议、proactive 定时任务都在这里。

原生层让我有点意外：`app/src/main/cpp` 里有 mikarun.c，jniLibs 打了 libmikarun、libproot、libproot_loader 三个 arm64 动态库。借助 proot，它能为每个对话起一个隔离的 Linux 沙箱，在里面跑 Python、Node 和 shell 处理你发过去的文件，不需要 root。模型层反而很克制——Mika 自己不带模型，你填自己选择的服务商 key，或者用 ChatGPT、xAI、OpenRouter 账号登录，也可以接局域网里的 Ollama，前提是主模型支持 tool call。我核对了它的 provider 预设，国内的 DeepSeek、通义千问、Kimi、智谱、硅基流动、火山方舟、MiniMax、阶跃星辰、腾讯混元、百度千帆都在列，海外的 Anthropic、Gemini、OpenAI、xAI、Mistral、Groq、Cloudflare Workers AI 也齐了，自定义端点支持任意 OpenAI 兼容、Anthropic、Gemini 或 OpenAI Responses 协议。这种「模型可替换、智能体是自己的」设计，避免了被单一厂商锁死，也意味着 API 费用完全由你和模型商结算，项目方不经手。

## 感知—决策—行动的闭环，加上 78 份使用知识

![屏幕理解闭环与内置知识库](/images/mika/03-loop-knowledge.png)

它的工作循环分四步：先看屏幕，通过截图和 UI 树理解当前界面；然后模型按你的目标拆解动作序列；接着执行点击、输入、滑动或分享文本；最后用证据账本核对结果再决定下一步。

我数了 `core/src/main/resources/knowledge`，里面有 **49 个 App 和 29 个网站的纯文本使用知识**。App 覆盖微信、支付宝、淘宝、抖音、小红书、BOSS 直聘、美团、Netflix 这些国内外主流应用，网站覆盖 12306、携程、豆瓣、Gmail、Google Maps、GitHub 等。这些知识是纯文本格式，不会写代码的人也能贡献，这解释了为什么一个月能聚集 91 位贡献者。README 也明确说了：没列进去的应用照样能用，因为通用屏幕理解是底座，知识文件只是让熟门应用的路径更稳。

## 手机 Agent 的真正门槛是安全护栏

会点按钮不难，敢不敢把手机交给它才是产品成败。我特意把 `core/safety` 包翻了一遍，发现护栏是真写进代码的，分三层。

![gate、guard、verify 三层安全护栏](/images/mika/04-safety.png)

第一层 gate 确认门：ConfirmationGate 在花钱动作前强制询问，IrreversibleDetector 专门识别删除这类不可逆操作，支付、密码、验证码页面直接交还用户本人。第二层 guard 守卫：OffScreenGuard 约束后台屏幕边界，OperationGuards 用硬规则限制操作范围，Fingerprints 靠页面指纹识别风险界面。第三层 verify 核验：EvidenceLedger 给整条操作链路留证据账本，Grounding 要求模型结论必须有界面依据，AnswerSources 让回答带来源。

默认运行在 Ask 模式：只有下单、付款这类花钱动作才打断你确认，其余任务直接执行；信任度高了可以切 Autonomous 全自主模式。仓库里还有一个独立的 eval 目录，八类评测任务给我印象很深——barrier 测点赞关注这类社交动作的拦截，irreversible 测删除保护，impossible 专门喂「2 月 30 日的日历」这种不可能任务看它会不会拒答，memory 测记忆能不能跨会话生效，一共 88 个评测任务，分 train 和 test 两套，防止智能体把评测答案背下来。这种把「拒绝做不该做的事」也纳入自动化测试的做法，在同类项目里不多见。它还有个 learn 包，能把你纠正过的任务沉淀成技能，下次同样的场景走得更快更稳——也就是说它不是每次都从零推理，而是有自己的经验积累机制。

## 五种派活方式，还能被电脑上的 Agent 调用

![手机、浏览器、CLI、MCP 与飞书五个入口](/images/mika/05-entrances.png)

手机端可以按住说话，或者双击悬浮胶囊把当前屏幕发给它，问「这条怎么回」「记一下这个」。内置的桌面级浏览器保持登录态，你在正在看的网页上直接下指令，碰一下屏幕它就停。

开发者会更喜欢后面三个入口：电脑上的 AI 工具可以通过 CLI 加 Skill 把任务派给手机，连安装配置都能自动化；core 里的 McpServer 通过 MCP 暴露设备、任务和工具调用能力，Cursor、Claude Code 可以直接把它当成一个手机工具；`companions/mika-feishu` 是一个 Python 写的飞书配套组件，让你在飞书会话里远程派活。这意味着 Mika 不只是一个独立 App，而是可以被编进更大 Agent 工作流的一个「手机执行器」。

我还注意到几个体现成熟度的细节。一是定时和条件任务：你可以说「明早 9:40 和 10:00 各设一个闹钟」或者「每天早上 8 点查天气，只有会下雨才告诉我」，它在原对话里按时执行，不需要你守着。二是任务可以随时插话、中止和续跑：任务执行中你继续发消息补充或纠正，喊停之后它会汇报停在哪一步，说一句「继续」就能从断点接着干。三是语音输入用的是手机自带语音识别，没有系统识别能力时才回退到模型商的语音模型，能少传一份数据就少传一份。四是备份恢复能力，作品和配置可以导出再导入，换机不心疼。这些单点都不炫，但拼起来才是一个能日常托付的助手该有的样子。

## 工程可信度：近万个测试注解，CI 每次全量跑

![工程规模、评测证据与上手边界](/images/mika/06-evidence-limits.png)

我本地核验到的硬数字：2781 个 Kotlin 文件、42.4 万行代码；测试代码里有 **9731 个 @Test 注解、1259 个测试文件**；54 个 release、累计 11 万次下载、91 位贡献者。GitHub Actions 的 CI 配置我也看了，每次向 main 推送都会在 JDK 17 上跑完整的 `:core:test`，我查了最近的运行记录，main 分支多次都是 success。

需要诚实说明的是，我这台实测机器只有 1GB 内存、2 核，本地 Gradle 编译这 42 万行 Kotlin 极慢。我没有跳过测试，而是让它在后台完整跑完了 core 模块的过滤测试：Gradle BUILD SUCCESSFUL、退出码 0，耗时 1 小时 50 分，HelperLinkTest 加 9 个 repoTest（文档一致性、评测任务集、正则可移植性、包依赖、单入口、README 翻译与章节、记忆请求等）共 56 个用例全部通过、零失败。仓库级 9731 个 @Test 的全量结果，则以 main 分支 CI 每次 push 跑完整 `:core:test` 且近期多次 success 的公开记录为准——在这台小内存机器上完整复现近万用例不现实，但能本地跑通的部分我确实都跑了。

## 上手前必须知道的边界

机型方面，聊天、网页和文件功能要 Android 11 以上；真正操控 App 需要 Android 12 以上，官方推荐 Android 14，因为新版本后台屏幕有独立焦点，不会干扰你在主屏幕打字；Linux 沙箱只支持 arm64 设备。设置里有一个兼容性自检，12 项检查大约一分钟，不确定自己手机能不能跑可以先测。

合规方面要泼一盆冷水：自动操作第三方 App 和网站**可能违反对方的服务条款**，README 的 disclaimer 也明确让用户自行判断，重要任务建议留在 Ask 模式并人工核对。隐私模型上它没有自己的服务器，你说的话和屏幕内容只发给你配置的模型商，API key 和记忆在本机加密存储，更新检查只连 GitHub。另外它不带模型，你需要自备 key，且主模型必须支持工具调用，否则智能体跑不起来。

项目地址：[https://github.com/wangzan101/Mika](https://github.com/wangzan101/Mika)

一个月一万星的热度，表面看是「手机里养了个替身」的新鲜感，拆开代码才发现真正的壁垒在安全工程：近万个测试、三层护栏、专门测拒答的评测集、把支付和登录永远留给人。当手机 Agent 赛道开始拥挤时，决定谁能被长期托付的，不会是谁点按钮更快，而是谁在「不该点的时候停得住」。对想每天把重复手机操作交出去的人，Mika 至少在工程层面给出了一个认真、透明、可审计的答案，值得装一台备用机先试起来。
