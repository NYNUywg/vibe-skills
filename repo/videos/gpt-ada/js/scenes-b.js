/* GPT-Ada — second half scenes (s10–s15): recap, Ada Lovelace, the brief, the prompt,
   back to the door + 金句 + chat, end card. Every frame is a pure function of global time t. */
window.SCENES = window.SCENES || [];
(function () {
  const K = VZ.K;
  const { G, GH, FG, COOL, RED, DIM, MUT, BG } = FX.C;
  const T = FX.T;
  const TAU = Math.PI * 2;
  const cl = VZ.clamp01, sm = VZ.smooth;
  const win = (a, b, c, d, t) => Math.min(sm(a, b, t), 1 - sm(c, d, t));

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
  const H = n => { n = (n * 374761393) ^ (n >> 13); n = Math.imul(n, 1274126177); return ((n ^ (n >> 16)) & 0x7fffffff) / 0x7fffffff; };

  /* the GPT-Ada phone: 300 x 580 base units, centred on (cx, cy). o.draw(g, t) paints inside the screen (coords -134..134, -274..274). */
  function phone(g, cx, cy, s, t, o) {
    o = o || {};
    const scr = o.scr === undefined ? 1 : o.scr, pulse = o.pulse || 0;
    g.save();
    g.translate(cx, cy); g.scale(s, s);
    g.globalAlpha *= (o.a === undefined ? 1 : o.a);
    FX.glow(g, 0, 0, 500, "255,190,110", 0.12 + 0.26 * pulse);
    FX.rr(g, -150, -290, 300, 580, 42); g.fillStyle = "#0B0A10"; g.fill(); g.strokeStyle = "#4E463C"; g.lineWidth = 5; g.stroke();
    FX.rr(g, -134, -274, 268, 548, 30); g.fillStyle = "#08080C"; g.fill();
    g.save(); FX.rr(g, -134, -274, 268, 548, 30); g.clip();
    if (scr > 0.01) {
      const sg = g.createLinearGradient(0, -274, 0, 274);
      sg.addColorStop(0, `rgba(255,214,150,${(0.14 + 0.6 * scr).toFixed(3)})`); sg.addColorStop(1, `rgba(242,169,59,${(0.06 + 0.45 * scr).toFixed(3)})`);
      g.fillStyle = sg; g.fillRect(-140, -280, 280, 560);
    }
    if (o.draw) o.draw(g, t);
    g.restore();
    if (o.notch !== false) { FX.rr(g, -46, -262, 92, 22, 11); g.fillStyle = "#08080C"; g.fill(); }
    g.restore();
  }

  // =====================================================================
  // s10  RECAP → everyone's models (bars 25–26: 106.38 → 114.88)
  // =====================================================================
  const RECAP = [
    { k: "芯片设计", v: "5.0× 吞吐", t0: 106.38, icon: 0 },
    { k: "软件工程", v: "98% 通过率", t0: 108.5, icon: 1 },
    { k: "机器人", v: "59 / 59 全对", t0: 110.63, icon: 2 },
    { k: "3D 游戏世界", v: "一句话生成", t0: 112.75, icon: 3 },
  ];
  push("s10", 105.8, 115.5, (t, g) => {
    bgFill(g);
    FX.glow(g, 1370, 470, 820, "140,95,50", 0.26);
    FX.glow(g, 420, 470, 560, "120,80,40", 0.10);
    const sp = sm(110.63, 111.5, t);                 // how far the "everyone" spread has gone
    const PX = 1370, PY = 468;
    // the four recap cards
    for (let i = 0; i < RECAP.length; i++) {
      const c = RECAP[i], k = cl((t - c.t0) / 0.45);
      if (k <= 0) continue;
      const e = 1 - Math.pow(1 - k, 3), y = 178 + i * 152;
      g.save(); g.globalAlpha *= e; g.translate((1 - e) * -34, 0);
      FX.panel(g, 104, y, 584, 126, 20, "rgba(16,13,11,0.84)", "rgba(242,169,59,0.42)", 2);
      if (c.icon === 0) FX.die(g, 186, y + 63, 68, 1, t, { n: 4 });
      else if (c.icon === 1) FX.text(g, "</>", 186, y + 80, { fam: "mono", weight: 700, size: 44, color: G, align: "center" });
      else if (c.icon === 2) {
        for (let q = 0; q < 6; q++) {
          const lit = Math.floor(t * 2.4 + q * 1.3) % 6 === q;
          FX.rr(g, 150 + q * 13, y + 34, 9, 58, 3); g.fillStyle = lit ? GH : "rgba(242,169,59,0.42)"; g.fill();
        }
      } else {
        FX.rr(g, 150, y + 38, 74, 50, 8); g.strokeStyle = G; g.lineWidth = 3; g.stroke();
        g.beginPath(); g.moveTo(156, y + 82); g.lineTo(178, y + 58); g.lineTo(194, y + 72); g.lineTo(208, y + 60); g.lineTo(218, y + 82); g.closePath(); g.fillStyle = "rgba(242,169,59,0.55)"; g.fill();
        g.beginPath(); g.arc(206, y + 51, 5, 0, TAU); g.fillStyle = GH; g.fill();
      }
      FX.text(g, c.k, 256, y + 52, { fam: "song", weight: 700, size: 40, color: FG });
      FX.text(g, c.v, 256, y + 98, { fam: "mono", weight: 700, size: 33, color: GH });
      g.restore();
      // light stream: card → phone
      const sa = sm(c.t0 + 0.35, c.t0 + 0.9, t);
      if (sa > 0) {
        const x0 = 696, y0 = y + 63, x1 = 1204, y1 = PY;
        for (let j = 0; j < 12; j++) {
          const u = ((t * 0.42 + j / 12 + i * 0.17) % 1);
          const cx1 = x0 + 220, cy1 = y0, cx2 = x1 - 240, cy2 = y1;
          const px = (1 - u) ** 3 * x0 + 3 * (1 - u) ** 2 * u * cx1 + 3 * (1 - u) * u * u * cx2 + u ** 3 * x1;
          const py = (1 - u) ** 3 * y0 + 3 * (1 - u) ** 2 * u * cy1 + 3 * (1 - u) * u * u * cy2 + u ** 3 * y1;
          g.fillStyle = `rgba(255,206,130,${(Math.sin(u * Math.PI) * 0.8 * sa).toFixed(3)})`;
          g.beginPath(); g.arc(px, py, 3.2, 0, TAU); g.fill();
        }
      }
    }
    // the copies: everyone's model
    const COPIES = [[1090, 252], [1630, 252], [1090, 662], [1630, 662]];
    for (let i = 0; i < COPIES.length; i++) {
      const k = cl((t - 110.63 - i * 0.08) / 0.5);
      if (k <= 0) continue;
      const e = 1 - Math.pow(1 - k, 3), [x, y] = COPIES[i];
      phone(g, x, y + (1 - e) * 30, 0.6, t, {
        a: e, scr: 0.55 + 0.15 * Math.sin(t * 1.8 + i), pulse: 0.25 * e, notch: false,
        draw: (c) => {
          FX.ink(c, "GPT-Ada", 0, 6, { fam: "kai", weight: 900, size: 46, color: "rgba(42,28,10,0.86)", align: "center" }, cl((t - 110.9 - i * 0.1) / 0.5));
          c.fillStyle = "rgba(60,40,18,0.45)"; c.fillRect(-38, 26, 76 * cl((t - 111.15 - i * 0.1) / 0.5), 4);
        },
      });
    }
    // main phone
    const mp = 1 - 0.16 * sm(110.6, 111.5, t);
    const scr = 0.52 * sm(106.3, 107.6, t) + 0.48 * sm(110.63, 111.7, t);
    const showTxt = cl((t - 111.0) / 0.5);
    phone(g, PX, PY, mp, t, {
      scr, pulse: 0.3 + 0.35 * sp + 0.08 * Math.sin(t * 1.7),
      draw: (c) => {
        if (showTxt > 0) {
          FX.ink(c, "GPT-Ada", 0, 12, { fam: "kai", weight: 900, size: 54, color: "#F8EFDC", align: "center", shadow: "rgba(255,220,160,0.8)", blur: 18 }, showTxt);
          FX.text(c, "for everyone", 0, 52, { fam: "mono", size: 21, color: "rgba(60,40,18,0.85)", align: "center", ls: 3, a: cl((t - 111.3) / 0.5) });
        }
      },
    });
    // spark when the first card lands in the phone
    const fl = cl((t - 107.5) / 0.5) * (1 - cl((t - 108.2) / 0.5));
    if (fl > 0) FX.glow(g, PX, PY, 380, "255,220,150", 0.35 * fl);
    FX.text(g, "BROADLY AVAILABLE MODELS  ·  所有人的模型", 104, 96, { fam: "mono", size: 22, color: DIM, ls: 3, a: sm(110.9, 111.5, t) * 0.9 });
    FX.motes(g, t, 101, 34, 1000, 500, 900, 430, "255,220,170", 0.30);
    FX.vignette(g);
  });

  // =====================================================================
  // s11  ADA LOVELACE (bars 27–28: 114.88 → 123.38)
  // =====================================================================
  function cameo(g, cx, cy, rx, ry, t) {
    g.save();
    // frame
    FX.glow(g, cx, cy, 620, "150,100,50", 0.26);
    g.beginPath(); g.ellipse(cx, cy, rx + 30, ry + 30, 0, 0, TAU); g.fillStyle = "#100E14"; g.fill();
    g.lineWidth = 16; g.strokeStyle = "#221E28"; g.stroke();
    g.beginPath(); g.ellipse(cx, cy, rx + 12, ry + 12, 0, 0, TAU); g.lineWidth = 12; g.strokeStyle = FX.goldStroke(g, cx - rx, cy - ry, cx + rx, cy + ry); g.stroke();
    // paper
    g.save(); g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.clip();
    const pg = g.createLinearGradient(cx - rx, cy - ry, cx + rx, cy + ry);
    pg.addColorStop(0, "#F1E6CE"); pg.addColorStop(0.55, "#E3D3B4"); pg.addColorStop(1, "#C7B18A");
    g.fillStyle = pg; g.fillRect(cx - rx, cy - ry, rx * 2, ry * 2);
    // engraving hatch
    g.strokeStyle = "rgba(90,70,45,0.07)"; g.lineWidth = 1.5;
    for (let y = cy - ry; y < cy + ry; y += 9) { g.beginPath(); g.moveTo(cx - rx, y); g.lineTo(cx + rx, y - 18); g.stroke(); }
    // silhouette (ink), local frame
    g.translate(cx - 6, cy + 8);
    const ink = "#17130F";
    // bust + head profile facing right
    g.beginPath();
    g.moveTo(-66, 40); g.bezierCurveTo(-84, 0, -88, -60, -72, -110);
    g.bezierCurveTo(-58, -160, -20, -196, 22, -190);
    g.bezierCurveTo(56, -185, 74, -158, 76, -128);
    g.bezierCurveTo(78, -112, 90, -96, 106, -80);
    g.bezierCurveTo(112, -74, 108, -68, 94, -66);
    g.bezierCurveTo(98, -58, 96, -52, 88, -48);
    g.bezierCurveTo(96, -42, 92, -32, 80, -26);
    g.bezierCurveTo(72, -16, 56, -10, 38, -6);
    g.bezierCurveTo(34, 10, 34, 26, 42, 44);
    g.bezierCurveTo(78, 64, 150, 92, 226, 150);
    g.bezierCurveTo(250, 168, 260, 200, 262, 244);
    g.lineTo(262, 330); g.lineTo(-266, 330);
    g.bezierCurveTo(-266, 240, -256, 170, -226, 140);
    g.bezierCurveTo(-170, 96, -104, 66, -66, 40);
    g.closePath(); g.fillStyle = ink; g.fill();
    // hair mass + bun
    g.beginPath();
    g.moveTo(-74, -96); g.bezierCurveTo(-120, -168, -84, -250, -8, -248);
    g.bezierCurveTo(34, -246, 60, -222, 68, -192);
    g.bezierCurveTo(28, -218, -30, -208, -46, -160);
    g.bezierCurveTo(-54, -132, -56, -112, -74, -96); g.closePath(); g.fillStyle = ink; g.fill();
    g.beginPath(); g.arc(-92, -160, 50, 0, TAU); g.fillStyle = ink; g.fill();
    // hair band
    g.strokeStyle = "rgba(238,224,198,0.85)"; g.lineWidth = 5; g.lineCap = "round";
    g.beginPath(); g.moveTo(-66, -222); g.bezierCurveTo(-30, -244, 24, -234, 50, -200); g.stroke();
    g.fillStyle = "#EEDFC4"; g.beginPath(); g.arc(20, -46, 6, 0, TAU); g.fill();       // earring
    // the white gown: collar + folds in paper colour
    g.strokeStyle = "rgba(237,226,205,0.9)"; g.lineWidth = 7; g.lineJoin = "round";
    g.beginPath(); g.moveTo(44, 44); g.bezierCurveTo(24, 86, 4, 112, -18, 124); g.stroke();
    g.beginPath(); g.moveTo(44, 44); g.bezierCurveTo(80, 78, 130, 102, 186, 122); g.stroke();
    g.lineWidth = 5; g.strokeStyle = "rgba(237,226,205,0.55)";
    g.beginPath(); g.moveTo(170, 140); g.bezierCurveTo(120, 190, 80, 240, 60, 320); g.stroke();
    g.beginPath(); g.moveTo(210, 174); g.bezierCurveTo(176, 222, 150, 268, 140, 330); g.stroke();
    g.beginPath(); g.moveTo(-20, 150); g.bezierCurveTo(-70, 200, -104, 262, -118, 330); g.stroke();
    g.beginPath(); g.moveTo(-90, 128); g.bezierCurveTo(-150, 168, -186, 226, -198, 290); g.stroke();
    // soft vignette inside the oval
    const vg = g.createRadialGradient(10, -20, 120, 0, 20, 340);
    vg.addColorStop(0, "rgba(30,20,10,0)"); vg.addColorStop(1, "rgba(30,20,10,0.42)");
    g.fillStyle = vg; g.fillRect(-260, -330, 520, 660);
    g.restore();
    // final oval edge
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.lineWidth = 2.5; g.strokeStyle = "rgba(30,22,14,0.6)"; g.stroke();
    g.restore();
  }

  function gear(g, x, y, r, teeth, rot, col) {
    g.save(); g.translate(x, y); g.rotate(rot);
    g.beginPath();
    for (let i = 0; i < teeth; i++) {
      const a0 = i / teeth * TAU, a1 = (i + 0.22) / teeth * TAU, a2 = (i + 0.5) / teeth * TAU, a3 = (i + 0.72) / teeth * TAU;
      g.lineTo(Math.cos(a0) * r, Math.sin(a0) * r);
      g.lineTo(Math.cos(a1) * r, Math.sin(a1) * r);
      g.lineTo(Math.cos(a1) * (r * 1.22), Math.sin(a1) * (r * 1.22));
      g.lineTo(Math.cos(a2) * (r * 1.22), Math.sin(a2) * (r * 1.22));
      g.lineTo(Math.cos(a2) * r, Math.sin(a2) * r);
      g.lineTo(Math.cos(a3) * r, Math.sin(a3) * r);
    }
    g.closePath(); g.fillStyle = col; g.fill();
    g.restore();
    g.beginPath(); g.arc(x, y, r * 0.3, 0, TAU); g.fillStyle = "#0B0A10"; g.fill();
    g.beginPath(); g.arc(x, y, r * 0.12, 0, TAU); g.fillStyle = col; g.fill();
  }
  function note(g, x, y, r, col, a, up, ang) {
    if (a <= 0) return;
    g.save(); g.translate(x, y); g.rotate(ang || -0.3); g.globalAlpha *= a;
    g.fillStyle = col; g.beginPath(); g.ellipse(0, 0, r * 1.22, r * 0.86, 0, 0, TAU); g.fill();
    const st = up ? -1 : 1;
    g.strokeStyle = col; g.lineWidth = Math.max(2.5, r * 0.3); g.lineCap = "round";
    g.beginPath(); g.moveTo(r * 1.12, 0); g.lineTo(r * 1.12, st * r * 4.6); g.stroke();
    g.beginPath(); g.moveTo(r * 1.12, st * r * 4.6); g.quadraticCurveTo(r * 3.1, st * r * 3.8, r * 2.5, st * r * 1.9); g.stroke();
    g.restore();
  }
  const STAFF = [644, 657, 670, 683, 696];
  const NOTES = [
    { x: 1096, y: 696, up: true, t: 0.20 }, { x: 1184, y: 670, up: true, t: 0.62 },
    { x: 1272, y: 683, up: true, t: 1.04 }, { x: 1360, y: 644, up: true, t: 1.50 },
    { x: 1448, y: 670, up: false, t: 1.90 }, { x: 1536, y: 683, up: true, t: 2.30 },
    { x: 1624, y: 657, up: true, t: 2.70 }, { x: 1712, y: 644, up: true, t: 3.10 },
  ];
  push("s11", 114.3, 124.0, (t, g) => {
    bgFill(g, "#07070C");
    FX.glow(g, 440, 470, 700, "150,100,50", 0.28);
    FX.glow(g, 1400, 560, 640, "120,85,45", 0.14);
    FX.shaft(g, 110, -120, 150, 520, 1200, -0.36, "255,205,140", 0.05);
    // cameo
    const ck = cl((t - 114.4) / 0.9), ce = 1 - Math.pow(1 - ck, 3);
    if (ck > 0) {
      g.save(); g.globalAlpha *= ce; g.translate(0, (1 - ce) * 24);
      cameo(g, 440, 462, 232, 298, t);
      g.restore();
    }
    FX.text(g, "ADA LOVELACE  ·  1815 – 1852", 440, 812, { fam: "mono", size: 22, color: DIM, align: "center", ls: 4, a: sm(114.9, 115.6, t) * 0.9 });

    // right column
    const X = 776;
    FX.text(g, "THE NAME  /  名字", X, 176, { fam: "mono", size: 22, color: DIM, ls: 4, a: sm(114.9, 115.5, t) * 0.85 });
    FX.ink(g, "Ada Lovelace", X - 4, 292, { fam: "bask", weight: 400, size: 112, color: "#F8EFDC", shadow: "rgba(242,169,59,0.5)", blur: 36 }, cl((t - 114.88) / 0.7));
    g.save(); g.globalAlpha *= cl((t - 115.2) / 0.6);
    g.beginPath(); g.moveTo(X, 322); g.lineTo(X + 520 * (1 - Math.pow(1 - cl((t - 115.2) / 0.6), 2)), 322); g.strokeStyle = "rgba(242,169,59,0.6)"; g.lineWidth = 2; g.stroke();
    g.restore();
    FX.text(g, "MATHEMATICIAN  ·  LONDON", X, 362, { fam: "mono", size: 21, color: DIM, ls: 4, a: sm(115.4, 116.0, t) * 0.9 });
    // the quote from OpenAI
    const Q1 = ["“a machine designed to do", "arithmetic could one day", "compose music.”"];
    for (let i = 0; i < Q1.length; i++) {
      FX.ink(g, Q1[i], X, 442 + i * 56, { fam: "bask", italic: true, size: 46, color: "#EDE3CC" }, cl((t - 115.6 - i * 0.25) / 0.6));
    }
    FX.text(g, "— OpenAI, on the name", X, 600, { fam: "mono", size: 20, color: DIM, a: sm(116.6, 117.3, t) * 0.9 });

    // gears + punched cards (the Analytical Engine)
    const ga = sm(116.6, 117.6, t);
    if (ga > 0) {
      g.save(); g.globalAlpha *= ga;
      gear(g, 900, 742, 42, 14, t * 0.5, "rgba(196,146,80,0.85)");
      gear(g, 974, 768, 26, 10, -t * 0.8 + 0.3, "rgba(242,169,59,0.7)");
      // card strip running under the gears, right to left
      FX.text(g, "ANALYTICAL ENGINE  ·  1843", 1012, 738, { fam: "mono", size: 19, color: DIM, ls: 2, a: ga * 0.85 });
      FX.panel(g, 1012, 752, 818, 44, 8, "rgba(14,12,11,0.85)", "rgba(242,169,59,0.25)", 1.5);
      g.save(); FX.rr(g, 1012, 752, 818, 44, 8); g.clip();
      const off = (t * 46) % 62;
      for (let i = 0; i < 15; i++) {
        const x = 1012 + i * 62 - off;
        FX.rr(g, x + 4, 756, 54, 36, 4); g.fillStyle = "#E6D6B4"; g.fill();
        for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) {
          if (H((i * 17 + r * 5 + c * 3) * 7 + 1) > 0.5) { g.beginPath(); g.arc(x + 16 + c * 15, 765 + r * 15, 3.4, 0, TAU); g.fillStyle = "rgba(20,16,12,0.85)"; g.fill(); }
        }
      }
      g.restore();
      g.restore();
    }
    // staff + notes on bar 28
    const sa = sm(118.9, 119.5, t);
    if (sa > 0) {
      g.save(); g.globalAlpha *= sa;
      for (const y of STAFF) { g.beginPath(); g.moveTo(1060, y); g.lineTo(1830, y); g.strokeStyle = "rgba(242,169,59,0.34)"; g.lineWidth = 2; g.stroke(); }
      // a sweep of light across the staff on the downbeat
      const sw = cl((t - 119.13) / 2.6);
      FX.glow(g, 1060 + 770 * sw, 670, 150, "255,200,120", 0.30 * (1 - 0.4 * sw));
      g.restore();
      for (let i = 0; i < NOTES.length; i++) {
        const n = NOTES[i], k = cl((t - 119.13 - n.t) / 0.4);
        if (k <= 0) continue;
        const e = 1 - Math.pow(1 - k, 3);
        g.save(); g.translate(n.x, n.y); g.scale(0.6 + 0.4 * e, 0.6 + 0.4 * e); g.translate(-n.x, -n.y);
        FX.glow(g, n.x, n.y, 62, "255,200,120", 0.5 * e);
        note(g, n.x, n.y, 12, GH, e, n.up, -0.28);
        g.restore();
      }
    }
    FX.motes(g, t, 111, 34, 900, 480, 860, 430, "255,225,180", 0.34);
    FX.vignette(g);
  });

  // =====================================================================
  // s12  THE BRIEF → the skyline AI builds (bars 29–31: 123.38 → 136.13)
  // =====================================================================
  const TOWERS = [
    { x: 860, w: 112, sp: 0.44, st: 0.5 }, { x: 1012, w: 124, sp: 0.36, st: 0.0 }, { x: 1176, w: 108, sp: 0.48, st: 1.1 },
    { x: 1324, w: 128, sp: 0.40, st: 0.7 }, { x: 1492, w: 110, sp: 0.50, st: 1.6 }, { x: 1642, w: 122, sp: 0.38, st: 0.3 },
  ];
  push("s12", 122.8, 136.7, (t, g) => {
    bgFill(g, "#08070B");
    const FLOOR = 826, FH = 34;
    FX.glow(g, 1240, 560, 820, "140,95,50", 0.24);
    FX.glow(g, 260, 560, 520, "150,100,50", 0.20);
    // floor
    for (let i = 0; i < 8; i++) { g.beginPath(); g.moveTo(0, FLOOR + i * i * 4.6); g.lineTo(1920, FLOOR + i * i * 4.6); g.strokeStyle = `rgba(226,186,120,${0.07 - i * 0.008})`; g.lineWidth = 1.5; g.stroke(); }
    g.beginPath(); g.moveTo(0, FLOOR); g.lineTo(1920, FLOOR); g.strokeStyle = "rgba(242,169,59,0.3)"; g.lineWidth = 2.5; g.stroke();

    // ---- the engineer at the desk (left) ----
    const da = sm(122.9, 123.6, t);
    g.save(); g.globalAlpha *= da;
    // warm lamp cone from above
    FX.shaft(g, 190, 90, 80, 420, 760, 0.42, "255,205,140", 0.07);
    // desk
    g.fillStyle = "#0D0B0C"; g.beginPath(); g.moveTo(40, 690); g.lineTo(600, 690); g.lineTo(632, 712); g.lineTo(612, 780); g.lineTo(590, 780); g.lineTo(590, FLOOR); g.lineTo(562, FLOOR); g.lineTo(562, 780); g.lineTo(90, 780); g.lineTo(90, FLOOR); g.lineTo(62, FLOOR); g.lineTo(62, 780); g.lineTo(40, 780); g.closePath(); g.fill();
    g.fillStyle = "#191412"; FX.rr(g, 40, 690, 572, 16, 5); g.fill();
    g.strokeStyle = "rgba(242,169,59,0.35)"; g.lineWidth = 2; g.beginPath(); g.moveTo(44, 692); g.lineTo(610, 692); g.stroke();
    // screen glow on the desk
    FX.glow(g, 470, 640, 220, "255,190,110", 0.20);
    // monitor
    FX.rr(g, 392, 560, 210, 132, 10); g.fillStyle = "#0B0A0E"; g.fill(); g.strokeStyle = "rgba(160,140,110,0.55)"; g.lineWidth = 4; g.stroke();
    FX.rr(g, 402, 570, 190, 112, 6); g.fillStyle = `rgba(255,205,130,${0.16 + 0.05 * Math.sin(t * 1.6)})`; g.fill();
    FX.rr(g, 482, 692, 30, 22, 3); g.fillStyle = "#14110F"; g.fill();
    // the person: seated, facing right, lit from the monitor
    const ink = "#0A090C", rim = "rgba(255,200,120,0.42)";
    // chair
    g.fillStyle = "#0D0C10"; FX.rr(g, 118, 512, 34, 314, 12); g.fill(); FX.rr(g, 108, 620, 120, 26, 10); g.fill(); g.fillRect(150, 640, 16, 186);
    // torso
    g.beginPath(); g.moveTo(160, 760); g.bezierCurveTo(150, 660, 160, 580, 200, 556); g.bezierCurveTo(232, 540, 268, 556, 282, 600); g.bezierCurveTo(298, 650, 300, 720, 300, 760); g.closePath(); g.fillStyle = ink; g.fill();
    // head
    g.beginPath(); g.arc(276, 512, 40, 0, TAU); g.fillStyle = ink; g.fill();
    // hair
    g.beginPath(); g.arc(262, 506, 42, Math.PI * 0.55, Math.PI * 1.65); g.bezierCurveTo(286, 468, 310, 484, 312, 510); g.closePath(); g.fillStyle = ink; g.fill();
    // rim light: front edges
    g.strokeStyle = rim; g.lineWidth = 3.5; g.lineCap = "round";
    g.beginPath(); g.arc(276, 512, 40, -0.95, 0.5); g.stroke();
    g.beginPath(); g.moveTo(282, 600); g.bezierCurveTo(298, 650, 300, 720, 300, 760); g.stroke();
    // arm reaching to the keyboard
    g.strokeStyle = ink; g.lineWidth = 26; g.lineCap = "round";
    g.beginPath(); g.moveTo(252, 600); g.bezierCurveTo(300, 630, 356, 664, 420, 676); g.stroke();
    g.strokeStyle = rim; g.lineWidth = 3; g.beginPath(); g.moveTo(258, 588); g.bezierCurveTo(306, 618, 360, 652, 422, 664); g.stroke();
    // keyboard
    FX.rr(g, 406, 676, 156, 14, 4); g.fillStyle = "#1C1712"; g.fill();
    g.fillStyle = "rgba(255,205,130,0.55)"; for (let i = 0; i < 12; i++) g.fillRect(412 + i * 12.4, 679, 8, 4);
    // legs
    g.strokeStyle = ink; g.lineWidth = 30; g.beginPath(); g.moveTo(206, 752); g.bezierCurveTo(280, 742, 340, 748, 392, 770); g.lineTo(392, 826); g.stroke();
    g.restore();

    // ---- the BRIEF sheet ----
    const bk = cl((t - 123.38) / 0.55);
    if (bk > 0) {
      const e = 1 - Math.pow(1 - bk, 3);
      g.save(); g.globalAlpha *= e; g.translate(150 + (1 - e) * -30, 150 - (1 - e) * 10); g.rotate(-0.035);
      g.shadowColor = "rgba(0,0,0,0.55)"; g.shadowBlur = 36; g.shadowOffsetY = 14;
      FX.rr(g, 0, 0, 372, 250, 8); g.fillStyle = "#EDE1C9"; g.fill(); g.shadowColor = "transparent"; g.shadowBlur = 0;
      FX.text(g, "BRIEF", 28, 50, { fam: "mono", weight: 700, size: 26, color: "#2B2015", ls: 5 });
      FX.line(g, [[28, 68], [344, 68]], "rgba(43,32,21,0.5)", 2);
      const BL = ["goal: what to build", "tests: how to judge", "limits: never break"];
      for (let i = 0; i < BL.length; i++) {
        const show = Math.floor(cl((t - 123.6 - i * 0.42) / 0.42) * BL[i].length + 0.001);
        if (show > 0) FX.text(g, "▸ " + BL[i].slice(0, show), 26, 106 + i * 38, { fam: "mono", size: 22, color: "#33261A" });
      }
      // the "direction" seal
      const sk = cl((t - 125.2) / 0.35);
      if (sk > 0) {
        g.save(); g.translate(322, 212); g.rotate(-0.14); g.scale(1.5 - 0.5 * sk, 1.5 - 0.5 * sk); g.globalAlpha *= sk;
        FX.panel(g, -29, -29, 58, 58, 6, "rgba(194,59,42,0.92)", "rgba(246,235,221,0.85)", 2);
        FX.text(g, "向", 0, 2, { fam: "kai", weight: 900, size: 36, color: "#F6EBDD", align: "center", base: "middle" });
        g.restore();
      }
      g.restore();
    }

    // ---- light streams: brief → the skyline ----
    const stA = sm(124.2, 125.2, t);
    if (stA > 0) {
      for (let s = 0; s < 6; s++) {
        const sx = 520, sy = 300, ex = TOWERS[s].x + TOWERS[s].w / 2, ey = 600;
        const c1x = 720, c1y = 220 + s * 12, c2x = 760, c2y = 520 + s * 18;
        for (let j = 0; j < 9; j++) {
          const u = ((t * 0.5 + j / 9 + s * 0.11) % 1);
          const px = (1 - u) ** 3 * sx + 3 * (1 - u) ** 2 * u * c1x + 3 * (1 - u) * u * u * c2x + u ** 3 * ex;
          const py = (1 - u) ** 3 * sy + 3 * (1 - u) ** 2 * u * c1y + 3 * (1 - u) * u * u * c2y + u ** 3 * ey;
          g.fillStyle = `rgba(255,208,134,${(Math.sin(u * Math.PI) * 0.8 * stA).toFixed(3)})`;
          g.beginPath(); g.arc(px, py, 3.4, 0, TAU); g.fill();
        }
      }
    }

    // ---- the towers AI builds ----
    for (let i = 0; i < TOWERS.length; i++) {
      const tw = TOWERS[i];
      const start = 124.0 + tw.st, nF = Math.min(17, Math.floor((t - start) / tw.sp));
      // tower body silhouette
      g.fillStyle = "rgba(14,12,13,0.85)";
      g.fillRect(tw.x - 8, FLOOR - 17 * FH, tw.w + 16, 17 * FH);
      for (let j = 0; j < nF; j++) {
        const yy = FLOOR - (j + 1) * FH + 4;
        const newest = j === nF - 1 && (t - start) % tw.sp < 0.16;
        const b = 0.36 + 0.34 * H(i * 31 + j * 7 + 3);
        FX.rr(g, tw.x, yy, tw.w, 26, 5);
        g.fillStyle = newest ? "rgba(255,236,196,0.98)" : `rgba(242,169,59,${b.toFixed(3)})`; g.fill();
        // windows
        for (let q = 0; q < 4; q++) {
          if (H(i * 97 + j * 13 + q * 5 + 11) > 0.42) {
            g.fillStyle = newest ? "rgba(70,40,10,0.8)" : "rgba(12,10,10,0.62)";
            g.fillRect(tw.x + 12 + q * 25, yy + 8, 12, 10);
          }
        }
      }
      if (nF > 0) {
        const topY = FLOOR - nF * FH + 17;
        FX.glow(g, tw.x + tw.w / 2, topY, 110, "255,200,120", 0.42);
        // crane light on the roof
        g.fillStyle = GH; g.fillRect(tw.x + tw.w / 2 - 3, topY - 24, 6, 24);
      }
    }
    FX.text(g, "DIRECTION  /  方向", 96, 96, { fam: "mono", size: 22, color: DIM, ls: 4, a: da * 0.85 });
    FX.text(g, "2,130 词  →  375,000 行", 1824, 108, { fam: "mono", weight: 700, size: 26, color: GH, align: "right", ls: 2, a: sm(128.2, 129.0, t) * 0.9 });
    FX.motes(g, t, 121, 34, 1150, 500, 900, 420, "255,220,170", 0.3);
    FX.vignette(g);
  });

  // =====================================================================
  // s13  THE PROMPT (bar 32: 136.13 → 140.38) — "你想去做什么？"
  // =====================================================================
  const SUGGEST = ["一个游戏", "一颗芯片", "一首曲子"];
  push("s13", 135.6, 141.0, (t, g) => {
    bgFill(g, "#08070B");
    FX.glow(g, 960, 520, 900, "150,100,50", 0.24 + 0.04 * Math.sin(t * 1.5));
    FX.glow(g, 960, 520, 380, "255,190,110", 0.10);
    // faint floor grid
    for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(0, 820 + i * i * 3.8); g.lineTo(1920, 820 + i * i * 3.8); g.strokeStyle = `rgba(226,186,120,${0.05 - i * 0.005})`; g.lineWidth = 1.5; g.stroke(); }
    FX.shaft(g, 120, -120, 140, 520, 1250, -0.38, "255,205,140", 0.045);
    FX.shaft(g, 1800, -120, 140, 520, 1250, 0.38, "255,205,140", 0.045);

    const ik = K.out(136.13, 137.0, t), iy = 500 + (1 - ik) * 40;
    g.save(); g.globalAlpha *= cl((t - 135.9) / 0.5);
    FX.text(g, "PROMPT", 372, iy - 118, { fam: "mono", weight: 700, size: 24, color: G, ls: 5 });
    FX.glow(g, 960, iy, 620, "255,190,110", 0.14 * ik);
    FX.panel(g, 320, iy - 85, 1280, 170, 85, "rgba(16,13,11,0.92)", "rgba(242,169,59,0.85)", 3);
    FX.panel(g, 334, iy - 71, 1252, 142, 71, null, "rgba(242,169,59,0.18)", 1.5);
    // spark icon
    FX.glow(g, 424, iy, 46, "255,200,120", 0.45);
    g.save(); g.translate(424, iy); g.rotate(t * 0.4);
    for (let i = 0; i < 4; i++) { g.rotate(Math.PI / 2); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(6, -12, 0, -24); g.quadraticCurveTo(-6, -12, 0, 0); g.fillStyle = GH; g.fill(); }
    g.restore();
    // typed text
    const FULL = "我想做";
    const show = Math.min(FULL.length, Math.floor(cl((t - 136.55) / 1.5) * FULL.length + 0.001));
    const tx = 486, ty = iy + 22;
    if (show > 0) FX.text(g, FULL.slice(0, show), tx, ty, { fam: "song", weight: 700, size: 66, color: GH, shadow: "rgba(242,169,59,0.45)", blur: 18 });
    // the cursor blinks while the prompt is open; after the typed word it waits
    const blink = (Math.sin(t * 7.4) > -0.2) ? 1 : 0.15;
    const cxT = tx + show * 68 + 10;
    if (t > 136.4) { g.fillStyle = `rgba(255,236,196,${0.95 * blink})`; g.fillRect(cxT, iy - 32, 5, 64); }
    if (show >= FULL.length) {
      const qa = sm(138.2, 138.6, t) * 0.6;
      FX.text(g, "……", cxT + 22, ty, { fam: "song", weight: 400, size: 60, color: DIM, a: qa });
    }
    // suggestion chips
    for (let i = 0; i < SUGGEST.length; i++) {
      const k = cl((t - 137.9 - i * 0.22) / 0.45);
      if (k <= 0) continue;
      const e = 1 - Math.pow(1 - k, 3), x = 960 + (i - 1) * 290, y = iy + 170 + (1 - e) * 18;
      g.save(); g.globalAlpha *= e;
      FX.panel(g, x - 118, y - 34, 236, 68, 34, "rgba(16,13,11,0.7)", "rgba(242,169,59,0.42)", 2);
      FX.text(g, SUGGEST[i], x, y + 2, { fam: "song", weight: 400, size: 32, color: FG, align: "center", ls: 2 });
      g.restore();
    }
    g.restore();
    FX.motes(g, t, 131, 30, 960, 500, 900, 420, "255,225,180", 0.3);
    FX.vignette(g);
  });

  // =====================================================================
  // s14  BACK TO THE DOOR → 金句 → the chat (bars 33–36: 140.38 → 157.39)
  // =====================================================================
  const DUST2 = (() => { const R = VZ.rng(404); return Array.from({ length: 44 }, () => ({ x: R() * 1920, y: R() * 1080, r: 1 + R() * 2.4, ph: R() * 6.28, sp: 0.004 + R() * 0.01 })); })();
  push("s14", 139.8, 158.0, (t, g) => {
    bgFill(g, "#07070B");
    const open = K.out(144.63, 145.9, t);              // the vault door swings open on bar 34
    const FOCUS = K.io(152.55, 153.25, t);             // push in to the chat on bar 36
    const doorA = (1 - sm(148.5, 149.6, t) * 0.84) * (1 - sm(152.35, 153.15, t)); // recedes on the 金句, gone for the chat
    const dx = 700 * sm(148.6, 149.8, t);
    if (FOCUS > 0) {
      FX.glow(g, 1430, 468, 760, "150,100,50", 0.26 * FOCUS);
      FX.glow(g, 1430, 468, 360, "255,190,110", 0.10 * FOCUS);
    }

    // ---------------- the vault door (callback to the hook) ----------------
    g.save();
    g.globalAlpha *= doorA;
    g.translate(dx, 456);
    const cx = 960, cy = 0, R = 188;
    FX.glow(g, cx, cy, 760, "150,100,50", 0.24 + 0.30 * open);
    if (open > 0) FX.glow(g, cx, cy, 520, "255,205,130", 0.42 * open);
    // housing
    g.beginPath(); g.arc(cx, cy, R + 36, 0, TAU); g.fillStyle = "#0E0D14"; g.fill();
    g.lineWidth = 16; g.strokeStyle = "#2A2633"; g.stroke();
    g.beginPath(); g.arc(cx, cy, R + 13, 0, TAU); g.lineWidth = 10; g.strokeStyle = FX.goldStroke(g, cx - R, cy - R, cx + R, cy + R); g.stroke();
    K.ticks(g, cx, cy, R + 62, 60, 9, 0.4, t * 0.02);
    // red preparedness arc
    const wk = sm(140.7, 141.5, t) * (1 - 0.6 * sm(144.63, 145.4, t));
    if (wk > 0) {
      g.save(); g.globalAlpha *= wk * (0.7 + 0.3 * Math.sin(t * 4));
      for (let k = 0; k < 16; k++) { const a = k * TAU / 16 + t * 0.2; g.beginPath(); g.arc(cx, cy, R + 94, a, a + 0.24); g.strokeStyle = "rgba(217,72,59,0.85)"; g.lineWidth = 5; g.stroke(); }
      g.restore();
    }
    // what is behind the door: the lit interior
    if (open > 0) {
      g.save(); g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.clip();
      const ig = g.createRadialGradient(cx, cy - 20, 20, cx, cy, R);
      ig.addColorStop(0, "#FFF7E4"); ig.addColorStop(0.55, "#FFD28A"); ig.addColorStop(1, "#E98F2E");
      g.fillStyle = ig; g.fillRect(cx - R, cy - R, 2 * R, 2 * R);
      // light rays inside the opening
      g.translate(cx, cy); g.rotate(t * 0.08);
      for (let i = 0; i < 18; i++) { const a = i * TAU / 18; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a - 0.03) * R * 1.4, Math.sin(a - 0.03) * R * 1.4); g.lineTo(Math.cos(a + 0.03) * R * 1.4, Math.sin(a + 0.03) * R * 1.4); g.closePath(); g.fillStyle = "rgba(255,255,240,0.22)"; g.fill(); }
      g.restore();
    } else {
      // closed: the door disc with porthole and the glowing die inside
      const dg = g.createRadialGradient(cx - 70, cy - 80, 20, cx, cy, R);
      dg.addColorStop(0, "#262131"); dg.addColorStop(0.7, "#15131C"); dg.addColorStop(1, "#0A0910");
      g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.fillStyle = dg; g.fill(); g.strokeStyle = "rgba(226,186,120,0.4)"; g.lineWidth = 3; g.stroke();
      for (let r = 70; r < R; r += 38) { g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.strokeStyle = "rgba(226,186,120,0.07)"; g.lineWidth = 1.5; g.stroke(); }
      const pulse = 0.5 + 0.5 * Math.sin(t * 1.5);
      FX.glow(g, cx, cy, 180, "255,180,90", 0.30 + 0.2 * pulse);
      g.beginPath(); g.arc(cx, cy, 88, 0, TAU); g.fillStyle = "#07060A"; g.fill();
      g.save(); g.beginPath(); g.arc(cx, cy, 84, 0, TAU); g.clip(); FX.die(g, cx, cy, 108, 0.99, t, { n: 5 }); FX.glow(g, cx, cy, 90, "255,200,110", 0.2 + 0.15 * pulse); g.restore();
      g.beginPath(); g.arc(cx, cy, 88, 0, TAU); g.lineWidth = 9; g.strokeStyle = FX.goldStroke(g, cx - 90, cy - 90, cx + 90, cy + 90); g.stroke();
      // seam glow
      g.save(); g.strokeStyle = "rgba(255,228,165,0.65)"; g.lineWidth = 4; g.shadowColor = "rgba(242,169,59,0.9)"; g.shadowBlur = 22;
      g.beginPath(); g.moveTo(cx, cy - R - 34); g.lineTo(cx, cy - 88); g.stroke(); g.beginPath(); g.moveTo(cx, cy + 88); g.lineTo(cx, cy + R + 34); g.stroke();
      g.restore();
    }
    // the door leaf swinging open (hinged on the right edge)
    if (open > 0 && open < 1) {
      const ang = open * 1.9, rx = Math.cos(ang) * R, hinge = cx + R;
      g.save(); g.beginPath(); g.ellipse(hinge - rx, cy, Math.max(2, Math.abs(rx)), R, 0, 0, TAU);
      g.fillStyle = "rgba(20,18,26,0.92)"; g.fill(); g.strokeStyle = "rgba(226,186,120,0.6)"; g.lineWidth = 3; g.stroke(); g.restore();
    }
    g.restore();

    // ---------------- the chip flies out toward the phone ----------------
    const fly = K.io(145.4, 147.4, t);
    if (t >= 145.4 && t < 148.6) {
      const fx = 960 + 420 * fly, fy = 456, fs = 108 + 46 * fly;
      FX.glow(g, fx, fy, 200, "255,190,100", 0.5);
      FX.die(g, fx, fy, fs, 0.99, t, { n: 5 });
    }

    // ---------------- bar 35 (148.89): 少数人 → 你的模型 ----------------
    const fewA = sm(148.7, 149.5, t) * (1 - 0.0 * FOCUS);
    if (fewA > 0) {
      // three small phones on the left: the few
      for (let i = 0; i < 3; i++) {
        const k = cl((t - 148.75 - i * 0.1) / 0.5); if (k <= 0) continue;
        const e = 1 - Math.pow(1 - k, 3), x = 268 + i * 178, y = 468;
        phone(g, x, y + (1 - e) * 24, 0.52, t, { a: e * (0.55 + 0.45 * (1 - FOCUS)), scr: 0.62 + 0.1 * Math.sin(t * 2 + i), pulse: 0.22 * e, notch: false });
        // light thread to the big phone
        for (let j = 0; j < 7; j++) {
          const u = ((t * 0.55 + j / 7 + i * 0.13) % 1);
          const x0 = x + 80, y0 = y, x1 = 1250, y1 = 468, mx = (x0 + x1) / 2;
          const px = (1 - u) * (1 - u) * x0 + 2 * (1 - u) * u * mx + u * u * x1, py = y0 + (y1 - y0) * u - Math.sin(u * Math.PI) * 46;
          g.fillStyle = `rgba(255,206,130,${(Math.sin(u * Math.PI) * 0.8 * fewA).toFixed(3)})`;
          g.beginPath(); g.arc(px, py, 3.2, 0, TAU); g.fill();
        }
      }
      FX.text(g, "TODAY", 446, 802, { fam: "mono", size: 22, color: DIM, align: "center", ls: 5, a: fewA * 0.8 });
      FX.text(g, "TOMORROW ·  EVERYONE", 1430, 802, { fam: "mono", size: 22, color: DIM, align: "center", ls: 5, a: fewA * (1 - FOCUS) * 0.8 });
    }
    // the many, faint in the background
    for (let i = 0; i < 38; i++) {
      const k = sm(149.3 + (i % 9) * 0.22, 150.2 + (i % 9) * 0.22, t) * (1 - 0.8 * FOCUS);
      if (k <= 0) continue;
      const x = 110 + H(i * 17 + 1) * 380 + (H(i * 7 + 3) > 0.5 ? 1440 - H(i * 7 + 3) * 260 : 0);
      const y = 120 + H(i * 31 + 5) * 760;
      if (x > 780 && x < 1560 && y > 170 && y < 800) continue;
      g.save(); g.globalAlpha *= k * 0.38;
      FX.rr(g, x, y, 20, 38, 5); g.fillStyle = "rgba(255,214,150,0.8)"; g.fill();
      g.restore();
    }

    // ---------------- the big phone: the gift arrives, then the chat ----------------
    const pk = K.out(148.6, 149.8, t);
    if (pk > 0) {
      const px = 1430 + (960 - 1430) * FOCUS, py = 468, ps = 1.02 + 0.08 * FOCUS;
      const arrive = cl((t - 148.5) / 0.5);
      const scrBase = 0.35 + 0.65 * sm(148.75, 149.8, t);
      const chat = t > 152.6;
      phone(g, px, py, ps, t, {
        scr: chat ? 0 : scrBase, pulse: 0.3 + 0.35 * (1 - FOCUS) + 0.06 * Math.sin(t * 1.6),
        draw: (c) => {
          if (!chat) {
            FX.glow(c, 0, 0, 200, "255,235,200", 0.25 * arrive);
            FX.ink(c, "GPT-Ada", 0, 4, { fam: "kai", weight: 900, size: 58, color: "#F8EFDC", align: "center", shadow: "rgba(255,220,160,0.8)", blur: 18 }, cl((t - 149.1) / 0.6));
            FX.text(c, "正在来到你身边", 0, 48, { fam: "song", size: 24, color: "rgba(60,40,18,0.85)", align: "center", ls: 2, a: cl((t - 149.5) / 0.6) });
          } else {
            // chat screen (units: -134..134 x, -274..274 y)
            c.fillStyle = "#0B0A10"; c.fillRect(-140, -280, 280, 560);
            // header
            c.fillStyle = "rgba(255,255,255,0.05)"; c.fillRect(-140, -280, 280, 96);
            FX.glow(c, -78, -228, 40, "255,190,110", 0.6);
            c.beginPath(); c.arc(-78, -228, 15, 0, TAU); c.fillStyle = "rgba(242,169,59,0.95)"; c.fill();
            FX.text(c, "GPT-Ada", -52, -218, { fam: "song", weight: 700, size: 26, color: FG });
            FX.text(c, "在线", -52, -196, { fam: "song", size: 16, color: DIM });
            // user bubble: 在吗？
            const u1 = cl((t - 153.35) / 0.35);
            if (u1 > 0) {
              const e = 1 - Math.pow(1 - u1, 3);
              c.save(); c.translate(132, -120); c.scale(0.85 + 0.15 * e, 0.85 + 0.15 * e); c.translate(-132, 120); c.globalAlpha *= e;
              FX.rr(c, 6, -152, 126, 68, 24); c.fillStyle = "rgba(242,169,59,0.94)"; c.fill();
              FX.text(c, "在吗？", 69, -106, { fam: "song", weight: 700, size: 30, color: "#1B1208", align: "center" });
              c.restore();
            }
            // typing dots
            const ty = win(154.2, 154.45, 155.05, 155.25, t);
            if (ty > 0) {
              c.save(); c.globalAlpha *= ty;
              FX.rr(c, -126, 26, 96, 56, 22); c.fillStyle = "rgba(255,255,255,0.10)"; c.fill();
              for (let i = 0; i < 3; i++) {
                const b = 0.35 + 0.65 * Math.max(0, Math.sin(t * 7 - i * 0.9));
                c.beginPath(); c.arc(-100 + i * 22, 54, 6, 0, TAU); c.fillStyle = `rgba(236,229,214,${(0.35 + 0.65 * b).toFixed(3)})`; c.fill();
              }
              c.restore();
            }
            // reply: 在。
            const u2 = cl((t - 155.25) / 0.4);
            if (u2 > 0) {
              const e = 1 - Math.pow(1 - u2, 3);
              c.save(); c.globalAlpha *= e; c.translate(0, (1 - e) * 10);
              FX.glow(c, -92, 112, 90, "255,190,110", 0.35);
              FX.rr(c, -126, 78, 98, 68, 24); c.fillStyle = "rgba(255,222,164,0.96)"; c.fill();
              FX.text(c, "在。", -77, 124, { fam: "song", weight: 900, size: 32, color: "#1E1408", align: "center" });
              c.restore();
            }
            // input bar
            FX.panel(c, -118, 208, 236, 48, 24, "rgba(255,255,255,0.06)", "rgba(242,169,59,0.3)", 1.5);
            FX.text(c, "发消息…", -100, 239, { fam: "song", size: 20, color: DIM });
            const bl = (Math.sin(t * 6) > 0) ? 1 : 0.2;
            c.fillStyle = `rgba(242,169,59,${bl})`; c.fillRect(104, 220, 4, 24);
          }
        },
        notch: !chat,
      });
      // flash when the chip lands
      const fl = win(148.5, 148.8, 149.0, 149.9, t);
      if (fl > 0) FX.glow(g, px, py, 560, "255,225,170", 0.5 * fl);
    }
    if (t < 149.2) {
      FX.text(g, "回到开头  /  BACK TO THE DOOR", 96, 96, { fam: "mono", size: 22, color: DIM, ls: 4, a: sm(140.1, 140.8, t) * (1 - sm(148.3, 148.9, t)) * 0.9 });
      FX.text(g, "PREPAREDNESS:  CRITICAL", 96, 138, { fam: "mono", weight: 700, size: 22, color: RED, ls: 4, a: sm(140.7, 141.5, t) * (1 - sm(144.6, 145.3, t)) * 0.95 });
    }
    // dust
    for (const d of DUST2) {
      const y = ((d.y - t * 60 * d.sp * 10) % 1080 + 1080) % 1080;
      g.fillStyle = `rgba(255,220,170,${(0.10 + 0.18 * Math.sin(t * 1.3 + d.ph) * Math.sin(t * 1.3 + d.ph)).toFixed(3)})`;
      g.beginPath(); g.arc(d.x + Math.sin(t * 0.3 + d.ph) * 14, y, d.r, 0, TAU); g.fill();
    }
    FX.vignette(g);
  });

  // =====================================================================
  // s15  END CARD (bar 37 = 157.39 → 161) — stays lit to the last frame
  // =====================================================================
  push("s15", 156.8, 161.0, (t, g) => {
    bgFill(g);
    const B = 157.36;
    const pulse = 0.5 + 0.5 * Math.sin(t * 1.2);
    FX.glow(g, 960, 350, 800, "150,100,50", 0.28 + 0.04 * pulse);
    FX.glow(g, 960, 350, 380, "255,190,110", 0.12 + 0.05 * pulse);
    FX.shaft(g, 120, -120, 140, 520, 1300, -0.38, "255,205,140", 0.045);
    FX.shaft(g, 1800, -120, 140, 520, 1300, 0.38, "255,205,140", 0.045);
    K.ticks(g, 960, 350, 470, 60, 9, 0.26 * sm(B, B + 0.8, t), t * 0.03);
    g.beginPath(); g.arc(960, 350, 430, 0, TAU); g.strokeStyle = "rgba(226,186,120,0.14)"; g.lineWidth = 2; g.stroke();
    FX.text(g, "VIBE 知识大赏  ·  OPENAI  VOYAGER", 960, 172, { fam: "mono", size: 25, color: DIM, align: "center", ls: 6, a: sm(B + 0.1, B + 0.7, t) * 0.95 });
    FX.ink(g, "GPT-Ada", 960, 372, { fam: "kai", weight: 900, size: 176, color: "#F8EFDC", align: "center", shadow: "rgba(242,169,59,0.55)", blur: 44 }, cl((t - B) / 0.7));
    FX.ink(g, "被锁起来的最强模型", 960, 462, { fam: "song", weight: 700, size: 58, color: FG, align: "center", ls: 10 }, cl((t - B - 0.35) / 0.7));
    FX.ink(g, "THE MODEL BEHIND THE DOOR", 960, 518, { fam: "bask", size: 24, color: DIM, align: "center", ls: 10 }, cl((t - B - 0.6) / 0.7));
    const lk = cl((t - B - 0.7) / 0.6);
    g.save(); g.globalAlpha *= lk; FX.line(g, [[760, 558], [760 + 400 * lk, 558]], "rgba(242,169,59,0.55)", 2); g.restore();
    FX.ink(g, "致每一个，被 AI 推着往前跑的人。", 960, 636, { fam: "song", weight: 400, size: 44, color: FG, align: "center", ls: 3 }, cl((t - B - 0.85) / 0.7));
    // comment prompt
    const bk = cl((t - B - 1.25) / 0.55);
    if (bk > 0) {
      const e = 1 - Math.pow(1 - bk, 3);
      g.save(); g.globalAlpha *= e; g.translate(960, 742); g.scale(0.96 + 0.04 * e, 0.96 + 0.04 * e);
      FX.glow(g, 0, 0, 560, "255,190,110", 0.16 + 0.04 * pulse);
      FX.panel(g, -520, -58, 1040, 116, 58, "rgba(242,169,59,0.10)", "rgba(242,169,59,0.85)", 2.5);
      FX.text(g, "最强模型被锁起来，该不该？", 0, -12, { fam: "song", weight: 700, size: 44, color: GH, align: "center", ls: 2 });
      FX.text(g, "评论区，打「该」或「不该」", 0, 34, { fam: "song", weight: 400, size: 30, color: FG, align: "center", ls: 3, a: 0.9 });
      g.restore();
    }
    FX.text(g, "来源：OpenAI Voyager 公告（2026-12-21）· GPT-Ada 系统卡 · SemiAnalysis GDPx", 960, 1000, { fam: "song", size: 23, color: MUT, align: "center", ls: 1, a: sm(B + 1.5, B + 2.1, t) * 0.95 });
    FX.text(g, "画面为程序化示意，数据以官方发布为准", 960, 1036, { fam: "song", size: 23, color: MUT, align: "center", ls: 1, a: sm(B + 1.6, B + 2.2, t) * 0.95 });
    FX.motes(g, t, 141, 40, 960, 460, 880, 430, "255,225,180", 0.34);
    FX.vignette(g);
  });
})();
