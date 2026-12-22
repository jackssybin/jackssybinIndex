---
title: "改一句视频文案只重渲150帧，givemotion把剪辑变成改代码"
date: 2026-12-22T17:55:00+08:00
slug: givemotion
description: "实测 598 星 MIT 视频引擎 givemotion 0.1.9：用 HTML/CSS/JS 做动画并渲染 MP4。官方 starter 在 960×540、30fps 下完成 10 秒 300 帧，首次渲染 9.2 秒；同文件重跑复用 10/10 段、0.4 秒；只改第一场景一句文案后复用 5/10 段、重渲 150 帧、4.0 秒；改全局 accent 会导致 300 帧全部失效。另完成中文 5 秒 150 帧片头、--props 数据绑定单帧、snapshot、typecheck 和 30 个单元测试。讲清 Node/ffmpeg/Chrome 安装、check/snapshot/review、缓存边界、官方 AI 评测成本及未验证的音频/1080p/多 worker。"
keywords: ["givemotion", "AI 视频", "程序化视频", "HTML 转 MP4", "Codex", "Claude Code", "FFmpeg", "动效"]
categories: ["开源实测"]
tags: ["AI 视频", "程序化视频", "Codex", "Claude Code", "开源"]
cover: "/images/givemotion/chinese-demo.png"
---

用 AI 做产品片头或教程视频，最让人崩溃的往往不是生成第一版，而是改第二版。

标题里有一个字错了，或者某个数字要更新，视频模型可能把整段重新生成。画面、角色、镜头和配音跟着发生变化，原来已经确认的细节又要重新检查。程序化视频工具想解决这个问题：文字、Logo、图表和时间线都由代码控制，改哪里就编辑哪里。

givemotion 是其中一个选择。它约 **598 星，采用 MIT 协议**，让 Codex、Claude Code、Cursor 等 Agent 用 HTML、CSS 和 JavaScript 制作动效，再通过无头 Chrome 与 ffmpeg 渲染成 MP4。官方强调零运行时 npm 依赖、文字和 Logo 不会被模型“画错”，以及分段缓存。

我没有让 AI Agent 自由制作一部大片，而是先验证更具体的事情：**官方示例能否渲染，中文是否正常，数据能否替换，以及改一句文案到底会重渲多少帧。**

![本次自制的中文 givemotion 片头静帧，显示150帧局部重渲、4.0秒和10/10缓存](/images/givemotion/chinese-demo.png)

*这是本次自制的 5 秒中文测试片静帧，不是官方样片。文末附 MP4 下载地址。*

## 一、它的工作方式：HTML 是源文件，MP4 是产物

givemotion 当前 `package.json` 和 Skill 版本都是 **0.1.9**，仓库 main 最后一次提交在 2026 年 12 月 17 日。它不是文生视频模型，也不负责生成真实拍摄素材；你可以把它理解为一套面向 Agent 的网页动效格式、检查工具和渲染器。

一个合成就是一个 HTML 文件。`<html>` 上声明宽高、fps 和时长，`.scene` 表示场景，`data-start`、`data-duration`、`data-sequence` 控制时间，`gm.timeline` 用来编写更精细的动画。运行时会注入 `window.gm` 和预设样式，不需要先搭一套 React 工程。

渲染时，浏览器使用虚拟时钟定位到某一帧，CSS 动画、Web Animations、计时器、`requestAnimationFrame`、Canvas 等按视频时间求值，再逐帧捕获并交给 ffmpeg。这样同一输入、参数和随机种子可以得到可复现的结果。

![givemotion 从 HTML、检查、逐帧渲染到按意见修改的流程](/images/givemotion/01-workflow.png)

它还给 Agent 提供了三类“自己看视频”的工具：

- `check`：检查文字裁切、出屏、遮挡、重叠、字号过小、低对比、资源损坏、脚本错误，以及部分节奏问题。
- `snapshot`：读取时间线，抽取各场景和镜头稳定时刻，生成关键帧与 contact sheet。
- `review`：围绕 brief 的时间节拍生成审阅材料、运动条和评分参考；另有 `analyze` 分析参考视频。

这里要注意，**自动检查只能覆盖一部分技术和节奏问题**。它不能替你判断故事是否好笑、卖点是否清楚、音乐情绪是否合适。

## 二、先跑通官方 starter：300 帧、10 秒 MP4

我的环境是 Node **v22.22.0**、ffmpeg 7.0.2，已有所需的 Chromium headless shell，因此没有额外下载浏览器。在仓库中直接运行 CLI：

```bash
node src/cli.js doctor
node src/cli.js init /tmp/gm-demo/starter
cd /tmp/gm-demo/starter
node <仓库路径>/src/cli.js inspect index.html
node <仓库路径>/src/cli.js check index.html
```

