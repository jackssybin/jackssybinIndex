# 如何评价 Visualize：把 AI 科普图变成可执行模型、交互实验和证据面板

评价一个 AI 可视化工具，不能只看首屏是否精致。真正决定教学价值的是：改变参数后谁在计算，画面、数字和题目是否使用同一套状态，以及模型在什么条件下失效。

Visualize 约 2517 星，采用 MIT 协议，以 Agent Skill 形式运行在 Codex、Claude Code 等环境中。它生成可离线打开的 HTML 课程，并提供 Interactive 与 Studio 两种视图。本文记录我在本机对队列 spec 和 LRU 示例的实测，也说明完整浏览器检查未能全部完成的部分。

## 核心不是动画，而是 simModel

项目 manifest 与 SKILL.md 的版本均为 4.1.0。主要有两类引擎：A 面向机械、物理对象和 3D 空间结构；C 面向算法、协议、顺序和数据流。

课程中的 `simModel` 根据控件、预设和步骤计算状态。场景、实时读数和挑战题共享结果，编译器把模型、画面、字幕、证据及可选语音打包进单个 HTML。Studio 的引导播放与 Interactive 的手动探索也共用渲染器，而不是两份互不相关的动画。

这使它区别于一次性的 SVG 或视频生成：交互不是给预先绘制的内容加点击事件，而是改变模型输入后重新计算。

![模型与多种视图的关系](/root/jackssybinIndex/content-ops/visualize/images/01-mechanism.png)

## 队列实验：公式、曲线和适用边界

我使用仓库自带的 `queue-latency` spec。它明确声明单 FIFO 服务器、Poisson 到达、指数服务时间和无限缓冲，对应稳态 M/M/1 模型。

在隔离的 Node 24.24.0 环境中，spec 校验返回 4 个实体、3 条关系和 2 个步骤，plan 状态为 ready、包含 49 个 probes，但 `verified: false`。普通构建成功生成约 943KB HTML，并标记为 Preview。

其等待公式为：

```text
waitMs = 1000 × arrival / [capacity × (capacity − arrival)]
```

固定 capacity 为 100 req/s，arrival 为 60、90、95 时，平均排队等待分别为 15、90、190ms。60 到 90 增长 6 倍，95 时约为 60 时的 12.67 倍。曲线在接近容量时快速变陡，解释了为什么高利用率系统对突发流量尤其敏感。

![队列等待公式与数值](/root/jackssybinIndex/content-ops/visualize/images/02-queue-evidence.png)

更重要的是边界：该公式只适用于 arrival < capacity。到达率等于或超过容量时不存在有限稳态等待，不应继续外推具体延迟。真实系统的突发、多服务器、有限队列和重试也未包含在这个简化模型中，因此这些数字不能直接作为容量规划或 SLA 依据。

## LRU 实验：一次真实的参数联动

LRU 示例构建成功后，我在 Chromium 中把 Capacity 设为 3、Access step 设为 7。页面显示命中率 25%，最近操作为 `PUT F · EVICT D`，累计淘汰 3 次，本次淘汰键为 D。

![LRU 实际交互结果](/root/jackssybinIndex/content-ops/visualize/images/cases/lru-live-result.png)

这里的 25% 只对应示例中的固定操作序列，不能推广为缓存业务的普遍命中率。页面中的哈希索引、键位置和访问顺序也是一种教学表示，不等于具体语言或 JDK 的内存布局。

Evidence 面板展示了 Oracle Java 22 LinkedHashMap 的文档条目和原文摘录，并说明预期 O(1) 查找以哈希良好分散为前提。其模型限制进一步明确：播放器使用数组回放 8 次操作，不进行 LinkedHashMap 性能基准测试。

![Evidence 中的来源和模型限制](/root/jackssybinIndex/content-ops/visualize/images/cases/lru-lru-evidence.png)

这一点很关键：可视化工具最容易误导的地方，就是把示意结构、动画节奏或一次小规模操作当成性能证据。Visualize 至少在这个示例中主动区分了机制演示、理论假设和基准测试。

## 测试结果与环境限制

已确认通过的项目包括：TypeScript 类型检查、LRU 模型 12 项测试和 spec 相关 43 项测试。LRU 的完整检查在浏览器启动前还完成了 81 次模型评估、64 次域基准比较及 5 个参考案例回放。单页 Chromium 操作成功，未捕获到 JavaScript 页面异常。

完整浏览器 QA 不能称为通过。root 环境下需要给 Chromium 增加 `--no-sandbox`，随后 LRU 检查在浏览器阶段出现 `Connection closed`，队列的全步骤检查也未完成。测试机只有约 1.9GB 内存，并行类型检查和多个浏览器进程会增加资源压力。

因此，本文的验证范围是模型、构建、类型检查和单页交互，而不是全量测试、全部步骤、移动端或 3D 性能。这个区分应比一个笼统的“实测成功”更有参考价值。

## Preview、strict 与签名审阅

普通 spec 构建显示 Preview，不能通过导出检查。`--strict-visual` 提供更严格的视觉和证据检查，但仍需要人工核对解释、来源与最终文件。

新的 Commons 提交要求两名注册 reviewer 签名；签名绑定被检查的确切 HTML，文件改变后不能自动沿用。它也不等于对科学结论或专家意见的绝对保证。Evidence 面板中出现来源，只能说明来源被记录，引文是否准确、上下文是否支持结论，仍需回到原始资料审查。

对于内部技术教学，至少应由熟悉主题的人核对公式、边界和参考案例。涉及医学、工程或金融决策时，还需要独立领域验证，不能把交互页面当作决策系统。

## 适合的场景与未验证部分

Visualize 适合算法、系统机制、数学关系和设备原理的教学，尤其适合希望读者改变参数、先预测再验证的场景。离线单文件也方便嵌入课程、技术分享和内部知识库。

如果需求只是静态插图、短视频或大规模 3D 制作，这套流程可能过重。期待一句话生成专家级无误课程的人，也应把它视为初稿和验证框架，而不是最终真相。

本次没有验证全新提示词的端到端创作、Kokoro 离线配音、MCP、本地 PR 可视化、完整 3D 交互、移动端布局和双人审核。官方涡轮风扇与 ATP 示例展示了这些方向，但不构成本机复现证据。

总体而言，Visualize 的价值在于把“图示是否好看”推进到“模型是否一致、输入是否可探索、结论是否有来源、限制是否被展示”。它尚未消除内容审核和领域判断的成本，却为技术可视化提供了一条更可复核的工程路径。

#Visualize #AI可视化 #Codex #ClaudeCode #算法教学
