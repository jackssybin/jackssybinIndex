from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

OUT = Path('/root/jackssybinIndex/static/images/pixelperch')
OUT.mkdir(parents=True, exist_ok=True)
FONT_REG = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FONT_BOLD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'

def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

def rounded(d, box, r, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

# 1. Evidence card, 1600x900
im = Image.new('RGB', (1600, 900), '#eef6f4')
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1600, 18], fill='#10b981')
d.text((70, 52), 'PixelPerch 实测核验卡', font=font(54, True), fill='#12312d')
d.text((72, 126), 'Linux 无头机静态/Release 核验 · 不冒充 Windows GUI 实跑', font=font(27), fill='#4b635e')

cards = [
    ('2.84 MB', 'Setup.exe 实测字节数', '#0f766e'),
    ('SHA256 一致', '下载包与 update.json 相同', '#047857'),
    ('203 个 / 69,044 行', 'Rust 源文件与源码行数', '#0369a1'),
    ('1,247 个', '仓库内 #[test] 测试标记', '#7c3aed'),
]
x = 70
for big, small, color in cards:
    rounded(d, (x, 190, x+345, 350), 26, 'white', '#d7e7e2', 2)
    d.text((x+28, 222), big, font=font(42, True), fill=color)
    # wrap small manually
    d.text((x+28, 292), small, font=font(24), fill='#3f5550')
    x += 365

rounded(d, (70, 395, 1530, 760), 30, '#ffffff', '#d7e7e2', 2)
d.text((105, 425), '我实际验证了什么', font=font(34, True), fill='#12312d')
rows = [
    ('Release 包', 'v1.4.0：Setup 2,837,504 bytes；便携 zip 1,548,685 bytes，内只有 pixelperch.exe。'),
    ('哈希链路', 'update.json 的 SHA256 与本机下载的 Setup.exe 完全一致；便携 exe 与 Setup 哈希不同，不能混为同一文件。'),
    ('构建边界', 'cargo test 在 Linux 被 build.rs 的 raw-dylib 阻断：link kind `raw-dylib` is only supported on Windows targets。'),
    ('运行边界', '官方截图由应用自身渲染虚构内容；本篇未在 Windows 10/11 桌面实跑，内存、通知、Dock 与歌词体验均未复现。'),
]
y = 485
for title, text in rows:
    d.ellipse((108, y+9, 124, y+25), fill='#10b981')
    d.text((145, y), title, font=font(27, True), fill='#0f766e')
    # simple wrap by char count
    maxchars = 58
    line = ''
    yy = y+42
    for ch in text:
        line += ch
        if len(line) >= maxchars and ch in '；，、 ）':
            d.text((145, yy), line, font=font(24), fill='#334844')
            yy += 34
            line = ''
    if line:
        d.text((145, yy), line, font=font(24), fill='#334844')
    y = yy + 58

d.text((72, 815), '证据来源：GitHub Release API、下载文件 sha256sum/unzip、本地 cargo test、src 源码统计', font=font(22), fill='#6b7f7a')
im.save(OUT/'evidence-card.jpg', quality=90)

# 2. Architecture / boundary diagram, 1600x1000
im = Image.new('RGB', (1600, 1000), '#f3f7fb')
d = ImageDraw.Draw(im)
d.text((70, 52), '一个小岛，收纳哪些 Windows 桌面动作', font=font(48, True), fill='#10233f')
d.text((72, 120), '按 README 与源码目录整理；本地数据/网络访问边界均来自项目文档', font=font(25), fill='#516173')

# central island
rounded(d, (610, 205, 990, 305), 50, '#111827')
d.rounded_rectangle((925, 242, 950, 267), 12, fill='#22d3ee')
d.text((660, 235), 'PixelPerch 动态岛', font=font(34, True), fill='white')

left = [
    ('即时信息', '时钟 / 音乐歌词 / 通知计数'),
    ('快速输入', 'Alt+Space 搜索应用、设置、文件'),
    ('临时收纳', '文件架、剪贴板历史、便签'),
]
right = [
    ('桌面控制', '音量、亮度、Wi-Fi、蓝牙'),
    ('日历提醒', '自然语言时间与外部日历只读订阅'),
    ('Dock 替代', '固定/运行应用、托盘、窗口预览'),
]
y=210
for title,text in left:
    rounded(d,(70,y,520,y+118),24,'white','#d8e4f0',2)
    d.text((100,y+22),title,font=font(29,True),fill='#1d4ed8')
    d.text((100,y+68),text,font=font(22),fill='#42546a')
    d.line((520,y+59,610,255),fill='#93c5fd',width=4)
    y+=145
y=210
for title,text in right:
    rounded(d,(1080,y,1530,y+118),24,'white','#d8e4f0',2)
    d.text((1110,y+22),title,font=font(29,True),fill='#0f766e')
    d.text((1110,y+68),text,font=font(22),fill='#42546a')
    d.line((990,255,1080,y+59),fill='#5eead4',width=4)
    y+=145

rounded(d,(150,700,760,890),26,'#ecfdf5','#a7f3d0',2)
d.text((185,725),'默认本地数据',font=font(32,True),fill='#047857')
for i,t in enumerate(['config.toml：设置','notes / reminders / search：JSON','clipboard：最多 200 条或 200MB','便携版数据在 exe 旁 data 文件夹']):
    d.text((185,775+i*28),'· '+t,font=font(22),fill='#285246')

rounded(d,(840,700,1450,890),26,'#fff7ed','#fed7aa',2)
d.text((875,725),'会联网的功能（非全时上传）',font=font(30,True),fill='#c2410c')
for i,t in enumerate(['GitHub：Setup 版每小时检查更新','Open-Meteo：主动使用天气组件','LRCLIB：开启同步歌词后发送歌名/歌手','日历订阅：每 30 分钟读取 secret 链接']):
    d.text((875,775+i*28),'· '+t,font=font(21),fill='#6b3f1d')

d.text((70,930),'注意：项目不是 Windows 系统组件，通知读取、证书信任、开机启动与 Smart App Control 拦截都需要在真实 Windows 上确认。',font=font(23),fill='#64748b')
im.save(OUT/'mechanism-boundary.jpg', quality=90)
print('generated', [p.name for p in OUT.glob('*.jpg')])
