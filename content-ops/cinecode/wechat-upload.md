---
title: "这个 3.5 千星开源技能让 AI 用代码拍电影，我在无头服务器跑出了 MP4"
author: "jk"
digest: "3.5千星cinecode实测：AI编程助手写代码逐帧做电影。252项测试整体OK，无头Chrome渲染192帧输出MP4；附Claude Code安装教程、两种模式选择与root踩坑。"
cover: "/root/jackssybinIndex/content-ops/cinecode/covers/cover-ip.jpg"
source_url: "https://github.com/sarpstar/cinecode"
theme: "lapis"
---

如果你想做一条短片，又不想学剪映、After Effects，也不想按秒为 AI 视频生成的抽卡结果买单，这个开源项目提供了另一条思路：让 AI 编程 agent 像一个小型电影剧组那样，用代码把每一帧画出来，再把声音、字幕和配乐合成成 MP4。

它叫 cinecode，目前 3506 星、MIT 协议。注意，它不是又一个文生视频模型，而是一套装进 Claude Code、Cursor 等编程助手里的「电影制作技能包」。我在 1.9GB 内存的无头 Linux 服务器上跑了它的 252 项测试，还用自带模板真实渲染出了一段 8 秒的 1080×1920 MP4。

![cinecode 官方示例《Motor》的代码渲染静帧：落日下的风格化巨浪，非实拍](/root/jackssybinIndex/content-ops/cinecode/media/01.jpg)

*上图是仓库官方示例《Motor》的静帧，由代码渲染，不是我在服务器上生成的完整影片。*

## 它到底怎么工作

传统文生视频模型是「输入一句话，等一个不可控的结果」；cinecode 反过来，它让 agent 先生成可修改的剧本和时间线，再让画面成为时间的函数。你可以把每个场景理解成一段程序：第 0 秒镜头在哪里、光线怎么变、字幕何时出现、音效何时触发，都写在代码和提示表里。

因此它能做传统生成式视频很难做的几件事：同一帧确定性重渲染、逐帧检查画面、按响度标准做后期、把剪辑点卡在音乐节拍上，以及精确修改某一句文案而不重抽整条视频。

![cinecode 从创意到 MP4 的六步流程](/root/jackssybinIndex/content-ops/cinecode/media/02.png)

完整流程是：你说创意 → 选择模式和用途 → 看逐秒节拍表与导演卡 → 先确认两个场景的风格静帧 → 看低分辨率草稿并提修改 → 全尺寸渲染、母带处理到 −14 LUFS。每个关键节点都有中间产物，不是让你盲等十几分钟再看结果。

## 两种模式怎么选

![快速模式与电影模式对比](/root/jackssybinIndex/content-ops/cinecode/media/03.png)

**快速模式**把整部影片放在一个自包含的 `film.html` 里，Canvas 2D 或 three.js 画面加 Web Audio 声音，几次确认、最多两轮草稿修改，适合一分钟以内的广告、科普、社交短片，最长约 3 分钟。

**电影模式**走路线图、剧本、风格帧、动态分镜、逐镜头渲染的完整流程，支持八种风格预设、调研与档案素材、分层声音和多章节并行，适合五分钟纪录片、带旁白的长片和电影节短片，但需要约 6 到 8 次确认。

用途还会再分一次：电影感影片更强调氛围、镜头和光线；广告产品片则会检查品牌专属性、使用你的品牌色和字体、生成 9:16、1:1、16:9 三种画幅，并加片尾行动号召。

## 五分钟安装与第一部片

先准备环境：Node.js 22+、Python 3.9+、ffmpeg，以及 Chrome/Chromium 或 Edge。正常桌面电脑还建议有一块 Chrome 能调用的 GPU。Python 脚本只用标准库，不需要 pip 安装一堆依赖，three.js 也是从 CDN 加载固定版本。

最推荐 Claude Code。打开终端，执行：

```bash
git clone https://github.com/sarpstar/cinecode.git ~/.claude/skills/cinecode
```

Cursor 用户则装到自己的技能目录：

```bash
git clone https://github.com/sarpstar/cinecode.git ~/.cursor/skills/cinecode
```

也可以直接对 Claude Code 说：「请从 https://github.com/sarpstar/cinecode 安装 cinecode 技能」。安装后新开一个会话，**新建一个空的影片项目文件夹**，不要在技能仓库本身里创建作品。然后输入：

```text
我们用 cinecode 做一部 30 秒的竖屏科普短片：
为什么天空是蓝色的。风格你来推荐，不要旁白，配轻音乐。
```

知道的信息越多，它问得越少；只给一句话也可以，它会用带 ★ 的推荐项引导你选择。之后重点确认三样东西：逐秒节拍表、前两个场景的风格静帧、低清草稿。修改时只针对你提到的部分，最后成片会以 `<标题>.mp4` 放在项目文件夹顶层。

如果之后想更新技能，对它说「更新 cinecode」即可；只保留一份安装副本，避免 agent 同时看到两个版本。

## 实测踩坑与边界

这台机器没有桌面和 GPU，所以我没有假装完成一部 AI 剧情片，而是分两层验证它的工具链。

第一层是 Python 测试。执行：

```bash
python3 -m unittest discover -s tests
```

