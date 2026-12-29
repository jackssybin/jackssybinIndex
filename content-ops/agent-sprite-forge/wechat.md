---
title: "AI生成游戏精灵总翻车？这个12.3k星技能包把出图切片QA和引擎导出串起来"
cover: /root/jackssybinIndex/content-ops/agent-sprite-forge/covers/cover-agent-sprite-forge.jpg
source_url: https://github.com/0x0funky/agent-sprite-forge
author: jk
theme: phycat
---

做 2D 游戏时，最耗时间的常常不是生成一张角色图，而是生成之后的脏活：八个方向不统一、帧与帧之间锚点漂移、透明边缘有杂色、精灵表尺寸不对、动画元数据要手写，最后还得手动切片和导入引擎。

`agent-sprite-forge` 想把这一段流程交给 Agent 技能。它不是一个新的图像模型，而是一套面向 Codex、Claude Code 等 Agent 的游戏素材流水线：5 个 Skills、240 个 Python 文件、大量 JSON 契约和测试，把角色、地图、视频转动画、媒体路由、代码画和引擎导出串在一起。

我在 Linux 隔离目录里实际跑了安装、漂移检查、抽样测试和一个不需要 API key 的本地渲染。结论先说：它不能替代美术审查，也没有帮我验证所有付费生图路径，但“安装技能 → 检查文件 → 跑测试 → 生成带 QA 的素材包”这条本地路径是可复现的。

![八方向角色示例：同一个红头巾小人按八个朝向排列](/root/jackssybinIndex/content-ops/agent-sprite-forge/media/eight-directions.jpg)

## 它到底解决什么问题

普通 AI 生图工具交付的是图片，游戏项目需要的是资产。

一个角色进入游戏前，至少要回答这些问题：画布多大、脚底锚点在哪里、每个方向是否一致、动作有几帧、帧间隔多少、透明边缘是否干净、精灵表如何排布、Godot 或 Aseprite 要读哪份 JSON。任何一步靠人肉重复，都会在角色和动作数量增加后迅速失控。

ASF 把能力拆成五个技能：

- `generate2dsprite`：角色、怪物、道具、图标、特效、精灵表和动作包。
- `generate2dmap`：地图、瓦片、道具包、视差背景、HD-2D 场景和可玩 HTML 预览。
- `video2dsprite`：把主视觉或视频处理成动画帧、Alpha WebM、MP4、PNG 和引擎元数据。
- `generate2dmedia`：统一媒体路由，支持多家付费 API，也支持本机已登录的 Codex、Antigravity 或 Grok CLI。
- `codeart2d`：没有图像模型或路由不可用时，用 PixelSpec、SVG、骨骼和布局 JSON 直接生成代码绘制素材。

这个分层比较关键：模型可以换，供应商价格会变，但本地的规格、切片、QA、manifest 和导出格式可以沉淀下来。

![官方动作场景：狐耳角色在月夜竹林水边摆出备战姿态](/root/jackssybinIndex/content-ops/agent-sprite-forge/media/fox-move.jpg)

## 我在隔离目录跑了什么

为了不碰本机真实的 `~/.codex` 和 `~/.claude`，我把技能安装到了临时目录：

```bash
python tools/install_skills.py \
  --apply --dest /tmp/asf-skills
```

安装器返回 `applied`，共装入 239 个文件，包含全部 5 个技能，并生成 `.agent-sprite-forge.install.json`。随后执行：

```bash
python tools/install_skills.py \
  --check --dest /tmp/asf-skills
```

结果是 `in-sync`，退出码为 0。这个 manifest 会记录文件路径、大小和 SHA256，所以它不只是复制目录，也能检查后续有没有文件漂移。

测试方面，首次直接运行 pytest 被宿主机全局 `langsmith` 插件阻断，错误发生在项目测试收集之前。设置 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` 后，我跑了 5 个和本次路径直接相关的测试文件：

```text
test_install_skills.py       10 passed
test_contracts.py           448 passed
test_engine_export.py        13 passed
test_forge_core.py           57 passed
test_codeart2d_pixelspec.py  65 passed
```

合计 593 passed、0 failed、0 skipped。

但要诚实说明：仓库静态统计有 105 个测试文件、2460 个测试函数，我只跑了其中 5 个文件。所以这是抽样验证，不是“全量测试全绿”。视频处理、各供应商接口和真实引擎导入仍需单独复测。

## 零 API key 生成一只史莱姆

最适合无头 Linux 复现的是 `codeart2d`。它不调用外部模型，输入是一份声明式 PixelSpec JSON。

我用仓库自带示例执行：

```bash
python skills/codeart2d/scripts/render_pixelspec.py \
  --spec skills/codeart2d/examples/slime.pixelspec.json \
  --output-dir /tmp/asf-artifact/slime-v1 \
  --variants all \
  --build-clips \
  --preview-scale 6 \
  --strict-qc
