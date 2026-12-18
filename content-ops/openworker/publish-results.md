# OpenWorker 三端发布结果（2026-12-18）

项目：https://github.com/andrewyng/openworker ｜ 全新项目（无历史稿，slug: openworker）
网站仓库确认：/root/jackssybinIndex（Hugo，remote jackssybin/jackssybinIndex）

## 一手事实
- GitHub API：23836 star / 3379 fork / 514 open issues；MIT；2026-07-20 创建；主语言标注 Rust；pushed_at 2026-12-17
- 仓库版本 0.3.4；桌面 App Python 引擎（aisuite）+ React/Tauri；harness SDK 独立 Rust 引擎；WorkerBots 终端
- npm @openworkerai/harness-sdk 发布版 0.1.0-beta.6；仓库 typescript-sdk package.json 0.1.0-beta.7
- 官方桌面：macOS Apple Silicon 签名公证、Windows 10/11 x64 未代码签名；README 未列 Linux 桌面下载（build_linux.sh 不等于官方同等桌面发布）
- 治理：hard floors、discuss/plan/interactive/bypass/dangerously/auto-approve、reviewer 只能 ask→allow 不能 blocked→allow、审计批准来源、OpenShell 仅会话目录+网络白名单且无密钥；application callbacks 仍用应用权限
- local-first 不等于离线：云模型/连接器/OAuth 仍有数据交互

## 实测证据（1.9GB 无头 Linux，无 GPU）
- Python 3.11.6 / Node 22.22.0 / 独立 .venv；`pip install -e ".[messaging,dev,bedrock]"` 成功
- `openworker version` = 0.3.4；`machine status --json`：joined=false、sandbox.provider=direct
- `python -m coworker.server.run --cwd /tmp/ow-work --port 8799 --check` = ok；服务监听 127.0.0.1:8799
- HTTP 对照（不打印 token）：/v1/health 无 token 200 且仅最小 status（tokenless_paths 有意设计）；/v1/sessions 无 token 401、带 X-OpenWorker-Token 200 且 sessions=[]
- 后端首轮全量 pytest：6030 passed、66 skipped、1 failed，576.50s。失败 test_a_folder_request_is_asked_and_yes_gives_the_folder：HOME=/root 时显示 /root→~ 而断言期待绝对路径，授权返回值正确
- 对照：HOME=/root 失败；HOME=/tmp/ow-home 同用例通过；test_run_cli.py 34 passed/26.05s
- 干净环境全量复跑：HOME=/tmp/ow-home TMPDIR=/tmp pytest tests -q，**6031 passed、66 skipped、0 failed，561.99s，EXIT=0**（日志 /tmp/ow-pytest-clean.log，临时克隆清理后不保留）
- TypeScript SDK：npm ci && npm test，build 成功，32 tests pass / 0 fail / 0 skip
- 未复现：付费/云端模型调用、会议笔记→brief.md 端到端、桌面 App 安装、OpenShell、第三方连接器、Slack 委派、语音、本地模型、Rust SDK 嵌入

## 网站（已上线）
- content/articles/2026/12/18/openworker.md；约 2679 中文字（后续补 clean 结果略增）、6 图
- https://jackssybin.cn/articles/2026/12/18/openworker/ → 200；6 张正文图全 200；sitemap/同步数据已更新（349 articles/689 search entries）
- 日期 09:55，早于部署；避免 Hugo future-date
- Hugo 0.147.9 本地因旧模板 `hugo.Data` 全量构建失败（已知旧文章/首页问题）；下载 CI 同款最新 Hugo **0.172.3** 后 `--minify --cleanDestinationDir` 全量构建 EXIT=0、0 ERROR，新文章 index.html 存在
- 提交：f711d9f 初稿；9196b4a 补 clean 测试结果
- 注意：测试时 export HOME=/tmp/ow-home 会导致后续 git 找不到身份/凭据，git 命令前恢复 `export HOME=/root`

## 微信公众号（草稿，未群发）
- 标题：AI 想动你的文件怎么办？OpenWorker 把审批、审计和沙箱写进了架构（32 字，question 钩子；upload 校验 0 告警）
- media_id：snS2bupQYF7HgHImnpl8sXojusJIC5WmrvqPxMekJWKreqI__CWwKXxUMJ5HeCS_（与 cinecode 同 ID 前缀但为不同草稿，完整值存本机 /tmp/ow-media-id.txt；如失效按标题 batchget 定位）
- 6 图；lapis；IP 双翼随机 c1（纯黑+疲惫+#07C160，verify rc=0，vision 全图/1:1 过）；5 篇真实相关阅读，标题与 URL 已逐条对库
- 正文 HTML 长度 20860；content_source_url 已正确指向 GitHub（frontmatter 生效）
- **遗留**：wechat-set-digest 的 draft/update 再次被腾讯 WAF 拦截 HTTP 501（waf.tencent.com），多次未成功。当前为 wenyan 自动 digest（54 字，取开头），不影响正文/封面/阅读原文。待 WAF 解除可重跑 set-digest，目标 digest：
  「2.38万星OpenWorker实测：CLI与本地服务鉴权对照，后端6030项通过、1项路径断言差异定位，SDK 32项全过；讲清审批、审计、OpenShell沙箱与安装边界。」
- 微信稿保留首轮 6030+1 failed 的完整叙述（未再做 update，避免触发 WAF/覆盖风险）；网站已补 clean 全绿，publish-results 记录最终事实

## 知乎（草稿，未公开）
- 正式草稿 id：2117201367878066929
- edit：https://zhuanlan.zhihu.com/p/2117201367878066929/edit
- compact HTML 4405 chars、6 图全 zhimg CDN、7 h2、无 table；payload 复核 6 content_image、0 本地路径、0 图片违规/空段
- 标题：如何评价 OpenWorker：一个把审批、审计和沙箱写进架构的开源 AI 同事
- 正文约 1600+ 中文字，calmer argument-first；无公众号 CTA
- 临时传图草稿（待手动删）：2117201285153830159，https://zhuanlan.zhihu.com/p/2117201285153830159
- 独立知乎封面 images/zhihu-cover.jpg（1600×900，由官方 SDK 架构图留白适配）；当前 column 脚本无 cover 参数，未单独上传封面字段

## 待用户
1. 知乎后台删除临时草稿 2117201285153830159，保留正式 2117201367878066929
2. 微信/知乎审阅后自行公开（均仅草稿）
3. 可选：WAF 解封后重跑微信 set-digest 覆盖自动摘要