`inspect` 显示官方 starter 为 **1920×1080、30fps、10 秒、300 帧**。`check` 的结果是 **0 errors、0 warnings、1 条 style note**，提示某个快速移动可能产生频闪，需要看帧或考虑动态模糊。

为了适应只有约 1.9GB 内存的测试机，我只在渲染命令上把缩放设为 0.5，并限制一个 worker：

```bash
node src/cli.js render index.html \
  -o out/starter-540.mp4 \
  --scale 0.5 --workers 1 --muted
```

实际结果：

- 输出 **960×540、30fps、10.000 秒、300 帧**；
- 首次完整渲染耗时 **9.2 秒**，日志平均约 32.4fps；
- MP4 大小 **633,436 bytes**，无音轨；
- 渲染退出码为 0。

这不是 1080p 性能测试，也不是多 worker 或 GPU 基准。它只证明这条官方模板在本机、这个分辨率和单核浏览器配置下能完整跑通。

![官方 starter 的六个关键时刻接触表](/images/givemotion/cases/starter-sheet.png)

`snapshot` 生成的六帧里，标题、三张卡片和 `300 frames` 数字均完整，没有发现中文乱码——该模板本身是英文。第 0 秒首帧接近空白，是元素入场前的状态；如果你做的是信息流广告，首帧是否应该立即出现品牌或钩子，仍需要单独设计，不能因为模板能渲染就直接采用。

## 三、改一句文案，究竟会重渲多少

givemotion 最吸引人的说法是“只重做改变的那 1–2 秒”。我没有直接接受这个结论，而是在同一条 starter 上做了三次对照。

**第一次：完全不改，再次渲染。**

```text
reusing 10 of 10 parts from the last render
redoing 0
done in 0.4s
```

**第二次：只修改第一场景的一句英文副标题。**

```diff
- Write a web page. Get an MP4.
+ Write HTML. Render video.
```

日志显示：

```text
reusing 5 of 10 parts
redoing 5 (changed: main > section.scene:nth-of-type(1))
150/150 frames
done in 4.0s
```

也就是第一场景对应的 5 个分段失效，共重渲 150 帧；第二、三场景的 5 个分段被复用。

**第三次：修改全局 `--accent` 颜色。**

```text
redoing every part: shared code, styles or files changed
300/300 frames
done in 8.2s
```

全局样式被所有场景共享，因此不能把“改颜色”一概理解成只重渲一个镜头。

![三次缓存实验的复用分段、重渲帧数和耗时](/images/givemotion/02-cache-test.png)

这三次操作不是严格的性能 benchmark：缓存状态、改动类型和编码过程不同，耗时不能外推到所有视频。但它清楚说明了一个工程边界：**局部渲染的关键不是“你主观上只改了一处”，而是依赖分析认为哪些分段的输入发生了变化。** 改局部文案和改全局主题色，失效范围完全不同。

对实际工作流的启示是：如果有多个语言版本或产品模块，尽量把全局品牌变量、共享组件和各场景内容组织清楚。一次全局 token 修改可能合理地触发全片重建，而局部数据更新更可能命中缓存。

## 四、数据绑定和中文片头也跑了一次

示例 `examples/personalized/index.html` 支持从 `gm-data` 或 `--props` 读取姓名、套餐、颜色和天数。我执行了单帧测试：

```bash
node src/cli.js still examples/personalized/index.html \
  -t 2.5 -o personalized-lin.png \
  --props '{"name":"林夏","plan":"Pro","color":"#22c55e","days":30}'
```

“林夏”和 `Pro plan` 正常显示，没有中文方框或布局溢出。截图时数字滚动动画还在进行，所以画面显示 29 而不是最终的 30；这不是数据没有传入，而是采样时刻位于计数动画过程中。

![--props 传入中文名“林夏”和 Pro 套餐后的实际单帧](/images/givemotion/cases/personalized-lin.png)

然后我写了一个独立的 5 秒中文片头，使用系统 Noto CJK 字体、三个指标卡和简单入场动画。`check` 返回 0 errors、1 条结尾节奏 warning；随后以 960×540 成功渲染 **150 帧 MP4**。

[下载本次中文实测 MP4](/images/givemotion/chinese-demo.mp4)

这条片子的指标数字来自前面的真实缓存实验，但视频本身没有配乐和旁白。我没有验证 Kokoro 或其他 TTS、字幕对齐、音乐节拍和音频混合。

## 五、它与 FFmpeg、Remotion 的关系

givemotion 不是 FFmpeg 的替代品。Chrome 负责把 HTML 在指定帧的状态捕获下来，FFmpeg 负责编码和封装，givemotion 自己负责合成格式、虚拟时钟、动画 API、检查流程和缓存。把它理解成“Agent 友好的 HTML 视频制作层”更准确。

