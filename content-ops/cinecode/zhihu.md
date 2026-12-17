# 如何评价开源项目 cinecode：AI 不用文生视频模型，而是写代码把每一帧做成电影

AI 做视频一定要走文生视频模型吗？3506 星的 cinecode 给出了另一种答案：让 AI 编程 agent 写剧本、写场景代码、设计声音，再用 Chrome 逐帧渲染，最后交给你一个 MP4。它不是模型，也不是独立剪辑软件，而是一套装进 Claude Code、Cursor 等工具里的电影制作技能包。

我在 1.9GB 内存、无 GPU 的无头 Linux 上跑了它的测试和渲染。这篇文章讲清楚它的工作原理、安装方法、实测结果，以及哪些能力我没有复现。

## 一、它和文生视频模型的根本区别

![官方示例《Motor》的代码渲染静帧：风格化巨浪](/root/jackssybinIndex/content-ops/cinecode/images/cases/motor.jpg)

*官方《Motor》静帧，来自仓库 docs/media，非本机生成。*

文生视频模型直接生成像素，优势是画面想象力和真实感，短板是可控性：同一提示词结果不同，改一句字幕可能要整段重来，文字和品牌元素也容易出错。

cinecode 把场景写成时间的函数：镜头运动、光线、字幕、音效都由代码和提示表决定。于是同一帧可以确定性重渲染，脚本能检查首帧运动、主体动作、字幕可读性、响度和重复画面，修改文案或镜头也只影响对应时间段。它更像一个程序化影视引擎加一套剧组工作流程，而不是抽卡器。

代价也很明显：画面以 Canvas 2D、three.js、后期质感和风格化视觉为主，不等于一键生成真人实拍，并且需要你在节拍表、风格帧和草稿阶段做审美决策。

## 二、制作流程：先确认剧本和风格，再渲染

![cinecode 六步制作流程](/root/jackssybinIndex/content-ops/cinecode/images/01-pipeline.png)

一次制作分六步：说出创意；选择模式和用途；查看逐秒节拍表与导演卡；先确认两个场景的风格静帧；看低清草稿并由独立观看者审看；全尺寸渲染并做 −14 LUFS 声音母带。

我认为最关键的是「先看两个场景再全面动工」和「草稿必须展示」这两个约束。它们把返工控制在早期，而不是等全片渲染完才发现方向错了。Claude Code 的守护钩子还会在剧本未展示就发问、草稿未展示、确认后提前停下等错误发生时实时拦截；Cursor、Codex 能跑脚本和质检，但没有这些钩子。

## 三、快速模式和电影模式

![两种模式对比](/root/jackssybinIndex/content-ops/cinecode/images/02-modes.png)

快速模式用单个自包含 `film.html`，Canvas 2D 或 three.js 加 Web Audio，适合一分钟以内的广告、科普、社交短片，最长约 3 分钟，大约 3 次确认和两轮草稿修改。

电影模式按路线图、剧本、风格帧、动态分镜、逐镜头渲染推进，支持八种风格预设、调研与档案素材、分层声音、旁白和子 agent 并行，适合五分钟以上纪录片或叙事短片，确认约 6 到 8 次。

用途还分为电影感影片和广告产品片。后者会检查品牌专属性，使用品牌色和字体，输出 9:16、1:1、16:9 三种画幅并加行动号召。另有 MV 节拍卡点、参考视频形式迁移、按逐词转录剪辑自有素材等功能。

## 四、安装和第一部片

环境需要 Node.js 22+、Python 3.9+、ffmpeg 和 Chrome/Chromium/Edge，桌面使用建议有可调用的 GPU。Python 脚本只用标准库，不需要安装一堆依赖。

Claude Code 安装：

```bash
git clone https://github.com/sarpstar/cinecode.git ~/.claude/skills/cinecode
```

Cursor 安装：

```bash
git clone https://github.com/sarpstar/cinecode.git ~/.cursor/skills/cinecode
```

安装后新开会话，并新建一个空的影片项目目录，不要在技能仓库里创作。然后输入：

```text
我们用 cinecode 做一部 30 秒竖屏科普短片：
为什么天空是蓝色的。不要旁白，配轻音乐，风格由你推荐。
```

之后按推荐项选择模式与用途，确认节拍表、两个风格静帧和草稿。最终 MP4 会放在项目根目录。更新时只需对 agent 说「更新 cinecode」，并保持只有一份技能副本。

## 五、无头服务器实测：252 项测试与 192 帧渲染

