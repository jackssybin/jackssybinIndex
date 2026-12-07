#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Game-Anything 六张配图 — 教育游戏活力风（深靛青+青绿+奖励金），1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#141628"; CARD="#1e2140"; TEAL="#2dd4bf"; GOLD="#fbbf24"; PURPLE="#a78bfa"; PINK="#f472b6"; BLUE="#60a5fa"; TEXT="#eef0ff"; MUTED="#9aa0c3"; LINE="#343859"; RED="#f87171"; GREEN="#4ade80"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,7],fill=TEAL); d.rectangle([0,7,W//3,7],fill=GOLD)
    return img,d
def title(d,k,t,sub=None):
    d.text((60,40),k,font=F(21),fill=TEAL)
    d.text((60,76),t,font=F(29),fill=TEXT)
    if sub: d.text((60,126),sub,font=F(18,False),fill=MUTED)
    d.line([60,170,W-60,170],fill=LINE,width=2)
def footer(d,n):
    d.text((60,H-38),"Game-Anything · 无头服务器真实 npm ci / pytest / ga arena，数据来自测试运行器与 agent 环境",font=F(14,False),fill=MUTED)
    d.text((W-104,H-42),f"{n:02d} / 06",font=F(19),fill=TEAL)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=16,fill=fill,outline=outline,width=w)
def term(d,b,lines):
    card(d,b,outline=LINE)
    x0,y0,x1,y1=b
    d.rounded_rectangle([x0,y0,x1,y0+34],radius=16,fill="#262a4d"); d.rectangle([x0,y0+18,x1,y0+34],fill="#262a4d")
    for i,c in enumerate([RED,GOLD,GREEN]): d.ellipse([x0+16+i*24,y0+12,x0+28+i*24,y0+24],fill=c)
    yy=y0+52
    for txt,c in lines:
        d.text((x0+22,yy),txt,font=F(15),fill=c); yy+=28
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"POSITIONING · 三种做教育游戏的路线","港大实验室：把游戏变成可训练的 AI 环境","人和 agent 共用同一套规则、种子和奖励")
    cols=[("一次性 AI 生成游戏",MUTED,["提示词生成、产物不可复现","规则散落在脚本里","没有标准化观测/动作接口","agent 无法接入训练"]),
          ("普通网页教育游戏",GOLD,["人能玩但 agent 无关","奖励逻辑不对外暴露","难度靠手工调、难量化","换个游戏重做一套"]),
          ("Game-Anything",TEAL,["ga.json 声明观测/动作/种子","同一模拟既给人也给 agent","reset/step/reward 完全一致","内置 Q-learning/PPO 基线"])]
    x=56
    for t,c,items in cols:
        card(d,[x,212,x+372,700],outline=c,w=3)
        d.rounded_rectangle([x,212,x+372,276],radius=16,fill=c); d.rectangle([x,252,x+372,276],fill=c)
        d.text((x+16,230),t,font=F(18),fill=BG)
        yy=312
        for it in items:
            d.ellipse([x+20,yy+7,x+34,yy+21],fill=c); d.text((x+48,yy),it,font=F(15),fill=TEXT); yy+=78
        x+=396
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ENVIRONMENT · 无头环境的依赖踩坑链","证据①③：从 npm ci 到双语言测试全绿","OpenCloudOS · Node 22 · Python 3.14 · 无显示器")
    term(d,[56,204,1224,610],[
        ("$ npm ci                       # 一次成功，found 0 vulnerabilities",GREEN),
        ("$ node harness/cli/ga.mjs doctor",TEXT),
        ("  Headless runtime: PASS   Playwright Chromium: Browser failed to start",GOLD),
        ("  Model hosts: codex/claude/workbuddy/gemini = not configured",MUTED),
        ("error: ERR_TEST_FAILURE — Executable doesn't exist ... chrome-headless-shell",RED),
        ("$ npx playwright install chromium --only-shell",BLUE),
        ("  BEWARE: OS not officially supported; fallback build for ubuntu24.04",GOLD),
        ("# Python 首跑 25 passed, 1 failed：Python 端要完整 chromium 不是 shell",RED),
        ("$ npx playwright install chromium   # 补完整版",BLUE),
        ("$ uv pip install -e 'harness/agent-api/python[multiagent,verifiers]'",BLUE),
        ("  → node 392 过 / python 54 过，全绿",GREEN),
    ])
    card(d,[56,634,1224,714],outline=TEAL)
    d.text((84,652),"要点：headless shell 与完整 chromium 是两套产物，Node 测试和 Python 测试要求不同；",font=F(16),fill=TEXT)
    d.text((84,684),"doctor 把'没装浏览器''没配 AI host'分开报告，是诚实自检而非含糊报错。",font=F(16),fill=MUTED)
    footer(d,2); save(img,"02-env-pitfalls.png")

def img3():
    img,d=base()
    title(d,"E2E TASK · 用官方客户端驱动一个游戏","证据②④：agent 通过 API 真的玩了滑翔机","无 mock：真实 spawn ga env 子进程走 JSON Lines")
    steps=[("① describe",TEAL,["环境声明动作空间","5 个动作 wait/faster","slower/steeper/","shallower"]),
           ("② reset 种子",GOLD,["reset({seed:42})","固定种子可复现","返回 task 与","初始观测"]),
           ("③ 循环 step",PURPLE,["每步 legal() 取合法动作","step(action) 推进","返回观测+奖励+done","连走 60 步"]),
           ("④ 观测验证",BLUE,["8 个真实物理字段","day/altitude/airspeed","agl/bank/target 等","E2E_OK 断言通过"])]
    x=56
    for i,(t,c,items) in enumerate(steps):
        card(d,[x,212,x+280,520],outline=c)
        d.text((x+16,232),t,font=F(19),fill=c)
        yy=290
        for it in items:
            d.text((x+16,yy),"· "+it,font=F(14),fill=TEXT); yy+=40
        if i<3: d.polygon([(x+286,356),(x+302,364),(x+286,372)],fill=MUTED)
        x+=302
    term(d,[56,544,1224,706],[
        ("$ node e2e-glider.mjs",TEXT),
        ("steps_played=60  observation_keys=[day,phase,distance,altitude,agl,airspeed,target,bank]  E2E_OK",GREEN),
    ])
    footer(d,3); save(img,"03-e2e-agent.png")

