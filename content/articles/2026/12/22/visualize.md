---
title: "AI做的科普图只会好看？Visualize让你拖动参数并核对来源"
date: 2026-12-22T15:31:00+08:00
slug: visualize
description: "实测 2517 星 MIT 项目 Visualize 4.1.0：把一句话变成可逐步讲解、调参数、做预测并查看 Evidence 来源的离线交互课。使用隔离 Node 24 跑通 M/M/1 队列 spec 与 LRU 示例：容量100时，到达60/90/95对应15/90/190ms；LRU容量3第7步 PUT F · EVICT D、命中率25%，Evidence明确数组回放不是性能基准。typecheck、LRU 12项、spec 43项测试通过；完整浏览器QA受1.9GB内存限制未全绿。讲清安装、A/C引擎、Preview与专家审阅边界、配音及未复现功能。"
keywords: ["Visualize", "AI 可视化", "Agent Skill", "Codex", "Claude Code", "LRU", "M/M/1", "交互式教学"]
categories: ["开源实测"]
tags: ["AI 可视化", "Agent Skill", "Codex", "Claude Code", "交互教学"]
cover: "/images/visualize/official-atp.jpg"
---

很多 AI 科普图的问题，不是画得不够漂亮，而是**只能看，不能问**。

一张排队系统示意图可以把服务器画得很直观，却回答不了「到达率从 60 提到 90，等待为什么涨得这么快」；一张 LRU 缓存图可以画出几个键，却未必能让你把容量从 4 改成 3，看看第 7 步到底淘汰谁。更常见的是，图、数字、旁白和测验分别生成，彼此口径不一致，来源和模型假设也无处可查。

Visualize 想补的就是这一层。它是一个约 **2517 星、MIT 协议**的 Agent Skill，让 Codex、Claude Code 等 Agent 生成可逐步讲解的交互页面：底层模型计算状态，画面和读数随之变化，读者先预测再调参，还能在 Evidence 面板查看来源、适用范围和限制。

我用 Node 24 在本机跑了队列实验和 LRU 示例。最有价值的不是「又生成了一个 HTML」，而是它把**公式、操作、测验和证据**放进了同一个可离线打开的文件。

![线粒体 ATP 合酶课程官方预览，展示 3D 模型、参数状态和 Try it 练习](/images/visualize/official-atp.jpg)

*上图来自仓库 `.github/assets/showcase-mitochondria-atp.jpg`，是官方课程示例，不是我生成的生物学课件。*

## 一、它和普通 AI 绘图、视频生成有什么区别

Visualize 的仓库版本在 `package.json` 和 `SKILL.md` 中都是 **4.1.0**。最新 main 提交标题包含 “Visualize V5”，但这不等于包版本变成了 5.0.0，本文仍以 manifest 的 4.1.0 为准。

它有两条主要渲染路线：

- **Engine A · Spatial**：适合机械、物理对象、设备和空间现象，例如涡轮引擎、ATP 合酶、粒子与流体；支持 3D 剖切、运镜和部件标注。
- **Engine C · Diagram**：适合算法、协议、数据流和系统关系，例如 LRU、队列、注意力机制；重点是顺序、链路、状态和控件。

一节交互课的核心不是动画时间轴，而是 `simModel`。根据参数、预设和当前步骤，模型计算状态；场景、实时读数和 `Now You Try` 挑战共用这个状态。编译器再把模型、场景、步骤、证据和可选配音打包成单个 HTML。

![simModel 驱动场景、读数、挑战和 Evidence 的机制图](/images/visualize/01-mechanism.png)

打开页面后有两种视图：**Interactive** 直接从控件和模型开始，**Studio** 从字幕和引导播放开始。两者共用渲染器，切换时保留参数、步骤和视角；无需联网或重新调用模型。

这也解释了它与「让 AI 画一张 SVG」的根本差异：画面只是模型的一种投影。你改的是输入，页面重新计算结果，而不是播放一段预先做好的动画。

## 二、先跑队列实验：15、90、190ms 是怎么来的

我没有先让 Agent 自由创作一个新主题，而是选择仓库自带的 `queue-latency` 声明式 spec。它的机制写得很明确：单个 FIFO 服务器、Poisson 到达、指数服务时间、无限缓冲，研究稳态 M/M/1 队列。

本机原有 Node 22，不满足项目要求的 Node 24+。为避免影响其他项目，我在 `/tmp` 安装了隔离的 **Node v24.24.0**，再用 pnpm 11.28.12 按锁文件安装依赖：

