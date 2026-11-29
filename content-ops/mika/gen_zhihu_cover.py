#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mika 知乎论点封面 1600x900。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#13111c"; CARD="#1d1930"; PURPLE="#9b6bff"; GREEN="#3ddc84"; BLUE="#4cc2ff"; AMBER="#ffb454"; TEXT="#eceaf5"; MUTED="#9690ab"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=PURPLE); d.rectangle([0,10,W//3,10],fill=GREEN)
d.text((100,150),"1万",font=F(250),fill=PURPLE)
d.text((100,430),"Star · 一个月涨起来",font=F(46),fill=GREEN)
d.text((104,520),"手机上的 AI 执行体：自己点开 App 把事做完",font=F(30,False),fill=MUTED)
d.rounded_rectangle([840,150,1500,720],radius=24,fill=CARD,outline=GREEN,width=3)
d.text((890,205),"我把 42 万行代码克隆下来",font=F(34),fill=AMBER)
d.text((890,290),"9731 个测试注解",font=F(56),fill=TEXT)
d.text((890,378),"三层安全护栏 + 8 类评测",font=F(40),fill=GREEN)
d.text((890,505),"49 App · 29 网站使用知识",font=F(31),fill=TEXT)
d.text((890,565),"无服务器 · 模型自备 key · MCP",font=F(30),fill=BLUE)
d.text((890,645),"—— 会点按钮不难，停得住才难",font=F(27,False),fill=MUTED)
d.text((100,820),"Mika · Apache-2.0 · Android on-device Agent",font=F(27,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
