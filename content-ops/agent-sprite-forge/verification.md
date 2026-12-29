# Agent Sprite Forge 隔离环境实测核验报告

- 核验时间：2026-12-29（CST）
- 仓库路径：`/root/.hermes/cache/scratch/agent-sprite-forge`
- Git 提交：`76e432ef1901038731ef4404508fe63ab9468342`（`ASF 1.1.3: eight small repairs, sent in by five people`）
- 插件版本：`.claude-plugin/plugin.json` 标注 `1.1.3`
- 主机环境：Linux `6.6.117-45.1.oc9.x86_64`，x86_64，glibc 2.38；`/usr/bin/python3.11` = Python 3.11.6
- 资源观察：内存约 1963 MB；根分区 50 GB，核验时可用约 627 MB。未克隆新仓库，未调用付费 AI / 生图 API，未修改 `~/.codex` 或 `~/.claude`。

## 1. 结论摘要

本次在 Linux 隔离目标目录中完成了可安全本地复现的路径：

1. 用 `/tmp/asf-venv` 建立虚拟环境并成功安装完整 `requirements-dev.txt`，退出码 0。
2. `tools/install_skills.py --apply --dest /tmp/asf-skills` 成功安装仓库内全部 5 个 skills，共 239 个文件、约 8.88 MB，写入安装 manifest。
3. 安装后执行 `--check --dest /tmp/asf-skills`，输出 `status: in-sync`，退出码 0。
4. 实际运行 5 个快速/相关测试文件，合计 **593 passed、0 failed、0 skipped**，全部退出码 0。
5. 使用仓库自带确定性 PixelSpec 示例 `skills/codeart2d/examples/slime.pixelspec.json`，通过本地 `render_pixelspec.py` 生成真实 PNG、预览图、sprite/contact sheet、动画 clip 和 JSON manifest 到 `/tmp/asf-artifact/slime-v1`；严格 QA 状态为 `pass`，退出码 0。
6. 用 Pillow 重新打开并校验关键 PNG：格式、模式、像素尺寸、alpha 范围、非空边界框、颜色数和 SHA-256 均已记录。

需要诚实说明：项目文档 `docs/known-limitations.md` 明确写明开发与测量主要在 Windows 11 完成，Linux、macOS 以及 Pillow 10.1 / numpy 1.26 最低版本组合尚未由项目方运行。本次结果只证明当前这台 Linux + Python 3.11 + 较新依赖的隔离环境中的抽样路径可用，不能替代项目官方的全平台/全量测试结论。

## 2. 虚拟环境与依赖

执行命令：

```bash
/usr/bin/python3.11 -m venv --system-site-packages /tmp/asf-venv
cd /root/.hermes/cache/scratch/agent-sprite-forge
/tmp/asf-venv/bin/python -m pip install -r requirements-dev.txt
```

结果：退出码 0。完整 requirements 实际包含：

- `requirements.txt`：`numpy>=1.26`、`Pillow>=10.1`、`scipy>=1.11`
- `requirements-codeart.txt`：`resvg-py>=0.5,<0.6`
- 开发依赖：`pytest>=8`、`PyYAML>=6`、`jsonschema>=4.18`

虚拟环境利用 `--system-site-packages` 复用主机已有的 numpy/Pillow/scipy/PyYAML/jsonschema，仅新安装了 `pytest 9.2.0`、`resvg-py 0.5.0` 及其少量依赖。实测导入版本：

| 依赖 | 实测版本 |
|---|---:|
| Python | 3.11.6 |
| numpy | 2.4.4 |
| Pillow | 13.0.0 |
| scipy | 1.17.1 |
| pytest | 9.2.0 |
| PyYAML | 6.0.3 |
| jsonschema | 4.26.0 |
| resvg-py | 0.5.0 |

完整安装日志：`/tmp/asf-evidence/01-venv-pip.txt`。

## 3. Skills 安装、manifest 与漂移检查

### 3.1 安装命令