![测试与渲染证据](/root/jackssybinIndex/content-ops/cinecode/images/04-test-evidence.png)

测试环境为 Python 3.11、Node 22、ffmpeg 7.0.2、Chromium 1208。运行：

```bash
python3 -m unittest discover -s tests
```

结果收集 252 项测试，75.75 秒完成，整体 `OK (skipped=22)`，退出码 0。准确地说，其中 22 项按环境条件跳过，并非 252 项全部实际执行。

随后我用仓库自带的 8 秒空白快速模式模板验证渲染。probe 显示 Canvas 2D、1080×1920、192 帧、24fps。root 下 Chrome 首次启动失败，提示不支持无 `--no-sandbox` 运行；capture.mjs 可通过 `--flags "--no-sandbox"` 透传该参数。解决后，192 帧全部渲染、0 跳过，38.8 秒得到 8 秒 H.264 竖屏 MP4；音频单独导出为 48kHz、双声道 WAV，再用 ffmpeg 合成 AAC 音轨。

![本机实际渲染的第 96 帧](/root/jackssybinIndex/content-ops/cinecode/images/cases/my-render-frame96.jpg)

*这是本机实际渲染的第 96 帧，只是空白模板的粒子画面，不是 AI 创作的剧情场景。它证明渲染和编码链路可用，不能证明完整影片创作能力。*

## 六、真正的积累是影视方法论

![技能包结构](/root/jackssybinIndex/content-ops/cinecode/images/03-anatomy.png)

这套仓库包含 37 个 Python/JS 脚本、24 份参考文档、58 个风格文件。真正有价值的不只是 capture 和 ffmpeg 封装，而是 references 里的写作、运镜、灯光、声音、字体和广告/纪录片方法：结尾先行、初稿删减、镜头情绪词表、手机可读性、对白电平、−14 LUFS 母带、品牌专属性、素材授权日志等。

它把审美决策拆成 agent 能执行和检查的步骤，但不替代导演判断。风格配方涵盖木刻、浮世绘、皮影、剪纸、ASCII CRT、蓝图、合成波等；方向板可参考真实电影剧照的氛围与色板，剧照本身不直接进入影片。

## 七、它在工具谱系里的位置

把 cinecode 和常见方案放在一起看，边界会更清楚。剪映这类时间线编辑器适合手工剪辑、口播和模板化包装，所见即所得，但重复劳动和批量变体仍要人工操作；文生视频模型适合快速获得难以实拍的镜头，但精确控制文字、品牌、时长和修改成本较高；Remotion 这类代码视频框架适合前端团队用 React 做数据驱动视频，却不包含剧本访谈、风格参考、声音设计和独立审看这一整套 Agent 流程。

cinecode 更接近后两者的结合部：底层是可编程的画面与音频，上层是面向 AI agent 的电影制作方法论。它的潜在优势在系列化和批量化——同一格式保存后，下一集可以复用；广告可以从一套品牌规范生成多种画幅；科普片的图表和字幕可以由数据驱动。反过来说，如果你只是想剪一段旅行 vlog，或者需要真人出镜的口播，它并不是最省事的选择。

## 八、边界与结论

![官方版画风格示例《The Mail Train》](/root/jackssybinIndex/content-ops/cinecode/images/cases/tren.jpg)

*官方《The Mail Train》静帧，版画风格。*

适合已经使用 Claude Code/Cursor、愿意多轮确认，且需要精确控制品牌、文案、画幅和节奏的开发者或内容团队。工具 MIT 免费，不用旁白时没有必需的第三方 API 费用，但会消耗模型额度与渲染时间；电影模式需要更好的 GPU、几 GB 磁盘和更长时间。

本次**没有复现**：让 agent 从零创作完整剧情片、电影模式 three.js/GPU 渲染、Gemini/ElevenLabs 旁白、十分钟纪录片、MV 卡点和自有素材剪辑。模板渲染成功不能外推成「任意大片都能在无 GPU 服务器完成」。官方示例图也均来自仓库，而非本机生成。

![官方竖屏科普示例](/root/jackssybinIndex/content-ops/cinecode/images/cases/gokyuzu.jpg)

*官方 45 秒竖屏科普示例《Gökyüzü neden mavi?》。*

总体评价：如果你想要零操作、一键真人级视频，它不合适；如果你接受代码生成的风格化画面，并希望把 AI 视频变成可修改、可质检、可复现的流程，cinecode 是一个值得亲手试一次的开源工作流。

#AI视频 #ClaudeCode #开源项目 #程序化生成 #ffmpeg
