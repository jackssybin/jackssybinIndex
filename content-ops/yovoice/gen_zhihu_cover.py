#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""yovoice 知乎论点封面 1600x900。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#12151c"; CARD="#1a1f2b"; BLUE="#4cc2ff"; CORAL="#ff7a59"; PURPLE="#9d7bff"; GREEN="#3ddc97"; TEXT="#e9edf5"; MUTED="#8b93a5"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=BLUE); d.rectangle([0,10,W//3,10],fill=CORAL)
d.text((100,150),"68",font=F(250),fill=BLUE)
d.text((100,430),"个本地模型 · 25 个家族",font=F(48),fill=GREEN)
d.text((104,520),"把配音、作曲、编曲、分轨全装进离线应用",font=F(31,False),fill=MUTED)
d.rounded_rectangle([840,150,1500,720],radius=24,fill=CARD,outline=BLUE,width=3)
d.text((890,205),"我没有只看 README",font=F(36),fill=CORAL)
d.text((890,290),"装好 Go 1.26",font=F(58),fill=TEXT)
d.text((890,378),"实跑 374 个测试",font=F(58),fill=BLUE)
d.text((890,505),"Go 5 万行 + React 2.9 万行",font=F(32),fill=TEXT)
d.text((890,560),"100% 本地 · 零按秒计费 · 原生 MCP",font=F(30),fill=GREEN)
d.text((890,645),"—— 代码 Apache，模型许可要分清",font=F(27,False),fill=MUTED)
d.text((100,820),"yovoice · Apache-2.0 · audio.cpp 原生引擎",font=F(27,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
