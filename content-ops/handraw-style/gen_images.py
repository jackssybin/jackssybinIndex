#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""handraw-style 六张配图 — 手绘纸感暖调，米白纸+墨线+蜡笔色。1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#f7f3ea"; CARD="#fffdf7"; INK="#2b2b28"; CLAY="#d97757"; OCHRE="#c8893a"; TEAL="#3f7d7a"; RED="#b5453b"; PURPLE="#7c5c9e"
TEXT="#26241f"; MUTED="#7a7468"; LINE="#e3dccb"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,6],fill=INK); d.rectangle([0,6,W//3,6],fill=CLAY)
    return img,d
def title(d,k,t,sub=None):
    d.text((64,46),k,font=F(22),fill=TEAL)
    d.text((64,82),t,font=F(33),fill=TEXT)
    if sub: d.text((64,135),sub,font=F(19,False),fill=MUTED)
    d.line([64,182,W-64,182],fill=LINE,width=2)
def footer(d,n):
    d.text((64,H-40),"handraw-style · 数据来自本地克隆、文件统计与脚本实跑",font=F(15,False),fill=MUTED)
    d.text((W-110,H-44),f"{n:02d} / 06",font=F(19),fill=CLAY)
def card(d,b,outline=INK,fill=CARD,w=2): d.rounded_rectangle(b,radius=16,fill=fill,outline=outline,width=w)
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"POSITIONING · 三种'要 AI 画图'的方式","把'可爱一点、文艺一点'的玄学，变成可选编号","handraw 做的是提示词的标准化资产")
    cols=[("口头描述（玄学派）",MUTED,["'帮我画个可爱一点的'","每次生成画风都漂移","全凭感觉、无法复现","团队无法对齐同一种风格"]),
          ("通用提示词合集",OCHRE,["只有文字、没有参考图","堆在文档里难以检索","更新慢、不成体系","风格/版式/配色割裂"]),
          ("handraw-style",CLAY,["372 风格全部编号化","每个编号配真实出图参考","选编号+主题→双语提示词","风格×排版×主题色可组合复现"])]
    x=64
    for t,c,items in cols:
        card(d,[x,222,x+368,700],outline=c,w=3)
        d.rounded_rectangle([x,222,x+368,286],radius=16,fill=c); d.rectangle([x,262,x+368,286],fill=c)
        d.text((x+18,238),t,font=F(20),fill="#fff")
        yy=322
        for it in items:
            d.ellipse([x+22,yy+7,x+36,yy+21],fill=c); d.text((x+50,yy),it,font=F(17),fill=TEXT); yy+=78
        x+=392
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ASSETS · 编号化的视觉资产盘点","四类资产，全部本地可离线检索","数字均为本地文件与文档实测，非官方宣传照抄")
    groups=[("手绘/写实风格",372,"编号 001–372，分 FA–FI 九组",CLAY),
            ("排版图型",170,"漫画分镜71·信息图38·电商24·社媒卡24·IP13",TEAL),
            ("经典主题色",36,"C-01~C-36，克莱因蓝/爱马仕橙等",OCHRE),
            ("明暗影调",16,"T-01~T-16，高调/低调等阶调",PURPLE)]
    y=224
    for name,num,desc,c in groups:
        card(d,[64,y,1216,y+98],outline=c)
        d.rectangle([64,y,72,y+98],fill=c)
        d.text((100,y+18),name,font=F(24),fill=TEXT)
        d.text((100,y+58),desc,font=F(16,False),fill=MUTED)
        d.text((1050,y+24),str(num),font=F(40),fill=c)
        d.text((1050,y+72),"个",font=F(15),fill=MUTED)
        y+=112
    card(d,[64,676,1216,742],outline=INK,fill="#fbf6ea")
    d.text((92,694),"实测：372 张单图 + 36 张四宫格参考 = 408 张 individual 图，全仓共 677 个 webp；README 正文写'365 风格'已滞后于实际 372",font=F(16),fill=RED)
    footer(d,2); save(img,"02-assets.png")

def img3():
    img,d=base()
    title(d,"HOW TO USE · 三种用法，零门槛到专业级","同一份图库，新手和设计师各取所需","所有产出都是中英双语提示词，复制即可出图")
    cols=[("① 智能推荐（零门槛）",TEAL,["不查图鉴，直接说想画什么","自动匹配风格+主题色并给理由","例：'猫咪窗台晒太阳，你帮我选'","补齐模式：只给风格自动配色"]),
          ("② 精准指定（可控）",CLAY,["翻 STYLES/LAYOUTS/COLORS 图鉴","记下编号，如 FB-006 + SC-001 + C-01","风格/版式/颜色自由组合","产出带完整限定的双语提示词"]),
          ("③ AI 海报（专业）",PURPLE,["只给海报主题，如'秋分'","按 8 大设计字段结构化输出","主题/受众/密度/情感/色调...","图文一体，大字标题+印章+留白"])]
    x=64
    for t,c,items in cols:
        card(d,[x,222,x+368,700],outline=c)
        d.text((x+20,244),t,font=F(20),fill=c)
        d.line([x+20,284,x+348,284],fill=LINE,width=2)
        yy=308
        for it in items:
            d.ellipse([x+22,yy+7,x+36,yy+21],fill=c); d.text((x+50,yy),it,font=F(16),fill=TEXT); yy+=72
        x+=392
    footer(d,3); save(img,"03-usage.png")

def img4():
    img,d=base()
    title(d,"ENGINEERING · 内容资产也能像软件一样工程化","单人项目，但封装和可维护性被低估","15 个职责单一的子 Skill + 离线画廊 + 版本迭代")
    card(d,[64,222,612,560],outline=TEAL)
    d.text((92,244),"15 个子 Skill 各司其职",font=F(21),fill=TEAL)
    skills=["主库 handdraw-style-prompter","海报 poster-prompt-generator","IP 形象 ip-designer","文章封面/长文配图规划","情侣婚纱摄影编排","风格融合 style-fusion","个人库/Tweet/风格导入器","社区发布与商业分析"]
    yy=292
    for s in skills:
        d.text((92,yy),"· "+s,font=F(16),fill=TEXT); yy+=32
    card(d,[644,222,1216,560],outline=CLAY)
    d.text((672,244),"离线画廊与版本机制",font=F(21),fill=CLAY)
    pts=["6 个 HTML 画廊，数据内嵌为 JSON","双击即检索，无需后端/不联网","版本化迭代，已到 v1.9.14","每次 release 新增风格编号","发布前 audit 自检防凭据泄漏","支持个人图库与外部风格导入扩展"]
    yy=292
    for s in pts:
        d.text((672,yy),"· "+s,font=F(16),fill=TEXT); yy+=40
    card(d,[64,584,1216,712],outline=INK,fill="#fbf6ea")
    d.text((92,606),"双语与合规：README/STYLES/LAYOUTS/COLORS 全中英双语；MIT + 署名条款，二开须保留作者 yang0 与原仓库地址",font=F(17),fill=TEXT)
    d.text((92,648),"本身不含生成模型、不附带账号密钥——它交付的是'图纸'，出图靠你自己的生图工具",font=F(17),fill=MUTED)
    footer(d,4); save(img,"04-engineering.png")

def img5():
    img,d=base()
    title(d,"PIPELINE · 从编号到出图的完整链路","提示词库不画图，它负责把'意图'翻译成'图纸'","并对不同能力的模型做分层兜底")
    # 流程链
    chain=[("选编号/主题",TEAL),("生成双语提示词",CLAY),("粘贴到生图工具",OCHRE),("得到风格稳定的图",TEAL)]
    x=80
    for i,(t,c) in enumerate(chain):
        card(d,[x,236,x+240,320],outline=c,w=3)
        d.text((x+24,262),t,font=F(19),fill=c)
        if i<3: d.polygon([(x+250,270),(x+268,278),(x+250,286)],fill=MUTED)
        x+=290
    card(d,[64,360,612,660],outline=PURPLE)
    d.text((92,382),"显式模型：精准标定",font=F(20),fill=PURPLE)
    a=["Midjourney / DALL-E / GPT Image","用风格关键词、特征激发精准命中","每个编号写明参考作者与视觉特征","出图辨识度最高"]
    yy=428
    for s in a: d.text((92,yy),"· "+s,font=F(16),fill=TEXT); yy+=44
    card(d,[644,360,1216,660],outline=TEAL)
    d.text((672,382),"通用/第三方模型：参考图兜底",font=F(20),fill=TEAL)
    b=["SD / Flux 等吃参考图的模型","用四宫格 grid + 单图做图生图保真","模型不认识术语也能对齐画风","两种路线覆盖不同预算与能力"]
    yy=428
    for s in b: d.text((672,yy),"· "+s,font=F(16),fill=TEXT); yy+=44
    d.rounded_rectangle([64,678,1216,730],radius=10,fill="#eef4f3",outline=TEAL,width=2)
    d.text((88,692),"支持纯图模式（纯插画）与图文模式（字画一体构图）切换，适配封面、信息图、条漫、电商等不同落点",font=F(16),fill=TEAL)
    footer(d,5); save(img,"05-pipeline.png")

def img6():
    img,d=base()
    title(d,"EVIDENCE & LIMITS · 实测通过项与真实瑕疵","8372 星背后：资产扎实，但自动化测试拖了后腿","优点和问题都用本地实跑说话")
    card(d,[64,222,612,700],outline=GREEN if False else TEAL)
    d.text((92,246),"实测通过 / 扎实之处",font=F(22),fill=TEAL)
    facts=[("audit 自检","rc=0，1072 文件 0 项 issue"),("资产自洽","372/170/36/16 文档与画廊一致"),("离线可用","6 画廊内嵌 JSON，无后端"),("合规清晰","署名型 MIT，条款写明"),("双语完整","图鉴与提示词均中英对照"),("持续迭代","2 个 release，单人 195 提交")]
    yy=300
    for a,b in facts:
        d.text((92,yy),a,font=F(19),fill=INK); d.text((260,yy+4),b,font=F(15),fill=TEXT); yy+=60
    card(d,[644,222,1216,700],outline=RED)
    d.text((672,246),"发现的真实问题",font=F(22),fill=RED)
    lim=["测试脚本断言停在旧值：写死 331/166，","  实际已 372/170，node 跑必失败","  （ERR_ASSERTION，回归没跟上扩张）","README 风格数仍写 365，滞后于 372","License 非纯 MIT，商用须保留署名","本身不产图，效果取决于你的模型","单人维护、21 个 issue，更新靠作者","GitHub 语言标 HTML，易被误判为软件"]
    yy=300
    for s in lim:
        d.text((672,yy),s,font=F(16),fill=TEXT); yy+=44
    footer(d,6); save(img,"06-evidence-limits.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
