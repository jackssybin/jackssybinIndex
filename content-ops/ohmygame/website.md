---
title: "ohmygame 实测：6.3 千星开源「一人游戏工作室」，我在无头服务器跑了 523 个测试看它靠不靠谱"
date: 2026-12-15T04:50:00+08:00
slug: ohmygame
description: "实测 WhiteTowerAI/ohmygame：一个用自然语言驱动的开源 AI 游戏工作室（Electron + TypeScript monorepo，Apache-2.0，6333 星）。Agent 负责设计文档、美术、代码并亲自试玩，画布统一管理图片/视频/3D/音频，一键发布带多人房间、存档、排行榜的浏览器链接。在 1.9GB 无头服务器用 bun 安装 882 包，分批跑核心 16 个测试文件 523 用例全过、typecheck 零错误，记录 preinstalled-plugins 构建前置坑；Electron GUI、真实模型生成与云端发布因需账号/密钥未复现，如实标注边界。"
keywords: ["ohmygame", "AI游戏开发", "Agent Skill", "Electron", "TypeScript", "开源实测", "独立游戏", "Claude Code"]
categories: ["开源实测"]
tags: ["开源", "AI游戏", "Agent", "实操", "TypeScript", "Electron"]
cover: "/images/ohmygame/01-positioning.png"
---

独立游戏开发最劝退人的往往不是创意，而是工具链：引擎里写逻辑、绘图软件出美术、DAW 处理音效、剪辑工具做宣传片，临发布还要自己研究服务器、联机和部署。一个想法到一个能发给朋友点开就玩的链接，中间隔着五六个软件和大量胶水工作。

ohmygame（WhiteTowerAI/ohmygame）想把这条路压缩成一次对话。它把自己定义为「用 AI 做游戏的开源工作室」：你描述想要的游戏，Agent 起草设计文档、生成美术和音频、编写代码，在实时预览里亲自试玩，跑不通就自己修，最后发布成一个浏览器可玩的链接，多人房间、登录、存档和排行榜一并上线。项目目前 6333 星、732 fork、Apache-2.0 协议，主语言 TypeScript，仍处于 Beta。

我把它克隆到那台只有 1.9GB 内存、没有 GPU 的无头服务器上实跑了一遍。这篇不讲营销话术，只回答三个问题：它的工程底子是不是真的、在低配机器上能验证到什么程度、以及什么人现在就该用。

## 一、先看真实成品，而不是 README 渲染图

判断一个「AI 做游戏」工具，最直接的办法是看它实际产出的游戏。官方仓库的 docs/assets 里放了团队用 ohmygame 做的三款成品，我把动画 webp 抽成静态帧逐一查看。

![用 ohmygame 做的岛屿建造游戏，等轴测 2.5D 海上浮动工坊](/images/ohmygame/cases/island-builder.png)

第一款是岛屿建造经营：等轴测 2.5D 视角，玩家用模块化浮块在热带浅海上拼出工作平台，有完整的资源栏、工坊建造面板、船队出海和打捞循环，马卡龙配色、圆角哑光质感，完成度接近商业休闲手游。

![用 ohmygame 做的卡牌构筑 Roguelike，蒸汽哥特题材的战斗界面](/images/ohmygame/cases/deckbuilding-roguelike.png)

第二款是卡牌构筑 Roguelike，走蒸汽朋克哥特路线：敌我对峙、敌人下回合意图提示、手牌费用与格挡血量、牌库弃牌堆、结束回合按钮，是《杀戮尖塔》玩家一眼能看懂的标准布局，卡牌和场景的美术风格高度统一。

![ohmygame 产品界面：左侧 Agent 对话，右侧实时运行的 3D 游戏画布](/images/ohmygame/cases/screenshot.png)

第三张是产品本体截图，最能说明工作方式。左侧对话区记录了两轮迭代：第一轮 Agent 用 Three.js 搭出可玩版本并验证「灯笼耗油、码头补油」的核心循环，标注耗时 12 分 40 秒；第二轮加入萤火虫补充灯油机制，试玩确认能提前 40 秒达成目标。右侧画布上，那只围红围巾的小狐狸和黄昏渔村已经在实时运行。设计、代码、素材、试玩同处一个窗口，这是它和「聊天框 + 一堆外部工具」方案最直观的区别。

## 二、不是套壳聊天框：18.6 万行 TypeScript 的 monorepo

