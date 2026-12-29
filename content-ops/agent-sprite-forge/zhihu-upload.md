# AI 生成游戏精灵总翻车？Agent Sprite Forge 想把素材生产变成可测试流水线

做 2D 游戏时，AI 生成单张角色图只是第一步。真正麻烦的是后续工作：八方向不一致、帧间锚点漂移、透明边缘有杂色、精灵表尺寸错误、动画元数据缺失，还要手动切片并导入 Godot、Tiled 或 LDtk。

`0x0funky/agent-sprite-forge` 是一个面向 Codex、Claude Code 等 Agent 的游戏素材技能包。核验时 GitHub API 显示约 **12,304 stars、1,020 forks、29 个 open issues**，许可证为 MIT，插件版本为 **1.1.3**。它包含 5 个技能、240 个 Python 文件和大量 JSON 契约、测试夹具与导出脚本。

这篇文章只记录我在 Linux 隔离环境中实际跑过的路径，并明确区分：哪些结果来自本机命令，哪些只是仓库文档或官方案例。

## 1. 项目结构：不是模型，而是一层 Agent 工作流

5 个技能分别覆盖：

1. `generate2dsprite`：角色、生物、道具、图标、特效、精灵表和动作包。
2. `generate2dmap`：地图、瓦片、道具包、视差背景、HD-2D 场景和可玩 HTML 预览。
3. `video2dsprite`：从主视觉或视频生成动画帧、Alpha WebM、打包 MP4、PNG fallback 和引擎元数据。
4. `generate2dmedia`：媒体路由层，可接 OpenAI、Gemini、xAI、BytePlus ModelArk、fal.ai，也可尝试本机 Codex、Antigravity 或 Grok CLI。
5. `codeart2d`：无外部图像模型时的确定性代码绘制路径，使用 PixelSpec、SVG、骨骼、FX、布局和视差规格。

它的核心思路是把“生成媒体”和“处理资产”拆开。外部模型负责出原图或视频，本地脚本负责规格、切片、锚点、QA、manifest 和引擎导出。这样即使供应商、价格或接口变化，游戏项目里的资产契约仍可保留。

![官方八方向角色示例：同一个红头巾小人按八个朝向排列](images/cases/eight-directions.jpg)

## 2. 隔离安装：239 个文件与 manifest 漂移检查

为了避免修改真实的 `~/.codex` 或 `~/.claude`，我把技能安装到 `/tmp/asf-skills`：

```bash
/usr/bin/python3.11 -m venv --system-site-packages /tmp/asf-venv
cd /root/.hermes/cache/scratch/agent-sprite-forge
/tmp/asf-venv/bin/python -m pip install -r requirements-dev.txt

/tmp/asf-venv/bin/python tools/install_skills.py \
  --apply --dest /tmp/asf-skills
```

安装器输出的关键字段为：

```json
{
  "status": "applied",
  "dest": "/tmp/asf-skills",
  "skills": [
    "codeart2d",
    "generate2dmap",
    "generate2dmedia",
    "generate2dsprite",
    "video2dsprite"
  ],
  "files": 239,
  "backup": null,
  "manifest": "/tmp/asf-skills/.agent-sprite-forge.install.json"
}
```

Manifest 记录 239 个文件，共 8,884,458 bytes。按技能统计：`codeart2d` 42 个、`generate2dmap` 87 个、`generate2dmedia` 22 个、`generate2dsprite` 53 个、`video2dsprite` 35 个。

安装后运行：

```bash
/tmp/asf-venv/bin/python tools/install_skills.py \
  --check --dest /tmp/asf-skills
```

返回：

```json
{"status": "in-sync", "files": 239}
```

退出码为 0。这个安装器会生成文件级 SHA256 清单，并在复制时排除 `__pycache__`、`.DS_Store` 等文件；默认 host 安装还会处理备份。对新用户来说，先用 `--dest` 做一次隔离安装，比直接写入 Agent 全局目录更稳妥。

## 3. 抽样测试：593 passed，但不是全量套件

直接运行 pytest 时，宿主机全局 `langsmith` pytest 插件在加载阶段报错：

```text
Error while loading plugin "pytest11".
RuntimeError: no validator found for <class 'langsmith.schemas.BinaryIOLike'>
```

该错误发生在项目测试收集之前，属于宿主机插件与 pydantic 版本组合问题。禁用全局插件自动加载后，项目自身的 `tests/conftest.py` 仍正常生效：

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /tmp/asf-venv/bin/python -m pytest \
  -q -p no:cacheprovider tests/test_install_skills.py
```

本次运行的 5 个测试文件结果如下：

| 测试文件 | 实测结果 |
|---|---|
| `tests/test_install_skills.py` | 10 passed in 1.45s |
| `tests/test_contracts.py` | 448 passed in 4.50s |
| `tests/test_engine_export.py` | 13 passed in 3.04s |
| `tests/test_forge_core.py` | 57 passed in 5.52s |
| `tests/test_codeart2d_pixelspec.py` | 65 passed in 6.97s |

合计 **593 passed、0 failed、0 skipped**。

但不能把它表述成“项目全量测试通过”。仓库静态统计有 105 个测试文件、2460 个 `test_` 函数；pytest 参数化还会产生更多运行时用例。本次选择的是安装、契约、引擎导出、共享核心和 PixelSpec 渲染这几条与实际操作最相关的路径。视频、外部供应商、完整导出和引擎导入仍属于未覆盖范围。

## 4. 零 API key 实操：PixelSpec 渲染出完整素材包

最容易在无头 Linux 上复现的是 `codeart2d`。它不需要外部图像模型，输入是声明式 PixelSpec JSON。

执行命令：

```bash
cd /root/.hermes/cache/scratch/agent-sprite-forge