```bash
cd /root/.hermes/cache/scratch/agent-sprite-forge
/tmp/asf-venv/bin/python tools/install_skills.py \
  --apply --dest /tmp/asf-skills
```

命令输出摘要：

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

退出码：0。

### 3.2 安装目录与 manifest

5 个 skill 目录：

- `/tmp/asf-skills/codeart2d`
- `/tmp/asf-skills/generate2dmap`
- `/tmp/asf-skills/generate2dmedia`
- `/tmp/asf-skills/generate2dsprite`
- `/tmp/asf-skills/video2dsprite`

Manifest：

- 路径：`/tmp/asf-skills/.agent-sprite-forge.install.json`
- Schema：`agent-sprite-forge.install.v1`
- 工具：`install_skills/1.0`
- 安装时间：`2026-12-29T14:21:37Z`
- 源提交：`76e432ef1901038731ef4404508fe63ab9468342`
- 源工作区状态：`dirty=false`
- 文件数：239
- manifest 记录字节总数：8,884,458 bytes

按 skill 统计 manifest 文件数：

| Skill | 文件数 |
|---|---:|
| codeart2d | 42 |
| generate2dmap | 87 |
| generate2dmedia | 22 |
| generate2dsprite | 53 |
| video2dsprite | 35 |

抽样复核 manifest 中前三个文件的 SHA-256 与安装后实际文件一致，均为 `True`。

### 3.3 安装后漂移检查

```bash
/tmp/asf-venv/bin/python tools/install_skills.py \
  --check --dest /tmp/asf-skills
```

输出：

```json
{"status": "in-sync", "dest": "/tmp/asf-skills", "skills": ["codeart2d", "generate2dmap", "generate2dmedia", "generate2dsprite", "video2dsprite"], "files": 239}
```

退出码：**0**。日志：`/tmp/asf-evidence/06-install-check.txt`；安装日志：`/tmp/asf-evidence/02-install-apply.txt`。

## 4. 测试实测

### 4.1 主机 pytest 插件自动加载问题与隔离处理

首次直接运行 pytest 时，pytest 在加载主机全局 `pytest11` 插件阶段退出，退出码 3：

```text
Error while loading plugin "pytest11".
.../langsmith/pytest_plugin.py
RuntimeError: no validator found for <class 'langsmith.schemas.BinaryIOLike'>,
see `arbitrary_types_allowed` in Config
```

这是主机已有 `langsmith` / `pydantic` 插件组合导致的启动期错误，发生在项目测试收集之前，不是 Agent Sprite Forge 测试断言失败。处理方式是在命令前设置 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`，禁用主机全局 pytest 插件自动加载；项目自身的 `tests/conftest.py` 仍正常生效。后续测试全部使用该隔离命令。

原始失败日志：

- `/tmp/asf-evidence/03-pytest-test_install_skills.txt`
- `/tmp/asf-evidence/03-pytest-test_contracts.txt`

### 4.2 实际通过的测试文件

统一命令形式：

```bash
cd /root/.hermes/cache/scratch/agent-sprite-forge
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /tmp/asf-venv/bin/python -m pytest \
  -q -p no:cacheprovider <test-file>
