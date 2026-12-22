---
title: "AI做的科普图只会好看？Visualize让你拖动参数并核对来源"
author: "jk"
digest: "Visualize实测：队列到达60/90/95对应15/90/190ms，LRU容量3第7步淘汰D；typecheck、12+43项测试通过。讲清模型驱动、Evidence来源、Preview边界与浏览器QA未完成部分。"
cover: "/root/jackssybinIndex/content-ops/visualize/covers/cover-ip.jpg"
source_url: "https://github.com/Aaryan1524/Visualize"
theme: "lapis"
---

很多 AI 科普图只能看，不能问。

它可以把服务器画得很漂亮，却回答不了「到达率接近饱和时，等待为什么突然变差」；也可以画出 LRU 的几个键，但你没法把容量从 4 改成 3，亲自看看第 7 步淘汰谁。

如果你也遇到过「图做好了，数字却对不上」的麻烦，Visualize 想补上的就是这一层。这个项目约 **2517 星、MIT 开源**，让 Codex、Claude Code 等 Agent 生成可交互的离线课程：底层模型计算状态，画面和读数一起变化，读者先预测再调参，还能查看来源与模型限制。

我用 Node 24 跑通了队列公式和 LRU 示例。最值得讲的不是又一个 HTML，而是它把**模型、画面、测验和证据**放到了同一条链路里。

![官方 ATP 合酶课程示例](/root/jackssybinIndex/content-ops/visualize/media/01.jpg)

*官方课程预览，不是本次生成的生物课件。*

## 它不是“会动的 SVG”，核心是可执行模型

Visualize 的包版本和 SKILL 版本都是 **4.1.0**。main 最新提交标题里有 V5，但不代表 semver 已升到 5.0。

它有两类主要引擎：A 偏空间结构，适合机械、设备和 3D 剖切；C 偏图表，适合算法、协议和数据流。

真正的核心是 `simModel`。参数、预设和步骤进入模型后，计算结果同时驱动场景、实时读数和挑战题。编译器再把这些内容打包成一个离线 HTML。Interactive 适合直接调参，Studio 适合按字幕逐步播放，两者共用渲染器和实验状态。

![模型驱动场景、读数、挑战和证据](/root/jackssybinIndex/content-ops/visualize/media/02.png)

这和直接让 AI 画动画的区别是：你改的是输入，页面重新计算，而不是播放一段预先做好的轨迹。

## 队列实验：60 到 90，等待为什么是 6 倍

我先跑了仓库自带的 M/M/1 队列 spec。它的假设写得很明确：单个 FIFO 服务器、Poisson 到达、指数服务时间、无限缓冲。

本机 Node 22 不满足要求，我在 `/tmp` 隔离安装 Node **v24.24.0**，没有改全局环境。然后执行：

```bash
corepack pnpm install --frozen-lockfile
node scripts/spec.mjs validate examples/specs/queue-latency.spec.json
node scripts/spec.mjs build examples/specs/queue-latency.spec.json --out /tmp/queue.html
```

校验结果为 4 个实体、3 条关系、2 个步骤；普通构建生成约 943KB 的 HTML，并明确提示 `Preview only`。

它使用的平均排队等待公式是：

```text
waitMs = 1000 × arrival / [capacity × (capacity − arrival)]
```

容量固定 100 req/s，到达率为 60、90、95 时，结果分别是 **15ms、90ms、190ms**。60 到 90 正好是 6 倍；95 时约为 60 时的 12.67 倍。

![队列等待曲线与三个实测数值](/root/jackssybinIndex/content-ops/visualize/media/03.png)

但公式只在 `arrival < capacity` 时成立。到达率等于或超过容量，就没有有限稳态等待，不能继续外推出一个具体毫秒数。真实业务还有突发流量、多服务器和重试，不能直接拿这个值做 SLA 或采购承诺。

## LRU 实测：容量 3，第 7 步淘汰 D

第二个例子更直观。构建 LRU 页面后，我在 Chromium 里把容量改成 3、访问步骤调到 7，页面显示：

```text
HIT RATE 25%
LAST OP  PUT F · EVICT D
EVICTED  3 (D)
```

也就是写入 F 时发生淘汰，这次被淘汰的是 D。25% 只是这组 8 次操作的命中率，不是所有业务的通用数字。

![LRU 容量3第7步实际浏览器结果](/root/jackssybinIndex/content-ops/visualize/media/04.png)

打开 Evidence 后，我觉得这部分最能体现它的克制。面板引用 Oracle Java 22 `LinkedHashMap` 文档，说明预期 O(1) 查找依赖良好分散的哈希；同时在模型限制里写明：播放器只是用数组回放 8 次操作，**不是 LinkedHashMap 性能基准**。

![Evidence 展示来源和“不是性能基准”的模型限制](/root/jackssybinIndex/content-ops/visualize/media/05.png)

