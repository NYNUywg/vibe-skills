#!/usr/bin/env python3
"""bgm_sync.py - lock a measured BGM track (bgm_structure.py) to the film's bar grid.

    uv run --with numpy python bgm_sync.py assets/bgm/track.mp3 sound/bgm-map.json \
        --out assets/bgm-synced.wav --plan sound/bgm-plan.json \
        --film-b0 0.092 --film-bar 4.2514 --length 161 \
        --title-bar 4 --dip-bar 18 --twist-bar 22 --end-bar 37

The film lives on the campaign bar grid (title bar 4, dip bar 18, twist bar 22 = the 爆点,
end card bar 37). The track's own anchors (title lift, dip, drop, outro) come from bgm-map.json.

What it does, in order of preference:
  1. Anchor the track's title lift to the film's title bar, and the track's drop to the film's
     twist bar. If the two anchors give (almost) the same offset, the track is simply trimmed
     at the head (or delayed) and faded from the end-card bar to the last frame. No splice.
  2. If the drop sits LATER than the twist on the anchored track (the common case for a longer
     arrangement or a different mix), the bars between the film's dip bar and the track's drop
     are skipped: the film's dip plays the track's genuine descent (the bars before its drop),
     and the drop lands on the twist downbeat. One splice, 20 ms equal-power crossfade, placed
     just before the dip's downbeat so the downbeat kick is not clipped.
  3. If the drop sits EARLIER than the twist, the track cannot be fixed by cutting: exit 2 with
     the measured numbers. Retime the film or pick the drop's position from the map first.

Everything is cut in the 48 kHz stereo domain from the decoded track, so the output is
sample-accurate to the same seconds the map printed. Level is left untouched (the composition
applies data-volume, e.g. 0.62); use --gain-db only for an offline mix.
"""
import argparse
import json
import subprocess
import sys
import wave

import numpy as np

SR = 48000


