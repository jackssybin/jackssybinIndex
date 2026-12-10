#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wechat-mp-tools 六张配图 — 工程基建蓝灰风，1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#0f1722"; CARD="#18222f"; CYAN="#38bdf8"; GREEN="#34d399"; ORANGE="#fb923c"; PURPLE="#a78bfa"; BLUE="#60a5fa"; TEXT="#e8eef6"; MUTED="#8b98a9"; LINE="#283546"; RED="#f87171"; GOLD="#fbbf24"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,7],fill=CYAN); d.rectangle([0,7,W//3,7],fill=GREEN)
    return img,d
def title(d,k,t,sub=None):
    d.text((60,40),k,font=F(21),fill=CYAN)
    d.text((60,76),t,font=F(28),fill=TEXT)
    if sub: d.text((60,126),sub,font=F(18,False),fill=MUTED)
    d.line([60,170,W-60,170],fill=LINE,width=2)
def footer(d,n):
    d.text((60,H-38),"wechat-mp-tools · 无头服务器真实 pytest 与 Flask 请求，未登录任何平台、未触发真实下载",font=F(14,False),fill=MUTED)
    d.text((W-104,H-42),f"{n:02d} / 06",font=F(19),fill=CYAN)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def term(d,b,lines):
    card(d,b,outline=LINE)
    x0,y0,x1,y1=b
    d.rounded_rectangle([x0,y0,x1,y0+34],radius=14,fill="#0b1119"); d.rectangle([x0,y0+18,x1,y0+34],fill="#0b1119")
    for i,c in enumerate([RED,GOLD,GREEN]): d.ellipse([x0+16+i*24,y0+12,x0+28+i*24,y0+24],fill=c)
    yy=y0+52
    for txt,c in lines:
        d.text((x0+22,yy),txt,font=F(15),fill=c); yy+=28
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"POSITIONING · 多平台采集工具的三条路线","441 星：把六个平台收口成一个工具箱","桌面客户端 + Docker 服务端双形态")
    cols=[("在线解析网站",MUTED,["依赖第三方服务器","广告多、失效快","无法批量归档","数据不在自己手里"]),
          ("零散开源脚本",GOLD,["单平台、质量参差","风控来了没人修","无数据库难管理","部署全靠手凑"]),
          ("wechat-mp-tools",CYAN,["六平台：公众号/视频号/抖音","快手/小红书/B站","账号池+SQLite+RSS","MIT、Win/macOS/Docker"])]
    x=56
    for t,c,items in cols:
        card(d,[x,212,x+372,700],outline=c,w=3)
        d.rounded_rectangle([x,212,x+372,276],radius=14,fill=c); d.rectangle([x,252,x+372,276],fill=c)
        d.text((x+16,230),t,font=F(18),fill="#0f1722")
        yy=312
        for it in items:
            d.ellipse([x+20,yy+7,x+34,yy+21],fill=c); d.text((x+48,yy),it,font=F(15),fill=TEXT); yy+=78
        x+=396
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ENVIRONMENT · 无头 Linux 的三道坎","证据①③：从 3 个失败到只剩 1 个平台条件失败","CI 跑 3.12，本机 3.14，浏览器路径还有约定")
    term(d,[56,200,1224,580],[
        ("$ uv venv .venv --python 3.12 && uv pip install -r requirements-mp.txt pytest",BLUE),
        ("$ python -m pytest tests/ -q",BLUE),
        ("3 failed, 160 passed   # 首跑：2个PDF用例 + 1个channels用例",RED),
        ("# PDF 根因：find_chromium_executable 只查系统 Chrome/Edge 与 CHROME_PATH",MUTED),
        ("$ python -m playwright install chromium   # 装了仍找不到（不识别内置路径）",ORANGE),
        ("$ export CHROME_PATH=/root/.cache/ms-playwright/chromium-1208/chrome-linux64/chrome",GREEN),
        ("$ pytest tests/test_md_and_pdf.py   ->  4 passed",GREEN),
        ("# channels 根因：TCC 400 分支带 sys.platform=='darwin' 硬条件，Linux 不可达",MUTED),
        ("最终：162 passed, 7 subtests passed, 1 failed（macOS 专属用例）",GREEN),
    ])
    card(d,[56,604,1224,714],outline=ORANGE)
    d.text((84,622),"关键认知：唯一失败不是业务 bug，而是测试用例本身按 macOS 沙盒场景编写；",font=F(16),fill=TEXT)
    d.text((84,656),"自托管 Linux 必须显式提供 CHROME_PATH，PDF 导出能力才可用。",font=F(16),fill=MUTED)
    footer(d,2); save(img,"02-env-pitfalls.png")

def img3():
    img,d=base()
    title(d,"TEST COVERAGE · 15 个测试文件在守什么","证据⑤：163 用例的模块分布","不是摆设，覆盖缓存/断点/构建/导出/RSS")
    groups=[("内容与缓存",GREEN,["文章列表缓存迁移","下载图片去重","Markdown/PDF 导出","内容过滤规则"]),
            ("平台链路",CYAN,["抖音断点续传","微信读书会话生命周期","视频号频道优化","RSS 头像与订阅"]),
            ("工程质量",PURPLE,["架构图/文档一致性","构建工作流校验","macOS 包验收","技能清单检查"]),
            ("短链与边界",ORANGE,["微信短链波浪号还原","query/fragment 保留","review_id 解析","mock 权限异常分支"])]
    x=56
    for t,c,items in groups:
        card(d,[x,212,x+280,700],outline=c,w=2)
        d.text((x+16,232),t,font=F(17),fill=c)
        yy=290
        for it in items:
            d.text((x+16,yy),"· "+it,font=F(14),fill=TEXT); yy+=52
        x+=302
    card(d,[56,640,1224,706],outline=LINE,fill="#111b27")
    d.text((84,657),"总账：162 passed · 7 subtests passed · 1 failed（darwin 平台条件）· 全程 26 秒",font=F(17),fill=GREEN)
    footer(d,3); save(img,"03-test-coverage.png")

