# PixelPerch 三端推广发布记录

- 仓库：https://github.com/Rover1218/PixelPerch
- 本地日期：2026-12-29 补记；稿件日期：2026-12-24
- 标题：Windows顶栏塞满图标？PixelPerch把启动器剪贴板和Dock收进3MB
- Slug：`pixelperch`

## 实测与证据

- GitHub API：2099 stars、203 forks、20 open issues、MIT、Rust；仓库创建于 2026-12-07，最后推送 2026-12-23。
- Release v1.4.0：`PixelPerch-Setup.exe` 2,837,504 bytes；`PixelPerch-portable-x64.zip` 1,511,082 bytes；便携包内 `pixelperch.exe` 2,837,504 bytes。
- `update.json` SHA256：`b670a45898d5eb151ce22671685125fc7ecfed6b5e36475b9a1c5bceb818c7fd`，与下载的 Setup.exe `sha256sum` 完全一致。
- 便携 exe SHA256：`949533043c1000a5eb8d6d8445c1de03f84957a147dee76cb3cb9dd62c515deb`，与 Setup.exe 不同，不能互换改名。
- 源码统计：203 个 Rust 文件、69,044 行、1,247 个 `#[test]` 标记。
- Linux 上 `cargo test` 失败于 `build.rs:52`：`error[E0455]: link kind raw-dylib is only supported on Windows targets`。因此未声称测试全绿，也未运行 Windows GUI。
- 官方截图 music/search/setup/clipboard 通过 vision 检查；dock 与两张自制中文证据图因视觉服务超时未完成最终 vision 验收，微信/知乎正文只使用已验收官方截图。

## 网站

- 文章：`content/articles/2026/12/24/pixelperch.md`
- 图片：`static/images/pixelperch/`
- Hugo：系统 Hugo 0.147.9 因既有模板 `can't evaluate field Data` 失败；使用 `/tmp/hugo172/hugo`（v0.172.3）构建成功，文章 HTML 与 5 张正文图均存在。
- 已运行 `node scripts/sync-site.mjs`，`data/home.json` 与 `static/search-index.json` 包含 pixelperch。
- 推送状态：已解决。邮箱验证后，PixelPerch 与 Agent Sprite Forge 的 3 个本地提交经 rebase 整合远端 SEO 提交后一并推送；远端 main 更新至 `9afe446`。
- 线上验证（2026-12-29 17:28 CST）：https://jackssybin.cn/articles/2026/12/24/pixelperch/ 返回 200，页面包含 PixelPerch；music/setup/search/dock/clipboard 共 5 张正文图全部 200。

## 微信公众号（仅草稿）

- Media ID：`snS2bupQYF7HgHImnpl8sWO-wthGLxomI7JaaiCtXzhOhsyWpuF8m9MAsxgs-jr2`
- 主题：phycat（上一轮 visualize 为 lapis，未连用）
- 正文：2031 中文字、5 张正文图；`validate-payload.mjs` 校验通过，0 错误 0 警告。
- 封面：IP 双翼 1280×544，随机候选 c1（amber + 喜爱），`verify_wings.py` rc=0；正式文件 `covers/cover-pixelperch.jpg`，已追加 combo-history。
- Digest：104 字，已通过 `wechat-set-digest.py` 回读；`content_source_url=https://github.com/Rover1218/PixelPerch`。
- 相关阅读：5 条均来自真实已群发 `mp.weixin.qq.com` 链接。
- 注意：`publish.js` 不支持 `--dry-run`，传入该参数仍真实创建草稿；未重复上传。

## 知乎专栏（仅草稿）

- 临时 Markdown 传图草稿 ID：`2119530687120393243`，URL：https://zhuanlan.zhihu.com/p/2119530687120393243/edit ，需用户手动删除。
- 正式 compact HTML 草稿 ID：`2119530812290885439`，URL：https://zhuanlan.zhihu.com/p/2119530812290885439/edit
- 5 张图均上传至知乎 CDN；`zhihu-compact.html` 无 `<ul>/<ol>/<table>/<p><br>/<p><img>` 和空段落。

## 待用户处理

1. 验证 GitHub 账号邮箱或修复推送凭据后，重推 `jackssybinIndex` main 分支。
2. 删除知乎临时草稿 `2119530687120393243`，保留正式草稿 `2119530812290885439`。
3. 微信、知乎审阅后自行公开。
