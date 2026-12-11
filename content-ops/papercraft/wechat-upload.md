---
title: "papercraft 别再生成贴图了，用纯代码折出会动的立体绘本"
author: "jk"
digest: "4301 星的 papercraft 不靠 AI 文生图，用 three.js/Canvas 纯代码把卡片折成立体纸模，还把『像不像纸』做成可执行闸门。无头服务器实跑 45 项检查全绿，浏览器套件因无 GPU 未复现，如实标注。"
cover: "/root/jackssybinIndex/content-ops/papercraft/covers/cover-ip.jpg"
source_url: "https://github.com/xikhar/papercraft"
theme: "lapis"
---

你有没有遇到过这种情况：让 AI 生成一张立体绘本、纸艺风格的图，结果满屏塑料感、光影假得一眼出戏，而且每次抽卡结果都不一样，没法复现、更没法回归。这个 4301 星的 GitHub 开源 Agent Skill——papercraft，给出的思路完全相反：它不生成任何图片，而是教 AI 用代码把卡片一张张「折」起来，再用自动化测试去约束「折得到底像不像纸」。

我在一台只有 1.9GB 内存、没有 GPU 的无头服务器上把 papercraft 真实跑了一遍，这篇文章讲清楚三件事：它凭什么能用代码做出纸质感、我实际验证了哪些东西、以及哪些部分我没跑起来、为什么。

![papercraft 与文生图路线对比](/root/jackssybinIndex/content-ops/papercraft/media/01.png)

## 它不是软件，是一份「可执行的审美方法论」

papercraft（MIT 协议，当前 v0.7.0）是一个交给 AI 编程助手加载的技能包，不是双击运行的应用。它让 AI 在浏览器里用 three.js 或 Canvas/SVG/CSS，做出手工立体书风格的游戏、网页、动画甚至视频，任何题材、任何画幅都可以，全程不碰图像生成模型。

整个仓库没有 package.json、零第三方运行时依赖，规模是 7131 行 JavaScript 加 3426 行 Python，配 18 篇文档。代码分两层：assets 里是可直接 import 的渲染 kit（纸张、卡片、铰链、灯光、移轴镜头），scripts 里是五个 Python 工程脚本，核心是一个叫 measure.py 的测量器。

## 先看真实效果：同一套规则，能折出多少种世界

在讲原理之前，先放几张 papercraft 仓库自带的真实渲染成果。它们全部由代码生成、再用后面要讲的 measure.py 闸门校验过风格，而不是 AI 画出来的贴图。

![papercraft 真实渲染：春日花园，斜俯微距视角的纸片花树与园艺分区](/root/jackssybinIndex/content-ops/papercraft/media/02.jpg)

上面这张春日花园是明亮的暖调：所有花树都是两片卡纸对插的立牌，能看到纸片厚度和哑光纸面，前景远景按景深虚化，模拟微距镜头拍桌面纸模的观感。

![papercraft 真实渲染：秋日农场，橙红瓦顶纸片小屋与分层裁切的针叶树](/root/jackssybinIndex/content-ops/papercraft/media/03.jpg)

换成秋日农场，配色整体转向暖橙与卡其，小屋是卡纸折叠出的盒型结构、烟囱的烟圈用半透明薄纸模拟，但「纸片立在底纸上、投浅软阴影」的底层规则完全没变。

![papercraft 真实渲染：水乡小镇，赤陶瓦顶与青绿河道的低饱和莫兰迪配色](/root/jackssybinIndex/content-ops/papercraft/media/04.jpg)

再到水乡小镇，连水面都做成装饰化的柔白纸纹而不是写实反光。题材从花园、农场换到城镇，视觉语言却高度统一——这正是「风格被规则约束住」的直接证据。

## 把「像不像纸」拆成 8 条带数字的规则

![纸艺质感的 8 条材质规则与量化阈值](/root/jackssybinIndex/content-ops/papercraft/media/05.png)

普通教程只会说「要做得像纸」，这句话没法测试。papercraft 把它拆成 8 条带具体数值的规则，每条都解释了为什么：

- 万物皆有厚度的薄片：卡纸厚度取主角高度的 1.5–3%，零厚度像贴纸，太厚像泡沫板；
- 绝对哑光：只用漫反射、柔和明暗交界（wrap≈0.3），零高光零反射；
- 单侧低光加彩色软阴影：主光偏轴 45–65°，阴影带世界本身的颜色，绝不用灰黑；
- 微距移轴镜头：只有一条清晰焦带（约 36–45% 画面锐利），上下按景深虚化；
- 此外还有分层拼贴、切边、题材专属调色板、密集可读四条。

真正的巧思是：这些数字不是装饰，而是 measure.py 里可执行的闸门。比如 focusHeight 要求在 0.35 以上，调色板用 CIELAB 色彩空间做聚类、色差 CIEDE2000 超过 9 就判定「调色板漂移」，绿色占比超 15% 会警告「太像电子游戏草皮，调灰一档」。审美第一次有了类似单测的通过/失败判定。

为什么要这么较真？因为纸艺感是一种很脆弱的整体错觉。一条均匀的白色描边就会让纸片瞬间变成「贴纸」，一点镜面高光就会露出塑料味，阴影用了纯灰黑而不是环境色，整个手工质感立刻塌掉。把这些经验沉淀成阈值之后，AI 每次生成完画面都能自己跑一遍测量：哪张卡片厚度超了、哪个色块偏了、焦平面是不是太高，全部有客观读数，而不是凭感觉说「这张好像不太对」。

## 无头实测：45 项检查是怎么跑过的

![无头服务器实测命令与测试结果](/root/jackssybinIndex/content-ops/papercraft/media/06.png)