![ohmygame 技术架构：守护进程、渲染端与 7 个子包](/images/ohmygame/02-architecture.png)

很多 AI 游戏工具本质是 prompt 模板加厂商 API 转发，ohmygame 则是一个体量扎实的工程。我统计了 src 目录：生产代码约 18.6 万行 TypeScript/TSX，共 739 个文件，拆成三个部分——daemon 守护进程 303 个文件，承载 Agent 运行时、访问令牌、媒体生成、试玩校验和本地多人房间；renderer 渲染端 288 个文件，负责对话面板、游戏画布和设计/代码/素材标签页；shared 与 desktop 共 146 个文件，放跨进程类型契约和 Electron 桌面壳。

仓库根下还有 7 个独立子包：game-sdk 是游戏的浏览器 SDK，server 是多人房间服务，games 放内置联机规则，plugin-cli、plugin-ui、create-ohmygame-plugin 和 plugin-examples 构成完整的插件开发体系。工具链上用 bun 管理 882 个依赖、Vite 负责构建、Electron 打包 Mac/Windows 桌面应用。

一个关键的架构选择是**不内置模型**。首次启动时你可以连接本机已有的 Claude Code、Codex、OpenCode，也可以接入 40 多家模型服务商，用自己的密钥，ohmygame 不按次收费。密钥留在本机、提示词直接发往你选的服务商；源码构建版本默认不发送任何遥测。反过来，它还提供 MCP server，让你在自己的 Agent 里调用 ohmygame 的画布、媒体生成和试玩能力，能力是双向开放的。

## 三、核心差异：把「试玩」做成 Agent 闭环的固定一环

![ohmygame 对话驱动的六步制作闭环](/images/ohmygame/03-agent-loop.png)

普通 AI 代码生成器交付完代码就结束，能不能跑全靠你自己测。ohmygame 的六步闭环——描述需求、设计文档、生成素材、编写代码、试玩自检、发布链接——把验证内置进了流程：Agent 会在实时预览里真正运行游戏、上手操作，发现问题再回到对应步骤修复，而不是把未经检验的代码丢给用户。

多人联机是另一个容易被低估的点。它底层采用 Colyseus 的 WebSocket 房间方案，本地试玩时 daemon 直接在 loopback 端口（默认 43139，被占用则取空闲端口）启动一个共享房间服务，支持 2 到 8 人，整个过程不需要云账号、公网后端、信令服务器，也不需要 STUN/TURN。规则层面提供 gomoku、stones、arena、roam、custom、owner 等适配器，自定义规则通过游戏目录下的 server/rules.ts 声明，daemon 在 worker 里读取模式、座位数和 tick，十秒内加载失败就放弃，隔离性做得比较克制。发布之后，房间、玩家登录、云存档和排行榜随链接一起上线，省掉了独立开发者最头疼的运维部分。

## 四、无头服务器实测：523 个用例全过，类型检查零错误

![无头服务器实跑的测试与类型检查证据](/images/ohmygame/04-test-evidence.png)

我习惯先跑测试再下结论。这台机器原本没有 bun，先按 README 要求安装 bun 1.4.5，随后 `bun install --frozen-lockfile` 在 11.87 秒内装完 882 个依赖包，锁文件安装一次成功。仓库测试规模很大：385 个测试文件、约 14.3 万行测试代码，测试代码和生产代码量级接近，这在 AI 应用里相当少见，也是它能在 Beta 阶段快速迭代的底气。

受 1.9GB 内存限制，全量 385 个文件一次性跑有 OOM 风险，我改为按核心域分批，用 vitest 跑了 16 个代表性测试文件，覆盖 access（守护进程访问控制）、agent（Agent 主逻辑、提示词、错误处理）、project、publish、plugin、asset-canvas、media、multiplayer、agent-runtime 等模块。三批结果分别是 183 通过/24 跳过、135 全过、205 通过/1 跳过，**合计 523 个用例通过、0 失败**。另外 `bun run typecheck`（底层是 tsgo --noEmit）退出码为 0，全项目类型检查无错误。

过程中踩到一个真实的坑：首次直接跑 access.test.ts 时有 6 个用例失败，报 `ENOENT: .runtime/preinstalled-plugins/index.json`。排查后确认这不是代码缺陷，而是源码运行的前置步骤——必须先执行 `bun run prepare:preinstalled-plugins` 生成预装插件产物。该步骤最终输出「Prepared 17 preinstalled Plugins / 13 preinstalled Skills」，再跑同一测试文件即 11/11 全绿。

