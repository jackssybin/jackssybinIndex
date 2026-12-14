# stickman-video-director 进阶篇 三端发布结果（2026-12-14）

> 本篇是同一项目的**增量/进阶复盘**，区别于旧文：
> - 2026-11-19《6972 Star…双引擎 14 画风怎么选》slug: stickman-video-skill
> - 2026-12-02《我没配 AI key 本地渲染火柴人视频…603 测试》slug: stickman-video-director
> 本篇新 slug：stickman-video-director-update，只讲两周增量，不重复旧文安装/首次出片。

## 一手核验事实（GitHub API + 本机实测）
- Star 9545→11636（+2091，约+22%）；Fork 1619→1931；open issues 6→0；2026-08-03 创建；MIT；主语言 Python（实际 ESM JS + Python）
- 规模：scripts 86 个（mjs 51 / py 33），JS 9575 行 + Python 9380 行；references 97 篇；52 个 node 测试文件
- 音频库精确清点 890 个文件（774 SFX/转场 + 31 音乐 + 85 stinger），各带独立授权
- 零 API 三风格引擎：b3_crt_engine.py 347 行 + b7_pure_pixel_kit.py 478 行 + b9_sketch_kit.py 302 行 = 1127 行

## 实测证据（1.9GB 无头 Linux，无 GPU）
- node --test tests/*.test.mjs：646 用例，644 过 / 2 失败，约 516s
- 对照实验：零依赖先跑 38 文件 396 项，23 失败全报 Cannot find package '@napi-rs/canvas'；npm install 后这批 136 项全转绿 → 缺依赖非代码缺陷
- 失败① B6/B8 合成器：python3.14 缺 scipy，pip 装到 3.11 + B8_PYTHON=/usr/bin/python3.11 复跑通过
- 失败② B4 字体逐像素比对：headless sans-serif(DejaVu Sans) 光栅化基线差异，稳定复现、旧文同样失败，环境问题非回归
- docs/tests Python 文档套件：8 语言 README、首次引导、中文 onboarding 全 exit 0
- 案例图：从官方 readme 预览 GIF 用 ffmpeg 抽中间帧（1280 宽），8 张候选，选亮调 b1/cozy-cafe/b9 为主

## 三端产出
### 网站（Hugo，已推送上线）
- content/articles/2026/12/14/stickman-video-director-update.md（2557 中文字，8 图，七章节）
- 线上 https://jackssybin.cn/articles/2026/12/14/stickman-video-director-update/ → 200
- 8 图全 200，sitemap 收录；sync-site 重建（344 文章/684 搜索条目）；旧两篇 slug 保留未破坏
- 提交 c431d0e（含 static 图 + home.json + search-index），CI 部署成功

### 微信公众号（草稿，未群发）
- 标题：stickman 两周涨到 1.16 万星，我重跑 646 个测试看它更新了什么
- Media ID：snS2bupQYF7HgHImnpl8sXGJksbVP8PS76a2VufEyuSORhLwLDgM4ct7CmPB4rXP
- 封面：IP 双翼 cover-ip.jpg（随机 c1：paper 冷白+开心，verify_wings rc=0，vision 主图+cropcheck 双过）
- lapis 主题；正文 8 图（5 浅色原理+3 真实 GIF 抽帧）；digest 79 字；content_source_url 已设 GitHub
- 尾部 jk 引流 + 5 篇真实相关阅读（全部在 wechat-internal-links.json 核对）+ GitHub 纯文本
- validate-payload 0 告警；正文无非 mp 超链接（规避 45166）

### 知乎专栏（草稿，未公开）
- 正式草稿 id：2115820801131812339，编辑 https://zhuanlan.zhihu.com/p/2115820801131812339/edit
- compact HTML（4563 字符，8 图全 zhimg CDN、content_image、零违规间距/本地路径/table），payload 复核 8 图嵌入
- cookie 探活有效（jackssybin HTTP 200）

## 待用户手动
1. 知乎临时草稿（传图产生，需后台删）：https://zhuanlan.zhihu.com/p/2115820573305607925 （id 2115820573305607925），保留正式 2115820801131812339
2. 微信、知乎均草稿态，公开推送/发布需后台确认

## 验证命令
- node validate-payload.mjs wechat-upload-new.md --history → 0 告警
- verify_wings.py rc=0 + vision 双图复检
- 线上文章/8 图逐张 curl 200；知乎 payload 8×zhimg；微信 set-digest 回读
- 内链 5 条全部 grep 命中 wechat-internal-links.json，无编造
