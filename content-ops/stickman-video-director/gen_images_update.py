#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stickman-video-director 进阶篇配图（浅色 lapis 风，1280x800）。
与 12-02 旧版暖纸手账风区分，本轮用 lapis 浅蓝工程风。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT = os.path.join(os.path.dirname(__file__), "images")
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 800
BG="#eef3fb"; CARD="#ffffff"; INK="#1f2d42"; SUB="#5b6b82"; LINE="#d6e0f0"
LAPIS="#4870ac"; LAPIS_D="#2f5285"; LAPIS_L="#e3ecfa"
GREEN="#2f8f5b"; GREEN_L="#e3f4ea"; ORANGE="#c07a2e"; ORANGE_L="#fbeede"
PURPLE="#7a5bb0"; PURPLE_L="#efe9f9"; GOLD="#b8862f"; RED="#c0504d"; GRAY="#7a8699"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,7],fill=LAPIS); d.rectangle([0,7,W//3,7],fill=GREEN)
    return img,d
def title(d,k,t,sub=None):
    d.text((60,40),k,font=F(21),fill=LAPIS)
    d.text((60,76),t,font=F(27),fill=INK)
    if sub: d.text((60,124),sub,font=F(17,False),fill=SUB)
    d.line([60,168,W-60,168],fill=LINE,width=2)
def footer(d,n):
    d.text((60,H-38),"stickman-video-director 进阶篇 · 数据来自 GitHub API 与本机 node --test 实测（2026-12-14）",font=F(13,False),fill=GRAY)
    d.text((W-104,H-42),f"{n:02d} / 05",font=F(19),fill=LAPIS)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def term(d,b,lines):
    card(d,b,outline=LINE); x0,y0,x1,y1=b
    d.rounded_rectangle([x0,y0,x1,y0+34],radius=14,fill=LAPIS_D); d.rectangle([x0,y0+18,x1,y0+34],fill=LAPIS_D)
    for i,c in enumerate([RED,GOLD,GREEN]): d.ellipse([x0+16+i*24,y0+12,x0+28+i*24,y0+24],fill=c)
    yy=y0+52
    for txt,c in lines: d.text((x0+22,yy),txt,font=F(15),fill=c); yy+=28
def save(img,n): p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"UPDATE · 两周进阶：从 9.5k 到 11.6k 星","同一项目的增量复盘，不重复 12-02 旧文的本地渲染实操","本篇只讲新增画风、零 API 路线、测试扩张与工程化变化")
    rows=[
        ("GitHub Star","9,545","11,636","+2,091（约 +22%）",LAPIS),
        ("Fork","1,619","1,931","+312",GREEN),
        ("Open issues","6","0"," issue 清零",ORANGE),
        ("node 测试用例","603","646","+43 项，净增 2 个测试文件",PURPLE),
        ("公开画风","B1–B8 为主","A1–A10 + B1–B10","明确 20 种",GOLD),
    ]
    y=196
    d.text((80,y),"指标",font=F(15),fill=SUB); d.text((430,y),"12-02 旧稿",font=F(15),fill=SUB); d.text((700,y),"12-14 现在",font=F(15),fill=SUB); d.text((980,y),"变化",font=F(15),fill=SUB)
    y+=34
    for k,old,now,delta,c in rows:
        card(d,[56,y,1224,y+78],outline=c,w=2); d.rectangle([56,y,62,y+78],fill=c)
        d.text((84,y+26),k,font=F(17),fill=INK)
        d.text((430,y+26),old,font=F(16),fill=SUB)
        d.text((700,y+26),now,font=F(17),fill=c)
        d.text((980,y+26),delta,font=F(15,False),fill=INK)
        y+=90
    footer(d,1); save(img,"01-update-delta.png")

def img2():
    img,d=base()
    title(d,"STYLES · 20 种画风全景，新增 B9/B10 与 A9/A10","模型引擎 A 与代码引擎 B 各 10 种，覆盖从白板到像素、从治愈到惊悚","暗调与亮调并存，按题材而非个人喜好选风格")
    groups=[
        ("A · Model Engine（模型引擎）",PURPLE,PURPLE_L,
         ["A1 经典黑白","A2 现代潮酷","A3 史前洞穴","A4 治愈故事","A5 历史卡通",
          "A6 暖金暗影","A7 橡皮管","A8 吉卜力","A9 方块沙盒 ★新","A10 纸艺定格 ★新"]),
        ("B · Code Engine（代码引擎·本地渲染）",LAPIS,LAPIS_L,
         ["B1 极简线稿","B2 彩色手绘","B3 复古电视","B4 求生短剧","B5 角色解说",
          "B6 动感 Meme","B7 像素剧场","B8 希腊神话","B9 逐笔白板 ★新","B10 生活哲思 ★新"]),
    ]
    x=56
    for head,c,bgc,items in groups:
        card(d,[x,200,x+584,700],outline=c,w=2)
        d.rounded_rectangle([x,200,x+584,256],radius=14,fill=bgc); d.rectangle([x,234,x+584,256],fill=bgc)
        d.text((x+20,214),head,font=F(18),fill=c)
        for i,it in enumerate(items):
            col=i//5; row=i%5; xx=x+24+col*280; yy=286+row*76
            new = "★新" in it
            d.ellipse([xx,yy+8,xx+14,yy+22],fill=c)
            d.text((xx+26,yy),it.replace(" ★新",""),font=F(15),fill=INK)
            if new: d.rounded_rectangle([xx+150,yy+2,xx+186,yy+28],radius=8,fill=GREEN_L); d.text((xx+156,yy+6),"新",font=F(14),fill=GREEN)
        x+=608
    footer(d,2); save(img,"02-styles-map.png")

def img3():
    img,d=base()
    title(d,"ZERO-API · B3/B7/B9 三种画风一分钱接口费都不花","每一帧都由 Python/Canvas 代码程序化绘制，再用本地 ffmpeg 编码","适合完全离线、低配或想把单条视频边际成本压到零的创作者")
    rows=[
        ("B3 · Retro CRT TV","b3_crt_engine.py · 347 行","代码剪影 + CRT 扫描线/信号扰动，复古深夜电视",LAPIS),
        ("B7 · Pixel Theater","b7_pure_pixel_kit.py · 478 行","纯像素原语，因果接触动作 + 语义字幕",GREEN),
        ("B9 · Stroke Whiteboard","b9_sketch_kit.py · 302 行","圆角手写字母表 + 8 控制点编辑 + 单笔时序检查",ORANGE),
    ]
    y=206
    for name,eng,desc,c in rows:
        card(d,[56,y,1224,y+118],outline=c,w=2); d.rectangle([56,y,62,y+118],fill=c)
        d.text((88,y+18),name,font=F(21),fill=c)
        d.text((88,y+62),desc,font=F(15,False),fill=INK)
        d.text((820,y+42),eng,font=F(14),fill=SUB)
        y+=136
    card(d,[56,620,1224,700],outline=PURPLE,fill=PURPLE_L)
    d.text((84,638),"旁白走 edge-tts 神经 TTS，本地生成连续 1× WordBoundary 时间戳；随仓 890 个授权音频（774 SFX/转场+31 音乐+85 stinger），各带独立授权与署名要求。",font=F(14),fill=INK)
    footer(d,3); save(img,"03-zero-api.png")

def img4():
    img,d=base()
    title(d,"EVIDENCE · 646 个测试本机实跑，失败项全部定位到环境","克隆即测，不启动浏览器、不调付费 API","node v22 · 52 个测试文件 · 86 个脚本 · JS 9575 行 + Python 9380 行")
    term(d,[56,196,1224,560],[
        ("$ npm install   # @napi-rs/canvas 0.1.100 + sharp 0.35.5",LAPIS_D),
        ("$ node --test tests/*.test.mjs",LAPIS_D),
        ("1..646",SUB),
        ("# tests 646   # pass 644   # fail 2   (duration ≈ 516s)",GREEN),
        ("零依赖先跑 38 文件 396 项：373 过 / 23 失败，全部报 Cannot find package '@napi-rs/canvas'",ORANGE),
        ("补装 canvas+sharp 后重跑：原失败项 136/136 全转绿 → 证明那 23 项是缺依赖而非代码缺陷",GREEN),
        ("剩余 2 项：① B6/B8 合成器缺 scipy（pip 安装后 B8_PYTHON=python3.11 复跑通过）",RED),
        ("② B4 字体逐像素比对受 headless sans-serif 光栅化影响，稳定复现于无 GUI 环境",RED),
    ])
    card(d,[56,580,1224,700],outline=LAPIS,fill=LAPIS_L)
    d.text((84,598),"另跑 docs/tests 的 Python 文档套件：8 语言 README 一致性、首次引导、中文 onboarding 全部 exit 0。",font=F(15),fill=INK)
    d.text((84,632),"对照 12-02 旧稿的 603 用例/602 过：两周净增 43 个测试，守护的正是 B9/B10 等新画风与跨平台参考锁。",font=F(15),fill=SUB)
    footer(d,4); save(img,"04-test-evidence.png")

def img5():
    img,d=base()
    title(d,"VERDICT · 进阶期谁该跟进，谁继续观望","结合增量证据给适用边界，旧文已覆盖的基础安装这里不重复","MIT 开源，克隆后 npm install 即可用测试自检")
    def panel(x,color,bgc,head,items):
        d.rounded_rectangle([x,206,x+564,700],radius=14,fill=CARD,outline=color,width=3)
        d.rounded_rectangle([x,206,x+564,264],radius=14,fill=bgc); d.rectangle([x,242,x+564,264],fill=bgc)
        d.text((x+24,220),head,font=F(21),fill=color); yy=296
        for it in items:
            d.ellipse([x+24,yy+8,x+38,yy+22],fill=color); line=""
            for ch in it:
                line+=ch
                if len(line)>=18: d.text((x+54,yy),line,font=F(15),fill=INK); line=""; yy+=27
            if line: d.text((x+54,yy),line,font=F(15),fill=INK); yy+=27
            yy+=22
    panel(56,GREEN,GREEN_L,"值得跟进升级",[
        "已在用旧版、想要 B9 白板/B10 生活哲思新画风",
        "想彻底零 API 出片：B3/B7/B9 本地程序化渲染",
        "看重可回归性：测试增至 646，跨平台参考锁更稳",
        "需要 16:9 与 9:16 原生双画幅、890 授权音效的团队",
    ])
    panel(660,ORANGE,ORANGE_L,"继续观望 / 注意",[
        "低配无 GPU 机器跑 A 模型引擎仍吃内存与接口额度",
        "headless 服务器字体光栅化差异会让个别像素测试挂起",
        "音频虽随仓但各带独立授权，商用须逐条保留署名",
        "要影视级写实/真人口型同步，这套火柴人路线不适合",
    ])
    footer(d,5); save(img,"05-verdict.png")

if __name__=="__main__":
    for fn in (img1,img2,img3,img4,img5): fn()
    print("ALL 5 LIGHT UPDATE IMAGES DONE")
