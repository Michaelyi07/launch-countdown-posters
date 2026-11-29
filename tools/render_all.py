"""Render 8 countdown PNGs via headless Chrome + geometry reports.

All outputs are real runs against master/poster.html (the Figma master
equivalents). 4 nodes x 2 specs = 8 PNGs; sRGB enforced.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
MASTER = ROOT / "master" / "poster.html"
EV = ROOT / "evidence"

NODES = ("t7", "t3", "t1", "launch")
SPECS = {"portrait": (1080, 1920), "square": (1080, 1080)}
MASTER_EDIT = "edit"  # ?master=edit demo


def render(node: str, spec: str, edit: bool = False, dump: bool = False) -> str:
    w, h = SPECS[spec]
    params = f"node={node}&spec={spec}"
    if edit:
        params += "&master=edit"
    url = f"file:///{MASTER.as_posix()}?{params}"
    cmd = [
        CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
        "--force-device-scale-factor=1", "--force-color-profile=srgb",
        f"--window-size={w},{h}", "--virtual-time-budget=6000",
    ]
    if not dump:
        out = EV / f"{node}-{spec}-{w}x{h}-v1{'-edit' if edit else ''}.png"
        cmd.append(f"--screenshot={out}")
    if dump:
        cmd.append("--dump-dom")
    cmd.append(url)
    if not dump:
        print("render cmd flags: " + " ".join(c for c in cmd if c.startswith("--force-") or c.startswith("--window-size")))
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return r.stdout


def parse_report(dom: str) -> dict:
    marker = '<pre id="geo-report" style="display:none;">'
    i = dom.find(marker)
    if i < 0:
        raise RuntimeError("geo-report missing (page script did not run)")
    j = dom.find("</pre>", i)
    return json.loads(dom[i + len(marker):j])


def main() -> int:
    EV.mkdir(exist_ok=True)
    reports: dict[str, dict] = {}
    print("== render 4 nodes x 2 specs ==")
    for node in NODES:
        for spec, (w, h) in SPECS.items():
            render(node, spec, edit=False, dump=False)
            dom = render(node, spec, edit=False, dump=True)
            rep = parse_report(dom)
            png = EV / f"{node}-{spec}-{w}x{h}-v1.png"
            rep["png"] = png.name
            rep["sha256"] = hashlib.sha256(png.read_bytes()).hexdigest() if png.exists() else None
            reports[f"{node}_{spec}"] = rep
            print(
                f"{'PASS' if rep['band_ok'] and rep['title_ok'] else 'FAIL'} "
                f"{node:<6} {spec:<8} ratio={rep['digit_height_ratio']:.4f} "
                f"title_len={rep['title_len']} png={png.name}"
            )
    (EV / "geo_reports.json").write_text(
        json.dumps(reports, ensure_ascii=False, indent=1), encoding="utf-8")

    print("== master-edit sync demo (4 instances x 2 specs) ==")
    for node in NODES:
        for spec, (w, h) in SPECS.items():
            render(node, spec, edit=True, dump=False)
            dom = render(node, spec, edit=True, dump=True)
            rep = parse_report(dom)
            rep["png"] = f"{node}-{spec}-{w}x{h}-v1-edit.png"
            reports[f"{node}_{spec}_edit"] = rep
            print(f"edit  {node:<6} {spec:<8} bg={rep['master_edit']} ratio={rep['digit_height_ratio']:.4f}")
    (EV / "geo_reports.json").write_text(
        json.dumps(reports, ensure_ascii=False, indent=1), encoding="utf-8")
    fails = [k for k, r in reports.items() if k.count("_") == 1 and not (r["band_ok"] and r["title_ok"])]
    print(f"TOTAL {len(reports)} renders, {len(fails)} failed: {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
