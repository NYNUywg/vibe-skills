#!/usr/bin/env python3
"""analyze_beatcut.py — measure the "cut on the beat, every jump has a sound" style.

Works on any reference clip or on a finished HyperFrames render. Needs only numpy + ffmpeg/ffprobe.

    python3 analyze_beatcut.py <video.mp4> [--dip SEC --drop SEC] [--json out.json] [--qa]
    python3 analyze_beatcut.py <video.mp4> --beat 0.454 --phase 0.015      # reuse a measured grid

It reports:
  - picture: cuts (frame-difference spikes), their times, intervals, rate per section
  - beat grid: period, BPM, phase; how many cuts land on the beat / eighth grid
  - audio: onset density per section, low-band impacts, high transients
  - sync: for every picture cut, is there a strong audio onset within +-70 ms?
  - loudness: integrated LUFS / LRA / true peak (ebur128), per-second RMS, section deltas
  - --qa: pass/warn/fail against the reference style's thresholds
  - auto sections: quietest 8 s = dip; first sustained loud block after it = drop
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

FPS_FALLBACK = 30.0


def run(cmd, **kw):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    if r.returncode != 0:
        raise SystemExit("ffprobe failed: " + r.stderr.decode(errors="replace")[:400])
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        raise SystemExit("no video stream")
    num, den = (v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1").split("/")
    fps = float(num) / float(den) if float(den) else FPS_FALLBACK
    dur = float(d["format"].get("duration") or v.get("duration") or 0)
    return {
        "width": int(v["width"]), "height": int(v["height"]),
        "fps": round(fps, 3), "duration": round(dur, 3),
        "has_audio": a is not None,
        "audio_rate": int(a["sample_rate"]) if a else None,
        "audio_channels": int(a["channels"]) if a else None,
    }


def read_gray(path, width=160):
    # even height, square-ish pixels are fine for frame differencing
    r = run(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", f"fps=30,scale={width}:-2,format=gray", "-f", "rawvideo", "-"])
    if r.returncode != 0 or not r.stdout:
        raise SystemExit("ffmpeg gray decode failed: " + r.stderr.decode(errors="replace")[:300])
    # infer height from stream: use a first pass with probe? simpler: ffprobe the scale output is not trivial -> try known aspect
    info = probe(path)
    h = max(2, int(round(width * info["height"] / info["width"] / 2)) * 2)
    buf = np.frombuffer(r.stdout, dtype=np.uint8)
    n = len(buf) // (width * h)
    return buf[: n * width * h].reshape(n, h, width).astype(np.float32) / 255.0


def decode_audio(path, sr=22050):
    r = run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"])
    if r.returncode != 0 or not r.stdout:
        return None, sr
    return np.frombuffer(r.stdout, dtype=np.float32).copy(), sr


def stft_env(x, sr, win=512, hop=128):
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::hop]
    S = np.abs(np.fft.rfft(frames * np.hanning(win), axis=1))
    fr = np.fft.rfftfreq(win, 1.0 / sr)
    tt = (np.arange(len(frames)) * hop + win / 2) / sr

    def band(lo, hi):
        m = (fr >= lo) & (fr < hi)
        return np.sqrt(np.sum(S[:, m] ** 2, axis=1)) / win

    flux = np.r_[0.0, np.maximum(0.0, np.diff(np.log1p(S * 30.0), axis=0)).sum(axis=1)]
    return tt, flux, band(25, 140), band(140, 1200), band(3000, 11000)


def find_cuts(gray, fps, k=2.2, gap=0.12):
    if len(gray) < 3:
        return np.array([])
    d = np.abs(np.diff(gray, axis=0)).mean(axis=(1, 2))
    tt = np.arange(1, len(gray)) / fps
    thr = np.median(d) + k * d.std()
    idx = np.where(d > thr)[0]
    vis = []
    for i in idx:
        if not vis or tt[i] - tt[vis[-1]] > gap:
            vis.append(i)
        elif d[i] > d[vis[-1]]:
            vis[-1] = i
    return np.array([tt[i] for i in vis]), d, tt


def resample_env(tt, env, hz=100.0):
    t = np.arange(tt[0], tt[-1], 1.0 / hz)
    return t, np.interp(t, tt, env)


def fit_beat(tt, flux, p_lo=0.30, p_hi=0.95):
    t, e = resample_env(tt, flux, 100.0)
    e = e - e.mean()
    # autocorrelation first (coarse), then refine the comb
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    if ac[0] <= 0:
        return None
    ac /= ac[0]
    lo, hi = int(p_lo * 100), int(p_hi * 100)
    cands = [(l / 100.0, ac[l]) for l in range(lo, hi)]
    # smallest strong period wins over its multiples (avoid reporting 2 beats as the beat)
    best_v = max(v for _, v in cands)
    beat = next(p for p, v in cands if v >= 0.80 * best_v)
    best = (-1e9, beat, 0.0)
    for p in np.arange(beat - 0.015, beat + 0.015, 0.001):
        ks = np.round(t / p)
        # phase via circular mean of onset-weighted beat phases in 0..p
        for ph in np.arange(0.0, p, 0.005):
            resid = t - (ph + p * np.round((t - ph) / p))
            sel = np.abs(resid) < 0.03
            if sel.sum() < 10:
                continue
            v = e[sel].mean()
            if v > best[0]:
                best = (v, p, ph)
    return {"beat": round(float(best[1]), 4), "phase": round(float(best[2]), 3), "bpm": round(60.0 / float(best[1]), 1)}


def loudness(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    out = r.stderr.decode(errors="replace")
    # per-frame logs also print "I:" lines; the final summary is the LAST occurrence
    def grab(pat):
        hits = re.findall(pat, out)
        return float(hits[-1]) if hits else None
    I = grab(r"I:\s+(-?[0-9.]+)\s+LUFS")
    LRA = grab(r"LRA:\s+(-?[0-9.]+)\s+LU")
    TP = grab(r"Peak:\s+(-?[0-9.]+)\s+dBFS")
    return {"lufs": I, "lra": LRA, "true_peak_dbfs": TP}


def rms_db(x):
    return float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)) if len(x) else -120.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--dip", type=float, default=None, help="dip start second (default: auto)")
    ap.add_argument("--drop", type=float, default=None, help="drop start second (default: auto)")
    ap.add_argument("--beat", type=float, default=None, help="beat period seconds (default: fit)")
    ap.add_argument("--phase", type=float, default=None, help="beat phase seconds (default: fit)")
    ap.add_argument("--json", default="", help="write full metrics JSON here")
    ap.add_argument("--qa", action="store_true", help="score against the boom-cut thresholds")
    a = ap.parse_args()

    info = probe(a.video)
    fps = 30.0 if abs(info["fps"] - 30) > 0.01 else info["fps"]  # footage is decoded at 30
    gray = read_gray(a.video)
    cuts, d, dtt = find_cuts(gray, fps)
    dur = info["duration"]
    x, sr = decode_audio(a.video)
    if x is None:
        raise SystemExit("no audio stream — beat-sync analysis needs sound")
    tt, flux, low, mid, hi = stft_env(x, sr)

    beat = a.beat
    phase = a.phase
    fit = None
    if beat is None:
        fit = fit_beat(tt, flux)
        if not fit:
            raise SystemExit("could not fit a beat grid")
        beat, phase = fit["beat"], fit["phase"]
        if a.phase is not None:
            phase = a.phase
    if phase is None:
        phase = 0.0

    # ---- sections
    rms1 = []
    for s in range(int(np.ceil(dur))):
        seg = x[s * sr:(s + 1) * sr]
        if len(seg):
            rms1.append(rms_db(seg))
    rms1 = np.array(rms1)
    dip_auto = int(np.argmin(np.convolve(rms1, np.ones(8) / 8, "valid"))) + 4 if len(rms1) >= 12 else int(len(rms1) * 0.6)
    dip = a.dip if a.dip is not None else float(max(1.0, dip_auto - 4))
    # the 8 s window is centered on the quietest point
    if a.dip is None:
        dip_end = min(dur, dip + 8.0)
    else:
        dip_end = min(dur, dip + 8.0)
    groove_end = max(0.0, dip - 4.0) if a.dip is None else dip
    if a.drop is not None:
        drop = a.drop
    else:
        base = np.median(rms1[: max(1, int(groove_end))]) if groove_end > 2 else np.median(rms1)
        drop = None
        start = int(dip_end)
        for s in range(start, max(start, int(dur) - 3)):
            if np.median(rms1[s:s + 3]) > base + 1.0:
                drop = float(s)
                break
        if drop is None:
            drop = float(dur * 0.84)
    build0 = dip_end
    sections = {
        "groove": (0.0, groove_end),
        "dip": (dip, dip_end),
        "build": (build0, drop),
        "drop": (drop, dur),
    }
    cut_times = cuts

    def cut_rate(t0, t1):
        span = max(1e-6, t1 - t0)
        return float(((cut_times >= t0) & (cut_times < t1)).sum() / span)

    def onsets_between(t0, t1):
        m = (tt >= t0) & (tt < t1)
        return int(m.sum())

    # ---- onset peaks (flux local maxima above p75)
    p75 = np.percentile(flux, 75)
    pk = []
    for i in range(2, len(flux) - 2):
        if flux[i] == flux[i - 2:i + 3].max() and flux[i] > p75:
            if not pk or tt[i] - tt[pk[-1]] > 0.09:
                pk.append(i)
            elif flux[i] > flux[pk[-1]]:
                pk[-1] = i
    P = tt[np.array(pk)] if pk else np.array([])

    def onset_density(t0, t1):
        span = max(1e-6, t1 - t0)
        return float(((P >= t0) & (P < t1)).sum() / span)

    # ---- alignment
    def residuals(grid):
        return (cut_times - phase + grid / 2) % grid - grid / 2

    res_b = residuals(beat)
    res_e = residuals(beat / 2)
    align = {
        "cuts": int(len(cut_times)),
        "on_beat_60ms": int((np.abs(res_b) <= 0.06).sum()),
        "on_beat_80ms": int((np.abs(res_b) <= 0.08).sum()),
        "on_beat_120ms": int((np.abs(res_b) <= 0.12).sum()),
        "on_eighth_60ms": int((np.abs(res_e) <= 0.06).sum()),
        "median_abs_resid_s": round(float(np.median(np.abs(res_b))), 3) if len(res_b) else None,
    }

    # ---- sync: does each cut have a strong audio onset / low impact within its window?
    flux_p80 = np.percentile(flux, 80)
    low_p97 = np.percentile(low, 97)
    hi_p90 = np.percentile(hi, 90)
    sync = []
    for t in cut_times:
        m = (tt >= t - 0.07) & (tt <= t + 0.10)
        fl = float(flux[m].max()) if m.any() else 0.0
        lo = float(low[m].max()) if m.any() else 0.0
        hh = float(hi[m].max()) if m.any() else 0.0
        kind = "other"
        if lo >= low_p97 and lo >= hh * 0.8:
            kind = "impact"
        elif hh >= hi_p90:
            kind = "high/whoosh"
        elif fl >= flux_p80:
            kind = "mid/pop"
        sync.append({"t": round(float(t), 2), "flux": fl, "low": lo, "high": hh,
                     "strong_onset": bool(fl >= flux_p80), "low_burst": bool(lo >= low_p97), "kind": kind})

    def rms_section(t0, t1):
        seg = x[int(t0 * sr):int(t1 * sr)]
        return rms_db(seg) if len(seg) else -120.0

    sec = {}
    for name, (t0, t1) in sections.items():
        sec[name] = {
            "t0": round(t0, 2), "t1": round(t1, 2),
            "cut_rate_per_s": round(cut_rate(t0, t1), 2),
            "onset_density_per_s": round(onset_density(t0, t1), 2),
            "rms_db": round(rms_section(t0, t1), 2),
        }
    drop_cuts = cut_times[(cut_times >= drop) & (cut_times < dur)]
    # independent low-band impact events (not only those sitting on a picture cut):
    # drop section fires them on every beat, between cuts too
    low_thr = np.percentile(low, 98.5)
    low_idx = np.where(low > low_thr)[0]
    low_events = []
    for i in low_idx:
        if not low_events or tt[i] - low_events[-1] > 0.25:
            low_events.append(float(tt[i]))
    low_imp = np.array([t for t in low_events if t >= drop])
    low_imp_rate = float(len(low_imp) / max(1e-6, dur - drop))
    hi_ev = []
    thr_hi = np.percentile(hi, 96)
    gi = np.where(hi > thr_hi)[0]
    for i in gi:
        if not hi_ev or tt[i] - hi_ev[-1] > 0.12:
            hi_ev.append(float(tt[i]))
    hi_rate_drop = float(sum(1 for t in hi_ev if t >= drop) / max(1e-6, dur - drop))

    sync_ok = sum(1 for s in sync if s["strong_onset"])
    low_ok = sum(1 for s in sync if s["low_burst"])
    iv = np.diff(cut_times) if len(cut_times) > 1 else np.array([0.0])

    loud = loudness(a.video) if info["has_audio"] else {}
    res = {
        "file": os.path.abspath(a.video),
        "format": info,
        "grid": {"beat_s": beat, "phase_s": phase, "bpm": round(60.0 / beat, 1), "eighth_s": round(beat / 2, 4),
                 "fit": fit},
        "picture": {
            "cuts": int(len(cut_times)),
            "cut_rate_per_s": round(len(cut_times) / max(1e-6, dur), 2),
            "cut_times": [round(float(t), 2) for t in cut_times],
            "intervals": {"min": round(float(iv.min()), 2), "median": round(float(np.median(iv)), 2),
                          "mean": round(float(iv.mean()), 2), "p75": round(float(np.percentile(iv, 75)), 2),
                          "max": round(float(iv.max()), 2)},
        },
        "alignment": align,
        "sync": {"strong_onset_within_70ms": sync_ok, "low_impact_within_70ms": low_ok,
                 "of_cuts": len(sync),
                 "pct_strong": round(100.0 * sync_ok / max(1, len(sync)), 1),
                 "cuts": sync},
        "sections": {"groove": sec["groove"], "dip": sec["dip"], "build": sec["build"], "drop": sec["drop"],
                     "params": {"dip": round(dip, 2), "dip_end": round(dip_end, 2), "drop": round(drop, 2)}},
        "drop_fireworks": {"low_impacts": int(len(low_imp)), "low_impacts_per_s": round(low_imp_rate, 2), "low_impacts_all": [round(float(t),2) for t in low_events],
                           "high_transients_per_s": round(hi_rate_drop, 2),
                           "drop_cuts": int(len(drop_cuts))},
        "audio": {"loudness": loud, "rms1s_db": [round(float(v), 1) for v in rms1]},
        "sync_summary": {
            "cut_has_strong_onset_pct": round(100.0 * sync_ok / max(1, len(sync)), 1),
            "cut_has_low_impact_pct": round(100.0 * low_ok / max(1, len(sync)), 1),
        },
    }

    # ---- print
    g = res["grid"]; p = res["picture"]; al = res["alignment"]; S = res["sections"]
    print(f"file      {a.video}  {info['width']}x{info['height']} {info['fps']}fps  {dur:.2f}s")
    print(f"grid      {g['bpm']} BPM  beat {g['beat_s']}s  phase {g['phase_s']}s  eighth {g['eighth_s']}s")
    print(f"cuts      {p['cuts']}  ({p['cut_rate_per_s']}/s; interval min/median/mean/p75/max = {p['intervals']['min']}/{p['intervals']['median']}/{p['intervals']['mean']}/{p['intervals']['p75']}/{p['intervals']['max']} s)")
    print(f"on-grid   beat +-60ms {al['on_beat_60ms']}/{al['cuts']}  +-80ms {al['on_beat_80ms']}/{al['cuts']}  eighth +-60ms {al['on_eighth_60ms']}/{al['cuts']}  median resid {al['median_abs_resid_s']}s")
    print(f"sync      strong onset at cut: {sync_ok}/{len(sync)} ({res['sync_summary']['cut_has_strong_onset_pct']}%)   low impact at cut: {low_ok}/{len(sync)}")
    for name in ("groove", "dip", "build", "drop"):
        s = S[name]
        print(f"  {name:6s} {s['t0']:6.2f}-{s['t1']:6.2f}s  cuts {s['cut_rate_per_s']}/s  onsets {s['onset_density_per_s']}/s  rms {s['rms_db']} dB")
    print(f"drop      low impacts {res['drop_fireworks']['low_impacts']} ({res['drop_fireworks']['low_impacts_per_s']}/s)  high transients {res['drop_fireworks']['high_transients_per_s']}/s")
    print(f"loudness  I={loud.get('lufs')} LUFS  LRA={loud.get('lra')} LU  TP={loud.get('true_peak_dbfs')} dBFS")

    if a.qa:
        checks = []

        def chk(name, ok, val, good):
            checks.append({"name": name, "status": "PASS" if ok is True else ("WARN" if ok == "warn" else "FAIL"), "value": val, "good": good})

        med = p["intervals"]["median"]
        chk("median cut interval", 1.0 <= med <= 2.3, f"{med}s", "1.0-2.3 s")
        chk("max cut gap", p["intervals"]["max"] <= 5.0, f"{p['intervals']['max']}s", "<= 5.0 s")
        r80 = al["on_beat_80ms"] / max(1, al["cuts"])
        chk("cuts on beat grid (+-80ms)", r80 >= 0.70, f"{al['on_beat_80ms']}/{al['cuts']} = {r80:.0%}", ">= 70%")
        so = sync_ok / max(1, len(sync))
        chk("cut has strong onset (+-70ms)", so >= 0.80, f"{so:.0%}", ">= 80%")
        d_dip = S["dip"]["rms_db"] - S["groove"]["rms_db"]
        chk("dip quieter than groove", d_dip <= -4.0, f"{d_dip:+.1f} dB", "<= -4 dB")
        d_drop = S["drop"]["rms_db"] - S["groove"]["rms_db"]
        chk("drop louder than groove", d_drop >= 0.0, f"{d_drop:+.1f} dB", ">= 0 dB")
        od = S["drop"]["onset_density_per_s"] / max(0.01, S["groove"]["onset_density_per_s"])
        chk("drop onset density vs groove", od >= 1.10, f"x{od:.2f}", ">= 1.10x")
        chk("drop low impacts", res["drop_fireworks"]["low_impacts_per_s"] >= 1.5, f"{res['drop_fireworks']['low_impacts_per_s']}/s", ">= 1.5/s")
        lra = loud.get("lra")
        chk("loudness range (LRA)", lra is not None and 4.0 <= lra <= 9.5, f"{lra} LU", "4-9.5 LU")
        tp = loud.get("true_peak_dbfs")
        chk("true peak", (tp is not None and tp <= -1.5) if tp is not None else False, f"{tp} dBFS", "<= -1.5 dBTP")
        lu = loud.get("lufs")
        chk("integrated loudness", lu is not None and -15.5 <= lu <= -11.5, f"{lu} LUFS", "-15.5 .. -11.5 LUFS (delivery target -13.5)")
        res["qa"] = checks
        print("QA")
        for c in checks:
            print(f"  [{c['status']:4s}] {c['name']:34s} {c['value']}  (good: {c['good']})")

    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print("json →", a.json)


if __name__ == "__main__":
    main()
