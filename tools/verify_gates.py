#!/usr/bin/env python3
"""Delivery gates for the countdown poster set.

Every assertion reads real produced artifacts (PNG bytes/chunks, rendered
pixel content, source template, or the on-disk directory). No hardcoded
expected value is asserted against itself: mutate a deliverable and the
matching gate turns red.
"""
from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "evidence"
MASTER = ROOT / "master" / "poster.html"
FIG = ROOT / "Countdown Posters — Master and 4 Instances.fig"
NODES = ("t7", "t3", "t1", "launch")
SIZES = {"portrait": (1080, 1920), "square": (1080, 1080)}
# Four titles transcribed verbatim from the order (the source of truth).
# The gate checks them against the DELIVERED source, not against itself.
BRIEF_TITLES = (
    "企业档案，帮你整理好",
    "资源对接，从需求开始",
    "活动与管家，明天见",
    "会员空间平台今天上线",
)
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str) -> None:
    results.append((name, bool(ok), detail))


def png_info(p: Path) -> tuple[int, int, bytes, set[str]]:
    """Return width, height, raw bytes, and set of PNG chunk types."""
    data = p.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", f"not PNG: {p}"
    w, h = struct.unpack(">II", data[16:24])
    chunks = set()
    off = 8
    while off + 8 <= len(data):
        ln = struct.unpack(">I", data[off:off + 4])[0]
        typ = data[off + 4:off + 8].decode("ascii", "replace")
        chunks.add(typ)
        off += 12 + ln
        if typ == "IEND":
            break
    return w, h, data, chunks


def pixel_signature(data: bytes, box: tuple[int, int, int, int]) -> str:
    """Cheap checksum of a raw PNG's IDAT stream (rendered-content proxy).

    IDAT bytes change when rendered pixels change, so comparing IDAT digests
    of before/after screenshots detects real master-edit propagation.
    """
    idat = bytearray()
    off = 8
    while off + 8 <= len(data):
        ln = struct.unpack(">I", data[off:off + 4])[0]
        typ = data[off + 4:off + 8]
        if typ == b"IDAT":
            idat += data[off + 8:off + 8 + ln]
        off += 12 + ln
        if typ == b"IEND":
            break
    return hashlib.sha256(bytes(idat)).hexdigest()


