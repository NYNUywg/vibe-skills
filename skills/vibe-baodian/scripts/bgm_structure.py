#!/usr/bin/env python3
"""bgm_structure.py - measure any BGM track's beat/bar grid and its energy structure.

    uv run --with numpy --with scipy python bgm_structure.py <audio> \
        --out sound/bgm-map.json --md sound/BGM.md

Why: beat.md / format-dna.md describe the campaign BGM (title lift bar 4, dip bars 18-21,
twist lift bar 22, music stops bar 37). A track the user brings (the same song as a different
arrangement, a remix, a longer cut) has the same beat grid far less often than one expects:
its lift / dip / drop / outro sit on its own bars. Never assume the campaign map - measure.

What it measures, all on one bar grid fitted to the track:
  grid     half-beat, beat, bar, B0 (first downbeat), BPM  (onset flux in 1.5-9 kHz, 5 ms grid)
  bars[]   RMS dBFS per bar, low-band (<120 Hz) RMS, bar-to-bar jump
  sections title_lift  biggest rise in the first quarter (the title bloom);
           dip         the quietest 4-bar window before the drop (the low point);
           drop        biggest rise after the first quarter, after the title (the 爆点);
           outro       first bar that falls >3 dB under the previous two (the end card);
           tail_end    last bar still above -40 dBFS
  drop.onset   the 20 ms window of the drop where the transient actually peaks

The companion bgm_sync.py turns this map into a spliced, bar-locked BGM for the film.
"""
import argparse
import json
import subprocess
import sys

import numpy as np
from scipy import signal

SR = 22050
FINE = 0.005  # 5 ms grid for the onset envelope


def decode(path, sr=SR, ch=1):
    raw = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"],
        capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    return a.reshape(-1, ch)[:, 0].astype(np.float64) if ch == 1 else a.reshape(-1, ch).astype(np.float64)


def onset_env(x, dur):
    """Half-beat-level onset envelope: positive log-magnitude spectral flux, 1.5-9 kHz."""
    n, hop = 1024, 128
    f, t, Z = signal.stft(x, SR, nperseg=n, noverlap=n - hop, boundary=None, padded=False)
    band = (f >= 1500) & (f <= 9000)
    L = np.log1p(30 * np.abs(Z[band]))
    flux = np.maximum(0, np.diff(L, axis=1)).sum(0)
    tt = t[1:]
    flux = np.maximum(flux - signal.medfilt(flux, 61), 0)
    g = np.arange(0, dur, FINE)
    F = np.interp(g, tt, flux)
    F = np.convolve(F, np.exp(-0.5 * (np.arange(-6, 7) / 2.5) ** 2), "same")
    return g, F / (F.max() + 1e-9)


def fit_grid(g, F, dur):
    """Fit a half-beat step and its phase to the onset flux; bar = 8 steps."""
    gs = F

    def score(step, phase, a=20.0, b=None):
        b = dur - 8.0 if b is None else b
        k0 = int(np.ceil((a - phase) / step))
        k1 = int(np.floor((b - phase) / step))
        if k1 <= k0:
            return 0.0
        idx = np.rint((phase + np.arange(k0, k1 + 1) * step) / FINE).astype(int)
        idx = idx[idx < len(gs)]
        return float(gs[idx].mean())

    best = (-1, 0.0, 0.0)
    for step in np.arange(0.34, 0.76, 0.0008):
        for ph in np.arange(0, step, 0.004):
            s = score(step, ph)
            if s > best[0]:
                best = (s, step, ph)
    _, s0, ph0 = best
    fine = []
    for step in np.arange(s0 - 0.002, s0 + 0.002, 0.00002):
        for ph in np.arange(ph0 - 0.03, ph0 + 0.03, 0.0005):
            fine.append((score(step, ph % step), step, ph % step))
    fine.sort(reverse=True)
    sc, half, b0 = fine[0]
    # lyric-less club/rap tracks put flux on the eighth at 2x the beat; a track whose flux sits on
    # the beat itself would give half ~ 1.06 s here - then the bar is 4 steps, and we halve the step.
    steps_per_bar = 8 if half < 0.80 else 4
    bar = half * steps_per_bar
    beat = bar / 4.0
    # local phase stability, 20 s blocks: how far the global grid drifts
    drift = []
    for a in range(0, int(dur) - 10, 20):
        b = min(a + 20, dur - 4)
        ks = np.arange(int(np.ceil((a - b0) / half)), int(np.floor((b - b0) / half)) + 1)
        ts = b0 + ks * half
        d = np.arange(-0.12, 0.121, 0.004)
        vals = [np.interp(ts + x, g, F).mean() for x in d]
        drift.append({"from": a, "to": b, "shift_ms": round(float(d[int(np.argmax(vals))]) * 1000, 1)})
    return {"half_beat": half, "beat": beat, "bar": bar, "b0": float(b0 % bar), "bpm": 60.0 / beat,
            "flux_score": sc, "phase_drift": drift}


