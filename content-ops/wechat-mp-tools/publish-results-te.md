# wechat-mp-tools 测试工程角度（第二版）三端发布记录

- 项目：https://github.com/x554960766/wechat-mp-tools
- 发布日期：2026-12-10
- 文章类型：A 实操任务稿（hands-on 第六篇；同项目第二版，换测试工程角度，新 slug，不覆盖旧稿）
- 本地克隆：/root/.hermes/cache/scratch/wechat-mp-tools（7.3M，.venv 为 uv Python3.12 环境，结束可清理）

## 为什么有这篇（preflight 查重）
- 旧稿：content/articles/2026/12/03/wechat-mp-tools.md（slug=wechat-mp-tools，公众号归档/RSS/部署角度，56 项离线测试）
- 版本未变（都是 v2.3.10），经用户确认：换新角度（测试工程/跨平台 CI 失败定性）+ 增加实战环节并留截图位 + 新 slug 不覆盖
- 新 slug：wechat-mp-tools-test-engineering；图片独立目录 static/images/wechat-mp-tools-te/，不碰旧 static/wechat-mp-tools/

## 一手核验事实
- 441 Star / 130 Fork / 3 open issues；2026-06-01 创建，持续维护到 12-02；LICENSE 文件实测 MIT（Copyright 2026 xuyi，API 标 NOASSERTION）
- Python，192 个 .py 约 6.37 万行；v2.3.10；5 个 release 各 6 资产（Win/macOS Full/Lite，88-412MB）；4 贡献者，主力 x554960766 156 commits（巴士因子低）
- 六平台：公众号/视频号/抖音/快手/小红书/B站；双入口 app.py（全功能）/app_mp.py（公众号+RSS 子集）；双依赖 requirements.txt 与 requirements-mp.txt（8 个轻量）
- tests/ 15 文件；CI 用 Python 3.12，本机 3.14 故 uv 建 3.12 venv

## 实操六证据
1. 环境：uv venv 3.12 + requirements-mp.txt + pytest/pyyaml，避开 mitmproxy 等重型对抗库
2. 输入：零账号零下载，只用测试夹具和构造的本地 HTTP 请求
3. 过程（核心失败定性）：首跑 3 failed/160 passed；①②PDF 两例 find_chromium_executable=None——读 downloader.py 源码确认只认 CHROME_PATH/系统 Chrome，不认 Playwright 缓存，export CHROME_PATH 后 4 passed；③channels 清缓存 200!=400——源码第1515行 400 分支带 sys.platform=='darwin' 硬条件，Linux 不可达，是 macOS TCC 专属用例非 bug
4. 输出：app_mp.py v2.3.10 启动，6 个离线路由 200（accounts/account-pool summary/rss/history/content-filter/settings）；POST settings 并发数改3持久化回读；SQLite 自动建 4 表；短链纯函数波浪号还原且保留 query/fragment；SSE 存活
5. 验证：最终 162 passed/7 subtests/1 failed(darwin)，26 秒；PDF/HTML/MD 导出在注入浏览器路径后通过
6. 边界：真实下载/登录/风控零在线验证（合规+账号安全）；GUI/注入/mitmproxy/字幕模型未测；CI 偏 Win/macOS 有 Linux 盲区；单人主导；对抗性库随平台改版失效；README 免责声明（学习/备份/禁商用/责任自负）已在三端强调

## 三端产出
### 网站（已上线）
- content/articles/2026/12/10/wechat-mp-tools-test-engineering.md（2868 中文字，6 图，含 5 处「截图位（待补）」，无正文 H1）
- https://jackssybin.cn/articles/2026/12/10/wechat-mp-tools-test-engineering/ → 200，7 图全 200、sitemap 收录
- 旧稿 /articles/2026/12/03/wechat-mp-tools/ 仍 200，共存无冲突
- 提交 73ecb76；本地落后远端10个提交，先提交内容 rebase 再重建索引，无冲突（rebase 有 .cache 目录 rmdir warning，不影响）

### 微信（草稿，未群发）
- 标题：441星六平台工具箱实测：163个测试挂1个，为什么我说工程质量反而过硬
- 保留 Media ID：snS2bupQYF7HgHImnpl8sRApm5MCmdwxR8K27JxdPau1vcU3ooRf-5qAk4l2gNfa
- 事故与处理：publish 脚本首跑 Media ID 被 tail 截断，重复执行产生 2 篇同标题草稿；用 draft/batchget 定位后 draft/delete 删掉较早的 ...els5XCKPKglm，现仅 1 篇（已复核）
- digest 107 字 + source_url；正文 2000 中文字、6 图、4 处截图位；双翼封面（cream-grad+疲惫，随机 c1）

### 知乎（专栏草稿，未公开）
- 正式 compact HTML（7 图）：https://zhuanlan.zhihu.com/p/2114371830664392785
- 临时 markdown 草稿（仅取 CDN，需手动删）：https://zhuanlan.zhihu.com/p/2114371728356930217
- 1858 中文字、5 处截图位、7 图均传 CDN 无本地残留

## 待用户手动
1. 补 4-5 张实战截图到标注的「截图位（待补）」（终端测试对比、Flask+curl、sqlite 表、本地客户端界面）
2. 知乎删临时稿 p/2114371728356930217，保留正式 p/2114371830664392785
3. 微信、知乎审阅后自行发布
4. 确认微信后台只有 1 篇该标题草稿（重复稿已通过 API 删除）

## 备注
- 视觉：工程基建蓝灰风（深石板+信号青+数据绿+告警橙），区别于旧稿与前几篇
- 缓存（未提交 git）：content-ops/wechat-mp-tools/ 下 zhihu-cache-te/、covers/、media-te/
- 教训：publish.js 输出不要用 tail 截断 Media ID，应直接 grep；重复发布后可用 draft/batchget + draft/delete 清理
