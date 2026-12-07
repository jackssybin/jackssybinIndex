---
title: "港大实验室把教育游戏做成了 AI 训练场：我在无头服务器让 agent 学会开滑翔机，策略 3:0 完胜随机"
date: 2026-12-07T12:50:00+08:00
slug: game-anything
description: "实操任务稿：在无头服务器实测港大 HKUDS 开源的教育游戏框架 Game-Anything（972 星、MIT、上线仅一天）。不碰任何 LLM，用官方 agent-api 客户端驱动滑翔机游戏跑通完整 episode，再用 ga arena 做对照实验——懂飞行力学的 informed 策略同种子 3 局全胜、随机策略 0 胜。完整记录 node 393 用例与 Python 54 测试双语言验证、chromium headless shell 与完整版差异、gymnasium 依赖等真实踩坑，并标注一天龄项目的能力边界。"
keywords: ["Game-Anything", "HKUDS", "强化学习", "Agent训练", "教育游戏", "Q-learning", "PPO", "开源实测"]
categories: ["开源实测"]
tags: ["开源", "强化学习", "Agent", "教育游戏", "实操", "Python"]
cover: "/images/game-anything/cover-zhihu.png"
---

先说我做了什么、结果如何。Game-Anything 是香港大学数据智能实验室 HKUDS 在 2026 年 12 月 6 日开源的一个教育游戏框架，核心理念是"把任意知识做成游戏，而且人和 AI agent 在同一套规则、种子、奖励下玩"。我实测时它刚上线约一天、972 个 Star。我没有配置任何大模型，就在一台无显示器的服务器上，用它的官方 agent-api 客户端驱动一个滑翔机游戏跑通了完整的训练交互，再做了一个对照实验：**一个内置飞行力学知识的策略，在三个固定种子上 3 局全胜（胜率 100%），而不看观测的随机策略 0 胜（胜率 0%）**。同时我跑通了它的双语言测试体系——Node 侧 393 个纯逻辑用例 392 过、1 平台跳过，Python 侧 54 个测试全绿，包括多智能体接口。如果你只想判断它是不是又一个"AI 生成小游戏"玩具，看这一段加文末边界即可；想复现 agent 训练链路，跟第二到四节走。

先讲清楚为什么这个项目值得认真测。市面上的 AI 生成游戏大多是一次性产物：提示词进去、一个网页游戏出来，规则散落在脚本里，没法复现、也没有标准化的观测和动作接口，agent 根本接不进去。普通的教育网页游戏则是"人能玩、agent 无关"，奖励逻辑不对外暴露。Game-Anything 的差异在于，它把游戏变成了一个标准的强化学习环境：每个游戏用 `ga.json` 声明观测空间、动作空间、难度和种子划分，同一份模拟代码既在浏览器里给人玩，又在无头环境里给 agent 训练，`reset`、`step`、`reward` 完全一致。这意味着"玩中学"第一次有了可量化、可回归测试的工程底座。

## 一、环境与这次的最小任务

![三种教育游戏路线对比](/images/game-anything/01-positioning.png)

先说清运行环境（证据①），不拿读者的环境冒充我的：

- 系统：OpenCloudOS 9.4 无头服务器（无显示器），Node v22.22.0（项目要求 >=20.10）、Python 3.14.9（用 uv 建虚拟环境，要求 >=3.10）
- 项目：JavaScript ESM 为主，harness 净代码约 437 个 `.mjs`、6.7 万行，外加 Python 双语言 SDK；16 个上线教育游戏、116 个 Node 测试文件、34 个 agent 技能
- 为腾磁盘，先清掉了上一个项目 7.8GB 的编译产物，`npm ci` 一次成功、依赖审计 0 漏洞

我定义的**最小任务**（成功标准可客观验证）有三层：第一，跑通不依赖浏览器的纯逻辑 Node 测试；第二，装上无头浏览器跑通浏览器相关测试和 Python 测试；第三，也是最关键的，用官方 agent-api 客户端真实驱动一个游戏环境跑完整个 episode，并用 `ga arena` 做策略对照实验。全程不 mock、不配置任何 LLM——因为我要验证的是"环境与训练链路"这个确定性内核，而 AI 自动生成游戏属于另一条需要模型的路径，会在边界里明确标注未测。

## 二、完整实操：依赖踩坑链与诚实的 doctor

![无头环境的依赖踩坑链](/images/game-anything/02-env-pitfalls.png)

