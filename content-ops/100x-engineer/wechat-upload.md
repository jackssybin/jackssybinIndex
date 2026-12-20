---
title: "AI说做完的按钮没反应？100x把测试、审查和证据报告串成了一条流水线"
author: "jk"
digest: "100x技能实测：删除pay整数校验后pay(1.5)被当场抓住；全量1192项测试0失败，95个突变新旧对照77/95与95/95。附安装、六种验证性质及未复现边界。"
cover: "/root/jackssybinIndex/content-ops/100x-engineer/covers/cover-ip.jpg"
source_url: "https://github.com/DeadInternetStudios/100x-engineer-skill"
theme: "phycat"
---

如果你也遇到过这种事：AI 说功能已经完成，你点开按钮却毫无反应，让它修，它又告诉你测试通过了。问题往往不是它不会写代码，而是「什么算能用」没有被写成可以检查的规则。

最近实测的 100x Engineer Skill，想补上的就是最后这 10%。它不是新模型，而是一组装进 Claude Code、Codex、Cursor 等工具的技能，加一个负责验证、截图、评审和报告的 Node CLI。GitHub 约 8132 星，MIT 协议，当前版本 0.1.9。

我删掉它支付示例里的一行整数校验，结果检查器准确抓住了 `pay(1.5)`。但这并不等于它能证明整个 App 正确，下面把实测和边界一起说清楚。

![100x 官方工作流：计划、构建、复核、报告](/root/jackssybinIndex/content-ops/100x-engineer/media/01.png)

## 它把“已完成”改成一串证据

普通 Agent 常常最后顺手补几个测试，再凭对话记忆写一段总结。100x 把流程拆成四步：先写可测试的 brief，确定哪个规则绝不能坏；再构建并优先尝试高风险部分；然后让第二个模型评审，发现的问题要修复、拒绝或延期；最后用保存的命令、截图、检查结果和评审意见生成报告。

![四阶段中文流程与成本提醒](/root/jackssybinIndex/content-ops/100x-engineer/media/02.png)

运行记录主要在 `.100x/`，长期检查放在 `verify/`。`verify/ledger.tsv` 会记录规则覆盖了哪些代码，代码变化后对应条目过期，需要重新验证。最终报告不是一句「我测过了」，而是让你自己打开功能、看截图和评审异议。

代价也很实际：普通完整运行可能持续数小时，每轮打磨和评审都消耗模型额度。只想花约 15 分钟看原型，可以用 `/100x-mockup`，但它不做独立评审，报告里会明确写着未复核。小改动没必要上这套重流程。

## 形式化验证，只验证你写清楚的小模型

「形式化验证」听起来像要证明整个程序，100x 的官方文档反而明确说：不能这样验证任意完整应用。它把账单、支付这类关键逻辑切成小块，建立状态模型，再调用项目里的真实函数。

![状态、迁移、前置条件、后置条件、不变量与活性](/root/jackssybinIndex/content-ops/100x-engineer/media/03.png)

它检查六类东西：状态由什么组成；有哪些动作和输入；什么情况下允许执行；执行后必须满足哪些字段关系；哪些不变量在任何可达状态都不能破坏；以及在公平调度等假设下，有效订单最终能否完成。

比如「钱要算对」没法直接检查，「每个人的份额加起来等于账单加小费，精确到分，且不能为负」才能写成规则。

还有两个容易忽略的边界。守卫只检查你列出来的输入，所以它会要求尝试零、负数、小数和越界值；字段覆盖检查 `pinned` 是抽样，不是穷尽。搜索碰到上限会标记 `BOUNDED`，这时不能据此认定活性成立。没人写进模型的业务约束，它也不会自动知道。

## 我删掉一行校验，看看它能不能抓住

先运行仓库自带的订单检查器：

```bash
node skills/100x/assets/property-checker.mjs
```

原版退出码 0，支付守卫、后置条件、参数值、死锁、覆盖和活性检查都通过。`values:pay` 实际试了 `-1、0、0.5、1、1.5、2、3、4`。

然后我复制一份文件，只删掉 `pay` 实现里的 `!Number.isInteger(amount) ||`，模型中的前置条件不动。再运行副本，退出码变成 1：

```text
FAIL guard:pay. the model forbids pay(1.5)
but the implementation accepted it ...
"paid":1.5
Steps: pay(1.5).
```

![实测结果：原版通过，突变版退出码1，强度套件39项通过](/root/jackssybinIndex/content-ops/100x-engineer/media/04.png)

这对应仓库 Issue 26：旧示例没有真正尝试小数，删掉整数检查后仍可能通过；新版把小数纳入输入，才把这个缺口暴露出来。

我还跑了属性检查器强度测试，39 项全过。其中一组同一批 95 个植入缺陷的对照很有意思：0.1.4 的冻结检查器抓住 77 个、漏掉 18 个；当前版本抓住 95 个。官方自己提醒，新版作者事先知道那 18 个缺口，所以 95/95 只能说明已知问题被补上，不能说明未来所有 bug 都能抓到。