```

渲染器返回 `qa: pass`，生成绿色、蓝色、红色三个变体。输出目录里共有 44 个文件，约 280KB，包括 PNG 帧、contact sheet、WebP clip、动画 JSON 和总 manifest。

我又用 Pillow 独立打开图片复核：预览图是 576×576 RGBA，绿色 contact sheet 是 392×190，`rest`、`squash`、`stretch` 三帧都是 32×32，alpha 通道和非空边界框正常。

![本地生成的绿蓝红三种史莱姆预览，共九个像素造型](/root/jackssybinIndex/content-ops/agent-sprite-forge/media/slime-preview.png)

这只史莱姆不算惊艳的商业美术，但它证明了一件事：你可以用一份 JSON 固定画布、调色板、锚点和动作帧，再让脚本重复生成带 QA 的素材包。对 Game Jam、原型、图标、简易怪物和占位资产来说，这种确定性比每次重新写提示词更可靠。

![本地生成的绿色史莱姆三帧精灵表，包含 rest、squash、stretch 和锚点](/root/jackssybinIndex/content-ops/agent-sprite-forge/media/slime-contact-sheet.png)

## 一个 15 分钟隔离试用顺序

如果你想先判断它是否值得接入自己的项目，我建议按这个顺序，而不是先把技能装进全局目录。

第一步，用 `--dest` 安装到 `/tmp`，看清楚 239 个文件分别落在哪些技能目录，再用 `--check` 复核 manifest。第二步，只跑安装和 PixelSpec 两组测试，先确认 Python、Pillow、numpy、scipy、pytest 这些本地依赖没有问题。第三步，渲染自带的史莱姆示例，打开预览图、contact sheet 和 `codeart-meta.json`，确认 QA 字段、帧尺寸、alpha 通道和文件哈希。第四步，再拿一个自己的简单道具或怪物 JSON 做替换，观察调色板、锚点和输出目录是否符合预期。

这样做的好处是排查路径很短。如果第一步失败，问题在安装器或文件权限；第二步失败，问题在 Python 依赖或宿主插件；第三步失败，问题在本地渲染器；只有走到外部媒体路由时，才需要处理 API key、CLI 登录、网络和计费。对低配服务器来说，也不要第一次就并行跑完整 105 个测试文件，先跑和当前任务相关的小集合更稳。

## 官方案例能说明能力，但不等于我全部复现

仓库里的官方案例覆盖了八方向角色、动作拆解、雨夜街市、村庄对话和可玩预览。下面这张雨夜码头场景展示了它在场景氛围和游戏元素整合上的目标效果。

![官方雨夜东方码头街市游戏场景，角色与妖怪对峙，背景有灯笼和雨效](/root/jackssybinIndex/content-ops/agent-sprite-forge/media/street-game.jpg)

另一张画家村庄示例还带中文对话框，能看到角色、场景、交互 UI 和剧情文本被放在同一个可玩原型里。

![官方画家村庄可玩示例，底部中文对话框显示“交给我！我去把老苔叫醒！”](/root/jackssybinIndex/content-ops/agent-sprite-forge/media/painter-game.jpg)

这些图片来自项目仓库，不是我重新调用模型生成的。本次没有配置 OpenAI、Gemini、xAI、BytePlus 或 fal.ai 的 key，也没有登录 Codex、Antigravity、Grok CLI，所以付费生图、图生视频、视频抠像和 Alpha 打包链路没有实测。Godot、Tiled、LDtk 的真实导入也只看到仓库测试和导出脚本，没有在游戏编辑器里打开验证。

还有一个平台边界：项目文档明确说主要开发和测量在 Windows 11 完成，Linux、macOS 以及最低依赖组合尚未由项目方完整运行。我这次在较新的 Python、numpy、Pillow 和 scipy 组合下跑通了抽样路径，但不能把它等同于官方全平台支持。

## 谁适合现在用，谁建议再等等

适合现在试用的人很明确：已经在用 Agent 写游戏原型，又被精灵图、锚点、切片、QA 和引擎元数据消耗时间的独立开发者或小团队。你可以先把它装到 `/tmp`，跑测试和 PixelSpec 示例，再决定是否接入真实 Agent 目录。

如果你只需要一张宣传插画，不需要精灵表和引擎导出，这个项目会显得过重。如果你期待一句话产出可直接商用的成品，也不适合，因为素材版权、画风一致性、碰撞盒、动画节奏和游戏手感仍然需要人来审查。正式项目还要注意：代码是 MIT，但仓库图片、示例角色和第三方素材的许可要单独核对；外部模型生成结果的商用条款则取决于供应商。

我的判断是，ASF 更像一条“游戏素材工程流水线”，而不是又一个生图模型。它最值得看的地方，是把 AI 输出后面那些容易散落、难以复现的步骤，变成了技能、契约、测试和可导出的资产包。

项目 GitHub 地址：https://github.com/0x0funky/agent-sprite-forge

更完整的安装命令、测试结果和边界说明，可以点文末“阅读原文”直达 GitHub 仓库。

---

我是 jk，一个只信自己跑过的开源/AI 工具实测派。如果这类“先隔离跑通，再看源码和边界”的教程对你有用，欢迎点个“在看”，也可以星标公众号，后续继续拆真正能落地的项目。

**相关阅读：**

- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [受够了 AI 画的“圆角方块垃圾图”？这个 3.1 万 star 的 Skill 让它出图第一次像设计师做的](https://mp.weixin.qq.com/s/zrdPmMWlXDrhVmPbWByLXQ)
- [30MB内存替代Chromium！这个开源Rust无头浏览器太香了](https://mp.weixin.qq.com/s/8CtFLrv-MO_ljIuRA4yJlw)
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [找了半年终于找到：全平台媒体下载神器开源了](https://mp.weixin.qq.com/s/QNmVOYyRHlwX94PDQZmlnw)
