#!/usr/bin/env python3
"""Cue sheet for GPT-Ada (Vibe知识大赏 format). Every cue names its cause on screen.

    python3 sound/make_cues.py          # writes sound/cues.json
    uv run --with numpy --with scipy python ../../.claude/skills/vibe-zhishi/scripts/sfx_mix.py sound/cues.json assets/sfx-mix.wav --report sound/REPORT.md

The picture is one pure function of t; the numbers in js/scenes.js and js/scenes-b.js are repeated here so the
sound lands on the same instant as the painted event (light before sound: peaks at / a frame after the picture).
Key: F major (F3 = 174.61 Hz), the campaign BGM's key. Beds sit 18-26 dB under the BGM; reveals are 10-16 dB under;
the one impact is the door-opening lift at bar 22 = 93.619 s.
"""
import json, os

B0, BEAT, BAR = 0.092, 1.0628, 4.2514
def bar(n): return round(B0 + BAR * n, 3)
T = {f"bar{n}": bar(n) for n in range(0, 38)}
# snapped narration anchors used in the scenes
T14 = 148.89   # 金句 (bar 35)
T36 = 153.14   # chat opens (bar 36)

# Level trim per generator, judged from sound/REPORT.md against the BGM at 0.62 (beds -34..-30 dBFS peak,
# reveals -24..-19, ticks -34..-28, the lift impact -9). Kept in one place so the stem can be re-levelled in a line.
SHIFT = {"room_tone": 14, "hum": 12, "wind": 5, "brass_tick": 6, "settle": 4, "bell": 4, "soft_piano": 4,
         "pluck": 5, "chord": 4, "swell": 6, "scratch": 5, "dust": 4, "gliss_noise": 5, "rumble": 2, "crackle": 5}
EXTRA = {"lift-impact": 7, "dip-in": 3, "title-bloom": 8, "glimmer": 9, "world-swell": 9, "chat-push": 9,
         "open-swell": 8, "lift-swell": 4}

cues = []
def cue(cid, at, gen, gain, dur=None, pan=0.0, **kw):
    gain = gain + SHIFT.get(gen, 0) + EXTRA.get(cid, 0)
    c = {"id": cid, "at": at, "gen": gen, "gain_db": gain, "pan": pan}
    if dur is not None: c["dur"] = dur
    args = kw.pop("args", None)
    if args: c["args"] = args
    c.update(kw)
    cues.append(c)

# ------------------------------------------------------------------ beds (felt, not heard): -38..-44 dB
cue("bed-vault", 0.10, "room_tone", -42, 17.4, fade_in=0.4, fade_out=0.8, lp=3000, args={"seed": 11})
cue("hum-vault", 0.10, "hum", -40, 17.3, fade_in=0.8, fade_out=0.8, args={"seed": 12, "f0": 48.0, "harmonics": [1, 0.4, 0.2], "am": 0.2})
cue("bed-chip", 29.6, "room_tone", -43, 17.4, fade_in=0.6, fade_out=0.7, lp=3500, args={"seed": 13})
cue("bed-agents", 46.7, "hum", -39, 17.4, fade_in=0.8, fade_out=0.8, args={"seed": 14, "f0": 55.0, "harmonics": [1, 0.5, 0.25], "am": 0.3})
cue("bed-lab", 63.6, "room_tone", -42, 13.2, fade_in=0.6, fade_out=0.7, lp=3200, args={"seed": 15})
cue("bed-rain", 71.9, "wind", -33, 5.2, fade_in=0.5, fade_out=0.6, args={"seed": 16})
cue("bed-engine", 72.0, "hum", -33, 4.8, fade_in=0.4, fade_out=0.5, args={"seed": 17, "f0": 70.0, "harmonics": [1, 0.6, 0.3], "am": 0.42})
cue("bed-dip", 76.5, "room_tone", -40, 17.4, fade_in=0.5, fade_out=0.6, lp=1800, args={"seed": 18})
cue("hum-dip", 76.6, "hum", -38, 17.0, fade_in=0.6, fade_out=0.5, args={"seed": 19, "f0": 41.0, "harmonics": [1, 0.3, 0.15], "am": 0.16})
cue("bed-spread", 106.2, "room_tone", -43, 57.0, fade_in=0.8, fade_out=1.2, lp=4000, args={"seed": 20})

