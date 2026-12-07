# game-anything 三端推广发布记录

- 项目：https://github.com/HKUDS/Game-Anything
- 发布日期：2026-12-07
- 文章类型：A 实操任务稿（hands-on-task-playbook 流程第四篇，首个 agent 训练环境/RL 框架）
- 本地克隆：/root/.hermes/cache/scratch/Game-Anything（depth 1，641M 含 .venv/playwright，结束可清理）

## 一手核验事实
- 972 Star / 102 Fork / 0 open issues；2026-12-06 创建（实测时约一天龄）；MIT；JS(ESM) 为主 + Python 双 SDK
- 0 个 GitHub release（经 npm 包 game-anything 0.1.1 与 GameHub 分发）；2 位贡献者 chaohuang-ai/warren618；港大 HKUDS 学术团队
- 本质：把任意知识做成可玩浏览器游戏的 harness，核心卖点=人和 AI agent 共用同一套规则/种子/奖励；16 个上线教育游戏 + ga 门禁 CLI + JS/Python 双客户端 + Q-learning/PPO baseline
- 规模：harness 净 JS 437 .mjs 约 6.7 万行；116 node 测试文件（53 依赖浏览器）+ 11 python 测试文件；34 个 agent skills；CI 3 工作流（test 4-shard/verify-games/deploy-hub）
- 运行时：Node v22.22.0（要求>=20.10）+ Python 3.14.9 uv venv（要求>=3.10）；依赖 playwright 1.65、sharp、gltf-transform

## 实操六证据（核心）
1. 环境：OpenCloudOS 9.4 无头 2核；先清上个项目 7.8G target 腾盘；npm ci 一次成功 0 漏洞；uv venv 装 ga-harness
2. 输入：不用外部数据，全部来自仓库——games/glider 的 ga.json 契约 + 官方 agent-api 客户端 + 固定种子 42（单局）/1,2,3（对照），声明式可复现
3. 过程（四坑，保留首次失败）：①ga doctor 诚实区分 headless PASS/chromium 未装/4 个 LLM host not configured；②跳过浏览器致 ERR_TEST_FAILURE，装 headless shell（OS 非官方支持用 ubuntu24 回退）；③Python 测试 25过1失败——Python 要完整 chromium 不是 headless shell，补装转绿；④agent-api 缺 gymnasium，装 multiagent/verifiers extras；record 测试真实 webm 编码单测 164s
4. 输出：e2e-glider.mjs 用 connectStdio 真实 spawn ga env，describe 返回 5 动作、reset(seed42)、60 步 legal/step、8 物理观测字段，E2E_OK 无 mock
5. 验证：node 纯逻辑 63 文件 393 用例=392过/1平台跳过/0失败；浏览器抽样过；Python 全套 54 测试全绿（harness/py26+agent-api16含PettingZoo+eval12）；arena 对照 informed 3/3 胜(rate1.0) vs random 0/3(rate0，上界0.56)，Python 策略可与 JS 同场
6. 边界：一天龄 0 release 2贡献者；未做 4-shard 全量（只 63 纯逻辑+抽样）；LLM 宿主未配 AI 生成路径未测；只深验 glider 一个环境；playwright 回退构建；学习效果需真人实验无法本地证；仓库 310M 偏大

## 三端产出
### 网站（Hugo，已推送上线）
- content/articles/2026/12/07/game-anything.md（2897 中文字，6 图，无 H1）
- 线上 https://jackssybin.cn/articles/2026/12/07/game-anything/ → 200
- 7 图全 200、sitemap 收录、title 正常；Hugo 0.171 --enableGitInfo 构建 0 错误（692 页）；sync-site 340 文章/680 搜索条目
- 提交 SHA db2ba5f；先 fetch 发现落后1，先提交内容 rebase 再重建索引，无冲突

### 微信公众号（草稿，未群发）
- 标题：港大开源教育游戏框架实测：我让AI agent无头学会开滑翔机，策略3:0完胜随机
- Media ID：snS2bupQYF7HgHImnpl8sXxzy8k55S6dUG35R2QClVq2Zng1IbHUHx7L9DGBey3Q
- 封面：IP 双翼 cover-ip.jpg（随机 c1：paper 冷白 + 大笑，verify rc=0，vision 过）
- digest 94 字（首版 128 超 120，精简）+ content_source_url；正文 6 图 2304 中文字
- validate 首报"输入素材"WARN，补 ga.json/种子输入段后消除，仅剩无内链允许项

### 知乎（专栏草稿，未公开）
- 标题：如何评价港大HKUDS教育游戏框架Game-Anything？我无头让agent学会开滑翔机
- 正式草稿（compact HTML，7 图含 1600x900 论点封面）：https://zhuanlan.zhihu.com/p/2113260843253097323
- 临时 markdown 草稿（仅取 CDN，需手动删）：https://zhuanlan.zhihu.com/p/2113260739548942902
- 7 图均传 CDN，compact 无本地路径残留；正文 2517 中文字

## 待用户手动操作
1. 知乎后台删临时草稿 p/2113260739548942902，保留正式 p/2113260843253097323
2. 微信、知乎审阅后自行发布（本次仅草稿）

## 备注
- 视觉风格：深靛青+游戏青绿+奖励金+智趣紫，教育游戏活力风，与前三篇（Ghost 终端/Stream 铁锈/stickman 暖纸）区分
- 缓存（未提交 git）：content-ops/game-anything/ 下 zhihu-cache/、covers/、media/
- 端到端脚本 e2e-glider.mjs 在 scratch 克隆目录，未进 jackssybinIndex
- 连续第四次遇 Hugo 未来日期坑（13:20>当前13:17），改 12:50 后正常
