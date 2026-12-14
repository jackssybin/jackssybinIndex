#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ohmygame 配图（浅色 lapis 风，1280x800）。"""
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
    d.text((60,76),t,font=F(27),fill=INK)
    if sub: d.text((60,124),sub,font=F(17,False),fill=SUB)
    d.line([60,168,W-60,168],fill=LINE,width=2)
def footer(d,n):
    d.text((60,H-38),"ohmygame · 数据来自 GitHub API 与本机 bun/vitest/tsgo 实测（2026-12-15）",font=F(13,False),fill=GRAY)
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
    title(d,"POSITIONING · 一个人的游戏工作室","6333 星 Apache-2.0 开源应用：用对话把游戏从想法做到可玩链接","自带 key 不按次收费 · Electron 桌面端 · TypeScript monorepo")
    cols=[
        ("传统独立游戏开发",ORANGE,ORANGE_L,["要在引擎/绘图/音频/剪辑多个工具间切换","美术、音效、3D 素材分散在五六个软件","写完代码还得自己搭发布和多人服务器","非程序员几乎无法独立完成一款游戏"]),
        ("OhMyGame 一块画布",LAPIS,LAPIS_L,["Agent 写设计文档、做美术、写代码、亲自试玩","图片/视频/3D/音频和代码在同一块画布","发布成浏览器链接，多人房间/存档/排行榜一起上线","自然语言驱动，Claude Code/Codex/OpenCode 皆可"]),
    ]
    x=96
    for t,c,bgc,items in cols:
        card(d,[x,208,x+500,700],outline=c,w=3)
        d.rounded_rectangle([x,208,x+500,272],radius=14,fill=bgc); d.rectangle([x,248,x+500,272],fill=bgc)
        d.text((x+18,226),t,font=F(19),fill=c); yy=314
        for it in items:
            d.ellipse([x+24,yy+7,x+38,yy+21],fill=c)
            line=""
            for ch in it:
                line+=ch
                if len(line)>=17: d.text((x+54,yy),line,font=F(15),fill=INK);line="";yy+=27
            if line: d.text((x+54,yy),line,font=F(15),fill=INK)
            yy+=58
        x+=560
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ARCHITECTURE · 守护进程 + 渲染端 + 7 个子包","src 18.6 万行 TypeScript，daemon 跑 Agent 与本地服务，renderer 是画布","bun 管理 882 个依赖，Vite 构建，Electron 打包 Mac/Windows")
    boxes=[
        ("src/daemon（303 文件）",LAPIS,"Agent 运行时、访问令牌、媒体生成、试玩校验、本地 Colyseus 房间"),
        ("src/renderer（288 文件）",GREEN,"对话面板、游戏画布、设计/代码/素材标签、实时预览"),
        ("src/shared + desktop（146 文件）",PURPLE,"共享类型契约与 Electron 桌面壳、自动更新"),
    ]
    y=206
    for t,c,desc in boxes:
        card(d,[56,y,1224,y+108],outline=c,w=2); d.rectangle([56,y,62,y+108],fill=c)
        d.text((88,y+18),t,font=F(19),fill=c); d.text((88,y+58),desc,font=F(15,False),fill=INK); y+=124
    card(d,[56,584,1224,700],outline=GOLD,fill=ORANGE_L)
    d.text((84,604),"7 个子包：game-sdk（浏览器 SDK）、server（多人房间）、games（内置规则）、plugin-cli/ui、create-ohmygame-plugin、plugin-examples",font=F(15),fill=INK)
    d.text((84,640),"Agent 不内置模型：接 40 多家服务商或本机 Claude Code/Codex/OpenCode，密钥留在本机，提示词直发服务商。",font=F(15),fill=SUB)
    footer(d,2); save(img,"02-architecture.png")

def img3():
    img,d=base()
    title(d,"LOOP · Agent 不只是写代码，还会亲自试玩","对话驱动的制作闭环，每一步都在同一块画布沉淀","这是它和普通 AI 代码生成器最大的区别")
    steps=[
        ("1 描述需求","一句话说想做什么游戏",LAPIS),
        ("2 设计文档","Agent 起草玩法/规则/素材清单",PURPLE),
        ("3 生成素材","AI 出图/视频/3D/配音/音效",GREEN),
        ("4 编写代码","Phaser/Three.js/R3F 或 General",GOLD),
        ("5 试玩自检","实时预览里上手玩，发现问题就修",ORANGE),
        ("6 发布链接","浏览器可玩 + 多人/存档/排行榜",RED),
    ]
    x=70; y=250; bw=180; gap=14
    for i,(t,desc,c) in enumerate(steps):
        card(d,[x,y,x+bw,y+200],outline=c,w=2)
        d.rounded_rectangle([x,y,x+bw,y+52],radius=14,fill=c); d.rectangle([x,y+30,x+bw,y+52],fill=c)
        d.text((x+14,y+14),t,font=F(17),fill="#ffffff")
        line="";yy=y+78
        for ch in desc:
            line+=ch
            if len(line)>=9: d.text((x+16,yy),line,font=F(14,False),fill=INK);line="";yy+=24
        if line: d.text((x+16,yy),line,font=F(14,False),fill=INK)
        if i<5: d.text((x+bw+1,y+88),"→",font=F(24),fill=GRAY)
        x+=bw+gap
    card(d,[56,520,1224,640],outline=GREEN,fill=GREEN_L)
    d.text((84,540),"本地多人试玩无需云账号：daemon 在 loopback 43139 起共享 Colyseus 服务，2–8 人房间，不需要 STUN/TURN。",font=F(15),fill=INK)
    d.text((84,580),"外部 Agent 也能通过 MCP 反向调用画布、媒体生成与试玩能力，能力双向开放。",font=F(15),fill=SUB)
    footer(d,3); save(img,"03-agent-loop.png")

