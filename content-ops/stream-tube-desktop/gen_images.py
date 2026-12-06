#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stream-Tube-Desktop 六张配图 — Rust 铁锈工程风（深色碳黑），1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#16181d"; CARD="#1f232b"; RUST="#ce422b"; GREEN="#57b86b"; AMBER="#e8a33d"; BLUE="#5aa7e0"; PURPLE="#9d7bff"; TEXT="#e8eaed"; MUTED="#8b929e"; LINE="#2c313a"; RED="#e5484d"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,7],fill=RUST); d.rectangle([0,7,W//3,7],fill=AMBER)
    return img,d
def title(d,k,t,sub=None):
    d.text((60,40),k,font=F(21),fill=RUST)
    d.text((60,76),t,font=F(30),fill=TEXT)
    if sub: d.text((60,128),sub,font=F(18,False),fill=MUTED)
    d.line([60,172,W-60,172],fill=LINE,width=2)
def footer(d,n):
    d.text((60,H-38),"Stream-Tube-Desktop · 无头服务器真实 cargo build/test，数据来自编译器与 ldd/strings",font=F(14,False),fill=MUTED)
    d.text((W-104,H-42),f"{n:02d} / 06",font=F(19),fill=RUST)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def term(d,b,lines):
    card(d,b,outline=LINE)
    x0,y0,x1,y1=b
    d.rounded_rectangle([x0,y0,x1,y0+34],radius=14,fill="#262b34"); d.rectangle([x0,y0+18,x1,y0+34],fill="#262b34")
    for i,c in enumerate([RED,AMBER,GREEN]): d.ellipse([x0+16+i*24,y0+12,x0+28+i*24,y0+24],fill=c)
    yy=y0+52
    for txt,c in lines:
        d.text((x0+22,yy),txt,font=F(15),fill=c); yy+=28
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"POSITIONING · 三种 YouTube 客户端路线","两周 2.3k 星：用 Rust 重写一个原生客户端","不是 Electron 套壳，也不是每周失效的网页前端")
    cols=[("Electron 套壳",MUTED,["内嵌 Chromium，内存占用高","本质还是浏览器+网页","广告拦截靠插件、易被破","安装包大、启动慢"]),
          ("Web 前端 / Invidious",AMBER,["轻量但依赖公共实例","YouTube 改版就频繁失效","播放能力受浏览器限制","隐私靠第三方服务器中转"]),
          ("Stream Tube（Rust 原生）",RUST,["GPUI 在 GPU 上直接画 UI","libmpv 直连视频流、不加载广告","单二进制、本地 SQLite 存订阅","内置 SponsorBlock/DeArrow/RYD"])]
    x=56
    for t,c,items in cols:
        card(d,[x,214,x+372,700],outline=c,w=3)
        d.rounded_rectangle([x,214,x+372,278],radius=14,fill=c); d.rectangle([x,254,x+372,278],fill=c)
        d.text((x+16,232),t,font=F(18),fill=BG)
        yy=314
        for it in items:
            d.ellipse([x+20,yy+7,x+34,yy+21],fill=c); d.text((x+48,yy),it,font=F(15),fill=TEXT); yy+=78
        x+=396
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ENVIRONMENT · 无头小服务器的编译踩坑链","证据①③：从连 Rust 都没装到链接成功","OpenCloudOS 9.4 · 2 核 1.9G · 50G 磁盘")
    term(d,[56,206,1224,600],[
        ("$ rustup default stable            # 本机原本无 Rust，装 1.100.1",TEXT),
        ("error: yeslogic-fontconfig-sys ... pkg-config fontconfig not found",RED),
        ("$ dnf install fontconfig-devel wayland-devel libxkbcommon-devel \\",AMBER),
        ("      vulkan-loader-devel openssl-devel libzstd-devel",AMBER),
        ("error: No space left on device (os error 28)   # GPUI debug 产物 6G+，磁盘 100%",RED),
        ("# 清理 /tmp 构建、go-build、uv 缓存、target/incremental，腾出空间",GREEN),
        ("error: rust-lld: unable to find library -lxkbcommon-x11",RED),
        ("$ dnf install libxkbcommon-x11-devel   # 代码已全编译，只差最后链接",AMBER),
        ("    Finished `dev` profile [optimized + debuginfo] target(s)",GREEN),
    ])
    card(d,[56,624,1224,712],outline=GREEN)
    d.text((84,642),"四类问题全是真实环境差异：RPM 系用 dnf 不是 apt、运行库与 -devel 开发包分离、",font=F(16),fill=TEXT)
    d.text((84,676),"GPUI 依赖树庞大吃磁盘、链接库与编译库分开安装。每一步都保留了第一次失败。",font=F(16),fill=MUTED)
    footer(d,2); save(img,"02-env-pitfalls.png")

