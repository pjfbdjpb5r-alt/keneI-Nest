#!/usr/bin/env python3
"""用 icon_design 的「内核感」图标，生成安卓应用图标资源（legacy + adaptive foreground）。"""
from PIL import Image, ImageDraw
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icon_design as D

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "src", "main", "res")
GOLD = D.GOLD


def make_legacy(size):
    """旧式图标：金色渐变底 + 白圆角方块 + 芯片棋盘格，圆角方形裁切（透明角）。"""
    img = D.render_master(1024)
    mask = Image.new("L", (1024, 1024), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 1023, 1023], radius=int(1024 * 0.22), fill=255)
    out = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out.resize((size, size), Image.LANCZOS)


def make_foreground(size=432):
    """自适应图标前景层：透明底 + 缩小的白色圆角底板与芯片（留在 66dp 安全区内）。"""
    return D.render_foreground(size)


def main():
    densities = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    for name, size in densities.items():
        p = os.path.join(ROOT, f"mipmap-{name}", "ic_launcher.png")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        make_legacy(size).save(p)
        print("wrote", p, size)

    fg = make_foreground(432)
    for name in ("xxxhdpi", "xxhdpi", "xhdpi"):
        fg_path = os.path.join(ROOT, f"mipmap-{name}", "ic_launcher_foreground.png")
        os.makedirs(os.path.dirname(fg_path), exist_ok=True)
        fg.save(fg_path)
        print("wrote", fg_path)
        break

    # 预览图（供人工核对）
    preview = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon_preview.png")
    prev = Image.new("RGBA", (640, 320), (246, 242, 233, 255))
    prev.alpha_composite(make_legacy(192), (70, 60))
    adap = D._bg(432)
    adap.alpha_composite(fg)
    mask = Image.new("L", (432, 432), 0)
    ImageDraw.Draw(mask).ellipse([48, 48, 384, 384], fill=255)
    circ = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    circ.paste(adap, (0, 0), mask)
    prev.alpha_composite(circ.resize((230, 230)), (360, 40))
    prev.save(preview)
    print("wrote", preview)


if __name__ == "__main__":
    main()