与 Remotion 相比，givemotion 不要求 React 组件模型，直接写普通 HTML/CSS/JS；Remotion 的优势则是 React 生态、组件复用和成熟的编程式视频工作流。本次没有进行同机、同脚本的对比渲染，因此不对两者的速度、成片质量或成本下结论。项目 README 中的官方盲评只能作为进一步研究的线索，不能替代自己的模板验证。

选型时建议先拿一个真实需求做 10 秒样片，比较四件事：写出符合要求的画面需要多少轮、自动检查发现了多少问题、修改后缓存命中多少、团队是否愿意长期维护这套源码。

## 六、安装与第一次制作流程

官方要求 **Node.js 20+ 和 ffmpeg**。Chrome 可以由本机提供，也可以通过 `npx givemotion install` 下载。先运行：

```bash
npx givemotion doctor
```

新项目：

```bash
npx givemotion init my-video
cd my-video
npx givemotion dev index.html
```

`init` 会生成 starter，并安装 Claude Code、Codex 所需的 Skill 副本和 AGENTS.md。已有项目只想加入 Agent 指令时，可以单独运行：

```bash
npx givemotion skill
# 或所有项目共用
npx givemotion skill --global
```

然后可以直接对 Agent 说：

```text
做一条 15 秒的产品介绍视频，1920×1080，中文旁白暂不需要。
先做 2–3 个关键静帧给我确认，再写动画。
完成后运行 check 和 snapshot，检查文字裁切、对比度和节奏，
最后渲染到 out/video.mp4。
```

建议第一次验收按这个顺序：

1. `inspect` 的分辨率、fps、时长和帧数是否符合预期；
2. `check` 是否为 0 error，warning 是否有明确理由；
3. `snapshot` 的稳定帧里，文字和 Logo 是否完整；
4. 改一句只影响某场景的文案，观察日志复用了多少分段；
5. 用 ffprobe 检查最终编码、帧数、时长和是否有音轨。

本次从源码仓库运行 CLI，使用的是 `node src/cli.js`；上面的 `npx givemotion` 是官方给读者的安装方式。两者版本都应核对为 0.1.9，避免把不同版本的缓存行为混在一起。

## 七、测试、官方评测和未验证部分

我运行了 TypeScript 检查和单元测试：

```text
tsc -p .：退出码 0
node test/unit.test.js：30 tests，30 pass，0 fail
```

没有运行完整 `npm test` 中的 e2e 和 features 套件，因此不能宣称全量测试通过。`npm install` 使用了 `--ignore-scripts`，只准备 TypeScript 开发依赖；引擎本身没有运行时 npm 依赖。

官方 README 还公开了多轮与 Remotion、HyperFrames 的盲评、代码行数、渲染时间和 token 成本。那些实验有特定模型、prompt、机器和评分样本，不能简化成“givemotion 一定更好”。官方也明确写到样本小、每 brief 只有一到两次运行，AI 评审看的是帧和低帧率条带。

尤其是 12 种风格的耗时和 token，来自 Gemini 4 Neon 在 2026 年 12 月的测试，不是我在本机用当前模型生成的成本。我的 9.2 秒只包括这条简单 starter 的渲染，**不包括 Agent 写代码、反复检查、等待模型和修改的时间**。

本次未验证：

- 1920×1080 或 4K 完整渲染、多 worker 字节一致性；
- GPU 编码、透明 ProRes/WebM、H.265/AV1；
- 配乐、旁白、节拍和字幕；
- three.js/WebGL、复杂粒子和长视频；
- `review`、`analyze`、MCP 或真实 PR/UI 录制；
- macOS、Windows 和完整 e2e 测试；
- 让 Codex/Claude 从一句话独立完成一条高质量成片。

## 八、谁适合用，谁应该先等等

适合：

- 产品发布、功能演示、代码讲解、数据图表等**文字和数字必须准确**的视频；
- 需要频繁更换姓名、语言、价格、指标的模板化内容；
- 已经熟悉 HTML/CSS，或希望让 Coding Agent 直接维护视频源码的团队；
- 想把视频纳入 Git、代码评审和自动化渲染流程的人。

建议先等等：

- 需要真实人物、实拍场景或复杂电影感镜头的人；
- 希望完全不写代码、只靠拖拽时间线的人；
- 期待 Agent 一次就产出成熟叙事，不愿做关键帧和节奏审阅的人；
- 需要成熟云端协作、素材库和多人审片流程的团队。

givemotion 的核心价值不是“免费版 Sora”，而是把视频变成可版本管理、可精确修改、可重复渲染的代码产物。它能降低改稿和模板化生产的成本，但不会自动替代导演、文案和审美判断。

如果你本来就在用 Codex 或 Claude Code，并且视频以界面、图表、文字和 Logo 为主，值得先用一条 10 秒小片验证自己的修改流程，再决定是否投入完整模板。

项目地址：https://github.com/givemotion/givemotion
