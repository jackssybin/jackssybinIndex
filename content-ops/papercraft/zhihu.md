# papercraft：当我们谈 AI 生成的「纸艺风格」时，这个 4301 星项目选择了完全相反的路

最近用 AI 文生图做立体绘本、纸艺风格的人不少，但大概率都遇到过同样的问题：塑料感重、光影假、同一个 prompt 每次结果都不一样，既无法复现也无法回归。我最近实测了一个思路完全相反的开源项目——xikhar/papercraft，它不生成任何图片，而是用纯代码在浏览器里把卡片「折」成立体纸模，更关键的是，它试图用自动化测试来约束「折得到底像不像纸」。

这篇文章记录我在一台 1.9GB 内存、无 GPU 的无头服务器上的真实验证过程，包括跑通的部分、踩到的环境坑，以及没能跑起来的部分和原因。

## 一、它到底是什么

papercraft 是一个 Agent Skill（MIT 协议，v0.7.0），准确说是给 AI 编程助手加载的技能包，而不是一个开箱即用的软件。它教 AI 用 three.js 或 Canvas/SVG/CSS，在浏览器里生成手工立体书（pop-up book）风格的游戏、交互场景、网页、动画和视频，支持 16:9、9:16、方形、4K 等画幅，全程不依赖图像生成模型。

整个仓库没有 package.json、零第三方运行时依赖，规模为 7131 行 JavaScript 加 3426 行 Python，配 18 篇 Markdown 文档。代码分两层：

- assets 层：可直接 import 的渲染 kit，负责纸张材质、卡片、铰链、灯光、移轴镜头、行走场等；
- scripts 层：五个 Python 工程化脚本，其中最关键的是 measure.py，一个把主观审美翻译成客观指标的测量器。

## 二、先看真实效果：同一套规则，能折出多少种世界

在讲量化规则之前，先看 papercraft 官方仓库 gallery 里自带的真实渲染成果。它们全部由代码生成、再经 measure.py 闸门校验过风格，而不是 AI 画出来的贴图。

![papercraft 真实渲染：春日花园，斜俯微距视角的纸片花树与园艺分区](/root/jackssybinIndex/content-ops/papercraft/images/cases/case-spring-garden.jpg)

春日花园是明亮暖调：所有花树都是两片卡纸对插的立牌，能看到纸片厚度和哑光纸面，前景远景按景深虚化，模拟微距镜头拍桌面纸模的观感。

![papercraft 真实渲染：秋日农场，橙红瓦顶纸片小屋与分层裁切的针叶树](/root/jackssybinIndex/content-ops/papercraft/images/cases/case-autumn-farm.jpg)

换成秋日农场，配色整体转向暖橙与卡其，小屋是卡纸折叠出的盒型结构、烟囱的烟圈用半透明薄纸模拟，但「纸片立在底纸上、投浅软阴影」的底层规则完全没变。

![papercraft 真实渲染：水乡小镇，赤陶瓦顶与青绿河道的低饱和莫兰迪配色](/root/jackssybinIndex/content-ops/papercraft/images/cases/case-canal-town.jpg)

再到水乡小镇，连水面都做成装饰化的柔白纸纹而不是写实反光。题材从花园、农场换到城镇，视觉语言却高度统一——这正是「风格被规则约束住」的直接证据。

## 三、核心：把「像纸」拆成 8 条可量化规则

![papercraft 与文生图路线对比](/root/jackssybinIndex/content-ops/papercraft/images/01-positioning.png)

普通教程只会给一句「要做得像纸」，这种描述无法测试。papercraft 把它拆成 8 条带具体数值的材质规则，每条都解释了物理依据：

1. 万物皆有厚度的薄片：形体只来自切割、折叠、层叠、插槽，卡纸厚度取主角高度的 1.5–3%；
2. 绝对哑光：只用漫反射，柔和明暗交界（wrap≈0.3），零镜面高光、零反射；
3. 单侧低光加彩色软阴影：主光偏轴 45–65°、抬高 45–55°，阴影带世界本身的颜色而非灰黑；
4. 每张印刷品都是小型拼贴：3–5 种墨水、3 个以上明度层级加一个装饰纹样；
5. 切边：剪影处一条 1.5–2.5px 细深棕线，只在受光边留高光，禁止一圈均匀白边；
6. 俯视微距镜头：24–32° 视场角、俯角 40–55°，约 36–45% 画面清晰的焦带；
7. 题材自己的调色板：纸面比卡片亮 0.16–0.22、饱和度低 0.16–0.25；
8. 密集可读：画面里约 20 种、100–250 个纸片。

![纸艺质感的 8 条材质规则与量化阈值](/root/jackssybinIndex/content-ops/papercraft/images/02-material-rules.png)

重点不在这些数字本身，而在于它们被写进了 measure.py 的 GATES（闸门）里，变成可执行判定。例如 focusHeight 要求在 0.35 以上（源游戏实测帧在 0.67–0.72），调色板在 CIELAB 空间做 k-means 聚类，色差 CIEDE2000 超过 9 就判定为「调色板漂移」，绿色占比超过 15% 会警告「太像电子游戏草皮，调灰一档」。它还区分 storybook（白天）、dusk（黄昏放宽调色板）、night（夜晚关闭调色板闸门）、flat（UI 平面，无镜头）几套场景化闸门。

换句话说，「好不好看」在这里第一次有了类似单元测试的通过/失败判定，而不是靠人眼抽卡。

## 四、无头实测：45 项自动化检查

![无头服务器实测命令与测试结果](/root/jackssybinIndex/content-ops/papercraft/images/03-test-evidence.png)

