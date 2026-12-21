---
title: "不用视频模型也能做定格动画？lemo-animi让Codex逐格拍摄"
author: "jk"
digest: "lemo-animi零生图实测：14秒占位动画跑通24fps/336帧，8风格检查与审片登记通过；liveness仍警告长空镜。附安装、生图成本、1.7GB环境和CC BY-NC商用边界。"
cover: "/root/jackssybinIndex/content-ops/lemo-animi/covers/cover-ip.jpg"
source_url: "https://github.com/lemomo-ai/lemo-animi"
theme: "phycat"
---

如果你也试过让 AI 直接生成动画，应该知道最麻烦的不是第一秒好不好看，而是后面的失控：角色突然换脸，动作跳一下，想改某个镜头却只能重新抽一次。

最近看到的 lemo-animi 走了另一条路。它不让视频模型直接画完整段，而是让 Codex 或 Claude Code 先生成角色、动作表和背景，再用代码把素材切成一格一格，合成运镜、阴影、配乐和字幕。

项目约 684 星，插件版本 0.1.5。我没有消耗付费生图额度，而是用模板自带的占位素材跑了一条 14 秒测试片。先说结论：渲染管线确实能跑，但 MP4 生成不等于成片合格，而且它的许可证不是 MIT，商用前必须看清楚。

![八种材质的官方角色横幅](/root/jackssybinIndex/content-ops/lemo-animi/media/01.jpg)

## 生图负责“像”，代码负责“动”

它有八种固定风格：黏土、纸艺、铁皮、羊毛毡、纸板箱、木偶、钩织和布偶。每种风格都有自己的提示词、光线、机位、配乐和拟音规则，不只是换一个画风关键词。

一次制作大致是：先写故事节拍和镜头表，再生成角色四视图、八格动作表、背景和道具；随后把动作表切成透明 RGBA 单元格，计算锚点，按一拍二或一拍三排列，最后加运镜、光影、转场、声音和字幕。

![从方案到审片的完整流程](/root/jackssybinIndex/content-ops/lemo-animi/media/02.png)

官方给的参考数量是：20 秒约需 10–14 张生图，40 秒约 20–26 张，60 秒约 30–38 张，2 分钟约 55–68 张。默认成片是 40 秒、1920×1080、24fps，带配乐和拟音。

这也意味着它不是低成本一键按钮。完整跑一次可能要几小时，执行几百条命令，消耗生图与模型额度。好处是每个环节都有文件，角色不对就重做素材，镜头不对就改时间表，不必整段视频重新抽。

## 我用占位素材跑了一条 14 秒片子

机器已有 ffmpeg 和 zsh，我用独立 Python 3.11 环境装了 Pillow、NumPy、OpenCV、SciPy 等依赖。没有运行完整安装器，所以约 1.4GB 的乐器采样没有下载，可选的 0.97GB 抠图模型也没有装。

初始化时我本来想测 4 秒，脚本直接拒绝，提示故事长度必须是 14–120 秒。改成 14 秒后成功，生成 3 个镜头、168 个 drawings 和合成脚本。`film.py lint` 也通过了。

为了在小内存服务器上验证，我只在测试副本里把分辨率改成 640×360。渲染退出码为 0，ffprobe 确认输出为 **14 秒、24fps、336 帧、640×360**，没有音轨。

![本机selfcheck抽帧，角色和背景都只是模板占位图形](/root/jackssybinIndex/content-ops/lemo-animi/media/03.jpg)

画面就是橙色色块角色和简单山坡，不是黏土企鹅。它只能证明时间线、OpenCV 合成和编码能跑，不能用来评价八种材质的真实效果，也不能冒充官方 1080p 成片。

## 检查全过，为什么仍不能交付

我还验证了八项风格检查、sheet8 提示词生成、selfcheck 和审片台登记。八种风格全部通过，提示词能正常生成；selfcheck 退出码为 0，报告没有过暗帧，并生成了每 0.5 秒的抽帧检查图；review 页面和 WebM 预览也成功生成。

但 liveness 同时警告：第 2.75 秒起有约 6.83 秒画面几乎不动，第 10.50 秒起又有约 3.42 秒近乎静止。抽帧里能看到角色走出画面后的长空镜和中段停留。

所以，自动检查没报错，只说明它覆盖的项目没发现异常，不代表镜头有足够的动作和信息量。项目文档也要求继续看切镜、接触点和连续帧，不能只看绿色结果。

另一个细节是，内置占位角色没有全部被登记为缺图。这次 MP4 直接写到了 `out/`，文件名也没有出现我预期的 `-draft`。因此看到 `out/` 里有视频，先别急着当成正式交付，要核对 `src/`、生图清单和制作日志。这里只记录我遇到的模板行为，不直接定性成项目 bug。

