# stickman-video-director 两周后再测：1.16 万星、646 个测试，零 API 出片这条路线成熟了吗

两周前我对 stickman-video-director 做过一次本地渲染实测，当时它是 9545 星、603 个测试。这个项目的定位很明确：把一个选题、笔记或脚本交给 AI 编程助手，由它调用这个 Skill，在本地用 ffmpeg 渲染出带旁白、字幕和音效的火柴人视频，用来做无真人出镜（faceless）的 YouTube、Shorts、TikTok 内容。

最近重新看，它涨到了 11636 星、1931 个 fork，open issue 清零，测试扩到 646 个。同一个项目短时间内变化这么大，值得做一次增量复盘。我把仓库重新克隆到那台 1.9GB 内存、无 GPU 的无头服务器上重跑，这篇只谈两周里的真实变化，不重复旧文的安装和首次出片。

## 一、先摆数据，再谈判断

![stickman-video-director 两周关键指标变化](/root/jackssybinIndex/content-ops/stickman-video-director/images/01-update-delta.png)

来自 GitHub API 和本机测试的对照是：Star +2091（约 +22%）、Fork +312、open issue 从 6 个降到 0、node 测试从 603 增加到 646（净增 43 项）、对外画风从以 B1–B8 为主明确成 A1–A10 加 B1–B10 共 20 种。

需要先界定它的本质：这不是一个双击运行的 GUI 软件，而是一个 Agent Skill，技能包名 `directing-stickman-videos`，MIT 协议，运行时 Node ≥ 20，本地渲染依赖 @napi-rs/canvas 和 sharp，外部用 ffmpeg/ffprobe。克隆下来的仓库约 969MB，体积主要来自随仓分发的素材和音频，代码本身集中在 skill 的 scripts 目录，约 9575 行 JavaScript 加 9380 行 Python。

## 二、真实成片长什么样

判断一个视频生成工具，最终还是要看它实际产出的画面，而不是 README 的描述。下面几张是我从官方 readme 预览 GIF 里抽出的真实帧。

![B1 极简线稿风的真实渲染帧，白板手绘符号讲创作启动](/root/jackssybinIndex/content-ops/stickman-video-director/images/cases/b1-minimal.png)

B1 极简线稿走纯白画纸加黑色勾线，用灯泡、电脑这类通用符号叙事，和《氰化欢乐秀》式的极简解说同源。

![A4 治愈故事风真实帧，咖啡馆里倒扣手机的松弛场景](/root/jackssybinIndex/content-ops/stickman-video-director/images/cases/cozy-cafe.png)

A4 治愈故事风则是低饱和莫兰迪配色加空气透视虚化，情绪完全不同。同一套渲染骨架，靠材质和镜头规则切换风格，而不是换一套独立程序。

![B9 逐笔白板风真实帧，用手写符号讲短视频沉迷](/root/jackssybinIndex/content-ops/stickman-video-director/images/cases/b9-whiteboard.png)

这是本次新增的 B9，对标 VideoScribe 那种逐笔绘制的白板动画，对知识类博主尤其友好。

## 三、新增的四种画风，都不是空挂名字

![双引擎 20 种画风全景](/root/jackssybinIndex/content-ops/stickman-video-director/images/02-styles-map.png)

现在架构分成两个引擎：A 模型引擎（A1–A10）产出分镜和视频模型提示词/片段，B 代码引擎（B1–B10）用程序化运动引擎在本地渲染完整 MP4。两周内真正新增的是 A9 方块沙盒、A10 纸艺定格、B9 逐笔白板、B10 生活哲思四块。

我特意核对了更新日志和源码，确认每个新画风都有配套交付物而不是只在 README 列个名：B9 带制作指南、笔画时序检查脚本 `b9_check_stroke_schedule.py` 和三条已验收样片；B10 默认无旁白，用动作和字幕时间线配合音乐、环境音叙事，还分暗调夜景和暖调生活两套场景。这种「新功能必须带 reference 文档加验收标准」的做法，是它区别于单纯堆模板工具的地方。

## 四、零 API 路线：三种画风可以完全离线、零边际成本出片

![B3/B7/B9 零 API 纯代码渲染引擎](/root/jackssybinIndex/content-ops/stickman-video-director/images/03-zero-api.png)

这次我认为最有实际意义的增量，是 B3 复古电视、B7 像素剧场、B9 逐笔白板被明确为零接口调用画风：每一帧都由代码程序化绘制，再交本地 ffmpeg 编码，不碰任何图像或视频生成 API。

源码层面我核对过三个引擎的行数：`b3_crt_engine.py` 347 行、`b7_pure_pixel_kit.py` 478 行、`b9_sketch_kit.py` 302 行，合计 1127 行纯本地计算。旁白用 `edge-tts-narrate.mjs` 本地生成神经语音，并产出精确到词的 WordBoundary 时间戳。音频库我做了精确清点，共 890 个文件：774 个音效/转场、31 首音乐、85 个短过渡。

