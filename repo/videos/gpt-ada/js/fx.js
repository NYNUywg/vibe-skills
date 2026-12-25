/* Drawing helpers for the GPT-Ada episode (canvas 2D, deterministic in t). */
(function () {
  const FX = (window.FX = {});
  FX.C = {
    G: "#F2A93B", GH: "#FFE6B4", FG: "#EFE7D6", COOL: "#9FB9C9", RED: "#D9483B",
    DIM: "#9A9488", MUT: "#5F5B53", BG: "#07070B", STEEL: "#181720", WARM: "#B9865A",
  };
  const TAU = Math.PI * 2;

  FX.rr = function (g, x, y, w, h, r) {
    r = Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2);
    g.beginPath();
    g.moveTo(x + r, y); g.lineTo(x + w - r, y); g.quadraticCurveTo(x + w, y, x + w, y + r);
    g.lineTo(x + w, y + h - r); g.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    g.lineTo(x + r, y + h); g.quadraticCurveTo(x, y + h, x, y + h - r);
    g.lineTo(x, y + r); g.quadraticCurveTo(x, y, x + r, y); g.closePath();
  };

  FX.glow = function (g, x, y, r, rgb, a) {
    if (a <= 0 || r <= 0) return;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, `rgba(${rgb},${a})`); gr.addColorStop(0.45, `rgba(${rgb},${a * 0.38})`); gr.addColorStop(1, `rgba(${rgb},0)`);
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
  };

  FX.line = function (g, pts, color, w) {
    if (pts.length < 2) return;
    g.beginPath(); g.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
    g.strokeStyle = color; g.lineWidth = w; g.lineCap = "round"; g.lineJoin = "round"; g.stroke();
  };

  FX.goldStroke = function (g, x0, y0, x1, y1) {
    const gr = g.createLinearGradient(x0, y0, x1, y1);
    gr.addColorStop(0, "rgba(255,214,150,0.95)"); gr.addColorStop(0.5, "rgba(196,146,80,0.9)"); gr.addColorStop(1, "rgba(96,64,32,0.85)");
    return gr;
  };

  FX.text = function (g, str, x, y, o) {
    o = o || {};
    const fam = { song: '"Songti SC", serif', kai: '"Kaiti SC", serif', mono: '"IBM Plex Mono", monospace', bask: 'Baskerville, serif' }[o.fam || "song"];
    g.save();
    g.font = `${o.italic ? "italic " : ""}${o.weight || 400} ${o.size || 26}px ${fam}`;
    g.textAlign = o.align || "left"; g.textBaseline = o.base || "alphabetic";
    g.letterSpacing = (o.ls || 0) + "px";
    g.fillStyle = o.color || FX.C.FG;
    if (o.shadow) { g.shadowColor = o.shadow; g.shadowBlur = o.blur || 18; }
    g.globalAlpha *= (o.a === undefined ? 1 : o.a);
    g.fillText(str, x, y);
    g.restore();
  };

  /* message in with blur + settle: k 0..1 */
  FX.ink = function (g, str, x, y, o, k) {
    if (k <= 0) return;
    const p = Math.min(1, k), e = 1 - Math.pow(1 - p, 3);
    g.save();
    g.filter = `blur(${((1 - e) * 16).toFixed(2)}px)`;
    FX.text(g, str, x, y, Object.assign({}, o, { a: (o.a === undefined ? 1 : o.a) * e }));
    g.restore();
  };

  FX.grainNoise = function (g, t, seed) { /* placeholder for canvas-level texture (DOM #grain handles it) */ };

  /* radial dust motes */
  FX.motes = function (g, t, seed, n, cx, cy, rx, ry, color, a) {
    const R = VZ.rng(seed);
    for (let i = 0; i < n; i++) {
      const x0 = R(), y0 = R(), sp = R(), ph = R() * TAU, r = 1 + R() * 2.6;
      const x = cx + (x0 * 2 - 1) * rx + Math.sin(t * 0.2 + ph) * 18;
      const y = cy + (((y0 - t * 0.012 * (0.4 + sp)) % 1 + 1) % 1 * 2 - 1) * ry;
      const al = a * (0.35 + 0.65 * R()) * (0.6 + 0.4 * Math.sin(t * 0.9 + ph));
      g.fillStyle = `rgba(${color},${al.toFixed(3)})`; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
    }
  };

  /* soft light shaft */
  FX.shaft = function (g, x, y, w0, w1, len, ang, rgb, a) {
    g.save(); g.translate(x, y); g.rotate(ang);
    const gr = g.createLinearGradient(0, 0, 0, len);
    gr.addColorStop(0, `rgba(${rgb},${a})`); gr.addColorStop(1, `rgba(${rgb},0)`);
    g.fillStyle = gr; g.beginPath(); g.moveTo(-w0 / 2, 0); g.lineTo(w0 / 2, 0); g.lineTo(w1 / 2, len); g.lineTo(-w1 / 2, len); g.closePath(); g.fill();
    g.restore();
  };

  /* glowing rounded pill (glass) */
  FX.panel = function (g, x, y, w, h, r, fill, stroke, sw) {
    FX.rr(g, x, y, w, h, r);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (stroke) { g.strokeStyle = stroke; g.lineWidth = sw || 2; g.stroke(); }
  };

  /* CPU die icon: n x n cells, lit 0..1, size s, centered */
  FX.die = function (g, cx, cy, s, lit, t, o) {
    o = o || {};
    const n = o.n || 7, pad = s * 0.07, cell = (s - 2 * pad) / n;
    g.save();
    // pins
    const pinL = s * 0.09, step = s / 11;
    g.strokeStyle = "rgba(242,169,59,0.55)"; g.lineWidth = Math.max(2, s * 0.012);
    for (let i = 0; i < 11; i++) {
      const p = -s / 2 + s * 0.08 + i * (s * 0.84 / 10);
      g.beginPath(); g.moveTo(cx + p, cy - s / 2); g.lineTo(cx + p, cy - s / 2 - pinL); g.stroke();
      g.beginPath(); g.moveTo(cx + p, cy + s / 2); g.lineTo(cx + p, cy + s / 2 + pinL); g.stroke();
      g.beginPath(); g.moveTo(cx - s / 2, cy + p); g.lineTo(cx - s / 2 - pinL, cy + p); g.stroke();
      g.beginPath(); g.moveTo(cx + s / 2, cy + p); g.lineTo(cx + s / 2 + pinL, cy + p); g.stroke();
    }
    // body
    FX.rr(g, cx - s / 2, cy - s / 2, s, s, s * 0.05);
    g.fillStyle = "rgba(16,13,10,0.92)"; g.fill();
    g.strokeStyle = "rgba(255,212,140,0.85)"; g.lineWidth = Math.max(3, s * 0.018); g.stroke();
    // cells
    const cells = n * n, shown = lit * cells;
    for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) {
      const idx = r * n + c, x = cx - s / 2 + pad + c * cell, y = cy - s / 2 + pad + r * cell;
      const grow = VZ.clamp01(shown - idx);
      const cellA = o.cellA === undefined ? 1 : o.cellA;
      FX.rr(g, x + cell * 0.1, y + cell * 0.1, cell * 0.8, cell * 0.8, cell * 0.1);
      if (grow > 0.01) {
        const flick = 0.72 + 0.28 * Math.sin(t * 3 + idx * 1.7);
        const hot = ((r * 3 + c) % 5 === 0);
        g.fillStyle = hot ? `rgba(255,200,120,${0.95 * grow * cellA})` : `rgba(242,169,59,${(0.55 + 0.35 * flick) * grow * cellA})`;
        g.fill();
      } else {
        g.strokeStyle = "rgba(242,169,59,0.22)"; g.lineWidth = 1.5; g.stroke();
      }
    }
    g.restore();
  };

  FX.vignette = function (g) {
    const gr = g.createRadialGradient(960, 500, 380, 960, 520, 1250);
    gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,0.62)");
    g.fillStyle = gr; g.fillRect(0, 0, 1920, 1080);
  };
})();
