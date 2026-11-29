---
title: "把 ElevenLabs、Suno 和 DAW 装进一个离线应用：我实跑了 374 个测试"
cover: "/root/jackssybinIndex/content-ops/yovoice/media/cover-ip.jpg"
source_url: "https://github.com/leemysw/yovoice"
---

我之前写过单个 TTS 模型的本地平替，比如 omnivoice、VoxCPM2。这次读者让我看的 yovoice 完全不是一个量级——它不是某个模型的图形外壳，而是把语音合成、声音克隆、AI 作曲、MIDI 编曲、音轨分离、语音转写整条创作链都收进本地的音频工作站。GitHub 上 2389 个 Star，Apache-2.0，今年 9 月中才创建，两个多月迭代到 v0.9.0。

按老规矩，我没只看 README，而是克隆完整仓库，还专门装了 Go 1.26 把测试整套跑了一遍。

## 它想替代什么

理解 yovoice 最好的方式，是算一笔做有声内容的账。

![云端拼装与本地一体化的定位对照](/root/jackssybinIndex/content-ops/yovoice/media/01.png)

一条带旁白、背景音乐、还要分轨剪辑的内容，传统做法要拼四五个付费服务：ElevenLabs 类做 TTS 和克隆，按字符计费；Suno 类音乐云按首或按月订阅，工程文件在别人服务器；专业 DAW 加插件做编曲，学习曲线陡；转写字幕再买一个按时长计费的服务。结果是多套账号、多张账单，文稿和声音样本还都要传出本机。

yovoice 把这些环节合并成一个本地优先的桌面应用：模型在自己的显卡或 CPU 上推理，没有按字按秒扣费，断网也能跑，稿件和声音样本永不上传，还同时提供图形界面、命令行和 MCP 服务三种用法。

## Go 为主的双栈，绕开 Python 地狱

GitHub 把主语言标成 TypeScript，但我逐目录统计后，真实结构是 Go 为主的双栈。

![Go 后端、React 前端与原生推理引擎的分层架构](/root/jackssybinIndex/content-ops/yovoice/media/02.png)

后端是 293 个 Go 文件、约 5.07 万行代码，go.mod 要求 Go 1.26，内部拆成 18 个模块：工作台、引擎调度、模型目录、LLM 助手、编曲、MCP 远程、本地存储各司其职，存储用纯 Go 的 modernc SQLite，不依赖 CGO。前端是 280 个 TS/TSX 文件、约 2.89 万行，React 19 + Vite。我顺手看了 internal 目录的命名，appdelta 管增量更新、diag 管诊断、community 管社区资源、signal 类消息走内部总线，模块边界划得很清楚，不是把所有逻辑堆进 main 文件的小作坊结构。

最关键的是它不要求用户装 Python。多数开源音频 AI 项目都意味着 Conda、PyTorch、CUDA 版本对齐的依赖地狱，yovoice 把推理放在原生 C++ 引擎 audio.cpp v0.9.3 上：macOS 走 Metal、Windows 提供 CUDA 12.4 和 13.3 两个开箱安装包、Linux 用 Vulkan，模型全是 GGUF 量化。最终编译三个二进制：主程序、HTTP/MCP 服务、增量更新程序。

## 68 个模型、25 个家族，是仓库不是单模型

这是它和我之前写过的 omnivoice 类项目最大的区别。我直接解析了 catalog.json，里面登记 **68 个模型条目、25 个 family，全量合计约 265.9 GB**，最小 32MB，最大单体 24.6GB。

![68 个模型按用途组织的能力矩阵](/root/jackssybinIndex/content-ops/yovoice/media/03.png)

语音合成与克隆这一族最厚：IndexTTS、Qwen3-TTS、VoxCPM2、OmniVoice、支持 17 种语言的 XTTS v2、轻量的 Kokoro-82M；AI 音乐有 ACE-Step 1.5、YuE2、Stable Audio 3，既能生成带人声歌词的整首歌，也能出纯音乐音效；编曲用 General MIDI 音色库配合 MuScriptor、SheetSage2；识别侧有 Qwen3 ASR、Parakeet 转写，HTDemucs 做六轨分离，还有专门的歌词对齐模型。

模型按需下载、不塞进安装包，目录带大小和校验。我还注意到 catalog 保留了 history 字段，记录每次权重替换的 revision 和新旧 sha256，模型升级有完整来源追溯，不是静默覆盖。对管理 266GB 权重的系统，这种版本治理比单纯堆数量更见功力。

## 本地优先是架构事实

「本地运行」很多项目都会写，但实现差别很大。我顺着代码核对了数据流。

![默认离线闭环与可选 AI 助手的隐私边界](/root/jackssybinIndex/content-ops/yovoice/media/04.png)

默认路径是完整本地闭环：文本、歌词或字幕输入，经本机模型推理，产出 WAV、歌曲或分轨，落到本地 SQLite，全程没有强制网络请求。作品和模型统一存在 ~/.yovoice，卸载应用也保留。

