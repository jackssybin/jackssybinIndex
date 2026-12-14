# 如何评价 6.3 千星开源项目 ohmygame：我在无头服务器跑了 523 个测试，看 AI 做游戏到底靠不靠谱

「用 AI 做游戏」这件事，过去一年的产品大多停留在两个极端：要么是套壳聊天框，让大模型吐一段代码然后让你自己去踩环境坑；要么是闭源 SaaS，按月收费、素材和项目都锁在别人的服务器上。WhiteTowerAI 开源的 ohmygame 想走第三条路：一个本地运行的「一人游戏工作室」，Agent 不只写代码，还负责设计、素材、试玩和发布。

我把它克隆到一台只有 1.9GB 内存、没有 GPU 的无头 Linux 服务器上实际跑了一遍。这篇文章不评价演示视频里的效果，只基于本地测试、类型检查和源码结构，谈它的工程完成度与适用边界。

## 一、它到底是什么

![ohmygame 与传统独立游戏开发流程的对比](/root/jackssybinIndex/content-ops/ohmygame/images/01-positioning.png)

ohmygame 是一个 Electron 桌面应用，采用 TypeScript monorepo 结构，Apache-2.0 协议，GitHub 6333 星、732 fork，2026 年 8 月创建，目前处于 Beta。它本身不内置模型，而是连接你本机已有的 Claude Code、Codex、OpenCode，或者 40 多家模型服务商，用你自己的 API 密钥，不按次向 ohmygame 交费。

核心交互是一块统一画布：你用自然语言描述游戏，Agent 在同一个工作区里完成设计文档、图片/视频/3D/音频素材、代码，实时预览运行，并在发布前自己试玩校验。成品可以发布成一个浏览器链接，多人房间、玩家登录、云存档和排行榜由它的服务一起承载。

## 二、先看真实产出，再谈能力

![ohmygame 出品的岛屿建造游戏实机画面](/root/jackssybinIndex/content-ops/ohmygame/images/cases/island-builder.png)

官方仓库给出了三款团队自制成品。第一款是岛屿建造经营，等轴测 2.5D 视角，包含资源经济、建造面板、船队出海和打捞循环，美术是完整统一的马卡龙休闲风格，不是临时拼贴的 demo 水平。

![ohmygame 出品的蒸汽哥特题材卡牌 Roguelike 战斗界面](/root/jackssybinIndex/content-ops/ohmygame/images/cases/deckbuilding-roguelike.png)

第二款是卡牌构筑 Roguelike，具备敌人意图、手牌费用、格挡、牌库弃牌堆等完整的 DBG 战斗要素，蒸汽朋克哥特美术风格贯穿卡牌、场景和 UI。第三款是互动电影方向的叙事作品。需要说明的是，这些是官方团队的作品，证明工具的能力上限，但普通用户用自然语言能达到几成效果，仍取决于模型能力和迭代次数，不能简单等同。

![ohmygame 产品界面：左侧对话迭代记录，右侧实时游戏画布](/root/jackssybinIndex/content-ops/ohmygame/images/cases/screenshot.png)

产品截图里更值得注意的是工作方式：对话区明确记录了每轮迭代的内容和耗时（例如首轮 12 分 40 秒搭出可玩版本、第二轮 5 分 52 秒加入新机制），右侧游戏同步运行。它把「Agent 做了什么、验证了什么」变成可追溯的工程记录，而不是黑盒。

## 三、工程底子：18.6 万行生产代码，测试代码量级接近

![ohmygame 的守护进程、渲染端与 7 个子包架构](/root/jackssybinIndex/content-ops/ohmygame/images/02-architecture.png)

拆开仓库看，src 下约 18.6 万行 TypeScript/TSX：daemon 守护进程 303 个文件，承载 Agent 运行时、访问控制、媒体生成、试玩校验和本地多人房间；renderer 288 个文件负责对话面板与游戏画布；shared 和 desktop 提供类型契约与 Electron 壳。另有 game-sdk、server、games、plugin-cli、plugin-ui 等 7 个独立子包。

测试规模是我比较意外的部分：385 个测试文件、约 14.3 万行测试代码，和生产代码量级接近。依赖管理用 bun，锁文件安装 882 个包，Vite 构建，Electron 打包。对一个 Beta 阶段的 AI 应用来说，这种测试密度说明团队把它当工程产品而非演示项目在维护。

## 四、无头服务器实测：523 个用例通过、零失败

