#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image,ImageDraw,ImageFont
import os
B=os.path.dirname(__file__);O=B+'/images';os.makedirs(O,exist_ok=True)
FD='/usr/share/fonts/google-noto-cjk/'
def F(s,b=True):return ImageFont.truetype(FD+('NotoSansCJK-Bold.ttc' if b else 'NotoSansCJK-Regular.ttc'),s)
W,H=1280,800;BG='#f8f1e7';CARD='#fffaf4';INK='#3e3028';SUB='#7a6658';LINE='#e5d3c1'
CLAY='#b86545';CLAYD='#88452f';CLAYL='#f3dfd3';GREEN='#5e7d5b';GREENL='#e4ecdf';GOLD='#a77b2d';GOLDL='#f4e9ce';GRAY='#948071';RED='#a64e43'
def base(k,t,sub,n):
 im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im);d.rectangle([0,0,W,7],fill=CLAY);d.rectangle([0,7,W//3,7],fill=GOLD)
 d.text((60,38),k,font=F(19),fill=CLAY);d.text((60,74),t,font=F(25),fill=INK)
 if sub:d.text((60,120),sub,font=F(14,False),fill=SUB)
 d.line([60,162,W-60,162],fill=LINE,width=2)
 d.text((60,H-36),'lemo-animi 实测 · 插件 v0.1.5 / 仓库最后提交 2026-11-23 · 未调用付费生图模型',font=F(12,False),fill=GRAY)
 d.text((W-104,H-42),f'{n:02d} / 02',font=F(18),fill=CLAY)
 return im,d
def card(d,b,c=LINE,fill=CARD,w=2):d.rounded_rectangle(b,radius=16,fill=fill,outline=c,width=w)
def save(im,n):im.save(O+'/'+n);print('saved',n)

def pipeline():
 im,d=base('PIPELINE · 生图负责“像”，代码负责“动”','它不是文本直接生成视频，而是一条可检查的定格合成流水线','八材质风格包提供提示词、光线、机位、配乐与拟音规则；模型和账号成本另计',1)
 steps=[('01','导演方案','故事节拍、镜头表\n时长与生图清单',CLAY),('02','生成素材','角色四视图、动作表\n背景、道具、透明底',GOLD),('03','切片与锚点','8 格动作切为 RGBA\n检查边缘、数量、落点',GREEN),('04','合成与声音','一拍二/三、运镜阴影\n配乐拟音、字幕旁白',CLAY),('05','审片与改版','按时间码写意见\n逐条修复、保留版本',GOLD)]
 x=52;cw=220
 for i,(num,h,desc,c) in enumerate(steps):
  card(d,[x,202,x+cw,442],c)
  d.rounded_rectangle([x,202,x+cw,252],radius=15,fill=c);d.rectangle([x,228,x+cw,252],fill=c)
  d.text((x+16,212),num,font=F(18),fill='#fff');d.text((x+66,213),h,font=F(17),fill='#fff')
  yy=286
  for line in desc.split('\n'):
   # 手动短句，避免溢出
   d.text((x+18,yy),line,font=F(13,False),fill=INK);yy+=38
  if i<4:d.text((x+cw+3,310),'›',font=F(28),fill=SUB)
  x+=238
 card(d,[56,478,610,690],GREEN,GREENL)
 d.text((82,498),'默认交付规格',font=F(18),fill=GREEN)
 for i,t in enumerate(['40 秒、5–8 个镜头、约 20–26 张生图','1920×1080 / 竖屏 1080×1920，24fps','原创配乐与拟音；中文旁白/字幕可选']):
  d.text((82,540+i*39),'• '+t,font=F(13.5,False),fill=INK)
 card(d,[640,478,1224,690],CLAY,CLAYL)
 d.text((666,498),'本次实际验证范围',font=F(18),fill=CLAY)
 for i,t in enumerate(['init 14 秒测试项目，3 镜头 / 168 drawings','640×360 本地渲染，24fps / 336 帧 / 14 秒','提示词、8 风格检查、selfcheck、审片台登记通过']):
  d.text((666,540+i*39),'• '+t,font=F(13.5,False),fill=INK)
 save(im,'01-pipeline-cn.png')

def reality():
 im,d=base('VERIFICATION · 自动检查不等于导演通过','一次零生图冒烟测试，能证明管线可跑，也能暴露草稿与成片的距离','测试使用模板内置占位角色和背景、无配乐；不能用来评价八种材质的真实成片效果',2)
 # left evidence terminal
 card(d,[56,198,744,574],GREEN)
 d.rounded_rectangle([56,198,744,240],radius=15,fill=GREEN);d.rectangle([56,222,744,240],fill=GREEN)
 d.text((82,209),'local smoke test',font=F(14),fill='#fff')
 rows=[('init_film.py --dur 14 --style clay',INK),('INIT_EXIT=0  →  lint: all passed',GREEN),('',INK),
       ('tools/film.py  →  RENDER_EXIT=0',GREEN),('out/local-smoke.mp4',SUB),('640×360 · 24fps · 336 frames · 14.000s',INK),
       ('animi.py stylecheck  →  8 styles passed',GREEN),('selfcheck.py  →  too dark: none',GREEN),
       ('review.py add  →  review.html + WebM 生成',PURPLE if False else CLAY),('',INK),
       ('liveness WARN: 6.83s / 3.42s 画面几乎不动',RED),('占位素材输出到 out/，文件名未带 -draft',RED)]
 y=256
 for txt,c in rows:d.text((82,y),txt or ' ',font=F(13,False),fill=c);y+=24
 # right caution cards
 items=[('1','别把退出码当质量',['selfcheck 退出 0，仍有长静止与空镜；','必须看抽帧和镜头连续性。'],GOLD),('2','别把 MP4 当正式成片',['内置色块未全部登记为缺图，也会写入 out/；','核对 src、生图清单和制作日志。'],CLAY),('3','别忽略授权与环境',['CC BY-NC 4.0，商用需授权；','首次约 1.7GB，Claude 另需生图通道。'],RED)]
 y=198
 for num,h,lines,c in items:
  card(d,[774,y,1224,y+122],c)
  d.ellipse([796,y+15,824,y+43],fill=c);d.text((804,y+19),num,font=F(14),fill='#fff')
  d.text((838,y+15),h,font=F(16),fill=c)
  yy=y+55
  for line in lines:d.text((798,yy),line,font=F(12.5,False),fill=INK);yy+=26
  y+=134
 card(d,[56,612,1224,704],GOLD,GOLDL)
 d.text((82,627),'适合先试：已有 Codex 生图额度、愿意给模型数小时和多次修改的人；想免费离线生成完整成片的人不适合。',font=F(13.5),fill=INK)
 d.text((82,657),'未验证：真实生图一致性、完整配乐/旁白、官方 1080p 时长、审片意见回改、macOS/Windows 与商业授权解释。',font=F(12.5),fill=SUB)
 d.text((82,682),'许可证以仓库 LICENSE 原文为准；个人自媒体收入门槛和客户接单限制不能只看“非商用”三个字。',font=F(12,False),fill=RED)
 save(im,'02-reality-cn.png')

if __name__=='__main__':pipeline();reality()
