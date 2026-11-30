#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""craft-anything 知乎论点封面 1600x900，浅色工程图纸风。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#f4f5f8"; CARD="#ffffff"; RUST="#b7410e"; BLUE="#2d81ff"; GREEN="#15803d"; RED="#b91c1c"; INK="#1f2937"; TEXT="#16181d"; MUTED="#6b7280"; LINE="#e5e7eb"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=RUST); d.rectangle([0,10,W//3,10],fill=BLUE)
d.text((100,120),"4.6 万星",font=F(120),fill=RUST)
d.text((104,290),"纯 Rust 干净室复刻引擎",font=F(44),fill=BLUE)
d.text((104,368),"看任意软件如何工作，再让 AI 重写一个你的版本",font=F(26,False),fill=MUTED)
d.text((104,416),"网站 · App · 游戏 · 文件，四步闭环带证据",font=F(26,False),fill=MUTED)
d.rounded_rectangle([860,140,1500,740],radius=24,fill=CARD,outline=LINE,width=3)
d.text((910,188),"我克隆下来核验了什么",font=F(33),fill=RUST)
rows=[("33.3 万","行纯 Rust · 901 文件 · 13 个 crate",BLUE),
      ("5,908","个测试注解 · 近期 CI 11 连绿",GREEN),
      ("320","个工具 = CLI + MCP 三位一体",INK),
      ("四步","Study→Build→Check→Ready 闭环",BLUE),
      ("双许可","MIT OR Apache-2.0，文件齐全",GREEN)]
y=272
for a,b,c in rows:
    d.text((910,y),a,font=F(38),fill=c); d.text((1100,y+8),b,font=F(22),fill=TEXT); y+=72
d.rounded_rectangle([910,650,1450,708],radius=10,fill="#fef2f2",outline=RED,width=2)
d.text((932,662),"诚实边界：early alpha，本机未能本地编译",font=F(22),fill=RED)
d.text((100,820),"craft-anything · storytold · Rust reverse-engineering & clean-room rebuild engine",font=F(23,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
