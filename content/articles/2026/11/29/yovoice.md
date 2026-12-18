---
title: "我在本地装了 Go 跑 374 个测试：yovoice 想把 ElevenLabs、Suno 和 DAW 都装进一个离线应用"
date: 2026-11-29T19:05:00+08:00
slug: yovoice
description: "本地克隆实测 yovoice：2389 Star 的本地优先 AI 音频工作站，Go 5 万行 + React 2.9 万行，68 个模型覆盖 TTS、声音克隆、AI 作曲、编曲、分轨与转写。我装好 Go 1.26 实跑 374 个测试函数全过。"
keywords: ["yovoice", "TTS", "声音克隆", "AI音乐", "本地优先", "MCP", "Go", "语音合成"]
categories: ["开源实测"]
tags: ["开源", "AI音频", "TTS", "本地部署", "MCP", "声音克隆"]
cover: "/images/yovoice/cover-zhihu.png"
related:
  - "/articles/2026/09/05/voicestudio-audio-local-platform"
  - "/articles/2026/07/10/omnivoice-studio-local-elevenlabs-alternative.html"

---

我之前写过单个 TTS 模型的本地平替，比如 omnivoice、VoxCPM2。这次读者让我看的 yovoice 完全不是一个量级的东西——它不是某个模型的图形外壳，而是一个把语音合成、声音克隆、AI 作曲、MIDI 编曲、音轨分离、语音转写整条创作链都收进本地的音频工作站。GitHub 上 2389 个 Star，Apache-2.0 许可，今年 9 月中旬才创建，两个多月迭代到了 v0.9.0。

按老规矩，我没有只看 README，而是把仓库完整克隆下来，甚至专门装了 Go 1.26 把它的测试整套跑了一遍。下面所有结论都有一手依据。

## 先看它到底想替代什么

理解 yovoice 最好的方式，是算一笔你现在做有声内容的账。

![云端拼装与本地一体化的定位对照](/images/yovoice/01-positioning.png)

一条带旁白、背景音乐、还要分轨剪辑的内容，传统做法往往要拼四五个付费服务：ElevenLabs 类工具做 TTS 和声音克隆，按字符计费；Suno 类音乐云按首或按月订阅，工程文件在别人服务器上；专业 DAW 加插件做编曲分轨，学习曲线陡峭；转写字幕还得再买一个按时长计费的服务。结果是多套账号、多张账单，而且你的文稿和声音样本都要传出本机。

yovoice 的定位是把这些环节合并成一个本地优先（Local-first）的桌面应用：所有模型在自己的显卡或 CPU 上推理，没有按字按秒的扣费，断网也能跑，稿件和声音样本永不上传。它同时提供桌面图形界面、命令行和 MCP 服务三种用法，而不是把能力锁死在一个界面里。

## 技术栈：Go 为主的双栈架构，绕开 Python 依赖地狱

GitHub 把这个仓库的主语言标成 TypeScript，但我克隆下来逐目录统计后，真实结构是一个 Go 为主的双栈项目。

![Go 后端、React 前端与原生推理引擎的分层架构](/images/yovoice/02-architecture.png)

后端是 **293 个 Go 文件、约 5.07 万行代码**，go.mod 要求 Go 1.26，内部拆成 18 个模块：workbench 管工作台、engine 管引擎调度、catalog 管模型目录、llm 管可选 AI 助手、score 管编曲、remote 里放着 MCP 实现，存储用的是 modernc.org/sqlite——这是纯 Go 的 SQLite 实现，不依赖 CGO，编译和分发都省了很多麻烦。前端是 **280 个 TS/TSX 文件、约 2.89 万行**，基于 React 19 + Vite。

最关键的设计是它不要求用户装 Python。现在多数开源音频 AI 项目都意味着 Conda、PyTorch、CUDA 版本对齐的依赖地狱，yovoice 把推理放在一个叫 audio.cpp v0.9.3 的原生 C++ 引擎上：macOS 走 Metal、Windows 提供 CUDA 12.4 和 13.3 两个开箱即用的安装包、Linux 用 Vulkan。模型全部是 GGUF 量化格式。最终编译出三个二进制：主程序 yovoice、提供 HTTP/MCP 服务的 yovoice-service、负责增量更新的 yovoice-delta。桌面壳也是三端各有原生实现——macOS 是 Swift 包、Windows 有完整安装器工程、Linux 走 WebKitGTK。

