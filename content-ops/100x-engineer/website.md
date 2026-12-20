---
title: "AI说做完的按钮没反应？100x把测试、审查和证据报告串成了一条流水线"
date: 2026-12-20T15:26:00+08:00
slug: 100x-engineer-skill
description: "实测 8132 星的 100x-engineer-skill v0.1.9：它不是一键证明整个 App 正确的形式化验证器，而是编程 Agent 的 brief、构建、风险验证、第二模型评审、截图与 REPORT 证据流水线。隔离 HOME 安装、空项目 init/status、100x validate 均成功；npm test 1192 项中 1145 通过、47 跳过、0 失败；property-checker 原版通过，删除 pay 整数守卫后准确报出 pay(1.5) 被接受，强度套件 39 项通过，含旧版 77/95、新版 95/95 的突变断言。详解六种性质、输入值与 BOUNDED 边界、固定 SHA-256 安装、/100x-setup 与 /100x-mockup 使用。未运行完整模型流水线，未生成真实项目报告，未复现浏览器评审与 Windows/macOS。"
keywords: ["100x Engineer", "Claude Code", "Codex", "AI 编程", "形式化验证", "属性测试", "突变测试", "Agent Skill"]
categories: ["开源实测"]
tags: ["AI 编程", "开源", "形式化验证", "Claude Code", "测试"]
cover: "/images/100x-engineer/official-workflow.png"
---

编程 Agent 最容易消耗你耐心的时刻，不是它明确说不会，而是它告诉你「已完成」，你点开新按钮，页面毫无反应。

100x Engineer Skill 想补上的就是最后这 10%。它不是一个新的聊天模型，也不是独立的 IDE，而是一组装进 Claude Code、Codex、Cursor 等编程 Agent 的技能，加一个负责截图、计时、验证、评审和报告的 Node CLI。GitHub 上约 8132 星、556 fork，MIT 协议，当前仓库版本为 0.1.9。

它的描述里有「formally verified」和「production-ready」这样很容易让人兴奋的词。所以我没有只看演示，而是跑了它的属性检查器、突变实验、完整测试、隔离安装和空项目初始化。结论先说：工具链和「让检查先失败再相信它」的思路值得试，但它不能证明整个 App 没有 bug，95/95 的突变结果也不等于以后所有缺陷都能抓住。

## 一、它把「做完」改成一条有证据的流水线

![100x 官方工作流：Plan 决定测试什么，Build 先尝试高风险部分，Review 询问第二模型，Report 展示证据](/images/100x-engineer/official-workflow.png)

*上图来自仓库 `docs/img/readme/workflow.lg.still.svg`，是官方流程示意图。*

普通 Agent 写代码时，测试往往是最后顺手补的一步。100x 把一次运行拆成四个主要阶段：先写可测试的 brief，明确什么叫完成、哪个规则绝不能坏；再构建并优先尝试高风险部分；随后让第二个模型评审，发现项需要修复、拒绝或延期并说明理由；最后由保存下来的命令、截图、检查结果和评审记录生成报告。

![100x 的计划、构建、复核与报告流程](/images/100x-engineer/01-workflow-cn.png)

运行产物主要在 `.100x/`，包括 `REPORT.html`、截图、评审材料、项目说明和 `decisions.tsv`。需要长期守住的检查放在 `verify/`，其中 `verify/ledger.tsv` 记录规则与代码的对应关系。按官方设计，代码变化后相关条目会过期，需要重新验证，而不是永远挂着一个绿色的「已测试」。

这里的成本必须提前知道。一次普通完整运行可能持续数小时，多轮打磨和评审会持续消耗模型额度。只想用大约 15 分钟看看原型，可以调用 `/100x-mockup`，但它会跳过独立评审，并在报告里明确标记为 `UNREVIEWED`。它适合复杂功能，不适合给每一行小改动都套上完整流程。

## 二、形式化验证的对象，是一个小模型

很多人看到「形式化验证」会以为它会证明整个应用。官方文档反而把边界讲得比较清楚：你无法随意对一个完整程序做整体数学证明，只能把足够明确的小块性质抽出来检查。

![六种可检查性质：状态、迁移、前置条件、后置条件、不变量与活性](/images/100x-engineer/02-six-properties-v2.png)

