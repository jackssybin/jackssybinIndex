#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image,ImageDraw,ImageFont
import os
B=os.path.dirname(__file__);O=B+'/images';os.makedirs(O,exist_ok=True)
FD='/usr/share/fonts/google-noto-cjk/'
def F(s,b=True):return ImageFont.truetype(FD+('NotoSansCJK-Bold.ttc' if b else 'NotoSansCJK-Regular.ttc'),s)
W,H=1280,800;BG='#eef4f8';INK='#17313d';MUT='#5e7480';LINE='#cbdde3';WHITE='#fffefa'
TEAL='#147d73';LTEAL='#dff0eb';BLUE='#356f9b';LBLUE='#e1ebf4';GOLD='#956820';LGOLD='#f5ead3';RED='#a44d43'
def base(k,title,sub,n):
 im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im);d.rectangle([0,0,W,7],fill=TEAL);d.rectangle([0,7,W//3,7],fill=BLUE)
 d.text((58,35),k,font=F(18),fill=TEAL);d.text((58,70),title,font=F(27),fill=INK);d.text((60,119),sub,font=F(14,False),fill=MUT)
 d.line([60,160,W-60,160],fill=LINE,width=2);d.text((58,H-34),'givemotion 0.1.9 · 本机实测 · 960×540 / 30fps · 2026-12-22',font=F(12,False),fill=MUT)
 d.text((W-100,H-40),f'{n:02d} / 02',font=F(17),fill=TEAL);return im,d
def card(d,b,c=LINE,fill=WHITE):d.rounded_rectangle(b,radius=15,fill=fill,outline=c,width=2)
def save(im,name):im.save(O+'/'+name);print(name)

def mechanism():
 im,d=base('WORKFLOW · 网页是源文件，视频是渲染产物','把改视频变成改代码，但“局部更新”取决于失效范围','虚拟时钟让浏览器在指定帧呈现同一状态；check/snapshot 给 Agent 和人检查画面',1)
 # top row
 xs=[56,354,652,950];w=274
 data=[('01','HTML 合成','文字、Logo、图表\nCSS / SVG / Canvas\n无需 React 构建',BLUE),('02','时间与检查','gm.timeline 编排\ncheck 查溢出和对比\nsnapshot 抽关键时刻',TEAL),('03','逐帧渲染','Chrome 虚拟时间\nffmpeg 编码 MP4\n支持并行与分段缓存',GOLD),('04','按意见修改','改文案、颜色、时序\n只让受影响片段失效\n再渲染并复核',BLUE)]
 for x,(num,h,body,c) in zip(xs,data):
  card(d,[x,202,x+w,430],c)
  d.text((x+22,220),num,font=F(17),fill=c);d.text((x+22,254),h,font=F(20),fill=c)
  y=310
  for line in body.split('\n'):d.text((x+22,y),line,font=F(14,False),fill=INK);y+=34
 # contrast bottom
 card(d,[56,464,620,696],BLUE,LBLUE)
 d.text((82,484),'适合：准确、可复现的商业内容',font=F(19),fill=BLUE)
 for i,t in enumerate(['产品片头、UI 演示、代码讲解','真实数字图表、多语言/多名字版本','需要反复改字、改色、改时长的模板']):d.text((82,532+i*37),'• '+t,font=F(14.5,False),fill=INK)
 card(d,[650,464,1224,696],GOLD,LGOLD)
 d.text((676,484),'不适合：直接生成实拍感素材',font=F(19),fill=GOLD)
 for i,t in enumerate(['不会替你拍摄真实人物、海滩或产品镜头','官方 12 风格耗时/token 是 Gemini 测试，不是本机数据','check 通过也不等于故事、节奏和审美通过']):
  # explicit lines fit
  d.text((676,532+i*42),'• '+t,font=F(13.5,False),fill=INK)
 save(im,'01-workflow.png')

def cache():
 im,d=base('CACHE EXPERIMENT · 三次改动，三种失效范围','同一条 10 秒 starter，重跑成本并不相同','本机单次记录，不是严格 benchmark；全局样式会影响所有场景，文案改动只失效第一场景',2)
 rows=[('完全不改，再次渲染','复用 10 / 10 段','重渲 0 帧 · 0.4s',1.0,TEAL,LTEAL),('只改第一场景一句英文','复用 5 / 10 段','重渲 150 帧 · 4.0s',0.5,BLUE,LBLUE),('改全局 --accent 颜色','共享样式变化','重渲 300 帧 · 8.2s',0.0,GOLD,LGOLD)]
 y=204
 for title,mid,right,frac,c,bg in rows:
  card(d,[56,y,1224,y+132],c)
  d.text((82,y+18),title,font=F(19),fill=INK)
  d.text((82,y+64),mid,font=F(17),fill=c)
  d.text((1198,y+64),right,font=F(17),fill=c,anchor='ra')
  # progress bar showing reused fraction
  d.rounded_rectangle([82,y+105,1198,y+117],radius=6,fill='#e4ecef')
  if frac>0:d.rounded_rectangle([82,y+105,82+int(1116*frac),y+117],radius=6,fill=c)
  y+=150
 card(d,[56,662,1224,714],RED,'#f6e6e2')
 d.text((82,675),'另一次首次完整渲染：300 帧 / 9.2s；输出 960×540、30fps、10.000s、633,436 bytes、无音轨。',font=F(14),fill=INK)
 save(im,'02-cache-test.png')
if __name__=='__main__':mechanism();cache()