# ------------------------------------------------------------------ hook (0 -> 17.1)
# light escapes along the vault seam (crk = smooth 0.4 -> 2.8)
cue("seam-light", 2.30, "swell", -30, 0.9, 0.0, fade_in=0.4, fade_out=0.2, args={"seed": 21, "f_lo": 3000, "f_hi": 9000, "curve": 2.0})
# bar 1 (4.343): the red PREPAREDNESS arc spins in
cue("arc-in", T["bar1"], "brass_tick", -27, pan=-0.3, args={"seed": 22, "size": 1.15})
# bar 2 (8.594): concept word "GPT-Ada" lands (bell + warm settle)
cue("concept-note", T["bar2"], "bell", -19, pan=0.0, args={"note": "C5", "dur": 2.6, "seed": 23, "bright": 0.45})
cue("concept-settle", T["bar2"] + 0.02, "settle", -23, pan=0.0, args={"seed": 24, "size": 1.1})
# bar 3 (12.846): the opening glimmer (rays from the seam)
cue("glimmer", T["bar3"], "swell", -29, 1.2, 0.0, fade_in=0.5, fade_out=0.4, args={"seed": 25, "f_lo": 500, "f_hi": 5000, "curve": 2.2})
cue("glimmer-tick", T["bar3"] + 0.04, "brass_tick", -31, pan=0.25, args={"seed": 26, "size": 0.9})
# bloom into the title: air rises 15.2 -> 17.1
cue("title-bloom", bar(4) - 1.85, "swell", -19, 1.9, 0.0, fade_in=0.3, fade_out=0.25, args={"seed": 27, "f_lo": 250, "f_hi": 7000, "curve": 2.6, "sub_hz": 87.3})

# ------------------------------------------------------------------ title (bar 4 = 17.10)
cue("title-settle", bar(4) + 0.02, "settle", -18, pan=0.0, args={"seed": 28, "size": 1.5})
cue("title-note", bar(4) + 0.06, "bell", -21, pan=-0.12, args={"note": "F4", "dur": 3.0, "seed": 29, "bright": 0.4})
cue("title-note2", bar(4) + 0.58, "soft_piano", -23, pan=0.12, args={"note": "C5", "dur": 3.0, "seed": 30, "vel": 0.6})
# seal "限" stamps down at 18.25 + 0.35
cue("seal-stamp", 18.62, "brass_tick", -26, pan=0.35, args={"seed": 31, "size": 0.75})
cue("seal-settle", 18.66, "settle", -30, pan=0.3, args={"seed": 32, "size": 0.6})

# ------------------------------------------------------------------ s03 anchor (21.35 -> 29.85)
cue("date-in", 21.70, "pluck", -26, pan=-0.3, args={"note": "F3", "dur": 1.8, "seed": 33, "bright": 0.4})
cue("voyager-card", T["bar5"] + 0.30, "settle", -27, pan=0.0, args={"seed": 34, "size": 0.8})
# partner nodes pop in one by one around the orbit (0.35 + i*0.22 from bar 5)
cue("partner-tick", [round(T["bar5"] + 0.40 + i * 0.22, 3) for i in range(5)], "brass_tick", -32, pan=[-0.5, -0.35, -0.2, 0.25, 0.45],
    rotate=True, args={"size": 0.85}, fade_in=0.002, fade_out=0.05)
# bar 6 (25.599): "首个模型 · GPT-Ada" pill
cue("first-model", T["bar6"] + 0.05, "bell", -21, pan=0.0, args={"note": "F4", "dur": 2.4, "seed": 35, "bright": 0.4})
cue("first-model-settle", T["bar6"] + 0.05, "settle", -26, pan=0.0, args={"seed": 36, "size": 0.9})

