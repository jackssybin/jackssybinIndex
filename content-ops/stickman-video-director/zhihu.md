# 如何评价 9.5k 星的火柴人视频 Agent Skill stickman-video-director？我不配 key 本地渲染验证了它

**先给结论**：评价一个 AI 视频工具，不该只看它的样片和宣传，而要看去掉云端 AI 后、本地那部分能否独立、确定地产出视频。我在没有配置任何 API key 的情况下，把 9.5k 星的 stickman-video-director 的本地渲染器完整跑通，真实渲染出一支带旁白、字幕、音效的 mp4，并用 ffprobe 与逐帧联系表双重验证；随后跑完全部 603 个自动化测试，结果是 602 通过、1 失败，失败用例我也定位到了根因。它的工程化程度在同类 AI 视频项目中属于上游，但也存在明确的能力边界。

![stickman-video-director 知乎论点封面](/images/stickman-video-director/cover-zhihu.png)

## 一、为什么用"剥离 AI"的方式验证

这是一个 2026 年 8 月创建、约四个月增长到 9545 星的新项目，采用 MIT 许可证，主语言 JavaScript（ESM），定位是面向 Claude Code、Codex 等智能体的 Agent Skill，把脚本文案转成无真人出镜（faceless）的火柴人解说视频，内置 B1–B8 共 8 大风格族，主打 YouTube Shorts、TikTok。

![三种做视频路径的定位对比](/images/stickman-video-director/01-positioning.png)

云端文生视频本质是黑盒：提示词的微小变化会导致结果漂移、按秒或按次计费、强依赖网络，且无法在本地做回归测试。这个项目的差异化主张是"本地渲染 + 工程化审查"。因此我把 AI 创意生成环节整个剥离，只压测它确定性的渲染内核：在断网、无 key 的条件下，它能否独立产出可播放、可复现的视频。这是判断一个"AI 视频工具"究竟是软件还是云 API 套壳的关键。

## 二、环境与最小任务（证据①②）

运行环境为普通 Linux 服务器，Node v22.22.0（项目要求 >=20）、npm 10.9.4，系统已装 ffmpeg 与 ffprobe。npm 依赖为 `@napi-rs/canvas` 与 `sharp`，`npm install` 一次成功，共 11 个包、0 漏洞。

最小任务的成功标准是可客观验证的：全程不联网、不用云端 AI，用本地合成音频加一个两镜头分镜，让渲染器产出一支能被 ffprobe 解析、含视频流和音频流，且逐帧画面确实不同的 mp4。对照基线有两个：同一项目二次渲染的缓存行为，以及项目自带 603 个测试的整体通过率。

## 三、doctor 自检与真实安装过程（证据③）

![doctor 七项自检与环境证据](/images/stickman-video-director/02-env-doctor.png)

它提供 `npm run doctor` 自检，返回结构化 JSON：node、ffmpeg、ffprobe、canvas、sharp、普通字体与 B4 专用字体共七项检查全部为 true，同时明确标注 `gemini_key_present: false`，并附注"key 存在不等于配额/账单可用"。这种先体检、再干活的设计，是它区别于散装脚本的第一个信号。

我在自己写端到端脚本时遇到一个真实的坑：首版用 `../scripts/` 相对导入，Node 抛出 `ERR_MODULE_NOT_FOUND`，因为脚本位于 Skill 根目录，正确路径是 `./scripts/`。修正后通过。再成熟的项目，自己编写胶水代码时模块路径解析仍是常见拦路虎，这个第一次失败我如实保留。

## 四、端到端渲染与产物验证（证据④）

![端到端渲染的完整闭环](/images/stickman-video-director/03-e2e-flow.png)

我编写约 70 行 ESM 脚本，直接调用真实的 `autopilot-render.mjs` 的 `render()`，全程无 mock，分四步。

第一步，用 `ffmpeg -f lavfi -i sine=frequency=310:duration=0.85` 合成 0.85 秒正弦音作为旁白占位，素材本地生成、无版权、不依赖网络。第二步，构造 B1 极简手绘网格纸风格的 `project.json`，640×360、12fps、两个镜头：第一个含手绘文字与带关键帧位移的灯泡图层，第二个含火柴人 pose 与文字，并配置字幕、tap 音效与环境音床。第三步，本地渲染，canvas 逐帧绘制、sharp 后处理、ffmpeg 合成，无任何 key 参与。第四步，验证产物。

最终 `output/preview.mp4` 真实落盘，大小 33109 字节、共 11 帧（等于 0.85 秒 × 12fps 向上取整），full_decode 校验为 pass。除视频外，还自动产出九帧联系表、srt/vtt 字幕、检查点、渲染报告与缓存目录。我用视觉分析检查联系表，确认灯泡逐帧水平平移、出界后从左侧循环、第 5 帧发生场景切换并出现火柴人——证明它渲染的是真实逐帧动画，而非静态图封装成 mp4。

