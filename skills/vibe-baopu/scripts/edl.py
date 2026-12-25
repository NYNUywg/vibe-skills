#!/usr/bin/env python3
"""edl.py — validate a beat-grid EDL and derive cue times / a review table.

    python3 edl.py edl.json --cues build/cues.json --table review/edl.md
    python3 edl.py edl.json --check        # exit 1 on any error

edl.json shape (see references/edl-template.md):
{
  "bpm": 131.9, "beat_s": 0.455, "phase_s": 0.02, "dur_beats": 126,
  "sections": {"groove": {"from_beat": 0, "to_beat": 75}, "dip": {...},
               "build": {...}, "drop": {"from_beat": 106, "to_beat": 126}},
  "cuts": [{"beat": 0, "kind": "hook", "shot": "...", "change": "...",
            "punch": "impact", "sfx": [{"name": "impact", "gain_db": -2}]}],
  "captions": [{"from": 0, "to": 3, "text": "...", "hi": "..."}]
}

Conventions
  - every cut beat is a multiple of 1/8 beat (GRID = 0.125)
  - cuts are sorted; the first cut is at beat 0
  - every non-dip cut names at least one sfx; dip cuts may use [] or "silent": true
  - `pop` / `pop-high` / `pop-low` are banned and rejected; EDL may add more via "sfx_banned"
  - per-episode recipes live in `sfx_<slug>.py` (declared by "sfx_kit": "<slug>");
    pass their onsets with --onsets so they validate and align
  - the drop section must open on a cut whose beat == sections.drop.from_beat
  - cue times are derived: t = phase_s + beat * beat_s (+ offset_ms)
"""
import argparse
import json
import os
import sys

GRID = 0.125
# Globally banned SFX family (user request 2026-12-24): the bubble-ish `pop` trio.
# Kept out of the base synth; EDLs may also declare "sfx_banned": [...] to add more.
BANNED_SFX = {"pop", "pop-high", "pop-low"}
# peak position inside each synthetic recipe (seconds from file start) — used to
# back off the cue so the peak lands on the cut. Override with --onsets JSON.
ONSET_S = {
    "whoosh": 0.14, "whoosh-short": 0.065, "whoosh-long": 0.24,
    "impact": 0.012, "impact-short": 0.010, "boom": 0.012,
    "tick": 0.004, "tick-high": 0.003,
    "chime": 0.010, "chime-low": 0.010, "sparkle": 0.012,
    "riser": 1.76, "riser-short": 0.88,
    "rip": 0.006, "glitch": 0.008,
}


def t_of(beat, beat_s, phase_s):
    return phase_s + float(beat) * float(beat_s)


def beat_of(t, beat_s, phase_s):
    return (float(t) - float(phase_s)) / float(beat_s)


def on_grid(b):
    return abs(b / GRID - round(b / GRID)) < 1e-6


def section_at(beat, sections):
    for name in ("groove", "dip", "build", "drop"):
        s = sections.get(name)
        if s is not None and s["from_beat"] <= beat < s["to_beat"]:
            return name
    return None


def validate(edl, onsets=None):
    errs, warns = [], []
    beat_s = float(edl["beat_s"]); phase = float(edl.get("phase_s", 0.0))
    dur_beats = float(edl["dur_beats"]); sec = edl.get("sections") or {}
    cuts = edl.get("cuts") or []

    if not cuts:
        errs.append("no cuts")
        return errs, warns

    prev = -1.0
    banned = set(BANNED_SFX) | set(edl.get("sfx_banned") or [])
    for i, c in enumerate(cuts):
        b = float(c.get("beat", -1))
        tag = f"cut[{i}] beat={b}"
        if not on_grid(b):
            errs.append(f"{tag}: off 1/8-beat grid")
        if b <= prev:
            errs.append(f"{tag}: not strictly increasing (prev {prev})")
        if b < 0 or b >= dur_beats:
            errs.append(f"{tag}: outside 0..{dur_beats}")
        prev = b
        sec_at = section_at(b, sec)
        if sec_at is None and sec:
            errs.append(f"{tag}: not inside any section")
        # sound on every jump (dip may whisper or stay silent deliberately)
        sfx = c.get("sfx") or []
        nxt = cuts[i + 1]["beat"] if i + 1 < len(cuts) else dur_beats
        gap_beats = nxt - b
        if not sfx and sec_at != "dip" and not c.get("silent"):
            errs.append(f"{tag} ({sec_at}): no sfx on a visual jump")
        if sec_at != "dip" and gap_beats > 5.0:
            warns.append(f"{tag}: {gap_beats:.2f} beats ({gap_beats * beat_s:.2f}s) with no jump (max 5.0)")
        for s in sfx:
            nm = s.get("name")
            if nm in banned:
                errs.append(f"{tag}: banned sfx {nm!r} (pop family / sfx_banned)")
                continue
            if onsets is not None and nm not in onsets:
                errs.append(f"{tag}: unknown sfx {nm!r}")
            if "gain_db" not in s:
                warns.append(f"{tag}: sfx {nm!r} has no gain_db")

    if abs(float(cuts[0]["beat"])) > 1e-9:
        errs.append("first cut must be at beat 0")
    if sec:
        if "dip" in sec and "drop" in sec and sec["dip"]["to_beat"] > sec["drop"]["from_beat"]:
            errs.append("dip ends after drop starts")
        drop = sec.get("drop")
        if drop:
            if not any(abs(float(c["beat"]) - drop["from_beat"]) < 1e-9 for c in cuts):
                errs.append("no cut on the drop downbeat (sections.drop.from_beat)")
            else:
                dc = next(c for c in cuts if abs(float(c["beat"]) - drop["from_beat"]) < 1e-9)
                names = {s["name"] for s in dc.get("sfx") or []}
                if not (names & {"impact", "impact-short", "boom"}):
                    warns.append("drop downbeat cut has no low impact sfx")
                if not any(abs(float(c["beat"]) - drop["from_beat"]) < 1e-9 and c.get("punch") == "drop" for c in cuts):
                    warns.append("drop downbeat cut should use punch: drop")

        # drop section: at least one low impact per beat (count impact-family cues)
        drop_beats = []
        for c in cuts:
            if section_at(float(c["beat"]), sec) in ("drop", "end"):
                for s in c.get("sfx") or []:
                    if s["name"] in ("impact", "impact-short", "boom"):
                        drop_beats.append(float(c["beat"]) + float(s.get("offset_ms", 0)) / 1000.0 / beat_s)
        if drop:
            span = float(drop["to_beat"]) - float(drop["from_beat"])
            need = max(1, int(span * 0.75))
            if len(drop_beats) < need:
                warns.append(f"drop has {len(drop_beats)} low impacts over {span:.0f} beats (want >= {need}, about one per beat)")
        # dip length
        if "dip" in sec:
            dl = (sec["dip"]["to_beat"] - sec["dip"]["from_beat"]) * beat_s
            if dl < 5.0:
                warns.append(f"dip is only {dl:.1f}s (want 8-14s, 2-4 bars)")

    # captions
    caps = edl.get("captions") or []
    if sec.get("drop"):
        db = float(sec["drop"]["from_beat"])
        for i, cp in enumerate(caps):
            if float(cp["from"]) < db < float(cp["to"]):
                warns.append(f"caption[{i}] crosses the drop downbeat (cut it at {db})")
        if caps and not any(abs(float(cp["from"]) - db) < 1e-6 for cp in caps):
            warns.append("no caption starts on the drop downbeat")
    for i, cp in enumerate(caps):
        if cp["to"] <= cp["from"]:
            errs.append(f"caption[{i}]: empty range")
    return errs, warns