# ------------------------------------------------------------------ s04 chip (29.85 -> 46.86)
# die assembles 29.95 -> 31.6
cue("die-build", 29.95, "swell", -31, 1.55, 0.1, fade_in=0.3, fade_out=0.15, args={"seed": 37, "f_lo": 600, "f_hi": 6000, "curve": 2.0})
cue("die-settle", 31.60, "settle", -24, pan=0.25, args={"seed": 38, "size": 1.0})
# spec lines type on the sheet (bar 7 + 0.15 + i*0.24, 5 lines)
cue("spec-type", T["bar7"] + 0.15, "scratch", -30, 3.6, pan=-0.35, fade_in=0.1, fade_out=0.2, lp=5500, args={"seed": 39})
# PASS stamp lands 33.4 -> 33.7
cue("pass-stamp", 33.72, "brass_tick", -27, pan=-0.25, args={"seed": 40, "size": 0.7})
# simulation terminal lines finish (34.25 + i*0.62 + 0.34)
cue("sim-ok", [round(34.25 + i * 0.62 + 0.36, 3) for i in range(3)], "brass_tick", -35, pan=[-0.38, -0.38, -0.38],
    rotate=True, args={"size": 1.05}, fade_out=0.04)
# bar 9 (38.353): "5.0×" throughput
cue("speed-note", T["bar9"] + 0.05, "bell", -19, pan=-0.3, args={"note": "C5", "dur": 2.8, "seed": 41, "bright": 0.5})
cue("speed-settle", T["bar9"] + 0.05, "settle", -24, pan=-0.25, args={"seed": 42, "size": 1.2})
# bar 10 (42.604): GDPx bars
cue("gdpx-row1", T["bar10"] + 0.10, "pluck", -26, pan=-0.35, args={"note": "F3", "dur": 1.6, "seed": 43, "bright": 0.45})
cue("gdpx-37", 44.30, "bell", -23, pan=-0.2, args={"note": "F4", "dur": 2.0, "seed": 44, "bright": 0.4})
cue("gdpx-row2", 44.62, "pluck", -29, pan=-0.35, args={"note": "C4", "dur": 1.4, "seed": 45, "bright": 0.35})
cue("gdpx-156", 45.70, "brass_tick", -32, pan=-0.3, args={"seed": 46, "size": 1.0})

# ------------------------------------------------------------------ s05 agents (46.86 -> 63.86)
# the 70-agent ring arrives 48.5 -> 50.2
cue("ring-in", 47.20, "swell", -29, 1.6, 0.1, fade_in=0.4, fade_out=0.3, args={"seed": 47, "f_lo": 700, "f_hi": 6500, "curve": 2.2})
# the tower of code grows 49.2 -> 59.5: fine high dust, almost not there
cue("code-dust", 49.30, "dust", -35, 10.0, 0.1, fade_in=0.4, fade_out=0.4, args={"seed": 48, "rate": 11.0})
# stat rows: bar 12 (51.106), 53.2, 57.49 (snapped), 59.9
cue("row-days", T["bar12"] + 0.02, "pluck", -24, pan=-0.45, args={"note": "F3", "dur": 2.0, "seed": 49, "bright": 0.45})
cue("row-lines", 53.22, "bell", -21, pan=-0.4, args={"note": "C5", "dur": 2.2, "seed": 50, "bright": 0.4})
cue("row-pass", 57.49, "pluck", -25, pan=-0.45, args={"note": "C4", "dur": 1.8, "seed": 51, "bright": 0.45})
cue("row-words", 59.92, "bell", -20, pan=-0.35, args={"note": "F5", "dur": 2.6, "seed": 52, "bright": 0.35})
cue("row-words-settle", 59.92, "settle", -27, pan=-0.3, args={"seed": 53, "size": 0.8})