def img4():
    img,d=base()
    title(d,"OFFLINE API · 零登录验证服务契约","证据④：app_mp.py v2.3.10 真实启动","不扫码、不下载，只测确定性接口")
    steps=[("① 启动服务",CYAN,["python app_mp.py","--host 127.0.0.1","Flask 监听 5299","启用5大模块"]),
           ("② 只读接口",GREEN,["/api/accounts 空列表","账号池 summary","RSS 订阅列表","文章历史/过滤规则"]),
           ("③ 写入持久化",ORANGE,["POST /api/settings","并发数改 3","回读验证生效","落 app_settings.json"]),
           ("④ 数据与函数",PURPLE,["SQLite 自动建 4 表","短链 ~ 转 _","SSE 事件流存活","6 路由全 200"])]
    x=56
    for i,(t,c,items) in enumerate(steps):
        card(d,[x,212,x+280,512],outline=c)
        d.text((x+16,230),t,font=F(18),fill=c)
        yy=286
        for it in items:
            d.text((x+16,yy),"· "+it,font=F(14),fill=TEXT); yy+=40
        if i<3: d.polygon([(x+286,350),(x+302,358),(x+286,366)],fill=MUTED)
        x+=302
    term(d,[56,536,1224,706],[
        ("GET /api/account-pool/summary -> {active:0,banned:0,cooldown:0,invalid:0,total:0}",GREEN),
        ("wechat_url 纯函数：oi~Lh3 -> oi_Lh3，query 与 fragment 原样保留（无需网络）",CYAN),
    ])
    footer(d,4); save(img,"04-offline-api.png")

def img5():
    img,d=base()
    title(d,"ARCHITECTURE · 桌面工具如何瘦身成服务","双入口 + 账号池 + 双数据库的工程设计","一个代码库，两种交付形态")
    card(d,[56,212,612,700],outline=CYAN)
    d.text((84,234),"双入口架构",font=F(20),fill=CYAN)
    rows=[("app.py","桌面全功能入口，六平台+转码+GUI"),
          ("app_mp.py","公众号+RSS 子集，服务端部署"),
          ("requirements.txt","完整依赖（mitmproxy/curl_cffi…）"),
          ("requirements-mp.txt","8 个轻量依赖，可裁掉 playwright"),
          ("backend/","192 个 py 共用，不重复实现"),
          ("Docker","Full / Lite 两形态，GHCR 发布")]
    yy=290
    for a,b in rows:
        d.text((84,yy),a,font=F(15),fill=GOLD); d.text((260,yy),b,font=F(13,False),fill=TEXT); yy+=62
    card(d,[644,212,1224,700],outline=PURPLE)
    d.text((672,234),"风控对抗与数据层",font=F(20),fill=PURPLE)
    pts=["账号池：多号轮换、负载均衡、智能退避","-2014 频控本地冷却、-2041 会话自愈","401 单飞去重刷新，避免并发抢锁",
         "SQLite 零配置起步，可平滑切 MySQL","内存缓存减少重复请求触发风控","RSS 2.0：独立 Feed + 全聚合 + 令牌鉴权",
         "下载断点续传、原子锁写文件","定时增量抓取，自动跳过已下载"]
    yy=286
    for s in pts:
        d.ellipse([672,yy+7,686,yy+21],fill=PURPLE); d.text((700,yy),s,font=F(14),fill=TEXT); yy+=46
    footer(d,5); save(img,"05-architecture.png")

def img6():
    img,d=base()
    title(d,"EVIDENCE & LIMITS · 实测了什么，回避了什么","合规敏感工具的诚实边界","工程质量可验证，真实抓取不鼓励")
    card(d,[56,212,612,700],outline=GREEN)
    d.text((84,234),"实测产出（可核验）",font=F(21),fill=GREEN)
    facts=[("162","测试通过（7 子测试）"),("6","离线 API 路由实测 200"),("4","SQLite 自动建表"),("v2.3.10","服务真实启动版本"),
           ("5","release，Win/macOS 双平台"),("MIT","协议 + 明确免责声明")]
    yy=294
    for a,b in facts:
        d.text((84,yy),a,font=F(21),fill=CYAN); d.text((236,yy+5),b,font=F(14),fill=TEXT); yy+=62
    card(d,[644,212,1224,700],outline=RED)
    d.text((672,234),"边界与合规（证据⑥）",font=F(21),fill=RED)
    lim=["六平台真实下载/登录本次零验证","账号封禁风险，无头环境不做扫码登录","桌面 GUI/注入/抓包/字幕模型未测",
         "1 个 Linux 失败用例暴露 CI 平台盲区","主力单人 156 commits，巴士因子低","对抗性库随平台改版可能失效",
         "README 免责：仅供学习/离线备份、禁商用","使用者自行承担账号与法律责任"]
    yy=284
    for s in lim:
        d.text((672,yy),"· "+s,font=F(14,False),fill=TEXT); yy+=46
    footer(d,6); save(img,"06-evidence-limits.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