def img3():
    img,d=base()
    title(d,"E2E TASK · 无头环境能验证什么","证据②④：编译、测试、二进制三层验证","GUI 起不来，就验证能客观检查的部分")
    steps=[("① 编译链接",RUST,["cargo build --locked","67 个 Rust 文件","GPUI 全家桶+补丁 fork","产出真实可执行文件"]),
           ("② 单元测试",AMBER,["cargo test --locked","200 个测试项","覆盖 API/代理/存储/宽屏","本地 TCP 与 SQLite"]),
           ("③ 二进制核验",BLUE,["file 确认 ELF x86-64","ldd 检查动态库","strings 抠内置功能","无 not found 缺失"]),
           ("④ 功能实证",GREEN,["SponsorBlock 字符串","RYD API 端点","DeArrow branding 路径","完整设置项清单"])]
    x=56
    for i,(t,c,items) in enumerate(steps):
        card(d,[x,214,x+280,528],outline=c)
        d.text((x+16,234),t,font=F(19),fill=c)
        yy=292
        for it in items:
            d.text((x+16,yy),"· "+it,font=F(14),fill=TEXT); yy+=42
        if i<3: d.polygon([(x+286,360),(x+302,368),(x+286,376)],fill=MUTED)
        x+=302
    term(d,[56,552,1224,706],[
        ("$ file target/debug/streamtube   # ELF 64-bit LSB PIE x86-64，1.1G 含调试符号",TEXT),
        ("$ ldd streamtube | grep 'not found'   # 无输出 = 动态库全部可解析",GREEN),
    ])
    footer(d,3); save(img,"03-e2e-target.png")

def img4():
    img,d=base()
    title(d,"VERIFICATION · 200 个测试，169 过 0 挂","证据⑤：那个 flaky 测试我重跑证伪了","失败用例要定性，不能只看一次红绿")
    card(d,[56,214,612,560],outline=GREEN)
    d.text((84,236),"全量 cargo test --locked",font=F(21),fill=GREEN)
    for i,(k,v) in enumerate([("测试项总数","200"),("通过","169"),("忽略","31（平台相关）"),("重跑后失败","0"),("Rust #[test]","167 个函数"),("核心模块子集","45 过 0 失败")]):
        d.text((84,296+i*44),k,font=F(16),fill=MUTED); d.text((420,294+i*44),v,font=F(18),fill=TEXT)
    card(d,[644,214,1224,560],outline=AMBER)
    d.text((672,236),"唯一首跑失败：并发 flaky",font=F(21),fill=AMBER)
    detail=["proxy::range_prefetch_tests","真实 TCP 线程模拟 HLS 预取","断言第二个 range 请求","在首个 body 写完前发出","属并发时序竞争断言","单独连跑 3 次：全过","全量重跑：169 过 0 失败","定性：2核高负载 flaky","非功能性 bug，但值得作者加固"]
    yy=288
    for s in detail:
        d.text((672,yy),("· "+s) if not s.startswith("断言") and not s.startswith("在首") else "  "+s,font=F(15),fill=TEXT); yy+=30
    card(d,[56,584,1224,706],outline=BLUE,fill="#18222c")
    d.text((84,604),"方法：失败先隔离重跑。稳定复现才是 bug，重跑即过且根因是时序的标 flaky——",font=F(16),fill=TEXT)
    d.text((84,638),"这比简单报一句'测试全绿'更接近真实工程状态，也提示低配 CI 需要控制并发。",font=F(16),fill=BLUE)
    footer(d,4); save(img,"04-test-verification.png")

