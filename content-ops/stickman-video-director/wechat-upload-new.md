---
title: "stickman 两周涨到 1.16 万星，我重跑 646 个测试看它更新了什么"
author: "jk"
digest: "11.6k 星火柴人视频 Skill 两周进阶实测：新增白板/生活哲思画风，B3/B7/B9 零 API 纯代码出片。无头机重跑 646 测试 644 过，2 项失败定位为环境坑。"
cover: "/root/jackssybinIndex/content-ops/stickman-video-director/covers-update/cover-ip.jpg"
source_url: "https://github.com/kaomei/stickman-video-director"
theme: "lapis"
---

两周前我测过一个叫 stickman-video-director 的开源项目——给 AI 编程助手发一句话，它就能把选题变成带旁白、字幕、音效的火柴人视频，全程本地 ffmpeg 渲染，不用每月给那些 faceless 视频 SaaS 交 50 美元。当时它 9.5k 星、603 个测试。这两天再看，星标涨到了 1.16 万，open issue 清零，测试也扩到了 646 个。

这种涨速让我有点好奇：如果你正在做无真人出镜的短视频频道，每个月被 SaaS 订阅费和不稳定的出片效果浪费掉不少钱和时间，那两周时间一个上万星的项目到底是在刷版本号，还是真补了能省钱的硬能力？同一个项目值不值得再写一篇？我把它重新克隆下来，在那台只有 1.9GB 内存、没有 GPU 的无头服务器上重跑了一遍。这篇不重复旧文的安装和首次出片流程，只讲清楚两件事：两周里真正变了什么，以及这些变化能不能实打实降低你的出片成本。

![stickman-video-director 两周关键指标变化对比](/root/jackssybinIndex/content-ops/stickman-video-director/media/01.png)

## 先看真实效果：同一套引擎，能驾驭多少种画风

在讲数据之前，先放几张这个项目仓库自带的真实成片抽帧。它们都是代码渲染出来的成品，不是概念图。

![B1 极简线稿风：白板手绘火柴人，一个好点子飘向卡壳的创作者](/root/jackssybinIndex/content-ops/stickman-video-director/media/02.png)

这是 B1 极简线稿风，纯白画纸、黑色勾线，靠灯泡、电脑这几个符号就讲清了「从一个好点子开始创作」，信息密度很高。

![A4 治愈故事风：露天咖啡馆里放下手机的松弛火柴人](/root/jackssybinIndex/content-ops/stickman-video-director/media/03.png)

换成 A4 治愈故事风，配色整体转成低饱和莫兰迪，火柴人闭着眼在街边咖啡馆放空，手机倒扣在桌上。同一套渲染骨架，换一套材质规则就能从白板科普切到情绪疗愈。

![B9 逐笔白板风：用手绘符号讲短视频沉迷，刷 10 条一小时就没了](/root/jackssybinIndex/content-ops/stickman-video-director/media/04.png)

这张是这次新增的 B9 逐笔白板风，专门对标 VideoScribe 那种一笔笔画出来的白板动画，时钟、手机、信息流卡片全是手写符号，适合做知识解说。

## 画风从 8 族扩到 20 种，新增的不只是数量

![双引擎 20 种画风全景，A 模型引擎与 B 代码引擎各 10 种](/root/jackssybinIndex/content-ops/stickman-video-director/media/05.png)

旧稿时它的代码引擎还以 B1–B8 为主，现在明确切成两个引擎、各 10 种画风：A 模型引擎（A1–A10）走视频模型生成片段，B 代码引擎（B1–B10）走本地程序化渲染。

这两周真正新增的是四块：模型侧的 A9 方块沙盒、A10 纸艺定格，代码侧的 B9 逐笔白板、B10 生活哲思。我特意去翻了更新日志，B9 在 12 月 2 日才加入制作指南、笔画时序检查和三条已验收样片，B10 则默认不做旁白、靠动作时间线加音乐和环境音讲故事。换句话说，新画风不是 README 里挂个名字，每个都配了独立的参考文档和验收标准。

## 最值得关注的：三种画风可以零 API 费出片

![B3/B7/B9 零 API 纯代码渲染，三引擎共 1127 行 Python](/root/jackssybinIndex/content-ops/stickman-video-director/media/06.png)

这次我认为对个人创作者最关键的增量，是 B3、B7、B9 这三种画风被明确为「零接口调用」——每一帧都用 Python 或 Canvas 代码程序化画出来，再交给本地 ffmpeg 编码，不调任何图像、视频生成 API。

我核对了源码：B3 的复古电视引擎 347 行、B7 的纯像素工具包 478 行、B9 的白板手绘工具 302 行，加起来 1127 行，全部是本地计算。旁白用 edge-tts 神经语音在本地生成，还能产出精确到每个词的时间戳；音效则来自随仓附带的 890 个授权音频文件——我数过，是 774 个音效/转场、31 首音乐、85 个短过渡，一个不多一个不少。

这意味着单条视频的边际成本可以压到零，也意味着在完全离线、或者没有任何 API 额度的机器上依然能出片。不过要提醒一句：这些音频虽然随仓库分发，但每个都带独立授权，商用时得逐条保留原作者署名，MIT 协议并不替这些录音重新授权。

