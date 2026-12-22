# lemo-animi 三端发布结果（2026-12-21）

项目：https://github.com/lemomo-ai/lemo-animi ｜ 全新项目，无历史稿
slug：lemo-animi ｜ 网站仓库 /root/jackssybinIndex

## 仓库事实
- GitHub API：684 star / 74 fork / 0 open issues；Python；2026-11-16 创建；pushed_at 2026-11-23；最后提交 13f1184（2026-11-23）
- 插件 manifest v0.1.5；README 称首个版本仍在开发
- **许可证 CC BY-NC 4.0，不是 MIT/Apache**：非商用署名；个人自媒体过去12个月收入≤5万元（非人民币主要收入按7000美元）可有条件变现；客户接单/广告/产品等商用需授权；第三方采样/字体/语音各有条款。正文只作摘要并指向 LICENSE，不作法律意见
- 8 风格：clay/papercraft/tin/felt/cardboard/wood/crochet/fabric；官方参考 20s 10–14 图、40s 20–26、60s 30–38、2min 55–68；默认 40s/1080p/24fps
- 首次完整环境约1.7GB（Python ~300MB + 乐器采样~1.4GB），可选抠图模型0.97GB；Claude 需 zsh + Codex 或实验性 image adapter；旁白 edge-tts 会发送文本到微软

## 实测（未调用付费生图模型、未读取真实项目素材）
- 独立 /tmp/lemo-venv Python3.11，安装 pillow/numpy/opencv-headless/scipy/soundfile/soxr；已有 ffmpeg/ffprobe/zsh；未跑完整 setup.sh、未下载采样/抠图模型
- init 4s 被拒（14–120s）；14s 成功：3 shots/168 drawings；lint all passed
- 仅测试副本覆盖 W,H=640,360；render EXIT=0；out/local-smoke.mp4，ffprobe 640x360、24fps、336 frames、14.000s、无音轨
- styles 列出8种；stylecheck 全过；sheet8 prompt 2314 bytes；selfcheck EXIT=0/too dark none，生成帧与切点图
- liveness 警告：2.75s 起6.83s、10.50s起3.42s几乎不动；抽帧见长空镜/停留，证明脚本通过不等于艺术质量
- review.py add 成功：review.html、MP4/WebM、shots 和镜头图；未 wait/提交意见/回复/v2
- **路径现象**：内置占位 plate/cell 未全部登记 MISSING，MP4 写 out/ 且无 -draft；已提醒不能仅凭 out/MP4 判断正式素材齐全，未断言上游 bug
- 未验证：真实生图与角色一致性、8材质效果、完整配乐/旁白、官方1080p/40s、审片回改、macOS/Windows、完整安装器、授权法律解释

## 网站（已上线）
- content/articles/2026/12/21/lemo-animi.md；约2583中文字、6图
- 最终标题：不用视频模型也能做定格动画？lemo-animi让Codex逐格拍摄（27 display，question，0告警；初版无项目关键词已修正）
- URL：https://jackssybin.cn/articles/2026/12/21/lemo-animi/ →200；6张正文图均200
- Hugo0.172.3 全量构建 EXIT=0/0 ERROR；sync-site 352 articles/692 entries；CI run 300ae73 completed success
- 提交 234fca3 初稿；300ae73 标题修正

## 微信（草稿，未群发）
- media_id：snS2bupQYF7HgHImnpl8sageMIavOPhKi6j2C1lwA7I1UoIXQhGIDa5ragSoJkP-
- 主题 phycat；5图；上传稿2025中文字；0告警；5篇真实相关阅读标题URL逐条对库
- IP 双翼随机 c1（paper/大笑/#3B82F6，verify rc=0；压缩后 vision 全图/1:1 均通过）
- digest 94字设置成功；source_url 和 title 回读成功
- digest：lemo-animi零生图实测：14秒占位动画跑通24fps/336帧，8风格检查与审片登记通过；liveness仍警告长空镜。附安装、生图成本、1.7GB环境和CC BY-NC商用边界。

## 知乎（草稿，未公开）
- 正式 id：2118432806103676013
- edit：https://zhuanlan.zhihu.com/p/2118432806103676013/edit
- 标题：如何评价 lemo-animi：生图负责造型，代码负责动画，这条定格短片路线有什么不同
- compact HTML3336 chars、3图zhimg CDN、6 h2、0 pre；payload 3 content_image、0本地路径、0违规/空段
- 独立封面 images/zhihu-cover.jpg 1600x900（官方八风格横幅背景）；column无cover参数，未单独上传封面字段
- 临时传图草稿待删：2118432759655961997，https://zhuanlan.zhihu.com/p/2118432759655961997

## 待用户
1. 删除知乎临时草稿 2118432759655961997，保留正式 2118432806103676013
2. 微信/知乎审阅后自行公开；商用前看 LICENSE/联系作者

## 标题回访优化（2026-12-22）
微信草稿标题按用户反馈改为：**AI做定格动画还要抽视频？lemo-animi改用生图和代码**；draft/update EXIT=0，回读一致，digest/source_url/正文/封面保留。网站与知乎标题不变。
