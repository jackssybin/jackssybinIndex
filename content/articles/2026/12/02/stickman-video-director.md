---
title: "我没配 AI key，在服务器上本地渲染出一支火柴人视频：9.5k 星 stickman-video-director 实测"
date: 2026-12-02T17:10:00+08:00
slug: stickman-video-director
description: "实操任务稿：不配任何云端 AI key，在普通 Linux 服务器上把 9.5k 星的火柴人视频 Agent Skill stickman-video-director 跑通，本地渲染出带旁白、字幕、音效的 h264+aac mp4，ffprobe 与联系表双重验证；跑完全部 603 个测试，602 过 1 挂并定位上游断言滞后。含 doctor 自检、project.json 声明式分镜、三层审查与真实边界。"
keywords: ["stickman-video-director", "火柴人视频", "AI Agent Skill", "Claude Code", "ffmpeg", "视频自动化", "开源实测", "faceless video"]
categories: ["开源实测"]
tags: ["开源", "AI视频", "Agent Skill", "实操", "ffmpeg", "Node.js"]
cover: "/images/stickman-video-director/cover-zhihu.png"
related:
  - "/articles/2026/12/14/stickman-video-director-update"
  - "/articles/2026/11/03/charles-video-maker"
  - "/articles/2026/09/28/anything2explainer"

---

先说我做了什么、结果如何。这次我没有配置任何云端 AI 的 API key，就在一台普通 Linux 服务器上，把 9.5k 星的火柴人视频项目 stickman-video-director 的**本地渲染器**真实跑了一遍：用 ffmpeg 合成一段旁白，写一个两镜头的分镜文件，让它渲染出一支带旁白、字幕、音效的 mp4，再用 ffprobe 和逐帧联系表验证产物。结果是——视频 33109 字节、11 帧、h264 视频流加 aac 音频流都真实存在；随后我跑完全部 603 个自动化测试，**602 个通过、1 个失败**，而且这个失败我定位到了具体原因。如果你只想判断要不要用，看这一段加文末"谁该用/谁先等等"就够；想自己复现，跟第二、三节走；想了解它的架构设计，直接看第六节。

这个项目在 GitHub 有 9545 个 Star、1619 个 Fork，2026 年 8 月才创建，四个月做到近万星，是个增长很快的新项目。它的定位不是一个剪辑软件，而是一个 **AI Agent Skill**——安装到 Claude Code、Codex 这类智能体里，把脚本文案变成无真人出镜（faceless）的火柴人解说视频，主打 YouTube Shorts、TikTok 这类平台，内置 8 大风格族（B1–B8，对外宣称 20+ 子风格），许可证是宽松的 MIT。但"AI 视频"这四个字水很深，我更想验证的是：去掉云端 AI 之后，它本地那部分到底能不能独立产出视频，工程质量又如何。

## 一、环境与这次的最小任务

![三种做视频路径的定位对比](/images/stickman-video-director/01-positioning.png)

先说清运行环境（证据①），不拿读者的环境冒充我的：

- 系统：普通 Linux 服务器，Node v22.22.0（项目要求 `>=20`）、npm 10.9.4
- 系统依赖：ffmpeg、ffprobe 已安装
- npm 依赖：`@napi-rs/canvas` 0.1.100 与 `sharp` 0.35.5，`npm install` 一次装好，11 个包、0 漏洞
- 未配置任何 API key：`doctor` 自检明确返回 `gemini_key_present: false`

我定义的**最小任务**（成功标准可客观验证）：全程不碰网络、不用云端 AI，在本地用合成音频和一个两镜头分镜，让它的渲染器产出一支可被 ffprobe 解析、含视频流和音频流的 mp4，并验证逐帧画面真的不同（不是黑屏或静态图）。对照基线有两个：一是同一项目二次渲染的缓存行为，二是项目自带的 603 个测试套件整体通过率。

为什么这样设计？因为云端文生视频是黑盒，结果随机、要联网付费、没法本地回归；而这个项目的差异化恰恰是"本地渲染 + 工程化审查"。把 AI 创意环节剥离掉、只压测它的确定性渲染内核，才能看清它真正的工程含量。

## 二、完整实操：doctor 自检与一个真实的导入坑

![doctor 七项自检与环境证据](/images/stickman-video-director/02-env-doctor.png)