`property-checker.mjs` 是一个无第三方依赖的显式状态检查器。你提供初始状态、动作、前置条件、后置条件、不变量和活性规则，它在探索状态的同时调用项目自己的真实函数。官方支付示例里，订单有 `open`、`paid`、`refunded` 等状态，`pay`、`ship`、`deliver`、`cancel`、`refund` 等动作都要接受守卫和状态变化检查。

六类规则分别回答：

- **state**：状态由哪些 JSON 数据组成，字段含义是什么。
- **transitions**：有哪些动作，每一步尝试哪些参数。
- **preconditions**：什么状态和输入允许执行，拒绝时应该抛错还是保持不变。
- **postconditions**：执行后哪些字段必须满足什么关系。
- **invariants**：任何可达状态都不能违反什么，例如金额守恒、不能出现负份额。
- **liveness**：在指定公平假设和持续请求下，好事最终是否会发生，例如有效订单最终能结算。

「钱要算对」不是可执行的性质；「每人份额之和等于账单加小费，精确到分，且没有人得到负数」才是。

检查器还会检查模型本身的盲区。`values:<step>` 要求数字参数尝试零、负数、小数和越界值；`pinned:<step>` 会追问某个被修改的字段是否其实没有任何后置条件约束，不过它对字段采用抽样，文档明确写着不是完整证明。搜索达到状态、深度或离模型状态上限时会标记 `BOUNDED`，此时不能据此判定活性成立。

## 三、实测：删掉整数检查后，它抓到了 pay(1.5)

![本机实测证据：原版通过，突变版报 pay(1.5)，强度套件与全量测试结果](/images/100x-engineer/03-evidence.png)

我先运行仓库自带的支付示例：

```bash
node skills/100x/assets/property-checker.mjs
```

原版退出码为 0，`guard:pay`、`post:pay`、`values:pay`、`deadlock`、`coverage` 和活性检查均通过。`values:pay` 实际尝试了 `-1、0、0.5、1、1.5、2、3、4`。

接着复制检查器到临时目录，只删除 `pay` 实现中的整数判断：

```diff
- if (!Number.isInteger(amount) || amount < 1)
+ if (amount < 1)
    throw new Error('the amount must be a positive whole number');
```

模型里的前置条件保持不变，然后运行修改后的副本。退出码变成 **1**，关键输出是：

```text
FAIL guard:pay. the model forbids pay(1.5)
but the implementation accepted it ...
"paid":1.5 ...
Steps: pay(1.5).
```

这正是 Issue 26 暴露过的问题：旧示例没有尝试小数，删掉整数检查后仍然可能全绿；当前版本把 `0.5`、`1.5` 等值纳入检查，因此能给出最短失败路径。

![官方支付示例：缺少整数检查时订单接受 pay(1.5)，恢复后拒绝；FAIL 指守卫测试失败，不是支付失败](/images/100x-engineer/official-payment.png)

为了验证检查器自身的强度，我又运行：

```bash
node --test test/property-checker-strength.test.mjs
```

结果 **39 项全部通过**。其中一项复现了同一组 **95 个植入缺陷**：0.1.4 的冻结检查器捕获 77 个、存活 18 个；当前版本捕获 95 个、存活 0 个。

这个数字要小心解读。官方文档自己提醒，新版作者事先知道那 18 个漏网缺陷，因此 95/95 只说明这些已知缺口被补上，不代表没人尝试过的 bug 也能抓住。更有价值的是方法：对自己的项目运行 `100x verify mutate`，逐个植入单行修改，然后读每一个仍然存活的突变。

## 四、完整测试、CLI 与隔离安装

在 Node 22.22.0 下执行 `npm ci && npm test`，全量结果为：

```text
tests 1192
pass  1145
skipped 47
fail  0
duration 约 1011.8 秒
EXIT=0
```

另外，`node bin/100x.mjs validate` 返回 `validate ok`。这些测试覆盖 CLI、配置、安装、报告、评审、浏览器和属性检查等模块；跳过项与环境或可选依赖有关，不能把 1192 项说成全部实际执行。

安装演练使用独立的 `HOME=/tmp/100x-home` 和 `X100_HOME`，没有写入你真实的 `~/.agents`。`./scripts/install.sh --dry-run` 先列出将创建的链接，实际安装也成功：13 个技能入口及 `unslop-text` 被链接到隔离的技能目录，同时生成 `~/.100x` 和 `~/.local/bin/100x`。

