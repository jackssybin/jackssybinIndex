---
title: "别再手写 agent 了，这个 17 万星仓库把 283 个专家做成了原生 App"
author: "jk"
digest: "五个月后再测17.5万星agency-agents：AI专家238涨到283个，新增官方原生桌面App与152个中文名。无头机21个测试脚本全过、lint零错，附两个环境坑排查。"
cover: "/root/jackssybinIndex/content-ops/agency-agents-update/covers/cover-ip.jpg"
source_url: "https://github.com/msitarzewski/agency-agents"
theme: "lapis"
hands_on: false
---

如果你也攒了一堆「你是一个专业的 XX」式 prompt，却总觉得散乱、难复用、装不进顺手的工具，这个项目正好解决这个痛点。今年 7 月我写过一篇 agency-agents 的实测，当时它是 238 个带人格的 AI 专家、一份 install.sh 铺到 15 个工具。五个月过去，这个仓库已经涨到 17.5 万星、2.87 万 fork，成了 GitHub 上最受欢迎的 agent 合集之一。我重新把它克隆下来跑了一遍，发现变化不小——专家涨到 283 个，还多了一个不用 clone、点几下鼠标就能安装的官方原生桌面 App。

这篇是进阶篇，不重复旧文讲过的安装入门，只讲这五个月它到底进化了什么、我在无头服务器上实测到了什么，以及现在该怎么用最稳。

![五个月前后的核心数据对比](/root/jackssybinIndex/content-ops/agency-agents-update/media/01.png)

## 先看增量：从 238 到 283，还多了一个 App

我把当前版本和 7 月旧稿逐项做了对比。带 frontmatter 的正式专家 agent 从 238 个增加到 283 个，净增 45 个；专业分区 division 从 17 个增加到 18 个；可一键铺设的 AI 工具从 15 个增加到 17 个。最大的变化是交付方式——以前只能 clone 仓库跑脚本，现在官方出了一个支持 macOS、Linux、Windows 的原生桌面应用，图形界面里就能浏览全部专家、点击安装到 Claude Code、Cursor、Codex 等工具，还能自动更新。另外新增了系统级中文化，目前有 152 个 agent 的中文名和中文描述映射。

需要先说明统计口径：283 这个数字是 18 个 division 目录内、带 frontmatter 的 roster agent 数量，仓库自己的测试脚本用的也是这个值；examples 之类的示例资产不计入。

## 283 个专家是怎么分布的

![18 个专业分区的 agent 数量分布](/root/jackssybinIndex/content-ops/agency-agents-update/media/02.png)

我按分区数了一遍，结构很能说明它的定位。engineering（工程）以 66 个居首，specialized（专项专家库）59 个紧随其后，marketing（营销）37 个，这三块就占了一半多。往下是 game-development（游戏开发）21 个、gis（地理信息）13 个、security（安全）12 个、design（设计）10 个、testing 和 sales 各 9 个。

值得注意的是垂直领域的成体系增长：GIS、空间计算、医疗健康、付费媒体这些都不是泛泛的「万能助手」，而是有明确岗位职责的专家。我随手打开一个工程类 agent 看结构，它有 name、description、color、emoji、vibe 这些 frontmatter，正文分身份记忆、核心使命、关键规则等段落，还会写清楚「我不做什么」——比如数据修复专家就明确强调只生成修复逻辑、绝不直接碰生产数据。这种边界感比一堆「你是一个专业的 XX」式 prompt 要扎实。

整个目录的事实源是 divisions.json，18 个分区各自带图标和品牌色。CI 里有个 check-divisions 脚本会校验这个文件、磁盘目录、convert.sh 和 lint 脚本里的目录数组、CI 路径过滤几处完全一致，对不上就直接构建失败。

## 最大的惊喜：官方原生桌面 App

![脚本路径与原生 App 两条安装路径对比](/root/jackssybinIndex/content-ops/agency-agents-update/media/03.png)

旧文里安装全靠两条命令：convert.sh 负责把同一份 Markdown agent 源渲染成各个工具的格式，install.sh 负责按工具、分区或单个 agent 铺设。这套脚本路径现在完整保留，适合 CI 和喜欢命令行的人，支持 dry-run 空跑、软链接、清单批量等高级用法，Hermes 依然走懒加载 router 插件。

新增的 App 路径则把门槛降到了几乎为零。它是一个独立维护的原生应用（在 agency-agents-app 仓库），打开就能图形化浏览全部 283 个专家，点一下就装进对应的 AI 编码工具，不用 clone、不用跑脚本，而且会跟随仓库的 roster 自动更新。

我特意确认了两条路径会不会各搞一套、内容漂移。答案是不会：底层的 tools.json 统一定义了每种工具的检测目录、渲染 format 和安装机制（per-agent 单文件、roster 合并文件、plugin 构建产物三类），相同 format 名保证字节级一致的输出。App 和脚本读的是同一份事实源，所以你在 App 里看到的专家和命令行装的是同一批。

## 无头服务器实测：21 个测试脚本全过

