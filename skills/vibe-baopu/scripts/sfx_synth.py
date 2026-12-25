#!/usr/bin/env python3
"""sfx_synth.py — deterministic synthesized SFX for baopu-style cuts.

No samples, no network: every effect is a short numpy recipe so a project can
ship its own `sfx-mix.wav` and never depend on a sound library being installed.
This is the **base synth**: neutral rhythm layers only (whoosh / impact / boom /
tick / chime / sparkle / riser / glitch). Each episode writes its own textured
recipes in `sfx_<slug>.py` (template: `sfx_kit_template.py`).
The `pop` / `pop-high` / `pop-low` family is banned globally and not shipped here.
Built-in `media-use` files still work as an alternative source.

Usage
    python3 sfx_synth.py --out assets/sfx_synth              # write every recipe as wav
    python3 sfx_synth.py --out out --only whoosh,impact
    python3 sfx_synth.py --list
Import
    from sfx_synth import render
    x = render("whoosh")            # float32 mono at SR, values ~[-1, 1]
"""
import argparse
import os
import wave

import numpy as np

SR = 48000


# ----------------------------------------------------------------- helpers
def _t(dur):
    return np.arange(int(round(dur * SR)), dtype=np.float64) / SR


def _rng(seed):
    return np.random.default_rng(0 if seed is None else seed)


def _svf_bandpass(noise, fc, q=1.4):
    """Chamberlin state-variable bandpass with per-sample cutoff (Hz)."""
    n = len(noise)
    fc = np.broadcast_to(np.asarray(fc, dtype=np.float64), (n,))
    f = 2.0 * np.sin(np.pi * np.clip(fc, 20.0, SR * 0.22) / SR)
    q1 = 1.0 / max(q, 0.3)
    low = band = 0.0
    out = np.empty(n, dtype=np.float64)
    for i in range(n):
        fi = f[i]
        low += fi * band
        high = noise[i] - low - q1 * band
        band += fi * high
        out[i] = band
    return out


def _lp1(x, fc):
    """One-pole lowpass with scalar cutoff."""
    if fc is None:
        return x
    a = 1.0 - np.exp(-2.0 * np.pi * fc / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s += a * (x[i] - s)
        y[i] = s
    return y


def _hp1(x, fc):
    return x - _lp1(x, fc)


def _env(n, attack, decay, curve=4.5):
    """Fast attack then exponential-ish decay; peak at `attack` seconds."""
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0.0, 1.0)
    d = np.exp(-np.maximum(0.0, t - attack) * decay)
    return a * d ** (1.0 / curve)


def _pan(mono, pan=0.0):
    """Equal-power pan, -1 left .. +1 right."""
    a = (pan + 1.0) * 0.25 * np.pi
    return np.stack([mono * np.cos(a), mono * np.sin(a)], axis=1)


def _norm(x, peak_db=-1.0):
    p = np.max(np.abs(x)) + 1e-12
    return x * ((10.0 ** (peak_db / 20.0)) / p)


def _fade(x, ms_in=2.0, ms_out=8.0):
    x = x.copy()
    ni = min(len(x), int(SR * ms_in / 1000))
    no = min(len(x), int(SR * ms_out / 1000))
    if ni > 1:
        x[:ni] *= np.linspace(0.0, 1.0, ni) ** 0.7
    if no > 1:
        x[-no:] *= np.linspace(1.0, 0.0, no) ** 1.3
    return x


def _pitch(x, rate):
    """Resample by `rate` (>1 = shorter & higher) with linear interpolation."""
    if abs(rate - 1.0) < 1e-6:
        return x
    n = max(1, int(len(x) / rate))
    src = np.linspace(0, len(x) - 1, n)
    i = np.floor(src).astype(int)
    f = src - i
    j = np.minimum(i + 1, len(x) - 1)
    return x[i] * (1.0 - f) + x[j] * f


# ----------------------------------------------------------------- recipes
def whoosh(dur=0.26, seed=1, f0=320.0, f1=4200.0, peak_at=0.62, q=1.1, tail=4.0):
    """Band-passed noise sweeping up then down, airy. Cut accent."""
    rng = _rng(seed)
    t = _t(dur)
    u = t / max(dur, 1e-6)
    # cutoff: rise to f1 at peak_at, fall to f0*0.7 at the end
    fc = np.where(u < peak_at,
                  f0 * (f1 / f0) ** (u / peak_at),
                  f1 * (0.7) ** ((u - peak_at) / max(1e-6, 1 - peak_at)))
    noise = rng.standard_normal(len(t))
    y = _svf_bandpass(noise, fc, q=q)
    # asymmetric amplitude: quick rise to peak_at, soft tail
    env = np.where(u < peak_at, (u / peak_at) ** 2.2, np.exp(-(u - peak_at) * dur * tail * 2.2))
    y = _hp1(y * env, 120.0)
    return _fade(_norm(y), 3.0, 12.0)