/tmp/asf-venv/bin/python \
  skills/codeart2d/scripts/render_pixelspec.py \
  --spec skills/codeart2d/examples/slime.pixelspec.json \
  --output-dir /tmp/asf-artifact/slime-v1 \
  --variants all \
  --build-clips \
  --preview-scale 6 \
  --strict-qc
```

命令退出码为 0，摘要中的 QA 状态为 `pass`，生成 `green`、`blue`、`red` 三个变体、3 个基础帧和 13 个核心发布文件。实际输出目录共有 44 个文件，约 280KB。

关键产物包括：

- `preview-x6.png`：576×576 RGBA 预览图。
- `green/bundle/contact-sheet.png`：392×190 RGB 精灵表。
- `green/frames/rest.png`、`squash.png`、`stretch.png`：均为 32×32 RGBA。
- 三个变体各自的 `animation-clips.json` 和 WebP clip。
- 总 manifest `codeart-meta.json`，记录 QA、规格哈希和产物哈希。

Pillow 复核显示预览图有 13 种 RGBA 颜色，非空 alpha 边界框为 `[30, 84, 534, 570]`；三帧的 alpha 最小值为 0、最大值为 255。总 manifest 的 SHA256 为：

```text
9d2a0edd35050493226c8541d17e99081ec03df6278d907c5d0c76b6ac57b0a5
```

![本地生成的绿蓝红三种史莱姆预览，共九个像素造型](media/slime-preview.png)

![本地生成的绿色史莱姆三帧精灵表，包含 rest、squash、stretch 和锚点](media/slime-contact-sheet.png)

这个示例的美术复杂度不高，但工程价值在于可复现：画布、锚点、调色板、帧、变体、QA 和产物清单都由规格与脚本确定。对于 Game Jam、原型、图标、简易怪物和占位资产，这种确定性路径比临时写提示词更容易维护。

## 5. 官方案例与未验证边界

仓库文档和图片展示了更多能力，例如角色动作拆解、八方向移动、雨夜东方街市、画家村庄对话和可玩 HTML 原型。

![官方动作场景：狐耳角色在月夜竹林水边摆出备战姿态](images/cases/fox-move.jpg)

![官方雨夜东方码头街市游戏场景，角色与妖怪对峙，背景有灯笼和雨效](images/cases/street-game.jpg)

![官方画家村庄可玩示例，底部中文对话框显示“交给我！我去把老苔叫醒！”](images/cases/painter-game.jpg)

这些图片来自项目仓库，能证明作者提供了相应示例和文档，但不是我在本次环境中重新生成的。以下路径没有实测：

- OpenAI、Google Gemini、xAI、BytePlus ModelArk、fal.ai 的付费 API；
- Codex、Antigravity、Grok CLI 的登录态本地媒体生成；
- 图生视频、视频抠像、自动选帧、Alpha WebM 和打包 MP4 的完整链路；
- Godot、Tiled、LDtk 中实际导入并运行导出资产；
- Windows 11 主验证环境中的路径、字体、视频工具和 GUI 行为。

项目的 `docs/known-limitations.md` 也说明，开发与测量主要在 Windows 11 完成，Linux、macOS 以及 Pillow 10.1 / numpy 1.26 的最低版本组合尚未由项目方完整运行。本次使用的是 Linux、Python 3.11.6、numpy 2.4.4、Pillow 13.0.0、scipy 1.17.1、pytest 9.2.0 和 resvg-py 0.5.0，只能证明这组环境下的抽样路径可用。

## 6. 实用判断：它适合放在哪个环节

ASF 最适合已经使用 Agent 做游戏原型、并且开始遇到素材工程问题的人。它的价值不在“一键生成神图”，而在把以下环节显式化：

- 用 JSON Schema 约束素材契约；
- 用安装 manifest 和 SHA256 管理技能文件；
- 用测试覆盖导出、动画、锚点、调色板和地图逻辑；
- 用 QA 报告拦截透明边缘、尺寸、帧和哈希问题；
- 用引擎导出脚本连接后续游戏开发流程。

它不适合只需要单张插画的用户，也不适合期待完全无人审查的商业成品团队。MIT 许可证覆盖的是代码；仓库图片、示例角色、第三方素材以及外部模型生成结果的版权和商用条款仍需逐项核对。

如果你想低风险试跑，建议顺序是：先隔离安装到临时目录，再运行 `test_install_skills.py` 和 `test_codeart2d_pixelspec.py`，然后用自带史莱姆示例生成一份带 manifest 的素材包。确认本地处理链路正常后，再配置媒体供应商或接入真实 Agent 目录。

项目地址：https://github.com/0x0funky/agent-sprite-forge

#人工智能 #AI编程 #游戏开发 #像素画 #开源项目
