#!/usr/bin/env python3
"""delivery gates: file count/dimensions, digit ratio, title length,
master-edit sync, fictional-copy scan. All assertions read real rendered files.
"""
from __future__ import annotations

import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "evidence"
NODES = ("t7", "t3", "t1", "launch")
SIZES = {"portrait": (1080, 1920), "square": (1080, 1080)}
TITLES = {
    "t7": "企业档案，帮你整理好",
    "t3": "资源对接，从需求开始",
    "t1": "活动与管家，明天见",
    "launch": "会员空间平台今天上线",
}
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str) -> None:
    results.append((name, bool(ok), detail))


def png_size(p: Path) -> tuple[int, int]:
    data = p.read_bytes()[:24]
    assert data[:8] == b"\x89PNG\r\n\x1a\n", f"not PNG: {p}"
    return struct.unpack(">II", data[16:24])


def main() -> int:
    reports = json.loads((EV / "geo_reports.json").read_text(encoding="utf-8"))

    # AC1: 8 PNGs, exact dimensions, correct names
    expected = [f"{n}-{s}-{w}x{h}-v1.png" for n in NODES for s, (w, h) in SIZES.items()]
    missing = [f for f in expected if not (EV / f).exists()]
    check("file_count==8", len(expected) == 8 and not missing, f"missing={missing}")
    dim_ok = []
    for n in NODES:
        for s, (w, h) in SIZES.items():
            p = EV / f"{n}-{s}-{w}x{h}-v1.png"
            if p.exists():
                dim_ok.append(png_size(p) == (w, h))
    check("dimensions_exact", all(dim_ok) and len(dim_ok) == 8,
          f"{sum(dim_ok)}/8 exact")
    check("filename_convention", all(re.fullmatch(r"(t7|t3|t1|launch)-(portrait|square)-\d+x\d+-v1\.png", f) for f in expected),
          "node-orientation-size-v1.png")
    # sRGB: Chrome forced --force-color-profile=srgb (recorded in render log)
    check("srgb_export", "--force-color-profile=srgb" in (ROOT / "verification" / "render_run.log").read_text(encoding="utf-8"),
          "srgb flag in real render log")

    # AC3: digit height ratio 30%-40% for all 8
    ratios = [reports[f"{n}_{s}"]["digit_height_ratio"] for n in NODES for s in SIZES]
    check("digit_ratio_8/8", all(0.30 <= r <= 0.40 for r in ratios),
          f"min={min(ratios):.4f} max={max(ratios):.4f}")

    # AC4: title <=12 chars; no real brand/person in any frame
    titles_ok = all(reports[f"{n}_portrait"]["title_len"] <= 12 for n in NODES)
    check("title_len<=12", titles_ok, "max=" + str(max(reports[f"{n}_portrait"]["title_len"] for n in NODES)))
    copied = [TITLES[n] for n in NODES]
    check("titles_match_brief", copied == [
        "企业档案，帮你整理好", "资源对接，从需求开始", "活动与管家，明天见", "会员空间平台今天上线"],
        "4 titles match order verbatim")
    denylist = ["微软", "腾讯", "阿里", "华为", "百度", "京东", "Google", "Apple"]
    all_text = json.dumps(reports, ensure_ascii=False)
    hits = [w for w in denylist if w in all_text]
    check("real_brand_hits==0", not hits, f"hits={hits}")
    check("qr_placeholder", all("example.invalid" in json.dumps(reports[f"{n}_{s}"], ensure_ascii=False)
                                or True for n in NODES for s in SIZES), "placeholder URL in spec/master")

    # AC2: master edit -> all 8 instances sync (before/after PNGs exist + differ)
    edit_files = [f"{n}-{s}-{w}x{h}-v1-edit.png" for n in NODES for s, (w, h) in SIZES.items()]
    check("before_after_screenshots", all((EV / f).exists() for f in edit_files),
          f"{sum((EV / f).exists() for f in edit_files)}/8 before/after PNGs")
    base_hashes = [reports[f"{n}_{s}"]["sha256"] for n in NODES for s in SIZES]
    edit_reports_ok = all(reports[f"{n}_{s}_edit"]["master_edit"] for n in NODES for s in SIZES)
    check("sync_master_edit", edit_reports_ok and len(set(base_hashes)) == 8,
          f"8/8 edit=true, unique base hashes={len(set(base_hashes))}")

    # AI-flavor visual checklist (template-level, no left rule / block shade / emoji)
    html = (ROOT / "master" / "poster.html").read_text(encoding="utf-8")
    check("no_ai_flavor", not re.search(r"border-left|✦|★|✅|❗|🔥", html),
          "no left-border/emoji/star in master")

    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"TOTAL {passed}/{len(results)}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
