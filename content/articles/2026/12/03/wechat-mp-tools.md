---
title: "公众号文章别只存链接：wechat-mp-tools 把正文、图片和 RSS 一起归档"
url: "/articles/2026/12/03/wechat-mp-tools/"
slug: "wechat-mp-tools"
date: 2026-12-03T16:45:00+08:00
lastmod: 2026-12-03T16:45:00+08:00
draft: false
description: "wechat-mp-tools 公众号归档与 RSS 教程：桌面版、Docker 精简服务和源码部署怎么选，附 v2.3.10 健康检查、56 项离线测试、数据库与公网安全边界。"
keyPoints:
  - "公众号归档的核心是正文、图片、导出、历史去重和 RSS 的完整链路。"
  - "app_mp.py 只注册五个公众号相关蓝图，Docker 构建阶段还会删除其他平台代码。"
  - "默认精简 Docker 镜像不安装 Chromium，PDF 导出需要 INSTALL_BROWSERS=1。"
  - "SQLite/MySQL 保存账号、历史和缓存；下载任务仍在进程内存中，不能视为多实例队列。"
keyFacts:
  - label: "核对版本"
    value: "v2.3.10，提交 7d013ac"
  - label: "离线验证"
    value: "56 项测试通过，健康检查 modules=5"
  - label: "数据存储"
    value: "SQLite / MySQL，兼容旧 JSON 与缓存迁移"
  - label: "部署入口"
    value: "桌面 Full/Lite、Docker、app_mp.py"
keywords: ["微信公众号", "RSS", "内容归档", "wechat-mp-tools", "Docker", "SQLite"]
categories: ["开源项目", "效率工具"]
topic: "开源实测"
topicSlug: "open-source-review"
tags: ["微信公众号", "RSS", "内容归档", "Docker", "开源项目"]
layout: article
contentType: article
cover: "/images/wechat-mp-tools/wechat-cover.png"
---


收藏公众号文章时，很多人只留下一个链接。真到要查资料时，才发现原文已经删除，图片加载不出来，或者记得读过却再也搜不到。

单篇另存为能解决一时的问题，却很难长期维护。文章多了以后，你还会遇到重复下载、历史文章翻页、图片散落、导出格式不统一和更新漏看。