def impact(dur=0.55, seed=2, f_start=130.0, f_end=36.0, thump=26.0, body=0.7, click=0.35):
    """Sub bass thump (pitch drop) + short body + click. Peak at t=0."""
    t = _t(dur)
    u = t / max(dur, 1e-6)
    f = f_end + (f_start - f_end) * np.exp(-t * thump)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    sine = np.sin(phase) * np.exp(-t * (4.2 / max(dur, 0.2)) * 2.2)
    rng = _rng(seed)
    n = rng.standard_normal(len(t))
    low = _lp1(_lp1(n, 220.0), 90.0) * np.exp(-t * 18.0)
    hi = _hp1(n, 2500.0) * np.exp(-t * 120.0)
    y = sine * (1.0 - body * 0.3) + low * body * 4.0 + hi * click * 0.6
    y = _fade(y, 0.4, 20.0)
    return _norm(y, -0.8)


def boom(dur=1.1, seed=3, f=44.0):
    """Longer rumbling hit for drop first frame / big node."""
    t = _t(dur)
    rng = _rng(seed)
    n = _lp1(_lp1(rng.standard_normal(len(t)), 160.0), 70.0)
    sub = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 3 * t)) * np.exp(-t * 3.2)
    crack = _hp1(rng.standard_normal(len(t)), 1800.0) * np.exp(-t * 55.0)
    y = sub * 0.9 + n * 5.0 * np.exp(-t * 5.0) + crack * 0.28
    return _norm(_fade(y, 0.5, 40.0), -0.8)


def tick(dur=0.035, f=3200.0, seed=4):
    """Digital tick: tiny high sine + noise; number steps."""
    t = _t(dur)
    rng = _rng(seed)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 150.0) * 0.8 \
        + rng.standard_normal(len(t)) * np.exp(-t * 420.0) * 0.35
    return _norm(_fade(y, 0.5, 6.0), -6.0)


def chime(dur=1.4, f=880.0, ratios=(1.0, 2.0, 2.76, 5.4), amps=(1.0, 0.5, 0.28, 0.12),
          decay=5.0, detune=0.0, seed=5):
    """Additive bell; final card / reveal."""
    t = _t(dur)
    rng = _rng(seed)
    y = np.zeros(len(t))
    for r, a in zip(ratios, amps):
        ph = rng.uniform(0, 2 * np.pi)
        for k in (-1, 1) if detune else (1,):
            fr = f * r * (1.0 + k * detune)
            if fr > SR * 0.45:
                continue
            y += a * 0.5 * np.sin(2 * np.pi * fr * t + ph) * np.exp(-t * decay * (0.65 + 0.35 * r))
    y *= np.clip(t / 0.004, 0, 1)
    return _norm(_fade(y, 1.0, 60.0), -4.0)


def sparkle(dur=0.55, seed=6, notes=(1760.0, 2637.0, 3520.0, 4186.0, 5274.0)):
    """Cluster of tiny high pings, staggered. Light accent on drops / sparkles."""
    rng = _rng(seed)
    t = _t(dur)
    y = np.zeros(len(t))
    for i, f in enumerate(notes):
        start = int((i / len(notes)) * 0.45 * dur * SR)
        seg = y[start:]
        tt = np.arange(len(seg)) / SR
        e = np.exp(-tt * 30.0) * np.clip(tt / 0.002, 0, 1)
        y[start:] += np.sin(2 * np.pi * f * tt) * e * (0.85 ** i)
    y += rng.standard_normal(len(t)) * 0.02 * np.exp(-t * 20.0)
    return _norm(_fade(y, 1.0, 30.0), -7.0)


def riser(dur=1.8, seed=7, f0=220.0, f1=5200.0, tone=0.25):
    """Noise sweep + rising sine that peaks on its last sample (end = cut)."""
    t = _t(dur)
    u = t / max(dur, 1e-6)
    rng = _rng(seed)
    n = rng.standard_normal(len(t))
    fc = f0 * (f1 / f0) ** (u ** 1.4)
    y = _svf_bandpass(n, fc, q=2.2)
    sw = np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (u ** 1.2) * 0.5) / SR) * tone
    env = u ** 2.6
    y = (y * 1.0 + sw) * env
    # end with 1 ms drop so the next transient owns the hit
    y = _fade(y, 30.0, 4.0)
    return _norm(y, -4.0)


