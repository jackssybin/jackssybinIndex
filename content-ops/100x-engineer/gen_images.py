#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os
BASE=os.path.dirname(__file__); OUT=os.path.join(BASE,"images"); os.makedirs(OUT,exist_ok=True)
W,H=1280,800
BG="#eef8f4"; CARD="#ffffff"; INK="#1c302b"; SUB="#5d746d"; LINE="#d3e6df"
MINT="#23856d"; MINT_D="#17624f"; MINT_L="#e0f2ec"; BLUE="#4778a5"; BLUE_L="#e7eff7"
ORANGE="#b67a2d"; ORANGE_L="#fbefdf"; PURPLE="#765ca7"; PURPLE_L="#f0ebf8"; RED="#b9534f"; GRAY="#7a8b85"
FD="/usr/share/fonts/google-noto-cjk/"
def F(s,b=True): return ImageFont.truetype(FD+("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"),s)
def base():
 im=Image.new("RGB",(W,H),BG);d=ImageDraw.Draw(im);d.rectangle([0,0,W,7],fill=MINT);d.rectangle([0,7,W//3,7],fill=BLUE);return im,d
def title(d,k,t,sub=None):
 d.text((60,40),k,font=F(20),fill=MINT);d.text((60,76),t,font=F(25),fill=INK)
 if sub:d.text((60,121),sub,font=F(15,False),fill=SUB)
 d.line([60,162,W-60,162],fill=LINE,width=2)
def footer(d,n,total=4):
 d.text((60,H-37),"100x-engineer-skill 实测 · Node 22 / 隔离 HOME / 原仓库 v0.1.9（2026-12-20）",font=F(12,False),fill=GRAY)
 d.text((W-104,H-42),f"{n:02d} / {total:02d}",font=F(18),fill=MINT)
def card(d,b,outline=LINE,fill=CARD,w=2):d.rounded_rectangle(b,radius=14,fill=fill,outline=outline,width=w)
def save(im,n):p=os.path.join(OUT,n);im.save(p);print("saved",p)

def workflow():
 im,d=base();title(d,"PIPELINE · 从“做完了”到“有证据”","100x 把一次 Agent 开发拆成计划、构建、复核和报告","普通完整运行可能持续数小时；15 分钟了解流程可用 /100x-mockup，但它明确标记为未复核")
 steps=[("01","Plan","写可测试的 brief\n确定必须守住的性质",MINT),("02","Build","先做高风险部分\n截图、跑真实功能",BLUE),("03","Review","第二模型挑错\n发现项逐条处理",PURPLE),("04","Report","保留命令与证据\n未完成也要写原因",ORANGE)]
 x=56;cw=276;y=204
 for num,en,desc,c in steps:
  card(d,[x,y,x+cw,y+252],outline=c,w=2)
  d.rounded_rectangle([x,y,x+cw,y+58],radius=14,fill=c);d.rectangle([x,y+32,x+cw,y+58],fill=c)
  d.text((x+18,y+13),num,font=F(19),fill="#fff");d.text((x+82,y+12),en,font=F(21),fill="#fff")
  yy=y+92
  for line in desc.split("\n"):d.text((x+20,yy),line,font=F(15,False),fill=INK);yy+=34
  if num!="04":d.text((x+cw+8,y+105),"→",font=F(22),fill=SUB)
  x+=298
 card(d,[56,486,1224,594],outline=MINT,fill=MINT_L)
 d.text((82,504),"产物：.100x/REPORT.html、截图、评审意见、决策记录；verify/ledger.tsv 记录检查覆盖的代码。",font=F(15),fill=INK)
 d.text((82,540),"检查不是“跑过一次”就算数：代码变化后对应条目会过期，需要重新验证。",font=F(15),fill=SUB)
 card(d,[56,616,1224,704],outline=ORANGE,fill=ORANGE_L)
 d.text((82,633),"成本与权限：每次打磨和评审都会消耗模型额度；命令以你的权限运行，",font=F(14),fill=INK)
 d.text((82,666),"Agent 与 reviewer 会把代码上下文发送给所选模型供应商。不要在不受信任的仓库里盲目执行 verify 命令。",font=F(14),fill=SUB)
 footer(d,1);save(im,"01-workflow-cn.png")

def verification():
 im,d=base();title(d,"VERIFICATION · 它证明的是一个小模型","不是整个 App 的数学正确性；六种性质必须写成可失败的规则","检查器直接调用项目真实函数，并探索状态、前置条件、后置条件、不变量与活性")
 rows=[("state","状态","账单金额、人数、小费、计算结果等纯 JSON 数据"),
       ("transitions","迁移","账单操作等迁移，以及每一步尝试的参数"),
       ("preconditions","前置条件","什么状态允许执行，拒绝要抛错还是保持不变"),
       ("postconditions","后置条件","每次执行后哪些字段必须满足什么关系"),
       ("invariants","不变量","任何可达状态都不能为负、金额必须守恒等"),
       ("liveness","活性","在公平调度和持续请求下，有效订单最终能结算")]
 y=198
 for i,(en,cn,desc) in enumerate(rows):
  x=56 if i%2==0 else 650; yy=198+(i//2)*126; w=574
  c=[MINT,BLUE,PURPLE,ORANGE,MINT,BLUE][i]
  card(d,[x,yy,x+w,yy+108],outline=c,w=2)
  d.text((x+20,yy+15),cn,font=F(18),fill=c);d.text((x+34+d.textlength(cn,font=F(18)),yy+19),en,font=F(12),fill=GRAY)
  # 自动按长度折行（中文按字符粗略切）
  line=desc
  if len(line)>29:
   cut=29; d.text((x+20,yy+55),line[:cut],font=F(13,False),fill=INK);d.text((x+20,yy+80),line[cut:],font=F(13,False),fill=INK)
  else:d.text((x+20,yy+58),line,font=F(13,False),fill=INK)
 card(d,[56,594,1224,704],outline=RED,fill="#fbeceb")
 d.text((82,611),"关键边界：守卫只检查被列出的输入值；pinned 对字段做抽样而非穷尽；搜索触顶会标记 BOUNDED，",font=F(14),fill=INK)
 d.text((82,645),"此时不能据此判定活性成立。检查通过也只覆盖模型和实际访问的输入，不覆盖没人写出的业务约束。",font=F(14),fill=SUB)
 d.text((82,676),"所以它还要求保留完整结果测试、读取证据，并用突变测试检验检查器本身。",font=F(13),fill=RED)
 footer(d,2);save(im,"02-six-properties-v2.png")

def evidence():
 im,d=base();title(d,"EVIDENCE · 我实际跑出的三组结果","原版全 pass；删掉 pay 的整数守卫后退出码 1；强度套件 39 项通过","没有调用模型完成完整原型，以下验证的是仓库自带检查器、CLI、安装与项目初始化")
 # left terminal
 card(d,[56,196,760,612],outline=MINT,w=2)
 d.rounded_rectangle([56,196,760,238],radius=14,fill=MINT_D);d.rectangle([56,220,760,238],fill=MINT_D)
 for i,c in enumerate([RED,ORANGE,MINT]):d.ellipse([76+i*22,209,88+i*22,221],fill=c)
 d.text((160,207),"mutation experiment",font=F(13),fill="#fff")
 lines=[("$ node property-checker.mjs",MINT_D),("原版：全部检查通过，EXIT=0",MINT),("",INK),
        ("$ 删除 !Number.isInteger(amount) ||",MINT_D),("$ node checker-mutated.mjs",MINT_D),
        ("EXIT=1",RED),("FAIL guard:pay",RED),
        ("模型禁止 pay(1.5)，实现却接受了",INK),("paid: 1.5，Steps: pay(1.5)",INK),
        ("",INK),("仅改实现，模型 pre 条件保持不变",SUB)]
 yy=258
 for txt,c in lines:d.text((80,yy),txt,font=F(14,False),fill=c);yy+=30
 # right stats
 stats=[("8132","GitHub star（2026-12-20）",BLUE),("13","技能入口 / v0.1.9",PURPLE),
        ("95 / 95","新版检查器杀死植入突变",MINT),("77 / 95","0.1.4 冻结检查器对照",ORANGE)]
 y=196
 for big,small,c in stats:
  card(d,[790,y,1224,y+92],outline=c,w=2)
  d.text((814,y+12),big,font=F(26),fill=c);d.text((814,y+54),small,font=F(13,False),fill=INK);y+=106
 card(d,[56,636,1224,704],outline=BLUE,fill=BLUE_L)
 d.text((82,648),"另：全量 npm test 1192 项（1145 通过、47 跳过、0 失败）；100x validate ok；",font=F(13),fill=INK)
 d.text((82,676),"隔离 HOME 安装成功（21/24 doctor）；空项目 init 成功，生成 .100x、decisions.tsv、STATE.md 并初始化 git。",font=F(13),fill=SUB)
 footer(d,3);save(im,"03-evidence.png")

def install():
 im,d=base();title(d,"INSTALL · 先校验发布包，再让 Agent 调用","Node 22+、git 和一个读取 SKILL.md 的编程 Agent；不必先给模型密钥","建议先 --dry-run；安装会在 HOME 下创建 ~/.100x、~/.agents/skills 链接和 ~/.local/bin/100x")
 card(d,[56,198,610,566],outline=MINT,w=2)
 d.text((82,218),"从克隆源码安装（本次实测路径）",font=F(18),fill=MINT)
 code=["git clone <repo>","cd 100x-engineer-skill","./scripts/install.sh --dry-run","./scripts/install.sh","","# 空项目初始化","cd /path/to/your/project","100x init"]
 yy=266
 for line in code:d.text((84,yy),line or " ",font=F(14,False),fill=INK);yy+=34
 card(d,[650,198,1224,566],outline=PURPLE,w=2)
 d.text((676,218),"在 Agent 里使用",font=F(18),fill=PURPLE)
 items=[("1","/100x-setup","选择模型套餐、构建者与评审者"),("2","/100x","用自然语言给出完整任务"),("3","/100x-mockup","约 15 分钟快速看原型，无独立评审"),("4","/100x-status","查看阶段、待办和决定记录"),("5","/100x-continue","继续未完成的运行")]
 yy=268
 for num,cmd,desc in items:
  d.ellipse([678,yy,706,yy+28],fill=PURPLE);d.text((687,yy+3),num,font=F(14),fill="#fff")
  d.text((720,yy),cmd,font=F(15),fill=INK);d.text((720,yy+29),desc,font=F(12,False),fill=SUB);yy+=57
 card(d,[56,590,1224,704],outline=ORANGE,fill=ORANGE_L)
 d.text((82,607),"Windows/Codex/Cursor 等调用形式不同：Codex 用 $100x-setup / $100x，OpenCode/Windsurf 用 @。",font=F(14),fill=INK)
 d.text((82,640),"正式安装优先使用 docs/install.md 中固定版本与 SHA-256 的 release 命令；",font=F(14),fill=SUB)
 d.text((82,671),"本次没有写入真实 ~/.agents，也没有运行 /100x 完整模型流水线。",font=F(13),fill=RED)
 footer(d,4);save(im,"04-install.png")

if __name__=="__main__":
 workflow();verification();evidence();install()