def img5():
    img,d=base()
    title(d,"ARCHITECTURE · 一套不依赖浏览器的替代栈","GPUI 画 UI，libmpv 放视频，数据全本地","每个环节都对应一个 YouTube 网页依赖的替换")
    card(d,[56,214,612,690],outline=RUST)
    d.text((84,236),"核心组件",font=F(20),fill=RUST)
    packs=["GPUI：GPU 绘制 UI（非 DOM）","libmpv：硬解 AV1/VP9/H264","rusqlite：本地订阅/历史/SQLite","rquickjs：内置解 JS 挑战","ureq：rustls HTTP 客户端","zbus：Linux MPRIS 媒体键","wayland：触摸/手势支持","vendor：打补丁的 4 个 GPUI fork"]
    for i,p in enumerate(packs):
        d.rounded_rectangle([84,290+i*48,584,328+i*48],radius=8,fill=BG,outline=LINE,width=1)
        d.text((100,298+i*48),p,font=F(15),fill=TEXT)
    card(d,[644,214,1224,690],outline=GREEN)
    d.text((672,236),"关键机制",font=F(20),fill=GREEN)
    pts=["视频流直连，广告根本不加载（非拦截）","本地订阅逐频道拉取，无需 Google 账号","SponsorBlock 按类别跳过/标记/询问","DeArrow 还原真实标题与缩略图","RYD 带回点踩数","HLS range 预取代理，暂停后能续播","aspect 黑边裁剪，类 Ultrawidify","yt-dlp 缺失时内置下载器兜底"]
    yy=286
    for s in pts:
        d.ellipse([672,yy+7,686,yy+21],fill=GREEN); d.text((700,yy),s,font=F(15),fill=TEXT); yy+=46
    footer(d,5); save(img,"05-architecture.png")

def img6():
    img,d=base()
    title(d,"EVIDENCE & LIMITS · 能验证的给二进制，不能的明说","编译测试是硬证据，播放与 GUI 留给带屏环境","不把没跑过的功能写成已验证")
    card(d,[56,214,612,700],outline=GREEN)
    d.text((84,236),"实测产出（可核验）",font=F(21),fill=GREEN)
    facts=[("ELF","streamtube 真实可执行 x86-64"),("1.1G","debug 体积（含符号，未 strip）"),("0 缺失","ldd 动态库全部可解析"),("169/200","测试通过，31 平台忽略"),("3 大插件","strings 实证内置 SB/DeArrow/RYD"),("4m19s","cargo build 冷编译耗时")]
    yy=296
    for a,b in facts:
        d.text((84,yy),a,font=F(23),fill=RUST); d.text((236,yy+5),b,font=F(14),fill=TEXT); yy+=62
    card(d,[644,214,1224,700],outline=RED)
    d.text((672,236),"边界与免责（证据⑥）",font=F(21),fill=RED)
    lim=["无头服务器无法启动 GPUI 窗口，GUI 未测","libmpv 运行时加载，本机未装、未做真实解码","YouTube 登录/反爬/真实流依赖网络账号，未测","1 个并发 flaky 测试，低配机时序敏感","项目仅两周、111 个 open issue，成熟度待观察","debug 1.1G 不代表发布体积（release LTO+strip）","Android 端 Kotlin 代码本次未编译验证","播放流畅度/功耗等体感指标无法在无头环境测"]
    yy=286
    for s in lim:
        d.text((672,yy),"· "+s,font=F(14,False),fill=TEXT); yy+=48
    footer(d,6); save(img,"06-evidence-limits.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
