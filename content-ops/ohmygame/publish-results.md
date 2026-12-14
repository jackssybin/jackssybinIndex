# ohmygame 三端发布结果（2026-12-15）

项目：https://github.com/WhiteTowerAI/ohmygame ｜ 全新项目（无历史稿，slug: ohmygame）

## 一手核验事实（GitHub API + 本机实测）
- 6333 star / 732 fork / 22 open issues；2026-08-11 创建；Apache-2.0；TypeScript；Electron+Vite+Bun monorepo
- src 18.6 万行生产代码（739 文件，daemon 303/renderer 288/shared+desktop 146）；test 14.3 万行、385 个测试文件
- bun 1.4.5 安装 882 包（11.87s）；7 个子包；17 预装插件 + 13 预装 Skill；892 依赖
- 定位：AI 驱动「一人游戏工作室」，自带 key 不按次收费，Agent 写码并亲自试玩，发布成浏览器链接（Colyseus 多人，本地 loopback 43139，无需 STUN/TURN）

## 实测证据（1.9GB 无头 Linux，无 GPU）
- 前置坑：直接跑 access.test.ts 挂 6 项，缺 .runtime/preinstalled-plugins/index.json；先 bun run prepare:preinstalled-plugins（生成 17 插件/13 技能）后 11/11 转绿 → 构建前置非代码 bug；插件带 lock.sha256 供应链锁定
- vitest 分批跑 16 个核心测试文件（385 全量受内存限制未一次跑完）：批1 183过/24跳，批2 135过，批3 205过/1跳 = **523 用例全过、0 失败**
- bun run typecheck（tsgo --noEmit）EXIT=0
- 未复现（已标注）：Electron GUI、真实模型出图出视频、云端发布（需图形环境/账号/key）
- 案例图：官方 docs/assets 动画 webp 用 PIL 抽首帧（ffmpeg 静态版不支持动画 webp），含 3 款成品游戏 + 产品截图 + 社区画廊

## 三端产出
### 网站（Hugo，已上线）
- content/articles/2026/12/15/ohmygame.md（2705 中文字，7 图，八章节，日期改 04:40 避未来时间）
- https://jackssybin.cn/articles/2026/12/15/ohmygame/ → 200；8 图全 200；sitemap 收录；sync-site（345 文章/685 搜索条目）
- 提交 627ee6c

### 微信公众号（草稿，未群发）
- 标题：ohmygame 这个 6.3 千星开源工作室，让 Agent 写完游戏还自己试玩（32 字 quantify 钩子，闸门 0 告警）
- Media ID：snS2bupQYF7HgHImnpl8sdlnBohXGLRyOZ1OuQ_D7pL8oyIbGWv5W8Q_lnOl7S27
- IP 双翼封面（随机 c3：paper 冷白+大笑+#F97316，verify rc=0，vision 双图过）；lapis；8 图；digest 86 字；content_source_url 已设
- 5 篇真实相关阅读（全在库核对）；GitHub 纯文本；正文无非 mp 超链接
- 踩坑：首次 publish 因 /root/.config/wenyan-md 目录不存在报缓存写入失败（未建草稿），mkdir 后重试成功，无重复草稿

### 知乎专栏（草稿，未公开）
- 正式草稿 id：2116032703804064930，https://zhuanlan.zhihu.com/p/2116032703804064930/edit
- compact HTML（4239 字符，8 图全 zhimg CDN、零违规/本地路径/table），payload 复核通过
- cookie 探活有效（jackssybin 200）
- 临时草稿（传图产生，待手动删）：id 2116032518533149282，https://zhuanlan.zhihu.com/p/2116032518533149282

## 待用户手动
1. 知乎后台删临时草稿 2116032518533149282，保留正式 2116032703804064930
2. 微信/知乎审阅后自行公开（本次仅草稿）
