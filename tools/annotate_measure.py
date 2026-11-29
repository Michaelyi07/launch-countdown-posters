#!/usr/bin/env python3
"""Generate annotated measurement screenshots: draw the measured digit pixel
band and its height ratio directly on each delivered PNG (real pixel analysis).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "evidence"
FONT = "C:/Windows/Fonts/NotoSansSC-Bold.otf"


def annotate(src: Path, dst: Path) -> None:
    im = Image.open(src).convert("RGB")
    a = np.array(im)
    h, w, _ = a.shape
    # accent orange #E4572E band (the countdown digit)
    orange = ((np.abs(a[:, :, 0].astype(int) - 228) < 30)
              & (np.abs(a[:, :, 1].astype(int) - 87) < 30)
              & (np.abs(a[:, :, 2].astype(int) - 46) < 30))
    rows = np.where(orange.sum(axis=1) > 5)[0]
    y0, y1 = int(rows.min()), int(rows.max())
    ratio = (y1 - y0 + 1) / h

    draw = ImageDraw.Draw(im, "RGBA")
    # measurement band rectangle + horizontal guide lines
    draw.rectangle([0, y0, w - 1, y1], outline=(0, 255, 120, 230), width=4)
    draw.line([(0, y0), (w, y0)], fill=(0, 255, 120, 180), width=2)
    draw.line([(0, y1), (w, y1)], fill=(0, 255, 120, 180), width=2)
    # vertical ruler on the left with tick marks every 10% of frame height
    for pct in range(0, 101, 10):
        y = int(h * pct / 100)
        tick = 28 if pct % 20 == 0 else 14
        draw.line([(0, y), (tick, y)], fill=(255, 255, 255, 220), width=3)
    # annotation label
    try:
        font = ImageFont.truetype(FONT, max(28, h // 45))
    except Exception:
        font = ImageFont.load_default()
    label = f"digit {y1 - y0 + 1}px / {h}px = {ratio * 100:.1f}% (target 30-40%)"
    box = draw.textbbox((0, 0), label, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    ly = min(y0 + 12, h - th - 60)
    draw.rounded_rectangle([24, ly - 8, 40 + tw, ly + th + 12], radius=8,
                           fill=(10, 18, 36, 220), outline=(0, 255, 120, 220), width=2)
    draw.text((32, ly), label, fill=(255, 255, 255, 255), font=font)
    im.save(dst)


def main() -> int:
    count = 0
    for p in sorted(EV.glob("*-v1.png")):
        out = EV / p.name.replace("-v1.png", "-v1-measured.png")
        annotate(p, out)
        count += 1
        print("annotated", out.name)
    print(f"TOTAL {count} annotated screenshots")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