安装后的 doctor 为 **21/24 项通过**，警告包括 judge 尚未选择、Playwright 未找到，以及 PATH 提示。这不是「安装失败」，但说明截图和第二模型评审等功能还需要额外配置。

随后在空目录运行：

```bash
100x init
100x status
```

`init` 退出码 0，创建 `.100x/`、`.100x/project.md`、`decisions.tsv`、`STATE.md`，并初始化 git；`status` 显示 `Stage 0 Open`、`Run NOT FINISHED`。空目录没有技术栈，因此 stack 要等第一版代码出现后再识别。

## 五、安装与第一次使用

![安装、初始化和 Agent 内调用方式](/images/100x-engineer/04-install.png)

环境要求是 Node.js 22+、git，以及一个会读取 `SKILL.md` 的编程 Agent。正式使用建议按 `docs/install.md` 的固定版本发布命令安装，当前文档列出的 0.1.9 包带有 SHA-256 校验；下载后先核对哈希，再执行 npm 安装和 `100x install`。发布包还有 GitHub build provenance attestation，可进一步验证它由哪个 workflow、哪个 commit 构建，但来源证明不等于代码安全审计。

如果从克隆源码安装，步骤是：

```bash
git clone https://github.com/DeadInternetStudios/100x-engineer-skill
cd 100x-engineer-skill
./scripts/install.sh --dry-run
./scripts/install.sh
```

安装器会在 home 下创建文件和符号链接。它声明不会覆盖遇到的真实目录或文件，已有链接也只有加 `--force` 才替换。即便如此，在别人的仓库里运行检查前，仍应先读 `verify/ledger.tsv`，因为这些命令会以你的权限执行。

安装后在 Agent 新会话中先运行：

```text
/100x-setup
```

选择你的模型套餐，由它安排构建者和评审者。小额度套餐应如实选择，启用 lite 预设可以减少打磨和评审轮次，同时保留属性检查。然后给出具体任务，例如：

```text
/100x 给我的股票研究应用增加任意股票与标普 500 的对比，
必须处理拆股、新上市股票起始日期不同和百分比归一化。
```

如果只是想先看它如何工作，用 `/100x-mockup`，不要把未复核原型当成可上线结果。Codex 使用 `$100x-setup`、`$100x`，OpenCode 和 Windsurf 使用 `@` 形式，其他客户端以 `docs/harnesses.md` 为准。

## 六、适合谁，哪些期待需要放下

![官方 REPORT 示例：三个示例项目的状态、核心体验、运行命令与报告入口；非本次生成](/images/100x-engineer/official-report-gallery.jpg)

*官方报告廊使用示例项目，不是我这次运行生成的报告。*

它适合已经在用编程 Agent、做的是值得多轮验证的功能，并且愿意为模型评审和浏览器检查付出时间与额度的人。对需要保留决策、评审异议、截图和验证记录的团队，这套结构比聊天记录里的一句「测试通过」更容易复查。

它不适合三种情况：只改一行文案或样式；希望完全离线、不向模型供应商发送代码上下文；期待装完就自动保证生产级正确。它也不会替你写对需求。若「支付金额必须是整数」「拆股不能显示成暴跌」「新股票要和指数对齐共同起始日」没有进入 brief、模型或整结果测试，检查器不会凭空知道这些业务意图。

本次没有复现的部分也明确列出：没有运行 `/100x` 完整模型流水线，没有调用构建或评审模型，没有安装 Playwright/Chromium，没有生成真实项目的 `REPORT.html`，也没有验证数小时运行、自动部署、Windows/macOS 安装和第二模型评审。全量测试和支付示例能证明工具链与检查器在本机可运行，不能替代一次真实功能交付。

## 结语

100x 最值得借鉴的，不是「100 倍工程师」这个营销名字，而是它对 Agent 的三个约束：完成必须有证据，检查要先能被植入的错误打脸，报告要保留未完成和被拒绝的部分。

形式化验证在这里更像一个范围明确的状态模型加一组可执行性质，不是整站正确性的魔法证明。你越是能把业务规则写成具体、可失败的句子，它越有用；如果需求本身含糊，它只会更认真地检查一个可能不完整的模型。

项目地址：https://github.com/DeadInternetStudios/100x-engineer-skill
