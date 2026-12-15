# 如何评价 17.5 万星的 agency-agents：五个月后我重跑了它的 21 个测试脚本，看 283 个 AI 专家是否名副其实

agent 合集类项目最容易陷入「数量繁荣、质量空心」的质疑——star 涨得快，但里面到底是可复用的专家角色，还是一堆换皮 prompt？msitarzewski/agency-agents 现在已经有 17.5 万星。我在 2026 年 7 月做过一次实测（当时 238 个 agent、15 个工具），五个月后重新克隆，在一台 1.9GB 内存的无头服务器上把它的质量脚本完整跑了一遍。这篇只讲增量变化、实测证据和适用边界，不重复旧文的安装入门。

## 一、先厘清它这五个月变了什么

![五个月前后核心数据对比](/root/jackssybinIndex/content-ops/agency-agents-update/images/01-update-delta.png)

以旧稿为基线逐项核对，当前 main 分支带 frontmatter 的正式 roster agent 从 238 个增至 283 个（净增 45），专业分区从 17 个增至 18 个，可一键铺设的 AI 工具从 15 个增至 17 个，新增 152 个 agent 的中文名映射。最大的结构性变化是出现了官方原生桌面 App——独立仓库 agency-agents-app，支持 macOS/Linux/Windows，图形化浏览和安装、自动更新，不再强制 clone 仓库。

需要先界定统计口径：283 是 18 个 division 目录内带 frontmatter 的 agent 文件数，仓库自测脚本 test-convert-outputs 用的就是这个值；整个仓库有 330 个 Markdown，差额是 README、CONTRIBUTING、playbook 等非 agent 文档。

## 二、283 个专家的分布，暴露了真实定位

![18 个专业分区的 agent 数量分布](/root/jackssybinIndex/content-ops/agency-agents-update/images/02-divisions-map.png)

按分区统计，engineering（66）、specialized（59）、marketing（37）三块占了一半以上，其后是 game-development（21）、gis（13）、security（12）、design（10）。这说明它不是均匀撒网的 prompt 堆，而是围绕「一个完整代理机构的岗位编制」在建库。

我抽查了工程类 agent 的实际内容。以 AI 数据修复工程师为例，frontmatter 有 name、description、color、emoji、vibe，正文分身份记忆、核心使命、关键规则等段落，并且明确写出负向边界——只生成修复逻辑、绝不直接改生产数据。这种「定义自己不做什么」的写法，比「你是一个专业的 XX」式空泛角色可靠。更关键的是仓库有 check-agent-originality.sh 用 8 词 shingle 重叠度做查重，专门拦截替换专有名词的换皮 agent，这是它涨到近 300 个还没泛滥成灾的制度性原因。

## 三、两条安装路径，底层是同一份事实源

![脚本路径与原生 App 路径对比](/root/jackssybinIndex/content-ops/agency-agents-update/images/03-app-vs-script.png)

旧的脚本路径完整保留：convert.sh 把 Markdown 源渲染成各工具格式，install.sh 按工具/分区/单 agent 铺设，支持 dry-run、软链接和清单批量，Hermes 仍是懒加载 router。新的 App 路径零命令，点击即可安装。

我重点验证了两条路径会不会内容漂移。tools.json 统一定义每个工具的检测目录、渲染 format 和三类安装机制（per-agent、roster、plugin），并约定相同 format 必须字节级一致输出；App 和脚本读同一份 divisions.json/tools.json，所以不存在两套 agent 分叉。当前支持的 17 个工具里，qwen、kimi 等国产工具和一批新终端 agent 的覆盖比五个月前明显加强。

## 四、无头服务器实测：21 个测试脚本全过，以及两个真实的坑

![无头环境下的 CI 自检证据](/root/jackssybinIndex/content-ops/agency-agents-update/images/04-test-evidence.png)

这个仓库没有编译型测试，质量靠 shell CI 脚本守护。我先跑三项一致性检查：check-divisions 确认 18 个分区在 JSON、目录、脚本、CI 间一致；check-tools 确认 17 个工具跨三个文件一致；check-runbooks 确认 4 个 runbook 里 64 个 agent 引用全部可解析，均退出码 0。lint-agents 扫 283 个文件，结果 0 error、58 warning，warning 全是推荐段落缺失，不阻断。

