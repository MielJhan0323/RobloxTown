"""Ellie's Wedding: cut the user's Studio recording into beats at (about) real speed, lay the ElevenLabs lines on them,
TEMPOREX -> Sailor Song crossfade on "Because every summer...", TV-static montage, green polaroids filled (ew_polaroid.py).
python tools/build_ellies_wedding.py [--preview]"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_new_year_dad import run, decode, SR   # same helpers as the last episode

SLUG = "ellies-wedding"
REC = "/mnt/user-data/uploads/377896ee-dfef-466b-93c8-246843b74ea1/Screen Recording 2027-01-01 at 7.18.30 PM.mov"   # re-shoot
CD = ROOT / "output" / "cache" / SLUG
POL = {t: CD / f"polaroid_{t}.mp4" for t in (68.9, 94.8, 305.8)}   # made by tools/ew_polaroid.py
A, N, E = "output/sfx/aura-drop/", "output/sfx/new-year-dad/", "output/sfx/ellies-wedding/"
GAP, LEAD, MIN_SP = 0.25, 0.1, 0.0   # MIN_SP 0: never loop/reverse footage (user rule)
CROP = "crop=726:1290:31:76"        # the Studio viewport inside the 798x1384 re-shoot (measured)

# (footage start, end, [line ids], [(sfx, at, db)], opts)   at: seconds into the beat, or "f<footage time>"
# opts: at=[footage time per line], flash (TV static, no icon), pol (green polaroid filled), song (TEMPOREX -> Sailor Song),
#       mute (music out for this beat), echo (shout echo on that line), end (fade to white after)
BEATS = [
    # 1 beach
    (2.60, 8.50, [0], [(E + "waves", 0.0, -24)], {}),
    (8.50, 12.60, [1], [(E + "splash", 0.4, -24)], {}),
    # 2 race
    (12.60, 16.40, [2], [(E + "footsteps_wood", 0.2, -28)], {}),
    (16.40, 20.20, [3], [], {}),
    (20.20, 25.20, [4], [], {"song": 21.3}),   # 21.3 = she turns back to Zero                          # Zero POV: she looks back - numbers fade into Sailor Song
    # 3 sea + towels
    (25.20, 28.20, [5], [(E + "splash", 0.0, -20)], {}),
    (28.20, 32.80, [6], [], {}),
    (32.80, 36.60, [7], [], {}),
    (36.60, 39.80, [8], [], {}),
    # 4 Z+E + cones
    (39.80, 43.00, [], [(E + "waves", 0.0, -26)], {}),
    (43.00, 47.50, [9], [], {}),
    (47.50, 51.10, [10], [], {}),
    # 5 pier night
    (51.10, 56.10, [11], [(E + "waves", 0.0, -28)], {}),
    (56.10, 61.20, [12], [(A + "twinkle", 2.6, -24)], {}),
    # 6 photo
    (61.20, 65.20, [13], [], {}),
    (65.20, 68.90, [14], [(A + "camera_click", -0.3, -18)], {}),
    (68.90, 70.90, [], [], {"pol": 68.9}),
    (70.90, 75.90, [15, 16], [(E + "waves", 0.0, -26)], {}),
    # 7 kitchen
    (75.90, 81.00, [17], [(N + "clock_tick", 0.3, -26)], {}),
    (81.00, 86.60, [18], [], {}),
    (86.60, 90.70, [19], [], {}),
    (90.70, 94.80, [20], [], {}),
    # 8 bedroom
    (94.80, 98.40, [], [], {"pol": 94.8}),
    (98.40, 102.40, [], [(A + "door_creak", 0.2, -20)], {}),
    # 9 porch
    (102.40, 104.70, [], [], {}),
    (104.70, 108.60, [21], [], {}),
    (108.60, 117.60, [22], [], {}),
    (117.60, 119.60, [], [], {}),                                     # Zero listening
    (119.60, 123.80, [23], [], {}),
    (123.80, 126.80, [24], [(A + "heartbeat", 0.0, -22)], {}),
    (126.80, 134.40, [25], [], {}),                                   # Zero POV: the nod
    (134.40, 139.10, [26], [], {}),                                   # Zero POV: the bracelet
    (139.10, 143.80, [27], [], {}),
    # 10 pose-off -> sunset
    (143.80, 148.50, [28], [(A + "impact", 0.0, -20)], {}),
    (148.50, 151.10, [29], [], {}),
    (151.10, 155.00, [], [(A + "rizz", 0.1, -22), (A + "impact", 1.6, -22), (A + "cheer", 0.0, -26)], {}),
    (155.00, 158.40, [30], [(A + "record_scratch", 0.0, -22)], {}),
    (158.40, 161.40, [], [(E + "footsteps_wood", 0.0, -12), (A + "heartbeat", 0.0, -10)], {}),
    # 11 the fight
    (161.40, 164.20, [31], [(E + "waves", 0.0, -26)], {"mute": True}),
    (164.20, 167.50, [32], [], {"mute": True}),
    (167.50, 171.50, [33], [], {"mute": True}),
    # 12 dawn goodbye
    (171.50, 174.50, [], [(E + "footsteps_wood", 0.0, -26)], {}),
    (174.50, 178.50, [], [], {}),
    (178.50, 181.50, [], [], {}),
    (181.50, 185.60, [], [(E + "car_away", 0.0, -20)], {}),
    # 13 the call
    (185.60, 188.60, [], [(E + "phone_buzz", 0.1, -20), (E + "text_ping", 1.0, -20), (E + "text_ping", 2.0, -20)], {}),
    (188.60, 192.10, [34], [], {}),
    (192.10, 195.20, [35], [], {}),
    (195.20, 197.90, [36], [], {}),
    # 14 the cliff
    (197.90, 202.40, [37], [(A + "wind", 0.0, -28)], {}),
    (202.40, 205.60, [38], [], {}),
    (205.60, 208.80, [39], [(E + "birds", 1.5, -20), (E + "birds", 1.9, -22)], {"echo": 39}),
    (208.80, 212.40, [40], [], {}),
    (212.40, 215.10, [41], [], {}),
    # 15 busy
    (215.10, 219.00, [62, 42], [], {}),   # Zero asks "Wanna call?", she is busy
    (219.00, 223.00, [43], [], {}),
    (223.00, 225.20, [44], [], {}),
    # 16 losing touch
    (225.20, 229.20, [], [(E + "text_ping", 0.3, -24), (E + "text_ping", 1.6, -26), (E + "text_ping", 2.9, -28)], {}),
    (229.20, 234.20, [], [(A + "wind", 0.0, -26), (A + "point_down", 1.5, -30)], {}),
    # 17 five years later
    (234.20, 236.40, [], [], {"card": "5 years later", "trans": "flash"}),   # black title card, no voice line
    (234.20, 237.20, [], [(E + "phone_buzz", 0.0, -22)], {"trans": "flash"}),
    (237.20, 240.50, [46], [], {}),
    (240.50, 245.20, [47], [(A + "ding", 0.6, -24), (A + "ding", 2.2, -24)], {}),
    # 18-20 cafe
    (245.20, 248.20, [], [(E + "cafe_bell", 2.3, -20)], {}),
    (248.20, 251.90, [48], [], {}),
    (251.90, 254.30, [49], [], {}),
    (254.30, 258.10, [50], [(E + "paper", 0.3, -20)], {"mute": True}),
    (258.10, 261.60, [51], [], {"mute": True}),
    (261.60, 265.70, [52], [], {}),
    (265.70, 269.80, [53], [], {"keep": True}),
    # 21-22 wedding
    (269.80, 272.60, [], [], {}),
    (272.60, 274.90, [], [], {}),
    (274.90, 277.20, [54], [], {}),
    (277.20, 280.60, [], [], {}),                                     # pans Ellie <-> Zero
    (280.60, 281.40, [], [(A + "heartbeat", 0.0, -20), (A + "whoosh", 0.2, -22)], {}),   # push into his eye
    # 23 montage: white flash out of the eye, TV static, no icon
    (21.00, 22.40, [], [], {"flash": True, "trans": "flash"}),
    (25.40, 26.40, [], [], {"flash": True}),
    (33.20, 34.20, [], [], {"flash": True}),
    (44.00, 45.00, [], [], {"flash": True}),
    (59.00, 60.00, [], [], {"flash": True}),
    (62.00, 63.00, [], [], {"flash": True}),
    (152.00, 153.00, [], [], {"flash": True}),
    (206.00, 207.00, [], [], {"flash": True}),
    # 24 what if
    (281.40, 286.10, [55], [], {"trans": "flash"}),
    (286.10, 288.60, [56], [], {}),
    (288.60, 291.70, [57], [], {}),
    # 25 orbit
    (291.70, 298.70, [58], [(A + "twinkle", 0.5, -24)], {"keep": True}),
    # 26 ending
    (298.70, 305.80, [59, 60], [(A + "slot_win", 2.0, -26)], {"keep": True}),
    (305.80, 307.50, [61], [], {"pol": 305.8, "end": True}),
]

# Part 1 music windows (copyright claim): Sailor Song only on these beats (footage start), TEMPOREX on the pose-off
SAILOR_BEATS = {20.20, 25.20, 28.20, 32.80, 36.60,          # the "ahh" on her turn -> beach fun
                65.20, 68.90,                               # "Same pose. Every year." (cut before "Same time next year?")
                134.40, 139.10,                             # the bracelet -> "I promise."
                }
TEMPOREX_BEATS = set()                                      # TEMPOREX only at the start
PICC_BEATS = {143.80, 148.50, 151.10}                       # Piccolo theme on the pose-off, stops at "the sunset!"
LETDOWN_BEATS = {75.90, 81.00, 86.60, 90.70, 94.80, 98.40}  # sad piano+violin (was Let Down): dad breaks the news -> Ellie crying
RUN_BEATS = {158.40, 2.30}                                  # Zero runs to the pier (3rd person + POV)
SAD_BEATS = {102.40, 104.70, 108.60, 117.60, 119.60, 123.80, 126.80}   # porch: sad piano low + crickets

# --part1: a Short that stops on Zero's run to the pier (before the fight) and ends on his POV run down the pier
PART1 = "--part1" in sys.argv
if PART1:
    SLUG = "ellies-wedding-1"
    BEATS = BEATS[:[b[:2] for b in BEATS].index((158.40, 161.40)) + 1] + [
        (2.30, 8.30, [], [(E + "footsteps_wood", 0.0, -12), (A + "heartbeat", 0.0, -10)],
         {"src": "/root/.claude/uploads/fbd1fbbe-288c-551a-88a0-774ab5fc10dc/07761fe8-Screen_Recording_2027-01-01_at_10.48.19_PM.mov",
          "crop": "crop=752:1336:18:28"})]   # POV pier run, cut before he reaches Ellie

# --part2: picks up at the pier fight (where part 1 cut) to the end. Sailor Song only on the wedding climax, sad piano elsewhere
PART2 = "--part2" in sys.argv
CLIFF2_BEATS = {197.90, 202.40, 205.60, 208.80, 212.40}    # cliff video call: no music, wind only
SAILOR2_BEATS = {167.50, 171.50, 174.50, 178.50, 181.50,     # "our LAST sunset" -> she leaves in the van
                 269.80, 272.60, 274.90, 277.20, 280.60,     # the wedding
                 21.00, 25.40, 33.20, 44.00, 59.00, 62.00, 152.00, 206.00,   # montage
                 281.40, 286.10, 288.60, 291.70, 298.70, 305.80}            # what-if, orbit, ending
SAD2_BEATS = {185.60, 188.60, 192.10, 195.20,                # apart, before the cliff
              215.10, 219.00, 223.00, 225.20, 229.20,        # after the cliff
              245.20, 248.20, 251.90, 261.60, 265.70}        # cafe
if PART2:
    SLUG = "ellies-wedding-2"
    rest = BEATS[[b[:2] for b in BEATS].index((161.40, 164.20)):]
    BEATS = [(0.0, 118.7, [], [(A + "glitch", 0.0, -16), (N + "rewind", 0.1, -18)], {"src": str(ROOT / "output/ellies-wedding-1.mp4"), "crop": "null", "ff": 2.5}),   # recap of part 1
             (2.30, 4.30, [], [(E + "footsteps_wood", 0.0, -12), (A + "heartbeat", 0.0, -10)],
              {"src": "/root/.claude/uploads/fbd1fbbe-288c-551a-88a0-774ab5fc10dc/07761fe8-Screen_Recording_2027-01-01_at_10.48.19_PM.mov",
               "crop": "crop=752:1336:18:28"})] + \
            [(a, b, ln, [f for f in fx if "wind" not in f[0]] + ([(A + "wind", 0.0, -16)] if a in CLIFF2_BEATS else []),
              {k: v for k, v in op.items() if k != "mute"}) for a, b, ln, fx, op in rest]   # music plays in the fight; wind on the cliff


def cut_lines(cfg):
    from assemble_dialogue import load
    takes = {k: load(v, cfg.get("pitch", {}).get(k, 0)) for k, v in cfg["takes"].items()}
    segs = [None] * len(cfg["lines"])
    by = {}
    for i, (who, a, b, *_r) in enumerate(cfg["lines"]):
        by.setdefault(who, []).append((a, b, i))
    for who, items in by.items():
        y, f = takes[who]
        items.sort()
        env = np.convolve(y ** 2, np.ones(int(0.02 * SR)) / int(0.02 * SR), mode="same")

        def quiet(t0, t1):
            i0, i1 = int(t0 / f * SR), min(max(int(t0 / f * SR) + 1, int(t1 / f * SR)), len(env) - 1)
            return i0 + int(np.argmin(env[i0:i1])) if i1 > i0 else i0
        for k, (a, b, i) in enumerate(items):
            pa = items[k - 1][1] if k else max(0.0, a - 0.4)
            nb = items[k + 1][0] if k + 1 < len(items) else b + 0.5
            seg = y[quiet(max(pa, a - 0.35), a):quiet(b, min(nb, b + 0.45))].copy()
            loud = np.where(np.abs(seg) > 10 ** (-42 / 20))[0]
            if len(loud):
                seg = seg[max(0, loud[0] - int(0.04 * SR)):min(len(seg), loud[-1] + int(0.08 * SR))]
            n = int(0.012 * SR); seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
            segs[i] = (cfg["lines"][i][3], seg)
    return segs


def main():
    cfg = json.loads((ROOT / "edits" / "ellies-wedding.dialogue.json").read_text())
    segs = cut_lines(cfg)
    clipdir = ROOT / "output" / "anim" / SLUG; clipdir.mkdir(parents=True, exist_ok=True)
    CD.mkdir(parents=True, exist_ok=True)
    shots, sfx_extra, places, t = [], [], [], 0.0
    song_at, mutes = None, []
    for i, (a, b, lines, fx, op) in enumerate(BEATS):
        n, F = i + 1, b - a
        # where each line starts inside the beat (at 1x speed), pushed later so lines never overlap
        want = [(float(x[1:]) - a) if isinstance(x, str) else x for x in op.get("at", [])]
        pos, cur = [], LEAD
        for k, li in enumerate(lines):
            s = max(cur, want[k] if k < len(want) else cur)
            pos.append(s); cur = s + len(segs[li][1]) / SR + GAP
        need = (cur - GAP + 0.3) if lines else 0
        if lines and "pol" not in op and not op.get("keep"):
            F = min(F, need + 0.1)              # cut ~0.4 s after the last word: fast replies, but the sentence lands
        d = max(F, need) if not op.get("flash") else F / 0.85
        if op.get("ff"):
            d = op["ff"]                        # fast-forward recap: whole source squeezed into ff seconds
        k_loop = 1 if F / d >= MIN_SP else min(3, int(np.ceil(MIN_SP * d / F)))     # boomerang short shots under long lines
        sp = k_loop * F / d
        stretch = d / F if k_loop == 1 else 1 / sp        # 1x footage time -> beat time (line positions)
        if k_loop > 1:
            stretch = 1.0                                   # boomerang keeps real speed-ish; lines keep their spacing
        tt = lambda x: round(((float(x[1:]) - a) if isinstance(x, str) else (x if x >= 0 else F + x)) * (d / F if k_loop == 1 else 1), 3)
        src, ss = op.get("src", REC), a
        if "pol" in op:
            src, ss = POL[op["pol"]], a - op["pol"]
        look = ""
        if op.get("flash"):
            look = ("hue=s=0.35,eq=brightness='0.03+0.04*sin(t*37)':contrast=0.92:eval=frame,noise=alls=34:allf=t+u,"
                    "drawgrid=w=iw:h=6:t=2:c=black@0.18,vignette=PI/4,")
        if op.get("ff"):                   # >> icon bottom-left, light static
            look = ("hue=s=0.35,eq=brightness='0.03+0.04*sin(t*37)':contrast=0.92:eval=frame,noise=alls=40:allf=t+u,"
                    "drawgrid=w=iw:h=6:t=2:c=black@0.2,vignette=PI/4,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
                    "text='>>':fontsize=110:fontcolor=white:borderw=6:bordercolor=black:x=60:y=h-260:"
                    "alpha='if(lt(mod(t,0.6),0.42),1,0.25)',")
        if op.get("card"):                 # flashing white serif text on black, the footage fully covered
            look = ("drawbox=x=0:y=0:w=iw:h=ih:c=black:t=fill,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf:"
                    f"text='{op['card']}':fontsize=104:fontcolor=white:x=(w-tw)/2:y=(h-th)/2-120:"
                    "alpha='if(lt(t,0.12),t/0.12,if(lt(mod(t,0.55),0.07),0.25,1))',")
        chain = f"{op.get('crop', CROP)},fps=30,scale=1080:1920"
        if k_loop > 1:
            parts = "".join(f"[p{j}]" if j % 2 == 0 else f"[r{j}]" for j in range(k_loop))
            rev = "".join(f"[p{j}]reverse[r{j}];" for j in range(1, k_loop, 2))
            vf = (f"[0:v]{chain},split={k_loop}" + "".join(f"[p{j}]" for j in range(k_loop)) + ";" + rev +
                  f"{parts}concat=n={k_loop}:v=1:a=0,setpts=PTS/{sp:.4f},{look}trim=end={d:.3f}[v]")
        else:
            vf = f"[0:v]{chain},setpts=PTS/{sp:.4f},{look}trim=end={d:.3f}[v]"
        out = clipdir / f"shot_{n:02d}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{F:.3f}", "-i", src, "-an", "-filter_complex", vf,
             "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", out])
        d = round(d, 3)
        flash_edge = op.get("flash") or (i and BEATS[i - 1][4].get("flash"))
        shots.append({"n": n, "text": " ".join(segs[li][0] for li in lines), "start": round(t, 3), "end": round(t + d, 3),
                      "dur": d, "src": str(out.relative_to(ROOT)), "src_dur": d, "motion": "none",
                      "transition": op.get("trans", "cut"), "grade": "none", "placeholder": None,
                      "override": {"motion": "none", "grade": "none", "transition": op.get("trans", "cut")},
                      "line": lines[0] if lines else None, "line_ids": lines})
        for li, p in zip(lines, pos):
            places.append((li, t + p * (d / F if k_loop == 1 else 1) if not op.get("at") else t + p * (d / F if k_loop == 1 else 1)))
        for name, at, db in fx:
            sfx_extra.append({"sfx": name + ".mp3", "shot": n, "at": tt(at), "db": db + 6})
        if op.get("song"):
            song_at = t + (op["song"] - a) * (d / F)
        if op.get("mute"):
            mutes.append((t, t + d))
        t += d
    # lines must not overlap even after stretching
    places.sort(key=lambda x: x[1])
    fixed = []
    for li, s in places:
        if fixed and s < fixed[-1][2] + 0.15:
            s = fixed[-1][2] + 0.15
        fixed.append((li, s, s + len(segs[li][1]) / SR))
    tail = 1.0 if PART1 else 2.0                        # end hold: black cut (part 1) or white
    D = max(t, fixed[-1][2] + 0.5) + tail
    wht = clipdir / f"shot_{len(BEATS) + 1:02d}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={'black' if PART1 else '0xFCFAF0'}:s=1080x1920:r=30:d={D - t:.3f}", "-c:v", "libx264",
         "-pix_fmt", "yuv420p", wht])
    shots.append({"n": len(BEATS) + 1, "text": "", "start": round(t, 3), "end": round(D, 3), "dur": round(D - t, 3),
                  "src": str(wht.relative_to(ROOT)), "src_dur": round(D - t, 3), "motion": "none", "transition": "cut" if PART1 else "fog",
                  "grade": "none", "placeholder": None, "override": {"motion": "none", "grade": "none", "transition": "cut" if PART1 else "fog"},
                  "line": None})

    v = np.zeros(int((D + 0.5) * SR), np.float32)
    for li, s, e in fixed:
        k = int(s * SR); seg = segs[li][1]
        v[k:k + len(seg)] += seg[:max(0, len(v) - k)]
    echo_line = next((op["echo"] for *_x, op in BEATS if "echo" in op), None)
    es = next((s for li, s, e in fixed if li == echo_line), None)
    if es is not None:
        sf.write(CD / "shout_dry.wav", segs[echo_line][1], SR)
        run(["ffmpeg", "-v", "error", "-y", "-i", CD / "shout_dry.wav", "-af", "apad=pad_dur=3,aecho=0.8:0.7:450|900|1350:0.45|0.3|0.18,"
             "highpass=f=300,volume=0.6", CD / "shout_echo.wav"])
        echo = decode(str((CD / "shout_echo.wav").relative_to(ROOT)))
        k = int((es + 0.35) * SR); v[k:k + len(echo)] += 0.5 * echo[:max(0, len(v) - k)]
    vw = CD / "voice_timeline.wav"; sf.write(vw, v, SR)

    # words for captions: spread each line's words over its audio (whisper refines below)
    from faster_whisper import WhisperModel
    import scipy.signal as ss
    m = WhisperModel("small.en", compute_type="int8")
    words = []
    for li, s, e in fixed:
        txt = segs[li][0]
        y16 = ss.resample_poly(v[int(s * SR):int((e + 0.1) * SR)], 1, 3).astype(np.float32)
        res, _ = m.transcribe(y16, word_timestamps=True, language="en", initial_prompt=txt)
        ws = [w for g in res for w in g.words]
        ref = txt.replace("...", "… ").split()
        shot = next(sh["n"] for sh in shots if sh["start"] <= s < sh["end"])
        for j, rw in enumerate(ref):
            if len(ws) == len(ref):
                s0, e0 = s + ws[j].start, s + ws[j].end
            else:
                s0, e0 = s + (e - s) * j / len(ref), s + (e - s) * (j + 1) / len(ref)
            words.append({"w": rw.replace("…", "..."), "s": round(s0, 3), "e": round(e0, 3), "shot": shot})

    if song_at is None:                 # part 2 has no Sailor cue beat: park the part-1 music code at the end
        song_at = D
    # music: TEMPOREX from the start, crossfade into Sailor Song so its first "ahh" lands as she turns back to Zero
    X, AHH = 1.0, 5.03                  # AHH: first vocal onset in sailor_song.mp3 (measured)
    t0 = song_at - X
    tp, sl = CD / "m_temporex.wav", CD / "m_sailor.wav"
    run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", ROOT / "output/music/temporex_numbers.mp3", "-af",
         f"aresample=48000,atrim=0:{song_at:.3f},afade=t=out:st={t0:.3f}:d={X}", "-ac", "2", tp])
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{AHH - X:.3f}", "-i", ROOT / "output/music/sailor_song.mp3", "-af",
         f"aresample=48000,atrim=0:{D - t0:.3f},afade=t=in:d={X * 0.8:.2f},afade=t=out:st={max(0, D - t0 - 3):.3f}:d=3,"
         f"adelay={int(t0 * 1000)}|{int(t0 * 1000)}", "-ac", "2", sl])
    # when Sailor Song runs out, crossfade (2 s) into Sailor Song again from the top (user: just repeat the song)
    song_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                     ROOT / "output/music/sailor_song.mp3"], capture_output=True, text=True).stdout)
    p_at = t0 + song_len - (AHH - X) - 2.0
    pn = CD / "m_piano.wav"
    if p_at < D:
        run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", ROOT / "output/music/sailor_song.mp3", "-af",
             f"aresample=48000,atrim=0:{D - p_at:.3f},afade=t=in:d=2,afade=t=out:st={max(0, D - p_at - 3):.3f}:d=3,"
             f"adelay={int(p_at * 1000)}|{int(p_at * 1000)}", "-ac", "2", pn])
    gain = "1"
    for a_, b_ in mutes:
        gain = f"({gain})*(1-0.9*min(1,max(0,min((t-{a_ - 0.4:.3f})/0.4,({b_ + 0.4:.3f}-t)/0.4))))"

    def gate(keys, pre=()):                       # 0..1 volume expr: on during the beats whose footage start is in keys
        win = list(pre) + [(sh["start"], sh["end"]) for sh, bt in zip(shots, BEATS) if bt[0] in keys]
        win.sort(); merged = []
        for w in win:
            if merged and w[0] <= merged[-1][1] + 0.05: merged[-1] = (merged[-1][0], max(merged[-1][1], w[1]))
            else: merged.append(w)
        e = "0"
        for a_, b_ in merged:
            e = f"max({e},min(1,max(0,min((t-{a_ - 0.3:.3f})/0.6,({b_ + 0.3:.3f}-t)/0.6))))"
        return e, merged
    if PART1:                                     # Sailor only on the key moments, TEMPOREX at the start + pose-off
        g_s, w_s = gate(SAILOR_BEATS)
        g_t, w_t = gate(TEMPOREX_BEATS, [(0.0, song_at)])
        run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", ROOT / "output/music/temporex_numbers.mp3", "-af",
             f"aresample=48000,atrim=0:{D:.3f},volume='{g_t}':eval=frame", "-ac", "2", tp])
        run(["ffmpeg", "-v", "error", "-y", "-i", sl, "-af", f"volume='{g_s}':eval=frame", "-ac", "2", CD / "m_sailor_g.wav"])
        sl = CD / "m_sailor_g.wav"
        g_p, w_p = gate(SAD_BEATS)
        g_r, w_r = gate(RUN_BEATS)            # same sad song under the run, quieter
        run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", ROOT / "output/music/sad_piano_violin.mp3", "-af",
             f"aresample=48000,atrim=0:{D:.3f},volume='0.35*{g_p}+0.2*{g_r}':eval=frame", "-ac", "2", pn])   # quiet, in the bg
        for sh, bt in zip(shots, BEATS):          # crickets under the porch talk
            if bt[0] in SAD_BEATS: sfx_extra.append({"shot": sh["n"], "at": 0.0, "sfx": A + "crickets.mp3", "db": -26})
        print("Sad piano windows:", [(round(a_, 1), round(b_, 1)) for a_, b_ in w_p])
        g_c, w_c = gate(PICC_BEATS); pc = CD / "m_piccolo.wav"
        run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", ROOT / "output/music/piccolo_aura_loop.mp3", "-af",
             f"aresample=48000,atrim=0:{D:.3f},volume='{g_c}':eval=frame", "-ac", "2", pc])
        print("Piccolo windows:", [(round(a_, 1), round(b_, 1)) for a_, b_ in w_c])
        g_l, w_l = gate(LETDOWN_BEATS); l0 = w_l[0][0] - 0.3
        ld = CD / "m_letdown.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", ROOT / "output/music/sad_piano_violin.mp3", "-af",   # was Let Down (copyright claim)
             f"aresample=48000,adelay={int(l0 * 1000)}|{int(l0 * 1000)},atrim=0:{D:.3f},volume='{g_l}':eval=frame", "-ac", "2", ld])
        print("Let Down windows:", [(round(a_, 1), round(b_, 1)) for a_, b_ in w_l])
        print("Sailor Song windows:", [(round(a_, 1), round(b_, 1)) for a_, b_ in w_s], "=", round(sum(b_ - a_ for a_, b_ in w_s), 1), "s")
        print("TEMPOREX windows:", [(round(a_, 1), round(b_, 1)) for a_, b_ in w_t])
    if PART2:
        g_s, w_s = gate(SAILOR2_BEATS)
        sl = CD / "m_sailor2.wav"      # each window restarts the song from its first "ahh" (less of the lyrics = fewer claims)
        parts = []
        for k, (w0, w1) in enumerate(w_s):
            s0, L = max(0.0, w0 - 0.3), w1 - w0 + 0.6
            pk = CD / f"m_sailor2_{k}.wav"; parts += ["-i", pk]
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{AHH - 0.5:.3f}", "-t", f"{L:.3f}", "-i", ROOT / "output/music/sailor_song.mp3",
                 "-af", f"aresample=48000,afade=t=in:d=0.6,afade=t=out:st={max(0, L - 0.8):.3f}:d=0.8,"
                 f"adelay={int(s0 * 1000)}|{int(s0 * 1000)},apad=whole_dur={D:.3f},atrim=0:{D:.3f}", "-ac", "2", pk])
        run(["ffmpeg", "-v", "error", "-y", *parts, "-filter_complex",
             f"amix=inputs={len(w_s)}:normalize=0,atrim=0:{D:.3f},afade=t=out:st={max(0, D - 3):.3f}:d=3[m]", "-map", "[m]", sl])
        g_p, w_p = gate(SAD2_BEATS); pn = CD / "m_sad2.wav"
        run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", ROOT / "output/music/sad_piano_violin.mp3", "-af",
             f"aresample=48000,atrim=0:{D:.3f},volume='0.35*{g_p}':eval=frame", "-ac", "2", pn])
        print("Sailor Song windows:", [(round(a_, 1), round(b_, 1)) for a_, b_ in w_s], "=", round(sum(b_ - a_ for a_, b_ in w_s), 1), "s")
        print("Sad piano windows:", [(round(a_, 1), round(b_, 1)) for a_, b_ in w_p])
    bed = CD / "music_bed.wav"
    ins = ["-i", sl, "-i", pn] if PART2 else ["-i", tp, "-i", sl] + (["-i", pn] if p_at < D or PART1 else []) + (["-i", ld, "-i", pc] if PART1 else [])
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex",
         f"amix=inputs={len(ins) // 2}:normalize=0:duration=longest,atrim=0:{D:.3f},volume='{gain}':eval=frame[m]", "-map", "[m]",
         "-ar", "48000", bed])

    data = {"slug": SLUG, "title": "Ellie's Wedding", "timing": "voice", "voice": str(vw.relative_to(ROOT)),
            "duration": round(D, 3), "shots": shots, "words": words, "music": {"file": str(bed.relative_to(ROOT)), "db": -20},
            "ambience": [], "sfx": [],
            "override": {"captions": {"style": "phrase", "font": "Montserrat ExtraBold", "size": 80, "y_pct": 0.74,
                                      "max_words": 3, "max_chars": 18,
                                      "emphasis": ["summer", "sunset", "last", "ellie", "promise", "miss", "theo", "aura", "smiled"]},
                         "audio": {"voice_db": 3, "duck_ratio": 6, "ending_swell_db": 0},
                         "music": {"file": str(bed.relative_to(ROOT)), "db": -20}, "sfx_auto": False, "sfx_extra": sfx_extra}}
    (ROOT / "edits" / f"{SLUG}.json").write_text(json.dumps(data, indent=1))
    print(f"{len(shots)} shots, {D:.1f}s, {len(words)} words, {len(sfx_extra)} sfx, song at {song_at:.2f}s")
    assert all(f[2] <= fixed[j + 1][1] for j, f in enumerate(fixed[:-1])), "voice lines overlap"   # self-check

    import captions, audio, video
    captions.build(SLUG)
    mix = audio.mix(SLUG)
    out = video.render(SLUG, preview="--preview" in sys.argv, audio=mix)
    print("OUTPUT", out)


if __name__ == "__main__":
    main()
