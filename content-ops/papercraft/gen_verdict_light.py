#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""papercraft 第 6 张：适用判断（浅色 lapis 风）。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT = os.path.join(os.path.dirname(__file__), "images")
W, H = 1280, 800
BG="#eef3fb"; CARD="#ffffff"; INK="#1f2d42"; SUB="#5b6b82"; LINE="#d6e0f0"
LAPIS="#4870ac"; GREEN="#2f8f5b"; GREEN_L="#e3f4ea"; ORANGE="#c07a2e"; ORANGE_L="#fbeede"; GRAY="#7a8699"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,7],fill=LAPIS); d.rectangle([0,7,W//3,7],fill=GREEN)
d.text((60,40),"VERDICT · 谁该用，谁该再等等",font=F(21),fill=LAPIS)
d.text((60,76),"结合实测证据给出适用边界，不无脑吹",font=F(28),fill=INK)
d.text((60,126),"MIT 开源，克隆即可 node tests/unit.mjs 看到第一批绿灯",font=F(18,False),fill=SUB)
d.line([60,170,W-60,170],fill=LINE,width=2)
def panel(x,color,bgc,head,items):
    d.rounded_rectangle([x,210,x+564,700],radius=14,fill=CARD,outline=color,width=3)
    d.rounded_rectangle([x,210,x+564,268],radius=14,fill=bgc); d.rectangle([x,246,x+564,268],fill=bgc)
    d.text((x+24,224),head,font=F(21),fill=color)
    yy=300
    for it in items:
        d.ellipse([x+24,yy+8,x+38,yy+22],fill=color)
        # 简单换行
        line=""; 
        for ch in it:
            line+=ch
            if len(line)>=20:
                d.text((x+54,yy),line,font=F(15),fill=INK); line=""; yy+=28
        if line: d.text((x+54,yy),line,font=F(15),fill=INK); yy+=28
        yy+=26
panel(56,GREEN,GREEN_L,"推荐尝试",[
    "做 AI 生成内容、苦于风格不一致的开发者",
    "研究如何给主观体验建客观度量的工程师",
    "需要可复现、可版本化视觉资产的小团队",
    "想学习『风格即代码、审美即测试』范式的人",
])
panel(660,ORANGE,ORANGE_L,"建议再等等 / 绕开",[
    "要零代码、纯 prompt 出图的用户",
    "想做真实折纸 / 可打印纸模的人（作者已排除）",
    "只有低配无 GPU 服务器、想跑完整渲染的人",
    "需要真实拍摄质感而非程序化风格的场景",
])
d.text((60,H-38),"papercraft · 无头服务器真实运行单元与剪纸测试，浏览器渲染套件因无 GPU 未复现",font=F(14,False),fill=GRAY)
d.text((W-104,H-42),"06 / 06",font=F(19),fill=LAPIS)
img.save(os.path.join(OUT,"06-verdict.png"))
print("saved 06-verdict.png")
