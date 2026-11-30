#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""craft-anything 六张配图 — Rust 橙 + 乌鸦蓝，浅色工程图纸风。1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#f4f5f8"; CARD="#ffffff"; RUST="#b7410e"; BLUE="#2d81ff"; INK="#1f2937"; GREEN="#15803d"; RED="#b91c1c"; PURPLE="#7c3aed"
TEXT="#16181d"; MUTED="#6b7280"; LINE="#e5e7eb"; AMBER="#b45309"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,6],fill=RUST); d.rectangle([0,6,W//3,6],fill=BLUE)
    return img,d
def title(d,k,t,sub=None):
    d.text((64,46),k,font=F(22),fill=BLUE)
    d.text((64,82),t,font=F(33),fill=TEXT)
    if sub: d.text((64,135),sub,font=F(19,False),fill=MUTED)
    d.line([64,182,W-64,182],fill=LINE,width=2)
def footer(d,n):
    d.text((64,H-40),"craft-anything · 数据来自本地克隆、源码统计与 GitHub Actions 公开记录",font=F(15,False),fill=MUTED)
    d.text((W-110,H-44),f"{n:02d} / 06",font=F(19),fill=RUST)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"POSITIONING · 三类'逆向/复刻'工具的分界","它不是又一个 AI 脚手架，而是带合规层的复刻引擎","和本号之前实测的 REA 形成清晰差异")
    cols=[("逆向分析型 (如 REA/Ghidra)",AMBER,["目标：看懂既有二进制怎么工作","外挂 Ghidra/Hopper 等成熟工具","产出是分析报告、调用图、证据","不负责帮你重建一个新项目"]),
          ("AI 脚手架型",MUTED,["目标：按提示生成项目模板","不研究目标，靠 prompt + 模板","容易'看着像'，缺对比校验","版权与相似度无人把关"]),
          ("craft-anything",RUST,["先逆向理解，再 clean-room 复刻","自研纯 Rust 引擎，320 工具","Study→Build→Check→Ready 闭环","带证据账本与干净室合规边界"])]
    x=64
    for t,c,items in cols:
        card(d,[x,222,x+368,700],outline=c,w=3)
        d.rounded_rectangle([x,222,x+368,286],radius=14,fill=c); d.rectangle([x,262,x+368,286],fill=c)
        d.text((x+18,236),t,font=F(19),fill="#fff")
        yy=322
        for it in items:
            d.ellipse([x+22,yy+7,x+36,yy+21],fill=c); d.text((x+50,yy),it,font=F(17),fill=TEXT); yy+=78
        x+=392
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"WORKFLOW · 四步闭环，每一步都留证据","不是一次性生成，而是研究—构建—对照—收敛","项目文件夹把每个阶段的产物都落盘")
    steps=[("① Study 研究",BLUE,["真实检查工具看目标","截图/布局/颜色/字体/菜单","每条结论带 confidence 证据"]),
           ("② Build 构建",RUST,["编码 agent 新建独立项目","语言/框架/引擎由你指定","在 app/ 目录干净生成"]),
           ("③ Check 对照",PURPLE,["网页按三种屏宽比对","游戏跑自测、App 看运行","列出还不匹配的差异点"]),
           ("④ Ready 交付",GREEN,["打开/试玩/预览结果","提要求继续 refine","直到与目标足够接近"])]
    x=64
    for t,c,items in steps:
        card(d,[x,224,x+276,520],outline=c)
        d.text((x+20,246),t,font=F(21),fill=c)
        yy=300
        for it in items:
            d.text((x+20,yy),"· "+it,font=F(16),fill=TEXT); yy+=52
        if x<900:
            d.polygon([(x+282,360),(x+298,368),(x+282,376)],fill=MUTED)
        x+=300
    card(d,[64,556,1216,700],outline=INK)
    d.text((92,578),"项目目录（Documents/Craft Anything/<项目>/）",font=F(20),fill=INK)
    for i,s in enumerate(["craft.json 请求/状态/历史","capture/ 目标记录","app/ 生成的项目","checks/ 每次对比","investigation.cany/ 证据","inbox/ 待确认问题"]):
        d.text((92+(i%3)*370,624+(i//3)*40),"· "+s,font=F(16),fill=TEXT)
    footer(d,2); save(img,"02-workflow.png")

def img3():
    img,d=base()
    title(d,"TWO MODES · 干净室与深度模式的边界","默认 clean-room，从机制上规避版权风险","但要注意：它是工具规则，不是操作系统沙箱")
    card(d,[64,222,612,690],outline=GREEN,w=3)
    d.rounded_rectangle([64,222,612,284],radius=14,fill=GREEN); d.rectangle([64,260,612,284],fill=GREEN)
    d.text((92,238),"Clean room（默认）",font=F(23),fill="#fff")
    cr=["不读目标的代码、文件、页面源码","只用访客可见信息：截图、可见文本","实测布局、颜色、字体、间距、菜单","深入内部的工具会被明确拒绝","适合复刻受版权保护的商业产品"]
    yy=318
    for s in cr: d.ellipse([92,yy+7,106,yy+21],fill=GREEN); d.text((120,yy),s,font=F(17),fill=TEXT); yy+=62
    card(d,[644,222,1216,690],outline=BLUE,w=3)
    d.rounded_rectangle([644,222,1216,284],radius=14,fill=BLUE); d.rectangle([644,260,1216,284],fill=BLUE)
    d.text((672,238),"Deep（私有、需手动开）",font=F(23),fill="#fff")
    dp=["内置引擎 + Ghidra 读程序代码文件","读取网站 JS、监视启动页","构建器可使用全部内部信息","仅限你自己拥有/授权的目标","--deep 单次开启或设置里常驻"]
    yy=318
    for s in dp: d.ellipse([672,yy+7,686,yy+21],fill=BLUE); d.text((700,yy),s,font=F(17),fill=TEXT); yy+=62
    d.rounded_rectangle([64,704,1216,752],radius=10,fill="#fef2f2",outline=RED,width=2)
    d.text((88,716),"⚠ 关键澄清：clean-room 只决定工具'提供还是拒绝'，不隔离你的电脑；agent 仍以你的身份运行，装依赖会执行第三方代码",font=F(17),fill=RED)
    footer(d,3); save(img,"03-modes.png")

def img4():
    img,d=base()
    title(d,"320 TOOLS · 每个工具同时是 CLI 和 MCP","17 个工具集覆盖几乎所有软件形态","引擎内自研 300 个，AI/setup 层补足到 320")
    groups=[("core 基础",37,BLUE),("native 原生程序",55,RUST),("formats 文件格式",37,PURPLE),("browser 网站",24,BLUE),
            ("adb 连接手机",24,GREEN),("projects 项目",22,INK),("application 对比重建",17,RUST),("runtime 运行中程序",14,BLUE),
            ("apple 苹果应用",14,INK),("android 安卓",14,GREEN),("javascript/Electron",11,AMBER),("setup 引擎设置",11,MUTED),
            ("frida 插桩",9,PURPLE),("build 构建",7,RUST),("managed .NET",8,BLUE),("java Java",6,AMBER),("database 数据库",1,GREEN)]
    x0,y0=64,224; cw,ch=276,96; gx,gy=16,14
    for i,(name,num,c) in enumerate(groups):
        col=i%4; row=i//4; x=x0+col*(cw+gx); y=y0+row*(ch+gy)
        card(d,[x,y,x+cw,y+ch],outline=c)
        d.rectangle([x,y,x+7,y+ch],fill=c)
        d.text((x+22,y+16),name,font=F(18),fill=TEXT)
        d.text((x+22,y+50),f"{num} 个工具",font=F(20),fill=c)
    d.text((64,700),"合计 311（docs/tools.md 逐集统计）+ AI/setup 层 ≈ 320；同一能力：桌面 GUI / craft-anything-cli / MCP server 三处等价调用",font=F(16,False),fill=MUTED)
    footer(d,4); save(img,"04-tools.png")

def img5():
    img,d=base()
    title(d,"AI AGENTS · 引擎中立，账号是你自己的","检查目标完全不需要 AI；只有构建需要编码 agent","首选 Claude Code，ACP 生态可切换")
    card(d,[64,222,612,690],outline=RUST)
    d.text((92,246),"构建：本机编码 agent",font=F(22),fill=RUST)
    a=["首选 Claude Code：跑你自己未修改的 claude","用你本机登录态，项目不接触你的账号","Copilot / Grok Build / Kimi 走 ACP 接入","Codex 适配器已建但未实机验证","Gemini/Qwen/opencode/goose/Hermes 可切","Maki、Devin 已实跑过"]
    yy=300
    for s in a: d.ellipse([92,yy+7,106,yy+21],fill=RUST); d.text((120,yy),s,font=F(16),fill=TEXT); yy+=56
    card(d,[644,222,1216,690],outline=BLUE)
    d.text((672,246),"分析问答：模型可选",font=F(22),fill=BLUE)
    b=["Anthropic / OpenAI / OpenRouter","xAI Grok（设置 XAI_API_KEY）","本地 OpenAI 兼容端点（含 Ollama）","在 设置 → AI 里配置","邮件/外部内容标记为不可信数据","fal.ai 生成图片/3D 为可选、自带 key"]
    yy=300
    for s in b: d.ellipse([672,yy+7,686,yy+21],fill=BLUE); d.text((700,yy),s,font=F(16),fill=TEXT); yy+=56
    d.rounded_rectangle([64,704,1216,750],radius=10,fill="#eff6ff",outline=BLUE,width=2)
    d.text((88,716),"关键设计：逆向检查(inspect)由纯 Rust 引擎本地完成、不消耗模型；AI 只在'写新项目'时介入，职责分离",font=F(16),fill=BLUE)
    footer(d,5); save(img,"05-ai-agents.png")

def img6():
    img,d=base()
    title(d,"EVIDENCE & LIMITS · 一个月 4.6 万星的底气与边界","工业级质量基建是真的，alpha 局限也要看清","本机未能编译，测试结论依据源码与 CI 公开记录")
    card(d,[64,222,612,700],outline=GREEN)
    d.text((92,246),"核验到的硬指标",font=F(22),fill=GREEN)
    facts=[("45,961","Star / 9,060 Fork（约 1 个月）"),("333,061","行纯 Rust，901 个 .rs，13 个 crate"),("5,908","个 #[test] 测试注解（formats 占 2108）"),("11 连绿","近期已完成 CI run 全部 success"),("双 LICENSE","MIT OR Apache-2.0，文件齐全"),("4 平台","Win/macOS/Linux/FreeBSD 签名安装包")]
    yy=300
    for a,b in facts:
        d.text((92,yy),a,font=F(25),fill=BLUE); d.text((248,yy+7),b,font=F(15),fill=TEXT); yy+=62
    card(d,[644,222,1216,700],outline=RED)
    d.text((672,246),"边界与诚实交代",font=F(22),fill=RED)
    lim=["状态 early alpha：部分 agent 适配器'已建未实跑'","行为级检查未完成，少数引擎工具只用替身测过",
         "本机无 Rust 工具链 + 1.9GB 内存，无法本地编译","5908 测试结论靠源码统计 + CI 公开绿记录，非亲跑",
         "clean-room 非沙箱，装依赖会运行 npm/cargo 脚本","不绕过 DRM/登录/反作弊，复刻商用仍需自己清权","1 个月新项目、432 个 open issue，成熟度待观察"]
    yy=300
    for s in lim:
        line=s
        while len(line)>26:
            d.text((672,yy),"· "+line[:26],font=F(15),fill=TEXT); line=line[26:]; yy+=28
        d.text((672,yy),"· "+line,font=F(15),fill=TEXT); yy+=36
    footer(d,6); save(img,"06-evidence-limits.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