```bash
export PATH=/tmp/node24/bin:$PATH
corepack pnpm install --frozen-lockfile
node scripts/spec.mjs validate examples/specs/queue-latency.spec.json
node scripts/spec.mjs plan examples/specs/queue-latency.spec.json
node scripts/spec.mjs build examples/specs/queue-latency.spec.json \
  --out /tmp/viz-dist/queue.html
```

实际结果：

- spec 校验为 `valid: true`，包含 4 个实体、3 条关系、2 个步骤；
- `plan` 成功，状态为 `ready`，包含 49 个 probes，但 `verified: false`；
- 普通 build 成功，生成约 **943KB** 的 HTML，同时明确提示 `Preview only`。

它的平均排队等待公式是：

```text
waitMs = 1000 × arrival / [capacity × (capacity − arrival)]
```

保持 `capacity = 100 req/s`，只改变到达率，可以独立算出：

| 到达率 | 平均排队等待 | 相对 60 req/s |
|---:|---:|---:|
| 60 | 15ms | 1 倍 |
| 90 | 90ms | 6 倍 |
| 95 | 190ms | 约 12.67 倍 |

![容量接近饱和时等待时间非线性上升的实测公式图](/images/visualize/02-queue-evidence.png)

这张图最重要的不是三个数字，而是适用范围：只有 `arrival < capacity` 时才有这个有限稳态结果。到达率等于或超过服务能力，队列不再稳定，不能把曲线继续延伸，编造一个「100 req/s 时等待多少毫秒」。

真实系统还常有突发流量、有限缓冲区、多服务器和重试放大，所以这个模型不能直接用于容量采购或 SLA 承诺。它适合解释为什么利用率接近 100% 时，微小的流量增加会让等待急剧恶化。

## 三、再跑 LRU：容量 3、第 7 步，淘汰的是 D

第二个例子是 LRU Cache。构建命令同样成功：

```bash
node examples/lru-studio/build.mjs \
  --mode interactive --out /tmp/viz-dist/lru.html
```

生成文件约 **1.88MB**。我在浏览器里打开后，把 `Capacity` 从 4 改成 3，把 `Access step` 从 2 调到 7，页面即时显示：

```text
CAPACITY 3/3
HIT RATE 25%
LAST OP  PUT F · EVICT D
EVICTED  3 (D)
```

也就是说，这一步写入 F 时缓存已满，最终淘汰 D；当前保留的键与图示状态一致。这里的 25% 是该示例操作序列的命中率，不是所有真实业务的命中率。

![LRU 容量3第7步显示 PUT F EVICT D、25%命中率和滑块位置](/images/visualize/cases/lru-live-result.png)

*实际 Chromium 渲染截图；只截取课程页面，不含个人浏览数据。*

随后打开 Evidence，能看到两类容易被普通教程忽略的信息：

1. 它引用 Oracle Java 22 `LinkedHashMap` 文档，说明哈希索引与访问顺序可用于实现 LRU，同时强调预期 O(1) 查找依赖哈希在桶中良好分散。
2. `MODEL LIMITS` 明确写道：播放器用数组回放 8 次操作来展示顺序，**并不对 LinkedHashMap 做性能基准测试**。

![Evidence 面板展示 Oracle 来源、原文摘录、哈希假设和数组回放限制](/images/visualize/cases/lru-lru-evidence.png)

这正是我认为它比「会动的图」更适合教学的地方：它没有把一个示意实现包装成性能结论。图里的内存引用只是一种可能实现，Keys 的移动是为了说明新近度，并不等于 JDK 的真实内存布局。

## 四、测试与浏览器 QA：通过了什么，什么没有跑完

静态和模型层结果比较明确：

- `pnpm typecheck`：**通过，退出码 0**；
- `examples/lru/model.test.ts`：**12/12 通过**，覆盖随机序列、边界、FIFO 对照、预测题、练习题和 Belady 最优对照；
- `src/spec/*.test.mjs`：**43/43 通过**，覆盖表达式、模型方程、spec 校验、引用与编辑；
- LRU 的 `check-studio --evidence` 在浏览器启动前完成了 **81 次模型评估、64 次域基准比较、5 个参考案例回放**。

但完整浏览器检查不能写成全绿。第一次运行找不到 Chrome；指定 Chromium 后，root 环境又要求 `--no-sandbox`。我用临时启动包装器解决后，LRU 检查在浏览器阶段出现 `Connection closed`，队列的 `--all-steps` 也没有完成。本机只有约 1.9GB 内存，类型检查和多个 Chrome 进程并行时资源压力明显。