我把最小可复现任务定义为：不启动浏览器、不调用任何付费 API，跑通所有能离线运行的测试。仓库自带三套测试，我实跑了其中两套。

**JavaScript 单元测试 `node tests/unit.mjs`，17/17 通过。** 分四组：paperkit-2d 的正多边形/圆角矩形/云朵形状与自交检测（4 项）、paper-motion 的弹性弹簧超调收敛与动画路径连续性（7 项，含角度 π 环绕接缝）、paper-sound 的纸张翻动声 FFT 频谱分析与 16-bit PCM WAV 编码（5 项）、paper-music 的毛毡钢琴音色（1 项）。这些都是确定性的数值断言，不是人工听感。

其中动画组的严谨程度值得一提：FlapSpring 测试断言弹簧的上升超调量和回落收敛都落在验收带内；checkContinuity 专门构造跨越角度 π 切口的路径，确认相机在角度环绕处不被误判为瞬间传送，同时又能抓住真正的 pitch 跳变。

**Python 剪纸提取 `python3 tests/cutouts.py`，28/28 通过。** 它在 4 倍超采样下绘制六个已知形状、铺到不同底色，再调用 extract_cutouts.py 抠出贴回青色卡纸，逐像素比对边缘带是否残留原底色，覆盖抠图边缘、透明通道、despill 去色溢、最小面积过滤。

**途中的环境坑值得记录。** 剪纸测试最初全部报 `No module named 'numpy'`，但系统里确实装了 numpy。排查发现测试用 `sys.executable` 以 `python -I -B` 隔离模式启动子进程，-I 会忽略 PYTHONPATH 且只搜索 /usr/lib/python3.11/site-packages，而 numpy、Pillow、playwright 都装在 /usr/local/lib64/python3.11/site-packages。把这几个包软链进隔离模式的搜索路径后，28 项立即全绿。这是环境配置问题，不是项目代码缺陷。

## 五、没跑起来的部分：浏览器套件的边界

![浏览器渲染套件的环境依赖与本机瓶颈](/root/jackssybinIndex/content-ops/papercraft/images/04-browser-boundary.png)

第三套 tests/browser.py 我没能在本机复现，这里如实说明。它用 Playwright 启动 Chrome，验证三种光照氛围渲染、9:16 竖屏出图、视频帧编码（WebCodecs 快路径 vs PNG 慢路径）、胶片灯光随时间变化等共 26 个 check，并依赖 ffmpeg 做响度和色彩测量。

依赖其实能装齐（系统已有 ffmpeg 7.0.2、playwright、chromium），但这台服务器只有 1.9GB 内存且无 GPU。实测 Chrome 进程组一度膨胀到 17 个、可用内存跌破 600MB；强制走 SwiftShader 软件 WebGL 时，单张 2D 截图超过 5 分钟仍无产物；尝试 --single-process 又让 headless-shell 启动即崩溃（TargetClosedError）。我的结论是：这是低配无头环境的硬约束，而非 papercraft 的问题，它设计的运行场景是带 GPU 或 4GB 以上内存的桌面/CI 环境。因此本文只对实际跑过的 45 项背书，浏览器端视觉不做未经验证的承诺。

## 六、真正值得借鉴的工程范式

![从主观审美到 CI 闸门的工程化翻译](/root/jackssybinIndex/content-ops/papercraft/images/05-engineering-insight.png)

抛开纸艺效果，这个项目最稀缺的是一套「把艺术约束工程化」的范式。大多数 AI 生成内容的质量控制还停留在多抽几次卡、挑一张顺眼的，无法回归、无法协作、无法在 CI 里卡住劣化。papercraft 证明了一件事：只要愿意把风格拆成足够底层的物理量——色差、焦平面高度、明度层级、阴影色相、饱和度区间——「好不好看」就能变成流水线里自动判定的红线。

它和传统设计系统的区别也在这里：设计系统约束的是颜色 token、间距、字号这类静态输入，而 papercraft 直接测量最终渲染产物。这意味着即使生成逻辑将来被重写，只要输出画面的物理量仍在闸门内，风格就不会悄悄漂移。对任何想让 AI 长期稳定产出同一种视觉语言的团队，这套「测量产物而非约束代码」的思路，比单纯写 prompt 规范可靠得多。

它的文档同样克制：反复强调「brief（用户需求）永远高于默认值」「数字是经过验证站得住的起点而非装饰」，并明确写出不适用场景——真实折纸教程、可打印纸样、把纸当文档讲的需求都不该用它。

## 七、适用判断

![papercraft 适用与不适用人群判断](/root/jackssybinIndex/content-ops/papercraft/images/06-verdict.png)

**推荐尝试：** 做 AI 生成内容、苦于风格一致性无法保证的开发者；研究如何给主观体验建立客观度量的工程师（measure.py 的 CIELAB 色差与多套 GATES 是高质量范本）；需要可复现、可版本化视觉资产的小团队。

**建议再等等或绕开：** 追求零代码、纯 prompt 出图的用户（它面向会写代码的 AI Agent，不是画图 App）；想做真实手工折纸、可打印纸模的人（作者已明确排除）；只有低配无 GPU 服务器却想跑完整渲染/视频流水线的人。

项目地址：https://github.com/xikhar/papercraft ，MIT 协议，克隆后无需安装依赖，`node tests/unit.mjs` 就能看到第一批绿色结果。

---

*实测声明：本文测试结果来自一台 1.9GB 无头 Linux 服务器的真实运行（单元 17/17、剪纸 28/28），star 数与元数据来自 GitHub API 实时拉取；浏览器渲染与视频套件因硬件约束未复现，已在第四节明确标注，未做任何基于想象的效果承诺。*
