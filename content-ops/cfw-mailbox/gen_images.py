#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cfw-mailbox 六张配图 — Cloudflare 橙+邮件蓝，浅色卡片风。1280x800。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT=os.path.join(os.path.dirname(__file__),"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#f6f7fb"; CARD="#ffffff"; ORANGE="#f6821f"; BLUE="#2563eb"; SKY="#0ea5e9"; GREEN="#16a34a"; RED="#dc2626"
TEXT="#1a1d29"; MUTED="#64748b"; LINE="#e2e8f0"; AMBER="#b45309"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,6],fill=ORANGE); d.rectangle([0,6,W//3,6],fill=BLUE)
    return img,d
def title(d,k,t,sub=None):
    d.text((64,46),k,font=F(22),fill=BLUE)
    d.text((64,82),t,font=F(34),fill=TEXT)
    if sub: d.text((64,136),sub,font=F(19,False),fill=MUTED)
    d.line([64,184,W-64,184],fill=LINE,width=2)
def footer(d,n):
    d.text((64,H-40),"cfw-mailbox · 数据来自本地克隆、单测与文档核验",font=F(16,False),fill=MUTED)
    d.text((W-110,H-44),f"{n:02d} / 06",font=F(19),fill=ORANGE)
def card(d,b,outline=LINE,fill=CARD,w=2): d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def save(img,n):
    p=os.path.join(OUT,n); img.save(p,"PNG"); print("saved",p)

def img1():
    img,d=base()
    title(d,"POSITIONING · 三种自建邮箱路线","不买服务器，也能拥有自己的 Gmail","cfw-mailbox 把完整邮箱跑在你自己的 Cloudflare 账号里")
    cols=[("大厂邮箱",MUTED,["数据在厂商服务器","功能受套餐限制","无法深度定制/接 AI","零运维但不自持"]),
          ("传统自建 (mailcow/mailu)",AMBER,["要一台 VPS 24h 运行","自己管 IMAP/SMTP/反垃圾","运维和安全责任重","成本高、易进垃圾箱"]),
          ("cfw-mailbox (Serverless)",ORANGE,["零服务器，跑在 Cloudflare","数据在自己的 R2 + Durable Object","按用量付费、边缘全球部署","内置 MCP，可被 AI 客户端调用"])]
    x=64
    for t,c,items in cols:
        card(d,[x,224,x+368,694],outline=c,w=3)
        d.rounded_rectangle([x,224,x+368,286],radius=14,fill=c); d.rectangle([x,262,x+368,286],fill=c)
        d.text((x+22,238),t,font=F(22),fill="#ffffff")
        yy=322
        for it in items:
            d.ellipse([x+24,yy+7,x+38,yy+21],fill=c); d.text((x+52,yy),it,font=F(18),fill=TEXT); yy+=72
        x+=392
    footer(d,1); save(img,"01-positioning.png")

def img2():
    img,d=base()
    title(d,"ARCHITECTURE · 全 Cloudflare 原生组件","没有一台虚拟机，全是托管服务拼装","每个邮箱一个 Durable Object，原始邮件存 R2")
    # 上：外部入口
    card(d,[96,220,1184,300],outline=SKY)
    d.text((128,240),"收发入口",font=F(21),fill=SKY)
    d.text((128,274),"收件：Email Routing → Worker email() 处理器（>25MiB 拒收）   ｜   发件：Email Service（env.EMAIL.send）",font=F(17),fill=TEXT)
    # 中：Worker
    card(d,[96,324,1184,430],outline=ORANGE,w=3)
    d.text((128,342),"Cloudflare Worker（Hono + Zod）",font=F(22),fill=ORANGE)
    d.text((128,384),"Cloudflare Access 鉴权（jose 自验 token）· 按邮箱权限 owner/member/viewer · 三级限流 600/30/20 每分钟",font=F(16),fill=TEXT)
    # 下：存储两块
    card(d,[96,454,620,688],outline=BLUE)
    d.text((128,476),"Durable Object（SQLite + Drizzle）",font=F(20),fill=BLUE)
    for i,s in enumerate(["每个邮箱独立一个 DO 实例","消息/会话/标签/搜索/过滤器","单事务写入，Message-ID 去重","单库上限约 9 GiB"]):
        d.text((128,524+i*38),"· "+s,font=F(17),fill=TEXT)
    card(d,[660,454,1184,688],outline=GREEN)
    d.text((692,476),"R2 对象存储",font=F(20),fill=GREEN)
    for i,s in enumerate(["原始 .eml 与附件","HTML 正文 >256KB 落 R2","路径 mailboxes/<id>/messages/","可开 bucket lock 做留存"]):
        d.text((692,524+i*38),"· "+s,font=F(17),fill=TEXT)
    footer(d,2); save(img,"02-architecture.png")

def img3():
    img,d=base()
    title(d,"MAIL FLOW · 收件去重与会话串，发件可撤销","把 Gmail 那些'理所当然'的细节都做了","撤销发送用 Durable Object alarm 实现，不靠定时器进程")
    card(d,[64,220,608,694],outline=BLUE)
    d.text((96,244),"收件链路",font=F(24),fill=BLUE)
    steps=["Email Routing 投递 raw 邮件","postal-mime 解析，大对象转存 R2","DO 单事务存储，重复 Message-ID 跳过","按 In-Reply-To/References 串会话","匹配过滤器，认证失败直接进垃圾邮件","通知在线浏览器，假期自动回复稍后触发"]
    yy=300
    for i,s in enumerate(steps,1):
        d.ellipse([96,yy,128,yy+32],fill=BLUE); d.text((104,yy+4),str(i),font=F(18),fill="#fff")
        d.text((144,yy+5),s,font=F(17),fill=TEXT); yy+=62
    card(d,[640,220,1216,694],outline=ORANGE)
    d.text((672,244),"发件链路",font=F(24),fill=ORANGE)
    st=["草稿随打随存（DRAFT 标签）","点发送 → 移到 OUTBOX","设 DO alarm，撤销窗口 5–30 秒","窗口内撤销 → 退回草稿","alarm 触发 → Email Service 发出","失败退草稿并说明，临时错误 1/5/15 分钟重试"]
    yy=300
    for i,s in enumerate(st,1):
        d.ellipse([672,yy,704,yy+32],fill=ORANGE); d.text((680,yy+4),str(i),font=F(18),fill="#fff")
        d.text((720,yy+5),s,font=F(17),fill=TEXT); yy+=62
    footer(d,3); save(img,"03-mailflow.png")

def img4():
    img,d=base()
    title(d,"SECURITY · 四层防线，默认就关得很紧","邮件天然带攻击面，这个项目把防护写进了架构","而不是靠用户自己记得配置")
    layers=[("① 身份与权限",BLUE,["Cloudflare Access 统一登录，Worker 用 jose 自验 JWT","按邮箱授予 owner/member/只读 viewer","无权访问的邮箱直接返回 404，不暴露存在性","未配 Access 域名/AUD 时拒绝所有请求"]),
            ("② 邮件内容消毒",ORANGE,["DOMPurify 剥离脚本/事件/表单/嵌入","无脚本权限 iframe 沙箱渲染 HTML","链接新标签打开且不带 referrer"]),
            ("③ 防打开追踪",GREEN,["iframe 内 CSP 默认拦截远程图片/CSS/字体","点'显示图片'才加载，发件人无法偷跑像素","cid 内嵌图只从本邮件附件提供"]),
            ("④ 传输与推送",SKY,["每请求 nonce CSP、HSTS、nosniff、X-Frame-Options","状态变更强制 JSON + 同源，触发 CORS 预检","Web Push 按 RFC8291 端到端加密 + VAPID 签名"])]
    pos=[(64,220),(660,220),(64,462),(660,462)]
    for (t,c,items),(x,y) in zip(layers,pos):
        card(d,[x,y,x+556,y+218],outline=c)
        d.rectangle([x,y,x+8,y+218],fill=c)
        d.text((x+28,y+16),t,font=F(21),fill=c)
        yy=y+58
        for it in items:
            d.text((x+28,yy),"· "+it,font=F(15),fill=TEXT); yy+=34
    footer(d,4); save(img,"04-security.png")

def img5():
    img,d=base()
    title(d,"AI & MCP · 让 Claude、Cursor 帮你处理邮件","能力是可选的，钥匙在你自己手里","BYOK 密钥加密存储，AI 只读、不能偷偷发信")
    card(d,[64,222,608,692],outline=ORANGE)
    d.text((96,246),"可选 AI 助手（BYOK）",font=F(23),fill=ORANGE)
    ai=["总结会话、辅助写信、改写/润色/纠错","'问我的收件箱'：检索并引用来源回答","支持 Anthropic/OpenAI/Gemini/OpenAI 兼容","也可用 Cloudflare Workers AI（账号计费）","密钥 AES-256-GCM 加密，永不回传浏览器","邮件标记为不可信内容，防提示词注入","每次都由点击触发，AI 只读不能发/删"]
    yy=300
    for s in ai:
        d.ellipse([96,yy+7,110,yy+21],fill=ORANGE); d.text((124,yy),s,font=F(16),fill=TEXT); yy+=52
    card(d,[640,222,1216,692],outline=BLUE)
    d.text((672,246),"/mcp 端点",font=F(23),fill=BLUE)
    mc=["MCP 协议，Claude Code/Cursor/Zed 直连","可列邮件、搜索、读信、起草、发送","复用网页端完全相同的权限校验","两种鉴权：Bearer MCP_TOKEN 或 Access 身份","Bearer token 等同管理员，需像密码保管","只读 viewer 在 MCP 里同样只能读","/mcp 永不开放：无有效凭证一律拒绝"]
    yy=300
    for s in mc:
        d.ellipse([672,yy+7,686,yy+21],fill=BLUE); d.text((700,yy),s,font=F(16),fill=TEXT); yy+=52
    footer(d,5); save(img,"05-ai-mcp.png")

def img6():
    img,d=base()
    title(d,"EVIDENCE & LIMITS · 实测结果与必须知道的边界","小项目工程素养在线，但有一个合规硬伤","先看清 LICENSE 缺口和 Cloudflare 绑定，再决定要不要用")
    card(d,[64,222,612,694],outline=GREEN)
    d.text((96,246),"本地实测（一手）",font=F(23),fill=GREEN)
    facts=[("162","个单元测试全过（20 文件，107 秒）"),("0","typecheck 类型错误，EXIT=0"),("166","个 TS/TSX 文件，约 2.5 万行"),("40","个测试文件（22 单测 + 18 e2e）"),("CI","typecheck + test + build 全流程")]
    yy=304
    for a,b in facts:
        d.text((96,yy),a,font=F(27),fill=BLUE); d.text((236,yy+7),b,font=F(16),fill=TEXT); yy+=68
    card(d,[644,222,1216,694],outline=RED)
    d.text((676,246),"边界与风险",font=F(23),fill=RED)
    lim=["LICENSE 硬伤：README 写 Apache-2.0，但仓库无 LICENSE 文件，GitHub 标记为空——法律上默认版权保留，商用前务必让作者补","仅 1 位贡献者、0 release、34 star，长期维护存不确定性","强绑定 Cloudflare：DO 单邮箱 10GB、Email Service 有发送配额","配置门槛：Access/R2/DO/Email Routing 全套都要接","e2e 依赖特定 Playwright 浏览器版本，CI 本身不跑 e2e"]
    yy=300
    for s in lim:
        # 简单换行
        line=s; maxlen=27
        while len(line)>maxlen:
            d.text((676,yy),"· "+line[:maxlen],font=F(15),fill=TEXT); line=line[maxlen:]; yy+=30
        d.text((676,yy),"· "+line,font=F(15),fill=TEXT); yy+=40
    footer(d,6); save(img,"06-evidence-limits.png")

for fn in (img1,img2,img3,img4,img5,img6): fn()
print("ALL DONE")