![无头环境下的 CI 自检实测证据](/root/jackssybinIndex/content-ops/agency-agents-update/media/04.png)

这是个纯 Markdown 加 shell 脚本的仓库，没有传统意义上的编译型测试框架，它的质量靠一整套 shell 写的 CI 自检脚本守护。我在那台 1.9GB 内存的无头机上逐个实跑，过程踩了两个真实的环境坑，这里如实记录。

先跑三个一致性检查：check-divisions 返回「18 个分区在 json、目录、脚本、CI 间完全一致」，check-tools 返回「17 个工具在 tools.json、install.sh、convert.sh 间一致」，check-runbooks 校验 4 个 runbook 里 64 个 agent 引用全部能解析到真实文件，三个都是 0 退出码。lint-agents 扫描 283 个文件，结果是 0 error、58 个 warning——warning 全是「缺少推荐段落（如 Core Mission / Critical Rules）」这类建议性提示，不阻断使用。

然后是 21 个 test-*.sh 测试脚本，这里踩了第一个坑：默认的 python3 指向一个 3.14 的虚拟环境，里面没装 PyYAML，导致两个 convert 测试直接报「python3 needs PyYAML and tomllib」。我发现系统自带的 /usr/bin/python3.11 同时有 yaml 和 tomllib，把它前置到 PATH 后这两个测试立刻转绿。

第二个坑更隐蔽，也更值得讲。test-install-hermes-destination 这个测试一开始失败，报「Hermes 替换了无关目录」。我用 bash -x 跟踪才发现，根因是这台机器上导出了 HERMES_HOME=/root/.hermes 环境变量，而安装脚本的 hermes_home_dir 函数会优先读这个变量，导致测试本该在临时目录里做的隔离，被重定向写到了我的真实 Hermes 环境。用 env -u HERMES_HOME 模拟干净 CI 环境后，这个测试的 5 个子项全部通过。我也第一时间清理了误写入真实环境的插件目录和 config.yaml 里的引用，并复核确认没有残留。

把两个环境变量问题排除后，21 个测试脚本在干净环境下全部通过，其中最重的 test-convert-outputs 验证了 283 个 roster agent 跨 15 种工具的渲染，32 项断言全过。这两个坑都不是项目代码缺陷，而是测试对「干净环境」有隐含假设，但它也提醒我们：在已经配过 HERMES_HOME 的机器上跑安装，要格外注意路径隔离。

## 现在该怎么用最稳

![适用人群与注意事项判断](/root/jackssybinIndex/content-ops/agency-agents-update/media/05.png)

**适合现在用的**：想给 Claude Code、Cursor 等批量配置专家角色的人；需要营销、工程、财务成套 agent 的多职能小团队；偏好图形界面、不想碰命令行的用户可以直接上官方 App；需要中文 agent 名的中文团队；以及看重 CI 一致性和供应链可审计性的团队。

**要注意的**：项目还有 296 个 open issue，处于高速迭代期，内容可能频繁调整；部分工具有 agent 数量上限，比如旧文提过 OpenCode 的 119 上限，一次全装反而出问题，需要筛选；58 个 lint warning 说明部分专家的段落还不齐全；原生 App 在独立仓库维护，要单独评估；最关键的是，agent 质量本身参差不齐，关键业务场景的交付物仍然要人工复核，别把它当全自动魔法。

我的建议是把它当成一个「可筛选的专家目录」而不是「全量启用的武器库」。最稳的用法是先用 App 或者脚本的 dry-run 模式浏览，按自己的工作流挑 10 到 30 个高频角色小批量安装；Hermes 用户继续用懒加载 router，避免一次塞几百个 skill。项目地址我放在「阅读原文」，文末也贴了纯文本。

GitHub 项目地址（纯文本，可复制到浏览器打开）：
https://github.com/msitarzewski/agency-agents

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
项目地址我放在了「**阅读原文**」，文末也贴了纯文本链接可复制：
https://github.com/msitarzewski/agency-agents

相关阅读：
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [DeepSeek 官方出了 22 份接入指南，覆盖 Claude Code 到 Copilot，配置只要 3 分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)
- [用了三个月 Claude Code，我终于装上了 ADHD 输出模式](https://mp.weixin.qq.com/s/pvpTovUEWocgSWsRlcXHbA)
- [30MB 内存替代 Chromium！这个开源 Rust 无头浏览器太香了](https://mp.weixin.qq.com/s/8CtFLrv-MO_ljIuRA4yJlw)

> 实测声明：本文数据来自 GitHub API 与一台 1.9GB 无头 Linux 服务器的真实运行（21 个 shell 测试脚本全过、32 项 convert 断言全过、lint 0 error）。两个失败项经排查均为环境问题（默认 python3 缺 PyYAML、HERMES_HOME 污染隔离测试），切换 python3.11 并清理环境变量后转绿，测试期间误写入真实 ~/.hermes 的内容已彻底清理。原生桌面 App 为独立仓库，本次未安装复现，其能力描述基于官方 README。