后续改用单页 Puppeteer，在 1280×900 视口成功完成上述 LRU 操作和两张截图，页面没有捕获到 JavaScript `pageerror`。因此准确结论是：**模型、构建、类型检查和单页交互已复现，完整多页面浏览器 QA 未全部复现。**

我没有跑全量测试，也没有验证移动端所有布局、3D WebGL 性能和长时间播放。低内存服务器不适合直接照搬CI的并发浏览器检查。

## 五、怎么安装，以及第一次建议做什么

环境要求：

- Node.js **24+**，构建和检查会使用原生 TypeScript 类型剥离；
- Codex、Claude Code 或 Antigravity；
- 做浏览器 QA 时需要 Chrome/Chromium；
- 离线配音的 Kokoro TTS 首次使用需下载约 90MB，本次没有下载和验证。

Codex 安装：

```bash
git clone https://github.com/Aaryan1524/Visualize.git \
  ~/.agents/skills/visualize
cd ~/.agents/skills/visualize
npm install
```

Claude Code 可克隆到 `~/.claude/skills/visualize`，流程相同。新开一个会话后，可以显式说：

```text
$visualize 解释为什么 M/M/1 队列在利用率接近 100% 时等待急剧上升
```

也可以先跑官方示例，不让 Agent 一开始就自由创作：

```bash
node examples/turbofan-studio/build.mjs \
  --mode interactive --out dist/jet-demo.html
node examples/lru-studio/build.mjs \
  --mode studio --out dist/cache-demo.html
```

第一次使用建议按这个顺序验收：

1. `spec validate` 或对应模型测试是否通过；
2. HTML 是否能离线打开，滑块和预设是否改变同一组读数；
3. Challenge 的答案是否真的由模型计算；
4. Evidence 是否包含来源、假设、适用范围和模型限制；
5. 换一组边界输入，例如 `arrival >= capacity`，看页面是否拒绝给出无意义的有限值。

如果只是想要一张静态封面或简单 Mermaid 图，Visualize 反而会显得重。它的价值在「可操作的解释」，不在所有可视化需求。

## 六、Preview、strict 和专家审阅不是同一个章

README 和 changelog 对质量状态说得比较克制：

- 普通 spec 构建是 **Preview**，不能通过导出检查；
- `--strict-visual` 会启用更严格的视觉与证据要求，但仍需人工检查解释、来源和最终 HTML；
- 新的 Commons 提交需要两名注册 reviewer 签名；
- 签名只适用于被检查的**确切文件**，不能自动沿用到修改后的版本，也不能保证专家意见或科学结论绝对正确。

所以「有 Evidence」也不等于来源真实、引文上下文准确。本次我亲眼确认 LRU 面板显示了 Oracle 条目和限制，但没有逐条复核所有外链与引文，更没有获得独立专家签名。

对于内部技术培训，至少应让懂该主题的人检查模型公式、边界和来源；用于公开科学、医学或工程决策时，还要补充领域基准和原始资料审阅。

## 七、适合谁，哪些功能先别当成已验证

![官方涡轮风扇课程预览，展示空间引擎的剖切结构和气流可视化方向](/images/visualize/official-turbofan.jpg)

*来源：仓库 `gallery/previews/turbofan-studio.webp`，仅作 Engine A 官方案例展示。*

适合：

- 想把算法、排队论、系统流程做成可操作实验的开发者和教师；
- 需要在技术分享中让听众改变参数，而不是只看一张架构图的人；
- 重视离线 HTML、来源面板和模型边界的人；
- 愿意为主题补测试、参考案例和人工审阅的团队。

建议先观望：

- 期待一句话直接得到专家级无误课件的人；
- 只需要静态图、短视频或大规模 3D 动画的人；
- 无法提供 Node 24 和必要浏览器资源的低内存环境；
- 准备把模型结果直接用于真实容量、医疗、金融或安全决策的人。

本次没有验证：从一句全新提示词自主生成课程、Kokoro 配音、完整 3D 涡轮交互、MCP、本地 PR 可视化、双人审核签名和全量测试。官方样片只能说明项目提供了这些方向的示例，不能替代本机复现。

项目最值得借鉴的，是它把「可视化」从画面问题重新定义成了**模型一致性和证据链问题**。哪怕你不用它生成页面，这种「先写可执行模型，再让画面、题目和引用共用同一状态」的思路，也能用于自己的技术教程。

项目地址：https://github.com/Aaryan1524/Visualize
