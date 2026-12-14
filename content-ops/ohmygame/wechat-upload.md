---
title: "ohmygame 这个 6.3 千星开源工作室，让 Agent 写完游戏还自己试玩"
author: "jk"
digest: "6333星开源AI游戏工作室ohmygame实测：Agent写代码还亲自试玩，一块画布统管素材与发布。无头机bun装882包，523个测试全过、typecheck零错，17插件覆盖引擎到上架。"
cover: "/root/jackssybinIndex/content-ops/ohmygame/covers/cover-ip.jpg"
source_url: "https://github.com/WhiteTowerAI/ohmygame"
theme: "lapis"
---

如果你做过独立游戏，大概率被工具链折磨过：引擎里写逻辑、绘图软件出美术、DAW 剪音效、再开个剪辑工具做宣传片，最后还要租服务器搞联机和发布。一个想法到一个能发给朋友玩的链接，中间隔着五六个软件和一堆配置。

最近有个叫 ohmygame 的开源项目想把这条路砍掉。它的定位是「一个人的游戏工作室」：你用自然语言描述想做的游戏，Agent 负责写设计文档、做美术、写代码，还会自己上手试玩、发现问题自己修，最后发布成一个浏览器里直接能打开的链接。目前 6333 星、Apache-2.0 协议。我把它克隆到那台 1.9GB 内存的无头服务器上实跑了一遍，这篇讲讲它到底做到了什么。

![ohmygame 与传统独立游戏开发流程对比](/root/jackssybinIndex/content-ops/ohmygame/media/01.png)

## 先看真实成品：它做出来的游戏长什么样

在讲架构之前，先看官方仓库里三款真实成品，都是用 ohmygame 做出来的，不是概念图。

![用 ohmygame 做的岛屿建造游戏，等轴测 2.5D 海上工坊](/root/jackssybinIndex/content-ops/ohmygame/media/02.png)

这是一款岛屿建造经营游戏：等轴测俯视角，玩家用模块化浮块在热带浅海上拼出工坊，有资源栏、建造面板、船队出海和打捞系统，马卡龙配色，完成度已经接近商业休闲手游。

![用 ohmygame 做的卡牌构筑 Roguelike，蒸汽哥特题材战斗界面](/root/jackssybinIndex/content-ops/ohmygame/media/03.png)

这款是卡牌构筑 Roguelike，走的是蒸汽朋克加哥特奇幻的厚重路线：敌我对峙、敌人意图提示、手牌费用、格挡血量、牌库弃牌堆一应俱全，布局就是《杀戮尖塔》玩家熟悉的那一套。

![产品真实界面：左侧和 Agent 对话，右侧实时运行做好的 3D 游戏](/root/jackssybinIndex/content-ops/ohmygame/media/04.png)

这张是产品本体的截图，最能说明它的工作方式：左边对话区里，Agent 汇报它用 Three.js 搭了可玩版本、验证了「灯笼耗油、码头补油」的核心循环，还记录了这轮迭代花了 12 分 40 秒；右边画布上游戏已经在实时运行。设计、代码、素材、试玩全在一个窗口里。

## 它不是套壳聊天框，而是一个 18.6 万行的工程

![ohmygame 技术架构：守护进程、渲染端与 7 个子包](/root/jackssybinIndex/content-ops/ohmygame/media/05.png)

很多「AI 做游戏」工具本质是个 prompt 模板，但 ohmygame 是个正经的 TypeScript monorepo。我数了一下，src 目录有 18.6 万行生产代码，拆成 daemon 守护进程（303 个文件，跑 Agent 运行时、媒体生成、试玩校验和本地多人房间）、renderer 渲染端（288 个文件，对话面板和游戏画布）、shared 加 desktop 桌面壳，下面还挂着 7 个独立子包，包括浏览器游戏 SDK、多人房间服务和插件脚手架。

它用 bun 管理 882 个依赖、Vite 构建、Electron 打包成 Mac 和 Windows 桌面应用。一个关键设计是**它自己不内置模型**：你可以接 Claude Code、Codex、OpenCode，或者 40 多家模型服务商，用自己的密钥，不按次向 ohmygame 交费，密钥留在本机、提示词直接发给你选的服务商。反过来，它还能通过 MCP 把画布、媒体生成和试玩能力暴露给你自己的 Agent 调用。

## 核心差异：Agent 写完代码会亲自试玩

![ohmygame 对话驱动的六步制作闭环](/root/jackssybinIndex/content-ops/ohmygame/media/06.png)

普通 AI 代码生成器交付完代码就结束了，能不能跑得靠你自己测。ohmygame 把「试玩」做成了闭环里的固定一环：描述需求、出设计文档、生成图视频 3D 音频素材、写代码，然后 Agent 在实时预览里亲自上手玩，跑不通就回去修，确认没问题才发布。

