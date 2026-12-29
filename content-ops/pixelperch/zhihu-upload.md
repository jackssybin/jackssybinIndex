# PixelPerch 实测核验：一个 Rust 动态岛和 Dock，能不能替你整理 Windows 桌面

Windows 任务栏和桌面入口的碎片化，是一个很具体的效率问题：应用启动、文件搜索、剪贴板历史、音乐控制、提醒、托盘图标和窗口切换，往往由多个软件分别负责。PixelPerch 的思路是把这些能力收进屏幕顶部的动态岛，并提供一个可替代任务栏的玻璃 Dock。

这篇文章基于 v1.4.0 的公开仓库、Release 资产、更新清单、源码和官方截图。需要先说明：本次执行环境是无桌面的 Linux，无法运行 Windows 10/11 GUI，因此没有亲自验证通知读取、毛玻璃、Dock 动画、多屏和内存占用。文中会把已核验事实与官方声明分开。

## 一、项目基本面

截至 2026 年 12 月 24 日，GitHub API 显示：

- 仓库：`Rover1218/PixelPerch`
- Star：2099
- Fork：203
- Open issues：20
- 主语言：Rust
- 许可证：MIT
- 创建时间：2026-12-07
- 最后推送：2026-12-23
- 最新版本：v1.4.0

v1.4.0 是该项目第一次支持 Windows 10 和 ARM64。README 也明确把这两个平台标为首发版本，意味着它们的稳定性仍需要更多真实设备反馈。

源码统计为 203 个 Rust 文件、69,044 行代码，仓库中有 1,247 个 `#[test]` 标记。测试标记数量只能说明测试覆盖意图，不能替代实际测试结果。

![PixelPerch 音乐面板官方截图](images/cases/music.png)

## 二、Release 包和哈希核验

我下载了 x64 安装版、x64 便携版和 `update.json`。v1.4.0 的相关资产大小如下：

| 资产 | 字节数 |
|---|---:|
| `PixelPerch-Setup.exe` | 2,837,504 |
| `PixelPerch-portable-x64.zip` | 1,511,082 |
| `PixelPerch-Setup-arm64.exe` | 2,550,272 |
| `PixelPerch-portable-arm64.zip` | 1,416,078 |
| `update.json` | 254 |

本机计算出的 `PixelPerch-Setup.exe` SHA256 为：

```text
b670a45898d5eb151ce22671685125fc7ecfed6b5e36475b9a1c5bceb818c7fd
```

`update.json` 中记录的 `sha256` 与它完全一致，文件大小也同为 2,837,504 字节。这至少说明，我下载到的安装包与项目更新清单所描述的文件一致。

便携版压缩包内只有一个 `PixelPerch/pixelperch.exe`，解压后大小也是 2,837,504 字节。不过它的 SHA256 与安装器不同：

```text
949533043c1000a5eb8d6d8445c1de03f84957a147dee76cb3cb9dd62c515deb  PixelPerch/pixelperch.exe
b670a45898d5eb151ce22671685125fc7ecfed6b5e36475b9a1c5bceb818c7fd  PixelPerch-Setup.exe
```

两者长度相同并不代表文件可以互换，普通用户应按 Release 资产名称选择安装版或便携版。

![PixelPerch 安装器官方截图](images/cases/setup.png)

## 三、Linux 上的构建边界

在 Linux 上执行 `cargo test`，依赖可以下载和编译，但项目自身的 `build.rs` 在编译构建脚本时失败：

```text
error[E0455]: link kind `raw-dylib` is only supported on Windows targets
  --> build.rs:52:33
   |
52 | #[link(name = "cabinet", kind = "raw-dylib")]
```

这不是某个单元测试断言失败，而是 Windows 专用链接属性不能用于 Linux target。按照 README，完整构建和测试需要 Windows、Rust 工具链以及 Visual Studio C++ Build Tools：

```powershell
git clone https://github.com/Rover1218/PixelPerch
cd PixelPerch
cargo test
cargo build --release
```

因此，本次没有声称 1,247 个测试全部通过，也没有给出 Windows 上的编译耗时、测试通过率或内存 benchmark。

## 四、它整合了哪些桌面能力

### 1. 搜索和启动器

`Alt+Space` 打开搜索后，可以查找应用、Windows 设置、文件和系统工具。粘贴路径并回车，可以直接打开文件或目录；没有输入时显示最近打开的 10 个项目。

这类工具的价值取决于文件索引、结果排序和快捷键是否稳定。PixelPerch 把搜索放入动态岛面板，减少了一个独立启动器，但如果你已经深度使用 Everything 的高级语法和网络盘索引，仍需在自己的文件规模上做迁移评估。

![PixelPerch 搜索面板官方截图](images/cases/search.png)

### 2. 音乐和媒体控制

音乐面板通过 Windows 系统媒体控制读取播放状态，支持进度条、音量、播放暂停、上下曲和同步歌词。多个应用同时播放时，可以切换媒体来源。

这个设计的优点是不直接对接每个音乐服务，而是依赖 Windows 媒体会话。边界也在这里：如果某个播放器没有正确接入系统媒体控件，PixelPerch 就无法识别。

### 3. Dock 和任务栏替代