# ------------------------------------------------------------------ s06 robotics (63.86 -> 72.36)
# arm lifts the vase out 65.0 -> 67.2 (K.io)
cue("arm-servo", 65.0, "gliss_noise", -31, 2.2, 0.05, fade_in=0.15, fade_out=0.25, args={"seed": 54, "path": [[0, 260], [2.2, 480]], "bw": 0.6})
cue("vase-out", 67.20, "settle", -24, pan=0.05, args={"seed": 55, "size": 0.9})
# 12 missed notes flash red 66.45 -> 67.8: three low buzz ticks
cue("miss-tick", [66.46, 66.94, 67.42], "brass_tick", -31, pan=0.3, rotate=True, args={"size": 0.65}, fade_out=0.03)
# bar 16 (68.111): the piano plays 59/59; keys light at 68.46 + i*0.075
piano = ["F4", "G4", "A4", "C5", "D5", "F5", "G5", "A5", "C6", "F4"]
cue("piano-run", [round(T["bar16"] + 0.35 + i * 0.15, 3) for i in range(len(piano))], "pluck", -27,
    pan=[-0.25, -0.15, -0.05, 0.05, 0.15, 0.25, 0.35, 0.4, 0.4, 0.3], rotate=True, dur=1.4,
    args={"bright": 0.55, "vel": 0.8})
# "59 / 59 全部弹对" at bar 16 + 1.9
cue("piano-done", T["bar16"] + 1.95, "bell", -21, pan=0.3, args={"note": "C5", "dur": 2.4, "seed": 56, "bright": 0.45})
cue("piano-settle", T["bar16"] + 1.95, "settle", -27, pan=0.25, args={"seed": 57, "size": 0.85})

# ------------------------------------------------------------------ s07 game (72.36 -> 76.61)
# prompt types on 72.5 -> 73.6
cue("prompt-type", 72.50, "scratch", -31, 1.1, -0.35, fade_in=0.05, fade_out=0.15, lp=5500, args={"seed": 58})
# the world ignites as the prompt completes
cue("world-swell", 73.55, "swell", -28, 0.9, 0.1, fade_in=0.3, fade_out=0.3, args={"seed": 59, "f_lo": 300, "f_hi": 5000, "curve": 2.0})

# ------------------------------------------------------------------ s08 dip (76.61 -> 93.62): low, sparse, no instruments
cue("dip-in", 76.58, "rumble", -22, 2.2, 0.0, fade_in=0.02, fade_out=0.5, args={"seed": 60, "fc": 80.0, "decay": 1.2, "thump_hz": 44.0})
# CRITICAL surfaces 78.5 -> 79.1
cue("critical-tick", 78.56, "brass_tick", -26, pan=0.2, args={"seed": 61, "size": 1.35})
cue("critical-settle", 79.10, "settle", -25, pan=0.2, args={"seed": 62, "size": 0.55})
# risk rows at bar 19 (80.865), 85.3, 87.5
cue("risk-cyber", T["bar19"] + 0.01, "brass_tick", -27, pan=-0.35, args={"seed": 63, "size": 1.0})
cue("risk-bio", 85.32, "brass_tick", -29, pan=-0.35, args={"seed": 64, "size": 0.9})
cue("risk-self", 87.52, "brass_tick", -29, pan=-0.35, args={"seed": 65, "size": 0.9})
# the vault door closes 89.47 -> 93.52: servo down, then the seal
cue("door-close", T["bar21"] + 0.10, "gliss_noise", -29, 3.2, 0.0, fade_in=0.2, fade_out=0.15, args={"seed": 66, "path": [[0, 420], [3.2, 84]], "bw": 0.55})
cue("door-seal", 93.10, "settle", -25, pan=0.0, args={"seed": 67, "size": 0.8})