我把最小可复现任务定为：不启动浏览器、不调付费 API，跑通所有能离线运行的测试。先说清楚输入素材：一个 5.8MB 的 Git 仓库、MIT 协议、默认分支 main，零 package.json、零第三方运行时依赖，克隆下来即可运行，不需要任何 API key 或账号。

第一套是 JavaScript 单元测试 `node tests/unit.mjs`，**17 项全部通过**，分四组覆盖 2D 形状与自交检测、弹性弹簧超调与动画路径连续性（包括角度 π 环绕接缝）、纸张翻动声的 FFT 频谱分析与 WAV 编码、毛毡钢琴音色。连「翻页够不够顺滑」都被翻译成了可断言的数学性质。

第二套是 Python 剪纸提取 `python3 tests/cutouts.py`，**28 项全部通过**。它在 4 倍超采样下画六个已知形状、铺不同底色再抠出，逐像素比对边缘有没有残留底色，验证抠图边缘、透明通道、despill 去色溢。

途中踩到一个真实的环境坑：剪纸测试一开始全报 `No module named 'numpy'`，可系统明明装了。排查发现测试用 `python -I -B` 隔离模式启动子进程，会忽略 PYTHONPATH 且只搜 /usr/lib/python3.11/site-packages，而 numpy、Pillow、playwright 都装在 /usr/local/lib64 下。把这几个包软链进隔离搜索路径后，28 项立刻全绿。这是环境配置问题，不是项目代码缺陷。

## 没跑起来的部分，我如实交代

![浏览器渲染套件的环境依赖与本机瓶颈](/root/jackssybinIndex/content-ops/papercraft/media/07.png)

第三套 browser.py 我没能在本机复现。它用 Playwright 启动 Chrome，验证三种光照氛围、9:16 出图、视频帧编码等 26 个检查，还依赖 ffmpeg 做响度和色彩测量。

依赖其实装得齐（系统有 ffmpeg 7.0.2、playwright、chromium），但这台机器只有 1.9GB 内存且无 GPU。实测 Chrome 进程组一度膨胀到 17 个、可用内存跌破 600MB；强制 SwiftShader 软件渲染时单张 2D 截图超过 5 分钟仍无产物，--single-process 又会让 headless-shell 直接崩溃。结论很明确：这是低配无头环境的硬约束，不是 papercraft 的问题，它设计的运行场景是带 GPU 或 4GB 以上内存的桌面/CI。所以我只对实际跑过的 45 项背书，浏览器视觉效果不做未经验证的承诺。

## 最值得学的，是这套工程化范式

![从主观审美到 CI 闸门的工程化翻译](/root/jackssybinIndex/content-ops/papercraft/media/08.png)

抛开纸艺效果，这个项目真正稀缺的是把艺术约束工程化的思路。多数 AI 生成内容的质量控制还停留在「多抽几次卡、挑张顺眼的」，无法回归、无法协作、无法在 CI 里卡住劣化。papercraft 证明：只要愿意把风格拆成足够底层的物理量——色差、焦平面高度、明度层级、阴影色相——「好不好看」就能变成流水线里自动判定的红线。即使将来生成逻辑被重写，只要输出画面的物理量仍在闸门内，风格就不会悄悄漂移。

打个比方，这其实是把「资深美术的评审意见」翻译成了「自动化测试用例」。资深美术看一眼能说出「这张阴影发灰、那块绿色太艳」，但这种判断没法传给机器、也没法批量复跑；papercraft 做的，就是把「发灰」对应到阴影色相的可测区间，把「太艳」对应到饱和度和绿色占比的阈值。一旦建立了这层映射，团队里任何人、任何一次提交，风格是否达标都能用同一把尺子衡量，这才是它对 AI 内容生产最有迁移价值的部分。

## 谁该用，谁该再等等

![papercraft 适用与不适用人群判断](/root/jackssybinIndex/content-ops/papercraft/media/09.png)

推荐尝试：做 AI 生成内容、苦于风格不一致的开发者；研究如何给主观体验建客观度量的工程师；需要可复现、可版本化视觉资产的小团队。

建议再等等或绕开：追求零代码纯 prompt 出图的用户；想做真实折纸、可打印纸模的人（作者已明确排除）；只有低配无 GPU 服务器却想跑完整渲染流水线的人。

项目的 GitHub 原文地址我同时放在文末和「阅读原文」里，MIT 协议，克隆后无需安装依赖，`node tests/unit.mjs` 就能看到第一批绿色结果。

GitHub 项目地址（纯文本，可复制到浏览器打开）：
https://github.com/xikhar/papercraft

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
项目地址我放在了「**阅读原文**」，文末也贴了纯文本链接可复制：
https://github.com/xikhar/papercraft

相关阅读：
- [受够了 AI 画的「圆角方块垃圾图」？这个 3.1 万 star 的 Skill 让它出图第一次像设计师做的](https://mp.weixin.qq.com/s/zrdPmMWlXDrhVmPbWByLXQ)
- [30MB 内存替代 Chromium！这个开源 Rust 无头浏览器太香了](https://mp.weixin.qq.com/s/8CtFLrv-MO_ljIuRA4yJlw)
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [DeepSeek 官方出了 22 份接入指南，覆盖 Claude Code 到 Copilot，配置只要 3 分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)

> 实测声明：本文测试结果来自一台 1.9GB 无头 Linux 服务器的真实运行（单元 17/17、剪纸 28/28），star 数与元数据来自 GitHub API；案例渲染图取自 papercraft 官方仓库 gallery，浏览器渲染与视频套件因硬件约束未复现，已在正文明确标注。
