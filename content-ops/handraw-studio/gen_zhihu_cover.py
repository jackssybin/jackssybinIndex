#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""handraw-studio 知乎论点封面 1600x900，手绘暖纸风（浅色底）。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#f7f3ea"; CARD="#fffdf6"; INK="#2f2a26"; ORANGE="#e8703a"; GREEN="#5a9e57"; BLUE="#4a86c8"; PURPLE="#9b6bb5"; MUTED="#8a8175"; LINE="#e0d8c8"; RED="#d6553f"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=ORANGE); d.rectangle([0,10,W//3,10],fill=GREEN)
d.text((100,96),"零依赖 · 零 API 费",font=F(72),fill=ORANGE)
d.text((104,214),"我把这个本地生图工作台的闭环全跑通了",font=F(38),fill=INK)
d.text((104,282),"372 风格 · 个人 IP 一致 · 文章自动配图 · ZIP 导出",font=F(24,False),fill=MUTED)
d.text((104,326),"Node 原生无 node_modules · 数据默认不出本机 · MIT 之外注意上游署名",font=F(21,False),fill=BLUE)
d.rounded_rectangle([860,140,1500,760],radius=24,fill=CARD,outline=LINE,width=3)
d.text((908,178),"我实跑了什么（可复现）",font=F(30),fill=ORANGE)
rows=[("578","风格提示词编译零失败",GREEN),
      ("13","API 路由，12 个免费可测",BLUE),
      ("PK","真实 ZIP 图文导出验证",PURPLE),
      ("372","风格/170 版式/36 配色校验",ORANGE),
      ("0","npm 运行依赖",RED)]
y=262
for a,b,c in rows:
    d.text((908,y),a,font=F(27),fill=c); d.text((1080,y+6),b,font=F(17),fill=INK); y+=66
d.rounded_rectangle([908,640,1452,712],radius=10,fill="#fbeee8",outline=RED,width=2)
d.text((926,657),"诚实边界：在线生图零验证，刻意不烧 key",font=F(18),fill=RED)
d.text((100,820),"handraw-studio · hands-on task evidence",font=F(20,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