# ------------------------------------------------------------------ s09 twist (bar 22 = 93.619)
# air rises into the lift, then the one impact + bell
cue("lift-swell", 92.35, "swell", -19, 1.25, 0.0, fade_in=0.2, fade_out=0.12, args={"seed": 68, "f_lo": 300, "f_hi": 7500, "curve": 2.8, "sub_hz": 87.3})
cue("lift-impact", 93.62, "rumble", -12, 1.7, 0.0, fade_in=0.005, fade_out=0.4, args={"seed": 69, "fc": 72.0, "decay": 1.1, "thump_hz": 43.65})
cue("lift-settle", 93.64, "settle", -17, pan=0.25, args={"seed": 70, "size": 1.6})
cue("lift-note", 93.68, "bell", -19, pan=0.3, args={"note": "F4", "dur": 3.2, "seed": 71, "bright": 0.5})
cue("lift-note2", 94.20, "bell", -22, pan=0.15, args={"note": "C5", "dur": 3.0, "seed": 72, "bright": 0.45})
# bar 23 (97.87): the quote types on (5 lines, ~0.42 s each)
cue("quote-type", T["bar23"] + 0.15, "scratch", -33, 2.3, -0.25, fade_in=0.1, fade_out=0.2, lp=5000, args={"seed": 73})
# bar 24 (102.12): windows light up across the city (staggered dust) + note
cue("windows-dust", T["bar24"] + 0.25, "dust", -32, 2.5, 0.25, fade_in=0.3, fade_out=0.5, args={"seed": 74, "rate": 18.0})
cue("spread-note", T["bar24"] + 0.06, "pluck", -25, pan=0.1, args={"note": "F4", "dur": 2.2, "seed": 75, "bright": 0.5})

# ------------------------------------------------------------------ s10 recap (bar 25 = 106.38 -> 114.88)
# four recap cards land (106.38, 108.5, 110.63, 112.75) and stream into the phone
for i, (t0, note) in enumerate(zip([106.38, 108.50, 110.63, 112.75], ["F3", "C4", "F4", "G4"])):
    cue(f"recap-{i+1}", t0 + 0.02, "pluck", -26, pan=-0.4, args={"note": note, "dur": 1.7, "seed": 76 + i, "bright": 0.45})
cue("recap-first-chime", 107.62, "bell", -26, pan=0.15, args={"note": "C5", "dur": 2.0, "seed": 81, "bright": 0.4})
# bar 26 (110.63): the copies appear (i*0.08) + main phone brightens
cue("copies-tick", [round(110.65 + i * 0.08, 3) for i in range(4)], "brass_tick", -33, pan=[0.1, 0.45, 0.1, 0.45], rotate=True, args={"size": 0.7})
cue("everyone-swell", 110.20, "swell", -29, 0.85, 0.2, fade_in=0.25, fade_out=0.2, args={"seed": 82, "f_lo": 500, "f_hi": 6000, "curve": 2.2})
cue("everyone-note", T["bar26"] + 0.05, "bell", -21, pan=0.15, args={"note": "F5", "dur": 2.6, "seed": 83, "bright": 0.4})

# ------------------------------------------------------------------ s11 Ada Lovelace (bars 27-28: 114.88 -> 123.38)
cue("ada-note", T["bar27"] + 0.04, "soft_piano", -21, pan=-0.2, args={"note": "F4", "dur": 3.0, "seed": 84, "vel": 0.65})
cue("ada-settle", T["bar27"] + 0.02, "settle", -29, pan=-0.25, args={"seed": 85, "size": 0.7})
# gears turn (116.6 -> 119): soft ratchet ticks, a different take each time
cue("gears-turn", [116.80, 117.42, 118.04, 118.62], "brass_tick", -34, pan=0.22, rotate=True, args={"size": 1.2}, fade_out=0.05)
# bar 28 (119.13): the eight notes on the staff arrive at 119.13 + [0.20, 0.62, 1.04, 1.50, 1.90, 2.30, 2.70, 3.10]
ada_notes = ["F4", "G4", "A4", "C5", "D5", "F5", "G5", "C6"]
ada_at = [round(T["bar28"] + x, 3) for x in [0.20, 0.62, 1.04, 1.50, 1.90, 2.30, 2.70, 3.10]]
cue("ada-staff", ada_at, "pluck", -24, pan=[-0.25, -0.15, -0.05, 0.05, 0.2, 0.3, 0.38, 0.42], rotate=True, dur=1.5,
    args={"bright": 0.58, "vel": 0.85})