## 五、603 个测试与唯一失败用例（证据⑤）

![全量测试结果与唯一失败用例定位](/images/stickman-video-director/04-test-verification.png)

完整执行 `node --test tests/*.test.mjs`，耗时 513 秒，结果为 603 用例、602 通过、1 失败、0 跳过。

唯一失败位于 `tests/b4-typography-review.test.mjs` 第 84 行。该测试的断言期望报错信息匹配正则 `/actual local micro-animation/`，但实现实际抛出的是 `"B4 typography: exported typography frame 0 differs for body-moment"`，文案不一致导致 `assert.rejects` 失败。我通过三步定性：在干净 main 分支连跑两次均稳定复现，排除随机抖动；核对工作区确认我只新增自己的 e2e 脚本、未改任何源码，排除自我引入；阅读实现文件 `b4-typography-review.mjs` 第 232 行，确认报错真实存在、只是测试期望文案未跟上实现。结论是**上游测试断言与实现不同步的维护缺口，而非渲染引擎的功能性 bug**，但它确实使 CI 无法全绿。

缓存对照方面，同一项目连续渲染两次，第二次 `cache_hits=2`、两个镜头均命中，输出文件 sha256 与第一次完全一致。渲染确定性是把视频生产工程化、做回归测试的前提——同样输入必须得到同样输出，测试才有意义，而它满足这一点。

## 六、架构原理：声明式分镜与三层审查

![B1-B8 风格资产与三层审查管线](/images/stickman-video-director/05-architecture.png)

理解了前面的现象，架构就清晰了，核心是"声明式分镜 + 本地确定性渲染 + 多层审查门禁"。

其一，分镜是数据而非操作。在 `project.json` 中声明镜头、图层、关键帧，渲染器负责把关键帧插值为连续画面，并结合 pose atlas 火柴人姿态库生成动作，因此同一分镜文件在任何时间、任何人手中渲染结果都一致，这正是 sha256 稳定的根因。其二，渲染完全本地，`@napi-rs/canvas` 逐帧绘制、sharp 处理图像、ffmpeg 封装画面/旁白/字幕/音效，AI 仅在构思故事这一步可选，真正出片不联网，因而没有按秒计费与结果漂移。其三，三层审查门禁面向专业生产：text review 审文案与时间轴、picture review 审画面资产、visual review 要求独立审查者实际看片并记录带时间戳的观察，配合检查点与缓存，把主观的"我觉得可以"变成可追溯的验收流程。前述 B4 失败测试，本质就是这套机制在守护"微动画不能被悄悄抹平"，机制本身有价值，只是测试文案滞后。

此外，它的 CLI 全部输出结构化 JSON，从 init、captions、validate、preview 到 approve、render 均可被脚本编排，意味着它能嵌入 CI/CD 与批量生产管线，而非只能在对话窗口里使用。

## 七、边界与适用建议（证据⑥）

![实测产出与诚实边界](/images/stickman-video-director/06-evidence-limits.png)

必须明确未覆盖的范围。第一，我未配置 Gemini key，因此 AI 自动生成分镜、云端 TTS 语音这条路径没有验证，本文结论只覆盖本地渲染器。第二，实验用正弦波占位音，真实口播的音色、情绪与对齐质量属于未测项。第三，上游存在 1 个失败测试，说明 B4 字体微动画审查有维护缝隙。第四，它是 Agent Skill 而非开箱即用的 GUI，需要配合 Claude Code/Codex 并理解 project.json 结构才能发挥全部价值。第五，代码虽为 MIT，但 `docs/audio-license-archive/` 下的音频素材有独立 license manifest，商用需单独核对。第六，视频在平台上的涨粉、完播等传播效果无法本地实测，本文不做这类承诺。

**推荐使用或研究**：做无真人出镜解说、追求可批量可复用标准流程的创作者；希望把视频纳入版本管理与 CI、重视确定性和可审查性的团队；想学习 project.json + 关键帧 + ffmpeg 本地渲染管线的开发者。**建议谨慎或等待**：期待"一句话自动出爆款"、不愿接触配置的纯新手；无法接入智能体运行环境的用户；需要真人出镜或影视级画质的场景——火柴人风格本身就是它的能力边界。

项目地址：https://github.com/kaomei/stickman-video-director

本文按"先跑任务、再写文章"的实操规范完成：给出可复现的最小任务、真实落盘的 mp4 产物、ffprobe 与逐帧联系表双重验证，以及明确标注的未测项。相比复述 README，这种方式让"本地渲染""工程化审查"从宣传语变成了可证伪的事实。