跑 21 个 test-*.sh 时遇到两个环境坑。第一个：默认 python3 是缺 PyYAML 的 3.14 虚拟环境，两个 convert 测试报错，切换到系统 python3.11（同时有 yaml 和 tomllib）后转绿。第二个更隐蔽：test-install-hermes-destination 失败，bash -x 跟踪发现是本机导出的 HERMES_HOME 被 install.sh 优先读取，导致本该在临时目录的隔离安装写进了真实环境；用 env -u HERMES_HOME 模拟干净 CI 后，5 个子项全过。我也清理了误写入真实 ~/.hermes 的内容并复核无残留。

排除环境因素后，21 个测试脚本全部通过，其中 test-convert-outputs 验证 283 个 agent 跨 15 种工具的渲染，32 项断言全过。结论是这两个失败都源于测试对干净环境的隐含假设，而非代码缺陷；但它提醒已配置 HERMES_HOME 的用户，安装前务必注意路径隔离。

这套验证完全不需要编译环境或付费 API，普通 Linux 机器加 bash 和 python3.11 就能复现，顺序是先跑三个一致性检查确认目录契约、再用 lint 看健康度、最后循环执行全部 test-*.sh。对这类纯 shell 自检仓库，通用排障思路是：测试一旦失败，先怀疑解释器版本和环境变量这类外部假设，再去看脚本本身——我这次的两个坑都属于前者，而不是仓库质量问题。测试期间我一度因为 HERMES_HOME 被重定向而误写了真实 ~/.hermes，发现后已删除插件目录、移除 config.yaml 引用并复核无残留，这也反向证明了安装脚本确实具备写真实环境的能力，隔离运行不是可选项。

## 五、工程成熟度的另外两个信号

其一是 runbook 的机器可读化。strategy 下有 7 阶段 playbook 和 3 个场景 runbook，runbooks.json 用纯 slug 引用 agent，App 能把一个 runbook 一键部署成整套团队——旧文讲的 NEXUS 编队从文档约定升级成了工具契约。其二是中文化的边界很诚实：脚本只本地化 frontmatter 的 name 和 description（服务 Copilot 选择器），agent 正文仍是英文，属于入口中文化而非全文翻译，没有夸大。

## 六、适用边界与结论

在给结论前，有必要把它放回同类项目的坐标系里。现在获取 agent 角色大致有三条路：一是自己在项目里写零散的 CLAUDE.md 或 .cursor 规则，灵活但无法沉淀、换工具就作废；二是各工具官方市场里的单个 agent，质量有背书但彼此孤立、不成体系；三就是 agency-agents 这种「岗位编制式」的成库方案，用统一 frontmatter 和转换层把一份源同时铺到十几个工具。它的独特价值不在某个 agent 多聪明，而在「一份源、多工具、带一致性校验」的工程化分发能力——这也是为什么 convert 渲染的字节级一致性和 divisions 单一事实源会被做成 CI 硬约束。

但这套模式也有先天局限。agent 的效果高度依赖底层模型能力和你的提示上下文，仓库能保证的是角色定义的结构完整与不重复，保证不了最终交付质量；283 个角色里真正高频可用的，对多数人可能也就是其中二三十个。加上 296 个 open issue 和仍在演进的 App，把它当作「随取随用的专家素材库」是合理预期，当作能替代团队专业判断的自动化系统则会失望。

![适用人群与注意事项](/root/jackssybinIndex/content-ops/agency-agents-update/images/05-verdict.png)

适合现在用的：批量给 Claude Code/Cursor 配专家角色的人、需要成套职能 agent 的小团队、偏好图形界面的用户（用官方 App）、中文团队、以及看重 CI 一致性和供应链可审计性的团队。要谨慎的：项目仍有 296 个 open issue、高速迭代内容会变；部分工具有数量上限（如 OpenCode 119），不能全量装；58 个 warning 说明部分角色段落不齐；App 在独立仓库需单独评估；最根本的是 agent 产出质量参差，关键业务必须人工复核。

我的总体判断：经过五个月，它从 prompt 合集进化成了有 App、有 i18n、有 CI 契约和原创性查重的 agent 目录工程，21/21 测试通过和 0 error lint 支撑了工程可信度。但正确用法是把它当「可筛选的专家目录」，挑 10-30 个高频角色小批量引入，而不是全量启用。未复现部分如实说明：原生 App 本次未实际安装，能力描述基于官方 README；各 agent 在真实模型上的产出质量需结合业务另行评估。

#AIAgent #开源项目 #ClaudeCode #Cursor #效率工具