这个项目自带一个 `ga doctor` 自检命令，是我用过的同类项目里相当诚实的一个。它的输出把不同性质的问题分得很清楚：Headless runtime 显示 PASS，但 Playwright Chromium 明确报"Browser failed to start"，并给出安装命令；同时把 codex、claude、workbuddy、gemini 四个 AI 模型宿主统一标为 not configured——这是"我没配"而不是"出错了"，两者没有混为一谈。

我的踩坑链有四个，全部保留第一次失败：

**第一个坑：浏览器二进制缺失。** 我一开始为了省空间，用 `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1` 跳过浏览器装 npm 包，结果全量测试首跑直接 `ERR_TEST_FAILURE`，报找不到 chrome-headless-shell。补装 `playwright install chromium --only-shell` 后，系统提示"OS 非官方支持，下载 ubuntu24.04 回退构建"——这是个需要记录的真实环境差异。

**第二个坑：headless shell 和完整 chromium 是两套东西。** Node 侧测试用精简 headless shell 就能跑，但我跑 Python 测试套件时首跑 25 过 1 失败，失败的 `test_browser_launch_and_real_page` 要的是完整 chromium（路径是 `chromium-1255/chrome-linux64/chrome` 而不是 headless shell）。再装一次完整版后转绿。这个区别很容易让人误以为"我明明装过浏览器了为什么还报错"。

**第三个坑：Python agent-api 的额外依赖。** 跑多智能体适配测试时报 `No module named 'gymnasium'`。看 pyproject 才知道 gymnasium 是通过 `multiagent` extra（pettingzoo）传递进来的，需要 `uv pip install -e 'harness/agent-api/python[multiagent,verifiers]'`，装完 16 个测试全过。

**第四个不是报错，是资源认知。** 纯逻辑测试里有个 record 测试要做真实 webm 视频编码，单个用例耗时 164 秒，第一次看还以为卡死了，其实是正常的重测试。

## 三、端到端：让 agent 通过 API 真的玩一局

![用官方客户端驱动滑翔机游戏](/images/game-anything/03-e2e-agent.png)

我选了 `games/glider`（滑翔机竞速"Glide Home"）作为深验对象，它教的是真实的滑翔知识：怎么读气流、在上升气流里盘旋不失速、根据 MacCready 速度理论在热气流间选择速度。我写了一个约 60 行的脚本，直接用官方 `connectStdio` 客户端，真实 spawn 一个 `ga env` 子进程，通过 JSON Lines 通信，全程无 mock，分四步：

1. **describe**：环境返回动作空间，共 5 个动作——`wait`、`faster`、`slower`、`steeper`（更陡盘旋）、`shallower`（改平缓）。
2. **reset**：用固定种子 `reset({seed: 42})` 重置，保证每次运行可复现，返回任务和初始观测。
3. **循环 step**：每步先 `legal()` 取当前合法动作，再 `step(action)` 推进，环境返回新观测、奖励和是否结束。我连走 60 步。
4. **观测验证**：拿到的观测包含 8 个真实物理字段——day、phase、distance、altitude（高度）、agl（离地高度）、airspeed（空速）、target、bank（倾斜角），断言至少玩了若干步，输出 E2E_OK。

这一步证明的是协议链路完全打通：环境声明、种子重置、合法动作校验、步进、物理观测，整条强化学习标准接口在无头环境真实可用，而不是文档里的示意图。

## 四、对照实验：为什么 3:0 是硬证据

![arena 策略对照实验](/images/game-anything/04-arena-control.png)

单跑通一局只能说明"能玩"，不能说明"环境的奖励设计是对的"。所以我用项目自带的 `ga arena` 做了一个受控对照，在相同的三个种子（1、2、3）上分别评估两个策略：

- **informed 规则策略**：游戏自带，把 MacCready 速度-to-fly 理论和 FAA-H-8083-13 滑翔飞行手册的规则编码成决策——在上升气流中盘旋、在下沉区加速、低于失速速度时改平。结果 **3 局全胜，胜率 1.0**。
- **random 随机基线**：不读任何观测，随机选动作。结果 **0 胜，胜率 0.0**（置信区间上界 0.56）。而且这个随机策略是 Python 写的，直接和 JS 策略同场竞技，验证了双语言 SDK 的对等性。

为什么这个 100% 对 0% 的悬殊结果是硬证据？因为如果随机乱按也能赢，就说明环境的奖励信号失效了——它没有在奖励"正确的知识"。而懂飞行力学的策略完胜、随机策略完败，恰恰证明这套模拟的规则和奖励确实在区分决策质量。这正是一个教育游戏"可训练性"的工程验证：agent 真的需要学会领域知识才能拿到高分。官方 README 里还有更完整的例子：一个表格型 Q-learning agent 在市场游戏上，练 3 局时 64 个未见关卡胜率为 0，练到 1536 局后胜率升到 89%，而随机策略始终停在 3%。

