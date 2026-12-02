# stickman-video-director 三端推广发布记录

- 项目：https://github.com/kaomei/stickman-video-director
- 发布日期：2026-12-02
- 文章类型：A 实操任务稿（hands-on-task-playbook 流程第二篇）
- 本地克隆：/root/.hermes/cache/scratch/stickman-video-director（depth 1，结束可清理）

## 一手核验事实
- 9545 Star / 1619 Fork / 6 open issues；2026-08-03 创建（约 4 个月新项目）；MIT；主语言 JavaScript(ESM .mjs)+部分 Python
- 37 个 release，最新 v2026.11.28；5 位贡献者，作者 kaomei 279 commits 主导
- 本质：AI Agent Skill（Claude Code/Codex），脚本转无真人出镜火柴人解说视频，B1–B8 共 8 风格族（README 对外称 20+ 子风格）
- 规模：JS/MJS 99 文件 15367 行 + Python 89 文件 16802 行；50 个 node 测试文件、14 个 python verify 脚本
- 运行时：Node>=20（本机 v22.22.0），依赖 @napi-rs/canvas 0.1.100 + sharp 0.35.5，外部 ffmpeg/ffprobe
- npm install 一次成功 11 包 0 漏洞；doctor 七项（node/ffmpeg/ffprobe/canvas/sharp/fonts/b4_hook_font）全 true，gemini_key_present=false

## 实操六证据（核心）
1. 环境：Linux + Node22 + ffmpeg，offscreen 不需要（纯 node 渲染），未配任何 API key
2. 输入：ffmpeg lavfi 合成 0.85s 正弦音 sine=310；B1 风格 640x360@12fps 两镜头 project.json（手绘文字+灯泡关键帧位移+pose 火柴人+字幕+tap 音效+ambience）
3. 过程：真实踩坑——首版 e2e 脚本用 ../scripts/ 相对导入报 ERR_MODULE_NOT_FOUND，改 ./scripts/ 修复；最终直接调 autopilot-render.mjs 的 render()，无 mock
4. 输出：/tmp/sv-e2e/output/preview.mp4 33109 字节、11 帧（=ceil(0.85*12)）、full_decode=pass；ffprobe 确认 h264 视频流+aac 音频流；附带 contact-sheet.png、srt/vtt、checkpoint、report、cache
5. 验证：全量 node --test 603 用例 = 602 通过/1 失败/0 跳过（513s）。唯一失败 b4-typography-review.test.mjs:84，测试期望 /actual local micro-animation/ 但实现抛 "exported typography frame 0 differs"，干净 main 连跑两次稳定复现，定性为上游测试断言文案滞后（非功能 bug、非我引入）；二次渲染 cache_hits=2 且 sha256 稳定；vision 确认 contact-sheet 9 帧灯泡位移+场景切换+火柴人真实渲染
6. 边界：AI/TTS 云端路径未测（无 key）；合成正弦音非真人旁白；上游 1 失败测试；是 Skill 非开箱 GUI 需配智能体；MIT 但 docs/audio-license-archive 音频有独立 license；平台涨粉无法本地测

## 三端产出
### 网站（Hugo，已推送上线）
- content/articles/2026/12/02/stickman-video-director.md（2624 中文字，6 图，无 H1）
- 线上 https://jackssybin.cn/articles/2026/12/02/stickman-video-director/ → 200
- 7 张图全 200，sitemap 收录，title 正常；CI 部署 success
- 门禁：/tmp/hugo v0.171.0（与 CI hugo-version:latest 同版）--enableGitInfo 构建 EXIT=0，688 页；sync-site 重建索引（336 文章/676 搜索条目）
- 提交 SHA c709fe2

### 微信公众号（草稿，未群发）
- 标题：不配AI key本地渲染火柴人视频：我跑了603个测试，602过1挂
- Media ID：snS2bupQYF7HgHImnpl8sY5JqIOoh8y-msIt-lHtCqFGW6zJEZtA7yBcQcn06IMy
- 封面：IP 双翼 cover-ip.jpg（随机 c2：cream 米黄 + 疲惫，verify rc=0，vision 过）
- digest 92 字（首版 128 字超 120 限制，已精简）+ content_source_url 已设
- 正文 6 图、2060 中文字；新 validate-payload 校验六证据 WARN 不出现（信号齐全），仅"无真内链"允许项 WARN；一次发布成功
- combo-history 已追加

### 知乎（专栏草稿，未公开）
- 标题：如何评价9.5k星火柴人视频Agent Skill？我不配key本地渲染验证了它
- 正式草稿（compact HTML，7 图含 1600x900 论点封面）：https://zhuanlan.zhihu.com/p/2111508721381787631
- 临时 markdown 草稿（仅取 CDN，需手动删）：https://zhuanlan.zhihu.com/p/2111508627093825456
- 7 图均传 CDN，compact 无本地路径残留，H1 已剥离；正文 2124 中文字

## 待用户手动操作
1. 知乎后台删临时草稿 p/2111508627093825456，保留正式 p/2111508721381787631
2. 微信、知乎审阅后自行发布（本次仅草稿）

## 备注
- 视觉风格：暖纸米白网格手账风（呼应 B1 手绘网格纸），与 Ghost 篇深色终端风、handraw 篇纸感暖调区分
- 缓存（未提交 git）：content-ops/stickman-video-director/ 下 zhihu-cache/、covers/、media/
- e2e 脚本在克隆仓库 skills/directing-stickman-videos/e2e-demo.mjs（临时工作区，未进 jackssybinIndex）
