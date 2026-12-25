#!/usr/bin/env python3
"""keneI Nest 图标设计（红蓝内核感版）：
红 → 蓝对角渐变底 + 白色圆角方块 + 深蓝黑芯片棋盘格：
左上格红、右下格蓝、右上/左下为白，四边 16 根引脚（上/左红、下/右蓝），
黑格内带电路走线，中心是一枚白色「内核圆环 + 核点」。
纯几何矢量式绘制，2048 超采样后缩小。"""
from PIL import Image, ImageDraw, ImageFilter

S = 2048  # 绘制尺寸（4 倍超采样，最终缩到 1024）

RED_LIGHT = (240, 92, 82, 255)
RED = (226, 62, 54, 255)
RED_DARK = (176, 36, 40, 255)
BLUE_LIGHT = (96, 138, 244, 255)
BLUE = (46, 92, 216, 255)
BLUE_DARK = (28, 58, 160, 255)
INK = (15, 20, 44, 255)
WHITE = (255, 255, 255, 255)
TRACE_ON_RED = (255, 228, 222, 255)
TRACE_ON_BLUE = (212, 226, 255, 255)
# 兼容旧引用（预览等处）
GOLD = (197, 134, 58, 255)


def _lerp(a, b, t):
    return int(round(a + (b - a) * t))


def _bg(size):
    """红 → 蓝对角渐变 + 左上红光 / 右下蓝光柔光 + 隐约同心圆环暗纹。"""
    img = Image.new("RGBA", (size, size), RED)
    px = img.load()
    c0, c1 = RED_LIGHT, BLUE_DARK
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2.0 * (size - 1))
            t = t * t * (3 - 2 * t)  # smoothstep
            r = _lerp(c0[0], c1[0], t)
            g = _lerp(c0[1], c1[1], t)
            b = _lerp(c0[2], c1[2], t)
            px[x, y] = (r, g, b, 255)
    # 左上红色柔光
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-size * 0.35, -size * 0.45, size * 0.75, size * 0.65], fill=(255, 150, 136, 52))
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.08))
    img = Image.alpha_composite(img, glow)
    # 右下蓝色柔光
    glow2 = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd2 = ImageDraw.Draw(glow2)
    gd2.ellipse([size * 0.30, size * 0.36, size * 1.40, size * 1.45], fill=(120, 150, 255, 46))
    glow2 = glow2.filter(ImageFilter.GaussianBlur(size * 0.08))
    img = Image.alpha_composite(img, glow2)

    # 同心圆环暗纹（核 / 轨道感）
    ring = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    cx = cy = size / 2
    for k, alpha in ((0.665, 30), (0.745, 20)):
        rr = size * k
        w = max(2, int(size * 0.006))
        rd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 255, 255, alpha), width=w)
    img = Image.alpha_composite(img, ring)
    return img


