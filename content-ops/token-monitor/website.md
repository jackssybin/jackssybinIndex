---
title: "几个AI编程工具一起烧Token，我用这份假账单跑通了多设备监控"
date: 2026-12-21T14:04:00+08:00
slug: token-monitor
description: "实测 4817 星的 Token Monitor v0.110.0：本地优先的 Claude Code、Codex、Hermes 等 57+ AI 编程工具用量、成本、额度和多设备同步面板。用两份完全虚构的 Codex 会话跑通 agent preview 与本地 Node Hub：400 Token、80 缓存读取、100 输出，once 上报后今日/本月/总计一致；无密钥设备接口 401、健康检查 200。记录 Asia/Beijing 非有效 IANA 导致 bucket-timezone 的坑与 TZ=Asia/Shanghai 修复。typecheck 通过；首轮 13233 项测试 13210 通过/3 失败/20 跳过，隔离 HERMES_HOME 后相关 19 项全过，干净环境全量复跑 13213 通过/20 跳过/0 失败。未测桌面 GUI、真实额度、公网同步和 iOS 小组件。"
keywords: ["Token Monitor", "AI 编程", "Token 用量", "Claude Code", "Codex", "Hermes Agent", "多设备同步", "成本监控"]
categories: ["开源实测"]
tags: ["AI 编程", "Token", "成本监控", "开源", "自托管"]
cover: "/images/token-monitor/01-architecture.png"
---

同时开着 Claude Code、Codex、Hermes，偶尔再用 Cursor，月底最让人困惑的不是某一次调用花了多少 Token，而是这些数字分散在不同工具、不同机器和不同账单里。订阅额度、API 成本、缓存命中和会话消耗，也经常被混成一个「用量」。

Token Monitor 想把这些数据收拢到一块看板。它在 GitHub 上约 4817 星、458 fork，采用 MIT 协议，当前仓库版本为 0.110.0。桌面端覆盖 macOS、Windows 和 Linux，另有 headless Agent、Node Hub、npm CLI 与 Cloudflare Worker，适合没有图形界面的服务器。

我没有拿你的真实会话做展示，而是构造了两份完全虚构的 Codex 日志，在隔离 HOME 中跑通「本地扫描 → JSON 预览 → 一次上报 → Hub 查询」。这篇会给出具体数字，也会说明为什么成本栏的 `$0` 不能当成免费。

## 一、它到底统计什么，数据又发到哪里

![Token Monitor 本机采集、可选 Hub 与展示导出的数据流](/images/token-monitor/01-architecture.png)

Token Monitor 的数据源不止一种。Claude Code、Codex、OpenCode、Hermes 等工具主要读取本机会话 transcript 或 SQLite；Cursor 等可能读取账号层级的缓存导出；额度视图则可能需要供应商 API、Cookie 或登录状态。README 宣称支持 57+ 工具，但功能介绍段还保留着「44+」的旧表述，实际支持项应以文档表格和你安装版本的扫描结果为准。

用量维度包括输入、输出、缓存读取/写入、推理 Token、模型、项目、会话和设备。成本是按模型价格估算的 API 价值，不是订阅套餐的实际扣款。额度则是另一套数据：5 小时、每周、月度、credits 或余额窗口，取决于具体供应商是否支持。

多设备架构也不复杂：每台设备的 Agent 或桌面端扫描自己的数据，再把周期摘要发送到 Hub。Hub 可以是桌面内置服务、长期开机机器上的 Node Hub，也可以是 Cloudflare Worker，通过 SSE 推送更新。单设备使用时不需要 Hub。

隐私上要分开看。提示词、回复、源代码和会话明细默认留在本机，不会因为打开会话视图就自动同步；但 Token 数字、估算成本、项目名、设备与部分会话元数据会进入同步摘要。会话标题同步默认关闭，需要 Hub 允许且 Agent 同意。额度查询所需的 Cookie/API Key 更应单独评估，最好使用专用、低权限凭据。

## 二、构造两份假会话，preview 先算出 400 Token

为了避免读取真实项目，我在临时 HOME 下建立了两个 Codex rollout 文件，模型写成 `gpt-5.2-codex`，项目目录统一为 `/tmp/fake-project`。两份记录分别包含：

```text
会话 A：input 100，cached input 30，output 40，reasoning 15
会话 B：input 200，cached input 50，output 60，reasoning 20
```

