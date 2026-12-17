#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cinecode 配图：4 张浅色原理图 1280x800。"""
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
    d.text((60,76),t,font=F(26),fill=INK)
    if sub: d.text((60,122),sub,font=F(16,False),fill=SUB)
    d.line([60,164,W-60,164],fill=LINE,width=2)
def footer(d,n):
    d.text((60,H-38),"cinecode 实测 · 数据来自 GitHub API、252 项 unittest 与无头 Chrome 真实渲染（2026-12-17）",font=F(13,False),fill=GRAY)
    d.text((W-104,H-42),f"{n:02d} / 04",font=F(19),fill=LAPIS)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def term(d,b,lines):
    card(d,b,outline=LINE); x0,y0,x1,y1=b
    d.rounded_rectangle([x0,y0,x1,y0+34],radius=14,fill=LAPIS_D); d.rectangle([x0,y0+18,x1,y0+34],fill=LAPIS_D)
    for i,c in enumerate([RED,GOLD,GREEN]): d.ellipse([x0+16+i*24,y0+12,x0+28+i*24,y0+24],fill=c)
    yy=y0+50
    for txt,c in lines: d.text((x0+22,yy),txt,font=F(14),fill=c); yy+=27
def save(img,n): p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"PIPELINE · 一句话到 MP4 的六步","AI 不只写文案：它写剧本、构建每一帧、设计声音，再自己质检","每一步都有可检查的中间产物，你在关键节点拍板，而不是盲等成片")
    steps=[("01","说出创意","一句话即可，\n也可给完整需求",LAPIS),
           ("02","模式与访谈","快速/电影模式，\n用途与风格推荐",GREEN),
           ("03","文字方案","逐秒节拍表 +\n可改的导演卡",PURPLE),
           ("04","风格静帧","先看两个场景，\n确认后再动工",ORANGE),
           ("05","草稿与审看","低清草稿 + 独立\n观看者挑问题",GOLD),
           ("06","成片母带","全尺寸渲染，\n−14 LUFS 响度",RED)]
    x=56; cw=182; gap=15; y=214
    for num,t,desc,c in steps:
        card(d,[x,y,x+cw,y+250],outline=c,w=2)
        d.rounded_rectangle([x,y,x+cw,y+52],radius=14,fill=c); d.rectangle([x,y+30,x+cw,y+52],fill=c)
        d.text((x+16,y+12),num,font=F(20),fill="#fff")
        d.text((x+16,y+72),t,font=F(17),fill=c)
        yy=y+116
        for line in desc.split("\n"): d.text((x+16,yy),line,font=F(13,False),fill=INK); yy+=30
        x+=cw+gap
    card(d,[56,500,1224,590],outline=LAPIS,fill=LAPIS_L)
    d.text((84,518),"关键设计：影片是时间的纯函数。场景 = f(时间)，所以同一帧可以确定性重渲染、逐帧质检，",font=F(15),fill=INK)
    d.text((84,550),"不像传统视频生成模型那样每次结果不可控；这也是它能用脚本自动检查重复、可读性和响度的原因。",font=F(15),fill=SUB)
    card(d,[56,610,1224,700],outline=GRAY,fill=ORANGE_L)
    d.text((84,628),"两种用途：电影感影片（氛围/故事）与广告产品片（品牌色、专属性测试、9:16/1:1/16:9 多画幅）。",font=F(14),fill=INK)
    d.text((84,662),"另支持 YouTube 长片、MV 卡点、参考视频形式迁移、自有素材按逐词转录剪辑。",font=F(14),fill=SUB)
    footer(d,1); save(img,"01-pipeline.png")

def img2():
    img,d=base()
    title(d,"MODES · 快速模式与电影模式怎么选","一分钟以内用快速模式，多场景纪录片/带旁白长片用电影模式","模式决定做多深；用途决定片子像电影还是像广告")
    card(d,[56,196,610,600],outline=LAPIS,w=2)
    d.rounded_rectangle([56,196,610,250],radius=14,fill=LAPIS); d.rectangle([56,228,610,250],fill=LAPIS)
    d.text((80,209),"快速模式 Quick",font=F(19),fill="#fff")
    rows1=[("形态","单个自包含 film.html"),
           ("适合","≤1 分钟最佳，最长约 3 分钟"),
           ("确认","约 3 次，几个问题"),
           ("画面","Canvas 2D / three.js"),
           ("声音","Web Audio 同文件离线渲染"),
           ("修改","1–2 轮草稿修订")]
    yy=276
    for k,v in rows1:
        d.text((82,yy),k,font=F(14),fill=LAPIS); d.text((170,yy),v,font=F(14),fill=INK); yy+=50
    card(d,[670,196,1224,600],outline=PURPLE,w=2)
    d.rounded_rectangle([670,196,1224,250],radius=14,fill=PURPLE); d.rectangle([670,228,1224,250],fill=PURPLE)
    d.text((694,209),"电影模式 Film",font=F(19),fill="#fff")
    rows2=[("形态","分镜 + three.js 逐镜头"),
           ("适合","多场景、调研、档案素材长片"),
           ("确认","约 6–8 次，逐阶段把关"),
           ("画面","8 种风格预设 + 自定义"),
           ("声音","分层底噪/拟音/旁白/音乐"),
           ("协作","子 agent 并行声音与章节")]
    yy=276
    for k,v in rows2:
        d.text((696,yy),k,font=F(14),fill=PURPLE); d.text((784,yy),v,font=F(14),fill=INK); yy+=50
    card(d,[56,620,1224,704],outline=GREEN,fill=GREEN_L)
    d.text((84,638),"可以先用快速模式启动，之后把片子转到电影模式：已确认的节拍表会变成路线图，不推倒重来。",font=F(15),fill=INK)
    d.text((84,670),"环境：Node 22+、Python 3.9+、ffmpeg、Chrome/Chromium；脚本仅用标准库，three.js 从 CDN 加载固定版本。",font=F(14),fill=SUB)
    footer(d,2); save(img,"02-modes.png")

