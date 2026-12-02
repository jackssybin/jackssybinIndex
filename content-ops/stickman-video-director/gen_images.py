#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stickman-video-director 六张配图 — 暖纸手账风（呼应 B1 网格纸），1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
PAPER="#f7f3ea"; INK="#1f2430"; GRID="#d9d2c3"; BULB="#f4b942"; TOMATO="#e85d4b"
TEAL="#3b9d9a"; PURPLE="#8a6fb0"; MUTED="#6b7280"; CARD="#fffdf7"; GREEN="#3f9d63"; RED="#d14343"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),PAPER); d=ImageDraw.Draw(img)
    for x in range(0,W,32): d.line([x,0,x,H],fill=GRID,width=1)
    for y in range(0,H,32): d.line([0,y,W,y],fill=GRID,width=1)
    d.rectangle([0,0,W,8],fill=BULB); d.rectangle([0,8,W//3,8],fill=TOMATO)
    return img,d
def title(d,k,t,sub=None):
    d.text((60,40),k,font=F(21),fill=TEAL)
    d.text((60,76),t,font=F(31),fill=INK)
    if sub: d.text((60,128),sub,font=F(18,False),fill=MUTED)
    d.line([60,172,W-60,172],fill=GRID,width=3)
def footer(d,n):
    d.text((60,H-38),"stickman-video-director · 本地渲染实测，数据来自真实 ffmpeg/ffprobe 与 node --test",font=F(14,False),fill=MUTED)
    d.text((W-104,H-42),f"{n:02d} / 06",font=F(19),fill=TOMATO)
def card(d,b,outline=INK,fill=CARD,w=3): d.rounded_rectangle(b,radius=16,fill=fill,outline=outline,width=w)
def term(d,b,lines):
    card(d,b,outline=INK)
    x0,y0,x1,y1=b
    d.rounded_rectangle([x0,y0,x1,y0+36],radius=16,fill=INK); d.rectangle([x0,y0+20,x1,y0+36],fill=INK)
    for i,c in enumerate([TOMATO,BULB,GREEN]): d.ellipse([x0+16+i*24,y0+12,x0+28+i*24,y0+24],fill=c)
    yy=y0+54
    for txt,c in lines:
        d.text((x0+22,yy),txt,font=F(15),fill=c); yy+=29
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"POSITIONING · 三种做视频的路径","9.5k 星：把玄学出片变成可回归测试的工程","不是又一个套壳文生视频 API")
    cols=[("云端文生视频 API",MUTED,["黑盒提示词、每次结果飘","按秒/按次付费、依赖网络","无法本地回归、难审查","版权与审核不可控"]),
          ("通用剪辑软件",BULB,["功能全但门槛高、耗时","模板固定、批量自动化弱","脚本到分镜靠人工搬运","团队协作难标准化"]),
          ("stickman-video-director",TEAL,["project.json 声明式分镜","canvas/sharp 本地逐帧渲染","text/picture/visual 三审门禁","ffmpeg 合成、可缓存可复跑"])]
    x=56
    for t,c,items in cols:
        card(d,[x,214,x+372,700],outline=c,w=3)
        d.rounded_rectangle([x,214,x+372,278],radius=16,fill=c); d.rectangle([x,254,x+372,278],fill=c)
        d.text((x+16,230),t,font=F(18),fill=PAPER)
        yy=314
        for it in items:
            d.ellipse([x+20,yy+7,x+34,yy+21],fill=c); d.text((x+48,yy),it,font=F(15),fill=INK); yy+=78
        x+=396
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ENVIRONMENT · 一次装好 + doctor 七项自检","证据①环境：Node 22 + ffmpeg + canvas/sharp","没配任何 AI key 也能跑本地渲染")
    term(d,[56,206,1224,520],[
        ("$ node --version                 # v22.22.0（要求 >=20）",INK),
        ("$ npm install                    # added 11 packages, 0 vulnerabilities",GREEN),
        ("$ npm run doctor",INK),
        ("{",MUTED),
        ('  "checks": { node:true, ffmpeg:true, ffprobe:true,',INK),
        ("              canvas:true, sharp:true, fonts:true, b4_hook_font:true },",GREEN),
        ('  "gemini_key_present": false,   # 未配云端 key，诚实记录',TOMATO),
        ('  "note": "Key presence is not quota/billing verification"',MUTED),
        ("}",MUTED),
    ])
    card(d,[56,544,1224,706],outline=GREEN)
    d.text((84,564),"要点：渲染器只依赖本地 canvas/sharp + ffmpeg，离线可跑；",font=F(17),fill=INK)
    d.text((84,600),"AI 生成/TTS 是可选增强，没 key 不影响本地分镜渲染——这让结果确定、可复现、可回归测试。",font=F(17),fill=MUTED)
    d.text((84,640),"七项自检全绿才放行，是它区别于散装脚本的工程化体现。",font=F(17),fill=TEAL)
    footer(d,2); save(img,"02-env-doctor.png")

def img3():
    img,d=base()
    title(d,"E2E TASK · 从一段静音频到一支 mp4","证据②输入 / ④输出：全本地、无 mock","两镜头分镜真实渲染出 h264 + aac")
    steps=[("① 合成输入",TEAL,["ffmpeg lavfi 正弦音","0.85 秒旁白占位","自有素材、无版权","不依赖网络"]),
           ("② 声明分镜",BULB,["project.json 640x360","12fps 两个 shots","手绘文字+灯泡关键帧","pose 火柴人+字幕+音效"]),
           ("③ 本地渲染",TOMATO,["render() 逐帧绘制","canvas/sharp + ffmpeg","无 API key 参与","产出可复现"]),
           ("④ 产物验证",PURPLE,["preview.mp4 33109 字节","h264 视频 + aac 音频","11 帧 + srt/vtt 字幕","contact-sheet 九帧"])]
    x=56
    for i,(t,c,items) in enumerate(steps):
        card(d,[x,214,x+280,528],outline=c)
        d.text((x+16,234),t,font=F(19),fill=c)
        yy=292
        for it in items:
            d.text((x+16,yy),"· "+it,font=F(14),fill=INK); yy+=42
        if i<3: d.polygon([(x+286,360),(x+302,368),(x+286,376)],fill=MUTED)
        x+=302
    term(d,[56,552,1224,706],[
        ("$ node e2e-demo.mjs /tmp/sv-e2e",INK),
        ("{'frames':11,'full_decode':'pass','has_video_stream':true,'has_audio_stream':true}  →  E2E_OK",GREEN),
    ])
    footer(d,3); save(img,"03-e2e-flow.png")

def img4():
    img,d=base()
    title(d,"VERIFICATION · 603 个测试，602 过 1 挂","证据⑤验证：失败用例比全绿更有信息量","外加二次渲染的缓存对照")
    card(d,[56,214,612,560],outline=GREEN)
    d.text((84,236),"全量 node --test（513 秒）",font=F(21),fill=GREEN)
    for i,(k,v) in enumerate([("总用例","603"),("通过","602"),("失败","1（稳定复现）"),("跳过","0"),("node 测试文件","50 个"),("Python verify","14 个脚本")]):
        d.text((84,296+i*44),k,font=F(16),fill=MUTED); d.text((420,294+i*44),v,font=F(18),fill=INK)
    card(d,[644,214,1224,560],outline=TOMATO)
    d.text((672,236),"唯一失败：测试断言滞后",font=F(21),fill=TOMATO)
    detail=["b4-typography-review.test.mjs:84","测试期望报错匹配","  actual local micro-animation","实现实际抛出","  exported typography frame 0 differs","干净 main 连跑两次均失败","非环境抖动、非本次引入","属上游文案与实现不同步"]
    yy=290
    for s in detail:
        d.text((672,yy),("· "+s) if not s.startswith("  ") else s,font=F(15),fill=INK); yy+=34
    card(d,[56,584,1224,706],outline=TEAL,fill="#eef6f5")
    d.text((84,604),"缓存对照：同一项目二次渲染 cache_hits=2、产物 sha256 不变，",font=F(16),fill=INK)
    d.text((84,638),"证明渲染确定可复现——这正是把视频生产当软件做回归测试的关键。",font=F(16),fill=TEAL)
    footer(d,4); save(img,"04-test-verification.png")

def img5():
    img,d=base()
    title(d,"ARCHITECTURE · 声明式分镜 + 三层审查","B1–B8 风格资产与本地渲染管线","AI 负责创意，工程负责确定性")
    card(d,[56,214,612,690],outline=BULB)
    d.text((84,236),"8 大风格族（20+ 子风格）",font=F(20),fill=INK)
    packs=["B1 极简手绘网格纸","B2 彩色手绘","B3 电视叙事","B4 暗黑信息图","B5 角色解说","B6 动态梗图","B7 像素剧场","B8 Midas 引入"]
    for i,p in enumerate(packs):
        col=i//4; row=i%4
        d.rounded_rectangle([84+col*260,290+row*72,324+col*260,338+row*72],radius=10,fill=PAPER,outline=GRID,width=2)
        d.text((100+col*260,298+row*72),p,font=F(15),fill=INK)
    card(d,[644,214,1224,690],outline=TEAL)
    d.text((672,236),"渲染与审查管线",font=F(20),fill=TEAL)
    pts=["project.json 声明 shots/layers/keyframes","关键帧插值 + pose atlas 角色库","@napi-rs/canvas 逐帧、sharp 后处理","ffmpeg 合成画面/旁白/字幕/音效","checkpoint + 渲染缓存（sha 稳定）","text review：文案与时间轴审查","picture review：画面资产审查","visual review：独立人看片门禁"]
    yy=286
    for s in pts:
        d.ellipse([672,yy+7,686,yy+21],fill=TEAL); d.text((700,yy),s,font=F(15),fill=INK); yy+=46
    footer(d,5); save(img,"05-architecture.png")

def img6():
    img,d=base()
    title(d,"EVIDENCE & LIMITS · 能验证的给产物，不能的明说","一支真实 mp4 + 一张九帧联系表","不把未测的 AI 环节包装成已验证")
    card(d,[56,214,612,700],outline=GREEN)
    d.text((84,236),"实测产出（可核验）",font=F(21),fill=GREEN)
    facts=[("33109 B","preview.mp4 真实落盘大小"),("11 帧","640x360 @12fps，与 0.85s 对齐"),("h264+aac","ffprobe 确认视频+音频双流"),("9 帧","contact-sheet 展示位移与场景切换"),("602/603","测试通过，唯一失败已定位"),("cache 2","二次渲染命中、sha 稳定")]
    yy=296
    for a,b in facts:
        d.text((84,yy),a,font=F(24),fill=TEAL); d.text((240,yy+6),b,font=F(14),fill=INK); yy+=62
    card(d,[644,214,1224,700],outline=TOMATO)
    d.text((672,236),"边界与免责（证据⑥）",font=F(21),fill=TOMATO)
    lim=["未配 Gemini key，AI 生成/TTS 路径未测","合成正弦音非真人旁白，口播质量未测","1 个上游测试失败，B4 字体审查有维护缺口","它是 Agent Skill 非开箱 GUI，需配 Claude/Codex","MIT 但音频资产有单独 license archive","平台涨粉/传播效果无法在本地实测","云端文生视频的画面上限不在本次范围"]
    yy=286
    for s in lim:
        d.text((672,yy),"· "+s,font=F(14,False),fill=INK); yy+=52
    footer(d,6); save(img,"06-evidence-limits.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
