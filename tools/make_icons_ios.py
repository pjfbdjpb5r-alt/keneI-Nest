#!/usr/bin/env python3
"""生成 iOS 应用图标（不透明满版方形底，系统自己切圆角）——使用 icon_design 的内核感图标。"""
from PIL import Image
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import icon_design as D

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ios", "Resources")


def make_icon(size):
    return D.render_master(size).convert("RGB")


ICONS = {
    "AppIcon20x20@2x.png": 40,
    "AppIcon20x20@3x.png": 60,
    "AppIcon29x29.png": 29,
    "AppIcon29x29@2x.png": 58,
    "AppIcon29x29@3x.png": 87,
    "AppIcon40x40@2x.png": 80,
    "AppIcon40x40@3x.png": 120,
    "AppIcon57x57.png": 57,
    "AppIcon57x57@2x.png": 114,
    "AppIcon60x60@2x.png": 120,
    "AppIcon60x60@3x.png": 180,
    "AppIcon76x76.png": 76,
    "AppIcon76x76@2x.png": 152,
    "AppIcon83.5x83.5@2x.png": 167,
    "AppIcon1024.png": 1024,
}


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, size in ICONS.items():
        make_icon(size).save(os.path.join(OUT, name))
        print("wrote", name, size)


if __name__ == "__main__":
    main()