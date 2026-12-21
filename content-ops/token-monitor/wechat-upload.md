---
title: "几个AI编程工具一起烧Token，我用这份假账单跑通了多设备监控"
author: "jk"
digest: "Token Monitor实测：两份虚构Codex会话跑通400 Token汇总与本地Hub上报，401鉴权对照；记录Asia/Beijing时区坑，全量13213通过、20跳过、0失败。讲清成本、额度和隐私边界。"
cover: "/root/jackssybinIndex/content-ops/token-monitor/covers/cover-ip.jpg"
source_url: "https://github.com/Javis603/token-monitor"
theme: "purple"
---

如果你同时用 Claude Code、Codex 和 Hermes，大概率已经遇到一个问题：每个工具都能看一点用量，但你很难回答「这个月到底哪个项目、哪台机器、哪个模型最烧 Token」。

Token Monitor 就是为这件事做的。它在 GitHub 约 4817 星，MIT 开源，能把多种 AI 编程工具的本机会话记录、缓存 Token、估算成本、项目归属和套餐额度放到同一套看板里，还支持多设备同步。

这次我没有读取真实聊天记录，而是造了两份假 Codex 账单，在隔离环境跑通扫描和本地 Hub 上报。结果是 400 Token、80 缓存读取、100 输出。过程中还踩到一个时区坑。

![Token Monitor 本机采集、Hub 和展示层](/root/jackssybinIndex/content-ops/token-monitor/media/01.png)

## 它不是单纯的“Token 计数器”

Token Monitor 的数据来源有好几类。Claude Code、Codex、OpenCode、Hermes 等读取本地 transcript 或数据库；Cursor 可能读取账号层级的缓存导出；套餐额度则可能要调用供应商接口，甚至提供 Cookie 或 API Key。

所以要先分清两个概念：

**Token 账本**统计输入、输出、缓存、推理 Token，以及按模型价格估算的 API 成本。

**套餐额度**查询的是 5 小时、每周、月度窗口、credits 或余额。它和 API 估算成本不是一回事，也不能直接拿来当订阅账单。

README 说支持 57+ 工具，但功能介绍里还留着 44+ 的旧说法。实际能读到什么，要以支持表和你机器上的 `preview` 结果为准。

## 两份假会话，算出 400 Token

我在临时 HOME 下写了两个 Codex rollout 文件，项目名是假的 `fake-project`，模型标记为 `gpt-5.2-codex`。第一份记录输入 100、缓存 30、输出 40；第二份输入 200、缓存 50、输出 60。

这里的总量按输入加输出计算，分别是 140 和 260，合计 400。缓存和推理字段不能再重复加进总数。

然后运行：

```bash
npm run agent -- preview
```

第一次直接失败，提示 `--bucket-timezone requires a valid IANA timezone name`。我检查 `/etc/localtime`，发现它指向 `Asia/Beijing`，这不是有效 IANA 名称，正确写法通常是 `Asia/Shanghai`。

我没有改系统时区，只给当前进程设置：

```bash
TZ=Asia/Shanghai npm run agent -- preview
```

这次成功，摘要里的关键数字是：

```text
totalTokens      400
cacheReadTokens   80
outputTokens     100
```

模型和项目也都正确归到了 `gpt-5.2-codex` 与 `fake-project`。这说明扫描、解析、日期分桶和项目识别真的跑通了。

![实测数字与 Hub 上报](/root/jackssybinIndex/content-ops/token-monitor/media/02.png)

但成本显示为 `$0`，同时日志提示定价刷新失败。这个 0 表示当前没有可用价格，不是模型免费。官方用 `+ ?` 标记未计价 Token，看到这类符号要特别小心。

## 本地 Hub 上报也跑通了

接着我在 `127.0.0.1:17421` 启动临时 Node Hub，数据库和密钥都放在临时目录。没有密钥访问 `/api/devices` 返回 401，健康检查 `/api/health` 返回 200，和文档的鉴权设计一致。

执行一次 `npm run agent:once` 后，Hub 里出现了测试设备 `fake-test-device`，今日、本月和总计三个周期都是 400 Token、80 缓存读取、100 输出。

这证明摘要确实到达并写入 Hub，不只是本地打印成功。公网同步、真实多台电脑、Cloudflare Worker 和 iOS 小组件这次没有验证，不能一并算成实测通过。

## 测试 13233 项，首轮 3 个失败我查了环境

`npm run typecheck` 通过。全量测试首轮记录为 **13233 项，13210 通过、3 失败、20 跳过**，退出码 1。

失败包括一个 MiMo 缓存读取次数断言，以及两个 Hermes Nous 登录路径测试。当前机器预设了 `HERMES_HOME=/root/.hermes`，会影响后两个测试。取消这个变量并使用隔离 HOME 后，两个失败文件单独重跑，**19 项全部通过**，MiMo 那个也通过了。

所以我没有把首轮结果写成全绿，也没有直接说这是项目 bug。随后在取消 `HERMES_HOME`、隔离 HOME 的干净环境里完整复跑，最终 **13213 通过、20 跳过、0 失败**。普通使用时，先跑 `doctor` 和 `preview`，比先跑完整测试更实际。