换句话说，它没有把示意图冒充 JDK 真实内存结构，也没有把动画演示包装成性能测试报告。

## 一个值得借鉴的工程细节：计算和渲染分开

队列 spec 的表达式由受限求值器计算。相关测试不仅检查加减、数学函数、比较和三元表达式，还专门覆盖不安全构造的拦截；积分器源码也把自己描述为不依赖渲染器和 Node 的确定性模块，让 3D 视图、曲线、遥测和挑战检查共享同一来源。

这意味着你在页面上看到的曲线，不是画图脚本随手拟合的形状。滑块改变参数后，先得到模型结果，再由不同视图选择如何呈现。挑战题也能围绕同一组状态判断是否达标，例如队列示例要求到达率达到容量的 90%，而不是在题目里另写一份答案。

对教程作者来说，这个结构比某个炫酷 3D 组件更有复用价值：**先确定输入、公式、边界和可验证输出，再决定用图、曲线还是三维模型展示。** 即使不使用 Visualize，也可以把这种顺序带进自己的文章。

## 测试通过了哪些，我如实说

已复现的结果：

- `pnpm typecheck` 通过；
- LRU 模型测试 **12/12 通过**，覆盖随机序列、FIFO 对照、预测和练习；
- spec 相关测试 **43/43 通过**；
- 单页 Chromium 操作成功，未捕获到 JavaScript 页面异常。

完整浏览器 QA 没有全绿。root 下先要给 Chrome 加 `--no-sandbox`；解决启动问题后，LRU 检查在浏览器阶段出现 `Connection closed`，队列的全步骤检查也没跑完。这台机器只有约 1.9GB 内存，多个 Chrome 进程和类型检查并行时压力很大。

所以结论只能是：**模型、构建、类型检查和单页交互通过，完整多页面 QA 未复现。** 全量测试、移动端和 3D 性能也没有验证。

## 怎么装，第一次先验收什么

需要 Node.js 24+ 和对应的 Codex/Claude Code。做浏览器检查时还需要 Chrome/Chromium；离线配音首次要下载约 90MB 的 Kokoro 模型，这次没有测试。

Codex：

```bash
git clone https://github.com/Aaryan1524/Visualize.git ~/.agents/skills/visualize
cd ~/.agents/skills/visualize
npm install
```

Claude Code 克隆到 `~/.claude/skills/visualize` 即可。新会话里可以明确说：

```text
$visualize 解释为什么 M/M/1 队列在利用率接近 100% 时等待急剧上升
```

第一次使用，建议先跑官方 LRU 或队列示例，再让 Agent 自由创作。验收时看五件事：模型测试是否通过、滑块是否改变真实读数、挑战题答案是否来自模型、Evidence 是否有假设和边界、输入越界时是否拒绝给出无意义结果。

普通 spec 构建只是 Preview；strict 和专家审阅是额外流程。即使有签名，也只适用于被检查的那个确切 HTML，不代表科学结论永远正确。

## 谁适合用，谁可以再等等

它适合做算法、系统机制和技术培训，尤其适合需要让听众动手改参数的场景；也适合研究如何把模型、题目和来源组织进同一份课件。

如果你只要一张静态图或一段短视频，它太重；如果期待一句话直接得到专家级无误课程，或者准备把结果直接用于医疗、金融和容量决策，也应该先补领域审核。

这次没有验证全新提示词自动生成、配音、MCP、PR 可视化、完整 3D 交互和双人审核。官方样片展示了这些方向，但不能算我的实测结果。

我最认可的是它把可视化从「画得像不像」推进到「模型是否一致、证据是否可查、边界有没有说清」。即使不用它生成页面，这套思路也值得放进自己的技术教程。

点击文末「**阅读原文**」直达项目，下面也有纯文本地址。

https://github.com/Aaryan1524/Visualize

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
点击「**阅读原文**」直达项目 GitHub，下面也有纯文本地址：
https://github.com/Aaryan1524/Visualize

相关阅读：
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [DeepSeek官方出了22份接入指南，覆盖Claude Code到Copilot，配置只要3分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)
- [用了三个月 Claude Code，我终于装上了 ADHD 输出模式](https://mp.weixin.qq.com/s/pvpTovUEWocgSWsRlcXHbA)
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [受够了 AI 画的“圆角方块垃圾图”？这个 3.1 万 star 的 Skill 让它出图第一次像设计师做的](https://mp.weixin.qq.com/s/zrdPmMWlXDrhVmPbWByLXQ)

> 实测声明：Node 24.24.0、隔离依赖、队列 spec 与 LRU 示例。typecheck、LRU 12 项和 spec 43 项测试通过；完整浏览器 QA 因本机内存与连接问题未全部完成，单页 Chromium 交互成功。未验证配音、全新主题生成、完整 3D、MCP 和专家签名。官方图片来自仓库。