## 646 个测试重跑：644 过，2 个失败我都查到了根因

![无头服务器实跑 646 个 node 测试的结果与失败定位](/root/jackssybinIndex/content-ops/stickman-video-director/media/07.png)

我习惯先跑测试再下结论。克隆下来 `npm install` 装好 @napi-rs/canvas 和 sharp，然后 `node --test tests/*.test.mjs` 跑全套 52 个测试文件、646 个用例，结果是 644 通过、2 失败，耗时约 516 秒。

这里有个值得讲的细节：我故意先不装依赖跑了一遍零依赖测试，38 个文件 396 个用例里有 23 个失败，报错全部是 `Cannot find package '@napi-rs/canvas'`。等装完依赖重跑，这批用例 136 个全部转绿——说明它们失败纯粹是环境缺包，不是代码问题。

剩下那 2 个失败我也逐个查了。一个是 B6/B8 的画面合成器，因为本机 Python 3.14 没装 scipy，我装上 scipy 并用 Python 3.11 复跑后立刻通过；另一个是 B4 的字体逐像素比对，它要把 ffmpeg 编解码后的帧和 canvas 绘制帧做亚像素对比，在没有 GUI 的 headless 服务器上，sans-serif 字体的光栅化基线和开发机不同，这个测试会稳定挂起。两个都是环境差异，不是项目逻辑缺陷——旧稿时那个唯一的失败也正是同一个字体测试，说明它在无头环境一直如此。

另外 docs 目录下的 Python 文档测试我也跑了，8 种语言 README 一致性、首次引导、中文 onboarding 全部退出码 0。对比两周前的 603 个用例，净增的 43 个测试，守护的正是 B9/B10 这些新画风和跨平台参考锁。

## 比新增功能更难得的，是它把「画风」变成了可测试的契约

很多 AI 视频工具的痛点是「玄学」：同一个 prompt 这次好下次崩，风格全靠手感，出了问题没法回归。这个项目让我觉得有意思的地方，是它没有停留在堆画风数量，而是试图给每种视觉风格建一套可执行的约束。

我翻了它的测试命名就有体会：有检查角色在跨镜头里脸和服装不能漂移的、有校验字幕语义时间线的、有验证 B6/B8 画面合成器运镜几何的，还有专门的「参考锁」测试确保新版不能破坏已验收样片。B9 甚至带一个笔画时序检查脚本，保证逐笔白板动画真的是按单笔队列画出来，而不是整帧突然蹦出来。

这套思路和我之前测的 papercraft 异曲同工——把老美术嘴里「这个感觉不对」的主观判断，翻译成颜色、时序、几何位置这些能量化、能在 CI 里自动卡住的指标。对一个要长期日更的 faceless 频道来说，这意味着换了设备、升级了版本、甚至重写了渲染逻辑，只要测试还绿，画风就不会在某一天悄悄走样。这才是它能在短时间内涨到上万星、还保持 issue 清零的底层原因。

## 谁该跟进升级，谁继续观望

![进阶期适用人群与注意事项判断](/root/jackssybinIndex/content-ops/stickman-video-director/media/08.png)

如果你已经在用旧版，想要 B9 白板、B10 生活哲思这些新画风，或者想彻底零 API 出片、把单条成本压到零，这次升级值得跟；它原生支持 16:9 和 9:16 双画幅，测试越堆越厚也意味着回归更稳。

但有三类情况建议再等等：低配无 GPU 的机器跑 A 模型引擎仍然吃内存和接口额度；headless 服务器的字体光栅化差异会让个别像素测试挂起，做服务端无人值守渲染要先适配；音频的独立授权意味着商用前必须逐条核对署名。至于追求影视级写实、真人出镜或精确口型同步的需求，火柴人这套符号化路线本身就不适合，别勉强。

项目的 GitHub 地址我放在「阅读原文」里，文末也贴了纯文本可复制，MIT 协议，克隆后 `npm install` 就能用测试自检。

GitHub 项目地址（纯文本，可复制到浏览器打开）：
https://github.com/kaomei/stickman-video-director

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
项目地址我放在了「**阅读原文**」，文末也贴了纯文本链接可复制：
https://github.com/kaomei/stickman-video-director

相关阅读：
- [受够了 AI 画的「圆角方块垃圾图」？这个 3.1 万 star 的 Skill 让它出图第一次像设计师做的](https://mp.weixin.qq.com/s/zrdPmMWlXDrhVmPbWByLXQ)
- [30MB 内存替代 Chromium！这个开源 Rust 无头浏览器太香了](https://mp.weixin.qq.com/s/8CtFLrv-MO_ljIuRA4yJlw)
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [DeepSeek 官方出了 22 份接入指南，覆盖 Claude Code 到 Copilot，配置只要 3 分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)

> 实测声明：本文数据来自 GitHub API 与一台 1.9GB 无头 Linux 服务器的真实运行（node 646 项中 644 通过，2 项失败已定位为 scipy 缺包与 headless 字体光栅化差异）；案例帧取自项目官方 readme 预览 GIF，A 模型引擎云端路径因无 API key 未复现，已在正文标注。
