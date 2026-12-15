# openidea 三端发布结果（2026-12-15）

项目：https://github.com/l0ng-ai/openidea ｜ 全新项目（无历史稿，slug: openidea）

## 一手核验事实（GitHub API + 本机实测）
- 14870 star / 1444 fork / 442 open issues；2026-10-21 创建（不到两个月）；Apache-2.0；TypeScript 标注，实为 Rust 核心 + TS 前端的 Tauri 应用
- 规模：Rust 51 crate、1395 个 .rs、约 76 万行、8670 个 #[test]；前端 4246 个 TS/TSX、1881 测试文件、约 40 万行测试；languages 目录 109 个 .toml
- 定位：Rust 重写 IntelliJ 习惯的原生 IDE，60+ 语言，WASM 沙箱插件，Agent 经 ACP 接入 + 独立 worktree + MCP；iroh P2P 远程
- 官方性能对比（freqtrade 770 文件，5 次中位数，可 perf/compare 复现）：窗口 0.9s vs 3.1s、就绪 1.1s vs 13.2s、内存 USS 169MB vs 2011MB、CPU 时间 2.4s vs 47.9s、退出 0.3s vs 5.9s

## 实测证据（1.9GB 无头 Linux，无 GPU）
- 包管理器坑：本机 pnpm 10.33.4 与 mise.toml 要求 11.28.12 不符，frozen 安装报 patchedDependencies 不匹配；corepack 激活 11.28.12 后 26.1s 装完
- vitest 分三批跑 12 个前端测试文件：180 + 8 + 37 = **225 用例全过、0 失败**
- oxlint exit 0，**0 error**，仅 10 个 react-hooks 风格 warning
- Rust：cargo test -p ide-jvm-inspect（最小 crate，CARGO_BUILD_JOBS=1）编译 2m06s 后 **4 测试全过**
- 命令坑：vitest 5 不接受内联 --poolOptions（语法问题非代码问题）
- 数据勘误：e2e 实为 446 个 Playwright spec（一度误写 463，三稿+原理图全部修正并 vision 复检）
- 未复现（已标注）：Tauri GUI、446 e2e、Rust 全量 8670 测试、性能基准（需桌面/更大内存）

## 三端产出
### 网站（Hugo，已上线）
- content/articles/2026/12/15/openidea.md（2751 中文字，7 图，八章节，日期 18:05 避未来时间）
- https://jackssybin.cn/articles/2026/12/15/openidea/ → 200；7 图全 200；sitemap 收录；sync-site（346 文章/686 搜索条目）
- 提交 4165d4e

### 微信公众号（草稿，未群发）
- 标题：openidea 这个 1.5 万星 Rust IDE，内存只占 IntelliJ 的十二分之一（33 字 quantify 钩子，0 告警）
- Media ID：snS2bupQYF7HgHImnpl8sZxB_X5Q4xWFbK0L-HR9PKLDR8k4NRKNAIzkwQ9FFpXO
- IP 双翼封面（随机 c2：cream-grad+疲惫+#3B82F6，verify rc=0，vision 双图过）；lapis；7 图；digest 95 字；content_source_url 已设
- 5 篇真实相关阅读（全在库核对，ohmygame 无公开 mp 链接已替换为真实文章）；GitHub 纯文本；无非 mp 超链接

### 知乎专栏（草稿，未公开）
- 正式草稿 id：2116236852701163664，https://zhuanlan.zhihu.com/p/2116236852701163664/edit
- compact HTML（5126 字符，7 图全 zhimg CDN、零违规/本地路径/table），payload 复核通过
- cookie 探活有效（jackssybin 200）；正文 2074 中文字
- 临时草稿（传图产生，待手动删）：id 2116236688712389693，https://zhuanlan.zhihu.com/p/2116236688712389693

## 待用户手动
1. 知乎后台删临时草稿 2116236688712389693，保留正式 2116236852701163664
2. 微信/知乎审阅后自行公开（本次仅草稿）