def rms_db(a):
    return float(20 * np.log10(np.sqrt(np.mean(a ** 2)) + 1e-9))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--out", help="write the map as JSON")
    ap.add_argument("--md", help="write a readable report")
    a = ap.parse_args()

    x = decode(a.audio)
    dur = len(x) / SR
    g, F = onset_env(x, dur)
    grid = fit_grid(g, F, dur)
    B0, BAR = grid["b0"], grid["bar"]

    # full-band and low-band envelopes for the energy map
    low = signal.sosfiltfilt(signal.butter(4, 110, "low", fs=SR, output="sos"), x)
    bars = []
    nb = int((dur - B0) / BAR)
    prev = None
    for k in range(nb):
        t0, t1 = B0 + k * BAR, B0 + (k + 1) * BAR
        i0, i1 = int(t0 * SR), min(len(x), int(t1 * SR))
        r = rms_db(x[i0:i1])
        l = rms_db(low[i0:i1])
        bars.append({"k": k, "t": round(t0, 3), "rms": round(r, 2), "low": round(l, 2),
                     "jump": None if prev is None else round(r - prev, 2)})
        prev = r

    def rms_at(k):
        return bars[k]["rms"] if 0 <= k < len(bars) else -99.0

    # title lift: biggest rise in the first quarter of the track (before 25%)
    kq = max(2, int(dur * 0.25 / BAR))
    cand = [b for b in bars[1:kq + 1] if b["jump"] is not None]
    title = max(cand, key=lambda b: b["jump"]) if cand else None
    # drop: biggest rise after the title and after the first quarter
    lo = (title["k"] + 4) if title else 2
    cand = [b for b in bars[lo + 1:] if b["jump"] is not None]
    drop = max(cand, key=lambda b: b["jump"]) if cand else None

    dip = None
    if drop:
        best = None
        for k in range(lo + 1, drop["k"] - 3):
            avg = np.mean([rms_at(j) for j in range(k, k + 4)])
            if best is None or avg < best[0]:
                best = (float(avg), k)
        if best:
            dip = {"from_bar": best[1], "to_bar": best[1] + 3, "t0": round(B0 + best[1] * BAR, 3),
                   "t1": round(B0 + (best[1] + 4) * BAR, 3), "avg_rms": round(best[0], 2)}
    outro = None
    if drop:
        for k in range(drop["k"] + 3, len(bars)):
            ref = np.mean([rms_at(k - 2), rms_at(k - 1)])
            if bars[k]["rms"] < ref - 3.0:
                outro = {"bar": k, "t": bars[k]["t"], "rms": bars[k]["rms"], "below_by": round(float(ref - bars[k]["rms"]), 2)}
                break
    tail_end = None
    for b in reversed(bars):
        if b["rms"] > -40.0:
            tail_end = {"bar": b["k"], "t": b["t"], "t_end": round(b["t"] + BAR, 2)}
            break

    # where the drop transient actually peaks (20 ms RMS inside +-0.35 s of the bar line)
    if drop:
        i0, i1 = int(max(0, drop["t"] - 0.35) * SR), min(len(x), int((drop["t"] + 0.35) * SR))
        n = int(0.02 * SR)
        seg = x[i0:i1]
        m = len(seg) // n
        e = np.sqrt(np.mean(seg[: m * n].reshape(m, n) ** 2, axis=1))
        drop["onset"] = round(i0 / SR + float(np.argmax(e)) * 0.02 + 0.01, 3)
        drop["onset_peak_db"] = round(float(20 * np.log10(e.max() + 1e-9)), 1)

    sections = {
        "title_lift": None if not title else {"bar": title["k"], "t": title["t"], "jump": title["jump"]},
        "dip": dip,
        "drop": None if not drop else {"bar": drop["k"], "t": drop["t"], "jump": drop["jump"],
                                       "onset": drop["onset"], "onset_peak_db": drop["onset_peak_db"]},
        "outro": outro,
        "tail_end": tail_end,
    }
    out = {"file": a.audio, "duration": round(dur, 2), "grid": grid, "bars": bars, "sections": sections}
    if a.out:
        with open(a.out, "w") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)

    L = []
    L.append(f"# BGM structure · {a.audio}\n")
    L.append(f"- duration {dur:.2f} s · bar grid fitted to the onset flux (1.5-9 kHz, 5 ms)")
    L.append(f"- half-beat {grid['half_beat']:.5f} s · beat {grid['beat']:.5f} s · bar {BAR:.5f} s · "
             f"B0 {B0:.4f} s · {grid['bpm']:.2f} BPM · grid score {grid['flux_score']:.3f}")
    L.append("- 20 s phase drift vs the global grid: " + " · ".join(f"{d['from']}:{d['shift_ms']:+.0f}ms" for d in grid["phase_drift"]))
    s = sections
    L.append("\n## Sections on this track's own bar grid\n")
    if s["title_lift"]:
        L.append(f"- **title lift**: bar {s['title_lift']['bar']} @ {s['title_lift']['t']:.2f} s, {s['title_lift']['jump']:+.1f} dB")
    if s["dip"]:
        L.append(f"- **dip** (quietest 4 bars before the drop): bars {s['dip']['from_bar']}-{s['dip']['to_bar']} @ "
                 f"{s['dip']['t0']:.2f}-{s['dip']['t1']:.2f} s, avg {s['dip']['avg_rms']:.1f} dBFS")
    if s["drop"]:
        L.append(f"- **drop / 爆点**: bar {s['drop']['bar']} @ {s['drop']['t']:.2f} s, {s['drop']['jump']:+.1f} dB bar-to-bar; "
                 f"transient peak {s['drop']['onset']:.2f} s ({s['drop']['onset_peak_db']:.1f} dBFS over 20 ms)")
    if s["outro"]:
        L.append(f"- **outro**: bar {s['outro']['bar']} @ {s['outro']['t']:.2f} s, falls {s['outro']['below_by']:.1f} dB under the two bars before")
    if s["tail_end"]:
        L.append(f"- **tail**: last bar above -40 dBFS is bar {s['tail_end']['bar']} (to ~{s['tail_end']['t_end']:.1f} s)")
    L.append("\n## Bars (RMS dBFS · low band <110 Hz · jump vs previous bar)\n")
    L.append("| bar | t (s) | RMS dB | low dB | Δ dB |")
    L.append("|---|---|---|---|---|")
    for b in bars:
        d = "" if b["jump"] is None else f"{b['jump']:+.1f}"
        L.append(f"| {b['k']} | {b['t']:.2f} | {b['rms']:.1f} | {b['low']:.1f} | {d} |")
    L.append("\nBiggest rises: " + ", ".join(f"bar {b['k']} @ {b['t']:.2f} s {b['jump']:+.1f} dB" for b in
                                              sorted([b for b in bars if b["jump"] is not None], key=lambda b: -b["jump"])[:6]))
    L.append("Biggest falls: " + ", ".join(f"bar {b['k']} @ {b['t']:.2f} s {b['jump']:+.1f} dB" for b in
                                            sorted([b for b in bars if b["jump"] is not None], key=lambda b: b["jump"])[:6]))
    md = "\n".join(L) + "\n"
    if a.md:
        with open(a.md, "w") as f:
            f.write(md)
    print(md)


if __name__ == "__main__":
    main()
