#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image,ImageDraw,ImageFont
import os
B=os.path.dirname(__file__);O=os.path.join(B,'images');os.makedirs(O,exist_ok=True)
W,H=1280,800;BG='#eef3f8';CARD='#fff';INK='#1c2d3d';SUB='#5d7082';LINE='#d4e0ea'
BLUE='#3f73a5';BLUED='#294f75';BLUEL='#e4eef7';GREEN='#2e8065';GREENL='#e2f2eb'
ORANGE='#b4772e';ORANGEL='#faeddc';PURPLE='#7159a5';PURPLEL='#eee9f7';RED='#b5524f';GRAY='#7b8b99'
FD='/usr/share/fonts/google-noto-cjk/'
def F(s,b=True):return ImageFont.truetype(FD+('NotoSansCJK-Bold.ttc' if b else 'NotoSansCJK-Regular.ttc'),s)
def base(k,t,sub,n):
 im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im);d.rectangle([0,0,W,7],fill=BLUE);d.rectangle([0,7,W//3,7],fill=GREEN)
 d.text((60,38),k,font=F(19),fill=BLUE);d.text((60,74),t,font=F(25),fill=INK)
 if sub:d.text((60,120),sub,font=F(14,False),fill=SUB)
 d.line([60,162,W-60,162],fill=LINE,width=2)
 d.text((60,H-36),'Token Monitor v0.110.0 实测 · 虚构会话 / 隔离 HOME / 本地 Hub（2026-12-21）',font=F(12,False),fill=GRAY)
 d.text((W-104,H-42),f'{n:02d} / 04',font=F(18),fill=BLUE)
 return im,d
def card(d,b,c=LINE,fill=CARD,w=2):d.rounded_rectangle(b,radius=14,fill=fill,outline=c,width=w)
def save(im,n):p=os.path.join(O,n);im.save(p);print('saved',p)

def architecture():
 im,d=base('ARCHITECTURE · 数据流向','每台设备读自己的日志，Hub 只接收用量摘要','单设备可完全不用 Hub；会话明细留在本机，标题同步默认关闭',1)
 xs=[56,462,868];ws=356
 heads=[('01 · 本机采集',BLUE),('02 · 可选 Hub',PURPLE),('03 · 展示与导出',GREEN)]
 lines=[['Claude Code / Codex / Hermes 等','读取会话日志、数据库或供应商缓存','tokscale 负责部分解析与计价','不上传提示词、回复和源代码'],['Agent / 桌面端上报','Node Hub / 桌面内置 Hub / Worker','SSE 推送，共享密钥保护数据接口','设备 ID 必须唯一，否则互相覆盖'],['菜单栏 / 托盘 / 主窗口','CLI Agent / 多设备 Hub 看板','按工具、模型、项目、会话查看','CSV + JSON 可自行导出']]
 for x,(head,c),ls in zip(xs,heads,lines):
  card(d,[x,198,x+ws,568],c)
  d.rounded_rectangle([x,198,x+ws,252],radius=14,fill=c);d.rectangle([x,228,x+ws,252],fill=c)
  d.text((x+20,211),head,font=F(18),fill='#fff')
  y=282
  for i,line in enumerate(ls):
   # 两行折行
   if len(line)>20:
    cut=19;d.text((x+22,y),line[:cut],font=F(14,False),fill=INK);d.text((x+22,y+27),line[cut:],font=F(14,False),fill=INK);y+=76
   else:d.text((x+22,y+8),line,font=F(14,False),fill=INK);y+=62
 for x in [420,826]:d.text((x,350),'→',font=F(28),fill=SUB)
 card(d,[56,596,1224,704],ORANGE,ORANGEL)
 d.text((82,613),'隐私边界：Token 用量、成本估算、项目名和部分会话元数据会进入同步摘要；每次提问/回复明细默认只在本机读取。',font=F(14),fill=INK)
 d.text((82,647),'标题同步需要 Hub 允许且 Agent 同意，两边默认关闭。额度查询可能需要 Cookie/API Key，应使用专用低权限凭据。',font=F(14),fill=SUB)
 d.text((82,677),'本地优先 ≠ 完全离线：云模型、额度查询、汇率和版本更新仍会访问相应服务。',font=F(13),fill=RED)
 save(im,'01-architecture.png')

def evidence():
 im,d=base('EVIDENCE · 假账单实测','两份虚构 Codex 会话，汇总 400 Token，并完成一次 Hub 上报','未读取真实聊天内容；成本 $0 是价格表未刷新/未计价，不代表模型免费',2)
 # left terminal
 card(d,[56,196,760,612],BLUE)
 d.rounded_rectangle([56,196,760,238],radius=14,fill=BLUED);d.rectangle([56,220,760,238],fill=BLUED)
 d.text((82,207),'agent preview → agent once → /api/devices',font=F(14),fill='#fff')
 rows=[('$ node src/agent/cli.js preview',BLUED),('PREVIEW_EXIT=0',GREEN),('',INK),
       ('today.totalTokens        400',INK),('cacheReadTokens          80',INK),('outputTokens            100',INK),
       ('models.gpt-5.2-codex     400',SUB),('projects.fake-project    400',SUB),('',INK),
       ('$ node src/agent/cli.js once',BLUED),('ONCE_EXIT=0',GREEN),('',INK),
       ('Hub: fake-test-device 已出现',PURPLE),('today / month / allTime = 400',PURPLE)]
 y=258
 for txt,c in rows:d.text((82,y),txt or ' ',font=F(14,False),fill=c);y+=24
 stats=[('2','份虚构会话',BLUE),('400','Token 总量',GREEN),('80','缓存读取',PURPLE),('100','输出 Token',ORANGE)]
 y=196
 for big,small,c in stats:
  card(d,[792,y,1224,y+92],c);d.text((816,y+10),big,font=F(27),fill=c);d.text((816,y+54),small,font=F(13,False),fill=INK);y+=106
 card(d,[56,636,1224,704],GREEN,GREENL)
 d.text((82,650),"另：typecheck 通过；首轮 13210 passed / 3 failed，隔离 HERMES_HOME 后全量复跑 13213 passed / 0 failed。",font=F(13),fill=INK)
 d.text((82,677),"两次均为 13233 项、20 skipped；首轮失败来自真实 Hermes 环境与测试隔离差异，相关两文件单独复跑 19/19。",font=F(12.5,False),fill=SUB)
 save(im,'02-evidence.png')

def costs():
 im,d=base('COST & LIMITS · 两个数字别混淆','本地日志算的是 Token 与估算成本；额度接口查的是账户窗口','“今日用了多少”和“套餐还剩多少”来自不同数据源，支持范围也不同',3)
 cols=[('用量账本',BLUE,['来源：本机 transcript、SQLite、日志','输入 / 输出 / 缓存 / 推理 Token','按模型价格估算 API 成本','项目、会话、设备与时间维度','没有价格时不能把 $0 当免费']),('套餐额度',PURPLE,['来源：供应商账户接口、Cookie 或 Key','5 小时 / 每周 / 月度 / credits','多账号、重置时间和历史曲线','并非所有 57+ 工具都支持额度','凭据权限与过期风险需要单独评估'])]
 x=56
 for head,c,ls in cols:
  card(d,[x,198,x+574,574],c);d.rounded_rectangle([x,198,x+574,252],radius=14,fill=c);d.rectangle([x,228,x+574,252],fill=c)
  d.text((x+24,211),head,font=F(20),fill='#fff');y=284
  for line in ls:
   d.ellipse([x+26,y+8,x+34,y+16],fill=c);d.text((x+48,y),line,font=F(14,False),fill=INK);y+=54
  x+=594
 card(d,[56,600,1224,704],ORANGE,ORANGEL)
 d.text((82,617),'安装后先运行 preview 核对：工具是否 active、Token 是否与预期一致、模型是否被识别、成本是否带 + ?。',font=F(14),fill=INK)
 d.text((82,651),'README 首页写 57+ 工具，功能段仍有 44+ 的旧表述；以支持表、实际数据源和你的版本扫描结果为准。',font=F(13),fill=SUB)
 d.text((82,680),'Claude Code 默认清理旧 transcript；需要长期趋势时，可评估本地用量归档，但别把归档与原始会话明细混为一谈。',font=F(12.5,False),fill=SUB)
 save(im,'03-cost-limits.png')

def install():
 im,d=base('QUICKSTART · 先预览，再决定是否同步','桌面用户装 App 即可；服务器/WSL 更适合 headless Agent 或 npm CLI','Node >= 22.22.0；同一用户只能运行一个采集器，启动前退出桌面 Widget',4)
 card(d,[56,198,610,580],BLUE)
 d.text((82,218),'服务器：源码运行（本次路径）',font=F(18),fill=BLUE)
 code=['git clone <repo>','cd token-monitor','npm ci','','# 只扫描，不上传','npm run agent -- preview','','# 检查数据源与 Hub','npm run agent -- doctor','','# 上报一次','npm run agent:once']
 y=262
 for line in code:d.text((84,y),line or ' ',font=F(13.5,False),fill=INK);y+=27
 card(d,[650,198,1224,580],PURPLE)
 d.text((676,218),'长期使用：npm CLI / 桌面 App',font=F(18),fill=PURPLE)
 items=[('1','npm install -g token-monitor-cli'),('2','tm setup 选择 Agent / Hub / 组合'),('3','tm preview 先核对本地摘要'),('4','tm 启动；或 tm once 定时上报'),('5','多设备使用唯一 DEVICE_ID 与密钥')]
 y=270
 for num,line in items:
  d.ellipse([678,y,706,y+28],fill=PURPLE);d.text((687,y+3),num,font=F(14),fill='#fff');d.text((720,y+2),line,font=F(13.5,False),fill=INK);y+=58
 d.text((678,540),'桌面：macOS / Windows / Linux x64 安装包',font=F(12.5,False),fill=SUB)
 card(d,[56,606,1224,704],RED,'#fbeceb')
 d.text((82,622),'本机踩坑：/etc/localtime 指向无效的 Asia/Beijing，tokscale 报 bucket-timezone；',font=F(13.5),fill=INK)
 d.text((82,652),'仅给进程设置 TZ=Asia/Shanghai 后 preview 成功。无需为了测试改系统时区。',font=F(13.5),fill=SUB)
 d.text((82,680),'本次未验证桌面 GUI、真实供应商额度、多设备公网同步和 iOS 小组件。',font=F(12.5,False),fill=RED)
 save(im,'04-install.png')

if __name__=='__main__':
 architecture();evidence();costs();install()