注意这里的 `total_tokens` 按输入加输出记录，分别是 140 和 260，所以总计是 **400**，而不是再把缓存和推理字段重复加一遍。

运行预览：

```bash
npm run agent -- preview
```

第一次并没有成功，而是报：

```text
--bucket-timezone requires a valid IANA timezone name
```

检查后发现，这台机器的 `/etc/localtime` 指向 `Asia/Beijing`。它不是有效的 IANA 时区名称，常见的正确写法是 `Asia/Shanghai`。我没有修改系统时区，只给当前进程加上：

```bash
TZ=Asia/Shanghai npm run agent -- preview
```

随后退出码为 0，JSON 摘要中的关键值为：

```text
today.totalTokens       400
cacheReadTokens          80
outputTokens            100
models.gpt-5.2-codex    400
projects.fake-project   400
```

两个会话、模型和项目归属也能分别找到。这说明扫描、解析、按日期分桶和项目识别确实跑通了，而不是只启动了一个空界面。

![两份虚构会话的实测数字与 Hub 上报结果](/images/token-monitor/02-evidence.png)

不过结果里的 `costUsd` 是 0，同时日志出现定价刷新失败并保留缓存价格。这个 0 只表示当前没有可用价格或未完成计价，不能解释成这次调用免费。官方也用 `+ ?` 表示未计入定价的 Token，核对账单时要特别留意。

## 三、再跑一次本地 Hub，验证设备不是只注册成功

接着我在 `127.0.0.1:17421` 启动临时 Node Hub，数据库放在 `/tmp`，共享密钥由随机数生成并只保存在临时文件中。

未携带密钥请求 `/api/devices` 返回 **401**，而 `/api/health` 返回 200 和 `ok: true`。这与文档一致：健康检查保持公开，其他数据接口在配置密钥后需要鉴权。

然后执行一次上报：

```bash
npm run agent:once
```

退出码为 0。携带 `Authorization: Bearer …` 查询 Hub，可以看到 `fake-test-device`，其 `periods.today`、`periods.month` 和 `periods.allTime` 都是：

```text
totalTokens = 400
cacheReadTokens = 80
outputTokens = 100
```

这一步验证的是「摘要确实到达 Hub 并进入设备周期数据」。我没有验证真实多主机、公网 TLS、Cloudflare Worker 或 iOS 小组件；本地回环成功不等于这些部署形态都已复现。

## 四、测试很多，但要说明 3 个失败及对照

项目测试规模超出我的预期。首次运行：

```bash
npm test -- --test-concurrency=2
```

共记录 **13233 项测试，13210 通过、3 失败、20 跳过**，约 503 秒，退出码 1；`npm run typecheck` 则一次通过。

3 个失败分别是：

- MiMo 账户元数据测试：无关 Settings 读取打开健康存储的次数为 3，断言期待 1。
- 两个 Hermes Nous 登录路径测试：期待 `ok` 或共享登录内容，实际为 `notConfigured`。

当前 shell 预设了 `HERMES_HOME=/root/.hermes`。取消这个变量、改用隔离的测试 HOME 后，单独重跑 `hermesLimits.test.js` 和 `mimoAccountMetadata.test.js`，**19 项全部通过**。这说明至少在本次环境里，失败与真实机器的 Hermes 环境及测试隔离有关，不能直接定性为产品功能损坏，也不能假装首轮全绿。

干净环境下的全量复跑最终为 **13213 passed、20 skipped、0 failed，退出码 0**。这也确认了首轮 3 个失败与本机 Hermes 环境及测试隔离有关，而不是可稳定复现的功能错误。对普通用户来说，更实际的检查顺序是 `doctor` → `preview` → 核对工具状态与数字 → `once`，而不是先在一台装了很多真实账号的机器上跑完整测试。

## 五、在自己机器上核对时，按这四步看

第一步不是打开总金额，而是运行 `doctor`，确认扫描器、数据源和 Hub 配置。它不会上传用量，也不会下载指定版本的扫描器；如果这里已经提示工具不存在或路径不对，继续看总榜没有意义。

第二步运行 `preview`，先看 `trackedClients` 和 `clientStatus`。某个工具显示 active，只代表扫描链路认为它可用，还要继续核对具体周期。比如今天的总量是否突然为 0，模型名是否变成未知代号，`unclassifiedTokens` 是否很大，成本是否出现大量未计价部分。