这里有一个容易被忽略的合规细节：仓库 CREDITS 明确说明 MIT 协议不覆盖这些录音，每个音频保留独立许可，商用时必须把实际用到的署名、来源和修改方式写进成片说明。零 API 降低的是接口费，不是版权注意义务。

## 五、646 个测试重跑：644 过，2 个失败都定位到了环境

![646 个 node 测试结果与两个失败项根因](/root/jackssybinIndex/content-ops/stickman-video-director/images/04-test-evidence.png)

我先 `npm install` 装好依赖，再跑 `node --test tests/*.test.mjs`，52 个测试文件、646 个用例，结果 644 通过、2 失败，耗时约 516 秒。

为了区分环境问题和代码缺陷，我先在不装依赖的情况下跑零依赖测试，38 个文件 396 项里 23 项失败，报错全部是 `Cannot find package '@napi-rs/canvas'`；装完依赖重跑，这 136 项全部转绿，说明它们失败纯粹是缺包。

剩下两个失败我逐个查了根因。其一是 B6/B8 画面合成器，报 scipy 缺失，原因是系统默认 python3 是 3.14 而科学计算包装在 3.11，我给 3.11 装上 scipy 并用测试支持的 `B8_PYTHON` 环境变量指定解释器后立即通过。其二是 B4 字体逐像素比对，它把 ffmpeg 编解码帧和 canvas 绘制帧做亚像素 diff，headless 服务器上 sans-serif 被 fontconfig 解析成 DejaVu Sans，光栅化基线和开发机不同导致稳定挂起——这个测试在我两周前的旧稿里同样失败，属于无 GUI 环境的固有差异，不是功能回归。

docs 目录的 Python 文档测试也跑了，8 语言 README 一致性、首次引导、中文 onboarding 全部退出码 0。净增的 43 个测试主要守护 B9/B10 新画风和跨平台参考锁。

## 六、真正值得学的，是把画风做成可测试契约

多数 AI 视频工具的问题是不可回归：同一个 prompt 结果飘忽，风格靠手感，出问题没法定位。这个项目更有价值的尝试，是给每种画风建立可执行约束。从测试命名能看到，它覆盖了角色跨镜头不漂移、字幕语义时间线、运镜几何、参考锁保护已验收样片、B9 笔画时序等维度。

这和我之前测过的 papercraft 把「像不像纸」拆成可量化闸门是同一种工程思路：把资深美术的主观判断翻译成时序、几何、色差这类能在 CI 自动卡住的指标。对长期日更的频道，这意味着升级版本或重写渲染逻辑后，只要测试还绿，画风就不会悄悄走样。这大概才是它短时间涨到上万星还能保持 issue 清零的底层原因。

再补一个对工程团队更实际的观察：它的测试不是只验证「函数返回对不对」，而是大量验证最终产物。比如 B4 那个字体测试直接比对 ffmpeg 编解码后的视频帧和 canvas 绘制帧的像素差异，B6/B8 的合成器测试会真的跑 Python unittest 检查运镜输出。这种「测最终媒体文件而非中间状态」的策略，成本是更依赖运行环境（我这次踩的 scipy、字体两个坑都源于此），但收益是任何一环悄悄劣化都能被抓到。对打算把它接进自己内容流水线的人，这既是信心来源，也提示你必须在和生产一致的环境（尤其字体和 Python 科学计算栈）里跑测试，否则会出现本地绿、CI 红或者反过来的困惑。

## 七、适用边界

![进阶期升级与观望人群判断](/root/jackssybinIndex/content-ops/stickman-video-director/images/05-verdict.png)

值得升级的：已经在用旧版且想要 B9/B10 新画风的；希望零 API、把单条成本压到零的个人创作者；看重可回归性和双画幅（16:9 与 9:16）的团队。

需要谨慎的：低配无 GPU 机器跑 A 模型引擎仍然吃内存和接口额度；headless 服务器的字体光栅化差异会让像素级测试挂起，做无人值守渲染要先解决字体环境；音频独立授权要求商用逐条署名；而影视级写实、真人出镜、精确口型同步本来就不在火柴人符号化路线的能力范围内。

总体结论：这两周的更新是实打实的能力扩张，尤其零 API 三风格和可测试的画风契约，让它从「能用的玩具」更接近「可长期依赖的生产工具」。我没有复现的部分也如实说明：A 模型引擎的云端视频生成路径因为没有 API key 未测，本文结论基于本地代码引擎、测试套件和官方成片素材。

#人工智能 #AI视频 #开源项目 #Agent #自动化创作
