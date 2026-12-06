#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stream-Tube-Desktop 知乎论点封面 1600x900，深色铁锈工程风。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images")
W,H=1600,900
BG="#16181d"; CARD="#1f232b"; RUST="#ce422b"; GREEN="#57b86b"; AMBER="#e8a33d"; BLUE="#5aa7e0"; PURPLE="#9d7bff"; TEXT="#e8eaed"; MUTED="#8b929e"; LINE="#2c313a"; RED="#e5484d"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
d.rectangle([0,0,W,10],fill=RUST); d.rectangle([0,10,W//3,10],fill=AMBER)
d.text((100,104),"169 个测试",font=F(90),fill=RUST)
d.text((104,238),"我在无头服务器编译了这个 Rust 客户端",font=F(40),fill=TEXT)
d.text((104,310),"两周 2.3k 星 · GPUI+libmpv 原生 YouTube 客户端 · 0 失败",font=F(24,False),fill=MUTED)
d.text((104,356),"MIT · Rust 1.100 实测 · SponsorBlock/DeArrow/RYD 内置",font=F(22,False),fill=BLUE)
d.rounded_rectangle([860,140,1500,760],radius=24,fill=CARD,outline=LINE,width=3)
d.text((908,182),"我实跑了什么（可复现）",font=F(30),fill=RUST)
rows=[("ELF","cargo build 产出真实 x86-64 二进制",RUST),
      ("ldd","动态库零缺失，依赖全部可解析",GREEN),
      ("169/200","测试通过，31 项平台忽略",AMBER),
      ("flaky","1 个并发测试重跑即过，已定性",PURPLE),
      ("strings","抠出三大插件 API 内置证据",BLUE)]
y=270
for a,b,c in rows:
    d.text((908,y),a,font=F(28),fill=c); d.text((1110,y+7),b,font=F(17),fill=TEXT); y+=68
d.rounded_rectangle([908,648,1452,716],radius=10,fill="#2a1a1c",outline=RED,width=2)
d.text((926,664),"诚实边界：无显示环境，GUI 与真实播放未测",font=F(18),fill=RED)
d.text((100,820),"Stream-Tube-Desktop · Avaneesh-Inamdar · hands-on task evidence",font=F(20,False),fill=MUTED)
p=os.path.join(OUT,"cover-zhihu.png"); img.save(p,"PNG"); print("saved",p)
