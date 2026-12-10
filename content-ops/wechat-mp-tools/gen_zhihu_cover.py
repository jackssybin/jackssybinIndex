#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wechat-mp-tools 知乎论点封面 1600x900，工程基建蓝灰风。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#0f1722"; CARD="#18222f"; CYAN="#38bdf8"; GREEN="#34d399"; ORANGE="#fb923c"; PURPLE="#a78bfa"; TEXT="#e8eef6"; MUTED="#8b98a9"; LINE="#283546"; RED="#f87171"; GOLD="#fbbf24"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=CYAN); d.rectangle([0,10,W//3,10],fill=GREEN)
d.text((100,92),"162 个测试通过",font=F(66),fill=CYAN)
d.text((104,206),"163 个测试里唯一的失败，为何不是 bug？",font=F(36),fill=TEXT)
d.text((104,276),"wechat-mp-tools 无头实测 · 六平台采集工具箱的工程质量评测",font=F(23,False),fill=MUTED)
d.text((104,322),"MIT · Python 192 文件 6.4 万行 · v2.3.10 · 441 Star",font=F(21,False),fill=PURPLE)
d.rounded_rectangle([860,140,1500,760],radius=24,fill=CARD,outline=LINE,width=3)
d.text((908,178),"我实跑了什么（可复现）",font=F(30),fill=CYAN)
rows=[("163","pytest 用例，仅 1 个平台条件失败",GREEN),
      ("CHROME_PATH","无头 Linux 跑通 PDF 导出的关键变量",GOLD),
      ("6","Flask 离线路由实测，零登录零下载",BLUE if False else "#60a5fa"),
      ("4","SQLite 自动建表 + 设置持久化",PURPLE),
      ("darwin","失败用例写死 macOS 沙盒条件",ORANGE)]
y=258
for a,b,c in rows:
    d.text((908,y),a,font=F(25),fill=c); d.text((1110,y+6),b,font=F(16),fill=TEXT); y+=64
d.rounded_rectangle([908,636,1452,712],radius=10,fill="#2a1d1d",outline=RED,width=2)
d.text((926,653),"边界：真实下载链路零在线验证，合规风险使用者自负",font=F(17),fill=RED)
d.text((100,820),"wechat-mp-tools · hands-on test-engineering review",font=F(20,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