![官方支付示例：删除整数检查后接受 pay(1.5)，恢复后拒绝](/root/jackssybinIndex/content-ops/100x-engineer/media/05.png)

## 全量 1192 项测试与隔离安装

`npm ci && npm test` 的最终结果是 **1192 项，1145 通过、47 跳过、0 失败**，用时约 1012 秒，退出码 0。`100x validate` 也返回 `validate ok`。跳过项和环境或可选依赖有关，不能说 1192 项全部实际执行。

安装我没有碰真实的 `~/.agents`，而是把 HOME 和 X100_HOME 指到临时目录。`install.sh --dry-run` 先预览链接，正式安装成功，13 个技能入口和 `unslop-text` 都已链接，`~/.100x` 与 `~/.local/bin/100x` 也生成了。

安装后的 doctor 是 21/24，警告主要是还没选评审模型、没找到 Playwright，以及 PATH 提示。也就是说，CLI 和技能安装完成，不代表截图与第二模型评审已经能用。

我又在空目录执行 `100x init` 和 `100x status`。初始化成功，生成 `.100x/`、`project.md`、`decisions.tsv`、`STATE.md`，并初始化 git；状态显示 `Stage 0 Open`、运行尚未完成。

## 怎么开始用

![安装和 Agent 内调用步骤](/root/jackssybinIndex/content-ops/100x-engineer/media/06.png)

需要 Node.js 22+、git 和一个支持 `SKILL.md` 的编程 Agent。正式安装优先照 `docs/install.md` 的固定版本命令做，当前 0.1.9 发布包提供 SHA-256，先核对再安装。发布包还有构建来源证明，但它证明的是由哪个 workflow 和 commit 构建，不等于代码已经过完整安全审计。

从源码体验可以执行：

```bash
git clone https://github.com/DeadInternetStudios/100x-engineer-skill
cd 100x-engineer-skill
./scripts/install.sh --dry-run
./scripts/install.sh
```

安装后在 Agent 新会话里运行 `/100x-setup`，按自己的模型套餐选择构建者和评审者。第一次任务建议选一个确实重要的小功能，例如金额拆分、日期对齐或文件导入，并明确写出不能破坏的规则。不要只说「帮我做个好用的支付」，而要写清「金额必须为正整数、重复支付不能重复加款、退款后状态如何变化」，这些句子后面才可能变成检查。Codex 用 `$100x`，OpenCode 和 Windsurf 用 `@100x`。

运行别人的项目前，先读 `verify/ledger.tsv`。这些检查以你的权限执行，不要盲目运行来源不明的命令；Agent 和评审模型也会把相关代码上下文发送给所选服务商。

## 谁值得试，谁先别急

![官方 REPORT 示例，非本次生成](/root/jackssybinIndex/content-ops/100x-engineer/media/07.jpg)

它适合已经在用 Claude Code、Codex 或 Cursor，需要做多轮功能打磨，又希望留下测试、截图和评审记录的人。如果你只改一行样式，或者期待完全离线、装完就自动得到生产级正确，它并不合适。

这次我没有运行 `/100x` 完整模型流水线，没有调用构建或评审模型，也没有安装 Playwright、生成真实项目的 REPORT.html。Windows/macOS、自动部署和数小时无人值守运行都没有复现。

我最认可的是它对待「通过」的态度：先证明检查能被错误触发，再谈绿色结果；报告里也保留失败、拒绝和未完成。形式化验证在这里不是万能证明，而是一套把关键业务规则写具体、反复挑战的方法。需求写得越清楚，它才越有价值。

点击文末「**阅读原文**」可直达项目，下面也有纯文本地址。

https://github.com/DeadInternetStudios/100x-engineer-skill

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
点击「**阅读原文**」直达项目 GitHub，下面也有纯文本地址：
https://github.com/DeadInternetStudios/100x-engineer-skill

相关阅读：
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [用了三个月 Claude Code，我终于装上了 ADHD 输出模式](https://mp.weixin.qq.com/s/pvpTovUEWocgSWsRlcXHbA)
- [DeepSeek官方出了22份接入指南，覆盖Claude Code到Copilot，配置只要3分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [30MB内存替代Chromium！这个开源Rust无头浏览器太香了](https://mp.weixin.qq.com/s/8CtFLrv-MO_ljIuRA4yJlw)

> 实测声明：Node 22.22.0，隔离 HOME 与临时空项目。全量 npm test 为 1192 项、1145 通过、47 跳过、0 失败；属性强度套件 39 项全过；支付突变实验仅修改临时副本。未运行完整 Agent 模型流水线，未生成真实项目报告；官方示意图和 REPORT 示例来自仓库，已分别标注。