def img3():
    img,d=base()
    title(d,"ANATOMY · 一个技能包如何撑起整条流水线","37 个 Python/JS 脚本、24 份参考文档、58 个风格文件，零第三方 Python 依赖","它不是一个视频模型，而是一套写给编码 agent 的电影制作操作规程 + 工具链")
    groups=[("SKILL.md",LAPIS,"入口与硬规则：模式/用途、\n确认节点、何时读哪份参考"),
            ("scripts/",GREEN,"make/capture/qc/mix/master、\n字幕、TTS、节拍、素材搜索"),
            ("references/",PURPLE,"剧本、运镜、灯光、声音、\n字体、广告/纪录片专项方法"),
            ("styles/ + starter/",ORANGE,"58 个风格配方；three.js\n场景、运镜、字体起步代码")]
    x=56
    for head,c,desc in groups:
        card(d,[x,200,x+286,430],outline=c,w=2)
        d.rounded_rectangle([x,200,x+286,250],radius=14,fill=c); d.rectangle([x,228,x+286,250],fill=c)
        d.text((x+16,212),head,font=F(17),fill="#fff")
        yy=282
        for line in desc.split("\n"): d.text((x+18,yy),line,font=F(13,False),fill=INK); yy+=30
        x+=300
    # 运行时链条
    card(d,[56,456,1224,580],outline=LAPIS,fill=LAPIS_L)
    d.text((84,474),"运行时链路",font=F(16),fill=LAPIS)
    chain=[("AI agent 写 film.html / 分镜",LAPIS),("无头 Chrome 逐帧截图",GREEN),("capture.mjs 编码帧序列",PURPLE),("Web Audio 导出 WAV",ORANGE),("ffmpeg 合成 + 母带",RED)]
    xx=84
    for i,(t,c) in enumerate(chain):
        d.rounded_rectangle([xx,516,xx+208,556],radius=10,fill=CARD,outline=c,width=2)
        d.text((xx+12,526),t,font=F(12),fill=c)
        if i<len(chain)-1: d.text((xx+212,526),"→",font=F(18),fill=SUB)
        xx+=228
    card(d,[56,604,1224,700],outline=GRAY,fill=CARD)
    d.text((84,622),"守护钩子（仅 Claude Code）在出错当下拦截：剧本未展示就发问、草稿未展示、刚获确认就停下等。",font=F(14),fill=INK)
    d.text((84,656),"Cursor/Codex 等可运行脚本与检查，但没有这些实时拦截；推荐 Claude Code（需较新版本钩子支持）。",font=F(14),fill=SUB)
    footer(d,3); save(img,"03-anatomy.png")

def img4():
    img,d=base()
    title(d,"EVIDENCE · 252 项测试套件 OK（22 跳过），并无头渲染出 MP4","1.9GB 内存、无 GPU 服务器：unittest 75.8 秒跑完，Chrome 用 --no-sandbox 启动","我渲染的是仓库自带空白模板，不是让 AI 从零创作完整影片；边界如实说明")
    term(d,[56,190,1224,574],[
        ("$ python3.11 -m unittest discover -s tests",LAPIS_D),
        ("Ran 252 tests in 75.750s — OK (skipped=22), EXIT=0",GREEN),
        ("$ node scripts/capture.mjs --url templates/quick/film.html --probe",LAPIS_D),
        ("renderer canvas2d · 1080x1920 · 192 frames @ 24fps",GREEN),
        ("$ node capture.mjs ... --video /tmp/cc-test.mp4 --workers 2",LAPIS_D),
        ("192 rendered, 0 skipped, 38.8s → H.264 1080x1920, 8.0s, 2.5MB",GREEN),
        ("$ node capture.mjs ... --audio /tmp/cc-audio.wav",LAPIS_D),
        ("8.000s · 48000Hz · 2ch · 32-bit float · peak -1.1dBFS",GREEN),
        ("ffmpeg 合成 → H.264 画面 + AAC 音轨的 MP4",GREEN),
        ("坑：root 下 Chrome 拒绝启动，加 --flags \"--no-sandbox\" 解决",ORANGE),
    ])
    card(d,[56,596,1224,700],outline=LAPIS,fill=LAPIS_L)
    d.text((84,614),"未复现：让 Claude Code 完整创作一部剧情片（需模型额度与多轮确认）、电影模式 three.js/GPU 渲染、",font=F(14),fill=INK)
    d.text((84,648),"Gemini/ElevenLabs 旁白、长片与 MV 卡点。官方示例静帧来自仓库 docs/media，非本机生成，图注已区分。",font=F(14),fill=SUB)
    footer(d,4); save(img,"04-test-evidence.png")

if __name__=="__main__":
    for fn in (img1,img2,img3,img4): fn()
    print("ALL 4 CINECODE DIAGRAMS DONE")
