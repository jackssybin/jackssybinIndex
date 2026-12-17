# cinecode 三端发布结果（2026-12-17）

项目：https://github.com/sarpstar/cinecode ｜ 全新项目（无历史稿，slug: cinecode）

## 一手核验事实（GitHub API + 本机实测）
- 3506 star / 572 fork / 21 open issues；2026-11-03 创建；MIT；标注 Python，实为 Agent Skill + 工具链
- 37 个 Python/JS 脚本、24 份 references、58 个 styles、starter 模板；Python 仅标准库，three.js 从 CDN 固定版本加载
- 定位：AI 编程 agent 的代码电影制作技能；快速模式（单 film.html，≤3 分钟）/ 电影模式（分镜+three.js 逐镜头）；电影感/广告两用途
- 能力：剧本节拍表、风格静帧确认、草稿独立审看、Web Audio、−14 LUFS、多画幅、MV 卡点、参考视频形式迁移、素材授权日志

## 实测证据（1.9GB 无头 Linux，无 GPU/桌面）
- 环境：Python 3.11.6、Node 22.22.0、ffmpeg 7.0.2、Chromium 1208
- `python3.11 -m unittest discover -s tests`：**Ran 252 tests in 75.750s，OK (skipped=22)，EXIT=0**（不是 252 项全部实际执行）
- 真实渲染仓库自带 8 秒空白 quick 模板：probe=Canvas2D/1080×1920/192 帧/24fps；192 帧 0 跳过，38.8s 输出 8.0s H.264 MP4（2.5MB）
- 音频：8.000s、48kHz、2ch、32-bit float WAV、peak −1.1dBFS；ffmpeg 合成 H.264+AAC MP4 验证成功
- 坑：root 下 Chrome 拒绝启动，capture.mjs 用 `--flags "--no-sandbox"` 解决
- 未复现：Claude Code 从零创作完整剧情片、电影模式 GPU/three.js、Gemini/ElevenLabs 旁白、长片/MV/自有素材剪辑
- 配图区分：motor/tren/gokyuzu 为官方 docs/media 示例；my-render-frame96.jpg 为本机渲染第 96 帧

## 三端产出
### 网站（Hugo，已上线）
- content/articles/2026/12/17/cinecode.md（2866 中文字，8 图，七章+结语）
- 首次部署因 date=14:30 晚于构建时间 14:23 被 Hugo 当未来文章跳过（图片已上线、文章 404）；改为 14:15 后重新推送
- 提交：d8b8289（初稿）+ 9a68214（日期修复）；sync-site：348 文章/688 搜索条目
- 注意：本地 Hugo 0.147.9 因旧模板 `hugo.Data` 兼容错误无法全量构建，但 CI Deploy to Server 成功，属本地版本/既有模板问题，与本文无关

### 微信公众号（草稿，未群发）
- 标题：这个 3.5 千星开源技能让 AI 用代码拍电影，我在无头服务器跑出了 MP4（33 字，0 告警）
- Media ID：snS2bupQYF7HgHImnpl8sXojusJIC5WmrvqPxMekJWKreqI__CWwKXxUMJ5HeCS_
- IP 双翼封面（随机 c3：深焦糖棕渐变+困惑 IP+#07C160，verify rc=0，vision 双图过）；lapis；8 图；digest 93 字；content_source_url 已设置；5 篇真实相关阅读（全在库）
- set-digest 本次成功，上次腾讯 WAF 501 已解除

### 知乎（草稿，未公开）
- 用户自行导出新 Cookie 写入 /root/.hermes/secrets/zhihu_cookie.txt 后，/api/v4/me 验证 jackssybin 200（旧 11-13 cookie 曾 401；扫码反复超时）
- 正式草稿 id：2116950210781917232，https://zhuanlan.zhihu.com/p/2116950210781917232/edit
- compact HTML 4540 字符、8 图全 zhimg CDN、4 个代码块、零违规；payload 复核通过
- 正文 1980 中文字；标题「如何评价开源项目 cinecode：AI 不用文生视频模型，而是写代码把每一帧做成电影」
- 临时草稿（传图产生，待手动删）：2116950055819265931，https://zhuanlan.zhihu.com/p/2116950055819265931

## 待用户
1. 知乎后台删临时草稿 2116950055819265931，保留正式 2116950210781917232
2. 微信/知乎审阅后自行公开（仅草稿）
