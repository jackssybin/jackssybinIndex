#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ghost-Downloader-3 六张配图 — 深色终端质感，含真实实测数据。1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#11151c"; CARD="#1a212c"; CYAN="#39d0d8"; ORANGE="#ff7849"; GREEN="#3fb96f"; RED="#e5484d"; PURPLE="#9d7bff"
TEXT="#e8edf4"; MUTED="#8b97a7"; LINE="#2a3340"; AMBER="#e8b34a"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,6],fill=CYAN); d.rectangle([0,6,W//3,6],fill=ORANGE)
    return img,d
def title(d,k,t,sub=None):
    d.text((64,46),k,font=F(22),fill=CYAN)
    d.text((64,82),t,font=F(32),fill=TEXT)
    if sub: d.text((64,134),sub,font=F(18,False),fill=MUTED)
    d.line([64,180,W-64,180],fill=LINE,width=2)
def footer(d,n):
    d.text((64,H-40),"Ghost-Downloader-3 · 无显示器服务器本地实测，数据来自真实命令与 pytest",font=F(14,False),fill=MUTED)
    d.text((W-110,H-44),f"{n:02d} / 06",font=F(19),fill=ORANGE)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def term(d,b,lines):
    card(d,b,outline=LINE)
    x0,y0,x1,y1=b
    d.rounded_rectangle([x0,y0,x1,y0+34],radius=14,fill="#222b38"); d.rectangle([x0,y0+18,x1,y0+34],fill="#222b38")
    for i,c in enumerate([RED,AMBER,GREEN]): d.ellipse([x0+16+i*22,y0+12,x0+28+i*22,y0+24],fill=c)
    yy=y0+52
    for txt,c in lines:
        d.text((x0+22,yy),txt,font=F(16),fill=c); yy+=30
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"POSITIONING · 三类下载器的分界","22.9k 星的底气：引擎能脱离 GUI 独立测试","不是套壳，而是插件化的下载内核")
    cols=[("套壳型下载器",MUTED,["封装 yt-dlp/aria2 命令行","本体逻辑薄、难单测","协议支持取决于上游","出问题只能等上游修"]),
          ("通用 IDM 类",AMBER,["GUI 成熟、闭源为主","多协议但扩展靠官方","自动化/脚本能力弱","难以嵌入自有工作流"]),
          ("Ghost-Downloader-3",CYAN,["14 个 feature pack 插件化","HTTP/BT/M3U8/FTP/eD2k 通吃","引擎纯逻辑可离线单测","ghd CLI 走 JSON 契约可编排"])]
    x=64
    for t,c,items in cols:
        card(d,[x,222,x+368,700],outline=c,w=3)
        d.rounded_rectangle([x,222,x+368,286],radius=14,fill=c); d.rectangle([x,262,x+368,286],fill=c)
        d.text((x+16,238),t,font=F(19),fill="#11151c")
        yy=322
        for it in items:
            d.ellipse([x+22,yy+7,x+36,yy+21],fill=c); d.text((x+50,yy),it,font=F(16),fill=TEXT); yy+=76
        x+=392
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ENVIRONMENT · 无头服务器的安装踩坑链","证据①环境 / ③过程：依赖不是一次装齐的","Python 3.13 + uv + offscreen Qt")
    term(d,[64,214,1216,560],[
        ("$ python3.13 --version            # CPython 3.13.18（项目要求 >=3.13）",TEXT),
        ("$ uv venv --python 3.13 .venv     # 独立虚拟环境",GREEN),
        ("ModuleNotFoundError: No module named 'PySide6'",RED),
        ("$ uv pip install 'pyside6~=6.10.3'",TEXT),
        ("error: pyside6-fluent-widgets>=1.11.3.6  unsatisfiable on PyPI",RED),
        ("# 该定制版只在作者 git 仓库，按 pyproject 的 tool.uv.sources 安装：",AMBER),
        ("$ uv pip install 'pyside6-fluent-widgets @ git+.../PyQt-Fluent-Widgets@v1.11.3.6'",TEXT),
        ("ModuleNotFoundError: No module named 'wreq'  →  补装 wreq / libtorrent / pytest-qt",RED),
        ("$ export QT_QPA_PLATFORM=offscreen   # 无显示器也能初始化 Qt",CYAN),
    ])
    card(d,[64,584,1216,712],outline=GREEN)
    d.text((92,604),"踩坑要点：conftest.py 全局 import PySide6，即使只测下载逻辑也必须装齐 Qt；",font=F(17),fill=TEXT)
    d.text((92,640),"fluent-widgets 用 git 依赖锁版本，离线/镜像环境需提前准备。这是真实安装顺序，非理想路径。",font=F(17),fill=MUTED)
    footer(d,2); save(img,"02-env-setup.png")

def img3():
    img,d=base()
    title(d,"E2E TASK · 一个最小下载任务的完整闭环","证据②输入 / ④输出：本地服务器 → 引擎 → 落盘校验","全程 127.0.0.1，不依赖外网和账号")
    steps=[("① 造输入",CYAN,["2MB 确定性文件","bytes(i%256)","本地 aiohttp 服务","支持 Range 206"]),
           ("② 引擎执行",ORANGE,["HttpTask + HttpTaskStep","subworkerCount=1/8","真实分块下载","状态机跑到 COMPLETED"]),
           ("③ 产物落盘",GREEN,["/tmp/ghd-e2e/demo.bin","2097152 字节","任务状态 COMPLETED",".ghd 续传记录"]),
           ("④ 完整性校验",PURPLE,["sha256 前16位","91d3beb88a9b2f77","源文件与产物","逐字节相等 True"])]
    x=64
    for i,(t,c,items) in enumerate(steps):
        card(d,[x,224,x+276,520],outline=c)
        d.text((x+18,244),t,font=F(20),fill=c)
        yy=300
        for it in items:
            d.text((x+18,yy),"· "+it,font=F(15),fill=TEXT); yy+=44
        if i<3: d.polygon([(x+282,360),(x+298,368),(x+282,376)],fill=MUTED)
        x+=300
    term(d,[64,548,1216,712],[
        ("$ QT_QPA_PLATFORM=offscreen .venv/bin/python e2e_demo.py /tmp/ghd-e2e",TEXT),
        ("{'status':'COMPLETED','bytes_written':2097152,'byte_identical':True}  →  E2E_OK",GREEN),
    ])
    footer(d,3); save(img,"03-e2e-flow.png")

def img4():
    img,d=base()
    title(d,"VERIFICATION · 单线程 vs 8 线程分块对照","证据⑤验证：Range 请求数暴露真实分块行为","同一文件、同一引擎，只改 subworkerCount")
    card(d,[64,224,612,560],outline=MUTED)
    d.text((92,246),"subworkers = 1（单线程）",font=F(22),fill=MUTED)
    for i,(k,v) in enumerate([("Range 分块请求","0 个"),("下载方式","整文件一次拉取"),("实测耗时","0.0389 s"),("产物 sha256","91d3beb8…f77")]):
        d.text((92,310+i*56),k,font=F(17),fill=MUTED); d.text((400,308+i*56),v,font=F(19),fill=TEXT)
    card(d,[644,224,1216,560],outline=CYAN)
    d.text((672,246),"subworkers = 8（多线程）",font=F(22),fill=CYAN)
    for i,(k,v) in enumerate([("Range 分块请求","7 个"),("下载方式","8 块并发，首块整拉"),("实测耗时","0.0194 s"),("产物 sha256","91d3beb8…f77")]):
        d.text((672,310+i*56),k,font=F(17),fill=MUTED); d.text((980,308+i*56),v,font=F(19),fill=CYAN)
    card(d,[64,584,1216,712],outline=AMBER,fill="#241f16")
    d.text((92,604),"读数：两次 sha256 完全一致证明分块合并无损；8 线程发出 7 个 Range 请求，",font=F(16),fill=TEXT)
    d.text((92,638),"与单线程 0 个 Range 形成对照，直接验证了“智能分块”机制。环回耗时仅作相对参考，不代表真实公网提速。",font=F(16),fill=AMBER)
    footer(d,4); save(img,"04-range-compare.png")

def img5():
    img,d=base()
    title(d,"ARCHITECTURE · 插件化内核与状态机","14 个 feature pack 按协议/站点拆分","引擎、CLI、GUI 共享同一套任务模型")
    card(d,[64,222,612,690],outline=CYAN)
    d.text((92,244),"14 个功能包（features/）",font=F(20),fill=CYAN)
    packs=["http_pack","bittorrent_pack","m3u8_pack","yt_dlp_pack","bili_pack","ftp_pack","ed2k_pack","ffmpeg_pack","github_pack","huggingface_pack","arxiv_pack","zip_pack","wrapped_link_pack","jack_yao"]
    for i,p in enumerate(packs):
        col=i//7; row=i%7
        d.rounded_rectangle([92+col*260,292+row*52,330+col*260,330+row*52],radius=8,fill="#222b38",outline=LINE)
        d.text((106+col*260,300+row*52),p,font=F(15),fill=TEXT)
    card(d,[644,222,1216,690],outline=ORANGE)
    d.text((672,244),"关键设计",font=F(20),fill=ORANGE)
    pts=["HttpTaskStep 状态机：分块/重试/续传","断点续传：.ghd 记录每块字节区间","Range 容错：服务器忽略时回退整拉","浏览器 TLS 指纹，降低风控拦截","ghd CLI 八命令，stdout 输出 JSON","退出码契约：0 成功/1 失败/2 用法错","兼容 aria2 RPC，第三方可推送任务","GUI(CLI) 与测试共用同一引擎"]
    yy=292
    for s in pts:
        d.ellipse([672,yy+7,686,yy+21],fill=ORANGE); d.text((700,yy),s,font=F(16),fill=TEXT); yy+=46
    footer(d,5); save(img,"05-architecture.png")

def img6():
    img,d=base()
    title(d,"EVIDENCE & LIMITS · 847 个测试与诚实边界","能验证的给数字，不能验证的明确留空","不把本地环回成绩包装成公网性能")
    card(d,[64,222,612,700],outline=GREEN)
    d.text((92,246),"实测通过项",font=F(22),fill=GREEN)
    facts=[("847","pytest 全量通过 / 10 跳过 / 0 失败"),("152.47s","全量测试耗时"),("57206","行 Python（284 文件，不含 venv）"),("650","个测试函数（含参数化展开 847）"),("98","个 GitHub release"),("18","位贡献者，作者主导 1733 提交")]
    yy=300
    for a,b in facts:
        d.text((92,yy),a,font=F(26),fill=CYAN); d.text((250,yy+8),b,font=F(15),fill=TEXT); yy+=62
    card(d,[644,222,1216,700],outline=RED)
    d.text((672,246),"边界与免责（证据⑥）",font=F(22),fill=RED)
    lim=["无头服务器跑不了 GUI，仅验证引擎与 offscreen","本地环回耗时≠真实公网下载提速，未测网速","GPL-3.0 强 copyleft，商用二开须开源","Qt 6.6+ 需 AVX 指令集，老 CPU 不支持","122 个 open issue，成熟度仍在迭代","README 含代理赞助广告，与核心能力无关","BT/eD2k 等 P2P 未做公网实测，仅单测"]
    yy=296
    for s in lim:
        d.text((672,yy),"· "+s,font=F(15,False),fill=TEXT); yy+=54
    footer(d,6); save(img,"06-evidence-limits.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
