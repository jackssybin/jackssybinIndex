#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ghost-Downloader-3 六张配图 — 幽灵青+信号紫，深炭蓝黑下载舱风。1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#14161c"; CARD="#1d212c"; CYAN="#38e0d0"; PURPLE="#8b7bff"; AMBER="#ffb454"
TEXT="#e8ebf2"; MUTED="#8a91a3"; LINE="#2c3140"; GREEN="#46d18b"; RED="#ff7a7a"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,6],fill=CYAN); d.rectangle([0,6,W//3,6],fill=PURPLE)
    return img,d
def title(d,k,t,sub=None):
    d.text((64,46),k,font=F(22),fill=AMBER)
    d.text((64,82),t,font=F(38),fill=TEXT)
    if sub: d.text((64,142),sub,font=F(21,False),fill=MUTED)
    d.line([64,192,W-64,192],fill=LINE,width=2)
def footer(d,n):
    d.text((64,H-42),"Ghost Downloader 3 · 数据来自本地克隆与测试实跑",font=F(17,False),fill=MUTED)
    d.text((W-110,H-46),f"{n:02d} / 06",font=F(20),fill=CYAN)
def card(d,b,fill=CARD,outline=LINE): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=2)
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

# 图1 定位对照
def img1():
    img,d=base()
    title(d,"POSITIONING · 它和普通下载器差在哪","单一工具各管一段，它把六大协议收进一个界面","你装过的下载器越多，越能看懂「集大成」这三个字")
    card(d,[64,228,600,690])
    d.text((96,252),"常见单点工具",font=F(28),fill=AMBER)
    rows=[("yt-dlp / lux","只做视频站点解析"),("qBittorrent","只管 BT/磁力"),("N_m3u8DL-RE","专攻 HLS/DASH 流"),("FileZilla","只连 FTP"),("猫抓类扩展","只在浏览器嗅探")]
    y=318
    for a,b in rows:
        d.rounded_rectangle([96,y,568,y+58],radius=8,fill="#222632",outline=LINE,width=1)
        d.text((118,y+8),a,font=F(22),fill=TEXT); d.text((118,y+34),b,font=F(17,False),fill=MUTED); y+=72
    card(d,[640,228,1216,690],fill="#16262b",outline=CYAN)
    d.text((672,252),"Ghost Downloader 3",font=F(28),fill=CYAN)
    feats=["一个 Qt 界面通吃全部协议","14 个功能包按需启用、独立更新","桌面端 + 浏览器扩展 + CLI","Windows/macOS/Linux/Android 四端","aria2 RPC 兼容，可被第三方调度"]
    y=322
    for s in feats:
        d.ellipse([676,y+7,692,y+23],fill=CYAN); d.text((710,y),s,font=F(21),fill=TEXT); y+=62
    footer(d,1); save(img,"01-positioning.png")

# 图2 插件架构
def img2():
    img,d=base()
    title(d,"ARCHITECTURE · 功能包插件体系","14 个 pack，每个都带自己的 manifest","主体 13 万行负责调度与界面，能力拆成可独立版本化的插件")
    # 主体
    card(d,[96,226,1184,320],outline=PURPLE)
    d.rectangle([96,226,110,320],fill=PURPLE)
    d.text((140,244),"Ghost Downloader 主体（app/ · 119 个 Python 文件 · 13.2 万行）",font=F(25),fill=PURPLE)
    d.text((140,284),"PySide6 界面 · asyncio 调度(uvloop) · 任务/信号/配置/更新内核",font=F(19,False),fill=TEXT)
    # 14 包网格
    packs=["http","m3u8","bittorrent","ed2k","ftp","yt_dlp","bili","ffmpeg","github","huggingface","arxiv","zip","wrapped_link","jack_yao"]
    x0,y0,cw,ch,gx,gy=96,356,148,86,12,12
    for i,p in enumerate(packs):
        r,c=divmod(i,7)
        x=x0+c*(cw+gx); y=y0+r*(ch+gy)
        card(d,[x,y,x+cw,y+ch],outline=CYAN)
        d.text((x+14,y+14),p.replace("_","\n") if "_" in p else p,font=F(17),fill=CYAN)
        d.text((x+14,y+ch-28),"manifest.toml",font=F(13,False),fill=MUTED)
    d.text((96,600),"每个包声明 entry / class / version / dependencies / gdMinVersion，通过 versions.json 走独立更新通道",font=F(19,False),fill=MUTED)
    d.text((96,636),"装一个包 = 多会一种协议，主体不必为每个下载源发版",font=F(20),fill=AMBER)
    footer(d,2); save(img,"02-pack-architecture.png")

# 图3 协议-引擎映射
def img3():
    img,d=base()
    title(d,"PROTOCOLS · 六大协议与背后引擎","合而不同：统一界面，专业的事交给专业引擎","不是重写轮子，而是把各领域最强开源引擎编排起来")
    data=[("HTTP / HTTPS","内置智能分块 · wreq 真实 TLS 指纹",CYAN),
          ("磁力 / BT","libtorrent 引擎，支持做种",GREEN),
          ("M3U8 / HLS","N_m3u8DL-RE，DASH/HLS/MSS",AMBER),
          ("MPEG-DASH","mpegdash 解析 + FFmpeg 合并",AMBER),
          ("FTP / SFTP","aioftp 异步客户端",PURPLE),
          ("eD2k 电驴","作者自研 Kelpie 引擎",RED)]
    y=232
    for i,(p,e,c) in enumerate(data):
        card(d,[96,y,1184,y+64],outline=c)
        d.rectangle([96,y,108,y+64],fill=c)
        d.text((136,y+16),p,font=F(24),fill=c)
        d.text((470,y+18),e,font=F(20,False),fill=TEXT)
        y+=74
    footer(d,3); save(img,"03-protocol-engine.png")

# 图4 扩展与CLI
def img4():
    img,d=base()
    title(d,"WORKFLOW · 浏览器扩展 + 命令行双入口","链接不用复制，下载按钮直接跟着视频走","扩展嗅探媒体、桌面端接管；命令行 ghd 可脚本化")
    # 上：扩展链路
    card(d,[96,228,1184,420],outline=CYAN)
    d.text((128,250),"浏览器扩展（React + TypeScript + Vite + FluentUI）",font=F(24),fill=CYAN)
    flow=["页面播放视频","扩展嗅探全部媒体","点一下/照常下载","桌面端无缝接管(带验证态)"]
    x=128
    for i,s in enumerate(flow):
        card(d,[x,312,x+232,384],fill="#16262b",outline=CYAN)
        d.text((x+16,330),s,font=F(18),fill=TEXT)
        if i<3: d.polygon([(x+242,342),(x+258,332),(x+258,352)],fill=MUTED)
        x+=258
    # 下：CLI
    card(d,[96,448,1184,690],outline=PURPLE)
    d.text((128,470),"ghd 命令行（设置里一键安装）",font=F(24),fill=PURPLE)
    cmds=[("ghd probe <url>","预览链接不建任务"),("ghd add <url>","添加并开始"),("ghd tasks / task","列任务/看详情"),
          ("ghd pause/start","暂停/继续"),("ghd remove","移除并删未完成文件"),("ghd wait","等待任务结束")]
    for i,(c,de) in enumerate(cmds):
        r,cc=divmod(i,2); x=128+cc*540; y=524+r*52
        d.text((x,y),c,font=F(20),fill=AMBER); d.text((x+220,y+2),de,font=F(17,False),fill=MUTED)
    footer(d,4); save(img,"04-extension-cli.png")

# 图5 四端与工程化
def img5():
    img,d=base()
    title(d,"ENGINEERING · 四端一致，背后是企业级工程","2 万星不是偶然：CI、签名、众包翻译、272 个实测通过的测试","成熟开源项目该有的样子，它基本都有")
    # 左 四端
    card(d,[64,228,600,690],outline=CYAN)
    d.text((96,252),"四个平台，体验原生",font=F(26),fill=CYAN)
    plats=[("Windows","10+ · x86_64 / arm64"),("macOS","13+ · x86_64 / arm64"),("Linux","glibc 2.35+ · 双架构"),("Android","9.0+ · arm64，支持直播录制")]
    y=316
    for p,spec in plats:
        d.rounded_rectangle([96,y,568,y+72],radius=10,fill="#16262b",outline=LINE,width=1)
        d.text((120,y+10),p,font=F(23),fill=TEXT); d.text((120,y+42),spec,font=F(17,False),fill=MUTED); y+=86
    d.text((96,660),"注意：Qt 6.6+ 已不支持无 AVX 指令集的老 CPU",font=F(16,False),fill=AMBER)
    # 右 工程化
    card(d,[640,228,1216,690],outline=PURPLE)
    d.text((672,252),"工程化指标（本地核验）",font=F(26),fill=PURPLE)
    eng=[("96 个 release","累计 71 万次资产下载"),("7 个 CI 工作流","构建/测试/i18n/issue 分流"),("70 个测试文件","我实跑 272 个用例全过"),("Crowdin 众包翻译","原文中文，英文人工校对"),("SignPath 代码签名","免费可信签名证书"),("19 位贡献者","3 年持续迭代")]
    y=312
    for a,b in eng:
        d.ellipse([676,y+6,692,y+22],fill=PURPLE)
        d.text((710,y),a,font=F(21),fill=TEXT); d.text((710,y+28),b,font=F(16,False),fill=MUTED); y+=60
    footer(d,5); save(img,"05-platforms-engineering.png")

# 图6 核心能力
def img6():
    img,d=base()
    title(d,"CAPABILITIES · 细节见真章的六个能力","真正拉开差距的，是这些烂网/风控/长任务场景","好网快是本分，烂网快才是本事")
    items=[("真实浏览器 TLS 指纹","基于 wreq 模拟，不触发站点风控"),
           ("智能分块，免合并文件","自动适配带宽，断点续传不拼文件"),
           ("下载途中可改三样","换链接 / 改请求头 / 改代理，进度不丢"),
           ("aria2 RPC API 兼容","第三方工具可直接推送任务"),
           ("YouTube / B站框选片段","任意画质字幕、播放列表与合集分 P"),
           ("GitHub / HuggingFace 镜像加速","大文件拉取走加速通道")]
    y=228
    for i,(t,de) in enumerate(items):
        c=CYAN if i%2==0 else PURPLE
        d.ellipse([80,y+8,100,y+28],fill=c)
        d.text((120,y),t,font=F(24),fill=TEXT); d.text((120,y+34),de,font=F(18,False),fill=MUTED)
        y+=72
    footer(d,6); save(img,"06-capabilities.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