def rip(dur=0.16, seed=8, f0=5200.0, crush=0.55):
    """Downward chirp + sample-hold grit: split / tear / cut."""
    t = _t(dur)
    u = t / max(dur, 1e-6)
    rng = _rng(seed)
    f = f0 * (0.12) ** u
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1.0
    grit = rng.standard_normal(len(t))
    hold = max(1, int(SR / 900))
    grit = np.repeat(grit[::hold], hold)[:len(t)]
    y = (saw * (1 - crush) + grit * crush) * np.exp(-t * 14.0) * np.clip(t / 0.002, 0, 1)
    return _norm(_fade(y, 1.0, 14.0), -5.0)


def glitch(dur=0.18, seed=9, steps=7):
    """Short stuttered square glitch: flicker transitions."""
    rng = _rng(seed)
    n = int(dur * SR)
    out = np.zeros(n)
    cuts = np.sort(rng.integers(0, n, size=steps))
    edges = np.r_[0, cuts, n]
    for a, b in zip(edges[:-1], edges[1:]):
        if b <= a:
            continue
        seg = rng.standard_normal(b - a)
        hold = max(1, int(SR / rng.uniform(1800, 6000)))
        seg = np.repeat(seg[::hold], hold)[: b - a]
        out[a:b] = seg * rng.uniform(0.5, 1.0)
    t = np.arange(n) / SR
    out = _hp1(out, 500.0) * np.exp(-t * 8.0)
    return _norm(_fade(out, 1.0, 12.0), -6.0)


RECIPES = {
    "whoosh": whoosh,
    "whoosh-short": lambda **k: whoosh(dur=0.13, f0=900.0, f1=5200.0, peak_at=0.5, tail=6.0, **k),
    "whoosh-long": lambda **k: whoosh(dur=0.42, f0=220.0, f1=3600.0, peak_at=0.7, tail=3.0, **k),
    "impact": impact,
    "impact-short": lambda **k: impact(dur=0.30, f_end=44.0, thump=38.0, **k),
    "boom": boom,
    # `pop` / `pop-high` / `pop-low` are intentionally NOT shipped: banned globally.
    # Write the textural short sounds an episode needs in its own sfx_<slug>.py kit.
    "tick": tick,
    "tick-high": lambda **k: tick(f=4400.0, dur=0.028, **k),
    "chime": chime,
    "chime-low": lambda **k: chime(f=440.0, dur=1.6, **k),
    "sparkle": sparkle,
    "riser": riser,
    "riser-short": lambda **k: riser(dur=0.9, **k),
    "rip": rip,
    "glitch": glitch,
}


def render(name, **kw):
    """Return float64 mono audio for a recipe name; kwargs override its params."""
    if name not in RECIPES:
        raise KeyError(f"unknown sfx recipe {name!r}; known: {', '.join(RECIPES)}")
    return np.asarray(RECIPES[name](**kw), dtype=np.float64)


def write_wav(path, mono, peak_db=None, pan=0.0):
    x = np.asarray(mono, dtype=np.float64)
    if x.ndim == 1:
        x = _pan(x, pan)
    if peak_db is not None:
        x = _norm(x, peak_db)
    x = np.clip(x, -1.0, 1.0)
    pcm = (x * 32767.0).astype(np.int16)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def main():
    ap = argparse.ArgumentParser(description="Synthesize baopu-cut SFX recipes to wav.")
    ap.add_argument("--out", default="assets/sfx_synth", help="output directory")
    ap.add_argument("--only", default="", help="comma list of recipe names (default: all)")
    ap.add_argument("--list", action="store_true", help="list recipes and exit")
    a = ap.parse_args()
    if a.list:
        for k in RECIPES:
            print(k)
        return
    names = [n.strip() for n in a.only.split(",") if n.strip()] or list(RECIPES)
    for n in names:
        x = render(n)
        p = os.path.join(a.out, n + ".wav")
        write_wav(p, x)
        print(f"{n:14s} {len(x) / SR:5.2f}s  peak {20 * np.log10(np.max(np.abs(x)) + 1e-12):5.1f} dBFS  → {p}")


if __name__ == "__main__":
    main()