## 68 个模型、25 个家族，是仓库而不是单模型

这是它和我之前写过的 omnivoice 类项目最大的区别。我直接解析了它的 `internal/catalog/catalog.json`，里面登记了 **68 个模型条目，分属 25 个 family，全部下载合计约 265.9 GB**，最小的 32MB，最大的单体 24.6GB。

![68 个模型按六大用途组织的能力矩阵](/images/yovoice/03-model-matrix.png)

按用途分，语音合成与克隆这一族最厚：IndexTTS 2.0/2.5、Qwen3-TTS（9 个条目，数量最多）、VoxCPM2、OmniVoice、支持 17 种语言的 XTTS v2、轻量的 Kokoro-82M 等等；AI 音乐有 ACE-Step 1.5、YuE2 3B、Stable Audio 3，既能生成带人声歌词的整首歌，也能生成纯音乐和音效；编曲侧用 General MIDI 音色库配合 MuScriptor、SheetSage2，可以写谱、渲染、转 MIDI；识别侧有 Qwen3 ASR、Parakeet TDT 做转写，HTDemucs 做六轨分离，BS-RoFormer 做人声伴奏拆分，还有专门的歌词对齐模型。

模型不是一次塞进安装包，而是在 App 或 CLI 里按需下载，目录里带文件大小、remotePath 和校验信息。这个设计让安装包保持轻量，用户按自己的创作类型挑模型即可。我还注意到 catalog.json 里保留了模型的 history 字段，记录每次权重替换的日期、revision 和新旧 sha256——也就是说模型升级不是静默覆盖，而是有完整的来源追溯，配合引擎的最低版本声明（engine.json 里的 minimum 约束），可以避免「应用更新后老模型不兼容」这类常见的本地 AI 工具事故。对一个管理着 266GB 权重的系统来说，这种版本治理意识比单纯堆模型数量更见功力。

## 本地优先是架构事实，不是营销话术

「本地运行」这四个字很多项目都在写，但实现方式差别很大。我顺着代码和文档核对了 yovoice 的数据流。

![默认离线闭环与可选 AI 助手的隐私边界](/images/yovoice/04-local-first.png)

默认路径是一个完整的本地闭环：文本、歌词或字幕输入，经本机 GGUF 模型推理，产出 WAV、歌曲或分轨，再落到本地 SQLite 作品库，整个过程没有任何强制网络请求，模型校验用 sha256，作品和模型统一存在 `~/.yovoice`，卸载应用也会保留。

唯一可选的联网部分是 AI 助手面板，可以接 DeepSeek、通义千问、Kimi、OpenAI、Anthropic，或者完全本地的 Ollama，用来帮你写词、写谱、配音色、发起生成。注意两点：一是这个助手默认关闭，不接也不影响任何核心音频能力；二是 API 密钥只保存在本机。这种「本地能力完整、云端能力可选且边界清晰」的设计，比那种核心功能也要调云 API 的套壳应用诚实得多。

## 三种入口：GUI、十命令 CLI、原生 MCP 服务

![桌面图形界面、命令行与 MCP 服务三种使用方式](/images/yovoice/05-three-ways.png)

桌面 GUI 面向创作者：故事配音可以给每句台词分配角色逐句生成，多版本 Takes 试听对比，多轨时间轴支持吸附裁剪，界面内置 12 种语言且切换无需重启。

CLI 我从文档里核实了完整命令集，共十个方向：setup 环境准备、models 模型管理、voices 音色、generate 生成、transcribe 转写字幕、separate 六轨分离、to-midi 转 MIDI、score 编曲、mcp 和 serve 起服务。这意味着它能直接进 shell 脚本和批量流水线，比如让 Agent 拿一段参考音频读完文本自动产出旁白 WAV，或者把一整个文件夹的视频批量转成带时间轴的 SRT。仓库里那份 Agent Skill 还把安装 CLI、下载引擎、拉模型的步骤写成了 Agent 可执行的流程，等于把「环境配置」这件本地 AI 最劝退的事也自动化了。

