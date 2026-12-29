---
title: "Windows顶栏塞满图标？PixelPerch把启动器剪贴板和Dock收进3MB"
date: 2026-12-24T20:28:00+08:00
slug: pixelperch
description: "在无桌面 Linux 上实测核验 2099 星 MIT Rust 项目 PixelPerch v1.4.0：下载 Setup.exe 与 update.json，SHA256 完全匹配；便携 zip 仅 1,511,082 字节，内含一个 2,837,504 字节 pixelperch.exe；源码 203 个 Rust 文件、69,044 行、1247 个测试标记。cargo test 在 Linux 被 raw-dylib 仅支持 Windows target 阻断，因此 Windows GUI、通知权限、Dock、歌词和内存占用未在本机复现。文章给出安装、哈希核对、安装版/便携版/商店版差异、隐私联网边界、数据目录、卸载与适用人群。"
keywords: ["PixelPerch", "Windows 美化", "动态岛", "Dock", "Rust", "启动器", "剪贴板历史", "开源"]
categories: ["开源实测"]
tags: ["Windows", "效率工具", "开源", "Rust", "桌面美化"]
cover: "/images/pixelperch/music.png"
---

Windows 桌面最容易变乱的地方，通常不是壁纸，而是任务栏和顶栏附近：开始菜单、搜索框、后台图标、剪贴板、音乐控制、待办提醒和一堆最小化窗口分散在不同位置。想整理，往往要同时装启动器、剪贴板工具、Dock、音乐歌词插件和日历提醒软件。

PixelPerch 想把这些动作收进屏幕顶部的一颗小药丸。鼠标移过去，它展开音乐、搜索、剪贴板、日历、便签、文件架、快速设置、任务管理器等面板；开启 Dock 后，还可以替代 Windows 任务栏。

我这次没有 Windows 10/11 桌面环境，不能替你体验通知读取、毛玻璃、Dock 动画和多屏行为。所以本文只做我能在 Linux 无头机上完成的核验：读源码和文档、下载 Release、核对哈希、检查压缩包结构、尝试编译测试，并把无法复现的部分明确标出来。

![PixelPerch 官方音乐面板截图，展示专辑封面、播放控制、音量和同步歌词](/images/pixelperch/music.png)

*这张图来自项目仓库 `docs/pictures/music.png`。README 说明这些界面图由应用自身用虚构内容绘制，不是我在 Windows 上运行后的截图。*

## 一、项目基本盘：很新，但功能密度高

核验时，GitHub API 返回的数据是：

- 仓库：`Rover1218/PixelPerch`
- Star：**2099**
- Fork：**203**
- Open issues：**20**
- 主语言：Rust
- 许可证：**MIT**
- 仓库创建时间：**2026-12-07**
- 最后推送：**2026-12-23**
- 最新版本：**v1.4.0**

这个项目非常年轻，12 月 7 日才创建，但 Release 和功能文档已经相当完整。v1.4.0 还是它第一次正式支持 Windows 10 和 ARM64。README 也直接提醒，这两个平台属于首个版本，遇到问题应去 GitHub Issues 反馈。

源码规模方面，我在浅克隆中统计到：

```text
Rust 文件：203 个
Rust 行数：69,044 行
#[test] 标记：1,247 个
```

测试标记多，不等于我已经跑过这些测试。实际情况是，在 Linux 上执行 `cargo test` 后，依赖编译到项目自身的 `build.rs` 时失败：

```text
error[E0455]: link kind `raw-dylib` is only supported on Windows targets
  --> build.rs:52:33
   |
52 | #[link(name = "cabinet", kind = "raw-dylib")]
```

这不是某个业务断言失败，而是 Windows 专用链接方式不能在 Linux target 上构建。因此，本篇不能声称“1247 个测试全部通过”。它们需要在安装了 Visual Studio C++ Build Tools 的 Windows 环境，或配置完整的 Windows 交叉编译环境后运行。

## 二、下载包与哈希：我实际核对了什么

v1.4.0 的 Release 资产包括：

| 资产 | 字节数 | 适用对象 |
|---|---:|---|
| `PixelPerch-Setup.exe` | 2,837,504 | Windows 10/11 x64 安装版 |
| `PixelPerch-portable-x64.zip` | 1,511,082 | x64 便携版 |
| `PixelPerch-Setup-arm64.exe` | 2,550,272 | ARM64 安装版 |
| `PixelPerch-portable-arm64.zip` | 1,416,078 | ARM64 便携版 |
| `update.json` / `update-arm64.json` | 254 | 更新信息和签名 |

