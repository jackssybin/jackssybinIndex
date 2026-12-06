# stream-tube-desktop 三端推广发布记录

- 项目：https://github.com/Avaneesh-Inamdar/Stream-Tube-Desktop
- 发布日期：2026-12-06
- 文章类型：A 实操任务稿（hands-on-task-playbook 流程第三篇，首个 Rust 原生 GUI 项目）
- 本地克隆：/root/.hermes/cache/scratch/Stream-Tube-Desktop（depth 1，含 6G+ target，结束可清理）

## 一手核验事实
- 2308 Star / 242 Fork / 111 open issues；2026-11-22 创建（仅约两周）；MIT；Rust(edition 2024)+Android 端 Kotlin
- 25 个 release（含 Android v1.2.0）；28 位贡献者，作者 Avaneesh-Inamdar 246 commits 主导
- 本质：原生 YouTube 桌面客户端（Win/Linux/Android），GPUI GPU 画 UI、libmpv 放视频、本地 SQLite，内置 SponsorBlock/DeArrow/RYD，无浏览器无广告无追踪
- 规模：Rust 67 文件 44312 行（不含 vendor）+ Kotlin 89 文件 18208 行；167 个 #[test]（实际 200 测试项）；vendor 是打补丁的 4 个 GPUI fork + xim-ctext（修 RTL/触摸/输入法，PATCHES.md 带 issue 说明）
- 运行时：实测 rustc/cargo 1.100.1；依赖 gpui-kit 0.10、rusqlite(bundled)、rquickjs、ureq；Linux 需 fontconfig/wayland/xkbcommon/vulkan/openssl/zstd devel

## 实操六证据（核心）
1. 环境：OpenCloudOS 9.4（RPM 系非 Ubuntu），2 核 1.9G 内存 50G 盘；初始无 Rust，rustup minimal 装 stable；CARGO_BUILD_JOBS=1 CARGO_INCREMENTAL=0
2. 输入（最小任务）：无头环境不跑 GUI，定为编译链接通过+全量单测+file/ldd/strings 二进制三层验证
3. 过程（四个真实坑，保留首次失败）：①fontconfig-sys 崩——运行库在但缺 .pc，dnf 装 fontconfig-devel 等 6 个 devel（zstd 包名 libzstd）；②磁盘写满 No space left（GPUI debug 6G+，盘 100%），清 /tmp/go-build/uv/incremental 腾 5G；③代码全编译过但链接失败 -lxkbcommon-x11，补 libxkbcommon-x11-devel；④1 个 flaky 测试（见 5）
4. 输出：target/debug/streamtube 真实 ELF 64-bit PIE x86-64（1.1G 含调试符号未 strip）；ldd 零 not found；strings 抠出 SponsorBlock、returnyoutubedislikeapi.com 端点、DeArrow branding、完整设置项
5. 验证：cargo test 首跑 168 过/1 失败/31 忽略；失败项 proxy::range_prefetch_tests（proxy.rs:1086）是真实 TCP 线程并发时序断言，单跑 3 次全过、全量重跑 169 过 0 失败，定性 flaky（2核高负载时序敏感）非功能 bug；核心模块 aspect/proxy/links/store 45 测试全过；冷编译 4m19s
6. 边界：无头测不了 GPUI GUI/真实播放；libmpv 运行时加载本机未装无真实解码；YouTube 登录/反爬/流解析依赖网络账号未测；flaky 测试；项目仅两周 111 issue；Android Kotlin 未编译；debug 1.1G ≠ 发布体积

## 三端产出
### 网站（Hugo，已推送上线）
- content/articles/2026/12/06/stream-tube-desktop.md（2726 中文字，6 图，无 H1）
- 线上 https://jackssybin.cn/articles/2026/12/06/stream-tube-desktop/ → 200
- 7 图全 200、sitemap 收录、title 正常；Hugo 0.171 --enableGitInfo 构建 EXIT=0（690 页）；sync-site 339 文章/679 搜索条目
- 提交 SHA ce976c7；过程遇远端 5 个新提交导致 rebase 冲突（home.json 自动产物），用 stash+重新 sync 解决

### 微信公众号（草稿，未群发）
- 标题：无头服务器实测两周2.3k星Rust客户端：169个测试0失败，编译踩了4个坑
- Media ID：snS2bupQYF7HgHImnpl8sZdvlcNF6curAJxGtzSxPareEn7v6wiCAqhVkMvrf6a5
- 封面：IP 双翼 cover-ip.jpg（随机 c1：cream-grad 米黄渐变 + 疲惫，verify rc=0，vision 过）
- digest 104 字 + content_source_url 已设；正文 6 图、2008 中文字；validate 六证据 WARN 不出现，仅无内链允许项

### 知乎（专栏草稿，未公开）
- 标题：如何评价两周2.3k星Rust原生YouTube客户端Stream Tube？我无头编译验证了它
- 正式草稿（compact HTML，7 图含 1600x900 论点封面）：https://zhuanlan.zhihu.com/p/2112920781743190449
- 临时 markdown 草稿（仅取 CDN，需手动删）：https://zhuanlan.zhihu.com/p/2112920636494460695
- 7 图均传 CDN，compact 无本地路径残留；正文 2119 中文字

## 待用户手动操作
1. 知乎后台删临时草稿 p/2112920636494460695，保留正式 p/2112920781743190449
2. 微信、知乎审阅后自行发布（本次仅草稿）

## 备注
- 视觉风格：Rust 铁锈红 + 终端绿 + 碳黑深色工程风，与前两篇（Ghost 深色终端、stickman 暖纸手账）区分
- 缓存（未提交 git）：content-ops/stream-tube-desktop/ 下 zhihu-cache/、covers/、media/
- 编译产物 target/ 在 scratch 克隆目录，未进 jackssybinIndex
