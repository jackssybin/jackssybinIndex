#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""handraw-studio 六张配图 — 手绘暖纸风（米白纸底+铅笔墨+马克笔色），1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#f7f3ea"; CARD="#fffdf6"; INK="#2f2a26"; ORANGE="#e8703a"; GREEN="#5a9e57"; BLUE="#4a86c8"; PURPLE="#9b6bb5"; MUTED="#8a8175"; LINE="#e0d8c8"; RED="#d6553f"; GOLD="#d9a441"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,7],fill=ORANGE); d.rectangle([0,7,W//3,7],fill=GREEN)
    return img,d
def title(d,k,t,sub=None):
    d.text((60,40),k,font=F(21),fill=ORANGE)
    d.text((60,76),t,font=F(29),fill=INK)
    if sub: d.text((60,126),sub,font=F(18,False),fill=MUTED)
    d.line([60,170,W-60,170],fill=LINE,width=2)
def footer(d,n):
    d.text((60,H-38),"handraw-studio · 无头服务器真实 HTTP 调用与 ZIP 导出，数据来自运行中的本地服务",font=F(14,False),fill=MUTED)
    d.text((W-104,H-42),f"{n:02d} / 06",font=F(19),fill=ORANGE)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def term(d,b,lines):
    card(d,b,outline=INK)
    x0,y0,x1,y1=b
    d.rounded_rectangle([x0,y0,x1,y0+34],radius=14,fill="#3a352f"); d.rectangle([x0,y0+18,x1,y0+34],fill="#3a352f")
    for i,c in enumerate([RED,GOLD,GREEN]): d.ellipse([x0+16+i*24,y0+12,x0+28+i*24,y0+24],fill=c)
    yy=y0+52
    for txt,c in lines:
        d.text((x0+22,yy),txt,font=F(15),fill=c); yy+=28
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"POSITIONING · 三种做配图的路线","零依赖本机工作台：把风格库、IP、组图收口","数据默认不出本机，区别于 SaaS 生图")
    cols=[("SaaS 生图工具",MUTED,["作品与历史存厂商云端","订阅制、按张计费","风格散、角色一致性弱","换平台资产带不走"]),
          ("零散脚本/提示词",GOLD,["风格靠手抄、难复用","IP 形象每次重新描述","文章配图要手工拼","没有统一导出流程"]),
          ("Handraw Studio",ORANGE,["Node 原生零 npm 依赖","372 风格+个人 IP 固定角色","文章自动规划封面插图","ZIP+Markdown 一键导出"])]
    x=56
    for t,c,items in cols:
        card(d,[x,212,x+372,700],outline=c,w=3)
        d.rounded_rectangle([x,212,x+372,276],radius=14,fill=c); d.rectangle([x,252,x+372,276],fill=c)
        d.text((x+16,230),t,font=F(18),fill="#fffdf6")
        yy=312
        for it in items:
            d.ellipse([x+20,yy+7,x+34,yy+21],fill=c); d.text((x+48,yy),it,font=F(15),fill=INK); yy+=78
        x+=396
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ENVIRONMENT · 启动前必须先补上游数据","证据①③：2.4M 主仓为何一启动就 ENOENT","风格库是外部依赖，不在本仓库里")
    term(d,[56,204,1224,560],[
        ("$ node server.js            # 直接启动",INK),
        ("Error: ENOENT ... handraw-style/skills/handdraw-style-prompter/references/styles.json",RED),
        ("$ npm run validate:catalog  # 数据校验同样崩溃",INK),
        ("ENOENT: styles.json",RED),
        ("# 根因：本仓库只含网站源码，风格/版式/配色在独立上游仓库",MUTED),
        ("$ git clone --depth 1 https://github.com/yang0/handraw-style.git",BLUE),
        ("  -> 113M，含 styles.json/layouts.json/colors.json 与 webp 图",MUTED),
        ("$ HANDRAW_ROOT=../handraw-style npm run validate:catalog",BLUE),
        ("  { styles: 372, layouts: 170, colors: 36, missingImages: [] }",GREEN),
    ])
    card(d,[56,584,1224,714],outline=GREEN)
    d.text((84,604),"要点：HANDRAW_ROOT 注入数据根目录后服务才起来。部署文档若没讲清这一步，",font=F(16),fill=INK)
    d.text((84,638),"新人克隆主仓必然踩 ENOENT——这是本项目最真实的上手门槛。",font=F(16),fill=MUTED)
    footer(d,2); save(img,"02-env-pitfalls.png")

def img3():
    img,d=base()
    title(d,"API MAP · 13 个路由按是否花钱分三类","证据②④：不烧 API 费能验证哪些","把计费的 generate 单独隔离，其余全实测")
    groups=[("只读/状态（已测）",GREEN,["GET /api/catalog 风格库","GET /api/status 供应商状态","GET /api/history 历史","GET /api/characters 角色列表","静态 webp/字体 200"]),
            ("纯逻辑（已测）",BLUE,["POST /api/prompt 提示词编译","POST /api/plan 文章/xhs 规划","POST /api/analyze 标题摘要","确定性、无网络调用"]),
            ("本地存储（已测）",PURPLE,["POST /api/characters 建 IP","POST /api/save-image 存图","POST /api/export-article 出 ZIP","DELETE 角色/历史"]),
            ("在线生图（未测）",RED,["POST /api/generate","真实调用 5 家模型计费","本次刻意不烧 key","README 也仅 Agnes 实测过"])]
    x=56
    for t,c,items in groups:
        card(d,[x,212,x+280,700],outline=c,w=2)
        d.text((x+16,232),t,font=F(16),fill=c)
        yy=286
        for it in items:
            d.text((x+16,yy),"· "+it,font=F(13,False),fill=INK); yy+=52
        x+=302
    footer(d,3); save(img,"03-api-map.png")