cue("ada-staff-settle", ada_at[-1] + 0.25, "bell", -27, pan=0.25, args={"note": "F5", "dur": 2.2, "seed": 86, "bright": 0.35})

# ------------------------------------------------------------------ s12 brief -> skyline (bars 29-31: 123.38 -> 136.14)
cue("brief-in", T["bar29"] + 0.04, "settle", -27, pan=-0.3, args={"seed": 87, "size": 0.85})
cue("brief-type", T["bar29"] + 0.22, "scratch", -33, 1.55, -0.35, fade_in=0.05, fade_out=0.15, lp=5000, args={"seed": 88})
# seal "向" at 125.2
cue("seal-xiang", 125.26, "brass_tick", -27, pan=-0.3, args={"seed": 89, "size": 0.75})
# six towers get their first floor (124.0 + st) and rise; dust as the skyline builds 124 -> 132.6
tower_start = [124.5, 124.0, 125.1, 124.7, 125.6, 124.3]
cue("tower-first", [round(x + 0.06, 3) for x in tower_start], "brass_tick", -33, pan=[0.1, 0.15, 0.25, 0.35, 0.45, 0.05], rotate=True, args={"size": 0.8}, fade_out=0.04)
cue("skyline-dust", 124.10, "dust", -35, 8.4, 0.2, fade_in=0.4, fade_out=0.6, args={"seed": 90, "rate": 13.0})
# "2,130 词 → 375,000 行" appears 128.2 -> 129.0
cue("stat-note", 128.24, "bell", -21, pan=0.3, args={"note": "C5", "dur": 2.6, "seed": 91, "bright": 0.45})
cue("skyline-settle", 132.55, "settle", -26, pan=0.25, args={"seed": 92, "size": 0.9})

# ------------------------------------------------------------------ s13 prompt (bar 32 = 136.14 -> 140.39)
cue("prompt-in", T["bar32"] + 0.02, "settle", -25, pan=0.0, args={"seed": 93, "size": 0.9})
cue("prompt-note", T["bar32"] + 0.06, "bell", -22, pan=0.0, args={"note": "F4", "dur": 2.4, "seed": 94, "bright": 0.4})
# "我想做" types 136.55 -> 138.05
cue("prompt-typing", 136.55, "scratch", -32, 1.5, 0.0, fade_in=0.05, fade_out=0.15, lp=5000, args={"seed": 95})
# suggestion chips appear at 137.9 + i*0.22
cue("chip-tick", [137.94, 138.16, 138.38], "pluck", -29, pan=[-0.25, 0.0, 0.25], rotate=True, dur=1.2, args={"note": "C5", "bright": 0.5})

