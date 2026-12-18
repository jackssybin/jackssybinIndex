#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os
BASE=os.path.dirname(__file__); OUT=os.path.join(BASE,"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#eef3f8"; CARD="#fff"; INK="#1d2b3a"; SUB="#5c6d7e"; LINE="#d5e0eb"
BLUE="#3f6f9f"; BLUE_D="#2c5075"; BLUE_L="#e5eef7"; GREEN="#2e8060"; GREEN_L="#e4f3ec"
ORANGE="#b5752d"; ORANGE_L="#faeee0"; PURPLE="#7259a8"; PURPLE_L="#eee9f8"; RED="#b6534f"; GRAY="#7b8794"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
 im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im); d.rectangle([0,0,W,7],fill=BLUE); d.rectangle([0,7,W//3,7],fill=GREEN); return im,d
def title(d,k,t,sub=None):
 d.text((60,40),k,font=F(20),fill=BLUE); d.text((60,76),t,font=F(25),fill=INK)
 if sub: d.text((60,121),sub,font=F(15,False),fill=SUB)
 d.line([60,162,W-60,162],fill=LINE,width=2)
def footer(d,n,total=4):
 d.text((60,H-37),"OpenWorker 实测 · GitHub API、CLI/本地服务、pytest 与 SDK 测试（2026-12-18）",font=F(12,False),fill=GRAY)
 d.text((W-104,H-42),f"{n:02d} / {total:02d}",font=F(18),fill=BLUE)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def save(im,n): p=os.path.join(OUT,n); im.save(p); print("saved",p)

def architecture():
 im,d=base(); title(d,"TWO ENGINES · 先分清产品线","桌面 App 与 harness SDK 不是同一个 Python/Rust 引擎","日常办公、开发自己的 Agent 应用、组织编码团队，对应三种不同入口")
 # left desktop
 card(d,[56,194,616,588],outline=BLUE,w=2)
 d.rounded_rectangle([56,194,616,248],radius=14,fill=BLUE); d.rectangle([56,224,616,248],fill=BLUE)
 d.text((80,207),"Desktop App · Python 引擎",font=F(19),fill="#fff")
 rows=[("界面","React + Tauri 原生外壳 / GUI"),("后端","本地 Python agent server，基于 aisuite"),("生态","25+ 连接器、MCP、记忆、定时自动化"),("模型","OpenAI/Claude/Gemini/OpenRouter/Ollama 等"),("安装","macOS 签名公证包；Windows 安装包"),("适合","研究、写作、整理文件、代码审查、Slack 委派")]
 y=270
 for k,v in rows:
  d.text((82,y),k,font=F(13),fill=BLUE); d.text((138,y),v,font=F(13),fill=INK); y+=48
 # right sdk
 card(d,[664,194,1224,588],outline=PURPLE,w=2)
 d.rounded_rectangle([664,194,1224,248],radius=14,fill=PURPLE); d.rectangle([664,224,1224,248],fill=PURPLE)
 d.text((688,207),"harness SDK · Rust 引擎",font=F(19),fill="#fff")
 rows2=[("接口","TypeScript SDK / Rust in-process"),("负责","agent loop、工具调用、审批、流式事件"),("会话","持久化 session，可加子 agent 与团队"),("隔离","可选 OpenShell；模型凭据由应用配置"),("版本","npm 发布 0.1.0-beta.6；仓库 beta.7"),("适合","把 Agent 能力嵌进自己的桌面/Web/本地工具")]
 y=270
 for k,v in rows2:
  d.text((690,y),k,font=F(13),fill=PURPLE); d.text((746,y),v,font=F(13),fill=INK); y+=48
 card(d,[56,610,1224,704],outline=GREEN,fill=GREEN_L)
 d.text((82,627),"第三个入口：WorkerBots 终端——workerbots 启动项目团队，workerbots solo 直接编码对话。",font=F(15),fill=INK)
 d.text((82,661),"注意：README 明确说明 Desktop 的 Python 引擎与 SDK 的 Rust 引擎相互独立，不要把 SDK 示例当成桌面端启动命令。",font=F(14),fill=SUB)
 footer(d,1); save(im,"01-architecture.png")

def governance():
 im,d=base(); title(d,"GOVERNED BY DESIGN · 权限是架构","四道控制：硬底线、渐进授权、自动审查、审计与沙箱","local-first 不等于离线；云端模型和第三方连接器仍会收发相应数据")
 items=[
  ("01","硬底线","危险、不可逆操作保留人工确认；\nOpenWorker 自身设置等自我保护不可由提示词放行",RED),
  ("02","渐进授权","默认逐次询问；一次性批准可累积为\n常驻规则、配置允许清单，且可见、可撤销",BLUE),
  ("03","自动审查","reviewer 只能把“询问”变“允许”，\n不能把“已阻止”变允许；反复误判会熔断",ORANGE),
  ("04","审计与沙箱","每次工具调用记录批准来源；OpenShell\n仅挂载会话目录、限制网络，且不放入密钥",GREEN),
 ]
 positions=[(56,198),(664,198),(56,408),(664,408)]
 for (num,head,desc,c),(x,y) in zip(items,positions):
  card(d,[x,y,x+560,y+184],outline=c,w=2)
  d.rounded_rectangle([x+20,y+22,x+78,y+80],radius=14,fill=c)
  d.text((x+32,y+34),num,font=F(20),fill="#fff")
  d.text((x+98,y+26),head,font=F(20),fill=c)
  yy=y+78
  for line in desc.split("\n"): d.text((x+26,yy),line,font=F(14,False),fill=INK); yy+=30
 card(d,[56,616,1224,704],outline=GRAY,fill=ORANGE_L)
 d.text((82,632),"不要误读：auto-approve 不是关闭安全规则，且每次审查会额外调用一次模型；无人值守任务的询问会进入收件箱等待人工回答。",font=F(14),fill=INK)
 d.text((82,666),"bypass / dangerously-bypass 面向一次性容器或测试机，后者需服务端显式参数，不会出现在桌面模式选择器中。",font=F(14),fill=SUB)
 footer(d,2); save(im,"02-governance.png")

def quickstart():
 im,d=base(); title(d,"QUICKSTART · 三条上手路径","普通用户优先桌面安装；无头服务器可跑源码后端与 CLI","先选模型，再限定工作目录；第一个任务不要连接邮箱、Slack 等账号")
 cols=[
  ("A · 桌面 App",BLUE,["1. 官网下载 macOS / Windows 包","2. Settings → Models & Keys 配模型","3. 选择一个笔记文件夹作为工作区","4. 输入任务，逐项检查批准请求"]),
  ("B · 源码后端 / CLI",GREEN,["Python 3.10+、Node 20+、Rust（桌面壳）","bash packaging/setup_dev_env.sh",".venv/bin/python -m coworker.server.run \\","  --cwd ~/some/project --port 8765","UI：cd surfaces/gui && npm run dev"]),
  ("C · harness SDK",PURPLE,["npm install @openworkerai/harness-sdk","Harness.start({ sandbox: 'off' })","setModelProvider + createAgent","newSession().run(prompt)","真实模型调用需你自己的模型密钥"]),
 ]
 x=56
 for head,c,lines in cols:
  card(d,[x,198,x+376,558],outline=c,w=2)
  d.rounded_rectangle([x,198,x+376,250],radius=14,fill=c); d.rectangle([x,226,x+376,250],fill=c)
  d.text((x+20,210),head,font=F(17),fill="#fff")
  yy=278
  for line in lines:
   for sub in line.split("\n"):
    d.text((x+20,yy),sub,font=F(12.5 if len(sub)>38 else 13,False),fill=INK); yy+=31
   yy+=8
  x+=398
 card(d,[56,580,1224,704],outline=ORANGE,fill=ORANGE_L)
 d.text((82,598),"可直接照抄的第一个任务（官方示例改造）",font=F(15),fill=ORANGE)
 d.text((82,632),"读取这个文件夹里的会议笔记，生成一页 brief.md：列出决策、未决问题、下一步和负责人。",font=F(15),fill=INK)
 d.text((82,666),"不要修改原始笔记；写入 brief.md 前先询问我。先从小目录开始，别一开始授权整个 home。",font=F(14),fill=SUB)
 footer(d,3); save(im,"03-quickstart.png")

if __name__=="__main__":
 architecture(); governance(); quickstart()