安装比我预期顺利，`npm install` 没有踩编译坑（canvas 和 sharp 都有预编译二进制）。它提供了一个很实用的 `npm run doctor` 自检命令，返回结构化 JSON，七项检查——node、ffmpeg、ffprobe、canvas、sharp、字体、b4 专用字体——全部为 true，同时诚实标注 Gemini key 不存在，并附带一句"key 存在不等于配额/账单可用"。这种"先体检再干活"的设计，是它区别于散装脚本的第一个信号。

但我自己写端到端脚本时踩了一个真实的坑：第一版用了 `from '../scripts/autopilot-core.mjs'` 这样的相对导入，Node 直接抛 `ERR_MODULE_NOT_FOUND`——因为脚本放在 Skill 根目录，正确路径应当是 `./scripts/`。改成 `./scripts/autopilot-core.mjs` 后通过。我把这个第一次失败保留下来，是想说明再成熟的项目，自己写胶水代码时路径解析依然是常见拦路虎。

## 三、端到端任务：从一段静音频到一支 mp4

![端到端渲染的完整闭环](/images/stickman-video-director/03-e2e-flow.png)

我写了一个约 70 行的 ESM 脚本，直接调用项目真实的 `autopilot-render.mjs` 的 `render()`，全程无 mock，分四步：

1. **合成输入素材（证据②）**：用 `ffmpeg -f lavfi -i sine=frequency=310:duration=0.85` 生成一段 0.85 秒的正弦音作为旁白占位。素材由我本地合成、无版权问题、不依赖网络。
2. **声明式分镜**：构造一个 B1 风格（极简手绘网格纸）的 `project.json`，640×360、12fps、两个镜头——第一个镜头有手绘文字"A GOOD IDEA"和一个带关键帧位移的灯泡图，第二个镜头有火柴人 pose 和文字"BECOMES A VIDEO."，再配上字幕、一个 tap 音效和环境音床。
3. **本地渲染（证据③）**：调用 `render()`，由 canvas 逐帧绘制、sharp 后处理、ffmpeg 合成，整个过程没有任何 API key 参与。
4. **产物验证（证据④）**：检查输出的 mp4。

最终产物落在 `output/preview.mp4`，**33109 字节、11 帧**（正好等于 0.85 秒 × 12fps 向上取整），`full_decode` 校验为 pass。除了视频，它还自动产出了联系表 `preview-contact-sheet.png`、`preview.srt` 和 `preview.vtt` 字幕、检查点 `checkpoint.json`、渲染报告和缓存目录——一个命令带出一整套交付物。

我用视觉模型检查了联系表：9 个帧里，灯泡沿水平方向逐帧平移、移出边界后从左侧循环进入，第 5 帧发生场景切换、火柴人出现并继续位移。这证明它渲染的是**真实的逐帧动画**，而不是把一张静态图塞进 mp4 容器。

## 四、验证：603 个测试，602 过 1 挂

![全量测试结果与唯一失败用例定位](/images/stickman-video-director/04-test-verification.png)

这是我认为最有信息量的部分（证据⑤）。我跑了完整的 `node --test tests/*.test.mjs`，513 秒后结果是 **603 个用例、602 通过、1 失败、0 跳过**。

那个唯一的失败在 `tests/b4-typography-review.test.mjs` 第 84 行，测试名叫"phase-specific source proof rejects stripping a subtle 1.035 settle"。它的断言期望报错信息匹配正则 `/actual local micro-animation/`，但实现实际抛出的是 `"B4 typography: exported typography frame 0 differs for body-moment"`——两者文案对不上，于是 `assert.rejects` 失败。我做了三件事确认它的性质：在干净的 main 分支上连跑两次，都稳定复现，排除了随机抖动；核对 git 工作区，我只新增了自己的 e2e 脚本、没动任何源码，排除了是我引入的；再看实现文件 `b4-typography-review.mjs` 第 232 行，确认报错是真实存在的、只是测试期望的文案没跟上实现。结论很明确：**这是一个上游测试断言与实现不同步的维护缺口，不是渲染引擎的功能性 bug**，但它确实让 CI 无法全绿，值得作者修。

另一组对照是缓存：我对同一项目连续渲染两次，第二次 `cache_hits=2`、两个镜头都命中缓存，且输出文件的 sha256 与第一次完全一致。渲染确定性是把视频生产当软件做回归测试的前提——如果同样输入每次出片都不同，测试就无从谈起，而它做到了可复现。