我下载了 x64 安装包、x64 便携包和 `update.json`。安装器的 SHA256 是：

```text
b670a45898d5eb151ce22671685125fc7ecfed6b5e36475b9a1c5bceb818c7fd
```

而 Release 附带的 `update.json` 中写着同一个哈希：

```json
{
  "version": "1.4.0",
  "size": 2837504,
  "sha256": "b670a45898d5eb151ce22671685125fc7ecfed6b5e36475b9a1c5bceb818c7fd"
}
```

`sha256sum` 的实测结果与它完全一致。这能证明我下载到的安装包和项目 Release 更新清单记录的文件一致，但它不是第三方代码审计，也不能证明作者没有在开发机或发布流程中被攻破。

便携版压缩包解开后只有一个文件：

```text
PixelPerch/pixelperch.exe    2,837,504 bytes
```

注意一个容易误判的细节：便携包内的 `pixelperch.exe` 与 `PixelPerch-Setup.exe` 长度相同，但 SHA256 不同。

```text
949533043c1000a5eb8d6d8445c1de03f84957a147dee76cb3cb9dd62c515deb  PixelPerch/pixelperch.exe
b670a45898d5eb151ce22671685125fc7ecfed6b5e36475b9a1c5bceb818c7fd  PixelPerch-Setup.exe
```

所以不能因为两者字节数一样，就把其中一个改名后当成另一个使用。README 的构建说明提到，`target\release\pixelperch.exe` 改名为 `PixelPerch-Setup.exe` 后可作为安装器；但 Release 资产的实际哈希说明，发布文件之间仍可能存在构建或封装差异，普通用户应直接使用对应资产。

## 三、安装版、便携版和微软商店版怎么选

![PixelPerch 官方安装器截图，显示安装目录、通知权限选项和 Install 按钮](/images/pixelperch/setup.png)

### 1. 从 GitHub 下载安装版

适合大多数 x64 Windows 10/11 用户。步骤是：

1. 打开项目 Releases 页面，下载 `PixelPerch-Setup.exe`。ARM 设备选择 `PixelPerch-Setup-arm64.exe`。
2. 如需核对，在 PowerShell 或终端运行：

```powershell
Get-FileHash .\PixelPerch-Setup.exe -Algorithm SHA256
```

3. 与 Release 页面或 `update.json` 中的 SHA256 对照。
4. 打开安装器。由于文件没有使用付费代码签名证书，Windows 可能显示 “Windows protected your PC”。确认来源和哈希无误后，点击 “More info”，再选择 “Run anyway”。
5. 选择安装目录，点击 Install。
6. 如果希望动态岛读取 Windows 通知，安装过程中会请求一次管理员权限。拒绝通知权限不会阻止搜索、剪贴板、Dock 等其他功能，之后仍可在设置里配置。

README 对通知权限的解释是：Windows 只允许属于某个 package 的应用读取通知，而 package 需要信任签名证书。PixelPerch 自带一个小 package 和项目自己的证书，把证书加入当前电脑的 “Trusted People” 需要管理员确认。项目称签名私钥在签署该 package 后已销毁，卸载时会一并移除证书和 package。这个说法来自官方文档，我没有在 Windows 证书管理器中独立复现。

如果你的电脑开启了 Smart App Control，或者设备受企业策略严格管控，未签名安装器可能直接被拦截。这种情况下不建议为了一个桌面美化工具强行修改安全策略，可以等微软商店版或先在非主力设备试用。

### 2. 便携版

下载 `PixelPerch-portable-x64.zip`，解压到任意目录后运行 `pixelperch.exe`。它的设置会保存在程序旁边的 `data` 文件夹，更新时也会原地替换文件。

便携版适合先试用，或者你希望把配置、剪贴板和便签数据放在自己明确指定的目录。不过它仍会在 Windows 中运行桌面程序，并不是“完全无痕”：系统可能保留最近运行记录、Prefetch、Defender 扫描记录等。

### 3. 微软商店版

微软商店中的 PixelPerch 标价 **1.99 美元**。README 明确说，商店版和 GitHub 免费版功能相同、更新相同，价格购买的是微软审核、签名、无警告安装和商店自动更新的便利。

