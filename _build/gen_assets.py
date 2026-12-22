# -*- coding: utf-8 -*-
"""用用户实拍抠图自动设计站点图片：
- p/<sid>.webp   900x675 浅色产品卡图（列表/首页卡片、og）
- b/<sid>.webp   900x675 深蓝工业风 banner 图（产品页/栏目页右上）
- hero-hall.webp 1600x1200 车间实拍 + 蓝色大功率电源组构图（首页 Hero）
- hall-line.webp 1600x1200 车间整线实拍（资讯/关于页）
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
CUT = os.path.join(BASE, "assets", "img", "cut")
SRC = "/home/user/Doubao/chats/38461629926005762/assets/from-docx/word/media"
OUTP = os.path.join(BASE, "assets", "img", "p")
OUTB = os.path.join(BASE, "assets", "img", "b")
for d in (OUTP, OUTB):
    os.makedirs(d, exist_ok=True)

CARD_W, CARD_H = 900, 675


def cut(name):
    return Image.open(os.path.join(CUT, name + ".webp")).convert("RGBA")


def vgrad(size, top, bottom):
    w, h = size
    t = np.linspace(0, 1, h)[:, None]
    arr = np.zeros((h, w, 3), np.float32)
    for i in range(3):
        arr[:, :, i] = top[i] + (bottom[i] - top[i]) * t
    return Image.fromarray(arr.astype(np.uint8))


def radial(size, center, radius, color, strength=1.0):
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - center[0]) ** 2 + (yy - center[1]) ** 2) / radius
    a = np.clip(1 - d, 0, 1) ** 2 * strength
    layer = np.zeros((h, w, 4), np.uint8)
    layer[:, :, 0], layer[:, :, 1], layer[:, :, 2] = color
    layer[:, :, 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(layer, "RGBA")


def fit(im, bw, bh):
    s = min(bw / im.width, bh / im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def shadow(size, box, blur=28, alpha=90):
    w, h = size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse(box, fill=alpha)
    m = m.filter(ImageFilter.GaussianBlur(blur))
    sh = Image.new("RGBA", (w, h), (30, 45, 65, 0))
    sh.putalpha(m)
    return sh


def card(sid, cutname):
    bg = vgrad((CARD_W, CARD_H), (246, 249, 253), (223, 232, 242))
    bg = Image.alpha_composite(bg.convert("RGBA"), radial((CARD_W, CARD_H), (CARD_W * .5, CARD_H * .42), CARD_W * .62, (255, 255, 255), .95))
    # 细网格
    grid = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(grid)
    for x in range(0, CARD_W, 45):
        d.line([(x, 0), (x, CARD_H)], fill=(120, 145, 175, 22))
    for y in range(0, CARD_H, 45):
        d.line([(0, y), (CARD_W, y)], fill=(120, 145, 175, 22))
    bg = Image.alpha_composite(bg, grid)
    prod = fit(cut(cutname), int(CARD_W * .80), int(CARD_H * .80))
    px, py = (CARD_W - prod.width) // 2, int(CARD_H * .93 - prod.height)
    bg = Image.alpha_composite(bg, shadow((CARD_W, CARD_H),
                                         (px + prod.width * .12, py + prod.height * .93,
                                          px + prod.width * .88, py + prod.height * 1.02),
                                         blur=22, alpha=105))
    bg.paste(prod, (px, py), prod)
    # 底部渐隐
    fade = vgrad((CARD_W, CARD_H), (255, 255, 255), (210, 220, 233))
    mask = Image.new("L", (CARD_W, CARD_H), 0)
    ImageDraw.Draw(mask).rectangle([0, int(CARD_H * .90), CARD_W, CARD_H], fill=70)
    mask = mask.filter(ImageFilter.GaussianBlur(30))
    bg = Image.composite(fade.convert("RGBA"), bg, mask)
    bg.convert("RGB").save(os.path.join(OUTP, sid + ".webp"), "WEBP", quality=86, method=6)


def banner(sid, cutname):
    bg = vgrad((CARD_W, CARD_H), (8, 22, 40), (18, 46, 78)).convert("RGBA")
    bg = Image.alpha_composite(bg, radial((CARD_W, CARD_H), (CARD_W * .74, CARD_H * .46), CARD_W * .58, (24, 190, 214), .55))
    grid = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(grid)
    for x in range(0, CARD_W, 45):
        d.line([(x, 0), (x, CARD_H)], fill=(120, 205, 230, 26))
    for y in range(0, CARD_H, 45):
        d.line([(0, y), (CARD_W, y)], fill=(120, 205, 230, 26))
    bg = Image.alpha_composite(bg, grid)
    prod = fit(cut(cutname), int(CARD_W * .84), int(CARD_H * .84))
    px, py = (CARD_W - prod.width) // 2, int(CARD_H * .94 - prod.height)
    glow = radial((CARD_W, CARD_H), (px + prod.width // 2, py + prod.height // 2), prod.width * .62, (90, 220, 240), .40)
    bg = Image.alpha_composite(bg, glow)
    bg = Image.alpha_composite(bg, shadow((CARD_W, CARD_H),
                                         (px + prod.width * .10, py + prod.height * .92,
                                          px + prod.width * .90, py + prod.height * 1.01),
                                         blur=26, alpha=170))
    bg.paste(prod, (px, py), prod)
    bg.convert("RGB").save(os.path.join(OUTB, sid + ".webp"), "WEBP", quality=86, method=6)


# ---------- 产品图分组：series -> 功率档 -> 实拍图 ----------
POOL = {
    "PS": {  # 单脉冲：通用灰白机柜
        "small": ["p104", "p17", "p95", "p49"],
        "mid":   ["p110", "p108", "p102", "p82"],
        "high":  ["p34", "p66", "p115", "p126"],
        "max":   ["p68", "p70", "p69"],
    },
    "DPS": {  # 双脉冲：机架式 + 双柜
        "small": ["p17", "p104", "p54"],
        "mid":   ["p24", "p53", "p116"],
        "high":  ["p135", "p136", "p64"],
        "max":   ["p69", "p70", "p68"],
    },
    "HPS": {  # 高频：机架式/紧凑/高频柜
        "small": ["p4", "p5", "p47", "p57"],
        "mid":   ["p46", "p48", "p50", "p7"],
        "high":  ["p111", "p119", "p143"],
        "max":   ["p142", "p114", "p133"],
    },
    "MAO": {  # 微弧氧化：高压大柜/带母线
        "small": ["p33", "p128", "p34"],
        "mid":   ["p72", "p96", "p103"],
        "high":  ["p71", "p63", "p137"],
        "max":   ["p137", "p63", "p2"],
    },
    "PE": {  # 脉冲电解：电解/电絮凝柜
        "small": ["p109", "p124", "p27"],
        "mid":   ["p78", "p122", "p130"],
        "high":  ["p138", "p135", "p34"],
        "max":   ["p137", "p2", "p69"],
    },
    "LINE": {  # 整线集中供电
        "max": ["p137", "p2", "p69", "p68"],
    },
}


def build_pool():
    made = 0
    for series, tiers in POOL.items():
        for tier, cuts in tiers.items():
            for i, c in enumerate(cuts):
                if not os.path.exists(os.path.join(CUT, c + ".webp")):
                    print("skip missing", c)
                    continue
                sid = f"{series.lower()}-{tier}-{i+1}"
                card(sid, c)
                banner(sid, c)
                made += 2
    print("composed", made)


def hall_hero():
    import numpy as _np
    src = Image.open(os.path.join(SRC, "image93.jpeg")).convert("RGB")
    w, h = src.size
    nh = int(w * 3 / 4)
    top = max(0, (h - nh) // 2)
    crop = src.crop((0, top, w, min(h, top + nh))).resize((1600, 1200), Image.LANCZOS)
    hero = crop.convert("RGBA")
    # 整体压暗 + 左上到右下渐深，保证右侧构图与左侧文字对比
    dark = Image.new("RGBA", (1600, 1200), (4, 14, 28, 0))
    a = _np.zeros((1200, 1600), _np.float32)
    yy, xx = _np.mgrid[0:1200, 0:1600]
    a = _np.clip(0.28 + 0.34 * ((xx / 1600) * 0.6 + (yy / 1200) * 0.4), 0, 0.72)
    dark.putalpha(Image.fromarray((a * 255).astype(_np.uint8)))
    hero = Image.alpha_composite(hero, dark)
    # 右侧青色氛围光
    hero = Image.alpha_composite(hero, radial((1600, 1200), (1180, 700), 820, (16, 90, 130), .55))
    unit = fit(cut("p137"), 640, 640)
    ux, uy = 1600 - unit.width - 150, 1200 - unit.height - 120
    # 投影
    sh = Image.new("L", (1600, 1200), 0)
    ImageDraw.Draw(sh).ellipse([ux + 40, uy + unit.height * .92, ux + unit.width - 40, uy + unit.height * 1.04], fill=190)
    sh = sh.filter(ImageFilter.GaussianBlur(34))
    shl = Image.new("RGBA", (1600, 1200), (0, 8, 18, 0)); shl.putalpha(sh)
    hero = Image.alpha_composite(hero, shl)
    hero = Image.alpha_composite(hero, radial((1600, 1200), (ux + unit.width // 2, uy + unit.height // 2), unit.width * .85, (60, 200, 230), .30))
    hero.paste(unit, (ux, uy), unit)
    # 暗角
    vig = radial((1600, 1200), (800, 600), 1250, (2, 8, 16), 1.0)
    inv = Image.new("RGBA", (1600, 1200), (0, 0, 0, 0))
    inv.paste(vig, (0, 0))
    hero.convert("RGB").save(os.path.join(BASE, "assets", "img", "hero-hall.webp"), "WEBP", quality=88, method=6)

    src2 = Image.open(os.path.join(SRC, "image94.png")).convert("RGB")
    w, h = src2.size
    left = src2.crop((0, 0, int(w * 0.70), h))
    nh = int(left.width * 3 / 4)
    tp = max(0, (left.height - nh) // 2)
    left.crop((0, tp, left.width, min(left.height, tp + nh))).resize((1600, 1200), Image.LANCZOS).save(
        os.path.join(BASE, "assets", "img", "hall-line.webp"), "WEBP", quality=86, method=6)
    print("hero + hall done")


if __name__ == "__main__":
    build_pool()
    hall_hero()