[wechat-mp-tools](https://github.com/x554960766/wechat-mp-tools) 想做的事情更完整：把公众号文章、图片、导出文件、下载历史和 RSS 更新放进一套本地服务。抖音、快手、小红书、B 站和视频号下载是后来扩展的能力，公众号与 RSS 才是这条教程的主线。

## 它解决的是一条归档链，而不是一个下载按钮

项目由 Flask 提供接口，前端是一套无需构建步骤的单页界面。公众号部分可以拆成四个环节。

登录和账号池是入口。界面显示的是“微信读书账号池”，扫码说明也明确写着使用手机微信授权。源码中的 `app_mp.py` 将这项能力列为“公众号登录（微信读书扫码）”。这与公众号管理员后台的官方授权不是一回事，使用前需要看清登录方式和账号风险。

公众号与文章列表负责找到内容。可以搜索、添加公众号，按时间或数量采集，也可以执行全部关注公众号的增量采集。README 标注了“自动跳过本地已下载文章”和列表缓存，这些设计主要用来减少重复请求。

离线文件决定文章能否真正脱离平台。下载器会保存正文与图片，生成离线 HTML、Markdown 和 PDF，并留下元数据。PDF 依赖 Chromium，这一点后面会单独说明。

RSS 负责后续更新。项目支持按公众号输出 Feed，也有聚合入口，后台调度器可以定时增量抓取。`backend/rss_feed.py` 还实现了输出条数限制、进程内缓存和 ETag/304，阅读器频繁轮询时不必每次重新读取全部历史。

![账号池首次打开界面](/images/wechat-mp-tools/account-pool.png)

## v2.3.10 的启动与离线检查

这次核对的是提交 `7d013ac445f5238775a0d74036ac497fa7a5bcb8`，`backend/config.py` 中的版本号为 `2.3.10`。为了避免读到本机账号配置，验证使用 `git archive` 生成的干净副本，不包含原有 `data/` 目录。

启动公众号专用入口 `app_mp.py` 后，首页返回 HTTP 200，健康接口返回：

```json
{"modules":5,"status":"ok","version":"2.3.10"}
```

`/api/capabilities` 返回 `mode=mp-only`，并列出公众号登录、账号与文章列表、下载导出、RSS 和代理配置。抖音、快手、小红书、B 站、视频号等模块处于禁用状态。

另外运行了文章列表缓存、RSS 头像、微信短链、Markdown/PDF 导出逻辑和图片下载相关的五个测试文件，结果是 56 项全部通过。

![健康检查与 56 项测试结果](/images/wechat-mp-tools/health-tests.png)

这些测试包含本地模拟服务和离线用例，能说明相关模块的一部分回归行为。它们不能证明真实扫码、线上文章列表、微信图片 CDN、账号频控或 Chromium PDF 导出都已经跑通。真实使用仍要从一个账号、一个公众号和少量文章开始。

## 桌面版、公众号服务和全功能版怎么选

项目提供三类主要形态，选择时先看你要解决的是桌面偶发下载，还是长期运行的更新服务。

| 形态 | 能力范围 | 适合场景 | 注意事项 |
|---|---|---|---|
| 桌面 Full | 完整平台能力，内置 Chromium | 想在 Windows 或 macOS 上直接使用 | 安装包较大，本次未下载验证 |
| 桌面 Lite | 完整平台能力，不内置浏览器 | 本机已有 Chrome 或 Edge | 体积较小，PDF 和风控兜底依赖本机浏览器 |
| Docker 公众号版 | 公众号、文章导出与 RSS | NAS、家用服务器、长期定时抓取 | 默认无 Chromium，PDF 需要额外构建参数 |
| Docker 全功能版 | 公众号及其他平台、视频转码 | 确实需要多平台下载和本地转码 | 依赖更多，资源占用和维护成本更高 |

如果目标只是公众号归档与 RSS，没有必要一开始就上全功能版。`app_mp.py` 只注册认证、账号、文章、账号池和代理五个相关蓝图。Dockerfile 还在独立构建阶段删除其他平台的后端代码，减少的不只是前端菜单。

## 最小部署路径

### 方案一：直接使用桌面客户端

到项目的 [Releases 页面](https://github.com/x554960766/wechat-mp-tools/releases) 选择对应系统的安装包。README 建议大多数用户选择内置 Chromium 的 Full 版；网络条件有限且本机已有 Chrome 或 Edge 时，可以考虑 Lite 版。

本次没有下载和安装 Release 包，因此安装包是否能在特定系统上正常启动，仍需以对应版本的发布说明和实际安装结果为准。

### 方案二：源码运行公众号专用服务

```bash
git clone https://github.com/x554960766/wechat-mp-tools.git
cd wechat-mp-tools
python -m pip install -r requirements-mp.txt
python app_mp.py --host 127.0.0.1 --port 5200
```

需要 PDF 导出或浏览器风控兜底时，再安装 Playwright Chromium：

```bash
python -m playwright install chromium
```

服务启动后，先检查：

```powershell
Invoke-RestMethod http://127.0.0.1:5200/healthz
Invoke-RestMethod http://127.0.0.1:5200/api/capabilities
```

macOS 或 Linux 可以把 `Invoke-RestMethod` 换成 `curl`。确认返回版本和 `mp-only` 后，再打开 `http://127.0.0.1:5200`。

### 方案三：Docker Compose 长期运行

```bash
git clone https://github.com/x554960766/wechat-mp-tools.git
cd wechat-mp-tools/deploy/docker
cp -n .env.example .env
mkdir -p data
docker compose up -d --build
```

Windows PowerShell 对应写法：

```powershell
git clone https://github.com/x554960766/wechat-mp-tools.git
Set-Location wechat-mp-tools/deploy/docker
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
New-Item -ItemType Directory -Force data | Out-Null
docker compose up -d --build
```

Compose 默认把端口绑定在 `127.0.0.1`，数据目录挂载到 `deploy/docker/data`。升级或重建容器时要保留这个目录。`DB_TYPE=sqlite` 是默认值，数据库文件位于 `data/wechat_tools.db`。

如果必须导出 PDF，把 `.env` 中的：

```ini
INSTALL_BROWSERS=1
```

然后重新构建。默认的 `INSTALL_BROWSERS=0` 会跳过 Playwright 和 Chromium，此时抓取、Markdown 与 RSS 仍可使用，但不要把 PDF 当成已经可用的功能。

## 第一次使用，先小批量验证

界面和源码给出的操作顺序很清楚：

1. 打开“账号池”，扫码添加账号。先用一个账号完成授权和状态检查。
2. 进入“公众号管理”，搜索并添加需要归档的公众号。
3. 在“文章下载”中选择一个公众号，先下载少量文章。
4. 检查正文、图片、Markdown、HTML、PDF 和下载历史是否符合预期。
5. 确认稳定后，再开启自动订阅和 RSS 定时抓取。

不要第一次就对全部关注公众号发起全量采集。请求间隔、单次数量、重试次数和并发数都会影响风控概率。项目虽然提供账号轮换、`-2014` 频控冷却、`-2041` 会话处理和滑块验证入口，但这些机制只能降低部分请求压力，不能保证账号不受限制。

## RSS 对外访问要单独加锁

RSS 不是把文章链接丢给阅读器那么简单。`RSS_BASE_URL` 决定 Feed 和图片链接使用的外部域名，`RSS_TOKEN` 是订阅地址的访问令牌。阅读器不在本机时，还需要配置反向代理和 HTTPS。

![RSS 外部地址与令牌设置](/images/wechat-mp-tools/rss-settings.png)

公网部署时要特别注意两套认证的区别：

- `ADMIN_PASSWORD` 保护管理后台和大多数 API。
- `RSS_TOKEN` 保护 RSS Feed。
- 健康检查、RSS、公众号头像和文章静态资源在管理密码的放行列表中。

因此，设置了 `ADMIN_PASSWORD` 并不等于所有内容都自动受它保护。若只需要让外部阅读器订阅，README 建议只反代 `/api/articles/rss`、`/api/articles/avatars/` 和 `/api/articles/serve-file/`，把账号管理、扫码和系统设置留在内网。

另外，README 中的 `docker run` 示例使用 `0.0.0.0` 和 `-p 5200:5200`。直接照抄会把端口发布到外部网卡。只在本机使用时，应把端口映射改成 `127.0.0.1:5200:5200`；需要公网访问时，再配置强密码、RSS token、HTTPS 和反向代理。

## 数据库解决持久化，不代表任务队列已经跨进程

`backend/db.py` 目前包含 `accounts`、`download_history` 和 `article_list_cache` 三类表，首次初始化时会从旧 JSON 数据迁移，也会导入 `data/article_cache/` 下的缓存快照。MySQL 连接失败时，`get_connection()` 会记录警告并回退到 SQLite。

这对升级和 NAS 部署很实用：旧账号、历史与文章列表不必全部推倒重来，MySQL 暂时不可用也还有本地数据库兜底。

但下载任务状态是另一回事。`backend/articles.py` 使用进程内的 `_download_tasks` 字典和后台线程保存进度。应用重启后，正在执行的任务和内存状态不会自动恢复。SQLite/MySQL 持久化的是账号、历史和缓存，不是一个可供多个实例共享的任务队列。

所以，不要把两个容器同时指向同一个 `data/` 目录，也不要把“支持 MySQL”理解成已经支持多实例横向扩展。单机、单进程、定期备份数据目录，是更稳妥的使用方式。`data/` 中还可能包含登录凭证和私有配置，不能提交到公开仓库或直接发给别人。

## 谁适合用，谁可以先等等

适合使用的人，是需要把自己有权访问的公众号内容整理成离线资料库的人，尤其是已经有 NAS、家用服务器或 RSS 阅读器，并且愿意维护登录态和备份的人。开发者也可以利用本地 API、数据库和导出文件，把文章接入搜索、知识库或内容分析流程。

以下情况建议先等等：

- 期待官方稳定授权接口，不希望处理扫码、会话续期和风控。
- 主要目的是大规模采集、绕过平台限制或批量搬运内容。
- 需要多用户云端协同、多实例共享任务或成熟的手机端。
- 必须稳定批量导出 PDF，却不准备安装 Chromium。
- 无法接受平台页面和接口变化带来的维护成本。

使用时还应确认内容版权、平台规则和账号权限。备份自己创作的内容、已获授权的资料或个人研究材料，与批量搬运他人文章是不同的使用场景。

## 结论

wechat-mp-tools 更适合被看成一套“公众号更新与本地归档服务”。它的价值在账号池、列表缓存、增量历史、多格式导出和 RSS 组成的完整流程，而不只是解析一个文章链接。

如果只是偶尔保存几篇文章，浏览器收藏或单篇另存为更省事。如果文章数量已经多到需要搜索、备份和持续跟踪，并且你能接受自部署与登录态维护，公众号精简版值得先跑一个小范围试点。

项目地址：[https://github.com/x554960766/wechat-mp-tools](https://github.com/x554960766/wechat-mp-tools)

相关教程：

- [MediaCrawler 架构拆解：采集工具的代码结构与合规边界](/articles/2026/11/05/mediacrawler-architecture-teardown/)
- [麦田：多平台内容分发工作台的产品边界](/articles/2026/11/27/mdldm-maitian/)
- [麦田发布中枢：多平台账号安全与重复劳动](/articles/2026/11/19/maitian-publish-hub/)
