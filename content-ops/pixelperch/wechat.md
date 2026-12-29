---
title: "Windows顶栏塞满图标？PixelPerch把启动器剪贴板和Dock收进3MB"
author: "jk"
digest: "PixelPerch v1.4.0 实测核验：2099星MIT Rust桌面工具，安装包SHA256与更新清单一致，便携包仅1.5MB；Linux无法运行Windows GUI，附安装、哈希、隐私和验收清单。"
cover: /root/jackssybinIndex/content-ops/pixelperch/covers/cover-pixelperch.jpg
source_url: https://github.com/Rover1218/PixelPerch
theme: phycat
---

早上开机后，右下角托盘挤着微信、输入法、云盘、截图和显卡图标；想搜个文件要开启动器，复制过的链接要翻剪贴板工具，切歌又得找播放器窗口，来回切换很浪费时间。Windows 桌面变乱，常常不是壁纸问题，而是任务栏、托盘、开始菜单、剪贴板、音乐控制和提醒各占一块。为了整理它们，你可能要同时装启动器、剪贴板历史、Dock、歌词工具和便签软件。

PixelPerch 想把这些动作收进屏幕顶部的一颗小药丸。鼠标移过去，它展开音乐、搜索、剪贴板、日历、便签、文件架、快速设置和任务管理器；开启 Dock 后，还能替代 Windows 任务栏。它面对的不是“好不好看”这一个问题，而是这些小工具来回切换造成的注意力碎片。

先交代边界：我这台机器是无桌面 Linux，不能替你体验 Windows 通知、毛玻璃、Dock 动画和多屏效果。我实际做的是下载 Release、核对哈希、检查压缩包、读源码并尝试编译。Windows GUI 部分没有冒充已运行。

![PixelPerch 官方音乐面板，包含封面、播放控制、音量和同步歌词](/root/jackssybinIndex/content-ops/pixelperch/images/cases/music.png)

## 先看我实测到的发布包

截至 12 月 24 日，GitHub API 显示这个仓库有 **2099 个 Star、203 个 Fork**，采用 **MIT 协议**，主语言是 Rust，最新版本为 **v1.4.0**。它在 12 月 7 日才创建，v1.4.0 第一次加入 Windows 10 和 ARM64 支持，所以新是真的新，Windows 10/ARM64 的成熟度也要谨慎看。

我下载了 x64 安装包、便携版和更新清单。安装包大小是 **2,837,504 字节**，`update.json` 里的 SHA256 与本机计算结果完全一致：

```text
b670a45898d5eb151ce22671685125fc7ecfed6b5e36475b9a1c5bceb818c7fd
```

便携版 zip 只有 **1,511,082 字节**，解开后只有一个 `pixelperch.exe`，大小同样是 2,837,504 字节。但要注意，便携版里的 exe 与安装器 SHA256 不同，不能因为长度一样就互相改名替代。

![PixelPerch 官方安装器，显示安装目录、通知权限和 Install 按钮](/root/jackssybinIndex/content-ops/pixelperch/images/cases/setup.png)

源码统计是 **203 个 Rust 文件、69,044 行、1247 个测试标记**。但我在 Linux 上跑 `cargo test` 时，项目构建脚本直接报错：

```text
error[E0455]: link kind `raw-dylib` is only supported on Windows targets
```

这说明它深度使用 Windows 链接能力，测试需要在 Windows 加 Visual Studio C++ Build Tools 的环境里跑。我不能说这 1247 个测试已经全部通过。

## 三种安装方式怎么选

**GitHub 安装版免费**，适合 x64 Windows 10/11。下载后可以先用 PowerShell 核对哈希：

```powershell
Get-FileHash .\PixelPerch-Setup.exe -Algorithm SHA256
```

由于安装包没有付费代码签名证书，Windows 可能弹出 “Windows protected your PC”。确认文件来自官方仓库且哈希一致后，再点 More info 和 Run anyway。安装时如果允许通知，会弹一次管理员授权，用来添加项目自己的证书和小型 package；拒绝后其他功能仍可用。

**便携版适合先试用**。解压后直接运行，设置保存在 exe 旁边的 `data` 文件夹，不喜欢时删除目录即可。它适合验证搜索、剪贴板和 Dock 是否符合习惯，不适合在没核对来源的情况下直接在主力办公电脑上运行。

**微软商店版一次性 1.99 美元**。README 说功能、更新和 GitHub 版相同，差价买的是微软审核、签名、更少警告和自动更新。如果设备开启 Smart App Control，或者公司策略禁止自签名证书，商店版可能是更省心的选择；企业管控设备则不要为了美化工具强行改安全策略。

## 它不是单纯的任务栏皮肤

按 `Alt+Space` 可以打开搜索，查找应用、Windows 设置、文件和系统工具，也能粘贴路径直接打开目录。没有输入时显示最近打开的 10 个项目。

音乐面板读取 Windows 系统媒体控制，浏览器、Spotify 和大多数播放器只要出现在系统媒体控件里，理论上就能被识别。它还能显示进度、音量和同步歌词，多个播放来源之间可以切换。

![PixelPerch 官方搜索面板，包含搜索框、最近文件和双列结果](/root/jackssybinIndex/content-ops/pixelperch/images/cases/search.png)

