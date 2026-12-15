#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""agency-agents 进阶篇配图（浅色 lapis 风，1280x800）。纯文本 agent 库无真实截图，全自制原理图。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT = os.path.join(os.path.dirname(__file__), "images")
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 800
BG="#eef3fb"; CARD="#ffffff"; INK="#1f2d42"; SUB="#5b6b82"; LINE="#d6e0f0"
LAPIS="#4870ac"; LAPIS_D="#2f5285"; LAPIS_L="#e3ecfa"
GREEN="#2f8f5b"; GREEN_L="#e3f4ea"; ORANGE="#c07a2e"; ORANGE_L="#fbeede"
PURPLE="#7a5bb0"; PURPLE_L="#efe9f9"; GOLD="#b8862f"; RED="#c0504d"; GRAY="#7a8699"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,7],fill=LAPIS); d.rectangle([0,7,W//3,7],fill=GREEN)
    return img,d
def title(d,k,t,sub=None):
    d.text((60,40),k,font=F(21),fill=LAPIS)
    d.text((60,76),t,font=F(26),fill=INK)
    if sub: d.text((60,122),sub,font=F(16,False),fill=SUB)
    d.line([60,164,W-60,164],fill=LINE,width=2)
def footer(d,n):
    d.text((60,H-38),"agency-agents 进阶篇 · 数据来自 GitHub API 与本机 shell 脚本实测（2026-12-15）",font=F(13,False),fill=GRAY)
    d.text((W-104,H-42),f"{n:02d} / 05",font=F(19),fill=LAPIS)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def term(d,b,lines):
    card(d,b,outline=LINE); x0,y0,x1,y1=b
    d.rounded_rectangle([x0,y0,x1,y0+34],radius=14,fill=LAPIS_D); d.rectangle([x0,y0+18,x1,y0+34],fill=LAPIS_D)
    for i,c in enumerate([RED,GOLD,GREEN]): d.ellipse([x0+16+i*24,y0+12,x0+28+i*24,y0+24],fill=c)
    yy=y0+52
    for txt,c in lines: d.text((x0+22,yy),txt,font=F(15),fill=c); yy+=28
def save(img,n): p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"UPDATE · 五个月后再看这个 17.5 万星仓库","2026-07 旧稿讲 238 个专家怎么装，这次只讲它长成了什么样","MIT · Shell/Python 工具链 · 仍是无代码依赖的纯 Markdown agent 库")
    rows=[
        ("带人格的专家 agent","238 个","283 个（+45）",LAPIS),
        ("专业分区 division","17 个","18 个",GREEN),
        ("可一键铺设的 AI 工具","15 个","17 个",PURPLE),
        ("交付方式","clone + 脚本","新增官方原生桌面 App",ORANGE),
        ("中文化","无系统支持","152 个 agent 中文名映射",GOLD),
    ]
    y=196
    d.text((80,y),"维度",font=F(15),fill=SUB); d.text((520,y),"2026-07 旧稿",font=F(15),fill=SUB); d.text((880,y),"2026-12 当前",font=F(15),fill=LAPIS)
    y+=30
    for k,old,new,c in rows:
        card(d,[56,y,1224,y+78],outline=c,w=2); d.rectangle([56,y,62,y+78],fill=c)
        d.text((84,y+26),k,font=F(16),fill=INK)
        d.text((520,y+26),old,font=F(15),fill=SUB)
        d.text((880,y+26),new,font=F(16),fill=c)
        y+=90
    card(d,[56,660,1224,712],outline=GRAY,fill=LAPIS_L)
    d.text((84,676),"口径说明：283 为 18 个 division 内带 frontmatter 的 roster agent 数（仓库自测也用此值）；另有 examples 等非目录资产。",font=F(14),fill=INK)
    footer(d,1); save(img,"01-update-delta.png")

def img2():
    img,d=base()
    title(d,"ROSTER · 18 个专业分区，283 个专家怎么分布","工程与专家库最大，营销/游戏/GIS 等垂直领域成体系增长","每个 agent 都是带 frontmatter、人格、流程和交付物的独立 Markdown")
    data=[("engineering",66,LAPIS),("specialized",59,PURPLE),("marketing",37,ORANGE),
          ("game-development",21,GOLD),("gis",13,GREEN),("security",12,RED),
          ("design",10,PURPLE),("testing",9,GOLD),("sales",9,GREEN),
          ("paid-media",7,ORANGE),("project-management",7,LAPIS),("support",6,GREEN),
          ("spatial-computing",6,"#06B6D4"),("product",6,"#D946EF"),("academic",6,"#8B5CF6"),
          ("finance",5,GREEN),("healthcare",3,"#0D9488"),("research",1,"#7C3AED")]
    maxv=max(v for _,v,_ in data); x0=210; x1=1180; bh=21; gap=3; y=184
    for name,v,c in data:
        d.text((70,y+2),name,font=F(12,False),fill=INK)
        w=int((x1-x0)*v/maxv)
        d.rounded_rectangle([x0,y,x0+w,y+bh],radius=5,fill=c)
        d.text((x0+w+8,y+2),str(v),font=F(12),fill=c)
        y+=bh+gap
    card(d,[56,668,1224,720],outline=GRAY,fill=ORANGE_L)
    d.text((80,680),"divisions.json 是唯一事实源：CI 的 check-divisions 校验目录、脚本、CI 路径过滤三者一致，不一致直接构建失败。",font=F(13),fill=INK)
    footer(d,2); save(img,"02-divisions-map.png")

def img3():
    img,d=base()
    title(d,"NEW · 从命令行到官方原生 App 的两条安装路径","老路径 convert.sh + install.sh 仍在，新路径点几下鼠标即可","同一份 agent 源，渲染成 17 种工具各自的格式")
    # 左：脚本路径
    card(d,[56,196,610,600],outline=LAPIS,w=2)
    d.rounded_rectangle([56,196,610,248],radius=14,fill=LAPIS); d.rectangle([56,226,610,248],fill=LAPIS)
    d.text((80,208),"路径 A：脚本（适合 CI / 极客）",font=F(17),fill="#fff")
    for i,t in enumerate(["clone 仓库","convert.sh 渲染 17 种工具格式","install.sh 选工具/分区/单个 agent","支持 --dry-run、--link、清单批量","Hermes 走懒加载 router 插件"]):
        d.ellipse([84,282+i*56,98,296+i*56],fill=LAPIS); d.text((112,276+i*56),t,font=F(15),fill=INK)
    # 右：App 路径
    card(d,[670,196,1224,600],outline=GREEN,w=2)
    d.rounded_rectangle([670,196,1224,248],radius=14,fill=GREEN); d.rectangle([670,226,1224,248],fill=GREEN)
    d.text((694,208),"路径 B：官方桌面 App（新增）",font=F(17),fill="#fff")
    for i,t in enumerate(["macOS / Linux / Windows 原生应用","图形界面浏览全部 283 个专家","点击即装进 Claude Code/Cursor 等","无需 clone、无需跑脚本","自动更新，随仓库 roster 同步"]):
        d.ellipse([698,282+i*56,712,296+i*56],fill=GREEN); d.text((726,276+i*56),t,font=F(15),fill=INK)
    card(d,[56,620,1224,712],outline=PURPLE,fill=PURPLE_L)
    d.text((84,638),"底层契约不变：tools.json 定义每种工具的 detect 目录、渲染 format、安装机制（per-agent / roster / plugin）。",font=F(14),fill=INK)
    d.text((84,672),"相同 format 名保证字节级一致输出；App 与脚本读的是同一份事实源，不会出现两套 agent 漂移。",font=F(14),fill=SUB)
    footer(d,3); save(img,"03-app-vs-script.png")

def img4():
    img,d=base()
    title(d,"EVIDENCE · 无头服务器实跑：21 个测试脚本全过","这个仓库没有编译型测试，质量靠一整套 shell CI 自检脚本守护","我踩了两个环境坑，排除后全部转绿，过程如实记录")
    term(d,[56,190,1224,560],[
        ("$ bash scripts/check-divisions.sh   # PASSED: 18 divisions 一致",GREEN),
        ("$ bash scripts/check-tools.sh       # PASSED: 17 tools 跨 json/install/convert 一致",GREEN),
        ("$ bash scripts/check-runbooks.sh     # 4 runbooks、64 个 agent 引用全部可解析",GREEN),
        ("$ bash scripts/lint-agents.sh        # 0 error，58 warning（283 文件，建议性段落缺失）",GREEN),
        ("$ for t in scripts/test-*.sh; do bash $t; done   # 21 个测试脚本",LAPIS_D),
        ("test-convert-outputs：32 passed（283 roster agents × 15 工具渲染）",GREEN),
        ("干净环境最终：21/21 全部通过",GREEN),
        ("坑1：默认 python3 是 3.14 venv 缺 PyYAML → 换 /usr/bin/python3.11 后转绿",ORANGE),
        ("坑2：本机 HERMES_HOME 污染隔离测试 → env -u HERMES_HOME 模拟干净 CI 后转绿",ORANGE),
    ])
    card(d,[56,580,1224,700],outline=LAPIS,fill=LAPIS_L)
    d.text((84,598),"边界：这是纯 Markdown + shell 仓库，没有单元测试框架意义上的断言库；验证的是目录一致性、frontmatter、转换正确性、安装隔离等工程契约。",font=F(14),fill=INK)
    d.text((84,636),"测试期间曾误写入真实 ~/.hermes，已彻底清理并复核 config.yaml 与 plugins 目录无残留。",font=F(14),fill=SUB)
    footer(d,4); save(img,"04-test-evidence.png")

def img5():
    img,d=base()
    title(d,"VERDICT · 五个月进化后，谁该用、怎么用最稳","从「prompt 合集」进化成有 App、有 i18n、有 CI 契约的 agent 目录","MIT 开源，但仍需理解懒加载与工具上限，别一次全装")
    card(d,[56,196,600,560],outline=GREEN,fill=GREEN_L)
    d.text((80,214),"适合现在用",font=F(19),fill=GREEN); yy=256
    for it in ["想给 Claude Code/Cursor 等批量配专家角色的人","多职能小团队，需要营销/工程/财务成套 agent","偏好官方 App 图形化、不想碰命令行的用户","需要中文 agent 名与描述的中文团队","看重 CI 一致性、供应链可审计的团队"]:
        d.ellipse([80,yy+8,94,yy+22],fill=GREEN); d.text((108,yy),it,font=F(14),fill=INK); yy+=56
    card(d,[624,196,1224,560],outline=ORANGE,fill=ORANGE_L)
    d.text((648,214),"注意 / 再等等",font=F(19),fill=ORANGE); yy=256
    for it in ["296 个 open issue，高速迭代期内容可能频繁调整","部分工具有 agent 数量上限（如 OpenCode 119），需筛选","58 个 lint warning 说明部分专家段落还不齐","原生 App 是独立仓库 agency-agents-app，需单独评估","agent 质量参差，关键场景仍要人工复核交付物"]:
        d.ellipse([648,yy+8,662,yy+22],fill=ORANGE); d.text((676,yy),it,font=F(14),fill=INK); yy+=56
    card(d,[56,580,1224,700],outline=GOLD,fill=ORANGE_L)
    d.text((84,598),"最稳用法：用 App 或 --dry-run 先浏览，按 division 小批量安装；Hermes 用懒加载 router 避免一次塞入数百个 skill；",font=F(14),fill=INK)
    d.text((84,634),"把它当「可筛选的专家目录」而非「全量启用的魔法」，结合自己的工作流挑 10-30 个高频角色收益最大。",font=F(14),fill=SUB)
    footer(d,5); save(img,"05-verdict.png")

if __name__=="__main__":
    for fn in (img1,img2,img3,img4,img5): fn()
    print("ALL 5 AGENCY-AGENTS LIGHT IMAGES DONE")