第三步用一笔已知用量做对照。可以像本文一样构造临时会话，也可以选择一条自己清楚的短会话，核对输入、缓存、输出和推理字段。不要只比较总数，因为不同工具对 `total_tokens` 的定义可能不同；缓存读取通常是输入的子集，不能简单再加一次。

第四步才是 `once` 或持续运行，并在 Hub 上检查唯一设备 ID、最后更新时间和周期数字。若总量异常翻倍，优先排查桌面 Widget 与 Agent、WSL 两侧扫描、重复自定义路径和同一日志被多个工具目录同时读取，而不是先怀疑 Hub 求和错误。

Hermes Agent 在支持列表中不仅有用量，还涉及父子会话分组和部分上下文能力。实际能否看到标题、逐轮明细、缓存命中率，仍取决于本地状态库中记录了哪些字段；把 Hermes 接入后，也应先用 preview 和会话明细交叉核对，而不是假设所有列都有数据。

## 六、怎么安装，以及第一次使用该检查什么

![服务器源码、npm CLI 与桌面端的上手路径](/images/token-monitor/04-install.png)

桌面用户可以从 GitHub Releases 下载 macOS、Windows 或 Linux x64 安装包；macOS 也可用 `brew install --cask token-monitor`。启动后默认进入本地模式，不需要先搭 Hub。

服务器或 WSL 使用 headless Agent。源码方式：

```bash
git clone https://github.com/Javis603/token-monitor
cd token-monitor
npm ci
npm run agent -- preview
```

长期使用可以安装 npm CLI：

```bash
npm install -g token-monitor-cli
tm setup
tm preview
tm
```

`tm setup` 会让你选择 Agent、Hub 或 Agent + Hub。多台设备接入同一个 Hub 时，每台机器要设置不同的 `TOKEN_MONITOR_DEVICE_ID`；相同 ID 会被视为同一台设备，后上报的数据可能覆盖前一台。共享密钥在配置文件中可能以明文保存，Unix 权限通常为 0600，仍应避免把配置目录提交到 Git。

还有两个运行坑值得提前知道。同一用户只能运行一个采集器，启动 Agent、`once` 或 `preview` 前应退出桌面 Widget，避免重复扫描；Windows 的 WSL 扫描与 WSL 内 Agent 也不要同时读取同一份数据，否则可能翻倍。Hub 只按设备相加，不会替你跨设备去重 session。

## 七、成本、额度和长期趋势不要混着看

![本地 Token 用量与供应商额度是两类数据源](/images/token-monitor/03-cost-limits.png)

Token 账本回答「这段时间消耗了多少、缓存比例如何、估算 API 价值多少」；额度视图回答「某个订阅窗口还剩多少、何时重置」。订阅用户看到的剩余百分比，不能与按 API 单价估算的成本直接相减。

Claude Code 默认可能清理 30 天前的 transcript，其他工具也有各自的保留策略。如果看重年度趋势，可以评估 Token Monitor 的本地用量归档：它保存已经观测到的每日汇总，使来源文件删除后趋势仍在，但这不等于原始会话和逐轮明细也被永久保留。

CSV/JSON 导出适合接到表格、Obsidian 或 Grafana；本次没有实际验证导出文件，因此不把它写成已跑通。

## 八、适合谁，哪些部分先别当成定论

![官方 CLI Agent 界面，README 的 CLI 文档注明为示例数据](/images/token-monitor/official-cli-agent.jpg)

*来源：仓库 `.github/assets/cli-agent.png`；CLI 文档说明两个仪表盘均使用示例数据，不是我这台机器的截图。*

适合使用多个 AI 编程工具、关心缓存和模型成本，或者需要在多台机器上统一查看用量的人。服务器场景的 headless Agent 与本地 Hub 是我认为最值得先试的路径，因为可以从 `preview` 开始，不向外部服务上传数据。

需要谨慎的情况也很明确：只想看某一个工具的用量，可能不需要再常驻一个采集器；期待精确还原每一笔订阅账单，会混淆估算成本与实际扣费；准备接入供应商 Cookie 或管理密钥时，应先确认权限和存储方式；需要公网同步时，应放在可信私网或 HTTPS 反向代理后，而不是把带密钥的 Hub 直接暴露到公网。

本次未验证桌面 GUI、真实供应商额度、公网多机同步、Cloudflare Worker、iOS 小组件、CSV 导出和真实模型定价。结论只覆盖本地 Codex 示例、CLI 检查、类型检查、测试与 Node Hub 上报。

项目地址：https://github.com/Javis603/token-monitor