## 五、踩坑、安全与边界

![实测产出与诚实边界](/images/stickman-video-director/06-evidence-limits.png)

把边界讲清楚（证据⑥），不把没测的东西包装成已验证：

- **AI 环节未测**：我没配 Gemini key，所以 AI 自动生成分镜、云端 TTS 语音这条路没有验证，本文结论只覆盖本地渲染器。
- **合成音非真人旁白**：用的是正弦波占位，真实口播的音色、情绪、对齐质量属于未测项。
- **上游有 1 个失败测试**：如上，B4 字体微动画审查的测试文案滞后，说明项目测试虽多，仍有维护缝隙。
- **它是 Skill 不是开箱 GUI**：本体是给 Claude Code/Codex 用的技能包，需要配合智能体和它的工作流才能发挥全部价值；直接命令行也能用，但要理解 project.json 结构。
- **音频协议要看清**：代码是 MIT，但 `docs/audio-license-archive/` 下的音频素材有单独的 license manifest，商用时要单独核对，不能默认全部可随意商用。
- **平台效果无法本地验证**：视频发出去涨不涨粉、完播率如何，本地测不了，本文不做这类承诺。

## 六、关键原理：为什么它能把"出片"变成工程

![B1-B8 风格资产与三层审查管线](/images/stickman-video-director/05-architecture.png)

理解了前面的现象，再看架构就具体了。它的核心思路是**声明式分镜 + 本地确定性渲染 + 多层审查门禁**。

第一，分镜是数据不是操作。你在 `project.json` 里声明镜头（shots）、图层（layers）、关键帧（keys），渲染器负责把关键帧插值成连续画面，配合 pose atlas（火柴人姿态库）生成动作。这意味着同一个分镜文件，任何人、任何时间渲染结果都一致——这正是我观察到 sha256 稳定的原因。

第二，渲染完全本地。`@napi-rs/canvas` 负责逐帧绘制、sharp 做图像处理、ffmpeg 负责把画面、旁白、字幕、音效封装成 mp4。AI 只在"想故事、写提示词"这一步可选，真正的出片不依赖网络，也就没有按秒计费和结果漂移。

第三，三层审查门禁是它面向专业生产的关键设计：text review 审文案与时间轴、picture review 审画面资产、visual review 要求独立的人实际看片并记录带时间戳的观察，配合 checkpoint 和渲染缓存，把"我觉得还行"变成可追溯的验收流程。B4 那个失败测试，本质上就是这套审查机制在守护"微动画不能被悄悄抹平"——机制是好的，只是测试文案没跟上。

它还提供完整的 `autopilot.mjs` CLI：从 `init` 搭脚手架、`captions` 对齐字幕、`validate`/`preview` 校验预览，到 `approve` 审批、`render` 渲染，全部输出结构化 JSON，方便接入自动化流水线。

## 七、谁该用，谁先等等

**适合的人**：做无真人出镜解说视频、想要可复用可批量的标准化生产流程的创作者；希望把视频生成纳入版本管理和 CI 回归、重视确定性与可审查性的团队；想学习如何用 project.json + 关键帧 + ffmpeg 搭建本地渲染管线的开发者。它 602 个测试守护、doctor 自检、三层审查，工程成熟度在同类 AI 视频项目里属于上游。

**先等等的人**：期待"输入一句话自动出爆款"、不想碰配置和分镜结构的纯小白——它是 Skill，有学习曲线；无法接入 Claude Code/Codex 等智能体的用户；以及需要真人出镜或影视级画质的场景，火柴人风格本身就是它的边界。至于它在 YouTube/TikTok 上的真实流量表现，这篇文章没有测，建议你先用它免费跑几条样片，结合自己的题材判断，而不是相信任何"月入多少"的宣传。

项目地址：[https://github.com/kaomei/stickman-video-director](https://github.com/kaomei/stickman-video-director)

这是我用实操规范做的又一篇：不读 README 下结论，而是真的渲染出一支 mp4、用 ffprobe 和逐帧联系表验证、把 603 个测试跑完并定位那个失败用例。文中的端到端脚本和完整命令我都留了记录，你照着跑应该能得到同样 11 帧、h264+aac 的产物；如果你跑出的测试结果和我不同，先核对 Node 版本和 ffmpeg 是否齐全，再看是不是上游已经修复了那条 B4 断言。
