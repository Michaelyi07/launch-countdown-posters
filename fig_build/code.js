// S4-BRAND-010 Countdown Poster Builder — Figma plugin v5 (robust).
// Builds 1 master component + 4 instances + 8 render frames + a build report.
// Every step logs to the Build Report PAGE (not just the plugin UI), so a
// failure is always visible even after the plugin panel closes.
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
  fontCandidates: ["Noto Sans SC", "Microsoft YaHei", "SimHei", "PingFang SC"],
  safeMargin: 96
};

const errors = [];
let FAM = null;      // resolved font family available inside Figma
let reportText = null;
let reportPage = null;

function hexToRgb(hex) {
  const h = hex.replace("#", "");
  return { r: parseInt(h.slice(0, 2), 16) / 255, g: parseInt(h.slice(2, 4), 16) / 255, b: parseInt(h.slice(4, 6), 16) / 255 };
}
function ui(msg, type) { try { figma.ui.postMessage({ type: type || "log", msg }); } catch (e) {} }
function ensureReportPage() {
  if (reportPage) return;
  reportPage = figma.root.children.find(p => p.name === "Build Report v4") || figma.createPage();
  reportPage.name = "Build Report v4";
}
function step(msg) {
  ui(msg);
  try {
    ensureReportPage();
    if (!reportText) {
      reportText = figma.createText();
      const f = FAM ? { family: FAM, style: "Regular" } : { family: "Inter", style: "Regular" };
      try { reportText.fontName = f; } catch (e) {}
      reportText.fontSize = 28;
      reportText.x = 40; reportText.y = 40;
      reportPage.appendChild(reportText);
    }
    reportText.characters = (reportText.characters || "") + "\n" + msg;
    try { figma.currentPage = reportPage; } catch (e) {}
  } catch (e) {
    errors.push("report-step " + msg + ": " + e);
  }
}
function yieldMain() { return new Promise(r => setTimeout(r, 30)); }
function err(msg) { errors.push(msg); step("ERR " + msg); ui(msg, "fail"); }

function textNode(chars, size, weight, colorVar) {
  const t = figma.createText();
  t.fontName = { family: FAM, style: weight >= 700 ? "Bold" : "Regular" };
  t.fontSize = size;
  t.characters = chars;
  t.fills = [{ type: "SOLID", color: hexToRgb(SPEC.colors[colorVar]) }];
  return t;
}