![实测结果和三个注意事项](/root/jackssybinIndex/content-ops/lemo-animi/media/04.png)

审片台的「提交意见 → Agent 修改 → 第二版」我没有完整跑，只验证了视频登记。最长 30 分钟的等待和真实修改不在这次结果里。

## 怎么安装，第一次要准备什么

需要 macOS 或 Linux、ffmpeg、Python 3.11–3.13 或 uv。Claude Code 还需要 zsh；如果让它调用本机 Codex 生图，也要提前装好并登录 Codex。

Codex 安装：

```bash
codex plugin marketplace add lemomo-ai/lemo-animi
codex plugin add lemo-animi@lemomo-ai
```

Claude Code 在对话里输入：

```text
/plugin install lemo-animi --marketplace lemomo-ai/lemo-animi
```

然后 `/reload-plugins` 或新开会话。官方建议做片时使用 auto 模式，因为命令很多，但这不等于完全跳过权限确认。

第一次正式做片还要下载约 **1.7GB** 的 Python 环境和乐器采样，默认放在 `~/lemo-animi-env`。采样支持断点续传。之后就可以说：

```text
做一支 40 秒的黏土定格动画：小企鹅学做煎饼。
```

它会先检查环境，再一次性问清风格、故事、时长、画幅、旁白和片头片尾。想先试水，可以选 20 秒，并减少旁白和角色预览。

Claude 本身不画图，默认借助本机 Codex，也能配置实验性的自定义生图脚本。官方明确说其他模型没有针对这些风格充分调过。旁白使用微软 Edge 在线语音，文字会发送到微软服务；不需要时可以不加旁白。

## 许可证不是 MIT，接单前务必看

这个项目采用 **CC BY-NC 4.0**，不是常见的宽松开源协议。

非商用分享和改编需要署名。个人创作者过去 12 个月自媒体收入不超过 5 万元人民币，或收入主要不是人民币时按 7000 美元门槛，可以在自己的账号发布变现影片，但仍要署名。

广告、客户接单和产品推广不在这个个人豁免里，需要商用授权。第三方字体、乐器采样和语音服务也各有条款。以上只是帮助阅读的摘要，具体以仓库 LICENSE 原文为准；商业项目不要只凭「非商用」三个字做判断。

![官方中文审片台示例](/root/jackssybinIndex/content-ops/lemo-animi/media/05.jpg)

## 谁适合试，谁先等等

它适合已经有 Codex 或生图通道、喜欢定格风格，并且愿意花时间检查和修改的创作者，也适合研究如何把复杂生成任务拆成可验证文件的 Agent 开发者。

如果你想完全免费、离线、一键出片，或者需要商业接单但还没解决授权，又只有 Windows 且没有 WSL/Linux，建议先等等。真实角色一致性、完整配乐、1080p 成片、意见回改和 macOS/Windows 安装，这次都没有复现。

我最认可的是它把「做动画」拆成了可以重生、可以检查、可以按时间码修改的工序。但这也意味着，它不是更神奇的一键按钮，而是一套需要耐心操作的小型制片流程。

点击文末「**阅读原文**」可直达项目，下面也有纯文本地址。

https://github.com/lemomo-ai/lemo-animi

我是 jk，一个只信「自己跑过」的开源/AI 工具实测派。
每次帮你筛一个能真正省钱、省时间的开源项目，坑我先替你踩。

觉得有用，点个「在看」并**星标**公众号，下次更新不迷路。
点击「**阅读原文**」直达项目 GitHub，下面也有纯文本地址：
https://github.com/lemomo-ai/lemo-animi

相关阅读：
- [用了三个月 Claude Code，我终于装上了 ADHD 输出模式](https://mp.weixin.qq.com/s/pvpTovUEWocgSWsRlcXHbA)
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [受够了 AI 画的“圆角方块垃圾图”？这个 3.1 万 star 的 Skill 让它出图第一次像设计师做的](https://mp.weixin.qq.com/s/zrdPmMWlXDrhVmPbWByLXQ)
- [用了 Claude Code 半年后，我换成了这个完全开源的终端编码 Agent](https://mp.weixin.qq.com/s/_2gkNg1fECDEM62GNbTy9w)
- [DeepSeek官方出了22份接入指南，覆盖Claude Code到Copilot，配置只要3分钟](https://mp.weixin.qq.com/s/4lZbySSLYj2aj-y-DIV7ZA)

> 实测声明：独立 Python 3.11 环境，未调用付费生图模型，未下载完整乐器采样和抠图模型。14 秒测试片使用模板占位素材，仅验证 640×360 管线；8 风格检查、提示词、selfcheck 与 review 登记通过，但 liveness 有两段静止警告。官方角色、流程和审片图来自仓库，非本次生成。未验证完整成片、配乐旁白和审片回改。