这个坑也暴露了它的供应链设计：插件不是运行时联网拉取，而是在构建期以带 `lock.sha256` 校验的 zip 固定到本地 `.runtime` 目录，每个插件都锁定版本（如 godot 1.0.4、douyin-minigame 0.1.2）。好处是可复现、可离线、可审计，对供应链敏感的团队比动态安装方案更安心。

## 五、17 个插件覆盖制作到上架，以及适用边界

![ohmygame 预装插件三类划分与适用人群判断](/images/ohmygame/05-plugins-verdict.png)

17 个预装插件分三类。引擎与编辑器侧 7 个：Godot、Unity、Unreal Engine、Cocos Creator、Blender、Aseprite、Tiled，覆盖主流引擎、3D 建模、像素画和 2D 地图编辑；发布平台 3 个：微信小游戏、抖音小游戏、TapTap Maker，直接对接国内分发渠道；AI 媒体服务 7 个：MiniMax、Seedance、ElevenLabs、豆包语音（含 69 个音色的语音合成 3.0）、Tripo/Meshy 3D、PixelLab 等。除此之外还有 13 个预装 Skill，用来教 Agent 特定的像素风格、打击感等一类做法，插件和 Skill 都支持从 GitHub、文件夹或 ZIP 自行扩展。

**适合现在上手的人**：想用自然语言做网页或多人小游戏的独立开发者；已经在用 Claude Code/Codex、希望把分散的美术音频素材管线收进一个 App 的人；需要引擎工具与小游戏发布平台一体化工作流的小团队；看重 Apache-2.0 许可、要求本地构建且源码版无遥测的团队。

**建议再等等的情况**：项目仍在 Beta，Windows 版未做代码签名，首次安装会弹 SmartScreen 警告；Linux 和 Intel 芯片 Mac 版本还在计划中，目前官方只提供 Apple 芯片 Mac 和 Windows x64；AI 出图、出视频需要自备服务商密钥，或依赖免费云模型的每日额度；如果目标是 3A 级写实大作，这套轻量、符号化、以网页游戏见长的路线本就不是为它设计的。

## 结语

ohmygame 最有价值的地方，不是「AI 能写游戏代码」——这件事已经不新鲜——而是它把写完代码之后的脏活也纳入了同一个闭环：Agent 自己试玩、所有素材进同一块画布、多人房间和发布链接免运维、插件以哈希锁定保证可复现。配合 14 万行测试和干净的类型检查，它更像一个认真的工程产品，而非演示玩具。

我没有复现的部分也如实说明：受内存限制未一次跑完全量 385 个测试文件；Electron 桌面 GUI、真实模型出图出视频、云端发布都需要图形环境、账号或 API 密钥，本次未覆盖，结论基于本地代码引擎、测试套件、类型检查与官方成品素材。对想验证它完整创作链路的读者，建议在 Mac/Windows 桌面环境、自备模型密钥后亲自走一遍六步闭环。

## 八、还有两个容易被忽略的生态设计

第一个是社区画廊。它不是孤立的单机工具，发布的游戏会进入 Community，首页按本周游玩量排序展示社区热门作品，支持最新、最多浏览、最多点赞几种排序和关键词搜索。我查看社区页面截图时注意到，作品类型已经覆盖射击、海岛建造、卡牌、动作 RPG、体育、3D 物理等多个品类，这种「做完就能被陌生人玩到」的正反馈，对坚持日更的独立开发者是很实际的激励。

第二个是模板与迁移机制。CHANGELOG 显示它在持续补充开箱模板（如 Operation Ironhold、Voxel Vanguard），并且内置了多套媒体服务的迁移演练脚本——仓库 scripts 里能看到 minimax、doubao、elevenlabs、seedance、3D 模型等专门的 migration rehearsal 与 inspect 脚本。这意味着当某个媒体服务商调价或关停时，项目方会先用可重复执行的演练验证资产迁移，而不是让用户的历史项目直接失效。对一个把图、视频、3D、音频都托管在第三方模型上的工作室型应用来说，这种对供应商锁定风险的提前对冲，是成熟度的体现，也值得选型时重点考察。

项目地址：https://github.com/WhiteTowerAI/ohmygame
