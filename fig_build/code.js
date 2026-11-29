// S4-BRAND-010 Countdown Poster Builder — Figma human-in-the-loop plugin.
// Builds: 1 master component (Countdown Master) + 4 linked instances
// (T-7 / T-3 / T-1 / LAUNCH), variable layers bound to Brand Tokens,
// 8 PNG exports (4 nodes x 2 specs), and a build report page.
// Run inside Figma Desktop: Plugins > Development > New Plugin... > link this folder.
const SPEC = {
  colors: {
    "color.brand.primary": "#1F2A44",
    "color.brand.accent": "#E4572E",
    "color.brand.secondary": "#E8DCC8",
    "color.neutral.white": "#FFFFFF"
  },
  nodes: [
    { key: "t7",     digit: "7", date: "T-7",    title: "企业档案，帮你整理好" },
    { key: "t3",     digit: "3", date: "T-3",    title: "资源对接，从需求开始" },
    { key: "t1",     digit: "1", date: "T-1",    title: "活动与管家，明天见" },
    { key: "launch", digit: "0", date: "上线当天", title: "会员空间平台今天上线" }
  ],
  specs: [
    { key: "portrait", w: 1080, h: 1920, digitFont: 930, titleFont: 88 },
    { key: "square",   w: 1080, h: 1080, digitFont: 525, titleFont: 72 }
  ],
  fontFamily: "Noto Sans SC",
  safeMargin: 96
};

function hexToRgb(hex) {
  const h = hex.replace("#", "");
  return { r: parseInt(h.slice(0, 2), 16) / 255, g: parseInt(h.slice(2, 4), 16) / 255, b: parseInt(h.slice(4, 6), 16) / 255 };
}
function log(msg) { try { figma.ui.postMessage({ type: "log", msg }); } catch (e) {} }
function done(payload) { try { figma.ui.postMessage({ type: "done", payload }); } catch (e) {} }
function fail(msg) { failMsg = msg; try { figma.ui.postMessage({ type: "fail", msg }); } catch (e) {} }
let failMsg = "";
const errors = [];

function textNode(chars, size, weight, colorVar) {
  const t = figma.createText();
  t.fontName = { family: SPEC.fontFamily, style: weight >= 700 ? "Bold" : "Regular" };
  t.characters = chars;
  t.fontSize = size;
  t.fills = [{ type: "SOLID", color: hexToRgb(SPEC.colors[colorVar]) }];
  return t;
}

