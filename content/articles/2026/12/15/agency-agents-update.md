---
title: "agency-agents 五个月后再测：238 到 283 个 AI 专家，还多出一个官方原生桌面 App"
date: 2026-12-15T19:25:00+08:00
slug: agency-agents-update
description: "对 17.5 万星仓库 msitarzewski/agency-agents 的进阶实测。相较 2026-07 旧稿的 238 个专家，当前版本带 frontmatter 的 roster agent 增至 283 个、专业分区 18 个、可铺设工具 17 个，并新增官方原生桌面 App（macOS/Linux/Windows，图形化浏览安装、自动更新）与 152 个 agent 的中文化映射。在 1.9GB 无头 Linux 服务器实跑：check-divisions/check-tools/check-runbooks 三项一致性检查全过，lint-agents 0 error/58 warning，干净环境下 21 个 shell 测试脚本全部通过（含 283×15 渲染的 32 项断言）。记录两个环境坑：默认 python3 缺 PyYAML、HERMES_HOME 污染隔离测试，并清理了误写入真实 ~/.hermes 的内容。原生 App 属独立仓库本次未安装，能力描述基于官方 README。"
keywords: ["agency-agents", "AI Agent", "Claude Code", "Cursor", "Codex", "开源实测", "多智能体", "Hermes"]
categories: ["开源实测"]
tags: ["开源", "AI Agent", "实操", "Claude Code", "Cursor"]
cover: "/images/agency-agents-update/01-update-delta.png"
related:
  - "/articles/2026/10/16/superpowers-agent-skills-methodology"
  - "/articles/2026/10/27/openbot-local-multiagent-workspace"

---

今年 7 月我写过一篇 [agency-agents 安装实测](/articles/2026/07/08/agency-agents-238-specialist-installer.html)，当时这个仓库提供 238 个带人格与工作流的 AI 专家，靠一份 install.sh 就能铺到 Claude Code、Cursor、Codex、Hermes 等 15 个工具里。五个月过去，它已经涨到 175631 星、28716 fork，是 GitHub 上体量最大的 agent 人格合集之一。这种高速增长的项目最容易「名不副实」，所以我重新克隆、在那台只有 1.9GB 内存的无头服务器上完整跑了一遍它的质量脚本。

这是一篇进阶篇，不重复旧文的安装入门和 NEXUS 编队，只回答三个问题：这五个月它实质进化了什么、在干净环境里测试能不能全过、以及现在这个阶段到底该怎么用。

## 一、增量盘点：283 个专家、18 个分区、17 个工具，外加一个 App

![五个月前后的核心数据对比](/images/agency-agents-update/01-update-delta.png)

我以旧稿为基线，逐项核对当前 main 分支。带 frontmatter 的正式 roster agent 从 238 个增长到 283 个，净增 45 个；专业分区 division 从 17 个增加到 18 个；可一键铺设的 AI 工具从 15 个增加到 17 个。中文化从无到有，scripts/i18n 下有 152 个 agent 的中文名与中文描述映射，还配了 PowerShell 本地化脚本。

最大的结构性变化是交付方式。以前只有「clone + 跑脚本」一条路，现在官方推出了独立的原生桌面应用（仓库 agency-agents-app，官网 agencyagents.app），支持 macOS、Linux、Windows，图形界面里浏览全部专家、点击安装到主流 AI 编码工具，无需 clone、自动更新。

需要先界定统计口径，避免数字打架：283 指的是 18 个 division 目录内带 frontmatter 的 agent 文件数，仓库自己的 test-convert-outputs 脚本用的就是「283 roster agents」这个值；examples 等非目录资产不计入。仓库里另有 330 个 Markdown 文件，差额来自 README、CONTRIBUTING、playbook 等非 agent 文档。

## 二、283 个专家如何分布：工程和专项库占大头

![18 个专业分区的 agent 数量分布](/images/agency-agents-update/02-divisions-map.png)

按分区统计后，结构很能说明项目定位。engineering 以 66 个居首，specialized 专项专家库 59 个，marketing 营销 37 个，三块合计 162 个、超过总量一半。其后是 game-development 21、gis 13、security 12、design 10、testing 和 sales 各 9。

值得注意的是垂直领域的成体系扩张。GIS（13）、spatial-computing（6）、healthcare（3）、paid-media（7）这些都不是泛泛的万能助手，而是有明确岗位职责的专家。我抽查了 engineering 下一个「AI 数据修复工程师」的完整结构：frontmatter 含 name、description、color、emoji、vibe，正文分身份记忆、核心使命、关键规则等段落，并且明确写出职责边界——「只生成修复逻辑，绝不直接触碰生产数据」。这种「我不做什么」的负向定义，比常见的「你是一个专业的 XX」式空泛 prompt 可靠得多。

