#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cfw-mailbox 知乎论点封面 1600x900，浅色 Cloudflare 风。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#f6f7fb"; CARD="#ffffff"; ORANGE="#f6821f"; BLUE="#2563eb"; GREEN="#16a34a"; RED="#dc2626"; TEXT="#1a1d29"; MUTED="#64748b"; LINE="#e2e8f0"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=ORANGE); d.rectangle([0,10,W//3,10],fill=BLUE)
d.text((100,140),"零服务器",font=F(150),fill=ORANGE)
d.text((104,330),"自托管一个 Gmail",font=F(52),fill=BLUE)
d.text((104,420),"全跑在你自己的 Cloudflare 账号里",font=F(30,False),fill=MUTED)
d.rounded_rectangle([860,150,1500,720],radius=24,fill=CARD,outline=LINE,width=3)
d.text((910,200),"我克隆下来实测了什么",font=F(34),fill=ORANGE)
rows=[("162","个单测全过 · typecheck 零错误",BLUE),
      ("166","个 TS 文件 · 约 2.5 万行",TEXT),
      ("DO+R2","每邮箱一库 · 原始邮件自持",GREEN),
      ("4 层","安全防线 · 默认 fail-close",TEXT),
      ("/mcp","Claude/Cursor 可直接操作邮件",BLUE)]
y=290
for a,b,c in rows:
    d.text((910,y),a,font=F(40),fill=c); d.text((1080,y+8),b,font=F(24),fill=TEXT); y+=72
d.rounded_rectangle([910,620,1450,680],radius=10,fill="#fef2f2",outline=RED,width=2)
d.text((932,632),"硬伤：README 标 Apache 却无 LICENSE 文件",font=F(23),fill=RED)
d.text((100,820),"cfw-mailbox · TypeScript · Cloudflare Email Routing/Service",font=F(25,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