## 五、踩坑、安全与边界

![实测产出与诚实边界](/images/game-anything/06-evidence-limits.png)

把边界讲清楚（证据⑥），不把一天龄项目包装成成熟产品：

- **项目极年轻**：实测时上线约一天，0 个 GitHub release（通过 npm 包 game-anything 0.1.1 和 GameHub 分发），仅 2 位贡献者。虽然有港大学术背书、CI 完备，但长期维护仍需观察。
- **测试没有全量分片跑**：116 个 Node 测试文件里 53 个依赖浏览器，我完整跑了 63 个纯逻辑文件（393 用例）加浏览器抽样，没有按 CI 那样做 4-shard 全量，资源和时间所限。
- **LLM 路径未测**：四个模型宿主都没配置，所以"用自然语言需求自动生成游戏""LLM 策略"这类核心宣传能力我没有验证，本文结论只覆盖确定性的环境与训练内核。
- **只深验了一个游戏**：16 个游戏里我深度驱动了 glider 一个 agent 环境，其余靠测试套件覆盖，没逐个 arena。
- **回退构建风险**：playwright 用的是 OpenCloudOS 上的 Ubuntu 回退包，不是官方支持的操作系统组合，极端情况下可能有兼容差异。
- **学习效果本身无法本地证明**：我能证明工程链路和奖励信号有效，但"学生玩了是否真的掌握知识"属于教育实证，需要真人实验，不在本地实测范围。
- 仓库约 310MB，含大量游戏素材和 GIF，体积偏大。

## 六、关键原理：五层结构与双语言 SDK

![五层架构与 agent 训练机制](/images/game-anything/05-architecture.png)

理解了前面的现象，架构就清晰了。它是一个给 AI 编程工具用的 harness，分五层：Skills 是 34 个覆盖设计、美术、音频、本地化、QA、发布的工作室手册技能；`ga` CLI 负责创建、校验、打包、训练；Kits 提供风格包、题材模板和引擎模板；Agent API 提供 JavaScript 和 Python 两套客户端；GameHub 是游玩和分享平台。

最关键的设计是"一套模拟、两种玩家"。游戏在 `ga.json` 里声明观测、动作、难度和种子划分，`reset` 启动固定种子任务，`step` 应用合法动作并返回观测与奖励。浏览器里给人玩的代码和无头环境给 agent 训练的代码是同一份，从根上消除了"训练环境"和"真实游戏"的规则偏差。配套的工程方法也很专业：`arena` 用固定种子做公平评估，`window` 专门找胜率落在 20%–80% 的有效难度区间（太简单或太难都不适合训练），`evolve` 用互相隔离的训练任务和选择任务迭代策略，防止 agent 背题；held-out 留出任务则用来检验真实泛化能力。基线策略覆盖 random、greedy、Q-learning 和 PPO，多智能体还提供 PettingZoo 适配。

## 七、谁该用，谁先等等

**适合的人**：做强化学习教学、想要一个开箱即用、规则可复现环境的师生；研究教育游戏化、需要把领域知识编码成可量化奖励的设计者；想学习如何把一个网页游戏同时做成 RL 环境（观测/动作/种子/terminal verifier 这套契约）的工程师——它的双语言 SDK、16 个跨学科游戏（从算法 Big-O、音乐和声到法庭证据、遗传、药理）和完备测试都值得读。

**先等等的人**：追求生产级稳定、不能接受一天龄项目变动的团队；期待"一句话自动生成完整游戏"且重度依赖 LLM 宿主的用户（这条路径我没测，且需要自备模型）；只想玩现成游戏、不关心 agent 训练的普通玩家，直接上 GameHub 即可，不必折腾 harness。建议先把它当作一个设计精良的研究与教学框架来评估，用它的测试和 arena 自己复现一次对照实验，再决定是否纳入正式流程，而不是只看港大招牌和星标增速。

项目地址：[https://github.com/HKUDS/Game-Anything](https://github.com/HKUDS/Game-Anything)

这是我用实操规范做的第四篇，也是第一次验证一个 agent 训练环境而非内容生产工具：在跑不了界面的无头机器上，把双语言测试、真实 episode、策略对照实验三件能客观检查的事做扎实，并把 chromium 两套产物、gymnasium 依赖、一天龄边界都如实记录。文中脚本和命令均可复现，你照着跑应该能得到同样的 3:0 对照结果；如果你的 Python 浏览器测试首跑失败，先检查装的是完整 chromium 还是只有 headless shell——这是我实际踩过的坑。
