#!/usr/bin/env python3
"""batch.py - run the 爆点/卡点 pipeline over several episodes from one manifest.

    python3 batch.py --manifest batch.json               # run every episode, every step
    python3 batch.py --manifest batch.json --dry-run     # print the commands only
    python3 batch.py --manifest batch.json --only episode-a --steps sync,wire,check
    python3 batch.py --check-ready                       # verify tools this script needs

Manifest (paths are relative to the manifest's folder):
{
  "defaults": {"target_gain_db": -4.2, "length": 161, "film_b0": 0.092, "film_bar": 4.2514,
               "title_bar": 4, "dip_bar": 18, "twist_bar": 22, "end_bar": 37, "flash_opacity": 0.72},
  "episodes": [
    {"slug": "episode-a", "dir": "videos/episode-a", "audio": "videos/episode-a/assets/bgm/track.mp3"},
    {"slug": "episode-b", "dir": "videos/episode-b", "audio": "videos/episode-b/assets/bgm/other.mp3", "no_flash": true, "target_gain_db": -5}
  ]
}

Steps, in order: analyze -> sync -> wire -> check -> render -> mux -> measure.
  analyze   bgm_structure.py  -> sound/bgm-map.json, sound/BGM.md
  sync      bgm_sync.py       -> assets/bgm-synced.wav, sound/bgm-plan.json   (skips when an episode has no audio)
  wire      wire_bgm.py       -> <audio id="bgm"> + #flash in index.html / js/main.js
  check     hyperframes check (must pass before a 3-minute render)
  render    hyperframes render -> renders/<slug>_<date>.mp4
  mux       ffmpeg            -> renders/<slug>_<date>_sfx-only.mp4 (the SFX-only delivery for 抖音/快手/视频号)
  measure   ffmpeg ebur128    -> sound/MIX.md + the batch report
An episode without "audio" runs only check/render/mux/measure (an episode that keeps the campaign track
or has no BGM step). A failure is recorded and the batch moves on to the next episode.
"""
import argparse
import datetime
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ["analyze", "sync", "wire", "check", "render", "mux", "measure"]
HF = ["npx", "--yes", "hyperframes@0.8.183"]


def run(cmd, cwd, dry, log=None, timeout=3600):
    line = " ".join(shlex.quote(c) for c in cmd)
    if dry:
        print(f"    [dry] {line}")
        return 0, ""
    t0 = time.time()
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    out = (p.stdout or "") + (p.stderr or "")
    if log:
        with open(log, "a") as f:
            f.write(f"$ {line}\n{out}\n[exit {p.returncode} · {time.time()-t0:.1f}s]\n\n")
    return p.returncode, out


def ebur128(path):
    p = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = p.stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", txt)
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", txt)
    lra = re.findall(r"LRA:\s+(-?[\d.]+) LU", txt)
    return {"lufs": float(i[-1]) if i else None, "true_peak_dbfs": float(tp[-1]) if tp else None,
            "lra": float(lra[-1]) if lra else None}