唯一可选的联网部分是 AI 助手，可接 DeepSeek、通义千问、Kimi、OpenAI、Anthropic 或完全本地的 Ollama，用来帮你写词写谱。两点要注意：助手默认关闭，不接不影响任何核心能力；API 密钥只存本机。这种「本地能力完整、云端可选且边界清晰」的设计，比核心功能也要调云 API 的套壳应用诚实得多。而且因为推理引擎是原生 C++，它不挑你的 Python 环境，换电脑或者让团队成员安装时，不用再处理虚拟环境冲突这种和创作本身无关的麻烦。

## 三种入口：GUI、十命令 CLI、原生 MCP

![桌面 GUI、命令行与 MCP 服务三种用法](/root/jackssybinIndex/content-ops/yovoice/media/05.png)

桌面 GUI 面向创作者：故事配音可给每句台词分配角色逐句生成，多版本 Takes 试听，多轨时间轴吸附裁剪，12 种界面语言切换不重启。

CLI 我核实了完整命令，共十个方向：setup、models、voices、generate、transcribe、separate、to-midi、score、mcp、serve，能直接进 shell 流水线，比如批量把整个文件夹的视频转成带时间轴的 SRT。仓库自带 Agent Skill，把装 CLI、下引擎、拉模型写成 Agent 可执行流程，把本地 AI 最劝退的环境配置也自动化了。

MCP 是最有想象力的部分。go.mod 直接依赖官方 modelcontextprotocol/go-sdk，`yovoice serve` 启动带认证的 HTTP API 与 MCP 服务，Cursor、Claude Code 能把它当本地音频工具直接调用，Glama 和 mcpservers.org 两个目录已经收录。

## 我实跑了测试：374 个函数全绿

这是我写这篇最硬的底气。机器原本没有 Go，我装了与项目要求一致的 Go 1.26，先 go build 验证全量编译通过，再跑 go test ./...。

结果：**18 个包全部 ok、零失败**。测试资产有 117 个测试文件、374 个唯一 Test 函数，覆盖引擎、音频、模型目录、LLM 客户端、MCP、工作台、存储；前端还有 45 个 Playwright 端到端用例。两个多月的项目有这个测试密度，说明作者按长期工程在维护，不是堆 demo 冲星。我跑测试时依赖会自动拉取、编译一次通过，没有遇到需要手动改代码的坑，这本身也说明仓库的可复现性做得不错。

![许可证分层、硬件门槛与测试证据](/root/jackssybinIndex/content-ops/yovoice/media/06.png)

## 许可证和硬件边界

最容易让商用创作者踩坑的，是代码许可和模型许可不是一回事。

应用代码是 Apache-2.0，但 68 个模型各有许可：OmniVoice、YuE2、Breeze TTS 2、Voxtral、MuScriptor 等权重明确限非商业；XTTS v2 和 Fish Drama 3 遵循 Coqui 与 Fish 各自许可；Stable Audio 3 是 Stability 社区许可，年收入低于 100 万美元可免费用。仓库放了 THIRD_PARTY_NOTICES 专门说明，商用前务必逐个核对，不能看到 Apache 就默认模型也能商用。

硬件上，macOS 要 14 以上 Apple Silicon；Windows 按显卡选 CUDA 12.4 或 13.3 安装包；Linux 需 WebKitGTK 4.1，开箱 CPU 推理、可下 Vulkan 内核。磁盘按模型规划，全量约 266GB，只装常用 TTS 加一个音乐模型的话几十 GB 就够。另外 Linux 暂不支持应用内自动更新，要手动拉新版；Windows 安装器在缺运行时的时候会自动补装 WebView2，这点对普通用户比较友好。

## 适合谁，谁先等等

**适合**：对隐私敏感、不想把文稿声音传云端的配音和有声书创作者；想摆脱按字符计费、长期用量大的播客短视频团队；想在本地同时拥有 TTS、作曲和分轨能力的音乐爱好者；以及要把音频生成接进 Agent、看重 MCP 和 CLI 的开发者。

**先等等**：只偶尔合成几段语音、不想管理本地模型的轻度用户，在线 API 更省事；磁盘紧张或无独显又追求实时大批量生成的人，先评估 CPU 推理速度；有明确商业变现计划的团队，务必先做完模型许可审计。

项目 GitHub 地址：https://github.com/leemysw/yovoice

在我看来，yovoice 真正的价值不是集成了多少个模型，而是证明了专业级音频创作完全可以本地化、工程化、Agent 化。当多数 AI 音频产品都在比拼云端参数时，它把成本、隐私和控制权交还给用户，再用 374 个测试保证复杂系统的可信度。对受够了订阅制和数据外传的创作者来说，这个方向值得长期关注和试用。

---

我是 jk，一个只信自己跑过的开源/AI 工具实测派，关注我，少踩坑、多上手。如果这篇对你有用，欢迎点个「在看」，并给公众号加个星标，免得下次更新刷不到。

点击文末「阅读原文」，可直接跳转到这个 GitHub 项目主页。

相关阅读：

- [找了半年终于找到：全平台媒体下载神器开源了](https://mp.weixin.qq.com/s/QNmVOYyRHlwX94PDQZmlnw)
- [用了三个月 Claude Code，我终于装上了 ADHD 输出模式](https://mp.weixin.qq.com/s/pvpTovUEWocgSWsRlcXHbA)
