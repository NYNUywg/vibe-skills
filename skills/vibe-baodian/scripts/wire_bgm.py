#!/usr/bin/env python3
"""wire_bgm.py - put a synced BGM and the drop flash into a HyperFrames episode (idempotent).

    python3 wire_bgm.py --dir videos/<slug> --src assets/bgm-synced.wav --duration 161 \
        --volume 0.875 --flash-bar 22 --flash-opacity 0.72

Edits, all inside marker comments so re-running replaces instead of duplicating:
  index.html  <audio id="bgm" ...> before <audio id="sfx"> (track index 10, default volume 0.62)
              the #flash overlay's style and <div>  (radial warm-white light, screen blend, above the vignette)
  js/main.js  the flash tween: 0 -> opacity over the 0.10 s BEFORE the bar (light leads), then decays over 0.55 s
              from the bar. The flash peaks exactly on the downbeat, where the drop's transient lands.
Use --no-flash for a BGM-only wire (no visual change, so the SFX-only render stays valid), or --remove-flash.
"""
import argparse
import os
import re
import sys

FLASH_CSS = """
      /* vz:drop-flash */
      #flash { position: absolute; inset: 0; pointer-events: none; opacity: 0; mix-blend-mode: screen;
        background: radial-gradient(circle at 50% 45%, rgba(255,247,228,0.98) 0%, rgba(255,220,160,0.86) 30%, rgba(242,169,59,0.5) 64%, rgba(242,169,59,0) 100%); }
      /* /vz:drop-flash */
"""

FLASH_DIV = """      <!-- vz:drop-flash -->
      <div id="flash" data-layout-allow-occlusion></div>
      <!-- /vz:drop-flash -->
"""

FLASH_JS = """  /* vz:drop-flash */
  // 爆点: the BGM's drop and the film's twist share this bar. Light before sound: the flash ramps up over
  // the 0.10 s before the downbeat, peaks on it, and decays over 0.55 s while the picture bursts.
  tl.fromTo($("flash"), { opacity: 0 }, { opacity: __OPACITY__, duration: 0.10, ease: "power2.in" }, G.bar(__BAR__) - 0.10);
  tl.fromTo($("flash"), { opacity: __OPACITY__ }, { opacity: 0, duration: 0.55, ease: "power2.out", immediateRender: false }, G.bar(__BAR__));
  /* /vz:drop-flash */
"""


def strip_block(s, start, end, keep_newline=True):
    pat = re.compile(r"[ \t]*" + re.escape(start) + r".*?" + re.escape(end) + r"[ \t]*\n?", re.S)
    return pat.sub("", s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--src", default="assets/bgm-synced.wav")
    ap.add_argument("--duration", type=float, default=161)
    ap.add_argument("--volume", type=float, default=0.62,
                    help="composition data-volume; brickwalled masters use 0.62, a bgm_sync.py file scaled to -1 dBFS uses ~0.875 (net -4.2 dB)")
    ap.add_argument("--track-index", type=int, default=10)
    ap.add_argument("--no-flash", action="store_true")
    ap.add_argument("--remove-flash", action="store_true")
    ap.add_argument("--flash-bar", type=float, default=22)
    ap.add_argument("--flash-opacity", type=float, default=0.72)
    a = ap.parse_args()

    d = a.dir
    html_p, js_p = os.path.join(d, "index.html"), os.path.join(d, "js", "main.js")
    html, js = open(html_p).read(), open(js_p).read()
    if '<audio id="sfx"' not in html:
        sys.exit("wire_bgm: index.html has no <audio id=\"sfx\">; this is not a vibe-zhishi episode")
    if not os.path.exists(os.path.join(d, a.src)):
        sys.exit(f"wire_bgm: {a.src} not found under {d}")

    # --- BGM audio element
    tag = (f'<audio id="bgm" src="{a.src}" data-start="0" data-duration="{a.duration:g}" '
           f'data-track-index="{a.track_index}" data-volume="{a.volume:g}"></audio>')
    if re.search(r'<audio id="bgm"[^>]*>\s*</audio>', html):
        html = re.sub(r'<audio id="bgm"[^>]*>\s*</audio>', tag, html, count=1)
    else:
        html = html.replace('      <audio id="sfx"', '      ' + tag + '\n      <audio id="sfx"', 1)
    dur = f'data-duration="{a.duration:g}"'
    html = re.sub(r'(<div id="root"[^>]*?)data-duration="[^"]*"', r'\1' + dur, html, count=1)

    # --- flash: style, div, tween
    for s in (FLASH_CSS, FLASH_DIV):
        pass
    html = strip_block(html, "/* vz:drop-flash */", "/* /vz:drop-flash */")
    html = strip_block(html, "<!-- vz:drop-flash -->", "<!-- /vz:drop-flash -->")
    js = strip_block(js, "/* vz:drop-flash */", "/* /vz:drop-flash */")
    if not a.no_flash and not a.remove_flash:
        html = html.replace("    </style>", FLASH_CSS + "    </style>", 1)
        html = re.sub(r'(<div id="vignette"[^>]*></div>\n)', r'\1' + FLASH_DIV, html, count=1)
        block = FLASH_JS.replace("__OPACITY__", f"{a.flash_opacity:g}").replace("__BAR__", f"{a.flash_bar:g}")
        marker = "  // living grain"
        if marker not in js:
            sys.exit("wire_bgm: could not find the '// living grain' anchor in js/main.js")
        js = js.replace(marker, block + marker, 1)

    open(html_p, "w").write(html)
    open(js_p, "w").write(js)
    print(f"wired {d}: bgm={a.src} volume={a.volume:g} duration={a.duration:g} "
          f"flash={'off' if (a.no_flash or a.remove_flash) else f'bar {a.flash_bar:g} @ {a.flash_opacity:g}'}")


if __name__ == "__main__":
    main()
