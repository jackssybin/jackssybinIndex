---
title: "stickman-video-director 进阶实测：两周涨到 1.16 万星，646 个测试里我只查到 2 个环境坑"
date: 2026-12-14T14:45:00+08:00
slug: stickman-video-director-update
description: "同一项目两周后的增量复盘：stickman-video-director 从 9.5k 涨到 11.6k 星、open issue 清零、node 测试从 603 扩到 646。在 1.9GB 无头服务器重跑全套测试，644 通过、2 失败分别定位为 scipy 缺包与 headless 字体光栅化差异；梳理新增 A9/A10/B9/B10 四种画风、B3/B7/B9 零 API 纯代码出片路线、890 个授权音频与可测试的画风契约，给出升级/观望边界。"
keywords: ["stickman-video-director", "火柴人视频", "AI Agent Skill", "零API", "ffmpeg", "开源实测", "faceless video", "自动化测试"]
categories: ["开源实测"]
tags: ["开源", "AI视频", "Agent Skill", "实操", "ffmpeg", "Node.js"]
cover: "/images/stickman-video-director/01-update-delta.png"
---

两周前我写过一篇 stickman-video-director 的本地渲染实测（slug: stickman-video-director），当时不配任何 AI key，在普通 Linux 服务器上用它本地渲染出了一支带旁白、字幕、音效的火柴人视频。这两天重新关注这个项目，发现它变化不小：星标从 9545 涨到 11636，open issue 从 6 个变成 0，node 测试也从 603 个扩到了 646 个。

于是我把仓库重新克隆到同一台只有 1.9GB 内存、没有 GPU 的无头服务器，重跑了一遍。这篇是**进阶/增量篇**，不重复旧文已经讲透的安装、project.json 声明式分镜和首次出片，只回答三个问题：两周里真正新增了什么、这些新增能不能在本机验证、以及已经在用旧版的人该不该升级。

## 一、先看增量：一组摆在一起的对比数据

![stickman-video-director 12-02 与 12-14 关键指标变化对比](/images/stickman-video-director/01-update-delta.png)

先把变化量化。GitHub API 的实时数据和我本机的测试结果对照如下：Star 从 9545 涨到 11636（+2091，约 +22%），Fork 从 1619 涨到 1931，open issue 从 6 个清零，node 测试用例从 603 增加到 646（净增 43 项、多了 2 个测试文件），对外公开的画风也从以 B1–B8 为主，明确成 A1–A10 加 B1–B10 共 20 种。

需要说明项目的基本盘没有变：它依然是一个交给 Claude Code、Codex、Cursor 这类 AI 编程助手加载的 Agent Skill（技能包名 `directing-stickman-videos`），MIT 协议，主语言是 ESM JavaScript 加部分 Python，运行时要求 Node ≥ 20，外部依赖 ffmpeg/ffprobe，本地渲染依赖 @napi-rs/canvas 0.1.100 和 sharp 0.35.5。仓库整体约 969MB，大头是随仓分发的素材和音频，不是代码。

## 二、先看真实成片：一套引擎驾驭多种画风

在讲机制前，先放几张从项目官方 readme 预览 GIF 里抽出的真实帧，它们都是代码渲染的成品而非概念图。

![B1 极简线稿风：白板手绘火柴人，灯泡寓意一个好点子启动创作](/images/stickman-video-director/cases/b1-minimal.png)

B1 极简线稿风走纯白画纸加黑色勾线，用灯泡、笔记本电脑这些通用符号讲「从一个好点子开始」，和《氰化欢乐秀》式的极简解说同源，信息传递效率很高。

![A4 治愈故事风：露天咖啡馆里倒扣手机、闭眼放空的松弛火柴人](/images/stickman-video-director/cases/cozy-cafe.png)

A4 治愈故事风则完全是另一种气质：低饱和莫兰迪配色、强烈空气透视虚化，火柴人在街边咖啡馆独享闲暇，手机倒扣在桌上。同一套渲染骨架换一套材质与镜头规则，就能从知识科普切到情绪疗愈。

![B9 逐笔白板风：用手绘符号表现短视频沉迷，刷十条一小时就没了](/images/stickman-video-director/cases/b9-whiteboard.png)

