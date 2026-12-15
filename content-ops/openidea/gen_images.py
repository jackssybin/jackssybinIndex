#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""openidea 配图（浅色 lapis 风，1280x800）。"""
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
    d.text((60,H-38),"openidea · 数据来自 GitHub API 与本机 pnpm/vitest/oxlint/cargo 实测（2026-12-15）",font=F(13,False),fill=GRAY)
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
    title(d,"POSITIONING · 你熟悉的 IDE，用 Rust 重造","14870 星 Apache-2.0 项目：IntelliJ 的习惯，原生应用的速度与内存","Tauri 桌面端 · 60+ 语言 · macOS/Windows/Linux · 不到两个月新项目")
    rows=[
        ("显示项目窗口","0.9 s","3.1 s",LAPIS),
        ("就绪（CPU 平稳）","1.1 s","13.2 s",GREEN),
        ("内存 USS（全部进程）","169 MB","2011 MB",ORANGE),
        ("就绪前 CPU 时间","2.4 s","47.9 s",PURPLE),
        ("退出","0.3 s","5.9 s",GOLD),
    ]
    y=200
    d.text((80,y),"指标（freqtrade，770 文件，5 次中位数）",font=F(16),fill=SUB)
    d.text((760,y),"OpenIDEA",font=F(16),fill=LAPIS); d.text((1010,y),"IntelliJ IDEA 2026.2.3",font=F(16),fill=SUB)
    y+=34
    for k,a,b,c in rows:
        card(d,[56,y,1224,y+72],outline=c,w=2); d.rectangle([56,y,62,y+72],fill=c)
        d.text((84,y+22),k,font=F(16),fill=INK)
        d.text((760,y+22),a,font=F(17),fill=c)
        d.text((1010,y+22),b,font=F(16),fill=SUB)
        y+=84
    card(d,[56,640,1224,700],outline=GRAY,fill=LAPIS_L)
    d.text((84,656),"数据可自行复现：仓库 perf/compare 提供外部测量脚本。注：IDEA 对 Python 分析更深，两边「就绪」完成的工作量不完全等同。",font=F(14),fill=INK)
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ARCHITECTURE · 51 个 Rust crate 加 4246 个 TS 文件","Rust 核心 76 万行负责语言/调试/索引，React 前端跑在 Tauri WebView","职责按 crate 切分，边界清晰，不是单体应用")
    groups=[
        ("编辑与语言核心",LAPIS,["core/text/syntax","language/lsp/analysis","index/vfs/search","spell/fonts/clipboard"]),
        ("运行与调试",GREEN,["dap 调试协议","run/build/coverage","profiler/heap","jvm-attach/jdwp"]),
        ("开发者工具",PURPLE,["vcs(Git/SVN/P4)","terminal/ssh/docker","db/http 客户端","github/notebook"]),
        ("Agent 与扩展",ORANGE,["agent/ai/pair","mcp 服务器","plugin( WASM 沙箱 )","extension/scaffold"]),
    ]
    x=56
    for head,c,items in groups:
        card(d,[x,206,x+286,560],outline=c,w=2)
        d.rounded_rectangle([x,206,x+286,256],radius=14,fill=c); d.rectangle([x,234,x+286,256],fill=c)
        d.text((x+16,218),head,font=F(16),fill="#fff"); yy=282
        for it in items: d.text((x+20,yy),"· "+it,font=F(14),fill=INK); yy+=52
        x+=300
    card(d,[56,580,1224,700],outline=GOLD,fill=ORANGE_L)
    d.text((84,600),"规模实测：Rust 1395 个 .rs 文件、约 76 万行、8670 个 #[test]；前端 4246 个 TS/TSX、1881 个测试文件、约 40 万行测试。",font=F(15),fill=INK)
    d.text((84,638),"另有 src-tauri 桌面壳、mobile（iOS/Android）、sdk、java 与 wit(WebAssembly 接口) 等独立目录。",font=F(15),fill=SUB)
    footer(d,2); save(img,"02-architecture.png")

def img3():
    img,d=base()
    title(d,"AGENT · 把 AI 编程助手做成 IDE 里的一等公民","不是外挂聊天框，而是带 worktree、diff 审批和 MCP 工具的任务系统","同时保留 IntelliJ 的键盘优先与 Search Everywhere 习惯")
    feats=[
        ("多 Agent 并行任务",LAPIS,"Claude Code/Codex/Gemini/Copilot 经 ACP 接入，每个任务独立 Git worktree，互不干扰"),
        ("Diff 审查与授权",GREEN,"Agent 的改动以 diff 呈现，权限请求逐条确认，审批记录可追溯"),
        ("内置 MCP 服务器",PURPLE,"Agent 可调用 IDE 自身的编辑器、搜索、终端、调试工具，而不是只拿到一个文本框"),
        ("远程与容器开发",ORANGE,"openidea-server 后端支持 SSH、dev container，还有基于 iroh 的 P2P 直连，无需 VPN"),
    ]
    y=206
    for t,c,desc in feats:
        card(d,[56,y,1224,y+104],outline=c,w=2); d.rectangle([56,y,62,y+104],fill=c)
        d.text((88,y+18),t,font=F(19),fill=c)
        line="";yy=y+58
        for ch in desc:
            line+=ch
            if len(line)>=46: d.text((88,yy),line,font=F(15,False),fill=INK);line="";yy+=26
        if line: d.text((88,yy),line,font=F(15,False),fill=INK)
        y+=120
    footer(d,3); save(img,"03-agent-remote.png")