MCP 是我认为最有想象力的部分。它的 go.mod 里直接依赖了官方 `modelcontextprotocol/go-sdk`，`yovoice serve` 可以启动带认证的 HTTP API 与 MCP 推理服务，支持上传参考音频、返回 WAV，于是 Cursor、Claude Code 这类 Agent 客户端能把它当作一个本地音频工具直接调用。仓库自带 `skills/yovoice` 技能包，含 SKILL.md 和七个 references，Agent 读完就能自主装好本地环境。Glama 和 mcpservers.org 两个 MCP 目录已经收录了它。

## 我实跑了测试：374 个函数、18 个包全绿

这是我写这篇文章最硬的底气。这台机器原本没有 Go，我下载安装了与项目要求一致的 Go 1.26.0，先 `go build ./...` 验证全量编译通过（依赖自动拉取成功），再跑 `go test ./...`。

结果：**18 个包全部 ok，零失败**。我统计了测试资产，仓库里有 117 个 `_test.go` 文件、374 个唯一的 Test 函数，覆盖引擎调度、音频处理、模型目录、LLM 客户端、MCP 远程、工作台、本地存储等核心模块；前端还有 45 个 Playwright 端到端 spec。对一个两个多月的年轻项目，这个测试密度说明作者是按长期工程在维护，而不是堆 demo 冲星。

![许可证分层、硬件门槛与测试实测证据](/images/yovoice/06-license-test.png)

## 必须说清的许可证和硬件边界

开源推广里最容易被忽略、也最容易让商用创作者踩坑的，就是代码许可和模型许可不是一回事。

应用代码是 Apache-2.0，可以自由使用和修改。但 68 个模型各有各的许可：OmniVoice、YuE2、Breeze TTS 2、Voxtral、MuScriptor 等权重明确限非商业用途；XTTS v2 和 Fish Audio Drama 3 分别遵循 Coqui 与 Fish 自己的许可；Stable Audio 3 采用 Stability 社区许可，年收入低于 100 万美元可以免费用。仓库专门放了 THIRD_PARTY_NOTICES.md 和模型许可文件，商用前一定要逐个核对，不能看到 Apache 就默认模型也能商用。

硬件方面，macOS 要 14 以上的 Apple Silicon；Windows 10/11 按显卡选 CUDA 12.4 或 13.3 的安装包；Linux 提供 deb 和 tar.gz，需要 WebKitGTK 4.1，开箱是 CPU 推理，可在设置里下载 Vulkan 内核。磁盘要按模型规划，全量模型约 266GB，但按需下载的话只装常用的几个 TTS 和一个音乐模型，几十个 GB 就能跑起来。另外 Linux 版暂不支持应用内自动更新，需要手动从 Releases 拉新版本。

## 适合谁，谁先等等

**适合的人**：对数据隐私敏感、不想把文稿和声音样本传云端的旁白配音和有声书创作者；希望摆脱按字符计费、长期用量大的播客和短视频团队；想在本地同时拥有 TTS、AI 作曲和分轨能力的音乐爱好者；以及要把音频生成能力接进 Agent 工作流、看重 MCP 和 CLI 的开发者——这套 Go + 原生引擎 + MCP SDK 的代码本身也是很好的学习样本。

**先等等的人**：只需要偶尔合成几段语音、不想管理本地模型的轻度用户，在线 API 反而更省事；磁盘紧张或没有独立显卡、又追求实时大批量生成的人，要先评估 CPU 推理速度；有明确商业变现计划的团队，务必先做完模型许可审计再上线；只在 Linux 服务器无桌面环境使用的用户，要确认 WebKitGTK 依赖和服务化部署路径能否接受。

项目地址：[https://github.com/leemysw/yovoice](https://github.com/leemysw/yovoice)

在我看来，yovoice 真正的价值不是又集成了多少个模型，而是证明了「专业级音频创作完全可以本地化、工程化、Agent 化」。当大多数 AI 音频产品都在比拼云端模型参数时，它选择把成本、隐私和控制权交还给用户，再用 374 个测试保证这套复杂系统的可信度——这个方向，值得长期关注。
