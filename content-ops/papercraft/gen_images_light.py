#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""papercraft 微信配图（浅色 lapis 风，1280x800）。
原理信息图用浅色底贴合公众号主题；真实运行案例图单独引用项目 gallery。"""
from PIL import Image, ImageDraw, ImageFont
import os
OUT = os.path.join(os.path.dirname(__file__), "images")
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 800
# 浅色 lapis 调色板
BG = "#eef3fb"; CARD = "#ffffff"; INK = "#1f2d42"; SUB = "#5b6b82"; LINE = "#d6e0f0"
LAPIS = "#4870ac"; LAPIS_D = "#2f5285"; LAPIS_L = "#e3ecfa"
GREEN = "#2f8f5b"; GREEN_L = "#e3f4ea"; ORANGE = "#c07a2e"; ORANGE_L = "#fbeede"
PURPLE = "#7a5bb0"; PURPLE_L = "#efe9f9"; GOLD = "#b8862f"; RED = "#c0504d"; GRAY="#7a8699"
FD = "/usr/share/fonts/google-noto-cjk/"
def F(s, b=True):
    return ImageFont.truetype(FD + ("NotoSansCJK-Bold.ttc" if b else "NotoSansCJK-Regular.ttc"), s)
def base():
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 7], fill=LAPIS); d.rectangle([0, 7, W // 3, 7], fill=GREEN)
    return img, d
def title(d, k, t, sub=None):
    d.text((60, 40), k, font=F(21), fill=LAPIS)
    d.text((60, 76), t, font=F(28), fill=INK)
    if sub: d.text((60, 126), sub, font=F(18, False), fill=SUB)
    d.line([60, 170, W - 60, 170], fill=LINE, width=2)
def footer(d, n):
    d.text((60, H - 38), "papercraft · 无头服务器真实运行单元与剪纸测试，浏览器渲染套件因无 GPU 未复现", font=F(14, False), fill=GRAY)
    d.text((W - 104, H - 42), f"{n:02d} / 05", font=F(19), fill=LAPIS)
def card(d, b, outline=LINE, fill=CARD, w=2):
    d.rounded_rectangle(b, radius=14, fill=fill, outline=outline, width=w)
def term(d, b, lines):
    card(d, b, outline=LINE)
    x0, y0, x1, y1 = b
    d.rounded_rectangle([x0, y0, x1, y0 + 34], radius=14, fill=LAPIS_D); d.rectangle([x0, y0 + 18, x1, y0 + 34], fill=LAPIS_D)
    for i, c in enumerate([RED, GOLD, GREEN]):
        d.ellipse([x0 + 16 + i * 24, y0 + 12, x0 + 28 + i * 24, y0 + 24], fill=c)
    yy = y0 + 52
    for txt, c in lines:
        d.text((x0 + 22, yy), txt, font=F(15), fill=c); yy += 28
def save(img, n):
    p = os.path.join(OUT, n); img.save(p, "PNG"); print("saved", p)

def img1():
    img, d = base()
    title(d, "POSITIONING · 两种生成视觉的路线", "4301 星 papercraft：用代码把卡片折起来", "Agent Skill · MIT · v0.7.0 · 7131 行 JS + 3426 行 Python")
    cols = [
        ("AI 文生图（抽卡）", ORANGE, ORANGE_L, ["黑盒 prompt，结果不可复现", "塑料感、光影假、风格漂移", "无法回归、无法进 CI", "质量靠人眼挑，没有客观标准"]),
        ("papercraft（代码折纸）", LAPIS, LAPIS_L, ["three.js / Canvas 纯代码生成", "8 条带阈值的材质规则", "measure.py 把审美变成闸门", "结果确定、可 diff、可回滚"]),
    ]
    x = 96
    for t, c, bgc, items in cols:
        card(d, [x, 212, x + 500, 700], outline=c, w=3)
        d.rounded_rectangle([x, 212, x + 500, 276], radius=14, fill=bgc); d.rectangle([x, 252, x + 500, 276], fill=bgc)
        d.text((x + 18, 230), t, font=F(20), fill=c)
        yy = 318
        for it in items:
            d.ellipse([x + 24, yy + 7, x + 38, yy + 21], fill=c); d.text((x + 54, yy), it, font=F(16), fill=INK); yy += 82
        x += 560
    footer(d, 1); save(img, "01-positioning.png")

def img2():
    img, d = base()
    title(d, "MATERIAL MODEL · 像不像纸，拆成 8 条可量化规则", "每条规则都带数值阈值，而不是『做得像一点』", "数字来自一款已上线同风格游戏的实测，不是拍脑袋")
    rules = [
        ("薄片厚度", "主角高度的 1.5–3%", LAPIS),
        ("绝对哑光", "wrap≈0.3，零高光零反射", GREEN),
        ("单侧低光", "偏轴 45–65°，抬高 45–55°", ORANGE),
        ("彩色软阴影", "半影≈0.2–0.3×间隙，带世界色", PURPLE),
        ("分层拼贴", "3–5 墨水 × 3+ 明度层级", LAPIS),
        ("切边", "深棕 1.5–2.5px，无白色光晕", GOLD),
        ("微距移轴", "焦带 36–45%，focusHeight 0.55–0.75", LAPIS),
        ("密集可读", "约 20 种、100–250 个纸片", GREEN),
    ]
    x0, y0, cw, ch, gap = 56, 208, 278, 118, 16
    for i, (k, v, c) in enumerate(rules):
        col = i % 4; row = i // 4
        x = x0 + col * (cw + gap); y = y0 + row * (ch + gap)
        card(d, [x, y, x + cw, y + ch], outline=c, w=2)
        d.rectangle([x, y, x + 6, y + ch], fill=c)
        d.text((x + 20, y + 18), k, font=F(19), fill=c)
        d.text((x + 20, y + 58), v, font=F(14, False), fill=INK)
    footer(d, 2); save(img, "02-material-rules.png")

def img3():
    img, d = base()
    title(d, "EVIDENCE · 无头服务器实跑：45 项检查全绿", "证据①③：零依赖克隆，离线跑通两套测试", "node v22 · 系统 Python 3.11 · 不启动浏览器、不调付费 API")
    term(d, [56, 200, 1224, 560], [
        ("$ git clone --depth 1 https://github.com/xikhar/papercraft.git", LAPIS_D),
        ("$ node tests/unit.mjs", LAPIS_D),
        ("=== 1. paperkit-2d.js ===   4 PASS   （形状 / 自交检测）", SUB),
        ("=== 2. paper-motion.js === 7 PASS   （弹簧超调 / 路径连续性 / π 接缝）", SUB),
        ("=== 3. paper-sound.js ===  5 PASS   （FFT 频谱 / WAV 编码 / 收集器）", SUB),
        ("=== 4. paper-music.js ===  1 PASS   （毛毡钢琴音色）", SUB),
        ("ALL 17 UNIT TESTS PASSED!", GREEN),
        ("$ python3 tests/cutouts.py", LAPIS_D),
        ("cutouts: 28/28 checks passed   （4x 超采样抠图 / 透明通道 / despill）", GREEN),
        ("合计已验证：17 + 28 = 45 项自动化检查，0 失败", GREEN),
    ])
    card(d, [56, 584, 1224, 700], outline=ORANGE, fill=ORANGE_L)
    d.text((84, 604), "环境坑：测试用 python -I 隔离模式，忽略 PYTHONPATH 且只搜 /usr/lib；", font=F(16), fill=INK)
    d.text((84, 640), "numpy/Pillow/playwright 装在 /usr/local/lib64，软链到隔离搜索路径后 28 项立即全绿（非代码缺陷）。", font=F(16), fill=SUB)
    footer(d, 3); save(img, "03-test-evidence.png")

def img4():
    img, d = base()
    title(d, "BOUNDARY · 浏览器套件为什么本机没跑起来", "诚实交代：26 个 browser check 未复现", "需要 Playwright + Chrome + ffmpeg，且吃 GPU 与内存")
    term(d, [56, 200, 1224, 470], [
        ("依赖其实装齐：ffmpeg 7.0.2 / playwright / chromium 都在", GREEN),
        ("$ python3 tests/browser.py --only stills", LAPIS_D),
        ("Chrome 进程组膨胀到 17 个，可用内存跌破 600MB", RED),
        ("SwiftShader 软件 WebGL：单张 2D 截图 >5 分钟无产物", RED),
        ("--single-process → headless-shell 启动即 TargetClosedError", RED),
    ])
    card(d, [56, 494, 1224, 700], outline=PURPLE, fill=PURPLE_L, w=2)
    d.text((84, 516), "结论：这是 1.9GB 无 GPU 无头环境的硬约束，不是 papercraft 的问题。", font=F(17), fill=INK)
    d.text((84, 556), "browser.py 验证三种光照氛围、9:16 出图、WebCodecs/PNG 视频帧、胶片灯光随时间变化——", font=F(15, False), fill=SUB)
    d.text((84, 588), "设计运行场景是带 GPU 或 4GB+ 内存的桌面/CI。本文只对实际跑过的 45 项背书，", font=F(15, False), fill=SUB)
    d.text((84, 620), "浏览器端视觉效果不做未经验证的承诺。", font=F(15, False), fill=SUB)
    footer(d, 4); save(img, "04-browser-boundary.png")

def img5():
    img, d = base()
    title(d, "INSIGHT · 把主观审美翻译成 CI 可判定的红线", "measure.py：测量渲染产物，而不是约束写代码的人", "传统设计系统管 token，它直接管最终画面的物理量")
    gates = [
        ("focusHeight", "≥ 0.35", "焦平面太靠上会整片糊", LAPIS),
        ("paletteDE", "≤ 9.0", "CIELAB 色差，超了就是调色板漂移", GREEN),
        ("paletteWorst", "≤ 16.0", "最大簇色差，抓住偏色区域", ORANGE),
        ("greenPct", "≤ 15%", "超了像电子游戏草皮，调灰一档", PURPLE),
    ]
    x = 56
    for k, v, why, c in gates:
        card(d, [x, 214, x + 278, 560], outline=c, w=2)
        d.rounded_rectangle([x, 214, x + 278, 270], radius=14, fill=c); d.rectangle([x, 248, x + 278, 270], fill=c)
        d.text((x + 16, 228), k, font=F(17), fill="#ffffff")
        d.text((x + 16, 300), v, font=F(30), fill=c)
        line = ""; yy = 380
        for ch in why:
            line += ch
            if len(line) >= 12:
                d.text((x + 16, yy), line, font=F(14, False), fill=INK); line = ""; yy += 26
        if line: d.text((x + 16, yy), line, font=F(14, False), fill=INK)
        x += 296
    card(d, [56, 586, 1224, 700], outline=LAPIS, fill=LAPIS_L)
    d.text((84, 606), "多套闸门：storybook（白天）/ dusk（黄昏，放宽调色板）/ night（夜晚，关调色板闸门）/ flat（UI 平面，无镜头）", font=F(15), fill=INK)
    d.text((84, 642), "价值：生成逻辑重写也不怕，只要画面物理量仍在闸门内，风格就不会悄悄漂移。", font=F(15, False), fill=SUB)
    footer(d, 5); save(img, "05-engineering-insight.png")

if __name__ == "__main__":
    for fn in (img1, img2, img3, img4, img5):
        fn()
    print("ALL 5 LIGHT IMAGES DONE")