def img4():
    img,d=base()
    title(d,"EVIDENCE · 无头服务器实跑：225 个前端测试 + 4 个 Rust 测试全过","1.9GB 内存机用 pnpm 11.28.12 装依赖，vitest 分三批跑核心编辑器/LSP/diff，Rust 单任务编译","Rust 全量编译受内存限制只跑最小 crate，边界如实标注")
    term(d,[56,196,1224,580],[
        ("$ corepack prepare pnpm@11.28.12 --activate   # 本机原为 10.33.4，frozen 安装报配置不匹配",LAPIS_D),
        ("$ pnpm install --frozen-lockfile   # Done in 26.1s",GREEN),
        ("$ npx vitest run <编辑器核心 4 文件>  → 180 passed",GREEN),
        ("$ npx vitest run <caret/angular/wayland 3 文件>  → 8 passed",GREEN),
        ("$ npx vitest run <lsp/diff/token/动作 5 文件>  → 37 passed",GREEN),
        ("合计 12 个测试文件、225 用例通过、0 失败",GREEN),
        ("$ npx oxlint   # exit 0，0 error，仅 10 个 react-hooks 风格 warning",GREEN),
        ("首跑教训：vitest 5 不接受内联 --poolOptions 参数，去掉后正常（命令语法，非代码问题）",ORANGE),
        ("Rust：cargo test -p ide-jvm-inspect 单任务编译，4 passed（8670 个测试的全量编译超出本机内存）",GREEN),
    ])
    card(d,[56,600,1224,700],outline=LAPIS,fill=LAPIS_L)
    d.text((84,618),"未复现：Tauri GUI、446 个 Playwright e2e、Rust 全量 8670 测试、性能基准（需桌面与更大内存）。",font=F(14),fill=INK)
    d.text((84,652),"前端测试总量 1881 文件/40 万行，本次抽样 12 个覆盖编辑器、LSP、diff 等核心域。",font=F(14),fill=SUB)
    footer(d,4); save(img,"04-test-evidence.png")

def img5():
    img,d=base()
    title(d,"PLUGINS & VERDICT · WASM 沙箱插件，谁该现在切换","插件以 WebAssembly 组件隔离运行，主题/图标/语言无需写代码","Apache-2.0 但商标与名称不在授权范围，项目仍处高速迭代期")
    card(d,[56,200,600,560],outline=GREEN,fill=GREEN_L)
    d.text((80,218),"适合现在尝试",font=F(19),fill=GREEN); yy=262
    for it in ["被 IDEA 的内存和启动速度劝退的 JetBrains 用户","多语言日常开发，看重 169MB 级内存占用","重度用 CLI Agent，想要 worktree+diff 一体化审查","需要 SSH/P2P 远程开发和内置 DB/HTTP 客户端","愿意参与 Beta、能接受快速迭代的团队"]:
        d.ellipse([80,yy+8,94,yy+22],fill=GREEN); line="";xx=108
        for ch in it:
            line+=ch
            if len(line)>=20: d.text((xx,yy),line,font=F(14),fill=INK);line="";yy+=25
        if line: d.text((xx,yy),line,font=F(14),fill=INK)
        yy+=48
    card(d,[624,200,1224,560],outline=ORANGE,fill=ORANGE_L)
    d.text((648,218),"再等等 / 注意",font=F(19),fill=ORANGE); yy=262
    for it in ["442 个 open issues，新项目不到两个月，稳定性仍在打磨","深度依赖 IDEA 专有插件或框架终极支持的场景","Rust 全量自建有门槛，插件 API 仍是预览版","开箱即用的深度语言分析暂不及 IDEA 成熟","生产关键环境建议先跟踪几个版本再迁移"]:
        d.ellipse([648,yy+8,662,yy+22],fill=ORANGE); line="";xx=676
        for ch in it:
            line+=ch
            if len(line)>=20: d.text((xx,yy),line,font=F(14),fill=INK);line="";yy+=25
        if line: d.text((xx,yy),line,font=F(14),fill=INK)
        yy+=48
    card(d,[56,580,1224,700],outline=PURPLE,fill=PURPLE_L)
    d.text((84,600),"工程纪律加分项：perf/budgets.json 把启动、输入延迟、包体做成硬性预算（如 typing p95<20ms、初始堆<30MB），CI 防回归。",font=F(14),fill=INK)
    d.text((84,638),"所有用户可见文本要求中英双语，每个操作必须是带稳定 id、可键盘可达的 action。",font=F(14),fill=SUB)
    footer(d,5); save(img,"05-plugins-verdict.png")

if __name__=="__main__":
    for fn in (img1,img2,img3,img4,img5): fn()
    print("ALL 5 OPENIDEA LIGHT IMAGES DONE")