## 服务器怎么装，桌面怎么用

![安装和上手路径](/root/jackssybinIndex/content-ops/token-monitor/media/03.png)

桌面端可以从 Releases 下载 macOS、Windows 或 Linux x64 包，macOS 也支持 Homebrew Cask。启动后默认本地模式，不搭 Hub 也能用。

服务器或 WSL 可以跑 headless Agent：

```bash
git clone https://github.com/Javis603/token-monitor
cd token-monitor
npm ci
npm run agent -- preview
```

长期使用更适合 npm CLI：

```bash
npm install -g token-monitor-cli
tm setup
tm preview
tm
```

多台设备接同一个 Hub 时，`DEVICE_ID` 必须唯一。相同 ID 会被当成同一台设备，后上报的数据可能覆盖前一台。配置里还可能保存明文 Hub 密钥，不要把配置目录提交到 Git。

同一用户只能运行一个采集器。启动 Agent 前要退出桌面 Widget；Windows 的 WSL 扫描和 WSL 内 Agent 也不要同时读同一份数据，否则总量可能翻倍。Hub 不会替你跨设备去重 session。

## 第一次核对，先看这四个地方

先运行 `doctor`，看扫描器、数据源和 Hub 配置，它不会上传用量。再运行 `preview`，确认 `trackedClients` 里有你要用的工具，`clientStatus` 是 active。

然后拿一笔已知会话对数字。不要只看总数，要分别看输入、缓存、输出和推理字段。缓存读取通常已经包含在输入里，不能再加一遍；如果 `unclassifiedTokens` 很大，或者模型名变成未知代号，成本和分类就可能不准。

最后才执行 `once`，到 Hub 核对设备 ID、更新时间和三个周期的数字。如果总量突然翻倍，优先检查是不是桌面 Widget、WSL 扫描和后台 Agent 同时在读同一份日志。Hermes 的父子会话、标题和逐轮明细也取决于本地数据库实际记录了什么，不能只凭工具图标就假设所有功能都有。

## 隐私和长期数据要提前想清楚

![用量账本与套餐额度的区别](/root/jackssybinIndex/content-ops/token-monitor/media/04.png)

提示词、回复、源代码和会话明细默认留在本机，但 Token 数字、估算成本、项目名、设备和部分会话元数据会进入同步摘要。会话标题默认不同步，需要 Hub 允许、Agent 同意。

如果要查供应商额度，可能还要提供 Cookie 或 API Key。建议使用专用、低权限凭据，不要把常用主账号的登录态随手贴进去。local-first 也不等于完全离线，云模型、额度查询、汇率和更新检查仍可能访问外部服务。

Claude Code 等工具会清理旧 transcript。Token Monitor 的本地用量归档可以保留已经观测到的每日汇总，但这不等于原始会话和逐轮明细永久保留。

## 谁适合装，谁可以再等等

![官方 CLI 仪表盘示例，文档注明为示例数据](/root/jackssybinIndex/content-ops/token-monitor/media/05.jpg)

它适合同时使用多个 AI 编程工具、关心缓存与模型成本，或者需要在多台机器上统一查看用量的人。服务器用户可以从 `preview` 开始，不必先把数据发到外部。

如果你只用一个工具，自带统计可能已经够用；如果你想把 API 估算成本当成实际订阅账单，也会失望。公网部署时应放在可信私网或 HTTPS 反向代理后，不要把带密钥的 Hub 直接暴露到公网。

这次没有验证桌面 GUI、真实供应商额度、CSV 导出、公网多机同步和真实模型定价。它已经证明的是：在隔离环境里，虚构 Codex 用量能被正确扫描、汇总并送到本地 Hub。至于你的真实账单和账号权限，仍需先用小范围数据核对。

点击文末「**阅读原文**」可直达项目，下面也有纯文本地址。

https://github.com/Javis603/token-monitor

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
点击「**阅读原文**」直达项目 GitHub，下面也有纯文本地址：
https://github.com/Javis603/token-monitor

相关阅读：
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [DeepSeek官方出了22份接入指南，覆盖Claude Code到Copilot，配置只要3分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [用了三个月 Claude Code，我终于装上了 ADHD 输出模式](https://mp.weixin.qq.com/s/pvpTovUEWocgSWsRlcXHbA)
- [30MB内存替代Chromium！这个开源Rust无头浏览器太香了](https://mp.weixin.qq.com/s/8CtFLrv-MO_ljIuRA4yJlw)

> 实测声明：Node 22.22.0，隔离 HOME/CODEX_HOME，两份虚构 Codex 会话与临时本地 Hub。首轮全量测试 13233 项、13210 通过、3 失败、20 跳过；隔离 HERMES_HOME 后干净环境全量复跑 13213 通过、20 跳过、0 失败。未读取真实会话，未验证桌面 GUI、真实额度、公网同步与 iOS 组件；官方 CLI 图为示例数据。