def derive_cues(edl, onsets):
    beat_s = float(edl["beat_s"]); phase = float(edl.get("phase_s", 0.0))
    cues = []
    for c in edl.get("cuts") or []:
        cut_t = t_of(c["beat"], beat_s, phase)
        for s in c.get("sfx") or []:
            nm = s["name"]
            off = float(s.get("offset_ms", 0.0)) / 1000.0
            if nm in onsets:
                # place the file so its peak lands on the cut (+ optional offset)
                t = cut_t + off - float(onsets[nm])
            else:
                t = cut_t + off
            cues.append({"name": nm, "t": round(max(0.0, t), 4), "cut_t": round(cut_t, 4),
                         "gain_db": float(s.get("gain_db", -12.0)),
                         "pan": float(s.get("pan", 0.0)),
                         "section": section_at(float(c["beat"]), edl.get("sections") or {})})
    cues.sort(key=lambda q: q["t"])
    return cues


def markdown_table(edl):
    beat_s = float(edl["beat_s"]); phase = float(edl.get("phase_s", 0.0))
    sec = edl.get("sections") or {}
    out = ["| # | beat | t (s) | 段 | 画面新东西 | 音效 | 重音 |", "|---|---|---|---|---|---|---|"]
    for i, c in enumerate(edl.get("cuts") or [], 1):
        sfx = " + ".join(s["name"] for s in (c.get("sfx") or [])) or ("—（留白）" if c.get("silent") or section_at(float(c["beat"]), sec) == "dip" else "—")
        out.append(f"| {i} | {float(c['beat']):g} | {t_of(c['beat'], beat_s, phase):.2f} | {section_at(float(c['beat']), sec) or c.get('kind','')} | "
                   f"{c.get('change') or c.get('shot','')} | {sfx} | {c.get('punch','hard')} |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edl")
    ap.add_argument("--cues", default="", help="write derived cues JSON here")
    ap.add_argument("--table", default="", help="write EDL markdown review table here")
    ap.add_argument("--onsets", default="", help="JSON file overriding name→peak-offset seconds")
    ap.add_argument("--check", action="store_true", help="exit non-zero on errors")
    a = ap.parse_args()
    edl = json.load(open(a.edl, encoding="utf-8"))
    onsets = dict(ONSET_S)
    onsets_known = set(onsets)
    if a.onsets:
        onsets.update(json.load(open(a.onsets, encoding="utf-8")))
    errs, warns = validate(edl, onsets_known)
    if a.cues:
        os.makedirs(os.path.dirname(os.path.abspath(a.cues)), exist_ok=True)
        cues = derive_cues(edl, onsets)
        json.dump({"beat_s": edl["beat_s"], "phase_s": edl.get("phase_s", 0), "cues": cues},
                  open(a.cues, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"cues {len(cues)} → {a.cues}")
    if a.table:
        os.makedirs(os.path.dirname(os.path.abspath(a.table)), exist_ok=True)
        open(a.table, "w", encoding="utf-8").write(markdown_table(edl))
        print("table →", a.table)
    for e in errs:
        print("ERROR  ", e)
    for w in warns:
        print("WARN   ", w)
    cuts = edl.get("cuts") or []
    if cuts:
        iv = [float(cuts[i + 1]["beat"]) - float(cuts[i]["beat"]) for i in range(len(cuts) - 1)]
        iv = sorted(iv)
        print(f"cuts {len(cuts)} over {edl['dur_beats']} beats ({float(edl['dur_beats']) * float(edl['beat_s']):.2f}s); "
              f"interval median {iv[len(iv)//2]*float(edl['beat_s']):.2f}s; errors {len(errs)} warns {len(warns)}")
    if a.check and errs:
        sys.exit(1)


if __name__ == "__main__":
    main()
