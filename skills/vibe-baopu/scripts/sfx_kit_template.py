#!/usr/bin/env python3
"""sfx_kit_template.py — starter for an episode's own SFX kit (`sfx_<slug>.py`).

Copy this file to your project's `v2/scripts/sfx_<slug>.py` (or next to the
episode's other audio scripts) and write recipes for **this episode's**
on-screen things. Do not ship a fixed shared hit table across episodes.

How the project wires it up
---------------------------
1. sound/edl.json declares the kit and the banned names:
       "sfx_kit": "<slug>", "sfx_banned": ["pop", "pop-high", "pop-low"]
2. make_cues.py imports `sfx_<slug>.py`, calls `onsets()`, writes
   build/onsets.json and feeds those onsets to edl.py so kit recipes are
   accepted and their peaks land on the cuts.
3. build_audio.py imports the kit and calls `install(sfx_synth)` before
   rendering cues.

Rules of thumb (see ../SKILL.md and ../references/sfx-recipes.md)
-----------------------------------------------------------------
* Each recipe has a cause on screen (paper slide, stamp, shutter, dice ...).
* Deterministic: fixed seed, numpy only, 48 kHz mono float64.
* Peak near t=0 (except risers: peak at the end); fade in/out 1-12 ms.
* A custom recipe is used 1-2 times per film; vary seed / pitch / duration
  when the same object acts again. Neutral rhythm layers (whoosh, impact,
  tick ...) live in sfx_synth.py and may repeat on the beat.
* `pop`, `pop-high`, `pop-low` are banned: edl.py rejects them, sfx_synth.py
  no longer defines them, and install() removes them again.

Usage
-----
    python3 sfx_<slug>.py                 # print/save onsets to build/onsets.json
"""
import json
import sys
from pathlib import Path

import numpy as np

# --- locate the shared base synth -------------------------------------------
for _p in (Path.home() / ".config/opencode/skills/vibe-baopu/scripts",
           Path.home() / ".claude/skills/vibe-baopu/scripts",
           Path(__file__).resolve().parent):
    if (_p / "sfx_synth.py").exists():
        sys.path.insert(0, str(_p))
        break
import sfx_synth as SX  # noqa: E402

SR = SX.SR
_t, _rng = SX._t, SX._rng
_svf_bandpass, _lp1, _hp1 = SX._svf_bandpass, SX._lp1, SX._hp1
_norm, _fade = SX._norm, SX._fade
TAU = 2.0 * np.pi


# ------------------------------------------------------------------ recipes
# Write one function per sound in THIS episode. Example skeleton:
#
# def my_sound(seed=1):
#     """One line: what on screen makes this sound."""
#     t = _t(0.20)
#     rng = _rng(seed)
#     y = ...                       # numpy synthesis; peak near t=0
#     return _norm(_fade(y, 1.0, 12.0), -3.0)


EXTRA = {
    # "my-sound": my_sound,
}


# ------------------------------------------------------------------ kit API
BANNED = ("pop", "pop-high", "pop-low")


def install(sx=SX):
    """Merge this episode's recipes into the base synth, then drop banned ones."""
    sx.RECIPES.update(EXTRA)
    for n in BANNED:
        sx.RECIPES.pop(n, None)


def onsets():
    """name -> seconds from file start to peak, computed from the recipe itself."""
    out = {}
    for name, fn in EXTRA.items():
        x = np.asarray(fn(), dtype=np.float64)
        assert np.all(np.isfinite(x)) and np.max(np.abs(x)) > 0.05, name
        out[name] = round(float(np.argmax(np.abs(x))) / SR, 4)
    return out


if __name__ == "__main__":
    o = onsets()
    out = Path("build/onsets.json")
    for a in sys.argv[1:]:
        if a.startswith("--out="):
            out = Path(a.split("=", 1)[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(o, indent=1), encoding="utf-8")
    print("onsets →", out, o)
