# agency-agents 进阶篇 三端发布结果（2026-12-15）

项目：https://github.com/msitarzewski/agency-agents ｜ **增量/进阶篇**（非新选题）
- 旧稿：2026-07-08《238 个 specialist installer》slug: agency-agents-238-specialist-installer（保留未动，线上 200）
- 本篇新 slug：agency-agents-update

## 一手核验事实（GitHub API + 本机实测）
- 175631 star / 28716 fork / 296 open issues；2025-10-13 创建；MIT；Shell 标注（纯 Markdown agent 库 + shell/Python 工具链）
- 增量对比旧稿（238 agent / 17 division / 15 工具）：
  - 当前 283 个带 frontmatter 的 roster agent（+45），18 division（+1），17 工具（+2）
  - 新增官方原生桌面 App（独立仓库 agency-agents-app，macOS/Linux/Windows，图形化安装自动更新）
  - 新增 152 个 agent 中文名映射（scripts/i18n，仅本地化 frontmatter 的 name/description，正文仍英文）
  - 16 个 strategy 文档（7 playbook + 3 runbook + runbooks.json 机器可读编队）
- 统计口径：283 = 18 division 内带 frontmatter 文件数（仓库 test-convert-outputs 自测同值）；全仓 330 md 含文档；17 工具见 tools.json
- 工程机制：divisions.json 单一事实源 + check-divisions CI 一致性；check-agent-originality 用 8 词 shingle 查重防换皮

## 实测证据（1.9GB 无头 Linux）
该仓库无编译型测试，质量靠 21 个 shell 测试脚本 + CI 自检：
- check-divisions：18 divisions 一致，rc=0
- check-tools：17 tools 跨 json/install/convert 一致，rc=0
- check-runbooks：4 runbooks、64 agent 引用全可解析，rc=0
- lint-agents：283 文件，0 error、58 warning（推荐段落缺失，不阻断）
- 21 个 test-*.sh：干净环境全部通过；test-convert-outputs 32 项断言全过（283×15 渲染）
- **两个环境坑（均非代码缺陷，已转绿）**：
  1. 默认 python3 是缺 PyYAML 的 3.14 venv → 换 /usr/bin/python3.11（有 yaml+tomllib）
  2. 本机 HERMES_HOME=/root/.hermes 污染 hermes 隔离测试 → env -u HERMES_HOME 模拟干净 CI 后 5 子项全过
- 副作用处理：测试曾误写真实 ~/.hermes（插件目录+config.yaml 引用+备份），已彻底清理并复核无残留
- 未复现：原生 App（独立仓库，仅据 README 描述）；真实模型调用各 agent 的产出质量

## 三端产出
### 网站（Hugo，已上线）
- content/articles/2026/12/15/agency-agents-update.md（2585 中文字，5 图，七章节，日期 19:25 避未来时间）
- https://jackssybin.cn/articles/2026/12/15/agency-agents-update/ → 200；5 图全 200；sitemap 收录；sync-site（347 文章/687 搜索条目）
- 旧稿线上 200 未受影响；提交 cb630c1

### 微信公众号（草稿，未群发）
- 标题：别再手写 agent 了，这个 17 万星仓库把 283 个专家做成了原生 App（32 字 quantify+contradiction，闸门 0 告警）
- Media ID：snS2bupQYF7HgHImnpl8sUBhnJL0pcpB0W8axuFSp0N6as_52QRXLGk0a0GSzX8r
- IP 双翼封面（随机 c2：cream+疲惫+#F97316，verify rc=0，vision 双图过）；lapis；5 图；5 篇真实相关阅读（全在库核对）；GitHub 纯文本；正文无非 mp 超链接；hands_on:false
- **遗留问题**：wechat-set-digest 的 draft/update 接口被腾讯 WAF 拦截（HTTP 501，waf.tencent.com 跳转），batchget 等只读接口正常、token 有效。多次重试（含等待 2 分钟）仍 501。草稿保留 wenyan 自动生成的 54 字 digest（质量可用），content_source_url 已正确设置。待 WAF 风控解除后可手动在后台或重跑 set-digest 覆盖为 89 字版本。

### 知乎专栏（草稿，未公开）
- 正式草稿 id：2116256148286337882，https://zhuanlan.zhihu.com/p/2116256148286337882/edit
- compact HTML（4411 字符，5 图全 zhimg CDN、零违规/本地路径/table），payload 复核 5 图嵌入
- cookie 探活有效（jackssybin 200）；正文 1964 中文字
- 临时草稿（传图产生，待手动删）：id 2116255972725372649，https://zhuanlan.zhihu.com/p/2116255972725372649

## 待用户手动
1. 知乎后台删临时草稿 2116255972725372649，保留正式 2116256148286337882
2. 微信/知乎审阅后自行公开（本次仅草稿）
3. （可选）微信 WAF 解封后重跑 set-digest 覆盖 digest；当前自动 digest 不影响发布
