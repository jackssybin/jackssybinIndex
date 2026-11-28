#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ghost Downloader 知乎论点封面 1600x900。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#14161c"; CARD="#1d212c"; CYAN="#38e0d0"; PURPLE="#8b7bff"; AMBER="#ffb454"; TEXT="#e8ebf2"; MUTED="#8a91a3"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=CYAN); d.rectangle([0,10,W//3,10],fill=PURPLE)
d.text((100,150),"2万",font=F(240),fill=CYAN)
d.text((100,430),"Star · 71 万次下载",font=F(54),fill=PURPLE)
d.text((104,525),"一个把六大协议收进同一界面的下载器",font=F(32,False),fill=MUTED)
d.rounded_rectangle([840,150,1500,720],radius=24,fill=CARD,outline=CYAN,width=3)
d.text((890,205),"我没有只看 README",font=F(38),fill=AMBER)
d.text((890,295),"本地搭好环境",font=F(60),fill=TEXT)
d.text((890,385),"实跑 272 个测试",font=F(60),fill=CYAN)
d.text((890,515),"14 个功能包 · 插件化架构",font=F(34),fill=TEXT)
d.text((890,575),"六大协议 · 四端一致",font=F(34),fill=TEXT)
d.text((890,645),"—— 凭什么叫「集大成者」",font=F(28,False),fill=MUTED)
d.text((100,820),"Ghost Downloader 3 · GPL-3.0 · Python 3.13 + PySide6",font=F(28,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