```

| 测试文件 | 退出码 | pytest 汇总 |
|---|---:|---|
| `tests/test_install_skills.py` | 0 | `10 passed in 1.45s` |
| `tests/test_contracts.py` | 0 | `448 passed in 4.50s` |
| `tests/test_engine_export.py` | 0 | `13 passed in 3.04s` |
| `tests/test_forge_core.py` | 0 | `57 passed in 5.52s` |
| `tests/test_codeart2d_pixelspec.py` | 0 | `65 passed in 6.97s` |

合计：**593 passed，0 failed，0 skipped**。

其中：

- `test_install_skills.py` 直接覆盖本次使用的安装、校验与漂移逻辑。
- `test_contracts.py` 覆盖大量 JSON 契约夹具。
- `test_engine_export.py` 覆盖本地引擎导出路径。
- `test_forge_core.py` 覆盖共享内核。
- `test_codeart2d_pixelspec.py` 覆盖本次实际运行的 PixelSpec 渲染器与示例。

完整日志：

- `/tmp/asf-evidence/04-pytest-test_install_skills.py.txt`
- `/tmp/asf-evidence/04-pytest-test_contracts.py.txt`
- `/tmp/asf-evidence/04-pytest-test_engine_export.py.txt`
- `/tmp/asf-evidence/04-pytest-test_forge_core.py.txt`
- `/tmp/asf-evidence/04-pytest-test_codeart2d_pixelspec.py.txt`

本次没有运行完整 105 个测试文件；受任务范围和低配机器约束，采用安装、契约、核心、导出和实际 PixelSpec 路径的抽样验证。因此不能把 593 项通过表述为“全量测试套件全绿”。

## 5. 确定性本地产物：PixelSpec 渲染

### 5.1 输入与命令

输入为仓库自带、无外部 AI 依赖的声明式像素规格：

- `/root/.hermes/cache/scratch/agent-sprite-forge/skills/codeart2d/examples/slime.pixelspec.json`

执行命令：

```bash
cd /root/.hermes/cache/scratch/agent-sprite-forge
/tmp/asf-venv/bin/python skills/codeart2d/scripts/render_pixelspec.py \
  --spec skills/codeart2d/examples/slime.pixelspec.json \
  --output-dir /tmp/asf-artifact/slime-v1 \
  --variants all \
  --build-clips \
  --preview-scale 6 \
  --strict-qc
