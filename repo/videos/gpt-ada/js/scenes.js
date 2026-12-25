/* GPT-Ada — scenes for the Vibe知识大赏-style episode. All drawing is a pure function of global time t. */
window.SCENES = window.SCENES || [];
(function () {
  const { K, C } = VZ;
  const { G, GH, FG, COOL, RED, DIM, MUT, BG } = FX.C;
  const TAU = Math.PI * 2;
  const cl = VZ.clamp01, sm = VZ.smooth;
  const T = {
    bar0: 0.092, bar1: 4.343, bar2: 8.594, bar3: 12.846, bar4: 17.097, bar5: 21.348,
    bar6: 25.599, bar7: 29.850, bar8: 34.102, bar9: 38.353, bar10: 42.604, bar11: 46.855,
    bar12: 51.106, bar13: 55.358, bar14: 59.609, bar15: 63.860, bar16: 68.111, bar17: 72.363,
    bar18: 76.614, bar19: 80.865, bar20: 85.116, bar21: 89.368, bar22: 93.619, bar23: 97.870,
    bar24: 102.121, bar25: 106.372, bar26: 110.624, bar27: 114.875, bar28: 119.126, bar29: 123.377,
  };
  window.FX.T = T;

  function push(id, t0, t1, draw) {
    window.SCENES.push({
      id, t0, t1,
      build(tl, root) {
        const { el, world, cv, g } = K.scene(root, id);
        K.drive(tl, t0, t1, t => draw(t, g));
        return { el };
      },
    });
  }
  function bgFill(g, col) { K.clear(g); g.fillStyle = col || BG; g.fillRect(0, 0, 1920, 1080); }

  function seal(g, x, y, size, ch, k, rot) {
    if (k <= 0) return;
    const e = 1 - Math.pow(1 - Math.min(1, k), 3);
    g.save();
    g.translate(x, y); g.rotate(rot === undefined ? -0.05 : rot); const s = 1 + 0.7 * (1 - e); g.scale(s, s);
    g.globalAlpha *= e;
    FX.rr(g, -size / 2, -size / 2, size, size, 7); g.fillStyle = "rgba(194,59,42,0.94)"; g.fill();
    g.strokeStyle = "rgba(246,235,221,0.85)"; g.lineWidth = 2.5;
    FX.rr(g, -size / 2 + 6, -size / 2 + 6, size - 12, size - 12, 4); g.stroke();
    FX.text(g, ch, 0, size * 0.055, { fam: "kai", weight: 900, size: size * 0.6, color: "#F6EBDD", align: "center", base: "middle" });
    g.restore();
  }

  // =====================================================================
  // s01  HOOK — the locked chip (0 → 17.5)
  // =====================================================================
  push("s01", 0, 17.55, (t, g) => {
    bgFill(g);
    // slow push-in from frame 0 (ease-out over the first 4.2 s): the vault is already moving before the first word
    const pz = cl(t / 4.2), zs = 0.925 + 0.075 * (1 - Math.pow(1 - pz, 3));
    g.save(); g.translate(960, 385); g.scale(zs, zs); g.translate(-960, -385);
    const cx = 960, cy = 385 - 62 * sm(T.bar2 - 0.3, T.bar2 + 0.9, t), R = 255;
    const pulse = 0.5 + 0.5 * Math.sin(t * 1.4);
    FX.glow(g, cx, cy, 760, "150,100,50", 0.26 + 0.05 * pulse);
    FX.glow(g, cx, cy, 360, "255,190,100", 0.20 + 0.10 * pulse);
    FX.shaft(g, 140, -120, 160, 560, 1350, -0.40, "255,205,140", 0.05);
    FX.shaft(g, 1780, -120, 160, 560, 1350, 0.40, "255,205,140", 0.045);
    // floor
    g.strokeStyle = "rgba(200,160,100,0.10)"; g.lineWidth = 2; g.beginPath(); g.moveTo(0, 786); g.lineTo(1920, 786); g.stroke();
    // outer steel housing
    g.beginPath(); g.arc(cx, cy, R + 42, 0, TAU); g.fillStyle = "#0E0D14"; g.fill();
    g.lineWidth = 18; g.strokeStyle = "#2A2633"; g.stroke();
    g.beginPath(); g.arc(cx, cy, R + 16, 0, TAU); g.lineWidth = 12; g.strokeStyle = K.brass ? FX.goldStroke(g, cx - R, cy - R, cx + R, cy + R) : G; g.stroke();
    K.ticks(g, cx, cy, R + 72, 72, 10, 0.45, t * 0.10);
    // a glint travels round the brass ring so the door is alive in the very first frames
    { const ga = -Math.PI / 2 + t * 1.05, gr = R + 16;
      g.save(); g.strokeStyle = "rgba(255,236,190,0.75)"; g.lineWidth = 12; g.lineCap = "round"; g.shadowColor = "rgba(255,205,130,0.9)"; g.shadowBlur = 22;
      g.beginPath(); g.arc(cx, cy, gr, ga, ga + 0.42); g.stroke(); g.restore(); }
    // bolts
    for (let i = 0; i < 10; i++) {
      const a = i * TAU / 10 + 0.31 + Math.sin(t * 0.4) * 0.01;
      const bx = cx + Math.cos(a) * (R + 42), by = cy + Math.sin(a) * (R + 42);
      g.beginPath(); g.arc(bx, by, 13, 0, TAU); g.fillStyle = "#1B1822"; g.fill(); g.strokeStyle = "rgba(226,186,120,0.5)"; g.lineWidth = 2.5; g.stroke();
      g.beginPath(); g.moveTo(bx - 7, by); g.lineTo(bx + 7, by); g.strokeStyle = "rgba(226,186,120,0.35)"; g.lineWidth = 2; g.stroke();
    }
    // door disc
    const dg = g.createRadialGradient(cx - 90, cy - 110, 30, cx, cy, R);
    dg.addColorStop(0, "#252030"); dg.addColorStop(0.7, "#15131C"); dg.addColorStop(1, "#0A0910");
    g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fillStyle = dg; g.fill();
    g.strokeStyle = "rgba(226,186,120,0.35)"; g.lineWidth = 3; g.stroke();
    for (let r = 90; r < R; r += 46) { g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.strokeStyle = "rgba(226,186,120,0.06)"; g.lineWidth = 1.5; g.stroke(); }
    for (let i = 0; i < 12; i++) { const a = i * TAU / 12; g.beginPath(); g.moveTo(cx + Math.cos(a) * 150, cy + Math.sin(a) * 150); g.lineTo(cx + Math.cos(a) * (R - 8), cy + Math.sin(a) * (R - 8)); g.strokeStyle = "rgba(226,186,120,0.07)"; g.stroke(); }
    // porthole with the glowing die
    const lk = cl((t - 0.1) / 2.4);
    FX.glow(g, cx, cy, 230, "255,180,90", 0.35 + 0.25 * lk);
    g.beginPath(); g.arc(cx, cy, 122, 0, TAU); g.fillStyle = "#07060A"; g.fill();
    g.save(); g.beginPath(); g.arc(cx, cy, 118, 0, TAU); g.clip();
    FX.die(g, cx, cy, 150, 0.35 + 0.65 * lk, t, { n: 5 });
    FX.glow(g, cx, cy, 120, "255,200,110", 0.25 + 0.2 * pulse);
    g.restore();
    g.beginPath(); g.arc(cx, cy, 122, 0, TAU); g.lineWidth = 10; g.strokeStyle = FX.goldStroke(g, cx - 120, cy - 120, cx + 120, cy + 120); g.stroke();
    g.beginPath(); g.arc(cx, cy, 138, 0, TAU); g.lineWidth = 2; g.strokeStyle = "rgba(226,186,120,0.35)"; g.stroke();
    // the crack: light escapes along the door seam
    const crk = sm(0.4, 2.8, t) * 0.9 + 0.1;
    g.save();
    g.strokeStyle = `rgba(255,225,160,${0.55 * crk})`; g.lineWidth = 3 + 3 * crk; g.shadowColor = "rgba(242,169,59,0.9)"; g.shadowBlur = 26;
    g.beginPath(); g.moveTo(cx, cy - R - 40); g.lineTo(cx, cy - 122); g.stroke();
    g.beginPath(); g.moveTo(cx, cy + 122); g.lineTo(cx, cy + R + 40); g.stroke();
    g.strokeStyle = `rgba(255,235,190,${0.95 * crk})`; g.lineWidth = 2; g.beginPath(); g.moveTo(cx, cy - R - 40); g.lineTo(cx, cy - 122); g.stroke();
    g.beginPath(); g.moveTo(cx, cy + 122); g.lineTo(cx, cy + R + 40); g.stroke();
    g.restore();
    // red preparedness arc from bar 1
    const wk = sm(T.bar1, T.bar1 + 0.8, t);
    if (wk > 0) {
      g.save(); g.globalAlpha *= wk * (0.75 + 0.25 * Math.sin(t * 4));
      for (let k = 0; k < 18; k++) {
        const a = k * TAU / 18 + t * 0.22;
        g.beginPath(); g.arc(cx, cy, R + 108, a, a + 0.24); g.strokeStyle = "rgba(217,72,59,0.85)"; g.lineWidth = 5; g.stroke();
      }
      g.restore();
    }
    // top-left tags
    const tg = sm(0.2, 0.8, t);
    FX.text(g, "OPENAI  VOYAGER  ·  INVITE ONLY", 96, 96, { fam: "mono", size: 24, color: DIM, ls: 3, a: 0.85 * tg });
    if (wk > 0) FX.text(g, "PREPAREDNESS:  CRITICAL", 96, 138, { fam: "mono", weight: 700, size: 24, color: RED, ls: 3, a: wk * 0.95 });
    // concept word on bar 2
    const ck = cl((t - T.bar2) / 0.55);
    if (ck > 0) {
      const e = 1 - Math.pow(1 - ck, 3), s = 1.16 - 0.16 * e;
      g.save(); g.translate(960, 800); g.scale(s, s);
      g.filter = `blur(${((1 - e) * 18).toFixed(2)}px)`;
      FX.text(g, "GPT-Ada", 0, 0, { fam: "kai", weight: 900, size: 172, color: "#F8EFDC", align: "center", shadow: "rgba(242,169,59,0.75)", blur: 46, a: e });
      g.restore();
      g.save(); g.globalAlpha *= e * 0.9;
      const lw = 260 * e; FX.line(g, [[960 - lw, 830], [960 + lw, 830]], "rgba(242,169,59,0.55)", 2);
      g.restore();
    }
    // opening glimmer on bar 3 (the promise: it opens)
    const ok = sm(T.bar3, T.bar3 + 1.6, t);
    if (ok > 0) {
      FX.glow(g, cx, cy, 120 + 240 * ok, "255,205,130", 0.22 * ok);
      g.save(); g.globalAlpha *= ok;
      for (let i = 0; i < 5; i++) {
        const a = -Math.PI / 2 + (i - 2) * 0.24;
        FX.line(g, [[cx + Math.cos(a) * (R + 60), cy + Math.sin(a) * (R + 60)], [cx + Math.cos(a) * (R + 60 + 180 * ok), cy + Math.sin(a) * (R + 60 + 180 * ok)]], "rgba(255,220,150,0.45)", 2.5);
      }
      g.restore();
    }
    g.restore();
    FX.motes(g, t, 21, 46, 960, 480, 900, 440, "255,220,170", 0.42);
    FX.vignette(g);
  });

  // =====================================================================
  // s02  TITLE (16.7 → 21.9) — blooms on bar 4
  // =====================================================================
  push("s02", 16.6, 21.95, (t, g) => {
    bgFill(g, "#08070A");
    const bl = sm(16.75, T.bar4 + 0.15, t) * (1 - 0.35 * sm(T.bar4 + 0.4, T.bar4 + 2.2, t));
    FX.glow(g, 960, 460, 1000, "180,120,55", 0.30 + 0.34 * bl);
    FX.glow(g, 960, 460, 420, "255,200,120", 0.10 + 0.30 * bl);
    // rays
    g.save(); g.translate(960, 460); g.rotate(t * 0.035);
    for (let i = 0; i < 30; i++) {
      const a = i * TAU / 30;
      g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a - 0.022) * 1300, Math.sin(a - 0.022) * 1300); g.lineTo(Math.cos(a + 0.022) * 1300, Math.sin(a + 0.022) * 1300); g.closePath();
      g.fillStyle = `rgba(242,169,59,${0.034 + 0.02 * bl})`; g.fill();
    }
    g.restore();
    K.ticks(g, 960, 460, 440, 90, 12, 0.34, t * 0.04);
    g.beginPath(); g.arc(960, 460, 386, 0, TAU); g.strokeStyle = "rgba(226,186,120,0.16)"; g.lineWidth = 2; g.stroke();
    g.beginPath(); g.arc(960, 460, 560, 0, TAU); g.strokeStyle = "rgba(226,186,120,0.10)"; g.lineWidth = 1.5; g.stroke();
    // title
    const tk = cl((t - T.bar4 + 0.12) / 0.95);
    if (tk > 0) {
      const e = 1 - Math.pow(1 - tk, 3), s = 1.14 - 0.14 * e;
      g.save(); g.translate(960, 565); g.scale(s, s);
      g.filter = `blur(${((1 - e) * 28).toFixed(2)}px)`;
      FX.text(g, "GPT-Ada", 0, 0, { fam: "kai", weight: 900, size: 250, color: "#F8EFDC", align: "center", shadow: "rgba(242,169,59,0.55)", blur: 52, a: e });
      g.restore();
    }
    const sk = cl((t - 17.75) / 0.7);
    FX.ink(g, "被锁起来的最强模型", 960, 712, { fam: "song", weight: 700, size: 78, color: FG, align: "center", ls: 14 }, sk);
    const ck = cl((t - 18.25) / 0.7);
    FX.ink(g, "THE MODEL BEHIND THE DOOR", 960, 786, { fam: "bask", size: 28, color: DIM, align: "center", ls: 11 }, ck);
    const sk2 = cl((t - 18.25) / 0.35);
    if (sk2 > 0) {
      const s = 1.6 - 0.6 * (1 - Math.pow(1 - sk2, 3));
      g.save(); g.translate(1335, 330); g.rotate(-0.06); g.scale(s, s);
      seal(g, 0, 0, 92, "限", 1, 0);
      g.restore();
    }
    FX.motes(g, t, 5, 42, 960, 500, 860, 440, "255,225,180", 0.34);
    FX.vignette(g);
  });

  // =====================================================================
  // s03  ANCHOR — 2026.12.21, Voyager, first partners (20.8 → 30.4)
  // =====================================================================
  const PARTNERS = ["AMD", "Shopify", "Higgsfield", "Epic Games", "Diode Computers"];
  push("s03", 20.85, 30.4, (t, g) => {
    bgFill(g);
    FX.glow(g, 960, 470, 860, "140,95,50", 0.26);
    FX.glow(g, 960, 460, 380, "255,190,110", 0.13);
    // floor
    for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(0, 800 + i * i * 4.2); g.lineTo(1920, 800 + i * i * 4.2); g.strokeStyle = `rgba(226,186,120,${0.055 - i * 0.005})`; g.lineWidth = 1.5; g.stroke(); }
    for (let i = -6; i <= 6; i++) { g.beginPath(); g.moveTo(960 + i * 120, 800); g.lineTo(960 + i * 330, 1080); g.strokeStyle = "rgba(226,186,120,0.05)"; g.lineWidth = 1.5; g.stroke(); }
    // date
    const dk = cl((t - T.bar5 + 0.05) / 0.5);
    FX.text(g, "发布日  /  RELEASE", 128, 232, { fam: "mono", size: 24, color: DIM, ls: 3, a: 0.85 * dk });
    FX.ink(g, "2026.12.21", 124, 318, { fam: "mono", weight: 700, size: 92, color: G, shadow: "rgba(242,169,59,0.5)", blur: 30 }, dk);
    FX.text(g, "OpenAI Voyager · 邀请制", 128, 372, { fam: "song", size: 36, color: FG, a: dk * 0.85 });
    // orbit
    const ox = 960, oy = 470, rx = 680, ry = 268;
    g.save(); g.setLineDash([10, 14]); g.lineDashOffset = -t * 12;
    g.beginPath(); g.ellipse(ox, oy, rx, ry, 0, 0, TAU); g.strokeStyle = "rgba(226,186,120,0.22)"; g.lineWidth = 2; g.stroke();
    g.restore();
    // card
    const ck = cl((t - T.bar5 - 0.25) / 0.6);
    const e = 1 - Math.pow(1 - ck, 3);
    if (ck > 0) {
      g.save(); g.globalAlpha *= e; g.translate(960, 456); g.scale(1.06 - 0.06 * e, 1.06 - 0.06 * e);
      FX.glow(g, 0, 0, 440, "255,190,110", 0.14);
      FX.panel(g, -255, -138, 510, 276, 24, "rgba(18,14,11,0.9)", "rgba(242,169,59,0.85)", 3);
      FX.panel(g, -241, -124, 482, 248, 16, null, "rgba(242,169,59,0.22)", 1.5);
      FX.text(g, "OpenAI Voyager", 0, -30, { fam: "kai", weight: 700, size: 68, color: GH, align: "center", shadow: "rgba(242,169,59,0.45)", blur: 24 });
      FX.text(g, "邀请制 · 前沿模型合作计划", 0, 42, { fam: "song", weight: 400, size: 34, color: FG, align: "center", ls: 3 });
      FX.text(g, "FOR COMPANIES & RESEARCH ORGANIZATIONS", 0, 96, { fam: "mono", size: 19, color: DIM, align: "center", ls: 2 });
      g.restore();
      seal(g, 960 + 218, 456 - 120, 66, "邀", ck);
    }
    // partner nodes
    for (let i = 0; i < PARTNERS.length; i++) {
      const tk = T.bar5 + 0.55 + i * 0.42;
      const k = cl((t - tk) / 0.55);
      if (k <= 0) continue;
      const e2 = 1 - Math.pow(1 - k, 3);
      const a = -Math.PI * 0.86 + i * TAU / PARTNERS.length + t * 0.10 + Math.PI;
      const x = ox + Math.cos(a + Math.PI) * rx, y = oy + Math.sin(a + Math.PI) * ry;
      // connector
      const ex = 960 + (x - 960) * 0.42, ey = 456 + (y - 456) * 0.42;
      g.save(); g.globalAlpha *= 0.55 * e2;
      g.setLineDash([4, 8]); FX.line(g, [[960 + (x - 960) * 0.26, 456 + (y - 456) * 0.26], [x, y]], "rgba(242,169,59,0.5)", 1.5);
      g.restore();
      g.save(); g.globalAlpha *= e2;
      FX.glow(g, x, y, 60, "255,190,100", 0.4);
      g.beginPath(); g.arc(x, y, 9, 0, TAU); g.fillStyle = GH; g.fill();
      const right = x >= 960;
      FX.text(g, PARTNERS[i], x + (right ? 24 : -24), y + 11, { fam: "song", weight: 700, size: 38, color: FG, align: right ? "left" : "right", shadow: "rgba(7,7,11,0.9)", blur: 12 });
      g.restore();
    }
    // first model pill on bar 6
    const pk = cl((t - T.bar6 + 0.05) / 0.55);
    if (pk > 0) {
      const e3 = 1 - Math.pow(1 - pk, 3), s = 0.9 + 0.1 * e3;
      g.save(); g.translate(960, 682); g.scale(s, s); g.globalAlpha *= e3;
      FX.glow(g, 0, 0, 260, "255,190,110", 0.22);
      FX.panel(g, -255, -46, 510, 92, 46, "rgba(242,169,59,0.94)", "rgba(255,230,180,0.9)", 2.5);
      FX.text(g, "首个模型  ·  GPT-Ada", 0, 2, { fam: "song", weight: 900, size: 44, color: "#1B1208", align: "center", ls: 2 });
      g.restore();
    }
    FX.motes(g, t, 31, 36, 960, 520, 900, 430, "255,225,180", 0.32);
    FX.vignette(g);
  });

  // =====================================================================
  // s04  CHIP DESIGN (29.3 → 47.4)
  // =====================================================================
  const SPEC = ["RV64GC · 64-bit · out-of-order", "area: fixed limit", "target: beat the reference core", "microarchitecture: up to model", "output: RTL + verification"];
  const BOOT = ["> compile RTL ............ ok", "> boot Linux .............. ok", "> memory test ............ ok"];
  push("s04", 29.3, 47.45, (t, g) => {
    bgFill(g);
    // blueprint grid on the right
    FX.glow(g, 1340, 450, 760, "95,72,40", 0.28);
    g.save(); g.lineWidth = 1.5;
    for (let x = 700; x <= 1900; x += 48) { g.beginPath(); g.moveTo(x, 90); g.lineTo(x, 830); g.strokeStyle = "rgba(242,169,59,0.055)"; g.stroke(); }
    for (let y = 100; y <= 830; y += 48) { g.beginPath(); g.moveTo(700, y); g.lineTo(1900, y); g.strokeStyle = "rgba(242,169,59,0.055)"; g.stroke(); }
    g.restore();
    // die
    const build = K.out(29.95, 31.6, t), s = 420 * (0.25 + 0.75 * build);
    const lit = cl((t - 30.1) / 3.6) * 0.985 + 0.015 * cl((t - 33.7) / 1.0);
    const cx = 1340, cy = 452;
    FX.glow(g, cx, cy, 430, "255,180,90", 0.20 + 0.06 * Math.sin(t * 2));
    // traces to the frame
    g.save(); g.globalAlpha *= build;
    for (const [yy, dir] of [[330, -1], [452, 1], [574, -1]]) {
      FX.line(g, [[dir < 0 ? 0 : cx - s / 2 - 60, yy], [cx - s / 2 - 40, yy]], "rgba(242,169,59,0.35)", 2.5);
      FX.line(g, [[cx + s / 2 + 40, yy], [dir < 0 ? 1920 : cx + s / 2 + 60, yy]], "rgba(242,169,59,0.35)", 2.5);
    }
    // pulses
    for (let k = 0; k < 3; k++) {
      const ph = (t * 0.55 + k * 0.33) % 1;
      FX.glow(g, 190 + ph * 760, [330, 452, 574][k], 30, "255,205,120", 0.8);
      FX.glow(g, cx + s / 2 + ph * 420, [330, 452, 574][k], 30, "255,205,120", 0.7);
    }
    g.restore();
    FX.die(g, cx, cy, s, lit, t, { n: 7, cellA: 1 });
    FX.text(g, "GPT-Ada · RTL", cx, cy + s / 2 + 92, { fam: "mono", size: 24, color: DIM, align: "center", ls: 3, a: build * 0.8 });
    // spec sheet
    const sk = cl((t - T.bar7) / 0.5) * (1 - sm(T.bar9 - 0.2, T.bar9 + 0.25, t));
    if (sk > 0) {
      g.save(); g.globalAlpha *= sk; g.translate(140 + (1 - cl((t - T.bar7) / 0.5)) * -60, 168); g.rotate(-0.022);
      g.shadowColor = "rgba(0,0,0,0.55)"; g.shadowBlur = 40; g.shadowOffsetY = 16;
      FX.rr(g, 0, 0, 540, 458, 8); g.fillStyle = "#EDE1C9"; g.fill();
      g.shadowColor = "transparent"; g.shadowBlur = 0;
      const pg = g.createLinearGradient(0, 0, 540, 458); pg.addColorStop(0, "rgba(255,236,196,0.5)"); pg.addColorStop(0.5, "rgba(255,236,196,0)"); pg.addColorStop(1, "rgba(60,40,20,0.22)");
      FX.rr(g, 0, 0, 540, 458, 8); g.fillStyle = pg; g.fill();
      FX.text(g, "SPECIFICATION", 42, 62, { fam: "mono", weight: 700, size: 28, color: "#2B2015", ls: 4 });
      FX.line(g, [[42, 84], [498, 84]], "rgba(43,32,21,0.55)", 2);
      const start = T.bar7 + 0.15;
      for (let i = 0; i < SPEC.length; i++) {
        const show = Math.floor(cl((t - start - i * 0.24) / 0.42) * SPEC[i].length + 0.001);
        if (show > 0) FX.text(g, SPEC[i].slice(0, show), 42, 142 + i * 52, { fam: "mono", size: 26, color: "#33261A" });
        if (show > 0 && show < SPEC[i].length) { g.fillStyle = "#B5432A"; g.fillRect(42 + show * 15.6, 122 + i * 52, 12, 24); }
      }
      // pass mark
      const pk = cl((t - 33.4) / 0.3);
      if (pk > 0) {
        g.save(); g.translate(458, 392); g.rotate(-0.16); g.scale(1.5 - 0.5 * pk, 1.5 - 0.5 * pk); g.globalAlpha *= pk;
        g.strokeStyle = "rgba(140,60,30,0.85)"; g.lineWidth = 4.5; g.beginPath(); g.arc(0, 0, 33, 0, TAU); g.stroke();
        FX.line(g, [[-14, 2], [-3, 13], [16, -12]], "rgba(140,60,30,0.9)", 5);
        FX.text(g, "PASS", 0, 52, { fam: "mono", weight: 700, size: 20, color: "rgba(140,60,30,0.9)", align: "center", ls: 2.5 });
        g.restore();
      }
      g.restore();
    }
    // simulation terminal (34.2 → 38.4)
    const ta = FX_win(34.1, 34.5, 38.15, 38.45, t);
    if (ta > 0) {
      g.save(); g.globalAlpha *= ta;
      FX.panel(g, 140, 650, 540, 158, 14, "rgba(6,6,9,0.72)", "rgba(242,169,59,0.3)", 1.5);
      FX.text(g, "simulation", 162, 682, { fam: "mono", size: 20, color: DIM, ls: 2 });
      for (let i = 0; i < BOOT.length; i++) {
        const show = Math.floor(cl((t - 34.25 - i * 0.62) / 0.34) * BOOT[i].length + 0.001);
        if (show > 0) FX.text(g, BOOT[i].slice(0, show), 162, 718 + i * 30, { fam: "mono", size: 23, color: i === 2 ? GH : G });
      }
      g.restore();
    }
    // throughput overlay (38.3 → 42.55)
    const wa = FX_win(38.2, 38.55, 42.25, 42.6, t);
    if (wa > 0) {
      g.save(); g.globalAlpha *= wa;
      const k = K.out(38.3, 39.9, t), e = 1 - Math.pow(1 - k, 3);
      g.save(); g.translate(160, 700); g.scale(0.8 + 0.2 * e, 0.8 + 0.2 * e);
      FX.text(g, "5.0×", 0, 0, { fam: "kai", weight: 900, size: 196, color: GH, shadow: "rgba(242,169,59,0.75)", blur: 44, a: e });
      g.restore();
      FX.text(g, "通过设计的平均估计吞吐", 162, 752, { fam: "song", weight: 700, size: 40, color: FG, a: e });
      FX.text(g, "vs 参考核 1.0×   ·   对照 GPT-6.3 Astra 2.1×", 162, 798, { fam: "mono", size: 23, color: DIM });
      g.restore();
    }
    // GDPx overlay (42.5 → end)
    const ga = FX_win(42.5, 42.85, 46.9, 47.3, t);
    if (ga > 0) {
      g.save(); g.globalAlpha *= ga;
      FX.text(g, "GDPx  ·  芯片设计基准", 148, 556, { fam: "mono", size: 26, color: DIM, ls: 3 });
      const k1 = K.out(42.75, 44.3, t), k2 = K.out(44.6, 45.7, t);
      // row 1
      FX.text(g, "GPT-Ada", 150, 632, { fam: "song", weight: 900, size: 42, color: FG });
      FX.rr(g, 150, 648, 560, 34, 17); g.fillStyle = "rgba(255,255,255,0.07)"; g.fill();
      FX.rr(g, 150, 648, Math.max(20, 560 * (37.1 / 40) * k1), 34, 17); g.fillStyle = G; g.fill();
      FX.glow(g, 150 + 560 * (37.1 / 40) * k1, 665, 70, "255,190,100", 0.4 * k1);
      FX.text(g, "37.1", 740, 676, { fam: "mono", weight: 700, size: 52, color: GH, a: k1 });
      // row 2
      FX.text(g, "Claude Fable 5.2", 150, 744, { fam: "song", weight: 700, size: 40, color: DIM });
      FX.rr(g, 150, 760, 560, 30, 15); g.fillStyle = "rgba(255,255,255,0.06)"; g.fill();
      FX.rr(g, 150, 760, Math.max(18, 560 * (15.6 / 40) * k2), 30, 15); g.fillStyle = "#6E7C88"; g.fill();
      FX.text(g, "15.6", 420, 784, { fam: "mono", weight: 700, size: 42, color: COOL, a: k2 });
      g.restore();
    }
    FX.motes(g, t, 44, 30, 1300, 480, 700, 380, "255,220,170", 0.3);
    FX.vignette(g);
  });
  function FX_win(a, b, c, d, t) { return Math.min(sm(a, b, t), 1 - sm(c, d, t)); }

  // =====================================================================
  // s05  AGENTS / JavaScript engine (46.3 → 64.4)
  // =====================================================================
  const HASH = n => { n = (n * 374761393) ^ (n >> 13); n = Math.imul(n, 1274126177); return ((n ^ (n >> 16)) & 0x7fffffff) / 0x7fffffff; };
  push("s05", 46.3, 64.4, (t, g) => {
    bgFill(g);
    const cx = 1290, cyT = 470, baseY = 790, N = 62;
    FX.glow(g, cx, 520, 760, "140,95,50", 0.26);
    FX.glow(g, cx, cyT, 330, "255,185,100", 0.16 + 0.05 * Math.sin(t * 1.8));
    // floor
    for (let i = 0; i < 7; i++) { g.beginPath(); g.moveTo(0, 800 + i * i * 5.5); g.lineTo(1920, 800 + i * i * 5.5); g.strokeStyle = `rgba(226,186,120,${0.06 - i * 0.007})`; g.lineWidth = 1.5; g.stroke(); }
    // agents around the tower
    const aa = sm(47.15, 48.7, t);
    if (aa > 0) {
      for (let i = 0; i < 70; i++) {
        const a = i / 70 * TAU + t * 0.06;
        const x = cx + Math.cos(a) * 430, y = cyT + Math.sin(a) * 250;
        const b = 0.55 + 0.45 * Math.sin(t * 5 + i * 1.9);
        FX.glow(g, x, y, 36, "255,190,100", 0.35 * b * aa);
        g.beginPath(); g.arc(x, y, 6.5, 0, TAU); g.fillStyle = `rgba(255,220,160,${(0.6 + 0.4 * b) * aa})`; g.fill();
        // code spurts from the agent to the tower top
        const ph = (t * 0.7 + i * 0.137) % 1;
        if (ph < 0.55 && t > T.bar12) {
          const u = ph / 0.55;
          const tx = cx + Math.sin(i * 3.1) * 70, ty = baseY - Math.min(1, pkOf(t)) * 520;
          const px = x + (tx - x) * u, py = y + (ty - y) * u - Math.sin(u * Math.PI) * 40;
          g.fillStyle = `rgba(255,214,150,${0.55 * Math.sin(u * Math.PI) * aa})`; g.fillRect(px - 2, py - 8, 4, 16);
        }
      }
    }
    // the tower of code lines
    const pk = pkOf(t);
    for (let i = 0; i < N; i++) {
      const th = (i + 0.8) / N;
      if (th > pk) continue;
      const newest = Math.floor(pk * N) === i;
      const yy = baseY - i * (530 / N);
      const w = 170 + 250 * HASH(i * 7 + 3);
      const xx = cx - w / 2 + (HASH(i * 13 + 1) - 0.5) * 60;
      const flick = newest ? 1 : 0.72 + 0.28 * Math.sin(t * 2.2 + i * 0.9);
      FX.rr(g, xx, yy, w, 7.2, 3.6);
      g.fillStyle = newest ? "rgba(255,236,196,0.98)" : `rgba(242,169,59,${0.5 + 0.35 * flick})`; g.fill();
      // a second small segment as "tokens"
      FX.rr(g, xx + w + 10, yy, 40 + 80 * HASH(i * 5 + 9), 7.2, 3.6);
      g.fillStyle = `rgba(159,185,201,${0.22 + 0.12 * flick})`; g.fill();
    }
    if (pk > 0.01) {
      const topY = baseY - Math.floor(pk * N) * (530 / N);
      FX.glow(g, cx, topY, 150, "255,200,120", 0.5);
    }
    FX.text(g, "jillclimb  ·  JavaScript engine", 1830, 96, { fam: "mono", size: 22, color: DIM, align: "right", ls: 2, a: sm(48.4, 49.6, t) * 0.8 });
    // left stats
    const rows = [
      { v: "2 天", l: "约 70 个智能体，同时开工", t0: T.bar12 },
      { v: "375,000 行", l: "JavaScript 引擎代码", t0: 53.2 },
      { v: "98%", l: "测试通过率", t0: 57.4 },
      { v: "2,130 词", l: "工程师全程写下的提示", t0: 59.9 },
    ];
    for (let i = 0; i < rows.length; i++) {
      const k = cl((t - rows[i].t0) / 0.45);
      if (k <= 0) continue;
      const e = 1 - Math.pow(1 - k, 3), y = 262 + i * 134;
      g.save(); g.globalAlpha *= e; g.translate((1 - e) * -30, 0);
      g.fillStyle = "rgba(242,169,59,0.75)"; g.fillRect(112, y - 72, 4, 108);
      FX.text(g, rows[i].v, 138, y, { fam: i === 0 ? "song" : "mono", weight: 700, size: i === 0 ? 88 : 82, color: GH, shadow: "rgba(242,169,59,0.4)", blur: 24 });
      FX.text(g, rows[i].l, 140, y + 42, { fam: "song", weight: 400, size: 35, color: FG });
      g.restore();
    }
    FX.motes(g, t, 53, 34, 1200, 460, 760, 420, "255,220,170", 0.3);
    FX.vignette(g);
  });
  function pkOf(t) { return cl((t - 49.2) / 10.3); }

  // =====================================================================
  // s06  ROBOTICS — printer, vase, piano (63.4 → 72.9)
  // =====================================================================
  push("s06", 63.4, 72.95, (t, g) => {
    bgFill(g);
    FX.glow(g, 560, 470, 640, "140,95,50", 0.28);
    FX.glow(g, 1500, 560, 520, "120,85,45", 0.16);
    // back wall shelves (silhouettes)
    g.fillStyle = "rgba(12,10,9,0.9)";
    for (let i = 0; i < 3; i++) g.fillRect(100, 210 + i * 120, 430, 10);
    for (let i = 0; i < 8; i++) { const bw = 28 + (i % 3) * 10, bh = 56 + ((i * 7) % 4) * 10; g.fillRect(120 + i * 48, 210 - bh, bw, bh); }
    FX.shaft(g, 120, -120, 140, 460, 1200, -0.36, "255,205,140", 0.055);
    // table
    const tg = g.createLinearGradient(0, 760, 0, 1080); tg.addColorStop(0, "#17120E"); tg.addColorStop(1, "#08070A");
    g.fillStyle = tg; g.fillRect(0, 760, 1920, 320);
    g.strokeStyle = "rgba(242,169,59,0.28)"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(0, 760); g.lineTo(1920, 760); g.stroke();
    // --- 3D printer ---
    const ex = K.io(65.0, 67.2, t);          // extraction progress
    g.save();
    FX.panel(g, 610, 520, 286, 240, 8, "rgba(10,9,12,0.75)", "rgba(150,140,124,0.55)", 4);
    g.fillStyle = "rgba(160,150,134,0.6)"; g.fillRect(600, 498, 306, 12); g.fillRect(600, 748, 306, 12);
    g.fillStyle = "rgba(242,169,59,0.25)"; g.fillRect(622, 740, 262, 8);
    FX.glow(g, 753, 690, 130, "255,190,110", 0.14);
    // vase (held by gripper, lifts with ex)
    const vy = 700 - 118 * ex;
    const vg = g.createLinearGradient(710, vy - 120, 800, vy);
    vg.addColorStop(0, "#F7EAD2"); vg.addColorStop(0.55, "#DCC6A0"); vg.addColorStop(1, "#8B6E48");
    g.beginPath(); g.moveTo(738, vy - 112); g.lineTo(768, vy - 112); g.quadraticCurveTo(766, vy - 86, 790, vy - 60);
    g.quadraticCurveTo(812, vy - 22, 782, vy); g.lineTo(724, vy); g.quadraticCurveTo(694, vy - 22, 716, vy - 60);
    g.quadraticCurveTo(740, vy - 86, 738, vy - 112); g.closePath(); g.fillStyle = vg; g.fill();
    g.strokeStyle = "rgba(255,232,190,0.75)"; g.lineWidth = 2.5; g.stroke();
    g.beginPath(); g.ellipse(753, vy - 112, 15, 5, 0, 0, TAU); g.fillStyle = "rgba(60,42,26,0.85)"; g.fill();
    g.restore();
    // --- robotic arm ---
    const sx = 330, sy = 640, ex1 = 500 + 20 * ex, ey1 = 372 - 18 * ex, wx = 720, wy = 400 - 90 * ex, gx = 753, gy = 486 - 118 * ex;
    function limb(pts, w, col) {
      g.lineCap = "round"; g.lineJoin = "round";
      FX.line(g, pts, "#0F0D0B", w + 14);
      FX.line(g, pts, col || "#5F584E", w);
      FX.line(g, pts.map(p => [p[0], p[1] - w * 0.32]), "rgba(255,214,150,0.55)", Math.max(2, w * 0.12));
    }
    // base column
    FX.panel(g, 296, 600, 68, 160, 10, "#131017", "rgba(160,145,120,0.5)", 3);
    FX.panel(g, 270, 748, 120, 18, 6, "#1B1610", "rgba(242,169,59,0.4)", 2);
    limb([[sx, sy], [ex1, ey1]], 34);
    limb([[ex1, ey1], [wx, wy]], 28);
    limb([[wx, wy], [gx - 14, gy - 34]], 22);
    // gripper jaws
    FX.line(g, [[gx - 14, gy - 34], [gx - 20, gy - 4]], "#B9AD98", 8);
    FX.line(g, [[gx - 14, gy - 34], [gx + 16, gy - 6]], "#B9AD98", 8);
    for (const [jx, jy, jr] of [[sx, sy, 26], [ex1, ey1, 24], [wx, wy, 20]]) {
      g.beginPath(); g.arc(jx, jy, jr, 0, TAU); g.fillStyle = "#131017"; g.fill(); g.strokeStyle = "rgba(242,169,59,0.65)"; g.lineWidth = 3.5; g.stroke();
      g.beginPath(); g.arc(jx, jy, jr * 0.36, 0, TAU); g.fillStyle = "#C9A063"; g.fill();
    }
    FX.text(g, "3D PRINTER  ·  PICK & PLACE", 612, 812, { fam: "mono", size: 21, color: DIM, ls: 2, a: 0.8 * sm(64.0, 64.8, t) });
    // --- piano ---
    const px0 = 1120, pw = 36, py0 = 560, ph = 168;
    const ok = sm(T.bar16, T.bar16 + 0.4, t);       // after "12 notes missed"
    const errK = FX_win(66.3, 66.6, T.bar16 - 0.1, T.bar16, t);
    g.save(); g.globalAlpha *= sm(65.6, 66.4, t);
    FX.panel(g, px0 - 26, py0 - 78, 750, 290, 16, "rgba(10,8,10,0.72)", "rgba(242,169,59,0.35)", 2);
    FX.text(g, "PIANO  ·  59 / 59", px0, py0 - 36, { fam: "mono", size: 22, color: DIM, ls: 2 });
    // white keys
    for (let i = 0; i < 20; i++) {
      const kx = px0 + i * pw;
      let lit = 0, col = GH;
      if (ok > 0) {
        const tt = T.bar16 + 0.35 + i * 0.075;
        lit = sm(tt, tt + 0.12, t) * (0.72 + 0.28 * Math.sin(t * 3 + i * 0.7));
      }
      FX.rr(g, kx + 1, py0, pw - 3, ph, 5); g.fillStyle = lit > 0 ? `rgba(255,214,150,${0.25 + 0.7 * lit})` : "rgba(232,220,196,0.92)"; g.fill();
      g.strokeStyle = "rgba(20,16,12,0.55)"; g.lineWidth = 1.5; g.stroke();
    }
    // black keys
    for (let i = 0; i < 20; i++) {
      if ([0, 1, 3, 4, 5, 7, 8, 10, 11, 12, 14, 15, 17, 18].indexOf(i) < 0) continue;
      const bx = px0 + (i + 1) * pw - 12;
      FX.rr(g, bx, py0, 24, ph * 0.6, 4); g.fillStyle = "#0C0A0C"; g.fill();
      g.strokeStyle = "rgba(242,169,59,0.35)"; g.lineWidth = 1.5; g.stroke();
    }
    // red misses
    if (errK > 0) {
      for (let e = 0; e < 12; e++) {
        const tt = 66.45 + e * 0.12; const k = FX_win(tt, tt + 0.02, tt + 0.10, tt + 0.16, t);
        if (k > 0) { const idx = (e * 7) % 20; g.save(); g.globalAlpha *= k; FX.rr(g, px0 + idx * pw + 2, py0 + 2, pw - 6, ph - 4, 5); g.fillStyle = "rgba(217,72,59,0.85)"; g.fill(); g.restore(); }
      }
      FX.text(g, "12 MISSED", px0 + 700, py0 - 36, { fam: "mono", weight: 700, size: 22, color: RED, align: "right", ls: 2, a: errK });
    }
    if (ok > 0) {
      const kk = sm(T.bar16 + 1.9, T.bar16 + 2.3, t);
      FX.text(g, "59 / 59  全部弹对", px0 + 700, py0 - 36, { fam: "song", weight: 700, size: 30, color: GH, align: "right", shadow: "rgba(242,169,59,0.5)", blur: 14, a: kk });
      for (let n = 0; n < 9; n++) {
        const ph2 = (t * 0.45 + n * 0.117) % 1;
        const nx = px0 + 80 + n * 74 + Math.sin(ph2 * 8 + n) * 16, ny = py0 - 90 - ph2 * 190;
        g.save(); g.globalAlpha *= Math.sin(ph2 * Math.PI) * 0.75 * ok;
        g.beginPath(); g.arc(nx, ny, 6.5, 0, TAU); g.fillStyle = GH; g.fill();
        FX.line(g, [[nx + 6, ny], [nx + 6, ny - 30], [nx + 18, ny - 24]], GH, 3);
        g.restore();
      }
    }
    g.restore();
    FX.motes(g, t, 63, 32, 900, 520, 800, 400, "255,220,170", 0.32);
    FX.vignette(g);
  });

  // =====================================================================
  // s07  GAME WORLD — one prompt → a playable 3D world (71.85 → 77.25)
  // =====================================================================
  const RAIN = (() => { const R = VZ.rng(77); return Array.from({ length: 110 }, () => ({ x: R() * 2100, y: R() * 1100, sp: 900 + R() * 700, ln: 26 + R() * 40 })); })();
  const RIDGE = (() => { const R = VZ.rng(19); return Array.from({ length: 26 }, (_, i) => [i * 78, 120 + 70 * Math.sin(i * 0.6) + 40 * R()]); })();
  push("s07", 71.85, 77.25, (t, g) => {
    bgFill(g, "#08070C");
    const hor = 650;
    FX.glow(g, 1260, 560, 520, "255,150,60", 0.42);
    FX.glow(g, 1260, 600, 260, "255,205,120", 0.5);
    // sun with stripes
    g.save(); g.beginPath(); g.arc(1260, 590, 172, Math.PI, TAU); g.arc(1260, 590, 172, 0, Math.PI); g.clip();
    const sg = g.createLinearGradient(0, 418, 0, 720); sg.addColorStop(0, "#FFDF9A"); sg.addColorStop(0.55, "#F2A93B"); sg.addColorStop(1, "#D9483B");
    g.fillStyle = sg; g.fillRect(1050, 400, 420, 360);
    for (let i = 0; i < 7; i++) { const yy = 590 + i * 20; g.fillStyle = "#08070C"; g.fillRect(1050, yy, 420, 4 + i * 2.2); }
    g.restore();
    // wireframe mountains
    g.save();
    g.beginPath(); g.moveTo(0, hor); RIDGE.forEach(([x, y]) => g.lineTo(x, hor - y)); g.lineTo(1920, hor); g.closePath();
    g.fillStyle = "rgba(8,7,12,0.94)"; g.fill();
    g.strokeStyle = "rgba(242,169,59,0.38)"; g.lineWidth = 2; g.beginPath();
    RIDGE.forEach(([x, y], i) => i ? g.lineTo(x * 2, hor - y * 0.85) : g.moveTo(x * 2, hor - y * 0.85)); g.stroke();
    for (let i = 0; i < RIDGE.length; i += 2) { const x = RIDGE[i][0] * 2, y = hor - RIDGE[i][1] * 0.85; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 24, hor); g.strokeStyle = "rgba(242,169,59,0.12)"; g.lineWidth = 1; g.stroke(); }
    g.restore();
    // perspective grid
    g.save();
    for (let k = 0; k < 16; k++) {
      const z = ((k / 16) + t * 0.7) % 1, y = hor + (1080 - hor) * Math.pow(z, 2.5);
      g.beginPath(); g.moveTo(0, y); g.lineTo(1920, y); g.strokeStyle = `rgba(242,169,59,${(0.10 + 0.55 * z).toFixed(3)})`; g.lineWidth = 1.5 + 2.5 * z; g.stroke();
    }
    for (let i = -12; i <= 12; i++) {
      g.beginPath(); g.moveTo(960, hor); g.lineTo(960 + i * 170, 1080); g.strokeStyle = "rgba(242,169,59,0.22)"; g.lineWidth = 1.5; g.stroke();
    }
    // horizon line
    g.beginPath(); g.moveTo(0, hor); g.lineTo(1920, hor); g.strokeStyle = "rgba(255,220,160,0.75)"; g.lineWidth = 2.5; g.stroke();
    g.restore();
    // road light column (car going away)
    const rg = g.createLinearGradient(0, hor, 0, 1080); rg.addColorStop(0, "rgba(255,200,120,0)"); rg.addColorStop(0.3, "rgba(255,200,120,0.35)"); rg.addColorStop(1, "rgba(255,220,160,0.05)");
    g.fillStyle = rg; g.beginPath(); g.moveTo(940, hor); g.lineTo(980, hor); g.lineTo(1250, 1080); g.lineTo(670, 1080); g.closePath(); g.fill();
    // rally car silhouette
    const carX = 700 + 30 * Math.sin(t * 1.1), carY = 760;
    g.save(); g.translate(carX, carY);
    g.fillStyle = "#08070B";
    g.beginPath(); g.moveTo(-110, 0); g.lineTo(-100, -34); g.lineTo(-52, -40); g.lineTo(-22, -78); g.lineTo(42, -78); g.lineTo(78, -40); g.lineTo(112, -30); g.lineTo(118, 0); g.closePath(); g.fill();
    g.strokeStyle = "rgba(242,169,59,0.7)"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(-100, -34); g.lineTo(-52, -40); g.lineTo(-22, -78); g.lineTo(42, -78); g.lineTo(78, -40); g.lineTo(112, -30); g.stroke();
    for (const wx of [-64, 66]) { g.beginPath(); g.arc(wx, 2, 26, 0, TAU); g.fillStyle = "#0C0B10"; g.fill(); g.strokeStyle = "rgba(242,169,59,0.5)"; g.lineWidth = 3; g.stroke(); }
    FX.glow(g, 110, -26, 70, "255,220,150", 0.9); FX.glow(g, 112, -26, 26, "255,245,220", 1);
    g.restore();
    // rain
    g.save(); g.lineCap = "round";
    for (const r of RAIN) {
      const y = (r.y + t * r.sp) % 1200 - 60, x = (r.x - t * 180) % 2100 - 60;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x - r.ln * 0.22, y + r.ln); g.strokeStyle = "rgba(220,230,250,0.20)"; g.lineWidth = 2; g.stroke();
    }
    g.restore();
    // prompt card
    const pk = sm(72.4, 72.9, t), e = 1 - Math.pow(1 - pk, 3);
    if (pk > 0) {
      g.save(); g.globalAlpha *= e; g.translate((1 - e) * -30, 0);
      FX.panel(g, 100, 110, 690, 122, 16, "rgba(8,7,11,0.78)", "rgba(242,169,59,0.5)", 2);
      FX.text(g, "PROMPT", 128, 148, { fam: "mono", size: 20, color: G, ls: 3 });
      const full = "雨夜森林公路，拉力赛车，可玩 3D 世界";
      const show = Math.floor(cl((t - 72.5) / 1.1) * full.length + 0.001);
      FX.text(g, "▸ " + full.slice(0, show), 128, 200, { fam: "song", weight: 700, size: 40, color: FG });
      g.restore();
    }
    FX.vignette(g);
  });

  // =====================================================================
  // s08  DIP — the system card (76.1 → 94.25)
  // =====================================================================
  const RISKS = [
    { name: "网络安全", lvl: "CRITICAL", v: 1.0, col: "#E5533F", t0: T.bar19 },
    { name: "生物化学", lvl: "HIGH", v: 0.72, col: "#E0A24A", t0: 85.3 },
    { name: "AI 自我提升", lvl: "HIGH", v: 0.72, col: "#E0A24A", t0: 87.5 },
  ];
  push("s08", 76.1, 94.3, (t, g) => {
    bgFill(g, "#06070C");
    FX.glow(g, 1250, 420, 720, "90,35,35", 0.22);
    FX.glow(g, 1250, 420, 330, "255,90,70", 0.10 + 0.05 * Math.sin(t * 2.2));
    // ring
    const cx = 1250, cy = 415;
    K.ticks(g, cx, cy, 356, 84, 12, 0.22, -t * 0.03);
    for (let k = 0; k < 20; k++) {
      const a = k * TAU / 20 + t * 0.36;
      g.beginPath(); g.arc(cx, cy, 296, a, a + 0.24); g.strokeStyle = `rgba(229,83,63,${0.65 + 0.25 * Math.sin(t * 3 + k)})`; g.lineWidth = 7; g.stroke();
    }
    for (let k = 0; k < 18; k++) {
      const a = k * TAU / 18 - t * 0.14;
      g.beginPath(); g.arc(cx, cy, 200, a, a + 0.2); g.strokeStyle = "rgba(242,169,59,0.45)"; g.lineWidth = 3; g.stroke();
    }
    // seal core with lock
    FX.glow(g, cx, cy, 190, "255,110,80", 0.22 + 0.08 * Math.sin(t * 2.2));
    g.beginPath(); g.arc(cx, cy, 138, 0, TAU); g.fillStyle = "#0C0A11"; g.fill(); g.strokeStyle = "rgba(226,186,120,0.5)"; g.lineWidth = 8; g.stroke();
    g.strokeStyle = "rgba(240,120,96,0.9)"; g.lineWidth = 10; g.lineCap = "round";
    g.beginPath(); g.arc(cx, cy - 14, 34, Math.PI, TAU); g.stroke();
    FX.rr(g, cx - 48, cy - 12, 96, 74, 10); g.fillStyle = "rgba(229,83,63,0.9)"; g.fill();
    g.beginPath(); g.arc(cx, cy + 20, 9, 0, TAU); g.fillStyle = "#1A0A08"; g.fill(); g.fillRect(cx - 4, cy + 20, 8, 24);
    // CRITICAL
    const ck = sm(78.5, 79.1, t);
    if (ck > 0) {
      g.save(); g.globalAlpha *= ck * (0.82 + 0.18 * Math.sin(t * 4.5));
      FX.ink(g, "CRITICAL", cx, 800, { fam: "mono", weight: 700, size: 118, color: "#F26A56", align: "center", shadow: "rgba(229,83,63,0.75)", blur: 38, ls: 10 }, cl((t - 78.5) / 0.5));
      g.restore();
    }
    FX.text(g, "GPT-Ada  SYSTEM CARD  ·  PREPAREDNESS FRAMEWORK", 1250, 862, { fam: "mono", size: 22, color: DIM, align: "center", ls: 3, a: (t > 80.6 && t < 93.2 ? 1 : 0.0) * 0.85 });
    // risk meters on the left
    for (let i = 0; i < RISKS.length; i++) {
      const r = RISKS[i];
      const k = cl((t - r.t0) / 0.5);
      if (k <= 0) continue;
      const e = 1 - Math.pow(1 - k, 3), y = 330 + i * 148;
      g.save(); g.globalAlpha *= e;
      FX.text(g, r.name, 130, y - 30, { fam: "song", weight: 700, size: 48, color: FG });
      FX.text(g, r.lvl, 742, y - 30, { fam: "mono", weight: 700, size: 38, color: r.col, align: "right", ls: 3 });
      FX.rr(g, 130, y - 6, 612, 30, 15); g.fillStyle = "rgba(255,255,255,0.08)"; g.fill();
      const w = Math.max(16, 612 * r.v * e);
      FX.rr(g, 130, y - 6, w, 30, 15); g.fillStyle = r.col; g.fill();
      FX.glow(g, 130 + w, y + 9, 70, i === 0 ? "229,83,63" : "224,162,74", 0.4 * e);
      g.restore();
    }
    // the door closing (bar 21 → 93.6)
    const ck2 = K.io(T.bar21 + 0.1, T.bar22 - 0.15, t);
    if (ck2 > 0) {
      const gap = 880 * (1 - ck2) + 4;   // doors sweep in from the frame edges and close onto the centre slit
      g.save();
      g.fillStyle = "#0B0A10"; g.fillRect(0, 0, 960 - gap, 1080); g.fillRect(960 + gap, 0, 960, 1080);
      g.strokeStyle = "rgba(226,186,120,0.16)"; g.lineWidth = 2;
      for (let yy = 80; yy < 1080; yy += 120) { g.beginPath(); g.moveTo(0, yy); g.lineTo(960 - gap, yy); g.stroke(); g.beginPath(); g.moveTo(960 + gap, yy); g.lineTo(1920, yy); g.stroke(); }
      const eg = g.createLinearGradient(960 - gap - 26, 0, 960 - gap, 0); eg.addColorStop(0, "rgba(242,169,59,0)"); eg.addColorStop(1, "rgba(255,215,150,0.9)");
      g.fillStyle = eg; g.fillRect(960 - gap - 26, 0, 26, 1080);
      const eg2 = g.createLinearGradient(960 + gap, 0, 960 + gap + 26, 0); eg2.addColorStop(0, "rgba(255,215,150,0.9)"); eg2.addColorStop(1, "rgba(242,169,59,0)");
      g.fillStyle = eg2; g.fillRect(960 + gap, 0, 26, 1080);
      FX.glow(g, 960, 540, 80 + 120 * (1 - ck2), "255,210,140", 0.5 + 0.3 * ck2);
      g.restore();
    }
    FX.motes(g, t, 88, 26, 1100, 480, 800, 420, "255,210,190", 0.22);
    FX.vignette(g);
  });

  // =====================================================================
  // s09  TWIST — the door opens; the quote (93.1 → 106.95)
  // =====================================================================
  const QUOTE = ["“We’ll use what we learn across", "these partnerships to advance", "the models we make available", "to everyone as quickly and", "safely as we can.”"];
  const WINDOWS = (() => {
    const R = VZ.rng(203); const arr = [];
    for (let i = 0; i < 46; i++) {
      const zone = i < 30;
      const x = zone ? 90 + R() * 1650 : 1560 + R() * 300;
      const y = zone ? 612 + R() * 170 : 200 + R() * 420;
      if (x < 1070) continue;
      if (x > 1060 && x < 1560 && y > 140 && y < 800) continue;
      arr.push({ x, y, w: 14 + R() * 8, h: 20 + R() * 10, d: R() * 2.2, ph: R() * 6 });
    }
    return arr;
  })();
  push("s09", 93.1, 106.95, (t, g) => {
    bgFill(g, "#08070A");
    const tb = t - T.bar22; // ≥ 0 after the lift
    const burst = Math.exp(-Math.max(0, tb) * 1.8) * (t >= T.bar22 - 0.3 ? 1 : 0);
    const lit = sm(T.bar22 - 0.5, T.bar22 + 0.9, t);
    FX.glow(g, 960, 470, 1100, "170,115,55", 0.24 + 0.5 * burst);
    FX.glow(g, 1330, 470, 620, "255,200,120", 0.22 + 0.38 * lit);
    // rays from the doorway
    g.save(); g.translate(1330, 470); g.rotate(t * 0.03);
    for (let i = 0; i < 26; i++) {
      const a = i * TAU / 26;
      g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a - 0.025) * 1250, Math.sin(a - 0.025) * 1250); g.lineTo(Math.cos(a + 0.025) * 1250, Math.sin(a + 0.025) * 1250); g.closePath();
      g.fillStyle = `rgba(255,196,110,${(0.025 + 0.05 * burst) * lit})`; g.fill();
    }
    g.restore();
    // the open doorway
    const o = K.out(T.bar22 - 0.35, T.bar22 + 0.7, t);
    const dw = 170 + 190 * o, dh = 300 + 300 * o;
    FX.panel(g, 1330 - dw / 2 - 16, 470 - dh / 2 - 16, dw + 32, dh + 32, 44, null, "rgba(242,169,59,0.7)", 6);
    FX.panel(g, 1330 - dw / 2, 470 - dh / 2, dw, dh, 36, "rgba(255,236,200,0.96)", "rgba(255,255,240,1)", 4);
    g.save(); g.globalAlpha = 0.9 * lit;
    const dg = g.createLinearGradient(0, 470 - dh / 2, 0, 470 + dh / 2); dg.addColorStop(0, "#FFF6E0"); dg.addColorStop(0.6, "#FFD68E"); dg.addColorStop(1, "#F2A93B");
    FX.rr(g, 1330 - dw / 2 + 14, 470 - dh / 2 + 14, dw - 28, dh - 28, 26); g.fillStyle = dg; g.fill();
    g.restore();
    FX.glow(g, 1330, 470, 360, "255,220,150", 0.45 * lit);
    // quote block
    const qk = cl((t - T.bar23 - 0.02) / 0.5);
    if (qk > 0) {
      g.save(); g.globalAlpha *= qk * (1 - 0.25 * sm(T.bar24, T.bar24 + 1.2, t));
      g.fillStyle = "rgba(7,7,11,0.62)"; g.fillRect(60, 168, 960, 592);
      FX.line(g, [[104, 192], [104, 706]], "rgba(242,169,59,0.85)", 4);
      for (let i = 0; i < QUOTE.length; i++) {
        const show = Math.floor(cl((t - T.bar23 - 0.15 - i * 0.42) / 0.4) * QUOTE[i].length + 0.001);
        if (show > 0) FX.text(g, QUOTE[i].slice(0, show), 138, 244 + i * 62, { fam: "bask", size: 48, color: "#F5ECDB" });
      }
      const ck = cl((t - T.bar23 - 1.6) / 0.5);
      FX.text(g, "—— OpenAI, Introducing OpenAI Voyager (2026-12-21)", 138, 568, { fam: "mono", size: 23, color: DIM, a: ck });
      g.save(); g.globalAlpha *= ck * 0.55; FX.line(g, [[138, 594], [138 + 690 * ck, 594]], "rgba(242,169,59,0.8)", 1.5); g.restore();
      const zhL = ["「用合作中学到的东西，把人人可用的模型，", "尽快、安全地推向前。」"];
      for (let i = 0; i < zhL.length; i++) {
        const show = Math.floor(cl((t - T.bar24 + 0.05 - i * 0.5) / 1.0) * zhL[i].length + 0.001);
        if (show > 0) FX.text(g, zhL[i].slice(0, show), 140, 652 + i * 46, { fam: "song", weight: 700, size: 34, color: GH });
      }
      g.restore();
    }
    // the many windows lighting up as capability spreads
    for (let i = 0; i < WINDOWS.length; i++) {
      const w = WINDOWS[i];
      const tt = T.bar24 + w.d + 0.2;
      const k = cl((t - tt) / 0.35);
      if (k <= 0) continue;
      const b = k * (0.72 + 0.28 * Math.sin(t * 2.4 + w.ph));
      FX.glow(g, w.x + w.w / 2, w.y + w.h / 2, 46, "255,190,100", 0.36 * b);
      FX.rr(g, w.x, w.y, w.w, w.h, 3); g.fillStyle = `rgba(255,214,150,${0.25 + 0.72 * b})`; g.fill();
      g.strokeStyle = "rgba(60,40,22,0.6)"; g.lineWidth = 1.5; g.stroke();
      g.beginPath(); g.moveTo(w.x + w.w / 2, w.y); g.lineTo(w.x + w.w / 2, w.y + w.h); g.stroke();
    }
    FX.motes(g, t, 93, 44, 1000, 470, 900, 420, "255,225,180", 0.42);
    FX.vignette(g);
  });
})();
