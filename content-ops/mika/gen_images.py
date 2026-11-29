#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mika 六张配图 — 电光紫+安卓绿，深紫黑移动端卡片风。1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#13111c"; CARD="#1d1930"; PURPLE="#9b6bff"; GREEN="#3ddc84"; BLUE="#4cc2ff"; AMBER="#ffb454"
TEXT="#eceaf5"; MUTED="#9690ab"; LINE="#2e2845"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,6],fill=PURPLE); d.rectangle([0,6,W//3,6],fill=GREEN)
    return img,d
def title(d,k,t,sub=None):
    d.text((64,46),k,font=F(22),fill=GREEN)
    d.text((64,82),t,font=F(36),fill=TEXT)
    if sub: d.text((64,138),sub,font=F(20,False),fill=MUTED)
    d.line([64,188,W-64,188],fill=LINE,width=2)
def footer(d,n):
    d.text((64,H-42),"Mika · 数据来自本地克隆、CI 与测试核验",font=F(17,False),fill=MUTED)
    d.text((W-110,H-46),f"{n:02d} / 06",font=F(20),fill=PURPLE)
def card(d,b,fill=CARD,outline=LINE): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=2)
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"POSITIONING · 聊天机器人 ≠ 手机执行体","它不是回答你，而是替你把事做完","在一个你看不见的后台屏幕里操作 App，主屏幕你照常使用")
    card(d,[64,224,600,694])
    d.text((96,248),"普通手机助手/聊天 App",font=F(26),fill=AMBER)
    rows=["只能对话，给建议和文案","要你自己跳转到各 App 手动操作","无法跨应用连续执行","看不到屏幕，不知道点哪里","停在“告诉你怎么做”"]
    y=312
    for s in rows:
        d.rounded_rectangle([96,y,568,y+56],radius=8,fill="#221d33",outline=LINE,width=1)
        d.text((118,y+14),s,font=F(20),fill=TEXT); y+=70
    card(d,[640,224,1216,694],fill="#1a2326",outline=GREEN)
    d.text((672,248),"Mika 手机智能体",font=F(26),fill=GREEN)
    feats=["独立后台屏幕，自己点开 App","看屏幕像人一样找按钮，无需 API","跨应用连续完成整段任务","你照常用手机，小窗随时围观","做完把结果带回原对话"]
    y=316
    for s in feats:
        d.ellipse([676,y+7,692,y+23],fill=GREEN); d.text((710,y),s,font=F(20),fill=TEXT); y+=62
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ARCHITECTURE · Gradle 双模块 + 原生沙箱","42 万行 Kotlin，职责拆得很清楚","app 管界面与系统能力，core 管智能体内核，原生层跑 Linux 沙箱")
    layers=[("app 模块 · 1671 个 Kotlin 文件","Jetpack Compose 界面、无障碍服务、悬浮胶囊、前台服务、12 语言资源",PURPLE,226),
            ("core 模块 · 1108 个 Kotlin 文件","agent 决策、screen 屏幕理解、safety 安全护栏、learn 技能学习、mcp、proactive 定时任务",GREEN,344),
            ("原生层 mikarun（C + JNI）","libmikarun / libproot / libproot_loader，arm64 每会话一个 proot Linux 沙箱",BLUE,462),
            ("模型层（不带模型，自备 key）","20+ provider 预设、ChatGPT/xAI/OpenRouter 登录、Ollama 本地、任意 OpenAI 兼容端点",AMBER,580)]
    for t,de,c,y in layers:
        card(d,[96,y,1184,y+98],outline=c); d.rectangle([96,y,110,y+98],fill=c)
        d.text((140,y+16),t,font=F(23),fill=c); d.text((140,y+56),de,font=F(17,False),fill=TEXT)
    d.text((96,706),"两个 Gradle 模块 :core :app，CI 在每次 push 跑全量 JVM 单元测试",font=F(17,False),fill=MUTED)
    footer(d,2); save(img,"02-architecture.png")

def img3():
    img,d=base()
    title(d,"HOW IT WORKS · 感知—决策—行动闭环","像人一样看屏幕，而不是调 App 的接口","49 个 App、29 个网站的纯文本使用知识，教它每个界面怎么走")
    # 闭环
    steps=[("看屏幕","截图+UI 树理解当前界面",PURPLE),("想步骤","模型按目标拆解动作序列",BLUE),
           ("动手","点击/输入/滑动/分享文本",GREEN),("校验","证据账本核对结果再继续",AMBER)]
    x=96
    for i,(t,de,c) in enumerate(steps):
        card(d,[x,238,x+250,360],outline=c)
        d.text((x+22,262),t,font=F(25),fill=c); d.text((x+22,310),de,font=F(16,False),fill=TEXT)
        if i<3: d.polygon([(x+260,282),(x+276,292),(x+260,302)],fill=MUTED)
        x+=282
    card(d,[96,408,1184,688],outline=PURPLE)
    d.text((128,432),"内置使用知识库（纯文本，不会写代码也能贡献）",font=F(24),fill=PURPLE)
    d.text((128,486),"49 个 App",font=F(30),fill=GREEN); d.text((300,492),"微信、支付宝、淘宝、抖音、小红书、BOSS直聘、美团、Netflix……",font=F(18,False),fill=TEXT)
    d.text((128,556),"29 个网站",font=F(30),fill=BLUE); d.text((300,562),"12306、携程、豆瓣、Gmail、Google Maps、GitHub、YouTube……",font=F(18,False),fill=TEXT)
    d.text((128,626),"没列进去的应用也能用——它靠通用屏幕理解，知识文件只是让熟门应用更稳",font=F(17,False),fill=MUTED)
    footer(d,3); save(img,"03-loop-knowledge.png")

