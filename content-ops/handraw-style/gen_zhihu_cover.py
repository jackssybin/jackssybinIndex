#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""handraw-style 知乎论点封面 1600x900，手绘纸感暖调。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#f7f3ea"; CARD="#fffdf7"; INK="#2b2b28"; CLAY="#d97757"; TEAL="#3f7d7a"; OCHRE="#c8893a"; RED="#b5453b"; PURPLE="#7c5c9e"; TEXT="#26241f"; MUTED="#7a7468"; LINE="#e3dccb"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=INK); d.rectangle([0,10,W//3,10],fill=CLAY)
d.text((100,120),"8372 星",font=F(120),fill=CLAY)
d.text((104,290),"把 AI 画风从玄学变成编号",font=F(46),fill=TEAL)
d.text((104,368),"372 种手绘风格选个编号，就能稳定复现",font=F(27,False),fill=MUTED)
d.text((104,416),"附真实参考图与中英双语提示词",font=F(27,False),fill=MUTED)
d.rounded_rectangle([860,140,1500,740],radius=24,fill=CARD,outline=LINE,width=3)
d.text((910,188),"我克隆下来核验了什么",font=F(33),fill=CLAY)
rows=[("372","种风格 · 001–372 编号 · 配参考图",CLAY),
      ("170","种排版图型（分镜/信息图/电商等）",TEAL),
      ("36 + 16","主题色与影调，实测文档一致",OCHRE),
      ("15","个子 Skill + 6 个离线 HTML 画廊",PURPLE),
      ("audit rc=0","发布自检 1072 文件零 issue",TEAL)]
y=272
for a,b,c in rows:
    d.text((910,y),a,font=F(34),fill=c); d.text((1100,y+8),b,font=F(20),fill=TEXT); y+=66
d.rounded_rectangle([910,652,1450,708],radius=10,fill="#fbeee8",outline=RED,width=2)
d.text((930,664),"真实瑕疵：测试断言过期，node 跑会失败",font=F(21),fill=RED)
d.text((100,820),"handraw-style · yang0 · 手绘风格与排版图型提示词 Skill",font=F(23,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
