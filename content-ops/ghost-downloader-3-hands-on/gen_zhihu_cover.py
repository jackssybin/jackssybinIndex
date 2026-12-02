#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ghost-Downloader-3 知乎论点封面 1600x900，深色终端风。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#11151c"; CARD="#1a212c"; CYAN="#39d0d8"; ORANGE="#ff7849"; GREEN="#3fb96f"; RED="#e5484d"; PURPLE="#9d7bff"; TEXT="#e8edf4"; MUTED="#8b97a7"; LINE="#2a3340"; AMBER="#e8b34a"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=CYAN); d.rectangle([0,10,W//3,10],fill=ORANGE)
d.text((100,110),"847 个测试",font=F(96),fill=CYAN)
d.text((104,250),"我把这个下载器的引擎跑起来了",font=F(44),fill=TEXT)
d.text((104,326),"无显示器服务器实测多线程分块，不看广告看疗效",font=F(26,False),fill=MUTED)
d.text((104,374),"22.9k★ · Python · GPL-3.0 · 14 个插件化功能包",font=F(24,False),fill=AMBER)
d.rounded_rectangle([860,140,1500,740],radius=24,fill=CARD,outline=LINE,width=3)
d.text((910,186),"我实跑了什么（可复现）",font=F(32),fill=CYAN)
rows=[("847 / 0","pytest 通过 / 失败，10 跳过",GREEN),
      ("2MB","本地 HTTP 服务真实下载并落盘",CYAN),
      ("0 vs 7","单线程与 8 线程 Range 请求对照",ORANGE),
      ("sha 一致","两次产物哈希 91d3beb8… 完全相同",PURPLE),
      ("57206 行","284 个 Python 文件，650 个测试函数",TEXT)]
y=270
for a,b,c in rows:
    d.text((910,y),a,font=F(30),fill=c); d.text((1110,y+7),b,font=F(19),fill=TEXT); y+=68
d.rounded_rectangle([910,648,1450,706],radius=10,fill="#2a1d1d",outline=RED,width=2)
d.text((930,660),"诚实边界：环回耗时≠公网提速，GUI 未在无头环境演示",font=F(19),fill=RED)
d.text((100,820),"Ghost-Downloader-3 · XiaoYouChR · hands-on task evidence",font=F(22,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