这张来自本次新增的 B9 逐笔白板风，对标 VideoScribe、Doodly 那种一笔笔画出来的白板动画，时钟、手机、信息流卡片全是手写符号，是这次增量里我个人认为对知识博主最实用的一种。

## 三、画风从 8 族扩到 20 种，新增的四块各有配套文档

![双引擎 20 种画风全景，模型引擎 A 与代码引擎 B 各 10 种](/images/stickman-video-director/02-styles-map.png)

现在的架构明确切成两个引擎：A 模型引擎（A1–A10）产出分镜和视频模型提示词/片段，B 代码引擎（B1–B10）用分层透明素材加程序化运动引擎在本地渲染完整 MP4。

对照更新日志，这两周真正新增的是四块：模型侧的 A9 方块沙盒、A10 纸艺定格，代码侧的 B9 逐笔白板、B10 生活哲思。我特意确认了它们不是 README 里挂个空名：B9 在 12 月 2 日的更新里加入了制作指南、笔画时序检查脚本 `b9_check_stroke_schedule.py` 和三条已验收样片；B10 则默认不做旁白，靠动作/字幕时间线配合音乐、环境音来讲故事，并区分暗调与暖调两套场景。

B10 这个「默认无旁白」的设计值得单独说一句。绝大多数 faceless 视频工具都把 AI 配音当默认项，好像没有口播就不叫视频；但生活哲思、情绪向的内容恰恰需要留白，硬塞旁白反而破坏氛围。B10 把音乐、SFX 和环境音放到独立时间线上，让画面和字幕自己推进叙事，等于承认了「不说话也是一种表达」。它还提供暗调夜景和暖调晚餐两套现成场景，我从官方预览 GIF 抽帧看过，暖调版本是高明度的室内生活片段，和暗调版本形成明显的情绪分工。每个新画风都带独立的 reference 文档和验收标准，这是它和「只加模板不改体系」的工具最大的区别。

## 四、最关键的增量：B3/B7/B9 三种画风零 API 费出片

![B3/B7/B9 零 API 纯代码渲染，三个引擎共 1127 行 Python](/images/stickman-video-director/03-zero-api.png)

对个人创作者，这次最有价值的是 B3 复古电视、B7 像素剧场、B9 逐笔白板被明确为「零接口调用」画风：每一帧都由 Python/Canvas 代码程序化绘制，再用本地 ffmpeg 编码，全程不碰图像或视频生成 API。

我核对了源码行数：`b3_crt_engine.py` 347 行负责代码剪影和 CRT 扫描线/信号扰动，`b7_pure_pixel_kit.py` 478 行是纯像素原语工具包，`b9_sketch_kit.py` 302 行实现圆角手写字母表和 8 控制点编辑，合计 1127 行，全部本地计算。旁白用 `edge-tts-narrate.mjs` 在本地生成神经语音，还能产出精确到每个词的连续 1× WordBoundary 时间戳，字幕对齐不用再猜。

音频侧我也做了精确清点：随仓的 `b-audio-library` 里共有 890 个音频文件，拆开来是 774 个音效/转场、31 首音乐、85 个短过渡 stinger。但这里有一个必须强调的合规点——仓库的 CREDITS 明确写着，MIT 协议并不替这些录音重新授权，每个音频保留自己的许可，商用发布时要把实际用到的署名、来源、许可链接和你的修改方式写进视频说明，仓库级别的署名不能代替你成片的署名。

这条零 API 路线意味着单条视频的边际成本可以压到零，也意味着完全离线、没有任何 API 额度的机器照样能出片，正好绕开了我旧文里「云端路径没 key 测不了」的限制。

## 五、646 个测试本机重跑：644 过，2 个失败的根因都查清了

![无头服务器实跑 646 个 node 测试的结果与两个失败项定位](/images/stickman-video-director/04-test-evidence.png)

我习惯先跑测试再下结论。克隆后 `npm install` 装好依赖，执行 `node --test tests/*.test.mjs` 跑全套 52 个测试文件、646 个用例，结果是 644 通过、2 失败，耗时约 516 秒。