如果你不愿意处理未签名提示，也希望由微软商店负责更新，可以选择商店版。若你想先验证它是否适合自己的工作流，GitHub 便携版更适合做零成本试用。

## 四、它具体能整理哪些桌面动作

![PixelPerch 官方搜索面板截图，显示搜索框、最近文件和双列结果](/images/pixelperch/search.png)

### 搜索和启动

默认快捷键 `Alt+Space` 打开搜索。它可以查找应用、Windows 设置、文件，也能识别设备管理器这类系统工具。打开的应用会被切到前台；粘贴路径后回车，可以打开对应文件或文件夹。没有输入内容时，会显示最近打开的 10 个项目。

这类功能的关键不是“能搜索”，而是它能否替代你已有的 PowerToys Run、Listary、Everything 或启动器。PixelPerch 把搜索结果和其他面板放进同一个入口，少装一个常驻工具；但如果你已经深度使用 Everything 的语法、预览和网络盘索引，迁移价值需要自己在真实文件库上验证。

### 音乐控制和歌词

音乐面板读取 Windows 系统媒体控制。浏览器、Spotify 和大多数播放器只要出现在系统媒体控件里，理论上就能被 PixelPerch 识别。它提供进度条、音量、播放控制和同步歌词；多个应用同时播放时，可以通过小圆点切换来源。

![PixelPerch 官方 Dock 截图，展示固定应用、运行中应用和玻璃 Dock](/images/pixelperch/dock.png)

### Dock 和任务栏替代

在设置的 Taskbar 区域开启 Dock 后，它可以显示固定应用、运行中应用、窗口实时预览、浏览器 Profile 按钮、托盘图标、电池、麦克风、时钟和未读通知计数。Dock 可以放在屏幕底部、顶部、左侧或右侧，也可以在多屏上选择全部显示或只显示当前屏幕的应用。

它还支持把文件拖到应用图标上打开，右键应用查看 Jump List 和最近项目。如果 PixelPerch 意外退出，README 称 Windows 任务栏会自动恢复。这个恢复机制我没有在 Windows 上制造崩溃来验证。

![PixelPerch 官方剪贴板面板截图，展示复制历史、固定、搜索和拖出操作](/images/pixelperch/clipboard.png)

### 剪贴板、文件架和提醒

剪贴板历史最多保存 200 条，图片最多占用 200MB。密码管理器复制的内容会加密，只有当前 Windows 账户能读取；你也可以在设置里直接排除这类内容。

文件架不是把文件复制到 PixelPerch，而是记住文件位置。拖入时可以选择 Copy 或 Move：Copy 类似复制粘贴，原文件保留并继续留在架子上；Move 类似剪切粘贴，文件移动到新目录后从架子移除。

日历提醒支持自然语言，例如：

```text
call mum 6pm
dentist tomorrow 9:30
report friday 10am
tea in 5 min
```

它还能通过只读 secret link 订阅 Google Calendar、Outlook 或 Todoist，每半小时读取一次事件。项目不要求 OAuth 登录，但 secret link 本身等同于访问权限，粘贴前应确认链接来源，备份文件也要妥善保存。

## 五、隐私、联网和本地数据边界

PixelPerch 不需要账号。README 列出的联网行为比较克制，但仍要说清楚：

- GitHub：只有安装版默认每小时检查一次新版本，请求最新版本信息。
- Open-Meteo：只有使用天气组件并输入地点时，才会发送地点。
- Wallhaven、Picsum、Bing：浏览壁纸分区或开启每日壁纸时访问。
- LRCLIB：默认关闭；开启同步歌词后，会发送歌曲名和歌手。
- Google Calendar、Outlook、Todoist：粘贴订阅链接后，每半小时读取一次日历。
- Google：只有主动选择 “Search the web for …” 时，才会把搜索词发送给 Google。

和所有网络请求一样，这些服务能看到你的 IP 地址。它不是完全离线软件，只是没有账号体系和统一埋点。

本地数据默认位于：

```text
%LOCALAPPDATA%\Programs\PixelPerch\data
```

便携版则位于 `pixelperch.exe` 旁边的 `data` 文件夹。主要文件包括：