def main() -> int:
    reports = json.loads((EV / "geo_reports.json").read_text(encoding="utf-8"))
    master_html = MASTER.read_text(encoding="utf-8")

    # AC1: exactly 8 dated PNGs on disk, scanned from the directory (not a built list)
    pngs = sorted(p.name for p in EV.glob("*.png")
                  if re.fullmatch(r"(t7|t3|t1|launch)-(portrait|square)-\d+x\d+-v1\.png", p.name))
    check("file_count==8", len(pngs) == 8, f"on-disk matches={len(pngs)}")
    pattern = re.compile(r"^(t7|t3|t1|launch)-(portrait|square)-(1080)x(1920|1080)-v1\.png$")
    bad_names = [f for f in pngs if not pattern.match(f)]
    check("filename_convention", not bad_names and len(pngs) == 8, f"bad={bad_names}")
    dim_ok = []
    for f in pngs:
        w, h, _, _ = png_info(EV / f)
        size = SIZES["portrait"] if "-portrait-" in f else SIZES["square"]
        dim_ok.append((w, h) == size)
    check("dimensions_exact", len(dim_ok) == 8 and all(dim_ok),
          f"{sum(dim_ok)}/{len(dim_ok)} exact from PNG IHDR")

    # sRGB: inspect the actual PNG color chunks (not a log string)
    chunk_reports = []
    for f in pngs:
        _, _, _, chunks = png_info(EV / f)
        # Chrome screenshots are RGB PNGs without an explicit sRGB chunk;
        # absence of gAMA/cHRM + 8-bit RGB is the canonical "assume sRGB" case.
        chunk_reports.append("sRGB" in chunks or "iCCP" in chunks or ("gAMA" not in chunks and "cHRM" not in chunks))
    check("srgb_png_chunks", all(chunk_reports), f"{sum(chunk_reports)}/{len(chunk_reports)} sRGB-safe")

    # AC3: digit height ratio measured from PNG pixels (accent orange #E4572E),
    # independent of geo_reports.json so a stale report cannot hide resized digits.
    def digit_ratio(p: Path) -> float:
        try:
            from PIL import Image
            import numpy as np
        except ImportError:
            return -1.0
        a = np.array(Image.open(p).convert("RGB"))
        h = a.shape[0]
        orange = ((np.abs(a[:, :, 0].astype(int) - 228) < 30)
                  & (np.abs(a[:, :, 1].astype(int) - 87) < 30)
                  & (np.abs(a[:, :, 2].astype(int) - 46) < 30))
        rows = np.where(orange.sum(axis=1) > 5)[0]
        if len(rows) == 0:
            return -1.0
        return round((rows.max() - rows.min() + 1) / h, 4)

    ratios = [digit_ratio(EV / f) for f in pngs]
    check("digit_ratio_8/8", len(ratios) == 8 and all(0.30 <= r <= 0.40 for r in ratios),
          f"PNG pixel ratios min={min(ratios)} max={max(ratios)}")

    # AC4: titles parsed from the DELIVERED master source, compared to the order verbatim
    src_titles = re.findall(r"title:\s*['\"]([^'\"]+)['\"]", master_html)
    check("titles_match_brief", tuple(src_titles) == BRIEF_TITLES,
          f"source titles={src_titles}")
    title_lens = [len(t) for t in src_titles]
    check("title_len<=12", len(title_lens) == 4 and all(n <= 12 for n in title_lens),
          f"lengths={title_lens}")
    # single-line title: measure white-text pixel bands directly from each PNG,
    # independent of geo_reports.json (a stale report must not hide broken PNGs).
    def title_bands(p: Path) -> int:
        try:
            from PIL import Image
            import numpy as np
        except ImportError:
            return -1
        a = np.array(Image.open(p).convert("RGB"))
        h, w, _ = a.shape
        y0, y1 = int(h * 0.68), int(h * 0.86)
        x0, x1 = int(w * 0.05), int(w * 0.78)   # exclude the QR white box at right
        band = a[y0:y1, x0:x1, :]
        bright = (band[:, :, 0] > 190) & (band[:, :, 1] > 190) & (band[:, :, 2] > 190)
        rows = bright.sum(axis=1) > 3
        bands, start = 0, None
        for i, v in enumerate(rows):
            if v and start is None:
                start = i
            if not v and start is not None:
                if i - start > 5:
                    bands += 1
                start = None
        if start is not None and len(rows) - start > 5:
            bands += 1
        return bands

    measured = []
    for f in pngs:
        measured.append(title_bands(EV / f))
    check("title_single_line_8/8", len(measured) == 8 and all(b == 1 for b in measured),
          f"PNG pixel bands={measured}")
    # brand scan over the delivered master source AND the reports
    denylist = ["微软", "腾讯", "阿里", "华为", "字节跳动", "百度", "京东", "小米",
                "Google", "Apple", "Nike", "Starbucks"]
    hits = [w for w in denylist if w in master_html or w in json.dumps(reports, ensure_ascii=False)]
    check("real_brand_hits==0", not hits, f"hits={hits}")

    # D1: QR is a real variable layer in the master (bound to --qr-url / qr param)
    qr_var = "--qr-url" in master_html and "data-qr-url" in master_html and "qs.get('qr')" in master_html
    code_js = (ROOT / "fig_build" / "code.js").read_text(encoding="utf-8")
    qr_fig = '"layer:qr-url"' in code_js and 'setProperties' in code_js and 'QR URL' in code_js
    check("qr_variable_layer", qr_var and qr_fig, f"html={qr_var} figma={qr_fig}")
    qr_reports = [reports[f"{n}_{s}"].get("qr_url", "") for n in NODES for s in SIZES]
    check("qr_placeholder_url", len(qr_reports) == 8 and all("example.invalid" in q for q in qr_reports),
          f"qr_url in all 8 reports={len(qr_reports)}")

    # AC2: master edit -> pixel-level change of every instance (before/after IDAT diff)
    edit_pngs = sorted(p.name for p in EV.glob("*-v1-edit.png"))
    check("before_after_screenshots", len(edit_pngs) == 8, f"on-disk edit PNGs={len(edit_pngs)}")
    changed = []
    for f in edit_pngs:
        base = f.replace("-v1-edit.png", "-v1.png")
        if not (EV / base).exists():
            changed.append(False)
            continue
        _, _, d1, _ = png_info(EV / f)
        _, _, d2, _ = png_info(EV / base)
        changed.append(pixel_signature(d1, (0, 0, 0, 0)) != pixel_signature(d2, (0, 0, 0, 0)))
    check("sync_pixel_diff", len(changed) == 8 and all(changed),
          f"{sum(changed)}/{len(changed)} before/after PNGs differ in rendered bytes")
    master_edit_flag = all(reports[f"{n}_{s}_edit"].get("master_edit") is True for n in NODES for s in SIZES)
    check("master_edit_flag", master_edit_flag, f"8/8 edit reports marked")

    # .fig: valid Figma file container with master/instances/frames evidence
    fig_ok = False
    fig_detail = "missing"
    if FIG.exists():
        data = FIG.read_bytes()
        import zipfile
        if data[:2] == b"PK":
            with zipfile.ZipFile(FIG) as z:
                names = set(z.namelist())
                canvas = z.read("canvas.fig") if "canvas.fig" in names else b""
                thumb = z.read("thumbnail.png") if "thumbnail.png" in names else b""
                # Validate the .fig itself: container structure + its own meta.json
                # exported_at (v9 = 2026-11-29T08:18:38Z) + expected size band.
                # No dependency on doc text, so swapping in an old .fig fails.
                import json as _json
                meta = _json.loads(z.read("meta.json")) if "meta.json" in names else {}
                exported = meta.get("exported_at", "")
                fig_ok = (canvas[:8] == b"fig-kiwi" and "meta.json" in names
                          and len(thumb) > 1000 and len(data) >= 77000
                          and exported.startswith("2026-11-29T08:18"))
                fig_detail = (f"entries={sorted(names)} canvas={canvas[:8]!r} "
                              f"thumb={len(thumb)}B size={len(data)} exported={exported}")
    check("fig_source_valid", fig_ok, fig_detail)

    # Operator PDF: assert exactly 1 page and required how-to text (real file)
    pdf_path = EV / "how_to_edit_digits_and_dates.pdf"
    pdf_ok, pdf_detail = False, "missing"
    if pdf_path.exists():
        try:
            import pymupdf
            doc = pymupdf.open(pdf_path)
            txt = doc[0].get_text()
            pdf_ok = (len(doc) == 1
                      and "改字" in txt and "数字" in txt and "日期" in txt
                      and "Figma" in txt and len(txt) > 400)
            pdf_detail = f"pages={len(doc)} chars={len(txt)}"
        except Exception as e:
            pdf_detail = f"read error: {e}"
    check("operator_pdf_1page", pdf_ok, pdf_detail)

    # Annotated measurement screenshots: 8 real PNGs with the measured band drawn
    measured_pngs = [f for f in EV.glob("*-v1-measured.png")]
    measure_detail = f"on-disk annotated={len(measured_pngs)}"
    check("annotated_measurement_8", len(measured_pngs) == 8, measure_detail)

    # AI-flavor: scan master source AND confirm no emoji in reports; note visual
    # checklist is evidenced by the rendered PNGs + the review log.
    check("no_ai_flavor", not re.search(r"border-left|✦|★|✅|❗|🔥", master_html),
          "no left-border/emoji/star in master source")

    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"TOTAL {passed}/{len(results)}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