(async function build() {
  try {
    // Q14 order: load a guaranteed font FIRST, then create the live report page.
    try { await figma.loadFontAsync({ family: "Inter", style: "Regular" }); FAM = "Inter"; }
    catch (e) { errors.push("Inter fallback: " + e); }
    ensureReportPage();
    step("START v5 (font-first, live report)");

    const page = figma.root.children[0];
    for (const child of [...page.children]) child.remove();
    page.name = "Countdown Components";
    // Q14 idempotent cleanup (keep page1 + report page)
    try {
      for (const c of figma.variables.getLocalVariableCollections()) c.remove();
      for (const st of figma.getLocalTextStyles()) st.remove();
      for (const p of [...figma.root.children]) {
        if (p.id !== page.id && p.id !== (reportPage && reportPage.id)) p.remove();
      }
    } catch (e) { err("cleanup vars/pages: " + e); }
    step("cleanup done");

    // upgrade to a CJK font when available; keep Inter as fallback
    for (const family of SPEC.fontCandidates) {
      try {
        await figma.loadFontAsync({ family, style: "Regular" });
        await figma.loadFontAsync({ family, style: "Bold" });
        FAM = family;
        break;
      } catch (e) { /* keep Inter */ }
    }
    step("font resolved: " + FAM);

    // --- variables ---
    try {
      const col = figma.variables.createVariableCollection("Brand Tokens");
      const mode = col.modes[0].modeId;
      for (const path in SPEC.colors) {
        const v = figma.variables.createVariable(path.split(".").join("/"), col, "COLOR");
        v.setValueForMode(mode, hexToRgb(SPEC.colors[path]));
      }
      step("variables done: " + Object.keys(SPEC.colors).length);
    } catch (e) { err("variables: " + e); }

    // --- master component ---
    let master = null;
    try {
      master = figma.createComponent();
      master.name = "Countdown Master";
      master.description = "S4-BRAND-010 master. Edit background fill or digit/title font here: all 4 instances inherit (except their variable-layer overrides).";
      master.resizeWithoutConstraints(1080, 1920);
      master.clipsContent = true;
      master.fills = [{ type: "SOLID", color: hexToRgb(SPEC.colors["color.brand.primary"]) }];
      const layers = [
        ["倒计时", 44, 700, "color.brand.secondary", 96, 84, "layer:tag"],
        ["T-7", 40, 500, "color.brand.secondary", 720, 88, "layer:date"],
        ["7", 930, 900, "color.brand.accent", 75, 288, "layer:digit"],
        ["企业档案，帮你整理好", 88, 700, "color.neutral.white", 96, 1420, "layer:title"],
        ["会员空间平台", 32, 500, "color.brand.secondary", 96, 1770, "layer:brand"]
      ];
      for (const [chars, size, weight, colorVar, x, y, name] of layers) {
        const t = textNode(chars, size, weight, colorVar);
        t.x = x; t.y = y; t.name = name;
        master.appendChild(t);
      }
      const qr = figma.createRectangle();
      qr.name = "layer:qr";
      qr.x = 852; qr.y = 1692; qr.resize(132, 132);
      qr.fills = [{ type: "SOLID", color: hexToRgb("#FFFFFF") }];
      qr.setPluginData("placeholder_url", "https://example.invalid/placeholder-qr");
      master.appendChild(qr);
      page.appendChild(master);
      step("master done");
    } catch (e) { err("master: " + e); }

    // --- 4 instances ---
    let instCount = 0;
    if (master) {
      for (const node of SPEC.nodes) {
        try {
          const inst = master.createInstance();
          inst.name = "Instance — " + node.date;
          inst.x = 200 + instCount * 1250;
          inst.y = 200;
          for (const child of inst.children) {
            if (child.name === "layer:digit") child.characters = node.digit;
            if (child.name === "layer:date") child.characters = node.date;
            if (child.name === "layer:title") child.characters = node.title;
          }
          page.appendChild(inst);
          instCount++;
          step("instance " + node.key + " done");
          await yieldMain();
        } catch (e) { err("instance " + node.key + ": " + e); }
      }
    }

    // --- render page: 8 frames ---
    let renders = figma.root.children.find(p => p.name === "Renders");
    if (!renders) renders = figma.createPage();
    renders.name = "Renders";
    let frameCount = 0;
    for (const node of SPEC.nodes) {
      for (const sp of SPEC.specs) {
        try {
          const frame = figma.createFrame();
          frame.name = node.key + "-" + sp.key + "-" + sp.w + "x" + sp.h + "-v1";
          frame.resize(sp.w, sp.h);
          frame.clipsContent = true;
          frame.fills = [{ type: "SOLID", color: hexToRgb(SPEC.colors["color.brand.primary"]) }];
          frame.x = frameCount % 4 * 1150;
          frame.y = Math.floor(frameCount / 4) * 2000;

          const t1 = textNode("倒计时", 44, 700, "color.brand.secondary");
          t1.x = 96; t1.y = 84; frame.appendChild(t1);
          const t2 = textNode(node.date, 40, 500, "color.brand.secondary");
          t2.x = sp.w - 96 - t2.width; t2.y = 88; frame.appendChild(t2);
          const t3 = textNode(node.digit, sp.digitFont, 900, "color.brand.accent");
          t3.x = (sp.w - t3.width) / 2; t3.y = (sp.h - sp.digitFont) / 2 - 80; frame.appendChild(t3);
          const t4 = textNode(node.title, sp.titleFont, 700, "color.neutral.white");
          t4.x = (sp.w - t4.width) / 2; t4.y = sp.h - 460; frame.appendChild(t4);
          const t5 = textNode("会员空间平台", 32, 500, "color.brand.secondary");
          t5.x = 96; t5.y = sp.h - 150; frame.appendChild(t5);
          const qrr = figma.createRectangle();
          qrr.x = sp.w - 228; qrr.y = sp.h - 228; qrr.resize(132, 132);
          qrr.fills = [{ type: "SOLID", color: hexToRgb("#FFFFFF") }];
          frame.appendChild(qrr);
          renders.appendChild(frame);
          frameCount++;
        } catch (e) { err("frame " + node.key + "/" + sp.key + ": " + e); }
        await yieldMain();
      }
    }
    step("frames done: " + frameCount);

    figma.currentPage = page;
    step("FINAL done, errors=" + errors.length + " master=" + (master ? 1 : 0) + " instances=" + instCount + " frames=" + frameCount);
    ui({ type: "done", payload: { master: !!master, instances: instCount, frames: frameCount, errors, font: FAM } }, "done");
  } catch (e) {
    err("FATAL " + (e && e.stack || e));
    step("FINAL WITH ERRORS, errors=" + errors.length);
    ui({ type: "done", payload: { errors } }, "done");
  }
  figma.closePlugin();
})();