- `config.toml`：设置
- `clipboard\`：剪贴板历史和图片
- `screenshots\`：截图
- `search.json`：最近打开项目
- `notes.json`：便签
- `reminders.json`：提醒
- `shelf.json`：文件架记录的路径
- `calendars.json`：加密后的日历订阅链接
- `screentime.json`：应用使用时长

备份功能会导出设置、笔记、任务和提醒，但不包含剪贴板历史、屏幕使用时间和日历链接。导出的备份文件任何人拿到都可能读取其中笔记，不能当成加密保险柜。

## 六、更新机制里值得看的工程细节

PixelPerch 的更新不是简单下载一个 exe 就覆盖。`src/update/offer.rs` 中可以看到，更新提议至少检查三项：

1. 版本号是否比当前版本新；
2. 下载文件长度是否等于清单中的 `size`；
3. 文件 SHA256 是否等于清单中的 `sha256`；
4. 更新清单文本的签名是否能被项目内置公钥验证。

它的签名文本由版本、大小和 SHA256 组成：

```text
PixelPerch update
<version>
<size>
<sha256>
```

这比只比较版本号可靠。即便攻击者替换了下载文件，没有项目私钥，也无法让带有恶意哈希的更新清单通过签名验证。不过，这套机制保护的是应用内更新通道；用户从网页下载首次安装包时，仍应自行核对 Release 哈希，并确认 GitHub 仓库和 Release 域名没有进错。

## 七、适合谁，谁先等等

适合现在试用的人：

- 主力系统是 Windows 11，或愿意在 Windows 10 2004 以上版本尝鲜；
- 喜欢动态岛、玻璃 Dock、统一搜索和剪贴板历史；
- 能理解未付费代码签名带来的 SmartScreen 提示；
- 愿意先用便携版或非主力设备验证；
- 重视本地数据目录、无账号和较清楚的联网说明。

建议先等等的人：

- 企业管控设备或 Smart App Control 强制拦截的用户；
- 无法接受自签名证书加入 Trusted People 的用户；
- 已经深度依赖 Everything、PowerToys、Ditto、uTools 等工具且没有迁移需求的人；
- 需要 macOS、Linux 或跨设备同步剪贴板的人；
- 把内存占用、通知稳定性、多屏 Dock、ARM64 兼容性视为硬指标的人。

README 声称应用通常占用 **15 到 40MB 内存**，下载约 3MB，关闭动态岛后会尽快归还内存。这些数字来自官方文档，我在 Linux 无头机上没有 Windows 进程，无法用任务管理器、PerfMon 或 RAMMap 复现，因此不能把它写成实测成绩。

## 八、如果你要在 Windows 上完成真正验收

建议按下面顺序做：

1. 先下载便携版，核对哈希后解压到临时目录。
2. 运行 `pixelperch.exe`，先不开启 Dock，测试 `Alt+Space` 搜索、剪贴板、便签和音乐面板。
3. 在 Windows 设置中确认通知权限；若通知重复，按 README 关闭 Windows 自身的通知横幅。
4. 开启 Dock，观察开始菜单、托盘、多屏、窗口预览、浏览器 Profile 和自动隐藏是否符合习惯。
5. 测试提醒、文件架 Copy/Move、文件预览和截图转换。
6. 用 `Settings, Data & about, Export` 导出备份，确认备份文件生成；再检查 `data` 目录中的配置和历史。
7. 测试重启后是否自动启动，以及退出后 Windows 任务栏是否恢复。
8. 最后再决定使用 GitHub 安装版还是微软商店版。若要卸载，先导出需要保留的数据，再通过 Windows Apps 卸载；商店版会带走数据和截图，需要提前复制。

## 九、结论

PixelPerch 的吸引力不是“又一个 Windows 皮肤”，而是它把桌面入口、临时数据、提醒、媒体控制和 Dock 收进一个约 3MB 的 Rust 程序，并且文档对联网、数据位置、更新签名和卸载路径写得比较坦白。

但它的边界也同样明显：这是一个深度绑定 Windows 桌面能力的项目。Linux 上的源码阅读、Release 哈希和 `cargo test` 阻断只能证明发布包与更新清单一致、代码规模和测试标记真实存在，不能替代 Windows 实机体验。

如果你本来就觉得任务栏、剪贴板和启动器分成太多工具，PixelPerch 值得用便携版试一个下午。如果你对证书、Smart App Control 或企业安全策略敏感，或者核心工作流已经被现有工具锁住，就不必急着把主力桌面交给一个 12 月才创建、Windows 10/ARM64 仍属首发支持的项目。

项目地址：<https://github.com/Rover1218/PixelPerch>