def decode_stereo(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def write_wav(path, x, sr=SR):
    y = np.clip(x, -1.0, 1.0)
    y = np.round(y * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(y.tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("map")
    ap.add_argument("--out", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--film-b0", type=float, default=0.092)
    ap.add_argument("--film-bar", type=float, default=4.2514)
    ap.add_argument("--length", type=float, default=161.0)
    ap.add_argument("--title-bar", type=float, default=4)
    ap.add_argument("--dip-bar", type=float, default=18)
    ap.add_argument("--twist-bar", type=float, default=22)
    ap.add_argument("--end-bar", type=float, default=37)
    ap.add_argument("--xfade", type=float, default=0.020)
    ap.add_argument("--max-peak", type=float, default=-1.0, help="scale the file so its sample peak sits here (dBFS); the composition volume then sets the mix level")
    ap.add_argument("--no-splice", action="store_true")
    ap.add_argument("--lead", type=float, default=0.0, help="extra seconds by which the track's drop should precede the twist (default 0)")
    a = ap.parse_args()

    m = json.load(open(a.map))
    sec = m["sections"]
    G = m["grid"]
    B0, BAR = G["b0"], G["bar"]
    dur = m["duration"]
    ft = lambda n: a.film_b0 + a.film_bar * n  # film bar time
    film_title, film_dip, film_twist, film_end = ft(a.title_bar), ft(a.dip_bar), ft(a.twist_bar), ft(a.end_bar)
    want_drop = film_twist - a.lead

    warnings, plan_ok = [], True
    if not sec.get("drop"):
        sys.exit("bgm_sync: the map has no drop (no clear bar-to-bar rise after the first quarter). "
                 "This track has no 爆点 to lock; pick a section from the bar table by hand.")
    drop_n = sec["drop"]["t"]
    title_n = sec["title_lift"]["t"] if sec.get("title_lift") else None
    d_title = (title_n - film_title) if title_n is not None else None
    d_drop = drop_n - want_drop
    drift = (d_drop - d_title) if d_title is not None else 0.0
    skip_bars = int(round(drift / BAR))
    top = title_n if title_n is not None else drop_n
    nframes = int(round(a.length * SR))
    out = np.zeros((nframes, 2))
    segments = []

    def put(seg_film0, native0, length, fade_in=0.0, fade_out=0.0, tag=""):
        i0 = int(round(seg_film0 * SR))
        j0 = int(round(native0 * SR))
        n = int(round(length * SR))
        if j0 < 0:
            n += j0
            i0 -= j0
            j0 = 0
        n = min(n, nframes - i0, len(track) - j0)
        if n <= 0:
            return None
        seg = track[j0:j0 + n].copy()
        if fade_in > 0:
            k = min(n, int(round(fade_in * SR)))
            seg[:k] *= np.sin(0.5 * np.pi * np.arange(k) / k)[:, None]
        if fade_out > 0:
            k = min(n, int(round(fade_out * SR)))
            seg[-k:] *= np.cos(0.5 * np.pi * np.arange(k) / k)[:, None]
        out[i0:i0 + n] += seg
        return {"tag": tag, "film": [round(i0 / SR, 3), round((i0 + n) / SR, 3)],
                "native": [round(j0 / SR, 3), round((j0 + n) / SR, 3)]}

    track = decode_stereo(a.audio)
    if len(track) < dur * SR * 0.8:
        warnings.append(f"track is {len(track)/SR:.1f}s, close to or shorter than the film")

    xf = a.xfade
    if abs(drift) <= 0.30 * BAR or a.no_splice:
        # no structural mismatch: trim/delay the whole track
        d = (d_title + d_drop) / 2 if d_title is not None else d_drop
        if abs(drift) > 0.10 * BAR:
            warnings.append(f"anchors disagree by {drift:+.2f}s ({drift/BAR:+.2f} bars); no-splice or single-offset mode - "
                            f"the drop lands {drift:+.2f}s {'late' if drift>0 else 'early'} on the twist")
        s = put(0.0, d, a.length, tag="whole track")
        if s:
            segments.append(s)
        mode = "single-offset"
    elif drift > 0:
        # the drop comes later than the twist on the anchored track: skip bars at the dip
        k_dip = int(round((film_dip + d_drop - B0) / BAR))
        k_drop = sec["drop"]["bar"]
        k_title = sec["title_lift"]["bar"] if sec.get("title_lift") else 0
        if k_dip <= k_title + 2 or k_dip >= k_drop:
            sys.exit(f"bgm_sync: cannot place a skip at the dip (dip maps to native bar {k_dip}, title {k_title}, drop {k_drop})")
        native_dip = B0 + k_dip * BAR               # the descent's downbeat on the tail grid
        T_s = (native_dip - xf) - d_drop            # film time where the tail segment (with pre-roll) starts
        head_end_native = T_s + xf + d_title
        if head_end_native > native_dip - xf - 0.5:
            sys.exit(f"bgm_sync: no room to splice (head would end at native {head_end_native:.2f}s, dip is {native_dip:.2f}s)")
        # segment 1: film [0, T_s + xf) from native + d_title, fading out over the last xf
        s1 = put(0.0, d_title, T_s + xf, fade_out=xf, tag="head")
        # segment 2: film [T_s, length) from native dip - xf, fading in over the first xf
        s2 = put(T_s, native_dip - xf, a.length - T_s, tag="dip-onwards")
        segments += [s for s in (s1, s2) if s]
        mode = "splice-at-dip"
        skip_a, skip_b = head_end_native, native_dip - xf
        splice_native = skip_b
        warnings.append(f"skip native {skip_a:.2f}-{skip_b:.2f}s ({skip_b-skip_a:.2f}s, ~{round((skip_b-skip_a)/BAR)} bars); "
                        f"film dip bar {a.dip_bar:g} now plays the track's descent from native bar {k_dip} (native {native_dip:.2f}s)")
    else:
        plan_ok = False
        print(f"bgm_sync: the track's drop ({drop_n:.2f}s) is {-drift:.2f}s ({-drift/BAR:.2f} bars) EARLIER than the film's twist "
              f"after the title anchor ({film_twist:.2f}s). Cutting cannot move a drop later - "
              f"retime the film (twist becomes bar {a.twist_bar + drift/BAR:+.2f}) or use --no-splice to accept the mismatch.")
        sys.exit(2)

    # fade the bed out from the end-card bar to the last frame
    fade_s = a.length - film_end
    if fade_s > 0.05:
        i0 = int(round(film_end * SR))
        u = np.arange(nframes - i0) / max(1, nframes - i0 - 1)
        out[i0:] *= (0.5 * (1 + np.cos(np.pi * u)))[:, None]
    peak0 = float(np.max(np.abs(out)))
    native_peak_db = 20 * np.log10(peak0 + 1e-9)
    scale_db = a.max_peak - native_peak_db
    out *= 10 ** (scale_db / 20)
    peak = float(np.max(np.abs(out)))

    # what the film will hear, on the film grid
    def film_of(native_t):
        if mode == "single-offset":
            return native_t - d
        return native_t - d_title if native_t < splice_native else native_t - d_drop

    anchors = {
        "title_lift": {"native": round(title_n, 3) if title_n is not None else None,
                       "film": round(film_of(title_n), 3) if title_n is not None else None,
                       "film_bar": a.title_bar, "film_target": round(film_title, 3)},
        "dip": {"native_from_bar": k_dip if mode == "splice-at-dip" else None,
                "film": round(film_of(B0 + (k_dip if mode == "splice-at-dip" else 0) * BAR), 3) if mode == "splice-at-dip" else None,
                "film_bar": a.dip_bar, "film_target": round(film_dip, 3)},
        "drop": {"native": round(drop_n, 3), "native_onset": sec["drop"].get("onset"),
                 "film": round(film_of(drop_n), 3), "film_bar": a.twist_bar, "film_target": round(film_twist, 3)},
        "outro": {"native": round(sec["outro"]["t"], 3) if sec.get("outro") else None,
                  "film": round(film_of(sec["outro"]["t"]), 3) if sec.get("outro") else None,
                  "film_bar": a.end_bar, "film_target": round(film_end, 3)},
    }
    if anchors["outro"]["film"] is not None:
        d_out = anchors["outro"]["film"] - film_end
        if d_out < -0.5 * a.film_bar:
            warnings.append(f"the track's outro fades {abs(d_out):.2f}s (~{abs(d_out)/a.film_bar:.1f} bars) before the end-card bar")
        elif d_out > 0.5 * a.film_bar:
            warnings.append(f"the track is still at full level at the end-card bar; the fade {film_end:.2f}-{a.length:.2f}s cuts it")
    plan = {"ok": plan_ok, "mode": mode, "audio": a.audio, "map": a.map, "out": a.out,
            "file_peak_dbfs": round(a.max_peak, 2), "file_scale_db": round(scale_db, 2),
            "native_peak_dbfs": round(native_peak_db, 2),
            "film": {"b0": a.film_b0, "bar": a.film_bar, "length": a.length, "title_bar": a.title_bar,
                     "dip_bar": a.dip_bar, "twist_bar": a.twist_bar, "end_bar": a.end_bar},
            "track": {"b0": B0, "bar": BAR, "duration": dur},
            "offsets": {"title": None if d_title is None else round(d_title, 3), "drop": round(d_drop, 3),
                        "drift_s": round(drift, 3), "drift_bars": round(drift / BAR, 2)},
            "segments": segments, "anchors": anchors, "fade_out": [round(film_end, 3), a.length],
            "warnings": warnings}
    with open(a.plan, "w") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    write_wav(a.out, out)

    print(f"mode: {mode}   offsets: title {d_title if d_title is None else round(d_title,3)}s, drop {d_drop:.3f}s, drift {drift:+.3f}s ({drift/BAR:+.2f} bars)")
    for s in segments:
        print(f"  {s['tag']:13s} film {s['film'][0]:7.3f}-{s['film'][1]:7.3f}s  <-  native {s['native'][0]:7.3f}-{s['native'][1]:7.3f}s")
    print(f"  anchors on the film grid: title lift {anchors['title_lift']['film']}s (bar {a.title_bar} = {film_title:.3f}), "
          f"drop {anchors['drop']['film']}s (bar {a.twist_bar} = {film_twist:.3f}), outro {anchors['outro']['film']}s (bar {a.end_bar} = {film_end:.3f})")
    print(f"  file scaled {scale_db:+.2f} dB to a {a.max_peak:g} dBFS sample peak (native {native_peak_db:+.2f} dBFS, "
          f"else int16 would clip); pick the mix volume as 10^((target_gain_db - file_scale_db)/20), e.g. target -4.2 dB -> {10**((-4.2-scale_db)/20):.3f}")
    print(f"  wrote {a.out} ({nframes/SR:.2f}s) and {a.plan}" + (f"  [{len(warnings)} warnings]" if warnings else ""))
    for w in warnings:
        print("  WARN " + w)


if __name__ == "__main__":
    main()
