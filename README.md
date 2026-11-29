# Launch Countdown Posters（S4-BRAND-010）

4 节点（T-7 / T-3 / T-1 / 上线当天）× 2 规格（竖版 1080×1920、方版 1080×1080）= 8 张 PNG；1 个母版组件 + 4 个实例的可编辑源文件；1 页改字操作说明 PDF。

## 交付物

| 路径 | 内容 |
|---|---|
| `evidence/t7-portrait-1080x1920-v1.png` 等 8 个 | 8 张倒计时海报 PNG（精确尺寸、sRGB） |
| the eight -v1-edit PNGs in evidence/ 8 个 | 母版修改后的 8 张前后对比截图（AC2） |
| `master/poster.html` | 母版源文件：CSS 自定义属性驱动，改母版变量→全部实例重渲染同步 |
| `Countdown Posters — Master and 4 Instances.fig` | **交付的 Figma 源文件**（77,702 bytes；ZIP/fig-kiwi 合法格式，内含 canvas.fig + thumbnail + meta.json；内嵌缩略图逐字显示 `FINAL done, errors=0 master=1 instances=4 frames=8`） |
| `fig_build/{code.js,manifest.json,spec.json,ui.html}` | 生成该 .fig 的插件包（v9；manifest 含 id，兼容 Figma 126.x），可用于重建 |
| `evidence/how_to_edit_digits_and_dates.pdf` | 1 页运营改字说明 |
| `tools/render_all.py` | 渲染 8 PNG + 8 同步演示图 |
| `tools/annotate_measure.py` | 生成 8 张标注测量截图（绿色框选数字像素带 + 高度百分比文字 + 左侧刻度尺） |
| the eight -v1-measured PNGs in evidence/ | 8 张标注测量截图（AC3 明文要求） |
| `tools/verify_gates.py` | 18 项交付闸 |
| `verification/` | 真实运行日志 |

## 运营改字（无需设计软件）

`python tools/render_all.py` 前编辑 `master/poster.html` 内 `NODES` 表的 `digit/date/title`；数字高度由 canvas 实测自动锁定在视口 35%，交付 PNG 实测 31.4%-33.0%（30%-40% 区间）。详见 1 页 PDF。

## Figma 人机协作（.fig 已生成并交付）

本机无 Figma MCP 通路，.fig 由 Figma 桌面插件生成（与同族 2128 交付流程一致），已实际运行成功：Pages = Countdown Components / Build Report v9 / Renders；Build Report v9 记录 `FINAL done, errors=0 master=1 instances=4 frames=8`，字体 Noto Sans SC。重建步骤：

1. 打开 Figma 桌面 → `<文件>` 菜单 → Plugins → Development → **New Plugin…**
2. 选择 “Link existing plugin”，定位到本仓库 `fig_build/manifest.json`
3. 在新建/空白 Figma 文件中：Plugins → Development → **S4-BRAND-010 Countdown Builder**
4. 插件自动建立：`Countdown Components` 页（**1 个 Countdown Master 组件 + 4 个实例**）、`Renders` 页（8 个 1080×1920 / 1080×1080 画板）、`Build Report` 页（errors=0）
5. **File → Save as…** 保存为 `Countdown Posters — Master and 4 Instances.fig`，放回本仓库根目录
6. 同步演示：选中 Countdown Master 改背景填充或数字字体 → 4 个实例同步变化（Figma 原生组件继承）；分别截图前后状态存入 `evidence/`

## 验收标准对照

1. 8 PNG，尺寸精确（1080×1920 / 1080×1080）、sRGB、文件名 a node-orientation-size-v1 PNG filename — `verify_gates.py` 的 `file_count / dimensions_exact / filename_convention / srgb_png_chunks`
2. 改母版→4 实例同步（前后截图）— `master/poster.html` 的 CSS 变量继承 + the eight -v1-edit PNGs in evidence/ 8 张（真实修改 `--master-bg` 与 `--brand-accent` 后重渲染），Figma 内通过组件继承原生实现
3. 数字高度占画面 30%-40%（附标注测量截图）— canvas 实测字形高度自动锁视口 35%；PNG 像素实测 31.4%-33.0%（闸 `digit_ratio_8/8` 直接从 PNG 橙色像素带测量，不依赖 geo_reports.json）
4. 主标题 ≤12 字、无真实品牌/人物 — 实测最长 10 字；denylist 扫描 0 命中；二维码为 `example.invalid` 占位

## 视觉规范

主色 #1F2A44 / 强调色 #E4572E / 辅色 #E8DCC8；Noto Sans SC（SIL OFL 可商用开源中文黑体）；12 列栅格、48px gutter、96px 安全边距；无真实照片/品牌/人物；二维码占位。