过程里有个值得记录的对照实验：我先在不装依赖的情况下跑零依赖测试，38 个文件 396 个用例中有 23 个失败，报错全部是 `Cannot find package '@napi-rs/canvas'`；装完 canvas 和 sharp 重跑，这批用例 136 个全部转绿。这就排除了「代码本身有问题」，证明那 23 项失败纯粹是环境缺包。

剩下的 2 个失败我逐个定位：

1. **B6/B8 画面合成器测试**：报 `ModuleNotFoundError: No module named 'scipy'`。根因是系统默认 `python3` 指向 3.14，而 numpy/Pillow/scipy 装在 Python 3.11 的 `/usr/local/lib64` 下。我用 `pip` 给 3.11 装上 scipy，再通过测试支持的 `B8_PYTHON=/usr/bin/python3.11` 环境变量指定解释器复跑，该测试立刻通过。
2. **B4 字体逐像素比对测试**：它把 ffmpeg 编解码后的帧和 canvas 实时绘制帧做亚像素 diff，要求局部均值差 ≤0.04。在没有 GUI 的 headless 服务器上，`sans-serif` 字体被 fontconfig 解析成 DejaVu Sans，光栅化基线和作者开发机不同，导致 `exported typography frame 0 differs`。这个测试在干净 main 上连跑两次都稳定复现，旧文 12 月 2 日跑时挂的也是它，属于无头环境的字体基线差异，不是功能回归。

另外 `docs/tests` 下的 Python 文档套件我也跑了：8 语言 README 一致性（verify-localized-readmes）、首次使用引导（verify-first-use-guidance）、中文 onboarding（verify-chinese-onboarding）全部退出码 0。净增的 43 个测试，主要守护的正是 B9/B10 新画风和 B1–B9 跨平台参考锁。

## 六、非显然的工程洞察：它把「画风」做成了可测试的契约

多数 AI 视频工具的质量控制还停留在「多抽几次卡挑顺眼的」，风格靠手感、出问题没法回归。这个项目更值得学的地方，是它试图给每种视觉风格建立可执行的约束。

从测试命名就能看出这套思路：有校验角色跨镜头脸和服装不漂移的、有验证字幕语义时间线的、有检查 B6/B8 运镜几何的，还有「参考锁」测试保证新版本不能破坏已验收样片；B9 的笔画时序检查则确保白板动画真按单笔队列绘制，而不是整帧突然出现。它和我之前测过的 papercraft 把「像不像纸」拆成可量化闸门是同一种工程哲学——把资深美术「这感觉不对」的主观判断，翻译成时序、几何、色差这些能在 CI 里自动卡住的客观指标。

对需要长期日更的 faceless 频道，这一层比多几个画风更关键：换设备、升版本、甚至重写渲染逻辑，只要测试还绿，画风就不会在某次更新后悄悄走样。这也是它能在短时间涨到上万星、同时保持 open issue 清零的底层原因。

## 七、谁该跟进升级，谁继续观望

![进阶期值得升级与需要观望的人群判断](/images/stickman-video-director/05-verdict.png)

**值得跟进升级**的情况：已经在用旧版、想要 B9 白板或 B10 生活哲思新画风；想彻底零 API 出片、把单条成本压到零；看重可回归性，希望靠 646 个测试和跨平台参考锁稳住画风；需要原生 16:9 与 9:16 双画幅、并直接使用 890 个授权音效的团队。

**建议再等等或提前适配**的情况：低配无 GPU 机器跑 A 模型引擎仍然吃内存和接口额度；headless 服务器的字体光栅化差异会让个别像素级测试挂起，做无人值守服务端渲染要先解决字体环境；音频虽随仓分发但各带独立授权，商用前必须逐条核对署名；以及需要影视级写实、真人出镜或精确口型同步的需求，火柴人这套符号化路线本就不适合，不必勉强。

项目地址：https://github.com/kaomei/stickman-video-director ，MIT 协议，克隆后 `npm install` 就能用测试自检。我会继续关注它的后续版本，尤其想看 B10 无旁白叙事和零 API 路线在真实日更频道里的长期稳定性。
