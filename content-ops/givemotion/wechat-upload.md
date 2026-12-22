---
title: "改一句视频文案只重渲150帧，givemotion把剪辑变成改代码"
author: "jk"
digest: "givemotion实测：10秒300帧首次渲染9.2秒；改一句文案复用5/10段、重渲150帧4秒，改全局颜色则300帧全重做。附中文片头、数据绑定、安装命令与未验证边界。"
cover: "/root/jackssybinIndex/content-ops/givemotion/covers/cover-ip.jpg"
source_url: "https://github.com/givemotion/givemotion"
theme: "lapis"
---

如果你做产品视频时也遇到过这种麻烦：一个错字、一个价格、一句文案要改，AI 却把整片重新生成，原来确认过的画面也跟着变，那 givemotion 的思路值得试一下。

它不是文生视频模型，而是让 Codex、Claude Code 等 Agent 用 **HTML、CSS、JavaScript** 做动画，再渲染成 MP4。文字是排版出来的，Logo 用真实文件，数字也来自代码，不会被视频模型随手画错。

项目约 598 星，MIT 协议，当前版本 0.1.9。我最关心的是它宣传的“改一处只重渲一部分”，所以没有只跑 `--help`，而是真的渲染了一条 10 秒视频，再分别做了三次修改对照。

![本次自制中文片头静帧](/root/jackssybinIndex/content-ops/givemotion/media/01.png)

## 先看实测：150 帧、4 秒

官方 starter 是 1920×1080、30fps、10 秒，共 300 帧。为了适应本机小内存，我只在渲染时把缩放改成 0.5，得到 960×540，并限制一个 worker、不渲染音轨。

第一次完整渲染，300 帧用了 **9.2 秒**，输出约 619KB 的 MP4。`check` 结果是 0 错误、0 警告，另有一条快速移动可能频闪的提示。

随后我只改第一场景的一句英文：

```diff
- Write a web page. Get an MP4.
+ Write HTML. Render video.
```

日志显示：

```text
reusing 5 of 10 parts
redoing 5 (changed: scene 1)
150/150 frames
done in 4.0s
```

第二、三场景的 5 个分段被复用，只重做第一场景的 150 帧。这个局部更新确实复现了。

但改全局 `--accent` 颜色时，日志直接提示共享样式变化，**300 帧全部重做，耗时 8.2 秒**。所以“改颜色只改一秒”并不成立，关键看修改影响了哪些共享依赖。

完全不改再跑一次，则复用 10/10 段，0 帧重渲，**0.4 秒**完成。

![三次修改的缓存范围和耗时](/root/jackssybinIndex/content-ops/givemotion/media/02.png)

这几次不是严格跑分，耗时会受机器和缓存状态影响。真正值得记住的是：**你主观上改了一处，不等于依赖分析也认为只影响一处。**

## 它到底怎么生成视频

一个合成就是一个 HTML 文件。分辨率、fps、时长写在 `<html>` 上，场景用 `.scene`，`data-sequence` 管理顺序，复杂动画可以用内置的 `gm.timeline`。

渲染时，Chrome 按虚拟时钟停在某一帧，页面计算出这个时刻的样子，再逐帧捕获，交给 ffmpeg 编码。因此同一份代码、参数和随机种子可以重复得到同一版本，不像生成式视频那样每次重新“抽卡”。

![HTML到检查、渲染和修改的流程](/root/jackssybinIndex/content-ops/givemotion/media/03.png)

它还提供三个对 Agent 很有用的检查命令：

- `check`：查文字出屏、遮挡、重叠、字号、对比度、资源错误和部分节奏问题；
- `snapshot`：抽取每个场景的稳定时刻，生成关键帧接触表；
- `review`：按 brief 的节拍生成审阅材料和运动条。

注意，这些工具能发现很多技术问题，却不能判断故事有没有意思、卖点是否清楚。自动检查通过，不等于成片可以直接发布。

![官方starter的六帧接触表](/root/jackssybinIndex/content-ops/givemotion/media/04.png)

## 中文和批量数据也能做

我用 `--props` 给 personalized 示例传入中文名“林夏”和 Pro 套餐，单帧里中文显示正常，没有方框或溢出。截图时数字滚动动画还没结束，所以 30 天显示成 29，并不是数据绑定失败。

接着我写了一条独立的 5 秒中文片头，包含标题、说明和三个实测指标。最终成功渲染 **150 帧、960×540 的 MP4**，中文字体验收通过。视频无配乐、无旁白，只验证画面和编码。

![中文5秒片头实际渲染静帧](/root/jackssybinIndex/content-ops/givemotion/media/01.png)

这里也有一个小教训：不要只看 `check` 的退出码。它对我的片尾仍提示“最后一幕可以保留一点动态”，这类节奏建议需要结合成片判断；自动检查和人眼审片负责的是不同部分。

如果你要做的是多语言欢迎页、不同客户的产品演示，或者每天更新数字的图表，这种数据替换比重新生成视频更合适。

## 想自己改，先看懂这四个地方