整个目录的单一事实源是 divisions.json，18 个分区各自声明 Lucide 图标名和品牌色。文件开头的注释把机制讲得很清楚：CI 的 check-divisions 脚本会校验这个 JSON、磁盘目录、convert.sh 与 lint-agents.sh 里的 AGENT_DIRS 数组、CI 路径过滤几处完全一致，任何一处漂移都会让构建失败。strategy 和 integrations 这类非分区目录则通过 NON_DIVISION_DIRS 显式排除。

## 三、两条安装路径：脚本给极客，App 给所有人

![脚本路径与原生 App 路径对比](/images/agency-agents-update/03-app-vs-script.png)

旧文讲过的脚本路径完整保留。convert.sh 负责把同一份 Markdown agent 源渲染成各工具需要的格式，install.sh 负责按工具、分区或单个 agent 铺设，支持 dry-run 空跑、link 软链接、清单批量等高级参数，Hermes 依旧采用懒加载 router 插件而不是一次性写入数百个 skill。

新增的 App 路径把门槛降到接近零。它是独立维护的原生应用，打开即可图形化浏览 283 个专家、点选安装，并跟随仓库 roster 自动更新。我重点确认了一个隐患：两条路径会不会各搞一套、内容逐渐漂移。答案是不会，底层 tools.json 统一定义了每种工具的检测目录、渲染 format 和三种安装机制（per-agent 单文件、roster 合并文件、plugin 构建产物），并明确约定相同 format 名必须产出字节级一致的文件。App 和脚本读的是同一份事实源，因此不存在两套 agent 内容分叉的问题。

当前 tools.json 里的 17 个工具是：claude-code、codex、gemini-cli、copilot、qwen、cursor、opencode、osaurus、aider、antigravity、kimi、openclaw、windsurf、hermes、vibe、zcode、dsh。相较旧稿，国产工具 qwen、kimi 以及一批新终端 agent 的覆盖明显加强。

## 四、无头服务器实测：21 个测试脚本在干净环境全过

![无头环境下的 CI 自检实测证据](/images/agency-agents-update/04-test-evidence.png)

这是纯 Markdown 加 shell 脚本的仓库，没有编译型测试框架，它的工程质量靠一整套 shell 写的 CI 自检脚本守护，对应 GitHub 上的 check-divisions、check-tools、check-runbooks、lint-agents、test-install 等工作流。我在无头机上逐个实跑，并如实记录了两个环境坑。

先跑三项一致性检查。check-divisions 返回「18 divisions consistent across divisions.json, directories, scripts, and CI」；check-tools 返回「17 tools consistent across tools.json, install.sh, and convert.sh」；check-runbooks 校验出「4 runbooks、64 agent slug references — all resolve to real agent files」。三者退出码均为 0。lint-agents 扫描 283 个文件，结果是 0 error、58 warning，warning 全部是「missing recommended section（Core Mission / Critical Rules）」这类建议性段落缺失，不阻断使用。

然后是 21 个 test-*.sh 脚本，这里踩到第一个坑。默认 python3 指向一个 Python 3.14 的虚拟环境，里面没有 PyYAML，导致 test-convert-fence-model 和 test-convert-outputs 直接报「python3 needs PyYAML and tomllib (3.11+)」。我确认系统自带的 /usr/bin/python3.11 同时具备 yaml 和 tomllib，把 /usr/bin 前置到 PATH 后，这两个测试转绿。

第二个坑更隐蔽。test-install-hermes-destination 一开始失败，提示「Hermes replaced an unrelated directory with the plugin name」。用 bash -x 跟踪后定位到根因：这台机器导出了 HERMES_HOME=/root/.hermes，而 install.sh 的 hermes_home_dir 函数逻辑是 `${HERMES_HOME:-$HOME/.hermes}`，会优先采用环境变量，于是测试本应在 mktemp 临时目录里完成的隔离安装，被重定向写进了我的真实 Hermes 环境。改用 `env -u HERMES_HOME -u HERMES_PLUGIN_DIR` 模拟干净 CI 后，该测试的 5 个子项（无关目录保护、旧插件升级、全新安装、符号链接尾斜杠防护等）全部通过。我也立即清理了误写入真实环境的插件目录、config.yaml 引用和备份文件，并复核确认零残留。