结果是收集 252 项测试，75.75 秒跑完，整体 OK，其中 22 项按环境条件跳过，退出码 0。测试覆盖了捕获、时间线、工具调用、字幕、重命名重试等逻辑；日志里只有几个未关闭文件的 ResourceWarning，不影响结果。

第二层是真实渲染。仓库自带一个 8 秒的快速模式模板，我先用 probe 探测到它是 Canvas 2D、1080×1920、192 帧、24fps，然后用两个 Chrome worker 渲染全部 192 帧。

![252 项测试与无头 Chrome 渲染的实测证据](/root/jackssybinIndex/content-ops/cinecode/media/04.png)

这里踩到一个真实的坑：以 root 运行时 Chrome 会拒绝启动，提示必须加 `--no-sandbox`。capture.mjs 支持 `--flags` 透传，所以完整做法是：

```bash
export CHROME_PATH=/path/to/chrome
node scripts/capture.mjs --url templates/quick/film.html \
  --video /tmp/cinecode-test.mp4 --workers 2 \
  --flags "--no-sandbox"
```

最终 192 帧全部渲染、0 跳过，耗时 38.8 秒，得到 8 秒、2.5MB 的 H.264 竖屏 MP4。声音也能单独离线导出：8 秒、48kHz、双声道 WAV，峰值 −1.1 dBFS，再用 ffmpeg 合成 AAC 音轨，画面和声音就都齐了。

![我用 cinecode 空白模板在无头 Chrome 中实际渲染的第 96 帧：粒子圆环](/root/jackssybinIndex/content-ops/cinecode/media/05.jpg)

*这张是我实际渲染的第 96 帧。它只是空白模板的粒子画面，不是 AI 创作的剧情场景；但能证明 Chrome 截帧、时间线和编码链路在这台机器上确实跑通了。*

## 它的上限和适合谁

![cinecode 技能包的脚本、参考文档与运行时结构](/root/jackssybinIndex/content-ops/cinecode/media/06.png)

它的本质是 37 个 Python/JS 脚本、24 份参考文档和 58 个风格文件组成的操作规程。剧本、运镜、灯光、声音、字体、广告与纪录片方法都被拆成可按需读取的参考资料；Claude Code 还有守护钩子，会在「剧本没展示就继续问」「草稿没展示」等错误发生时拦住流程。Cursor、Codex 能运行脚本和检查，但没有这些实时拦截。

![官方版画风格示例《The Mail Train》](/root/jackssybinIndex/content-ops/cinecode/media/07.jpg)

*官方示例《The Mail Train》：版画风格，代码渲染。*

**适合**：愿意用 AI 编程工具、对画面有明确审美要求的人；需要批量做产品科普、广告、数据视频的团队；想精确控制文案、时长、画幅和节拍，而不是反复抽卡的人。

**暂时别期待**：零成本一键生成电影级真人画面。它推荐有 GPU 的桌面环境，电影模式一部片可能需要几 GB 空间和较长渲染时间；完整 AI 创作还要消耗 Claude/Codex 的使用额度。旁白默认可用你自己的 Gemini 密钥（有免费额度）或 ElevenLabs，不用旁白则不产生这项费用。

我没有复现的部分也明确列出：让 Claude Code 从零完成一部剧情片、电影模式的 three.js/GPU 渲染、AI 旁白、十分钟长片和 MV 卡点。这些需要模型多轮创作、桌面 GPU 或额外密钥，不能用一个空白模板的渲染结果代替。

![官方竖屏科普示例《Gökyüzü neden mavi?》：分解光线的棱镜与大字](/root/jackssybinIndex/content-ops/cinecode/media/08.jpg)

*官方竖屏科普示例《Gökyüzü neden mavi?》，45 秒、9:16，代码渲染。*

总体看，cinecode 最有价值的地方不是「AI 也能做视频」这句噱头，而是它把影视制作里可检查、可复现的部分——时间线、运镜、字体、响度、码率、质检——都落成了工具和规则。你负责创意与品味，agent 负责写代码和执行，这套分工比单纯等文生视频模型抽卡更可控。

点击文末「**阅读原文**」可直达项目 GitHub；下面也贴了纯文本地址，方便复制。

GitHub 项目地址（纯文本，可复制到浏览器打开）：
https://github.com/sarpstar/cinecode

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
点击「**阅读原文**」直达项目 GitHub，文末也有纯文本地址：
https://github.com/sarpstar/cinecode

相关阅读：
- [剪映逼我开会员后，我找到了这个免费工具](https://mp.weixin.qq.com/s/bkYGzCKGOoT9AEtq1fnqMQ)
- [找了半年终于找到：全平台媒体下载神器开源了](https://mp.weixin.qq.com/s/QNmVOYyRHlwX94PDQZmlnw)
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [DeepSeek 官方出了 22 份接入指南，覆盖 Claude Code 到 Copilot，配置只要 3 分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)

> 实测声明：测试环境为 1.9GB 内存、无 GPU 的无头 Linux，Python 3.11、Node 22、ffmpeg 7.0.2、Chromium 1208。252 项 unittest 整体 OK、22 项跳过；真实渲染对象是仓库自带 8 秒空白快速模式模板，输出 192 帧 H.264 MP4 与 8 秒 WAV，并由 ffmpeg 合成。官方示例图均来自仓库 docs/media，已在图注标明，非本机生成。