![无头环境下的测试与类型检查证据](/root/jackssybinIndex/content-ops/ohmygame/images/04-test-evidence.png)

实测环境是 1.9GB 内存的无 GPU 服务器。先安装 bun 1.4.5，`bun install --frozen-lockfile` 用时 11.87 秒、882 个包安装成功。受内存限制，我没有一次性跑完全部 385 个测试文件，而是选取 access、agent、project、publish、plugin、asset-canvas、media、multiplayer、agent-runtime 等核心域的 16 个文件，分三批用 vitest 执行：第一批 183 通过/24 跳过，第二批 135 全过，第三批 205 通过/1 跳过，合计 523 个用例通过、0 失败。`bun run typecheck`（tsgo --noEmit）退出码为 0，全项目类型检查无错误。

过程中遇到一个真实的坑：首次运行 access 测试有 6 项失败，报错指向缺失 `.runtime/preinstalled-plugins/index.json`。排查后确认是源码运行的必要前置步骤未执行——需要先跑 `bun run prepare:preinstalled-plugins`，该步骤生成 17 个预装插件和 13 个预装技能的本地产物，之后同一测试文件 11 项全部通过。

这个设计背后是供应链考量：插件以带 sha256 锁的 zip 在构建期固定到本地，而不是运行时联网拉取，每个插件锁定明确版本。代价是文档需要把准备步骤讲清楚（我确实被绊了一下），收益是可复现、可离线、可审计。

## 五、Agent 闭环与多人联机的实现思路

![ohmygame 的六步制作闭环](/root/jackssybinIndex/content-ops/ohmygame/images/03-agent-loop.png)

它和普通 AI 代码生成器最大的区别，是把试玩做成闭环里的固定环节：描述需求、设计文档、素材生成、编码、试玩自检、发布，Agent 在实时预览里实际运行游戏，失败就回到上游修复。这对应到 daemon 里大量的 agent-runtime、checkpoints、transcript replay 模块——可回放的会话和检查点，是「自检」能成立的基础设施。

多人联机基于 Colyseus 的 WebSocket 房间。本地试玩时，daemon 在 loopback 端口起共享房间服务，支持 2 到 8 人，不需要云账号、公网后端或 STUN/TURN；规则通过游戏目录下的 server/rules.ts 声明，支持回合制、实时锁步、owner 房间等不同信任模型，文档对「浏览器端结果非服务端权威」这类安全边界也有明确说明，没有夸大。

## 六、插件生态与适用边界

![17 个预装插件的三类划分与选型建议](/root/jackssybinIndex/content-ops/ohmygame/images/05-plugins-verdict.png)

17 个预装插件分三类：Godot、Unity、Unreal、Cocos Creator、Blender、Aseprite、Tiled 等引擎与编辑器；微信小游戏、抖音小游戏、TapTap 等发布平台；MiniMax、Seedance、ElevenLabs、豆包语音、Tripo/Meshy 等 AI 媒体服务。另有 13 个 Skill 教 Agent 特定风格与技法，插件体系支持自行开发。

我的判断分两面。适合现在投入的，是想做网页游戏或轻量多人游戏的独立开发者、已经在使用 Claude Code/Codex 且希望统一素材管线的人、以及看重 Apache-2.0 和本地无遥测构建的小团队。需要谨慎的是：Beta 阶段 Windows 未代码签名会触发 SmartScreen，Linux 与 Intel Mac 版本仍在计划中，AI 生成能力依赖自备密钥或免费额度，而 3A 级写实项目本就不在它的目标射程内。

## 七、结论与未复现部分

ohmygame 真正值得关注的，不是「AI 写游戏代码」这个概念，而是它把试玩、素材、联机、发布、插件供应链这些写完代码之后的环节，都收进了一个有测试守护的工程闭环。523 个本地测试零失败和干净的类型检查，让它在同类产品里具备了少见的工程可信度。

需要诚实说明本次未覆盖的部分：受内存限制没有跑完全量 385 个测试文件；Electron 图形界面、真实模型出图出视频、云端发布都需要桌面环境、账号或 API 密钥，本次没有复现，结论基于本地守护进程、测试套件、类型检查与官方成品素材。如果你要评估它的完整创作体验，建议在受支持的 Mac/Windows 桌面环境、自备模型密钥后，亲自走一遍从对话到发布链接的完整流程。

#人工智能 #独立游戏 #AI编程 #开源项目 #游戏开发
