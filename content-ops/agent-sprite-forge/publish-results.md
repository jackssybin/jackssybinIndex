# Agent Sprite Forge 三端推广发布记录

- 仓库：https://github.com/0x0funky/agent-sprite-forge
- 本地日期：2026-12-29
- 网站标题：AI生成游戏精灵总翻车？这个12.3k星技能包把出图切片QA和引擎导出串起来
- 知乎标题：AI生成游戏精灵总翻车？Agent Sprite Forge把素材工程做成技能包
- Slug：`agent-sprite-forge`

## 实测证据

- GitHub API：12,304 stars、1,020 forks、29 open issues、MIT、Python；版本 1.1.3；提交 `76e432ef1901038731ef4404508fe63ab9468342`。
- 仓库静态规模：240 个 Python 文件、190,448 行；105 个测试文件、2,460 个静态 `test_` 函数。
- 隔离安装：`python tools/install_skills.py --apply --dest /tmp/asf-skills`，安装 5 个 skills、239 个文件，manifest 记录 8,884,458 bytes。
- 漂移检查：`--check --dest /tmp/asf-skills` 返回 `status: in-sync`，退出码 0。
- 抽样测试：`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` 下 5 个测试文件合计 **593 passed、0 failed、0 skipped**：install 10、contracts 448、engine_export 13、forge_core 57、codeart2d_pixelspec 65。
- 首次裸跑 pytest 被主机全局 langsmith pytest 插件阻断（exit 3，发生在测试收集前）；禁用插件自动加载后通过。
- 本地渲染：`slime.pixelspec.json` + `render_pixelspec.py --variants all --build-clips --preview-scale 6 --strict-qc`，QA `pass`，3 个颜色变体，输出目录 44 个文件。
- 产物：`/tmp/asf-artifact/slime-v1/`；预览图 576×576 RGBA，contact sheet 392×190，帧 32×32；Pillow 复核 alpha/边界框/SHA256 正常。
- 完整报告：`verification.md`。

## 未验证边界

- 未配置 OpenAI/Gemini/xAI/BytePlus/fal.ai key，未调用 Codex/Antigravity/Grok CLI；付费/登录态生图与图生视频链路未实测。
- 只运行 5/105 个测试文件，593 passed 是抽样结果，不是全量套件。
- 未在 Godot/Tiled/LDtk 编辑器中实际导入运行；只确认仓库存在导出脚本和测试。
- 项目文档称主要开发/测量环境为 Windows 11；本次为 Linux + Python 3.11.6 + numpy 2.4.4 + Pillow 13.0.0 + scipy 1.17.1，属于抽样可用，不代表官方全平台验证。
- 官方案例图来自仓库，不是本次重新生成；仓库代码 MIT 不自动覆盖所有图片、角色和第三方素材。

## 网站

- 文章：`content/articles/2026/12/29/agent-sprite-forge.md`
- 图片：`static/images/agent-sprite-forge/`
- Hugo v0.172.3 构建到 `/tmp/asf-hugo-build` 成功，文章 HTML 与 6 张正文图均存在；只有既有模板 deprecated 警告。
- 已运行 `node scripts/sync-site.mjs`：同步 357 articles、12 tutorials、697 searchable entries；`data/home.json` 命中 12 次，`static/search-index.json` 命中 3 次。
- 预期 URL：https://jackssybin.cn/articles/2026/12/29/agent-sprite-forge/
- 推送状态：见文末“Git/部署状态”。

## 微信公众号（仅草稿）

- Media ID：`snS2bupQYF7HgHImnpl8sdK8ohTMXnbVbu8fIWMRR8NMi_NjA5kh0AhzKS4cpre7`
- 主题：`phycat`（上一轮 PixelPerch 也为 phycat；记录时注意后续切换）。
- 正文：2,176 个中文字、6 张正文图；`validate-payload.mjs` 退出码 0，0 错误 0 警告。
- 封面：`covers/cover-agent-sprite-forge.jpg`，1280×544，随机候选 c1（米黄 + 得意 + 橙色）；`verify_wings.py` 全部通过，vision 复检中文、IP、裁切均合格；已追加 combo-history。
- Digest：111 字，已由 `wechat-set-digest.py` 设置并回读；`content_source_url=https://github.com/0x0funky/agent-sprite-forge`。
- 草稿回读：标题、作者 jk、摘要、原文链接、正文和 `mmbiz.qpic.cn` 封面图均存在。
- 相关阅读：5 条真实 `mp.weixin.qq.com` 永久链接，由 `pick-related-links.mjs` 抽取。

## 知乎专栏（仅草稿）

- 临时 Markdown 传图草稿 ID：`2121373733470332679`
- 临时草稿 URL：https://zhuanlan.zhihu.com/p/2121373733470332679/edit ，需用户手动删除。
- 正式 compact HTML 草稿 ID：`2121373805570531356`
- 正式草稿 URL：https://zhuanlan.zhihu.com/p/2121373805570531356/edit
- 上传 6 张图到知乎 CDN；`zhihu-compact.html` 检查：0 个 ul/ol/li/table、0 个 `<p><br>`、0 个 `<p><img>`、0 空段落，6 个 `content_image`。
- 知乎标题与网站标题有意区分，避免完全同题。

## Git/部署状态

- 待提交：网站文章、`static/images/agent-sprite-forge/`、`data/home.json`、`static/search-index.json`、`content-ops/agent-sprite-forge/` 中稿件/报告/封面/图片映射。
- `zhihu-cache/` 为平台响应缓存，按规范不纳入公开 Git 提交。
- 已解决：用户完成 GitHub 邮箱验证后，首次重试遇到远端领先 2 个 SEO 状态提交；`git fetch` 确认仅改 `seo-state/baidu-pushed.json`、无文件重叠，rebase 后推送成功。
- 远端 main：`7a485da..9afe446`；最终提交 `9afe446 docs: finalize Agent Sprite Forge publish record`（rebase 后哈希变化）。
- 线上验证（2026-12-29 17:28 CST）：文章页 https://jackssybin.cn/articles/2026/12/29/agent-sprite-forge/ 返回 200，页面包含 Agent Sprite Forge；6 张正文图全部 200 且 Content-Type 为 image/*。

## 待用户处理

1. 删除知乎临时草稿 `2121373733470332679`，保留正式草稿 `2121373805570531356`。
2. 微信、知乎审阅后自行公开；本流程不会群发或公开发布。
