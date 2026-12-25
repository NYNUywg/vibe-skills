/* Assemble the film on one paused timeline: shared sky, scene layers, handoffs, narration, grain.
   index.html registers the returned timeline as window.__timelines["main"]. */
window.VZ_BUILD = function () {
  const tl = gsap.timeline({ paused: true });
  const $ = id => document.getElementById(id);
  const LEN = +$("root").dataset.duration;

  VZ.paintSky($("sky"), 2026, { count: 700 });
  tl.fromTo($("bg"), { y: 0 }, { y: -18, duration: LEN, ease: "none" }, 0);

  const built = {};
  window.SCENES.forEach(sc => { built[sc.id] = sc.build(tl, $("scenes")); });
  const el = id => built[id].el;
  const G = VZ.G;

  // open out of black (short: no slow open)
  tl.fromTo(el("s01"), { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.35, ease: "power1.out" }, 0);
  // hook → title: the hook's light floods the frame, the title surfaces from it on bar 4
  tl.fromTo($("bloom"), { opacity: 0, scale: 0.55 }, { opacity: 0.92, scale: 1, duration: 0.9, ease: "power2.in" }, G.bar(4) - 1.9);
  tl.fromTo($("bloom"), { opacity: 0.92, scale: 1 }, { opacity: 0, scale: 1.25, duration: 1.4, ease: "power1.out", immediateRender: false }, G.bar(4) - 1.0);
  tl.fromTo(el("s01"), { autoAlpha: 1 }, { autoAlpha: 0, duration: 0.3, ease: "none", immediateRender: false }, G.bar(4) - 1.15);
  tl.fromTo(el("s02"), { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.5, ease: "power1.out", immediateRender: false }, G.bar(4) - 1.2);

  // scene handoffs, each centred on a downbeat
  VZ.xfade(tl, el("s02"), el("s03"), G.bar(5), { d: 1.0 });
  VZ.xfade(tl, el("s03"), el("s04"), G.bar(7), { d: 1.0 });
  VZ.xfade(tl, el("s04"), el("s05"), G.bar(11), { d: 1.0 });
  VZ.xfade(tl, el("s05"), el("s06"), G.bar(15), { d: 1.0 });
  VZ.xfade(tl, el("s06"), el("s07"), G.bar(17), { d: 1.0 });
  VZ.xfade(tl, el("s07"), el("s08"), G.bar(18), { d: 1.6, blur: 20 });
  VZ.xfade(tl, el("s08"), el("s09"), G.bar(22), { d: 1.0, blur: 18 });
  if (built["s10"]) {
    VZ.xfade(tl, el("s09"), el("s10"), G.bar(25), { d: 1.0 });
    VZ.xfade(tl, el("s10"), el("s11"), G.bar(27), { d: 1.0 });
    VZ.xfade(tl, el("s11"), el("s12"), G.bar(29), { d: 1.0 });
    VZ.xfade(tl, el("s12"), el("s13"), G.bar(32), { d: 1.0 });
    VZ.xfade(tl, el("s13"), el("s14"), G.bar(33), { d: 1.0 });
    VZ.xfade(tl, el("s14"), el("s15"), G.bar(37), { d: 1.0, blur: 18 });
  }

  VZ.narrate(tl, $("narr-layer"), window.NARRATION);

  /* vz:drop-flash */
  // 爆点: the BGM's drop and the film's twist share this bar. Light before sound: the flash ramps up over
  // the 0.10 s before the downbeat, peaks on it, and decays over 0.55 s while the picture bursts.
  tl.fromTo($("flash"), { opacity: 0 }, { opacity: 0.72, duration: 0.10, ease: "power2.in" }, G.bar(22) - 0.10);
  tl.fromTo($("flash"), { opacity: 0.72 }, { opacity: 0, duration: 0.55, ease: "power2.out", immediateRender: false }, G.bar(22));
  /* /vz:drop-flash */
  // living grain: the noise tile jumps 12 times a second, seeded
  const grain = $("grain"), g = { t: 0 };
  const hash = n => { n = (n * 374761393) ^ (n >> 13); n = Math.imul(n, 1274126177); return ((n ^ (n >> 16)) & 0x7fffffff) / 0x7fffffff; };
  tl.fromTo(g, { t: 0 }, { t: LEN, duration: LEN, ease: "none", onUpdate: () => {
    const k = Math.floor(g.t * 12);
    grain.style.transform = `translate(${Math.floor(hash(k) * 256)}px, ${Math.floor(hash(k + 7919) * 256)}px)`;
  } }, 0);

  // the end card stays lit to the last frame (no fade to black)
  return tl;
};
