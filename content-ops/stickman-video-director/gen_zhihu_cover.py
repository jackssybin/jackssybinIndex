#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stickman-video-director 知乎论点封面 1600x900，暖纸手账风。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
PAPER="#f7f3ea"; INK="#1f2430"; GRID="#d9d2c3"; BULB="#f4b942"; TOMATO="#e85d4b"; TEAL="#3b9d9a"; PURPLE="#8a6fb0"; MUTED="#6b7280"; CARD="#fffdf7"; RED="#d14343"; GREEN="#3f9d63"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),PAPER); d=ImageDraw.Draw(img)
for x in range(0,W,34): d.line([x,0,x,H],fill=GRID,width=1)
for y in range(0,H,34): d.line([0,y,W,y],fill=GRID,width=1)
d.rectangle([0,0,W,10],fill=BULB); d.rectangle([0,10,W//3,10],fill=TOMATO)
d.text((100,104),"603 个测试",font=F(94),fill=TEAL)
d.text((104,244),"不配 AI key，本地渲染火柴人视频",font=F(42),fill=INK)
d.text((104,318),"9.5k 星 Agent Skill · 全本地 ffmpeg 渲染 · 602 过 1 挂",font=F(25,False),fill=MUTED)
d.text((104,366),"MIT · Node 22 · B1–B8 风格 · 旁白字幕音效一体",font=F(23,False),fill=PURPLE)
d.rounded_rectangle([860,140,1500,760],radius=24,fill=CARD,outline=INK,width=3)
d.text((908,184),"我实跑了什么（可复现）",font=F(31),fill=TEAL)
rows=[("mp4","33KB 真实落盘，h264+aac 双流",TEAL),
      ("11 帧","640x360@12fps，九帧联系表验证",BULB),
      ("602/603","测试通过，唯一失败已定位根因",TOMATO),
      ("cache 2","二次渲染命中、sha256 稳定",PURPLE),
      ("doctor","七项自检全绿，gemini key 未配",GREEN)]
y=270
for a,b,c in rows:
    d.text((908,y),a,font=F(29),fill=c); d.text((1110,y+7),b,font=F(18),fill=INK); y+=70
d.rounded_rectangle([908,652,1452,716],radius=10,fill="#fbeceb",outline=RED,width=2)
d.text((926,666),"诚实边界：AI/TTS 环节未测，合成音非真人旁白",font=F(18),fill=RED)
d.text((100,820),"stickman-video-director · kaomei · hands-on task evidence",font=F(21,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
