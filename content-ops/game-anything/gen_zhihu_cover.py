#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Game-Anything 知乎论点封面 1600x900，深靛青游戏风。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#141628"; CARD="#1e2140"; TEAL="#2dd4bf"; GOLD="#fbbf24"; PURPLE="#a78bfa"; PINK="#f472b6"; BLUE="#60a5fa"; TEXT="#eef0ff"; MUTED="#9aa0c3"; LINE="#343859"; RED="#f87171"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=TEAL); d.rectangle([0,10,W//3,10],fill=GOLD)
d.text((100,100),"447 个测试",font=F(86),fill=TEAL)
d.text((104,232),"让 AI agent 在无头服务器学会开滑翔机",font=F(40),fill=TEXT)
d.text((104,304),"港大 HKUDS 教育游戏框架 · 人和 agent 同规则 · 策略 3:0 完胜随机",font=F(23,False),fill=MUTED)
d.text((104,350),"MIT · Node+Python 双 SDK · 16 个教育游戏 · 内置 Q学习/PPO",font=F(22,False),fill=PURPLE)
d.rounded_rectangle([860,140,1500,760],radius=24,fill=CARD,outline=LINE,width=3)
d.text((908,180),"我实跑了什么（可复现）",font=F(30),fill=TEAL)
rows=[("arena","informed 3/3 胜，random 0/3",GOLD),
      ("393","node 用例 392 过、1 平台跳过",TEAL),
      ("54","Python 测试全绿含多智能体",BLUE),
      ("60步","真实 agent episode，8 物理观测",PURPLE),
      ("0漏洞","npm ci 依赖审计干净",GREEN if False else "#4ade80")]
y=266
for a,b,c in rows:
    d.text((908,y),a,font=F(27),fill=c); d.text((1100,y+6),b,font=F(17),fill=TEXT); y+=66
d.rounded_rectangle([908,646,1452,716],radius=10,fill="#2a1d2e",outline=RED,width=2)
d.text((926,662),"诚实边界：一天龄项目，AI 生成游戏路径未测",font=F(18),fill=RED)
d.text((100,820),"Game-Anything · HKUDS · hands-on task evidence",font=F(20,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
