# handraw-studio 三端推广发布记录

- 项目：https://github.com/jackssybin/handraw-studio（用户自己的仓库）
- 发布日期：2026-12-07
- 文章类型：A 实操任务稿（hands-on-task-playbook 流程第五篇，首个零星/零测试框架/零依赖个人项目）
- 本地克隆：/root/.hermes/cache/scratch/handraw-studio（2.4M）；上游数据 /root/.hermes/cache/scratch/handraw-style（113M），结束可清理

## 一手核验事实
- 0 Star / 0 Fork / 0 open issues；2026-12-05 创建（实测约两天龄）；无 LICENSE 文件；JavaScript；单个 initial commit（1.1.0，private=true 不发 npm）
- 本质：基于 yang0/handraw-style 的本地手绘风视觉创作工作台，372 风格+170 版式+36 配色，个人 IP、多模型生图（Agnes/OpenAI/Gemini/Seedream/通义万相）、文章自动配图、公众号封面、小红书图文、ZIP+Markdown 导出，数据默认只存本机
- 运行时：Node 原生 http/fs/crypto，零 npm 运行依赖（dependencies={} devDependencies={}，无 node_modules）；Node>=18.17（本机 v22.22.0）；强外部依赖 handraw-style 数据仓
- 规模：8 个 JS 文件约 3986 行（server 752 + app.js 1725 + planner 399 + providers 464 + prompt 298 + exporter 168 + catalog 148 + 校验32）；无单元测试框架，质量门=npm run check 7文件语法 + validate:catalog 数据校验；约 13 个 API 路由

## 实操六证据（核心）
1. 环境：OpenCloudOS 9.4 无头 Node22；主仓 2.4M；无数据时 server 与 validate 均 ENOENT 崩溃（styles.json 找不到），克隆上游 handraw-style 113M 并 HANDRAW_ROOT 注入解决
2. 输入：不用私有数据——上游开源风格库 + 自写中文测试短文 + 合法 1x1 PNG data URL 代替真图；环境检测到 AGNES_API_KEY(51位) 但刻意不调计费 generate
3. 过程（真实坑）：①克隆即 ENOENT，外部数据耦合；②POST /api/characters 首次 400，读源码知必须 referenceDataUrl 参考图；③xhs 规划用 article 字段返回空，读 planXhs 知只认 topic/body，换字段正常（3:4 竖版）；④npm run check 7/7 语法过；validate:catalog 372/170/36/578 编译/0缺图/0空提示
4. 输出：服务监听 127.0.0.1:4199 首页200(18970字节)；e2e-local.mjs 跑通 data URL 建 IP→2 张 save-image→export-article→真实 ZIP(magic=PK,834字节,含article.md+images/01-cover.png+02-figure.png)+markdown 相对路径；IP 设定确认注入 prompt
5. 验证：12 个免费路由实测（catalog/status/prompt/plan/analyze/characters/save-image/export/静态资源）；负向测试短文章400/坏dataUrl400/未知API404；画幅契约 2.35:1/3:4/4:3 正确；578 组合零失败与 README 数字逐项一致
6. 边界：在线生图零验证（不烧key，README 也仅 Agnes 作者实测过）；无单测框架；无 LICENSE 且上游有署名要求；强依赖 113M 外部数据否则无法启动；前端 1725 行 UI 无头未实测；两天龄单 commit 0星无 SLA；隐私亮点=默认绑127.0.0.1数据不主动外发

## 三端产出
### 网站（Hugo，已推送上线）
- content/articles/2026/12/07/handraw-studio.md（2877 中文字，6 图，无 H1）
- 线上 https://jackssybin.cn/articles/2026/12/07/handraw-studio/ → 200
- 7 图全 200（cover-zhihu 首次 CDN 404 传播延迟，重试即 200）、sitemap 收录；Hugo 0.171 构建 0 错误（693 页）；sync-site 341 文章/681 搜索条目
- 提交 SHA 548e192（本次本地与远端 0/0 同步，无 rebase 冲突；日期 15:10 已在当前时间之前，未踩未来日期坑）

### 微信公众号（草稿，未群发）
- 标题：零依赖零API费实测本地生图工作台：1像素PNG跑通IP角色到图文ZIP闭环
- Media ID：snS2bupQYF7HgHImnpl8seGy7YSezrKoZ-8u5H-1vuAhHVu3Jq3R2HOjdrQWsl-6
- 封面：IP 双翼 cover-ip.jpg（随机 c2：cream-grad 米黄渐变 + 疲惫，verify rc=0，vision 过）
- digest 100 字 + content_source_url；正文 6 图 2002 中文字；validate 仅剩无内链允许项，六证据 WARN 不出现（输入素材段已写明）

### 知乎（专栏草稿，未公开）
- 标题：如何评价零依赖本地生图工作台handraw-studio？我零API费跑通完整闭环
- 正式草稿（compact HTML，7 图含 1600x900 论点封面）：https://zhuanlan.zhihu.com/p/2113290007729513326
- 临时 markdown 草稿（仅取 CDN，需手动删）：https://zhuanlan.zhihu.com/p/2113289897524175434
- 7 图均传 CDN，compact 无本地路径残留；正文 2341 中文字

## 待用户手动操作
1. 知乎后台删临时草稿 p/2113289897524175434，保留正式 p/2113290007729513326
2. 微信、知乎审阅后自行发布（本次仅草稿）
3. 给上游/自身补 LICENSE 的建议已写入文章；scratch 两个克隆确认后可清理

## 备注
- 视觉风格：首次浅色手绘暖纸风（米白纸底+铅笔墨+马克笔橙绿蓝紫），呼应 handraw，与前四篇深色工程风明显区分
- 方法论亮点：按"是否计费"给 API 分类，确定性内核做深、在线生图明确标未测；无测试框架项目靠自建 e2e 脚本补验证
- 缓存（未提交 git）：content-ops/handraw-studio/ 下 zhihu-cache/、covers/、media/；e2e-local.mjs 在 scratch 克隆目录
