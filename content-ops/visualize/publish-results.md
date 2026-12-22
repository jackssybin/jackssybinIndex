# Visualize 三端发布结果（2026-12-22）

项目：https://github.com/Aaryan1524/Visualize ｜ 全新项目，无历史稿
slug：visualize ｜ 网站仓库 /root/jackssybinIndex

## 仓库事实
- GitHub API：2517 star / 286 fork / 35 open issues；MIT；HTML 为主；2026-11-11 创建，pushed_at 2026-12-21
- package.json 与 SKILL.md 均 **4.1.0**；main HEAD 075617c（2026-12-21）标题含 Visualize V5，但未将其当作 semver 5.0
- Node >=24；pnpm 11；A Spatial / C Diagram；simModel + compiler + player + Evidence + challenge
- 普通 spec build=Preview；strict/人工 review/签名是额外流程，签名绑定确切 HTML，不保证绝对正确

## 实测证据
- 隔离 Node v24.24.0（/tmp/node24），corepack pnpm 11.28.12；`pnpm install --frozen-lockfile` EXIT=0；未改全局 Node22
- queue-latency spec：validate valid=true，4 entities/3 relationships/2 steps；plan EXIT=0 ready、49 probes、verified=false；普通 build EXIT=0，943.0KB，Preview only
- 公式 waitMs=1000*arrival/(capacity*(capacity-arrival))；capacity=100，arrival 60/90/95 → 15/90/190ms；60→90=6x，95/60=12.6667x；arrival>=capacity 无有限稳态
- LRU build EXIT=0，1881.7KB；单页 Chromium 实测 capacity 4/access2 初始 PUT C ADD；capacity3/access7：HIT25%、PUT F EVICT D、EVICTED 3(D)；Evidence 有 Oracle Java22 LinkedHashMap 摘录、哈希分布假设及“数组回放8操作，不是LinkedHashMap benchmark”
- `pnpm typecheck` EXIT=0；`examples/lru/model.test.ts` 12/12；`src/spec/*.test.mjs` 43/43
- check-studio LRU 在浏览器前完成 81 model evaluations（含5 reference cases）、64 domain comparisons、5 reference slider replays；随后 browser Connection closed；queue --all-steps 未完成
- root Chrome 需 --no-sandbox，临时 wrapper /tmp/chrome-viz-no-sandbox，未改仓库；1.9GB 内存并行 typecheck/浏览器有压力。最终单页 Puppeteer 1280x900 截图成功，pageerror=[]
- 未验证：一句话自主生成全新课程、Kokoro ~90MB 配音、完整3D/WebGL、MCP、PR review、全量测试、移动端、双人签名；官方 ATP/turbofan 图来自仓库，非本次生成

## 网站（已上线）
- content/articles/2026/12/22/visualize.md；约2528中文字、6图
- 标题：AI做的科普图只会好看？Visualize让你拖动参数并核对来源（27 display，question，0告警）
- URL：https://jackssybin.cn/articles/2026/12/22/visualize/ →200，CI 76605ea completed success
- 六张正文图最终均200：official-atp、01-mechanism、02-queue-evidence、cases/lru-live-result.png、cases/lru-lru-evidence.png、official-turbofan
- Hugo0.172.3 EXIT=0/0 ERROR；sync-site 353 articles/693 entries
- 提交 37291af 初稿；76605ea 补两张官方图（初次复制只到 cases，网站根路径缺图，已修复）
- 教训：图片检查脚本第一次只打印“缺图”但未阻断构建，以后缺图必须直接 exit 1

## 微信（草稿，未群发）
- media_id：snS2bupQYF7HgHImnpl8sdO6FP98UgHjCkcNAAdrMtGpB_WCaThdkBCHJcDaxm-9
- 主题 **lapis**（上篇 phycat；lapis 未连续使用）；5图；上传稿2046中文字；0告警；5篇相关阅读标题URL逐条核对
- IP 随机 c2（cream-grad/疲惫/#F97316，verify rc=0，vision 全图/1:1 通过）
- digest 111字与 source_url 设置成功并回读；digest：
  Visualize实测：队列到达60/90/95对应15/90/190ms，LRU容量3第7步淘汰D；typecheck、12+43项测试通过。讲清模型驱动、Evidence来源、Preview边界与浏览器QA未完成部分。

## 知乎（草稿，未公开）
- 正式 id：2118732162379925193
- edit：https://zhuanlan.zhihu.com/p/2118732162379925193/edit
- 标题：如何评价 Visualize：把 AI 科普图变成可执行模型、交互实验和证据面板
- compact HTML3367 chars、4图zhimg、1 pre、6 h2；payload 4 content_image、0本地路径、0违规/空段
- 独立封面 images/zhihu-cover.jpg 1600x900（官方涡轮背景）；column 无 cover 参数，未单独设置
- 临时传图草稿待删：2118732119597913274，https://zhuanlan.zhihu.com/p/2118732119597913274

## 待用户
1. 删除知乎临时草稿 2118732119597913274，保留正式 2118732162379925193
2. 微信/知乎审阅后自行公开

## 标题回访优化（2026-12-22）
微信草稿标题按用户反馈改为：**AI图只能看，Visualize却能改参数、做测验、查来源**；draft/update EXIT=0，回读一致，digest/source_url/正文/封面保留。网站与知乎标题不变。
