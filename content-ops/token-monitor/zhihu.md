# 如何评价 Token Monitor：把分散的 AI 编程用量放到同一本账上，以及它的统计边界

AI 编程工具用得越多，用量数据越难比较。Claude Code 的 transcript、Codex 的 rollout、Cursor 的账号导出和 Hermes 的本地数据库各有格式；订阅额度、API 估算成本和缓存命中率也不是同一个指标。Token Monitor 约 4817 星，提供了一个本地优先、可多设备同步的聚合方案。

我用两份虚构 Codex 会话验证了从本地扫描到 Hub 上报的链路。它能正确汇总 Token，但成本、额度、隐私和去重都有各自边界，不能把这块看板直接当成财务账单。

## 本地采集与可选 Hub

Token Monitor 在每台设备读取自己的数据源。部分工具使用会话文件，部分使用 SQLite，Cursor 等来源则依赖账号层级的缓存导出。解析后的周期摘要可以只留在本机，也可以发送到桌面内置 Hub、Node Hub 或 Cloudflare Worker，再由桌面组件、CLI 或 Web 看板展示。

这种设计的重点是原始内容不必离开设备。提示词、回复、源代码和逐轮会话明细默认只在本机读取；同步内容仍包括 Token、估算成本、项目名、设备与部分会话元数据。标题同步默认关闭，需要 Hub 和 Agent 两边都同意。

README 宣称支持 57+ 工具，而功能介绍中仍有 44+ 的旧表述。判断某个工具是否真正可用，应查看支持表中的用量、额度、标题和明细列，并用当前版本的 `preview` 验证，而不是只看工具图标数量。

![架构与隐私边界](/root/jackssybinIndex/content-ops/token-monitor/images/01-architecture.png)

## 一份可核对的最小实测

我在隔离 HOME 和 CODEX_HOME 中写入两个虚构 rollout，模型标记为 `gpt-5.2-codex`，项目为 `fake-project`。两次记录的输入分别为 100 和 200，缓存输入为 30 和 50，输出为 40 和 60，`total_tokens` 按输入加输出写成 140 和 260。

首次执行 `npm run agent -- preview` 失败，原因不是会话格式，而是 `--bucket-timezone` 收到无效 IANA 时区。机器的 `/etc/localtime` 指向 `Asia/Beijing`；仅为进程设置 `TZ=Asia/Shanghai` 后，扫描成功。

最终摘要为：

```text
totalTokens = 400
cacheReadTokens = 80
outputTokens = 100
```

模型和项目聚合均为 400，两个会话分别保留 140 和 260。缓存和推理字段没有被重复计入总量。

这次 `costUsd` 为 0，同时定价刷新失败。它只能说明当前缺少可用价格，不能说明调用免费。Token Monitor 的成本本来就是按模型价格估算的 API 价值，订阅用户的实际支出仍是另一回事。

![实测结果](/root/jackssybinIndex/content-ops/token-monitor/images/02-evidence.png)

## Hub 鉴权与一次上报

我在回环地址启动临时 Node Hub。健康检查 `/api/health` 无鉴权返回 200；`/api/devices` 在配置共享密钥后无凭据返回 401。

执行 `agent once` 后，测试设备出现在 `/api/devices` 中，今日、本月和总计三个周期都保存了 400 Token、80 缓存读取和 100 输出。由此可以确认摘要完成了实际上报和入库，而不只是命令退出码为 0。

这次没有验证公网部署、真实多主机、Worker、iOS 小组件和长时间 SSE 连接。多设备使用时还必须保证 `DEVICE_ID` 唯一；相同 ID 会被覆盖。两个采集器读取同一份数据则可能造成总量翻倍，Hub 不会跨设备自动去重 session。

## 测试结果与环境隔离

`npm run typecheck` 通过。首次全量测试记录为 13233 项、13210 通过、3 失败、20 跳过，退出码 1。失败包括一个 MiMo 缓存读取次数断言和两个 Hermes Nous 登录路径测试。

当前环境预设了 `HERMES_HOME=~/.hermes`。取消该变量并使用隔离 HOME 后，`hermesLimits.test.js` 与 `mimoAccountMetadata.test.js` 共 19 项全部通过。随后在同一干净环境完整复跑，13233 项中 **13213 通过、20 跳过、0 失败**。这支持“首轮失败与真实机器环境和测试隔离有关”的解释，但不代表所有平台、所有账号状态都已验证。

对使用者而言，`doctor` 和 `preview` 比全量测试更适合作为安装验收：先确认数据源 active，再核对 Token、模型、项目、时区和价格状态，最后才开启持续同步。

## 用量与额度是两套账

本地日志回答“用了多少”，供应商额度接口回答“套餐还剩多少、何时重置”。后者可能需要 API Key、Cookie 或登录凭据，而且并非每个工具都支持。把订阅剩余百分比与 API 估算成本混在一起，容易得出错误的回本结论。

长期趋势还受 transcript 保留策略影响。Claude Code 等工具可能定期清理旧会话；本地用量归档可以保存已经观测到的每日汇总，却不会恢复从未采集的历史，也不等同于永久保存逐轮明细。

![成本与额度的区别](/root/jackssybinIndex/content-ops/token-monitor/images/03-cost-limits.png)

## 适合谁，以及部署前要检查什么

它适合同时使用多个 AI 编程工具、需要观察缓存与模型结构，或者有多台设备汇总需求的开发者。单工具用户未必需要常驻；只关心某家供应商账单的人，也应优先使用官方账单。

服务器部署建议从 `preview` 开始，确认后再连接 Hub。公网访问应使用可信私网或 HTTPS 代理，保护好可能以明文保存在配置中的共享密钥。额度凭据应采用专用、低权限账号或密钥，并先了解其权限范围。

本次没有测试桌面 GUI、真实供应商额度、CSV/JSON 导出、真实模型定价和公网同步，因此这些功能不能视为已复现。

总体看，Token Monitor 的价值在于建立了一套跨工具的用量口径和设备汇总层。它不能消除账单解释中的所有不确定性，但至少让 Token、缓存、项目和设备有了可以核对的原始数字。使用时保留对价格缺失、重复采集、会话清理和账号权限的怀疑，比简单相信一个总成本数字更重要。

#TokenMonitor #AI编程 #ClaudeCode #HermesAgent #成本监控