def img4():
    img,d=base()
    title(d,"ARENA · 策略对照实验","证据⑤：懂飞行力学的 agent 完胜随机","同种子 1/2/3，固定任务可复现")
    card(d,[56,212,612,560],outline=GREEN)
    d.text((84,234),"informed 规则策略（MacCready 爬升理论）",font=F(19),fill=GREEN)
    for i,(k,v) in enumerate([("胜局","3 / 3"),("胜率","1.0（100%）"),("依据","FAA-H-8083-13 飞行手册"),("决策","气流中盘旋、下沉区加速"),("评估命令","ga arena --policies informed")]):
        d.text((84,292+i*46),k,font=F(16),fill=MUTED); d.text((380,290+i*46),v,font=F(16),fill=TEXT)
    card(d,[644,212,1224,560],outline=RED)
    d.text((672,234),"random 随机基线（同种子对照）",font=F(19),fill=RED)
    for i,(k,v) in enumerate([("胜局","0 / 3"),("胜率","0.0（0%）"),("置信区间上界","0.56"),("行为","不读观测随机按动作"),("结论","奖励信号能区分策略优劣")]):
        d.text((672,292+i*46),k,font=F(16),fill=MUTED); d.text((960,290+i*46),v,font=F(16),fill=TEXT)
    card(d,[56,584,1224,706],outline=GOLD,fill="#2a2516")
    d.text((84,604),"为什么这个对照是硬证据：如果随机也能赢，说明奖励设计失效；100% 对 0% 的悬殊差距，",font=F(16),fill=TEXT)
    d.text((84,638),"证明环境的规则与奖励确实在奖励'正确知识'——这正是教育游戏可训练性的工程验证。",font=F(16),fill=GOLD)
    footer(d,4); save(img,"04-arena-control.png")

def img5():
    img,d=base()
    title(d,"ARCHITECTURE · 五层结构与双语言 SDK","一套模拟，人在浏览器、agent 走 API","从技能手册到发布平台的完整流水线")
    card(d,[56,212,612,692],outline=TEAL)
    d.text((84,234),"五个分层",font=F(20),fill=TEAL)
    packs=["Skills：34 个工作室手册技能","ga CLI：创建/校验/打包/训练","Kits：风格包+题材+引擎模板","Agent API：JS 与 Python 双客户端","GameHub：游玩/分享/提交平台"]
    for i,p in enumerate(packs):
        d.rounded_rectangle([84,288+i*72,584,336+i*72],radius=10,fill=BG,outline=LINE,width=1)
        d.text((100,297+i*72),p,font=F(15),fill=TEXT)
    card(d,[644,212,1224,692],outline=PURPLE)
    d.text((672,234),"agent 训练机制",font=F(20),fill=PURPLE)
    pts=["ga.json 声明观测/动作/难度/种子划分","reset 启动固定种子任务","step 应用合法动作返回观测与奖励","held-out 任务检验真实学习（非背题）","arena 固定种子评估、window 找 20-80% 区间","evolve 用训练/选择分离任务迭代策略","基线含 random/greedy/Q-learning/PPO","浏览器与 headless 跑同一份规则代码"]
    yy=286
    for s in pts:
        d.ellipse([672,yy+7,686,yy+21],fill=PURPLE); d.text((700,yy),s,font=F(15),fill=TEXT); yy+=46
    footer(d,5); save(img,"05-architecture.png")

def img6():
    img,d=base()
    title(d,"EVIDENCE & LIMITS · 能验证的给数据，不能的明说","双语言 447 个测试与真实 agent 对照","不把一天龄项目包装成成熟产品")
    card(d,[56,212,612,700],outline=GREEN)
    d.text((84,234),"实测产出（可核验）",font=F(21),fill=GREEN)
    facts=[("392/393","node 纯逻辑用例通过，1 平台跳过"),("54","Python 测试全绿（含多智能体）"),("16","内置上线教育游戏"),("3:0","informed 对 random 胜局"),("60 步","glider 真实 agent episode"),("0 漏洞","npm ci 依赖审计")]
    yy=294
    for a,b in facts:
        d.text((84,yy),a,font=F(22),fill=GOLD); d.text((246,yy+5),b,font=F(14),fill=TEXT); yy+=62
    card(d,[644,212,1224,700],outline=RED)
    d.text((672,234),"边界与免责（证据⑥）",font=F(21),fill=RED)
    lim=["项目仅约一天龄、0 个 GitHub release、2 贡献者","116 个 node 测试中 53 个依赖浏览器，未做全量分片","LLM host 未配置，AI 自动生成游戏路径未测","16 游戏只深度验证 glider 一个 agent 环境","playwright 用 OS 回退构建，非官方支持组合","教育效果/真实学习收益无法在本地实测","310MB 仓库含游戏素材，体积偏大","学术背书强但长期维护仍需观察"]
    yy=284
    for s in lim:
        d.text((672,yy),"· "+s,font=F(14,False),fill=TEXT); yy+=46
    footer(d,6); save(img,"06-evidence-limits.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