```

结果：退出码 0；标准输出摘要：

```json
{
  "output": "/tmp/asf-artifact/slime-v1",
  "metadata": "/tmp/asf-artifact/slime-v1/codeart-meta.json",
  "qa": "pass",
  "variants": ["green", "blue", "red"],
  "frames": 3,
  "files": 13,
  "failed_checks": [],
  "warned_checks": [],
  "bundles": [
    "/tmp/asf-artifact/slime-v1/green/bundle",
    "/tmp/asf-artifact/slime-v1/blue/bundle",
    "/tmp/asf-artifact/slime-v1/red/bundle"
  ]
}
```

注意：命令行摘要中的 `files: 13` 是渲染器发布的核心文件计数；渲染后输出目录实际共有 **44 个文件**（含每个 variant 的 bundle 帧、review 图、clip webp、manifest 等），总大小约 280 KB。

### 5.2 产物目录

产物根目录：

- `/tmp/asf-artifact/slime-v1`

关键文件：

- 总 manifest / QA：`/tmp/asf-artifact/slime-v1/codeart-meta.json`
- 放大预览：`/tmp/asf-artifact/slime-v1/preview-x6.png`
- 绿色变体帧：
  - `/tmp/asf-artifact/slime-v1/green/frames/rest.png`
  - `/tmp/asf-artifact/slime-v1/green/frames/squash.png`
  - `/tmp/asf-artifact/slime-v1/green/frames/stretch.png`
- 绿色 sprite/contact sheet：`/tmp/asf-artifact/slime-v1/green/bundle/contact-sheet.png`
- 蓝色 sprite/contact sheet：`/tmp/asf-artifact/slime-v1/blue/bundle/contact-sheet.png`
- 红色 sprite/contact sheet：`/tmp/asf-artifact/slime-v1/red/bundle/contact-sheet.png`
- 动画 clip：
  - `/tmp/asf-artifact/slime-v1/green/bundle/clips/clip-00.webp`
  - `/tmp/asf-artifact/slime-v1/blue/bundle/clips/clip-00.webp`
  - `/tmp/asf-artifact/slime-v1/red/bundle/clips/clip-00.webp`
- 引擎/动画清单：
  - `/tmp/asf-artifact/slime-v1/green/bundle/animation-clips.json`
  - `/tmp/asf-artifact/slime-v1/blue/bundle/animation-clips.json`
  - `/tmp/asf-artifact/slime-v1/red/bundle/animation-clips.json`

### 5.3 Pillow 独立复核

`codeart-meta.json` 摘要：

- `art_source`: `code`
- `qa.status`: `pass`
- `spec_sha256`: `22c90338622025d2cfa34ca17ac5a3727c1d5735311c5f4e89df2ca4bb7f1e1a`
- `codeart-meta.json` 自身 SHA-256：`9d2a0edd35050493226c8541d17e99081ec03df6278d907c5d0c76b6ac57b0a5`

关键图片核验：

| 绝对路径 | 大小 | 尺寸/模式 | SHA-256 |
|---|---:|---|---|
| `/tmp/asf-artifact/slime-v1/preview-x6.png` | 3285 B | 576×576，RGBA | `c68290aa50cbebb576323c9daf76d27be94bf17584007a799247473e1a42fa14` |
| `/tmp/asf-artifact/slime-v1/green/bundle/contact-sheet.png` | 6808 B | 392×190，RGB | `ba0468dc410a5e965257ed9a704c20ed95f6fe37394ba39b61cc36d463138368` |
| `/tmp/asf-artifact/slime-v1/green/frames/rest.png` | 262 B | 32×32，RGBA | `057900b6790b0b0f7be0a9413d65354b0e3882516e2537d215f6006ec25c4ff7` |
| `/tmp/asf-artifact/slime-v1/green/frames/squash.png` | 239 B | 32×32，RGBA | `5a146569b785f1d23d9010ad128a76659c7fa9225ae12984d095daf0657eafa4` |
| `/tmp/asf-artifact/slime-v1/green/frames/stretch.png` | 270 B | 32×32，RGBA | `6de72fdbe330f13072c0b65401d4e2033c444a078a189cbbcbbcab6ff8b6a6b7` |
| `/tmp/asf-artifact/slime-v1/blue/bundle/contact-sheet.png` | 6776 B | 392×190，RGB | `7428e918a94dc419649b814c336cf10440d0f7eea19a00f4a63bc5227736c335` |
| `/tmp/asf-artifact/slime-v1/red/bundle/contact-sheet.png` | 6786 B | 392×190，RGB | `58d0734169c841ad1912ace4124db0c679173a76f88833aa7d49c6feea7cf630` |

Pillow 还读出单帧具有透明背景和非空像素边界框，例如 `rest.png` 的 alpha 范围为 0–255，非零 alpha bbox 为 `[5, 16, 27, 31]`，不是空白文件。完整结构化核验结果：`/tmp/asf-evidence/08-artifact-verification.json`。

## 6. 仓库规模与代码统计

统计口径：排除 `.git`、`__pycache__`、`.pytest_cache`、虚拟环境等目录；Python 行数按文本物理行统计。

- 仓库 `du -sh`：317 MB
- `.git` 目录：150 MB
- Skills 数：5
- Python 文件数：240
- Python 总行数：190,448
  - `shared/`：10,702 行
  - `skills/`：120,830 行
  - `tests/`：58,329 行
  - `tools/`：587 行
- 测试文件数：105 个 `tests/test_*.py`
- AST 静态统计 `test_` 前缀函数：2,460 个
  - 其中类内测试方法：692 个
  - 带 `@pytest.mark.parametrize` 的测试函数：150 个
  - 说明：参数化会在 pytest 运行时展开为更多用例，因此 2,460 不是 pytest 收集用例总数；本次实际运行的 5 个文件汇总为 593 项通过。

结构化统计文件：`/tmp/asf-evidence/07-repo-stats.json`。

## 7. 未验证边界与平台风险

以下内容本次明确未验证，不能写成已通过：

1. **未运行完整测试套件**：只运行了 5 个高相关文件，共 593 项；其余约 100 个测试文件、视频/媒体、Node、ffmpeg、浏览器/e2e 等路径未全部执行。
2. **未调用外部 AI 或付费媒体 API**：`generate2dmedia`、OpenAI/Gemini/FAL/BytePlus/xAI 等在线 provider 路径未做真实计费调用；仅验证了本地安装、契约和代码绘制路径。
3. **未验证视频处理链路**：没有准备真实视频素材，未测试 ffmpeg/ffprobe、视频抠像、注册、retime、matte 等端到端媒体流程。
4. **未验证浏览器交互/可玩 HTML**：本次生成了 PNG、contact sheet、WebP 动画 clip 和 JSON，但没有启动浏览器测试键盘、触屏、60 FPS、音效或游戏可玩性。
5. **未验证引擎导入结果**：运行了 `test_engine_export.py`，但没有把导出的 Godot/Tiled/LDtk 工程实际导入对应 GUI 引擎。
6. **未验证官方最低依赖矩阵**：当前环境使用 numpy 2.4.4、Pillow 13.0.0、scipy 1.17.1；项目声明的 numpy 1.26 / Pillow 10.1 最低版本组合未单独建干净环境复测。
7. **Linux 非官方已验证平台**：项目文档明确说明开发和测量在 Windows 11，Linux/macOS 尚未由项目方运行。本次 Linux 成功是实测证据，但样本范围有限。
8. **主机全局 pytest 插件污染**：首次裸跑 pytest 被主机 `langsmith` 插件阻断；通过 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` 隔离后通过。若在干净 CI 或不含该全局插件的虚拟环境中，可能无需此变量。

