#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image,ImageDraw,ImageFont
import os,math
B=os.path.dirname(__file__);O=B+'/images';os.makedirs(O,exist_ok=True)
FD='/usr/share/fonts/google-noto-cjk/'
def F(s,b=True):return ImageFont.truetype(FD+('NotoSansCJK-Bold.ttc' if b else 'NotoSansCJK-Regular.ttc'),s)
W,H=1280,800;BG='#eef3fb';INK='#172b45';MUT='#5a6f89';LINE='#cbdaec';WHITE='#ffffff'
BLUE='#2f6fab';DARK='#1d4b78';LBLUE='#dfeaf7';GREEN='#267a70';LGREEN='#e0f0ec';GOLD='#9b6b1f';LGOLD='#f5ead4';RED='#a34d47'
def base(k,title,sub,n):
 im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im);d.rectangle([0,0,W,7],fill=BLUE);d.rectangle([0,7,W//3,7],fill=GREEN)
 d.text((58,35),k,font=F(18),fill=BLUE);d.text((58,70),title,font=F(27),fill=INK);d.text((60,119),sub,font=F(14,False),fill=MUT)
 d.line([60,160,W-60,160],fill=LINE,width=2);d.text((58,H-34),'Visualize 4.1.0 实测 · Node 24.24.0 · 2026-12-22',font=F(12,False),fill=MUT)
 d.text((W-100,H-40),f'{n:02d} / 02',font=F(17),fill=BLUE);return im,d
def card(d,b,c=LINE,fill=WHITE):d.rounded_rectangle(b,radius=15,fill=fill,outline=c,width=2)
def save(im,name):im.save(O+'/'+name);print(name)

def pipeline():
 im,d=base('MECHANISM · 一个模型，多种视图','不是先画动画再补数字，而是让模型成为唯一计算来源','simModel 同时驱动场景、读数、挑战题与证据；编译器打包成离线 HTML',1)
 # central model band
 card(d,[56,194,1224,316],BLUE,LBLUE)
 d.text((84,214),'simModel / 可执行模型',font=F(21),fill=BLUE)
 d.text((84,254),'根据控件与 variant 计算状态、公式和边界；例如 LRU 的访问顺序，或 M/M/1 的等待时间。',font=F(15,False),fill=INK)
 # arrows down
 for x in [250,640,1030]:d.line([(x,316),(x,354)],fill=BLUE,width=4);d.polygon([(x-8,344),(x+8,344),(x,357)],fill=BLUE)
 cols=[(56,'场景与播放','A 空间：3D 剖切、运镜\nC 图表：顺序、链路与状态\nStudio：字幕和引导步骤',BLUE),
       (446,'实时读数与挑战','滑块改变参数\n预测后再调参验证\n答案来自同一个模型',GREEN),
       (836,'Evidence 证据面板','来源、原文摘录与日期\n假设、适用范围和限制\n严格审阅绑定确切文件',GOLD)]
 for x,h,body,c in cols:
  card(d,[x,360,x+388,594],c)
  d.text((x+24,382),h,font=F(19),fill=c);y=432
  for line in body.split('\n'):d.text((x+24,y),line,font=F(14,False),fill=INK);y+=39
 card(d,[56,620,1224,706],GREEN,LGREEN)
 d.text((82,637),'最终产物：一个可离线打开的 standalone HTML；Interactive 与 Studio 共用渲染器和实验状态。',font=F(16),fill=INK)
 d.text((82,670),'普通 spec 构建显示 Preview；strict / signed review 是额外质量流程，不等于“专家保证正确”。',font=F(14,False),fill=MUT)
 save(im,'01-mechanism.png')

def queue():
 im,d=base('EVIDENCE · M/M/1 非线性等待','容量固定 100 req/s，到达率越接近容量，平均排队等待越陡','项目 spec 公式：waitMs = 1000 × arrival / [capacity × (capacity − arrival)]；仅适用于 arrival < capacity',2)
 # chart
 card(d,[56,194,830,706],BLUE)
 x0,y0,x1,y1=140,620,780,260
 # axes
 d.line([(x0,y0),(x1,y0)],fill=INK,width=3);d.line([(x0,y0),(x0,y1)],fill=INK,width=3)
 d.text((x1-10,y0+48),'到达率 req/s',font=F(13,False),fill=MUT,anchor='ra')
 d.text((78,224),'等待 ms',font=F(13,False),fill=MUT,anchor='ma')
 # horizontal grid at 0,50,100,150,200
 for val in [0,50,100,150,200]:
  yy=y0-(y0-y1)*val/200
  d.line([(x0,yy),(x1,yy)],fill='#e4ecf5',width=1)
  d.text((x0-12,yy),str(val),font=F(12,False),fill=MUT,anchor='rm')
 # x ticks 60,70,80,90,95,100
 for a in [60,70,80,90,95,100]:
  xx=x0+(a-50)/(100-50)*(x1-x0)
  d.line([(xx,y0),(xx,y0+7)],fill=INK,width=2)
  d.text((xx,y0+13),str(a),font=F(12,False),fill=MUT,anchor='ma')
 # curve 55..97; clamp 200
 pts=[]
 for i in range(430):
  a=55+i*.1
  w=1000*a/(100*(100-a))
  if w>200:continue
  xx=x0+(a-50)/50*(x1-x0);yy=y0-(y0-y1)*min(w,200)/200
  pts.append((xx,yy))
 d.line(pts,fill=BLUE,width=5,joint='curve')
 # points
 for a,w,lab,dy in [(60,15,'60 → 15ms',-34),(90,90,'90 → 90ms',-34),(95,190,'95 → 190ms',-34)]:
  xx=x0+(a-50)/50*(x1-x0);yy=y0-(y0-y1)*w/200
  d.ellipse([xx-7,yy-7,xx+7,yy+7],fill=GREEN,outline=WHITE,width=3)
  d.text((xx,yy+dy),lab,font=F(13),fill=GREEN,anchor='mm')
 # right facts
 facts=[('15 → 90 ms',['到达 60 → 90：','等待变为 6 倍'],GREEN),('190 ms',['到达 95：约为 60 时','的 12.67 倍'],GOLD),('ρ ≥ 1',['系统没有有限稳态等待，','不能外推成具体延迟'],RED)]
 y=194
 for big,lines,c in facts:
  card(d,[860,y,1224,y+148],c)
  d.text((886,y+18),big,font=F(27),fill=c)
  yy=y+72
  for ch in lines:d.text((886,yy),ch,font=F(13.5,False),fill=INK);yy+=28
  y+=166
 save(im,'02-queue-evidence.png')
if __name__=='__main__':pipeline();queue()
