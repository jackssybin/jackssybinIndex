#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""yovoice 六张配图 — 声波青蓝+暖珊瑚，深蓝黑录音棚风。1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#12151c"; CARD="#1a1f2b"; BLUE="#4cc2ff"; CORAL="#ff7a59"; PURPLE="#9d7bff"; GREEN="#3ddc97"
TEXT="#e9edf5"; MUTED="#8b93a5"; LINE="#2a3140"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,6],fill=BLUE); d.rectangle([0,6,W//3,6],fill=CORAL)
    return img,d
def title(d,k,t,sub=None):
    d.text((64,46),k,font=F(22),fill=CORAL)
    d.text((64,82),t,font=F(37),fill=TEXT)
    if sub: d.text((64,140),sub,font=F(20,False),fill=MUTED)
    d.line([64,190,W-64,190],fill=LINE,width=2)
def footer(d,n):
    d.text((64,H-42),"yovoice · 数据来自本地克隆与 go test 实跑",font=F(17,False),fill=MUTED)
    d.text((W-110,H-46),f"{n:02d} / 06",font=F(20),fill=BLUE)
def card(d,b,fill=CARD,outline=LINE): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=2)
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

# 图1 定位对照
def img1():
    img,d=base()
    title(d,"POSITIONING · 云端拼装 vs 本地一体","做一条有声内容，你本来要买几个订阅？","TTS、声音克隆、AI 作曲、分轨、转写，过去散落在四五个付费云里")
    card(d,[64,226,600,692])
    d.text((96,250),"传统云端拼装",font=F(27),fill=CORAL)
    rows=[("ElevenLabs 类","TTS 与克隆，按字符计费"),("Suno / 音乐云","按首/按月订阅，文件在云端"),("DAW + 插件","编曲分轨，学习曲线陡"),("转写服务","按时长单独计费"),("合计","多账号、多账单、稿件要外传")]
    y=316
    for i,(a,b) in enumerate(rows):
        col=CORAL if i==4 else TEXT
        d.rounded_rectangle([96,y,568,y+58],radius=8,fill="#221f26" if i==4 else "#1e2430",outline=LINE,width=1)
        d.text((118,y+8),a,font=F(21),fill=col); d.text((118,y+34),b,font=F(16,False),fill=MUTED); y+=72
    card(d,[640,226,1216,692],fill="#16242e",outline=BLUE)
    d.text((672,250),"yovoice 本地工作站",font=F(27),fill=BLUE)
    feats=["一次安装，68 个模型全在本机","零按字按秒计费，断网也能跑","稿件与声音样本永不上传","TTS/克隆/作曲/编曲/分轨/转写一体","桌面、CLI、MCP 三种用法"]
    y=320
    for s in feats:
        d.ellipse([676,y+7,692,y+23],fill=BLUE); d.text((710,y),s,font=F(20),fill=TEXT); y+=62
    footer(d,1); save(img,"01-positioning.png")

# 图2 双栈架构
def img2():
    img,d=base()
    title(d,"ARCHITECTURE · Go + React + 原生引擎","5 万行 Go 后端，2.9 万行 React 前端","没有 Python 依赖地狱：推理跑在 C++ 引擎上，Go 负责全部编排")
    layers=[("桌面壳（三端原生）","macOS Swift · Windows 安装器(含 CUDA 双版本) · Linux WebKitGTK",CORAL,228),
            ("React 19 + Vite 前端","280 个 TS/TSX 文件，工作台/多轨时间轴/助手面板，12 语言",BLUE,348),
            ("Go 后端（18 个 internal 模块）","workbench · engine · catalog · llm · score · remote(MCP) · store(SQLite)",GREEN,468),
            ("audio.cpp v0.9.3 原生推理引擎","Metal / CUDA 12.4·13.3 / Vulkan，GGUF 量化模型本地加载",PURPLE,588)]
    for t,de,c,y in layers:
        card(d,[96,y,1184,y+100],outline=c)
        d.rectangle([96,y,110,y+100],fill=c)
        d.text((140,y+18),t,font=F(24),fill=c)
        d.text((140,y+58),de,font=F(18,False),fill=TEXT)
    d.text((96,712),"三个二进制：yovoice（CLI/桌面）· yovoice-service（HTTP/MCP 服务）· yovoice-delta（增量更新）",font=F(18,False),fill=MUTED)
    footer(d,2); save(img,"02-architecture.png")

# 图3 模型矩阵
def img3():
    img,d=base()
    title(d,"MODEL CATALOG · 68 个模型，25 个家族","不是绑定单个模型，而是一整个本地模型仓库","合计 265.9 GB，按用途分六类，App 内按需下载、带校验")
    groups=[("语音合成 / 克隆",BLUE,["IndexTTS 2.0/2.5","Qwen3-TTS","VoxCPM2","OmniVoice","XTTS v2(17语言)","Kokoro-82M"]),
            ("AI 音乐生成",CORAL,["ACE-Step 1.5","YuE2 3B","Stable Audio 3","带歌词人声","纯音乐/音效"]),
            ("编曲 / MIDI",PURPLE,["General MIDI 音色库","MuScriptor","SheetSage2","go-meltysynth","分轨转 MIDI"]),
            ("识别 / 分轨",GREEN,["Qwen3 ASR","Parakeet TDT","HTDemucs 6 轨","BS-RoFormer","歌词对齐"])]
    pos=[(64,228),(660,228),(64,468),(660,468)]
    for (g,c,items),(x,y) in zip(groups,pos):
        card(d,[x,y,x+556,y+210],outline=c)
        d.text((x+24,y+14),g,font=F(22),fill=c)
        yy=y+52
        for it in items:
            d.ellipse([x+26,yy+5,x+37,yy+16],fill=c); d.text((x+50,yy-2),it,font=F(17),fill=TEXT); yy+=26
    footer(d,3); save(img,"03-model-matrix.png")

# 图4 本地优先数据流
def img4():
    img,d=base()
    title(d,"LOCAL-FIRST · 数据不出本机","100% 离线推理，隐私是架构而不是承诺","唯一可选的联网部分是 AI 助手，而且密钥只存在你硬盘上")
    # 本地闭环
    card(d,[96,230,1184,470],outline=GREEN)
    d.text((128,254),"本地闭环（默认，全程离线）",font=F(24),fill=GREEN)
    flow=["文本/歌词/字幕","本机模型推理","WAV/歌曲/分轨","本地 SQLite 作品库"]
    x=128
    for i,s in enumerate(flow):
        card(d,[x,320,x+220,392],fill="#162823",outline=GREEN)
        d.text((x+18,342),s,font=F(19),fill=TEXT)
        if i<3: d.polygon([(x+230,340),(x+246,350),(x+230,360)],fill=MUTED)
        x+=250
    d.text((128,420),"模型 GGUF 量化、带 sha256 校验；作品与模型存 ~/.yovoice，卸载应用也保留",font=F(17,False),fill=MUTED)
    # 可选 LLM
    card(d,[96,500,1184,680],outline=CORAL)
    d.text((128,524),"可选 AI 助手（默认关闭）",font=F(24),fill=CORAL)
    d.text((128,572),"DeepSeek · 通义千问 · Kimi · OpenAI · Anthropic · 本地 Ollama",font=F(20),fill=TEXT)
    d.text((128,612),"API 密钥仅保存在本机，用于写词/写谱/发起生成；不接也能完整使用全部音频能力",font=F(17,False),fill=MUTED)
    footer(d,4); save(img,"04-local-first.png")

# 图5 三种用法
def img5():
    img,d=base()
    title(d,"THREE WAYS · 同一个本地引擎","图形界面、命令行、MCP 服务，按场景挑入口","能力不被界面锁死，Agent 和远程机器都能直接调")
    cols=[("桌面 GUI",BLUE,["故事配音分角色","多版本 Takes 试听","多轨时间轴吸附剪辑","12 语言界面"]),
          ("CLI（10 个命令）",CORAL,["generate 生成","transcribe 转写字幕","separate 六轨分离","to-midi / score 编曲","mcp / serve 起服务"]),
          ("MCP / HTTP 服务",PURPLE,["yovoice serve 带认证","原生 MCP SDK 实现","Cursor / Claude Code 直调","上传参考音频返 WAV","Glama 等目录已收录"])]
    x=96
    for t,c,items in cols:
        card(d,[x,236,x+350,680],outline=c)
        d.rounded_rectangle([x,236,x+350,300],radius=14,fill=c)
        d.rectangle([x,276,x+350,300],fill=c)
        d.text((x+24,250),t,font=F(23),fill=BG)
        yy=330
        for it in items:
            d.ellipse([x+24,yy+7,x+38,yy+21],fill=c); d.text((x+52,yy),it,font=F(18),fill=TEXT); yy+=52
        x+=380
    footer(d,5); save(img,"05-three-ways.png")

# 图6 许可证+硬件+测试
def img6():
    img,d=base()
    title(d,"FINE PRINT · 开源边界与实测证据","代码 Apache 开源，不等于模型都能商用","上手前先看清许可证分层和硬件门槛")
    # 左 许可证
    card(d,[64,228,620,690],outline=CORAL)
    d.text((96,252),"许可证分层（最容易踩坑）",font=F(24),fill=CORAL)
    lic=[("应用代码","Apache-2.0，可自由使用修改"),("VoxCPM/Kokoro 等","开放许可，相对宽松"),("OmniVoice/YuE2/Breeze 等","权重仅限非商业用途"),("XTTS / Fish Drama3","遵循 Coqui / Fish 各自许可"),("Stable Audio 3","年收入<100 万美元免费")]
    y=308
    for a,b in lic:
        d.text((96,y),a,font=F(20),fill=TEXT); d.text((96,y+28),b,font=F(16,False),fill=MUTED); y+=72
    # 右 硬件+测试
    card(d,[660,228,1216,690],outline=GREEN)
    d.text((692,252),"硬件门槛与工程实测",font=F(24),fill=GREEN)
    facts=[("macOS 14+","Apple Silicon，Metal 加速"),("Windows 10/11","CUDA 12.4 / 13.3 双安装包"),("Linux x64","deb/tar.gz，Vulkan 可选 GPU"),("磁盘","模型按需下载，全量约 266 GB"),("go test ./...","374 个测试函数，18 包全绿"),("前端","45 个 Playwright 端到端用例")]
    y=308
    for a,b in facts:
        d.ellipse([696,y+6,712,y+22],fill=GREEN); d.text((728,y),a,font=F(19),fill=TEXT); d.text((728,y+27),b,font=F(15,False),fill=MUTED); y+=60
    footer(d,6); save(img,"06-license-test.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