Dock 开启后可以显示固定应用、运行中应用、窗口预览、浏览器 Profile、托盘图标、电池、麦克风、时钟和通知计数。位置支持上下左右，多屏可以全部显示，也可以只显示当前屏幕的应用。

![PixelPerch 官方 Dock 截图，展示应用图标和玻璃质感任务栏](/root/jackssybinIndex/content-ops/pixelperch/images/cases/dock.png)

剪贴板历史最多保存 200 条，图片最多占 200MB。密码管理器复制的内容会加密，也可以在设置里直接排除。文件架只记录文件位置，不会把原文件搬走；拖出时可选 Copy 或 Move。日历提醒支持 “call mum 6pm”“dentist tomorrow 9:30”“tea in 5 min” 这类自然语言，也能用只读 secret link 订阅 Google Calendar、Outlook 和 Todoist。

![PixelPerch 官方剪贴板面板，展示文本、图片、链接和文件记录](/root/jackssybinIndex/content-ops/pixelperch/images/cases/clipboard.png)

## 隐私和更新机制要看清

PixelPerch 没有账号。默认数据放在：

```text
%LOCALAPPDATA%\Programs\PixelPerch\data
```

里面有 `config.toml`、`notes.json`、`reminders.json`、`search.json`、`clipboard\`、`screenshots\` 等。便携版则放在程序旁边的 `data` 目录。

它不是完全离线软件。安装版默认每小时向 GitHub 检查更新；天气组件会把地点发给 Open-Meteo；开启歌词后会把歌名和歌手发给 LRCLIB；壁纸功能会访问 Wallhaven、Picsum 或 Bing；日历订阅会每半小时读取你粘贴的 secret link。这些服务都可能看到你的 IP 地址。

更新部分有一个不错的工程细节。`src/update/offer.rs` 会同时检查版本号、文件大小、SHA256 和更新清单签名。签名文本由版本、大小和哈希组成，再用项目内置公钥验证。也就是说，攻击者只替换下载文件还不够，没有项目私钥就无法让恶意哈希通过更新清单校验。不过首次从网页下载时，仍要自己核对仓库域名和 Release 哈希。

## 上 Windows 后，建议按这份清单验收

先跑便携版，不要一上来就替换主力任务栏。第一步测试 `Alt+Space` 能否搜到常用应用、设置项和文件；第二步复制文本、图片、链接和文件，检查剪贴板历史、固定和搜索；第三步播放一首本地歌曲或打开网页视频，确认系统媒体控件和歌词识别。

接着再开启 Dock，重点看窗口预览、托盘图标、多屏位置、自动隐藏和浏览器 Profile。通知功能要单独测：如果 Windows 自身横幅和 PixelPerch 同时出现，可在系统通知设置里关闭 Windows 横幅。文件架要分别验证 Copy 和 Move，避免误把移动操作当成复制。

最后检查备份、重启和卸载。用 `Settings, Data & about, Export` 导出设置、笔记、任务和提醒；确认开机启动符合预期；退出后观察 Windows 任务栏是否恢复。商店版卸载会带走数据和截图，动手前先复制需要保留的文件。

## 适合谁，不适合谁

适合愿意用便携版先试、喜欢动态岛和玻璃 Dock、想把搜索剪贴板提醒音乐控制收进一个入口的 Windows 用户。

以下人群建议先等等：Smart App Control 强制开启或设备受企业管控的人；不能接受自签名证书加入 Trusted People 的人；已经深度依赖 Everything、PowerToys、Ditto 等工具且没有迁移需求的人；需要 macOS、Linux 或跨设备剪贴板同步的人。

README 声称常规内存占用约 15 到 40MB、下载约 3MB。我没有 Windows 进程和性能计数器，无法复现这个数字，所以它只能算官方说法，不是本篇实测成绩。

项目 GitHub 地址：https://github.com/Rover1218/PixelPerch

---

我是 jk，一个只信自己跑过的开源/AI 工具实测派。能在本机核验的我会给命令和哈希，跑不到的桌面环境也会明确标出来，不把官方截图说成自己的实测。

觉得有用，点个「在看」并**星标**公众号，下次整理 Windows 或开源效率工具时不迷路。项目地址和完整网站版教程放在「**阅读原文**」。

相关阅读：
- [30MB内存替代Chromium！这个开源Rust无头浏览器太香了](https://mp.weixin.qq.com/s/8CtFLrv-MO_ljIuRA4yJlw)
- [找了半年终于找到：全平台媒体下载神器开源了](https://mp.weixin.qq.com/s/QNmVOYyRHlwX94PDQZmlnw)
- [把 tldraw 画布焊进 Codex：Cowart 让 AI 和你共享同一块画桌](https://mp.weixin.qq.com/s/WweBc9T2c_bgcaLkF337mw)
- [用了三个月 Claude Code，我终于装上了 ADHD 输出模式](https://mp.weixin.qq.com/s/pvpTovUEWocgSWsRlcXHbA)
- [别再到处找 AI 赚钱项目了，这 5 个 GitHub 仓库才是真正的副业地图](https://mp.weixin.qq.com/s/GrcxJAVwfslAuzkB1Du_sA)