排除这两个环境问题后，21 个测试脚本在干净环境下全部通过。其中最重的 test-convert-outputs 验证了 283 个 roster agent 跨 15 种工具的渲染，输出「32 passed, 0 failed」。需要强调，这两个坑都不是项目代码缺陷——脚本对「干净 CI 环境」有合理隐含假设，但它确实提醒已经配置过 HERMES_HOME 的用户：跑安装前要留意路径隔离，最好先用 dry-run。

## 五、两个体现工程成熟度的细节

除了数量增长，我在脚本里还发现两个值得单独说的机制。其一是原创性查重 check-agent-originality.sh。随着 agent 数量膨胀，最容易出现的退化就是「换皮重复」——把某个现有 agent 的专有名词替换一下就当作新角色提交。这个脚本用「实体中性化后的 8 词 shingle 重叠度」把候选 agent 和整个 roster 比对，单纯替换国名、平台名这类 proper noun 无法掩盖文本重复，CI 会在变更文件上直接拦截。这解释了为什么库涨到 283 个还能保持角色差异化，而不是沦为同义反复的 prompt 堆。

其二是 runbook 的机器可读编队。strategy 目录下有 7 个阶段的 playbook（从 discovery、strategy、foundation 到 launch、operate）和 3 个场景 runbook（企业功能开发、事件响应、营销活动），runbooks.json 用纯 slug 引用具体 agent，App 读到后能把一个 runbook 变成「一键部署整套团队」。这正好呼应了旧文讲过的 NEXUS 编队思路，但现在它从文档约定升级成了工具可消费的契约。

中文化机制也值得一提。agent-names-zh.json 维护英文 agent 名到中文译名、中文描述的映射，配套的 PowerShell 脚本会在安装后改写 frontmatter，主要服务于 Copilot Chat 的 agent 选择器，让中文用户看到可读的角色名。需要注意它本地化的是 name 和 description 两个字段，agent 正文仍是英文，属于「入口中文化」而非全文翻译。

## 六、现阶段怎么用最稳，以及边界

![适用人群与注意事项判断](/images/agency-agents-update/05-verdict.png)

**适合现在使用的**：想给 Claude Code、Cursor 等批量配置专家角色的个人开发者；需要营销、工程、财务成套 agent 的多职能小团队；不想碰命令行、偏好图形界面的用户可以直接用官方 App；需要中文 agent 名与描述的中文团队；以及看重 CI 一致性和供应链可审计性的团队——divisions.json 单一事实源加构建期一致性校验，对这类诉求很友好。

**需要注意的边界**：项目仍有 296 个 open issue，处于高速迭代期，agent 内容可能频繁调整；部分工具存在数量上限，例如旧稿提过 OpenCode 的 119 上限，一次全装会出问题，必须筛选；58 个 lint warning 说明部分专家的推荐段落还不齐全；原生 App 在独立仓库 agency-agents-app 维护，其稳定性需要单独评估，本次我没有安装复现；最关键的是，agent 的实际质量参差不齐，关键业务场景的交付物仍然必须人工复核，它提供的是高质量起点而非免责的自动决策。

我的落地建议是把它当作「可筛选的专家目录」而非「全量启用的武器库」。最稳的路径是先用 App 或脚本的 dry-run 模式通览，结合自己的工作流挑选 10 到 30 个高频角色小批量安装；Hermes 用户继续使用懒加载 router，避免一次性塞入数百个 skill 撑爆上下文。

## 结语

补一句关于实测方法的说明，方便你自己复现。整个验证不需要任何编译环境或付费 API，一台普通 Linux 机器加 bash、python3.11 即可：先跑 check-divisions、check-tools、check-runbooks 三个一致性检查确认目录契约，再用 lint-agents 看健康度，最后循环执行 scripts 下全部 test-*.sh。唯一要留意的是环境干净度——如果你的机器和我一样已经配置了 HERMES_HOME 或默认 python3 不是 3.11+，记得用 env -u 清掉相关变量、并把带 PyYAML 的解释器前置到 PATH，否则会复现我遇到的两个假失败。这也是这类「纯 shell 自检」类仓库的通用排障思路：测试失败先怀疑环境假设，再看代码。

五个月里，agency-agents 从一个「238 个 prompt 的合集」进化成了有原生 App、有系统中文化、有 CI 一致性契约和 21 个测试脚本守护的 agent 目录工程。我在无头机上验证到的 21/21 测试通过与 0 error lint，说明它的工程化是真实的而非停留在 README；而两个环境坑也提醒我们，再成熟的脚本也要在理解其假设的前提下使用。未复现的部分同样如实交代：原生桌面 App 属独立仓库，本次仅基于官方 README 描述，未实际安装；真实模型调用各 agent 的产出质量，需要在具体业务里另行评估。

项目地址：https://github.com/msitarzewski/agency-agents