# ------------------------------------------------------------------ s14 back to the door -> 金句 -> chat (bars 33-36: 140.39 -> 157.39)
cue("hum-door2", 140.40, "hum", -39, 8.4, fade_in=0.6, fade_out=0.5, args={"seed": 96, "f0": 48.0, "harmonics": [1, 0.4, 0.2], "am": 0.2})
cue("door-tick", T["bar33"] + 0.03, "brass_tick", -30, pan=0.0, args={"seed": 97, "size": 1.1})
cue("red-arc2", 140.75, "brass_tick", -30, pan=-0.3, args={"seed": 98, "size": 1.0})
# bar 34 (144.64): the vault opens 144.63 -> 145.9
cue("open-swell", 144.18, "swell", -26, 0.62, 0.0, fade_in=0.15, fade_out=0.1, args={"seed": 99, "f_lo": 400, "f_hi": 6500, "curve": 2.4})
cue("open-settle", T["bar34"] + 0.03, "settle", -21, pan=0.0, args={"seed": 100, "size": 1.35})
cue("open-note", T["bar34"] + 0.08, "bell", -23, pan=0.0, args={"note": "C5", "dur": 2.8, "seed": 101, "bright": 0.45})
cue("open-chord", T["bar34"] + 0.10, "chord", -28, 3.5, 0.0, fade_in=0.4, fade_out=0.9, args={"freqs": [174.61, 261.63, 349.23], "attack": 0.5, "release": 1.0, "seed": 102, "breath": 0.12})
# chip flies out 145.4 -> 147.4
cue("chip-fly", 145.40, "gliss_noise", -31, 2.0, 0.2, fade_in=0.2, fade_out=0.25, args={"seed": 103, "path": [[0, 260], [2.0, 640]], "bw": 0.5})
# bar 35 / 金句 (148.89): the light lands in the phone: swell -> settle + two felt notes
cue("quote-swell", T14 - 0.95, "swell", -21, 0.95, 0.1, fade_in=0.25, fade_out=0.12, args={"seed": 104, "f_lo": 350, "f_hi": 7500, "curve": 2.6, "sub_hz": 87.3})
cue("quote-settle", T14, "settle", -18, pan=0.15, args={"seed": 105, "size": 1.45})
cue("quote-note", T14 + 0.02, "soft_piano", -19, pan=0.1, args={"note": "F4", "dur": 3.2, "seed": 106, "vel": 0.7})
cue("quote-note2", T14 + 0.10, "soft_piano", -22, pan=0.2, args={"note": "C5", "dur": 3.0, "seed": 107, "vel": 0.6})
cue("quote-chime", 149.15, "bell", -26, pan=0.25, args={"note": "F5", "dur": 2.2, "seed": 108, "bright": 0.35})
# bar 36 / chat (153.14): push-in 152.55 -> 153.25; message bubbles
cue("chat-push", 152.55, "swell", -28, 0.7, 0.0, fade_in=0.25, fade_out=0.15, args={"seed": 109, "f_lo": 500, "f_hi": 5000, "curve": 2.0})
cue("bubble-user", 153.38, "brass_tick", -31, pan=0.25, args={"seed": 110, "size": 0.7})
cue("typing-dots", [154.25, 154.55, 154.88], "brass_tick", -37, pan=0.05, rotate=True, args={"size": 1.25}, fade_out=0.04)
cue("bubble-reply", 155.29, "bell", -24, pan=0.05, args={"note": "C5", "dur": 2.0, "seed": 111, "bright": 0.4})
cue("reply-tick", 155.29, "soft_piano", -29, pan=0.05, args={"note": "F4", "dur": 1.8, "seed": 112, "vel": 0.5})

# ------------------------------------------------------------------ s15 end card (bar 37 = 157.39 -> 161)
cue("end-swell", bar(37) - 0.72, "swell", -25, 0.78, 0.0, fade_in=0.25, fade_out=0.12, args={"seed": 113, "f_lo": 300, "f_hi": 6500, "curve": 2.4})
cue("end-settle", bar(37) + 0.02, "settle", -17, pan=0.0, args={"seed": 114, "size": 1.5})
cue("end-note", bar(37) + 0.04, "soft_piano", -20, pan=-0.1, args={"note": "F4", "dur": 3.4, "seed": 115, "vel": 0.65})
cue("end-note2", bar(37) + 0.30, "bell", -23, pan=0.12, args={"note": "C5", "dur": 3.0, "seed": 116, "bright": 0.4})
cue("end-note3", bar(37) + 0.68, "bell", -26, pan=0.0, args={"note": "F5", "dur": 2.8, "seed": 117, "bright": 0.3})
# comment prompt lands at bar 37 + 1.25
cue("ask-in", bar(37) + 1.28, "pluck", -27, pan=0.0, args={"note": "F3", "dur": 2.4, "seed": 118, "bright": 0.4})

spec = {"duration": 161, "seed": 7, "headroom_db": -4, "cues": cues}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cues.json")
json.dump(spec, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
n = sum(len(c["at"]) if isinstance(c["at"], list) else 1 for c in cues)
print(f"{out}: {len(cues)} cues, {n} placements")