多人联机这块也不用自己搭服务器。它底层用 Colyseus 的 WebSocket 房间，本地试玩时 daemon 直接在 loopback 端口起一个共享房间服务，支持 2 到 8 人，不需要云账号、公网后端，甚至不需要 STUN/TURN。发布成链接后，房间、玩家登录、存档、排行榜会一起上线。对想和朋友在线试玩、又不想碰运维的独立开发者，这点很实在。

## 无头服务器实测：523 个用例全过，类型检查零错误

![无头服务器实跑测试与类型检查结果](/root/jackssybinIndex/content-ops/ohmygame/media/07.png)

我习惯先跑测试再下结论。这台机器没装 bun，我先按官方要求装了 bun 1.4.5，`bun install --frozen-lockfile` 用 11.87 秒装完 882 个包。整个仓库有 385 个测试文件、14.3 万行测试代码——测试代码和生产代码量级接近，这在 AI 工具里相当少见。

受 1.9GB 内存限制，我没敢一次跑全量，而是挑了 access、agent、project、publish、plugin、canvas、media、multiplayer 等核心域的 16 个测试文件分三批跑：第一批 183 过 24 跳过、第二批 135 全过、第三批 205 过 1 跳过，**合计 523 个用例通过、0 失败**。另外 `bun run typecheck`（tsgo 全项目类型检查）退出码 0，没有类型错误。

中间有个真实的坑值得记下来：第一次跑 access 测试挂了 6 项，报找不到 `.runtime/preinstalled-plugins/index.json`。这不是代码 bug，而是源码运行前必须先执行 `bun run prepare:preinstalled-plugins` 生成预装插件产物；跑完这个准备步骤（生成 17 个插件、13 个技能）再测，11 项全绿。

这个小坑其实暴露了它的工程取向：插件不是运行时临时联网拉取，而是在构建期就以带 sha256 校验的 zip 形式固定在本地（我在 `.runtime/preinstalled-plugins/` 里看到了 `lock.sha256` 和每个插件的版本号）。好处是可复现、离线可用、供应链可审计——这也是它敢把 Godot、Unity 这种重量级集成做成预装插件的原因。对企业或对供应链敏感的团队，这种「锁定版本 + 哈希校验」的做法比运行时动态装插件安心不少。

## 17 个插件覆盖从制作到上架，以及谁该再等等

![ohmygame 预装插件分类与适用人群判断](/root/jackssybinIndex/content-ops/ohmygame/media/08.png)

它预装的 17 个插件分三类：引擎编辑器侧有 Godot、Unity、Unreal、Cocos Creator、Blender、Aseprite、Tiled；发布平台有微信小游戏、抖音小游戏、TapTap；AI 媒体服务有 MiniMax、Seedance、ElevenLabs、豆包语音、Tripo/Meshy 3D 等。插件和 Skill 都能自己扩展，Skill 可以教 Agent 某种像素风格或打击感规则。

**适合现在上手的**：想用自然语言做网页或多人小游戏的独立开发者；已经在用 Claude Code/Codex、想把分散的素材管线收进一个 App 的人；需要引擎和小游戏平台一体化工作流的团队；看重 Apache-2.0、能本地构建且源码版无遥测的人。

**建议再等等的**：项目还在 Beta，Windows 版没做代码签名，首次安装会弹 SmartScreen；Linux 和 Intel 芯片 Mac 版本仍在计划中；AI 出图出视频要自备密钥或靠每日免费额度；如果目标是 3A 级写实大作，这套符号化、轻量的路线本就不是为它设计的。

项目的 GitHub 地址我放在「阅读原文」，文末也贴了纯文本可复制。它最打动我的不是「AI 能写游戏代码」——这件事很多工具能做——而是它把试玩、素材、联机、发布这些写完代码之后的脏活也纳入了同一个闭环，让「一个人做完一款游戏」这件事离普通人近了一大步。

GitHub 项目地址（纯文本，可复制到浏览器打开）：
https://github.com/WhiteTowerAI/ohmygame

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
项目地址我放在了「**阅读原文**」，文末也贴了纯文本链接可复制：
https://github.com/WhiteTowerAI/ohmygame

相关阅读：
- [受够了 AI 画的「圆角方块垃圾图」？这个 3.1 万 star 的 Skill 让它出图第一次像设计师做的](https://mp.weixin.qq.com/s/zrdPmMWlXDrhVmPbWByLXQ)
- [30MB 内存替代 Chromium！这个开源 Rust 无头浏览器太香了](https://mp.weixin.qq.com/s/8CtFLrv-MO_ljIuRA4yJlw)
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [DeepSeek 官方出了 22 份接入指南，覆盖 Claude Code 到 Copilot，配置只要 3 分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)

> 实测声明：本文数据来自 GitHub API 与一台 1.9GB 无头 Linux 服务器的真实运行（bun 安装 882 包、16 个测试文件 523 用例全过、typecheck 退出码 0）；受内存限制未一次跑完全量 385 个测试文件，Electron 桌面 GUI、真实模型出图出视频、云端发布因需账号或密钥未复现，已在正文标注。案例图取自项目官方 docs/assets。