def check_ready():
    missing = [t for t in ("ffmpeg", "uv", "npx", "node") if not shutil.which(t)]
    if missing:
        print("missing tools: " + ", ".join(missing))
        return 1
    print("tools ok: ffmpeg, uv, npx, node")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest")
    ap.add_argument("--only", help="comma-separated slugs")
    ap.add_argument("--steps", help="comma-separated subset of " + ",".join(STEPS))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check-ready", action="store_true")
    ap.add_argument("--skip-render", action="store_true")
    ap.add_argument("--date", help="delivery date suffix (default today)")
    a = ap.parse_args()
    if a.check_ready:
        sys.exit(check_ready())
    if not a.manifest:
        ap.error("--manifest is required (or --check-ready)")

    mpath = os.path.abspath(a.manifest)
    root = os.path.dirname(mpath)
    man = json.load(open(mpath))
    dflt = man.get("defaults", {})
    only = set(a.only.split(",")) if a.only else None
    steps = [s for s in STEPS if s in (a.steps.split(",") if a.steps else STEPS)]
    if a.skip_render:
        steps = [s for s in steps if s not in ("render", "mux", "measure")]
    date = a.date or datetime.date.today().isoformat()
    report = ["# Batch report · 爆点卡点 pipeline\n", f"- manifest: `{mpath}` · date {date} · steps {', '.join(steps)}\n"]
    failed = 0
    for ep in man["episodes"]:
        cfg = {**dflt, **ep}
        slug = cfg["slug"]
        if only and slug not in only:
            continue
        d = os.path.join(root, cfg["dir"])
        audio = os.path.join(root, cfg["audio"]) if cfg.get("audio") else None
        if not os.path.isdir(d):
            print(f"[{slug}] SKIP: {d} does not exist")
            report.append(f"\n## {slug}\n- SKIP: project dir {cfg['dir']} does not exist\n")
            failed += 1
            continue
        print(f"[{slug}] {d}")
        rep = [f"\n## {slug}\n", f"- dir: `{cfg['dir']}` · audio: `{cfg.get('audio') or '(none)'}`\n"]
        ok = True
        volume = cfg.get("volume")
        state = {}

        def step(name, fn):
            nonlocal ok
            if name not in steps or not ok:
                return
            try:
                msg = fn()
                print(f"  {name}: {msg}")
                rep.append(f"- {name}: {msg}\n")
            except Exception as e:  # record and move on to the next episode
                ok = False
                print(f"  {name}: FAILED - {e}")
                rep.append(f"- {name}: FAILED - {e}\n")

        if "analyze" in steps and audio and "sync" in steps:
            def do_analyze():
                if not os.path.exists(audio):
                    raise RuntimeError(f"audio not found: {audio}")
                cmd = ["uv", "run", "--quiet", "--with", "numpy", "--with", "scipy", "python", os.path.join(HERE, "bgm_structure.py"),
                       audio, "--out", os.path.join(d, "sound", "bgm-map.json"), "--md", os.path.join(d, "sound", "BGM.md")]
                rc, out = run(cmd, d, a.dry_run)
                if rc != 0:
                    raise RuntimeError("bgm_structure.py failed: " + out.strip()[-300:])
                mp = json.load(open(os.path.join(d, "sound", "bgm-map.json")))
                s = mp["sections"]
                state["map"] = mp
                return (f"grid bar {mp['grid']['bar']:.4f}s B0 {mp['grid']['b0']:.3f}s · title bar {s['title_lift']['bar'] if s.get('title_lift') else '-'} @ "
                        f"{s['title_lift']['t'] if s.get('title_lift') else '-'}s · drop bar {s['drop']['bar'] if s.get('drop') else '-'} @ "
                        f"{s['drop']['t'] if s.get('drop') else '-'}s · outro {s['outro']['t'] if s.get('outro') else '-'}s")
            step("analyze", do_analyze)

        if "sync" in steps and audio:
            def do_sync():
                mp = state.get("map") or json.load(open(os.path.join(d, "sound", "bgm-map.json")))
                if not mp["sections"].get("drop"):
                    raise RuntimeError("no drop in the track's map; not syncing")
                cmd = ["uv", "run", "--quiet", "--with", "numpy", "python", os.path.join(HERE, "bgm_sync.py"),
                       audio, os.path.join(d, "sound", "bgm-map.json"),
                       "--out", os.path.join(d, "assets", "bgm-synced.wav"), "--plan", os.path.join(d, "sound", "bgm-plan.json"),
                       "--film-b0", str(cfg["film_b0"]), "--film-bar", str(cfg["film_bar"]), "--length", str(cfg["length"]),
                       "--title-bar", str(cfg["title_bar"]), "--dip-bar", str(cfg["dip_bar"]),
                       "--twist-bar", str(cfg["twist_bar"]), "--end-bar", str(cfg["end_bar"])]
                rc, out = run(cmd, d, a.dry_run)
                if rc != 0:
                    raise RuntimeError("bgm_sync.py failed: " + out.strip()[-400:])
                if a.dry_run:
                    nonlocal volume
                    volume = round(10 ** ((cfg["target_gain_db"] - (-3.0)) / 20), 3)
                    return "planned"
                plan = json.load(open(os.path.join(d, "sound", "bgm-plan.json")))
                state["plan"] = plan
                volume = round(10 ** ((cfg["target_gain_db"] - plan["file_scale_db"]) / 20), 3)
                return (f"{plan['mode']} · drift {plan['offsets']['drift_s']:+.2f}s · title {plan['anchors']['title_lift']['film']}s (target {plan['anchors']['title_lift']['film_target']}) · "
                        f"drop {plan['anchors']['drop']['film']}s (target {plan['anchors']['drop']['film_target']}) · outro {plan['anchors']['outro']['film']}s · "
                        f"volume {volume} ({cfg['target_gain_db']:+.1f} dB net) · {len(plan['warnings'])} warning(s)")
            step("sync", do_sync)

        if "wire" in steps and ("sync" in steps) and audio and volume is not None:
            def do_wire():
                cmd = ["python3", os.path.join(HERE, "wire_bgm.py"), "--dir", d, "--src", "assets/bgm-synced.wav",
                       "--duration", str(cfg["length"]), "--volume", str(volume),
                       "--flash-bar", str(cfg["twist_bar"]), "--flash-opacity", str(cfg.get("flash_opacity", 0.72))]
                if cfg.get("no_flash"):
                    cmd.append("--no-flash")
                rc, out = run(cmd, d, a.dry_run)
                if rc != 0:
                    raise RuntimeError(out.strip()[-300:])
                if a.dry_run:
                    return "planned"
                return out.strip().splitlines()[-1]
            step("wire", do_wire)

        if "check" in steps:
            def do_check():
                rc, out = run(HF + ["check"], d, a.dry_run)
                if rc != 0:
                    raise RuntimeError("check failed: " + " | ".join(l.strip() for l in out.splitlines() if "error" in l.lower())[:300])
                m = re.search(r"(\d+) errors?, (\d+) warnings?", out)
                return "passed" + (f" ({m.group(0)})" if m else "")
            step("check", do_check)

        full = os.path.join(d, "renders", f"{slug}_{date}.mp4")
        sfx = os.path.join(d, "renders", f"{slug}_{date}_sfx-only.mp4")
        if "render" in steps:
            def do_render():
                os.makedirs(os.path.join(d, "renders"), exist_ok=True)
                rc, out = run(HF + ["render", "-o", full], d, a.dry_run, log=os.path.join(d, "renders", "render.log"))
                if rc != 0:
                    raise RuntimeError("render failed: " + out.strip()[-300:])
                m = re.search(r"rendered in ([\d.]+s)", out)
                return f"{os.path.relpath(full, root)}" + (f" · {m.group(1)}" if m else "")
            step("render", do_render)

        if "mux" in steps:
            def do_mux():
                stem = os.path.join(d, "assets", "sfx-mix.wav")
                if not os.path.exists(stem):
                    raise RuntimeError("assets/sfx-mix.wav missing")
                if not os.path.exists(full):
                    raise RuntimeError(f"{full} missing (run render first)")
                cmd = ["ffmpeg", "-y", "-nostdin", "-v", "error", "-i", full, "-i", stem, "-map", "0:v", "-map", "1:a",
                       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", sfx]
                rc, out = run(cmd, d, a.dry_run)
                if rc != 0:
                    raise RuntimeError(out.strip()[-300:])
                return f"{os.path.relpath(sfx, root)} (stem only, for 抖音/快手/视频号 with 原声 on)"
            step("mux", do_mux)

        if "measure" in steps:
            def do_measure():
                if a.dry_run:
                    return "planned"
                res = {}
                for tag, p in (("full", full), ("sfx-only", sfx)):
                    if os.path.exists(p):
                        res[tag] = ebur128(p)
                md = [f"# Mix measurements · {slug} ({date})\n", "| file | integrated LUFS | true peak dBTP | LRA |", "|---|---|---|---|"]
                for tag, r in res.items():
                    md.append(f"| {tag} | {r['lufs']} | {r['true_peak_dbfs']} | {r['lra']} |")
                os.makedirs(os.path.join(d, "sound"), exist_ok=True)
                with open(os.path.join(d, "sound", "MIX.md"), "w") as f:
                    f.write("\n".join(md) + "\n")
                return " · ".join(f"{t}: {r['lufs']} LUFS / {r['true_peak_dbfs']} dBTP" for t, r in res.items()) or "no files"
            step("measure", do_measure)

        if not ok:
            failed += 1
        report += rep
    report.append(f"\n---\n- episodes failed: {failed}\n")
    if not a.dry_run:
        with open(os.path.join(root, "batch-report.md"), "w") as f:
            f.write("".join(report))
        print(f"\nreport: {os.path.join(root, 'batch-report.md')}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