def img4():
    img,d=base()
    title(d,"E2E · 不花一分钱跑通本地闭环","证据④：从 IP 角色到图文 ZIP 全链路","用 1x1 PNG data URL 代替真实生图")
    steps=[("① 建 IP 角色",ORANGE,["POST /api/characters","referenceDataUrl 传图","记录脸型/服装特征","列表立即可见"]),
           ("② 本地存图",BLUE,["POST /api/save-image","封面 2.35:1 + 插图","仅校验 data URL 格式","写 storage/images"]),
           ("③ 导出文章",GREEN,["POST /api/export-article","组装封面+插图+正文","返回 zipUrl/mdUrl"]),
           ("④ 验证产物",PURPLE,["ZIP magic = PK","article.md + 编号图","markdown 相对路径正确","E2E_OK"])]
    x=56
    for i,(t,c,items) in enumerate(steps):
        card(d,[x,212,x+280,512],outline=c)
        d.text((x+16,230),t,font=F(18),fill=c)
        yy=286
        for it in items:
            d.text((x+16,yy),"· "+it,font=F(14),fill=INK); yy+=40
        if i<3: d.polygon([(x+286,350),(x+302,358),(x+286,366)],fill=MUTED)
        x+=302
    term(d,[56,536,1224,706],[
        ("zip: application/zip, 834 bytes, magic 'PK' | 内含 article.md / images/01-cover.png / 02-figure.png",GREEN),
        ("踩坑：xhs 规划要 topic/body 不是 article；建角色必须带参考图，否则 400",RED),
    ])
    footer(d,4); save(img,"04-e2e-loop.png")

def img5():
    img,d=base()
    title(d,"DATA CONTRACT · 数据校验与提示词注入","证据⑤：宣称数字逐项对得上","IP 设定真的进了最终提示词")
    card(d,[56,212,612,560],outline=BLUE)
    d.text((84,234),"validate:catalog 客观结果",font=F(20),fill=BLUE)
    for i,(k,v) in enumerate([("风格 styles","372"),("版式 layouts","170"),("配色 colors","36"),("提示词编译","578 组合"),("缺失图 missingImages","[] 空"),("空提示 emptyPrompts","[] 空")]):
        d.text((84,292+i*42),k,font=F(16),fill=MUTED); d.text((400,290+i*42),v,font=F(17),fill=INK)
    card(d,[644,212,1224,560],outline=ORANGE)
    d.text((672,234),"比例契约 & IP 注入",font=F(20),fill=ORANGE)
    pts=["公众号头条封面 → 2.35:1","小红书图文 → 3:4 竖版","文章横图 → 4:3","提示词含风格名+参考作者","含视觉特征与主题色","IP 角色名+脸型服装进入 prompt","固定角色不与其他设定混用","9 种画幅导出尺寸映射"]
    yy=286
    for s in pts:
        d.ellipse([672,yy+7,686,yy+21],fill=ORANGE); d.text((700,yy),s,font=F(15),fill=INK); yy+=32
    card(d,[56,584,1224,706],outline=GREEN,fill="#f2f8ef")
    d.text((84,604),"校验脚本对 372 风格逐一编译提示词并检查示例图是否存在，missingImages 与 emptyPrompts 都为空，",font=F(16),fill=INK)
    d.text((84,638),"说明上游数据与代码契约一致——README 写的数字不是宣传，是可复跑的脚本输出。",font=F(16),fill=GREEN)
    footer(d,5); save(img,"05-data-contract.png")

def img6():
    img,d=base()
    title(d,"EVIDENCE & LIMITS · 实测了什么，没测什么","个人项目的诚实边界","不把'能本地跑'夸成'在线生图很强'")
    card(d,[56,212,612,700],outline=GREEN)
    d.text((84,234),"实测产出（可核验）",font=F(21),fill=GREEN)
    facts=[("7/7","npm run check 语法全过"),("578","风格提示词编译零失败"),("13","API 路由分类验证"),("PK","真实 ZIP 图文导出"),("0","npm 运行依赖、无 node_modules"),("200","首页/静态资源/示例图")]
    yy=294
    for a,b in facts:
        d.text((84,yy),a,font=F(22),fill=ORANGE); d.text((220,yy+5),b,font=F(14),fill=INK); yy+=62
    card(d,[644,212,1224,700],outline=RED)
    d.text((672,234),"边界与免责（证据⑥）",font=F(21),fill=RED)
    lim=["0 星、约两天龄、单个 initial commit","无 LICENSE 文件，复用上游需遵守其署名","无单元测试框架，仅语法+数据校验","在线生图本次零验证（刻意不烧 key）","5 家中仅 Agnes 作者实测过在线出图","强依赖 113M 上游数据，否则无法启动","浏览器 UI 交互未在无头环境实测","个人项目无 SLA、贡献者与 issue 生态"]
    yy=284
    for s in lim:
        d.text((672,yy),"· "+s,font=F(14,False),fill=INK); yy+=46
    footer(d,6); save(img,"06-evidence-limits.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