def img4():
    img,d=base()
    title(d,"SAFETY · 手机 Agent 的门槛是护栏","会点按钮不难，敢不敢把手机交给它才是关键","代码里真有三层安全包，而不是 README 上的口号")
    cols=[("gate 确认门",PURPLE,["花钱前必须弹确认","识别删除等不可逆操作","支付/密码/验证码交还用户"]),
          ("guard 守卫",GREEN,["后台屏幕的边界守卫","操作规则硬性约束","风险页面指纹识别"]),
          ("verify 核验",BLUE,["证据账本留痕","结论必须有依据","回答附上来源"])]
    x=96
    for t,c,items in cols:
        card(d,[x,236,x+350,620],outline=c)
        d.rounded_rectangle([x,236,x+350,300],radius=14,fill=c); d.rectangle([x,276,x+350,300],fill=c)
        d.text((x+24,250),t,font=F(23),fill=BG)
        yy=340
        for it in items:
            d.ellipse([x+24,yy+7,x+38,yy+21],fill=c); d.text((x+52,yy),it,font=F(19),fill=TEXT); yy+=72
        x+=380
    card(d,[96,648,1184,706],fill="#2a2418",outline=AMBER)
    d.text((120,662),"默认 Ask 模式：只有下单、付款这类花钱动作才打断你，其余直接做；可切 Autonomous 全自主",font=F(18),fill=AMBER)
    footer(d,4); save(img,"04-safety.png")

def img5():
    img,d=base()
    title(d,"THREE ENTRANCES · 同一个智能体内核","手机、网页、电脑，哪里方便哪里派活","还能通过 MCP 接进 Cursor、Claude Code，飞书也能发任务")
    rows=[("手机端直接说",GREEN,"按住说话或悬浮胶囊双击发当前屏：“这条怎么回？”“记一下”"),
          ("内置浏览器",BLUE,"桌面级浏览器保持登录，在正在看的网页上直接下指令，触屏即停"),
          ("电脑 CLI + Skill",PURPLE,"电脑上的 AI 工具经 CLI 把任务派给手机，支持安装自动化"),
          ("MCP 服务",AMBER,"McpServer 暴露设备/任务/调用工具，Cursor、Claude Code 直连"),
          ("飞书 companion",GREEN,"companions/mika-feishu（Python），在飞书会话里远程派活")]
    y=236
    for t,c,de in rows:
        card(d,[96,y,1184,y+78],outline=c); d.rectangle([96,y,110,y+78],fill=c)
        d.text((140,y+12),t,font=F(22),fill=c); d.text((140,y+46),de,font=F(17,False),fill=TEXT); y+=90
    footer(d,5); save(img,"05-entrances.png")

def img6():
    img,d=base()
    title(d,"EVIDENCE · 工程规模、实测与上手边界","一个月一万星，靠的是测试密度不是演示视频","先看清机型要求和合规边界，再决定装不装")
    card(d,[64,226,620,694],outline=PURPLE)
    d.text((96,250),"代码与测试（本地核验）",font=F(24),fill=PURPLE)
    facts=[("2781","个 Kotlin 文件 / 42.4 万行"),("9731","个 @Test 注解 / 1259 个测试文件"),("8 类","eval 评测：护栏、记忆、不可能任务"),("91 位","贡献者 / 54 个 release / 11 万下载"),("main CI","最近多次全量测试 success")]
    y=312
    for a,b in facts:
        d.text((96,y),a,font=F(27),fill=GREEN); d.text((250,y+6),b,font=F(17,False),fill=TEXT); y+=70
    card(d,[660,226,1216,694],outline=AMBER)
    d.text((692,250),"上手边界（必须知道）",font=F(24),fill=AMBER)
    limits=["聊天/网页/文件：Android 11+","操控 App：Android 12+，推荐 14+","Linux 沙箱：仅 arm64 设备","模型自备 key，主模型须支持 tool call","自动操作第三方 App 可能违反其条款","登录/支付/验证码始终由你本人完成","无 Mika 服务器，数据只到你选的模型商"]
    y=312
    for s in limits:
        d.ellipse([696,y+7,710,y+21],fill=AMBER); d.text((726,y),s,font=F(18),fill=TEXT); y+=52
    footer(d,6); save(img,"06-evidence-limits.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
