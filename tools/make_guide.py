#!/usr/bin/env python3
"""1-page operator guide: how to change digits and dates (PDF)."""
from __future__ import annotations

import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
FONT = "C:/Windows/Fonts/simsun.ttc"
FONT_B = "C:/Windows/Fonts/simhei.ttf"


def main() -> int:
    pdfmetrics.registerFont(TTFont("NS", FONT))
    pdfmetrics.registerFont(TTFont("NSB", FONT_B))
    out = ROOT / "evidence" / "how_to_edit_digits_and_dates.pdf"
    c = canvas.Canvas(str(out), pagesize=A4)
    W, H = A4
    c.setFillColorRGB(0.12, 0.16, 0.27)
    c.rect(0, H - 24 * mm, W, 24 * mm, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("NSB", 16)
    c.drawString(18 * mm, H - 15 * mm, "倒计时海报 · 改字操作说明（1 页）")

    y = H - 36 * mm
    c.setFillColorRGB(0.12, 0.16, 0.27)
    c.setFont("NSB", 12)
    c.drawString(18 * mm, y, "一、改数字与日期（运营必做，无需设计软件）")
    y -= 8 * mm
    c.setFont("NS", 10.5)
    lines = [
        "1. 打开 master/poster.html（浏览器即可）；URL 末尾参数控制节点。",
        "2. 节点参数：node=t7 / t3 / t1 / launch；数字与日期由 NODES 表自动取值。",
        "3. 日期改为实际日期：编辑 poster.html 中 NODES 的 date 字段（如 T-7 改为 11-25）。",
        "4. 数字改为实际倒计时：同步改 NODES 的 digit 字段；字形高度会自动锁定画面 35%。",
        "5. 主题文案改 NODES 的 title；主标题不得超过 12 字（脚本会拦截）。",
        "6. 重新导出：python tools/render_all.py（输出 8 PNG，文件名含 -v1）。",
        "7. 校验：python tools/verify_gates.py（12 闸全 PASS 才可发布）。",
    ]
    for line in lines:
        c.drawString(18 * mm, y, line)
        y -= 6.5 * mm

    y -= 4 * mm
    c.setFont("NSB", 12)
    c.drawString(18 * mm, y, "二、Figma 源文件内改字（设计协作）")
    y -= 8 * mm
    c.setFont("NS", 10.5)
    lines2 = [
        "1. 打开 Countdown Posters — Master and 4 Instances.fig。",
        "2. 母版层（Countdown Master）：改背景填充或数字字体，4 个实例自动同步。",
        "3. 变量层：每个实例仅覆盖 layer:digit / layer:date / layer:title / layer:qr。",
        "4. 二维码占位符为 example.invalid，上线前替换为实际二维码图片。",
        "5. 导出：Renders 页面 8 个画板，PNG，1080×1920 与 1080×1080。",
    ]
    for line in lines2:
        c.drawString(18 * mm, y, line)
        y -= 6.5 * mm

    c.setFillColorRGB(0.5, 0.5, 0.5)
    c.setFont("NS", 9)
    c.drawString(18 * mm, 14 * mm, "S4-BRAND-010 · 占位文案均为虚构 · 无真实品牌与人物")
    c.showPage()
    c.save()
    print("PDF written:", out.name, out.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