## 8. 可复用复现命令

```bash
set -euo pipefail

REPO=/root/.hermes/cache/scratch/agent-sprite-forge
/usr/bin/python3.11 -m venv --system-site-packages /tmp/asf-venv
cd "$REPO"
/tmp/asf-venv/bin/python -m pip install -r requirements-dev.txt

rm -rf /tmp/asf-skills /tmp/asf-artifact/slime-v1
/tmp/asf-venv/bin/python tools/install_skills.py \
  --apply --dest /tmp/asf-skills
/tmp/asf-venv/bin/python tools/install_skills.py \
  --check --dest /tmp/asf-skills

PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /tmp/asf-venv/bin/python -m pytest \
  -q -p no:cacheprovider \
  tests/test_install_skills.py \
  tests/test_contracts.py \
  tests/test_engine_export.py \
  tests/test_forge_core.py \
  tests/test_codeart2d_pixelspec.py

/tmp/asf-venv/bin/python skills/codeart2d/scripts/render_pixelspec.py \
  --spec skills/codeart2d/examples/slime.pixelspec.json \
  --output-dir /tmp/asf-artifact/slime-v1 \
  --variants all \
  --build-clips \
  --preview-scale 6 \
  --strict-qc
```

## 9. 证据文件索引

- 环境与仓库初检：`/tmp/asf-evidence/00-inspect.txt`
- 依赖安装：`/tmp/asf-evidence/01-venv-pip.txt`
- Skills 安装：`/tmp/asf-evidence/02-install-apply.txt`
- 首次 pytest 插件失败：`/tmp/asf-evidence/03-pytest-test_install_skills.txt`、`/tmp/asf-evidence/03-pytest-test_contracts.txt`
- 五个测试文件日志：`/tmp/asf-evidence/04-pytest-*.txt`
- PixelSpec 渲染日志：`/tmp/asf-evidence/05-render-slime.txt`
- 安装检查日志：`/tmp/asf-evidence/06-install-check.txt`
- 仓库统计 JSON：`/tmp/asf-evidence/07-repo-stats.json`
- 产物图片/Pillow 校验 JSON：`/tmp/asf-evidence/08-artifact-verification.json`
- 证据采集脚本：`/tmp/asf-evidence/collect_asf_evidence.py`

## 10. 最终判定

在本次限定的“无付费 AI、无外部素材、低配 Linux、隔离目录”条件下，Agent Sprite Forge 的**本地安装器、契约/核心/导出抽样测试、代码绘制 PixelSpec 渲染与 Pillow 产物核验路径真实可跑通**，并且安装漂移检查为 in-sync。该结论不外推为完整媒体 AI、视频、浏览器游戏或所有引擎导入路径已验证。