def img4():
    img,d=base()
    title(d,"EVIDENCE · 无头服务器实跑：523 个用例全过，typecheck 0 错","bun 1.4.5 装 882 包，385 个测试文件抽样核心 16 个分批跑","不启动 Electron GUI、不调任何付费模型 API")
    term(d,[56,196,1224,560],[
        ("$ bun install --frozen-lockfile   # 882 packages, 11.87s",LAPIS_D),
        ("$ bun run prepare:preinstalled-plugins",LAPIS_D),
        ("Prepared 17 preinstalled Plugins / 13 preinstalled Skills",GREEN),
        ("$ bun run test （分批：access/agent/project/publish/plugin/canvas/media/multiplayer …）",LAPIS_D),
        ("批次1：183 passed / 24 skipped   批次2：135 passed   批次3：205 passed / 1 skipped",GREEN),
        ("合计 523 用例通过、0 失败（覆盖 16 个核心测试文件）",GREEN),
        ("$ bun run typecheck  # tsgo --noEmit",LAPIS_D),
        ("EXIT=0，全项目类型检查无错误",GREEN),
        ("首跑 access 测试曾 6 项失败：缺 .runtime/preinstalled-plugins 产物，跑 prepare 后 11/11 转绿",ORANGE),
    ])
    card(d,[56,580,1224,700],outline=LAPIS,fill=LAPIS_L)
    d.text((84,598),"边界：全量 385 个测试文件受 1.9GB 内存限制未一次跑完；Electron 桌面 GUI、真实模型出图/出视频、云端发布需账号或 key，本次未复现。",font=F(14),fill=INK)
    d.text((84,636),"src 18.6 万行 + test 14.3 万行，测试代码与生产代码量级接近，是它敢快速迭代 beta 的底气。",font=F(14),fill=SUB)
    footer(d,4); save(img,"04-test-evidence.png")

def img5():
    img,d=base()
    title(d,"PLUGINS & VERDICT · 17 插件 13 技能，谁该现在上手","引擎/平台/媒体三类预装插件，覆盖从制作到上架","Apache-2.0 但名称与标志不在授权范围")
    # 上半插件分类
    groups=[("引擎/编辑器",LAPIS,["Godot 1.0.4","Unity","Unreal Engine","Cocos Creator","Blender","Aseprite","Tiled"]),
            ("发布平台",GREEN,["微信小游戏","抖音小游戏","TapTap Maker"]),
            ("AI 媒体服务",PURPLE,["MiniMax","Seedance","ElevenLabs","豆包语音","Tripo/Meshy 3D","PixelLab"])]
    x=56
    for head,c,items in groups:
        card(d,[x,200,x+372,470],outline=c,w=2)
        d.rounded_rectangle([x,200,x+372,248],radius=14,fill=c); d.rectangle([x,228,x+372,248],fill=c)
        d.text((x+18,212),head,font=F(17),fill="#fff"); yy=268
        for it in items: d.text((x+22,yy),"· "+it,font=F(15),fill=INK); yy+=30
        x+=392
    # 下半结论
    card(d,[56,490,600,700],outline=GREEN,fill=GREEN_L)
    d.text((80,508),"适合现在上手",font=F(19),fill=GREEN); yy=548
    for it in ["想用自然语言做网页/多人小游戏的独立开发者","已有 Claude Code/Codex，想把素材管线收进一个 App","需要 Godot/Unity/UE 与小游戏平台一体化工作流","看重 Apache-2.0、可本地构建且无遥测的团队"]:
        d.ellipse([80,yy+8,94,yy+22],fill=GREEN); d.text((108,yy),it,font=F(14),fill=INK); yy+=36
    card(d,[624,490,1224,700],outline=ORANGE,fill=ORANGE_L)
    d.text((648,508),"再等等 / 注意",font=F(19),fill=ORANGE); yy=548
    for it in ["项目仍处 Beta，Windows 未代码签名会有 SmartScreen","Linux/Intel Mac 版还在计划中","模型出图/视频要自备 key 或用每日免费额度","3A 级写实大型项目不是它的目标场景"]:
        d.ellipse([648,yy+8,662,yy+22],fill=ORANGE); d.text((676,yy),it,font=F(14),fill=INK); yy+=36
    footer(d,5); save(img,"05-plugins-verdict.png")

if __name__=="__main__":
    for fn in (img1,img2,img3,img4,img5): fn()
    print("ALL 5 OHMYGAME LIGHT IMAGES DONE")
