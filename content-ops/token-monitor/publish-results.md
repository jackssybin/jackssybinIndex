# token-monitor 三端发布结果（2026-12-21）

项目：https://github.com/Javis603/token-monitor ｜ 全新项目，无历史稿
slug：token-monitor ｜ 网站仓库：/root/jackssybinIndex

## 一手事实
- GitHub API：4817 star / 458 fork / 159 open issues；MIT；JavaScript；创建于 2026-05-19；pushed_at 2026-12-21
- 仓库版本 v0.110.0；Node >=22.22.0；桌面 Electron + headless Agent/Hub + npm CLI + Worker
- README 宣称 57+ 工具，功能段仍有 44+ 旧表述；正文提示以支持表和 preview 为准
- 隐私：原始 prompt/response/source/会话明细默认本机；同步含 Token、成本、项目、设备与部分元数据；标题同步默认关闭且需两边同意

## 实测证据（未读取真实会话）
- 隔离 HOME=/tmp/tm-fakehome、CODEX_HOME、TOKEN_MONITOR_SHARED_DIR=/tmp/tm-state；两份虚构 Codex rollout，模型 gpt-5.2-codex，项目 fake-project；数值 140+260=400，cache 30+50=80，output 40+60=100
- 首次 preview EXIT=1：`--bucket-timezone requires a valid IANA timezone name`；/etc/localtime -> Asia/Beijing（非有效 IANA）。仅进程 `TZ=Asia/Shanghai` 后成功，未改系统时区
- preview EXIT=0：today.totalTokens=400、cacheRead=80、output=100；模型/项目均 400；两个 session 140/260；costUsd=0 且定价刷新失败，明确不是免费
- 本地 Node Hub：127.0.0.1:17421，临时 sqlite /tmp，随机密钥仅存临时文件；/api/health 200，/api/devices 无密钥 401
- `agent once` EXIT=0；Bearer 查询 /api/devices 确认 fake-test-device；today/month/allTime 均 400/80/100
- `npm run typecheck` EXIT=0
- 首轮 `npm test -- --test-concurrency=2`：13233 tests / 13210 pass / 3 fail / 20 skipped，503198ms，EXIT=1。失败：MiMo settings 打开次数 3!==1；两个 Hermes Nous 登录路径 notConfigured
- 当前机器 HERMES_HOME=/root/.hermes；`env -u HERMES_HOME HOME=/tmp/tm-test-home` 后 hermesLimits + mimoAccountMetadata 两文件 19/19 通过
- 干净环境全量复跑：**13233 tests / 13213 pass / 0 fail / 20 skipped，CLEAN_TEST_EXIT=0**
- 未复现：桌面 GUI、真实供应商额度/Cookie/Key、公网多机、Cloudflare Worker、iOS Widget、CSV/JSON 导出、真实价格、长时间 SSE/常驻、安全审计

## 网站（已上线）
- content/articles/2026/12/21/token-monitor.md；约 2559 中文字、5 张正文图（另复制了未使用的官方图到 static，无引用不影响）
- URL：https://jackssybin.cn/articles/2026/12/21/token-monitor/ → 200；5 张引用图全部 200
- Hugo 0.172.3 全量 `--minify --cleanDestinationDir` EXIT=0、0 ERROR；sync-site 351 articles / 691 entries
- 提交 f8876b6（初稿与数据）
- 注意：描述/正文已更新 clean 测试最终结果；微信和知乎也使用最终数字

## 微信公众号（草稿，未群发）
- 标题：几个AI编程工具一起烧Token，我用这份假账单跑通了多设备监控（29 display，firstPerson，0 告警）
- media_id：snS2bupQYF7HgHImnpl8sU2zQZQHqwp5BiRbBYAjT0k02CwORKQ6Fl_chNNPlZrU
- 主题 **purple**（lapis 已两篇、phycat 上篇，换第三种避免连续重复）；5 图；约 2022 中文字（上传稿）
- IP 双翼随机 c3（琥珀+喜爱+#07C160，verify rc=0，vision 全图/1:1 过）；5 篇真实相关阅读，标题 URL 逐条对库
- **遗留**：wechat-set-digest 多次 HTTP 501 WAF，digest 仍为自动摘要；source_url 在 publish frontmatter 已设置（本轮未能通过 update 回读复核）。目标 digest 107 字：
  「Token Monitor实测：两份虚构Codex会话跑通400 Token汇总与本地Hub上报，401鉴权对照；记录Asia/Beijing时区坑，全量13213通过、20跳过、0失败。讲清成本、额度和隐私边界。」

## 知乎（草稿，未公开）
- 正式 id：2118346941889356631
- edit：https://zhuanlan.zhihu.com/p/2118346941889356631/edit
- 标题：如何评价 Token Monitor：把分散的 AI 编程用量放到同一本账上，以及它的统计边界
- compact HTML 3404 chars、3 图 zhimg CDN、1 pre、6 h2；payload 3 content_image、0 本地路径、0 违规/空段
- 独立知乎封面 images/zhihu-cover.jpg 1600×900；column 无 cover 参数，未单独设置
- 临时传图草稿待删：2118346889057808806，https://zhuanlan.zhihu.com/p/2118346889057808806

## 待用户
1. 删除知乎临时草稿 2118346889057808806，保留正式 2118346941889356631
2. 微信/知乎审阅后自行公开；微信 digest 可在 WAF 恢复后补设