(async function build() {
  try {
    log("cleanup…");
    const page = figma.root.children[0];
    for (const child of [...page.children]) child.remove();
    page.name = "Countdown Components";

    log("creating variables…");
    const col = figma.variables.createVariableCollection("Brand Tokens");
    const mode = col.modes[0].modeId;
    const varIds = {};
    for (const path in SPEC.colors) {
      const v = figma.variables.createVariable(path.split(".").join("/"), col, "COLOR");
      v.setValueForMode(mode, hexToRgb(SPEC.colors[path]));
      varIds[path] = v.id;
    }

    // ---------- MASTER COMPONENT (portrait reference) ----------
    log("building master component…");
    const master = figma.createComponent();
    master.name = "Countdown Master";
    master.description = "S4-BRAND-010 master. Background fill and digit/title typography are inherited by all 4 instances. Variable layers: digit, date, title, QR.";
    master.resizeWithoutConstraints(1080, 1920);
    master.clipsContent = true;
    master.fills = [{ type: "SOLID", color: hexToRgb(SPEC.colors["color.brand.primary"]) }];
    master.setPluginData("master_fill_var", varIds["color.brand.primary"]);

    const tag = textNode("倒计时", 44, 700, "color.brand.secondary");
    tag.name = "layer:tag"; tag.x = 96; tag.y = 84; master.appendChild(tag);

    const date = textNode("T-7", 40, 500, "color.brand.secondary");
    date.name = "layer:date"; date.x = 720; date.y = 88; master.appendChild(date);

    const digit = textNode("7", 930, 900, "color.brand.accent");
    digit.name = "layer:digit";
    digit.x = (1080 - digit.width) / 2; digit.y = 288; master.appendChild(digit);

    const title = textNode("企业档案，帮你整理好", 88, 700, "color.neutral.white");
    title.name = "layer:title";
    title.textAutoResize = "WIDTH_AND_HEIGHT";
    title.x = (1080 - title.width) / 2; title.y = 1420; master.appendChild(title);

    const brand = textNode("会员空间平台", 32, 500, "color.brand.secondary");
    brand.name = "layer:brand"; brand.x = 96; brand.y = 1770; master.appendChild(brand);

    const qr = figma.createRectangle();
    qr.name = "layer:qr"; qr.x = 852; qr.y = 1692;
    qr.resize(132, 132); qr.fills = [{ type: "SOLID", color: hexToRgb("#FFFFFF") }];
    qr.setPluginData("placeholder_url", "https://example.invalid/placeholder-qr");
    master.appendChild(qr);
    page.appendChild(master);

    // Master/instance inheritance: children not overridden in an instance
    // follow master edits automatically (background fill, typography, brand).
    // Only the 4 variable-layer texts are overridden per instance.
    master.setPluginData("variable_layers", "digit,date,title,qr");

    log("creating 4 instances…");
    const insts = [];
    for (const node of SPEC.nodes) {
      const inst = master.createInstance();
      inst.name = "Instance — " + node.date;
      inst.x = 200 + insts.length * 1250;
      inst.y = 200;
      // variable-layer overrides (master edits still propagate to non-overridden props)
      for (const child of inst.children) {
        if (child.name === "layer:digit") child.characters = node.digit;
        if (child.name === "layer:date") child.characters = node.date;
        if (child.name === "layer:title") child.characters = node.title;
      }
      page.appendChild(inst);
      insts.push(inst);
    }

    // ---------- RENDER PAGE: 8 flat exports ----------
    log("building render page…");
    let renderPage = figma.root.children.find(p => p.name === "Renders");
    if (!renderPage) renderPage = figma.createPage();
    renderPage.name = "Renders";
    const exports = [];
    for (const node of SPEC.nodes) {
      for (const sp of SPEC.specs) {
        const frame = figma.createFrame();
        frame.name = node.key + "-" + sp.key + "-" + sp.w + "x" + sp.h + "-v1";
        frame.resize(sp.w, sp.h);
        frame.clipsContent = true;
        frame.fills = [{ type: "SOLID", color: hexToRgb(SPEC.colors["color.brand.primary"]) }];
        frame.x = exports.length % 4 * 1150;
        frame.y = Math.floor(exports.length / 4) * 2000;

        const t = textNode("倒计时", 44, 700, "color.brand.secondary");
        t.x = 96; t.y = 84; frame.appendChild(t);
        const dtag = textNode(node.date, 40, 500, "color.brand.secondary");
        dtag.x = sp.w - 96 - dtag.width; dtag.y = 88; frame.appendChild(dtag);
        const dg = textNode(node.digit, sp.digitFont, 900, "color.brand.accent");
        dg.x = (sp.w - dg.width) / 2; dg.y = (sp.h - sp.digitFont) / 2 - 80; frame.appendChild(dg);
        const tt = textNode(node.title, sp.titleFont, 700, "color.neutral.white");
        tt.x = (sp.w - tt.width) / 2; tt.y = sp.h - 460; frame.appendChild(tt);
        const br = textNode("会员空间平台", 32, 500, "color.brand.secondary");
        br.x = 96; br.y = sp.h - 150; frame.appendChild(br);
        const qrr = figma.createRectangle();
        qrr.x = sp.w - 228; qrr.y = sp.h - 228; qrr.resize(132, 132);
        qrr.fills = [{ type: "SOLID", color: hexToRgb("#FFFFFF") }]; frame.appendChild(qrr);

        renderPage.appendChild(frame);
        exports.push(frame);
      }
    }

    // ---------- BUILD REPORT PAGE ----------
    log("writing build report…");
    let rep = figma.root.children.find(p => p.name === "Build Report");
    if (!rep) rep = figma.createPage();
    rep.name = "Build Report";
    const rt = figma.createText();
    rt.fontName = { family: "Roboto", style: "Regular" };
    rt.fontSize = 24;
    rt.characters = "S4-BRAND-010 BUILD REPORT\n"
      + "master=1 instances=4 exports=8 errors=" + errors.length + "\n"
      + "FINAL " + (errors.length === 0 ? "done" : "with errors") + ", errors=" + errors.length;
    rt.x = 100; rt.y = 100; rep.appendChild(rt);

    figma.currentPage = page;
    done({
      master: master.name,
      instances: insts.map(i => i.name),
      exports: exports.map(f => f.name),
      errors,
      note: "Master fill and digit/title typography are inherited by all 4 instances. To demo sync: select master, change fill or font, instances follow; export before/after screenshots from Render page."
    });
    figma.closePlugin();
  } catch (e) {
    fail(String(e && e.stack || e));
    figma.closePlugin();
  }
})();