开启 Taskbar 中的 Dock 后，它可以显示固定应用、运行中应用、窗口实时预览、浏览器 Profile、托盘图标、电池、麦克风、时钟和未读通知计数。Dock 支持上下左右位置，也支持多屏显示策略和自动隐藏。

README 称 PixelPerch 意外退出后 Windows 任务栏会自动恢复。这个行为属于关键容错点，但本次没有在 Windows 上通过强制结束进程复现。

![PixelPerch Dock 官方截图](images/cases/dock.png)

### 4. 剪贴板、文件架和提醒

剪贴板历史最多保存 200 条，图片最多占用 200MB。密码管理器复制的内容会加密，只有当前 Windows 账户可读取，也可以在设置中排除这类内容。

文件架保存的是文件路径而不是复制文件本身。拖出时可以选择 Copy 或 Move：前者保留原文件并继续留在架子上，后者移动文件后从架子移除。

提醒支持自然语言输入，例如 “call mum 6pm”“dentist tomorrow 9:30”“report friday 10am”“tea in 5 min”。日历面板还可以通过只读 secret link 订阅 Google Calendar、Outlook 和 Todoist，每半小时读取一次。

![PixelPerch 剪贴板面板官方截图](images/cases/clipboard.png)

## 五、隐私和数据位置

PixelPerch 不要求注册账号。默认数据目录是：

```text
%LOCALAPPDATA%\Programs\PixelPerch\data
```

便携版则把数据放在 `pixelperch.exe` 旁边的 `data` 目录。README 列出的主要数据包括：

- `config.toml`：设置
- `clipboard\`：剪贴板历史和图片
- `screenshots\`：截图
- `search.json`：最近打开项目
- `notes.json`：便签
- `reminders.json`：提醒
- `shelf.json`：文件架路径
- `calendars.json`：加密后的日历订阅链接
- `screentime.json`：应用使用时长

它不是完全离线运行。安装版默认每小时检查 GitHub 更新；天气组件访问 Open-Meteo；开启同步歌词后会向 LRCLIB 发送歌名和歌手；壁纸功能访问 Wallhaven、Picsum 或 Bing；日历订阅会定期访问用户提供的 secret link。这些服务都可能记录请求来源 IP。

备份导出包含设置、笔记、任务和提醒，但不包含剪贴板历史、屏幕时间和日历链接。备份文件应被视为可读的敏感数据，而不是加密备份。

## 六、更新签名机制

`src/update/offer.rs` 中的更新校验不是只比较版本号。更新清单包含版本、大小和 SHA256，客户端会检查：

1. 新版本号是否高于当前版本；
2. 下载文件长度是否等于清单中的 `size`；
3. 文件 SHA256 是否等于清单中的 `sha256`；
4. 清单签名是否能由项目内置公钥验证。

签名文本由版本、大小和哈希组成。即使下载文件被替换，只要攻击者没有项目私钥，就无法让篡改后的哈希通过更新清单签名。这个设计能保护应用内更新通道，但首次下载仍依赖用户核对 GitHub 域名、Release 资产和哈希。

## 七、安装版、便携版和商店版

GitHub 安装版免费，适合愿意处理 SmartScreen 提示的用户。安装时如果启用岛内通知，会请求一次管理员权限，用于安装项目自己的证书和小型 package。README 称对应私钥在签署 package 后已销毁，卸载会移除证书和 package；这一点需要在真实 Windows 证书管理器和卸载流程中验证。

便携版适合试用，数据位于程序旁的 `data` 目录，删除目录即可清理大部分内容。微软商店版售价 1.99 美元，功能与 GitHub 版相同，主要购买的是微软审核、签名、自动更新和更少的系统警告。

如果开启了 Smart App Control，或者设备由企业策略管控，未签名安装器可能被直接阻止。此时不应为了桌面美化降低系统安全策略。

## 八、适用判断

更适合试用 PixelPerch 的用户：

- 使用 Windows 11，或 Windows 10 2004 以上版本；
- 希望用一个入口整合搜索、剪贴板、提醒、音乐和文件架；
- 能理解未付费代码签名带来的系统提示；
- 愿意先用便携版在非主力环境验证；
- 重视本地数据目录和较清晰的联网说明。

建议谨慎等待的用户：

- Smart App Control 强制开启或使用企业管控设备；
- 不接受把自签名证书加入 Trusted People；
- 已深度使用 Everything、PowerToys、Ditto 等工具，迁移收益不明确；
- 需要 macOS、Linux 或跨设备剪贴板同步；
- 把多屏 Dock、通知稳定性、ARM64 兼容和长期后台内存视为硬指标。

README 声称应用通常占用 15 到 40MB 内存，下载约 3MB。由于本次没有 Windows 运行环境，这两个数字只能作为官方声明，不能当作本机实测结论。

如果要在 Windows 上做完整验收，建议按“便携版搜索和剪贴板 → 音乐媒体控制 → 通知权限 → Dock 与多屏 → 文件架 Copy/Move → 提醒和日历 → 备份恢复 → 重启与卸载”的顺序检查。确认稳定后，再决定使用 GitHub 安装版还是商店版。

项目地址：https://github.com/Rover1218/PixelPerch

#Windows #开源软件 #效率工具 #Rust #桌面美化