一个最小页面不需要 React，也不需要打包。下面这段就是完整骨架：

```html
<html data-width="1920" data-height="1080"
      data-fps="30" data-duration="5">
<body>
  <section class="scene">
    <h1 id="title">Hello Video</h1>
  </section>
  <script>
    gm.timeline('.scene')
      .from('#title', { y: 120, opacity: 0, duration: .7 }, .2);
  </script>
</body>
</html>
```

`data-width` 和 `data-height` 决定画布，`data-fps` 决定帧率，`data-duration` 决定总时长；`.scene` 已经是绝对定位的全屏场景，`gm.timeline` 里的时间以秒为单位。复杂一点时，再用 `data-sequence` 和 `data-duration` 拆场景，用 `data-start` 控制元素何时出现。

我的建议是先把关键静帧做好，再写动画。标题在 1080p 下要足够大，正文也要考虑手机缩放；不要让一个元素同时承担入场、旋转、缩放和长时间移动。每次改完跑 `check`，比最后逐帧找问题省事得多。

## 它和 FFmpeg、Remotion 是什么关系

givemotion 并不是替代 FFmpeg 的编码器。FFmpeg 仍负责最后的视频封装和编码，Chrome 负责画面，givemotion 增加的是合成格式、虚拟时间、动画 API、检查工具、Agent 技能和分段缓存。

Remotion 更适合已经采用 React、希望用组件和编程模型管理视频的团队；givemotion 的差异是直接使用普通 HTML，强调 Agent 文档、自动看帧和局部缓存。这里没有跑两者的同机对比，所以不能据此说谁渲染更快、谁的成片更好。选型时应看团队技术栈、模板复杂度、审阅流程和许可，而不是只看 GitHub 星数。

## 安装前，先准备好这几样

需要 **Node.js 20+、ffmpeg 和 Chrome/Chromium**。本机没有 Chrome 时，它可以下载。先检查环境：

```bash
npx givemotion doctor
```

新建项目：

```bash
npx givemotion init my-video
cd my-video
npx givemotion dev index.html
```

`init` 会同时装好 Claude Code、Codex 的 Skill 和 AGENTS.md。只想给现有项目补 Agent 指令，可以运行 `npx givemotion skill`。

第一次做片，建议别让 Agent 直接跑 40 秒大片。先做 10 秒，按这个顺序验收：

1. `inspect` 看分辨率、fps、时长和帧数；
2. `check` 修掉所有错误，警告也要给出保留理由；
3. `snapshot` 逐帧看文字、Logo 和安全边距；
4. 改一个局部文案，确认缓存只让对应场景失效；
5. 用 ffprobe 检查时长、帧数和音轨。

我还运行了 TypeScript 检查和单元测试：类型检查通过，**30 个单元测试全部通过**。完整 e2e、features 套件、1080p/4K、多 worker、GPU、透明通道、音频和 WebGL 本次没有验证。

## 谁适合，谁先等等

它最适合三类内容：产品片头、UI 或代码演示、真实数据图表。尤其是文字必须准确、需要频繁改数字或做多语言版本的视频，代码化会比生成式视频更容易维护。

如果你要真实人物、海滩、产品实拍等画面，它帮不了你，仍需要拍摄或视频模型生成素材。如果你完全不想碰 HTML，只想要拖拽时间线和云端协作，也要先评估学习成本。

官方公开过与 Remotion、HyperFrames 的盲评和成本对比，但那些结果来自特定模型、机器和 prompt，不能简单理解成“它一定最强”。README 里 12 种风格的耗时和 token 也是 Gemini 测试，不是我这次的本机数据；我的 9.2 秒更不包含 Agent 写代码和改稿时间。

我认为它最有价值的地方，是把视频从一次性生成结果，变成了可以放进 Git、逐次修改和自动渲染的源码产物。它不会替你解决创意，但能让“改一个错字，其他已确认的部分不要变”这件事变得可控。

点击「**阅读原文**」直达项目，下面也有纯文本地址。中文测试 MP4 和完整命令已放在网站版。

https://github.com/givemotion/givemotion

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
点击「**阅读原文**」直达项目 GitHub，下面也有纯文本地址：
https://github.com/givemotion/givemotion

相关阅读：
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [用了三个月 Claude Code，我终于装上了 ADHD 输出模式](https://mp.weixin.qq.com/s/pvpTovUEWocgSWsRlcXHbA)
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [DeepSeek官方出了22份接入指南，覆盖Claude Code到Copilot，配置只要3分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)

> 实测声明：givemotion 0.1.9，Node 22、ffmpeg 7.0.2。官方 starter 在 960×540、单 worker、无音轨下首次渲染 300 帧 9.2 秒；局部文案改动重渲 150 帧 4.0 秒，全局颜色改动重渲 300 帧 8.2 秒，同文件缓存重跑 0.4 秒。中文 5 秒 150 帧渲染成功；typecheck 和 30 个单测通过。未验证完整 e2e、音频、1080p、多 worker、GPU 和自主成片。