def _draw_chip(d, cx, cy, tile, chip_ratio=0.60):
    """在 (cx, cy) 画白色圆角底板 + 红蓝芯片棋盘格 + 引脚 + 走线 + 内核圆环。"""
    half = tile / 2
    # 白色圆角底板
    d.rounded_rectangle([cx - half, cy - half, cx + half, cy + half],
                        radius=tile * 0.245, fill=WHITE)

    # 芯片本体（深蓝黑）
    s = tile * chip_ratio
    bx, by = cx - s / 2, cy - s / 2
    d.rounded_rectangle([bx, by, bx + s, by + s], radius=s * 0.075, fill=INK)

    # 芯片引脚：上 / 左为红，下 / 右为蓝
    pin_w = s * 0.062
    pin_l = s * 0.105
    pin_r = pin_w * 0.36
    for f in (-0.33, -0.11, 0.11, 0.33):
        off = f * s
        # 上（红）
        y0 = by - pin_l / 2
        d.rounded_rectangle([cx + off - pin_w / 2, y0, cx + off + pin_w / 2, y0 + pin_l], radius=pin_r, fill=RED)
        # 下（蓝）
        y1 = by + s - pin_l / 2
        d.rounded_rectangle([cx + off - pin_w / 2, y1, cx + off + pin_w / 2, y1 + pin_l], radius=pin_r, fill=BLUE)
        # 左（红）
        x0 = bx - pin_l / 2
        d.rounded_rectangle([x0, cy + off - pin_w / 2, x0 + pin_l, cy + off + pin_w / 2], radius=pin_r, fill=RED)
        # 右（蓝）
        x1 = bx + s - pin_l / 2
        d.rounded_rectangle([x1, cy + off - pin_w / 2, x1 + pin_l, cy + off + pin_w / 2], radius=pin_r, fill=BLUE)

    # 棋盘格：左上红、右下蓝、右上白、左下白
    m = s * 0.085
    q = (s - 3 * m) / 2
    r = q * 0.12
    ax, ay = bx + m, by + m                      # 左上格
    bx2, by2 = bx + 2 * m + q, by + 2 * m + q    # 右下格
    d.rounded_rectangle([ax, ay, ax + q, ay + q], radius=r, fill=RED)
    d.rounded_rectangle([bx2, by2, bx2 + q, by2 + q], radius=r, fill=BLUE)
    # 右上白
    d.rounded_rectangle([bx + 2 * m + q, by + m, bx + 2 * m + 2 * q, by + m + q], radius=r, fill=WHITE)
    # 左下白
    d.rounded_rectangle([bx + m, by + 2 * m + q, bx + m + q, by + 2 * m + 2 * q], radius=r, fill=WHITE)

    # 芯片格内电路细线（左上红格、右下蓝格，各 2 条带焊盘）
    lw = max(2, int(s * 0.026))
    pad = s * 0.038
    lx = ax + q * 0.52
    ly = ay + q * 0.52
    d.line([(ax + q * 0.16, ay + q * 0.16), (lx, ay + q * 0.16), (lx, ly)], fill=TRACE_ON_RED, width=lw, joint="curve")
    d.ellipse([ax + q * 0.16 - pad, ay + q * 0.16 - pad, ax + q * 0.16 + pad, ay + q * 0.16 + pad], fill=TRACE_ON_RED)
    rx = bx2 + q * 0.84
    ry = by2 + q * 0.84
    ex = bx2 + q * 0.48
    d.line([(rx, ry), (ex, ry), (ex, by2 + q * 0.48)], fill=TRACE_ON_BLUE, width=lw, joint="curve")
    d.ellipse([rx - pad, ry - pad, rx + pad, ry + pad], fill=TRACE_ON_BLUE)

    # 内核核心：白色外环 + 深蓝黑内孔 + 白色核点
    R1 = s * 0.158
    R2 = s * 0.104
    R3 = s * 0.050
    d.ellipse([cx - R1, cy - R1, cx + R1, cy + R1], fill=WHITE)
    d.ellipse([cx - R2, cy - R2, cx + R2, cy + R2], fill=INK)
    d.ellipse([cx - R3, cy - R3, cx + R3, cy + R3], fill=WHITE)


def _draw_master(size):
    img = _bg(size)
    d = ImageDraw.Draw(img)
    cx = cy = size / 2
    tile = size * 0.78
    half = tile / 2
    # 白色底板轻投影
    d.rounded_rectangle([cx - half + size * 0.012, cy - half + size * 0.016,
                         cx + half + size * 0.012, cy + half + size * 0.016],
                        radius=tile * 0.245, fill=(20, 20, 40, 60))
    _draw_chip(d, cx, cy, tile, chip_ratio=0.60)
    return img


_cache = {}


def render_master(size=1024):
    """不透明满版图标（供 iOS / Android legacy 用）。"""
    img = _cache.get(S)
    if img is None:
        img = _draw_master(S)
        _cache[S] = img
    if size == S:
        return img.copy()
    return img.resize((size, size), Image.LANCZOS)


def render_foreground(canvas=432):
    """自适应图标前景层：透明底 + 缩小版白色底板/芯片（留在安全区内）。"""
    fsize = 2048
    img = Image.new("RGBA", (fsize, fsize), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    _draw_chip(d, fsize / 2, fsize / 2, fsize * 0.47, chip_ratio=0.66)
    return img.resize((canvas, canvas), Image.LANCZOS)