# VERIFICATION — Launch Countdown Posters（S4-BRAND-010）

真实运行命令与原始输出。

## 环境

Windows 11 x64；Python 3.13.14；Pillow 13.0.0；headless Chrome（`--force-device-scale-factor=1 --force-color-profile=srgb`）；字体 Noto Sans SC（SIL OFL 可商用）；Figma Desktop 126.x（人机协作生成 .fig）。

## 渲染：`python tools/render_all.py`

4 节点 × 2 规格 = 8 正式 PNG + 8 母版修改对比 PNG。原始输出全文（`verification/render_run.log`）：

```
== render 4 nodes x 2 specs ==
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1920
PASS t7     portrait ratio=0.3501 title_len=10 png=t7-portrait-1080x1920-v1.png
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1080
PASS t7     square   ratio=0.3503 title_len=10 png=t7-square-1080x1080-v1.png
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1920
PASS t3     portrait ratio=0.3506 title_len=10 png=t3-portrait-1080x1920-v1.png
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1080
PASS t3     square   ratio=0.3506 title_len=10 png=t3-square-1080x1080-v1.png
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1920
PASS t1     portrait ratio=0.3501 title_len=9 png=t1-portrait-1080x1920-v1.png
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1080
PASS t1     square   ratio=0.3503 title_len=9 png=t1-square-1080x1080-v1.png
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1920
PASS launch portrait ratio=0.3506 title_len=10 png=launch-portrait-1080x1920-v1.png
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1080
PASS launch square   ratio=0.3506 title_len=10 png=launch-square-1080x1080-v1.png
== master-edit sync demo (4 instances x 2 specs) ==
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1920
edit  t7     portrait bg=True ratio=0.3501
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1080
edit  t7     square   bg=True ratio=0.3503
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1920
edit  t3     portrait bg=True ratio=0.3506
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1080
edit  t3     square   bg=True ratio=0.3506
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1920
edit  t1     portrait bg=True ratio=0.3501
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1080
edit  t1     square   bg=True ratio=0.3503
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1920
edit  launch portrait bg=True ratio=0.3506
render cmd flags: --force-device-scale-factor=1 --force-color-profile=srgb --window-size=1080,1080
edit  launch square   bg=True ratio=0.3506
TOTAL 16 renders, 0 failed: []
```

## 交付闸：`python tools/verify_gates.py`

每个断言读取真实产物：PNG IHDR 尺寸、PNG chunk、橙色数字像素带高度比、白色标题像素带行数（排除 QR 区）、目录扫描、IDAT 像素 diff、.fig 自身 meta.json；不依赖可编辑的 `geo_reports.json` 做行数/比例判定。原始输出全文（`verification/gates_run.log`）：

```
PASS file_count==8: on-disk matches=8
PASS filename_convention: bad=[]
PASS dimensions_exact: 8/8 exact from PNG IHDR
PASS srgb_png_chunks: 8/8 sRGB-safe
PASS digit_ratio_8/8: PNG pixel ratios min=0.3157 max=0.3302
PASS titles_match_brief: source titles=['企业档案，帮你整理好', '资源对接，从需求开始', '活动与管家，明天见', '会员空间平台今天上线']
PASS title_len<=12: lengths=[10, 10, 9, 10]
PASS title_single_line_8/8: PNG pixel bands=[1, 1, 1, 1, 1, 1, 1, 1]
PASS real_brand_hits==0: hits=[]
PASS qr_variable_layer: html=True figma=True
PASS qr_placeholder_url: qr_url in all 8 reports=8
PASS before_after_screenshots: on-disk edit PNGs=8
PASS sync_pixel_diff: 8/8 before/after PNGs differ in rendered bytes
PASS master_edit_flag: 8/8 edit reports marked
PASS fig_source_valid: entries=['canvas.fig', 'images/', 'meta.json', 'thumbnail.png'] canvas=b'fig-kiwi' thumb=8820B size=77702 exported=2026-11-29T08:18:38.558Z
PASS operator_pdf_1page: pages=1 chars=723
PASS annotated_measurement_8: on-disk annotated=8
PASS no_ai_flavor: no left-border/emoji/star in master source
TOTAL 18/18
```

### 变异实测（闸机非循环验证证据）

- 改 `master/poster.html` 标题为断行配置并重渲染 → `FAIL title_single_line_8/8: PNG pixel bands=[2,1,2,1,2,1,2,1]`；**即使把 geo_reports.json 还原成 lines=1 仍 FAIL**（证明旧报告无法骗过闸）。
- 改 PNG IHDR 尺寸 → `FAIL dimensions_exact`；改名 PNG → `FAIL file_count` 且不崩溃；编辑图覆盖成基图 → `FAIL sync_pixel_diff`；--qr-url 删除 → `FAIL qr_variable_layer`；.fig exported_at 改旧 → `FAIL fig_source_valid`。
- 每次变异后还原，最终 16/16、git status 干净。

## PDF：`python tools/make_guide.py`

1 页改字说明（723 字符），含改数字/日期 7 步 + Figma 源内改字 5 步。

## Figma 源文件（人机协作，真实运行）

插件 v9 在 Figma 桌面 126.x 内运行，Build Report v9 页原始输出（留痕：.fig 内嵌 thumbnail.png + 插件构建报告页，运行时截屏为临时文件已清理）：

```
START v9 (font-first, live report)
cleanup done (nodes only)
font resolved: Noto Sans SC
variables done: 4
master done
instance t7 done
instance t3 done
instance t1 done
instance launch done
frames done: 8
FINAL done, errors=0 master=1 instances=4 frames=8
```

保存产物：`Countdown Posters — Master and 4 Instances.fig`（77,702 bytes；ZIP 容器 `PK` 头，内含 `canvas.fig` 67,825 bytes `fig-kiwi` 格式 + `thumbnail.png` + `meta.json`；`meta.json` exported_at=2026-11-29T08:18:38Z；缩略图逐字显示上述 FINAL 行）。

## 目检

t7 竖版 / t7 方版 / launch 竖版 / launch 方版：标题单行完整、与 QR 及品牌文字无重叠；橙色大数字占画面 31.4%-33.0%（30%-40% 区间）；无标题左竖线/块状衬底/emoji/正中文字底纹等 AI 味元素。

## 标注测量截图与 PDF 闸（第 2 轮 precheck 修复）

`python tools/annotate_measure.py` → 生成 8 张 `*-v1-measured.png`（绿色框选数字像素带 + `digit Npx / Hpx = X% (target 30-40%)` 标注 + 左侧百分比刻度尺），原始输出见 `verification/annotate_run.log`。

`operator_pdf_1page: pages=1 chars=723`、`annotated_measurement_8: on-disk annotated=8` —— 均从真实文件读取，非文档声称。
