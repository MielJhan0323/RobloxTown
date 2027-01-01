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
REC = "/mnt/user-data/uploads/111d8309-ec6e-473c-b110-af3c74206b9c/Screen Recording 2027-01-01 at 2.55.06 PM.mov"
CD = ROOT / "output" / "cache" / SLUG
POL = {36.3: CD / "polaroid_36.3.mp4", 186.0: CD / "polaroid_186.0.mp4"}   # made by tools/ew_polaroid.py
A, N, E = "output/sfx/aura-drop/", "output/sfx/new-year-dad/", "output/sfx/ellies-wedding/"
GAP, LEAD, MIN_SP = 0.35, 0.15, 0.6
CROP = "crop=752:1336:18:28"        # the Studio viewport inside the 798x1384 recording

# (footage start, end, [line ids], [(sfx, at, db)], opts)   at: seconds into the beat, or "f<footage time>"
# opts: at=[footage time per line], flash (TV static, no icon), pol (green polaroid filled), song (TEMPOREX -> Sailor Song),
#       mute (music out for this beat), echo (shout echo on that line), end (fade to white after)
BEATS = [
    (5.65, 9.80, [0, 1], [(E + "waves", 0.0, -24)], {}),
    (9.80, 12.10, [2, 3], [(E + "footsteps_wood", 0.2, -26)], {"at": ["f9.9"]}),
    (12.10, 15.70, [4], [], {"song": True}),                       # POV: she looks back - the numbers fade into Sailor Song
    (15.70, 18.63, [5, 6], [(E + "splash", 0.1, -20), (E + "splash", 1.3, -22)], {}),
    (18.63, 21.73, [7], [], {"at": ["f19.6"]}),
    (21.73, 23.67, [8], [], {}),
    (23.67, 32.42, [9, 10], [(E + "waves", 0.0, -26)], {"at": ["f26.6"]}),
    (32.42, 35.15, [11, 12], [(A + "twinkle", 0.6, -24)], {}),
    (35.15, 36.30, [13], [], {}),
    (36.30, 38.00, [14], [(A + "camera_click", 0.0, -18)], {"pol": 36.3}),
    (38.00, 41.17, [15, 16], [(E + "waves", 0.0, -26)], {}),
    (41.17, 43.47, [17], [(N + "clock_tick", 0.2, -24), (N + "clock_tick", 1.2, -24)], {}),
    (43.47, 46.08, [18], [], {}),
    (46.08, 51.17, [19, 20], [], {}),
    (51.17, 54.67, [], [], {}),                                      # Ellie crying in her room
    (54.67, 58.68, [], [(A + "door_creak", 0.2, -20)], {}),          # dad peeks in
    (58.68, 61.97, [21], [], {"at": ["f60.1"]}),
    (61.97, 65.37, [22, 23], [], {}),
    (65.37, 66.95, [24], [(A + "heartbeat", 0.0, -22)], {}),
    (66.95, 71.45, [25, 26], [], {}),                                # Zero's POV: the nod, the bracelet
    (71.45, 74.72, [27], [], {}),
    (74.72, 77.55, [28, 29], [(A + "impact", -0.4, -20)], {}),
    (77.55, 78.25, [], [(A + "record_scratch", 0.0, -20)], {}),
    (78.25, 81.50, [30], [(E + "footsteps_wood", 0.0, -22), (A + "heartbeat", 0.4, -22)], {}),
    (81.50, 88.67, [31, 32, 33], [(E + "waves", 0.0, -24)], {"at": ["f82.3", "f84.4", "f86.0"], "mute": True}),
    (88.67, 90.65, [], [], {"mute": True}),
    (90.65, 93.58, [], [], {}),                                      # the last hug
    (93.58, 94.98, [], [], {}),
    (94.98, 97.67, [], [(E + "car_away", 0.0, -20)], {}),
    (97.67, 98.67, [], [(E + "phone_buzz", 0.1, -20)], {}),
    (98.67, 100.77, [], [(E + "text_ping", 0.2, -20), (E + "text_ping", 1.2, -20)], {}),
    (100.77, 105.20, [34, 35, 36], [], {}),
    (105.20, 109.18, [37, 38], [(A + "wind", 0.0, -26)], {"at": ["f106.6"]}),
    (109.18, 113.22, [39, 40, 41], [(E + "birds", "f111.3", -20), (E + "birds", "f111.6", -22)], {"echo": 39}),
    (113.22, 120.20, [42, 43, 44], [], {"at": ["f116.4"]}),
    (120.20, 123.38, [], [(E + "text_ping", 0.3, -24), (E + "text_ping", 1.4, -26), (E + "text_ping", 2.5, -28)], {}),
    (123.38, 127.20, [], [(A + "wind", 0.0, -26), (A + "point_down", 0.8, -30)], {}),
    (127.20, 129.15, [45], [(E + "phone_buzz", 0.0, -22)], {}),
    (129.15, 134.20, [46, 47], [(A + "ding", "f130.5", -24), (A + "ding", "f131.4", -24)], {}),
    (134.20, 137.77, [48], [(E + "cafe_bell", "f136.0", -20)], {"at": ["f136.3"]}),
    (137.77, 140.15, [49], [], {}),
    (140.15, 142.15, [50], [], {}),
    (142.15, 146.15, [51], [(E + "paper", 0.2, -20)], {"mute": True, "at": ["f144.2"]}),
    (146.15, 147.25, [52], [], {"mute": True}),
    (147.25, 150.35, [53], [], {}),
    (150.35, 152.22, [], [], {}),
    (152.22, 155.00, [], [], {}),
    (155.00, 157.25, [], [], {}),
    (157.25, 159.67, [54], [], {"at": ["f157.9"]}),
    (159.67, 163.38, [], [], {}),                                    # they smile at each other - the pans
    (163.38, 163.88, [], [(A + "heartbeat", 0.0, -20), (A + "whoosh", 0.1, -22)], {}),   # push into his eye
    # the flashback montage: TV static, no icon - includes the first-person run where she looks back
    (12.30, 13.60, [], [], {"flash": True}),
    (16.00, 16.90, [], [], {"flash": True}),
    (20.00, 20.90, [], [], {"flash": True}),
    (27.40, 28.30, [], [], {"flash": True}),
    (33.00, 33.90, [], [], {"flash": True}),
    (35.20, 36.10, [], [], {"flash": True}),
    (109.20, 110.00, [], [], {"flash": True}),
    (163.88, 166.35, [55], [], {}),                                  # what if I was on time
    (166.35, 171.88, [56, 57], [(A + "camera_click", "f171.0", -20)], {"at": ["f168.4"]}),
    (171.88, 178.87, [58], [(A + "twinkle", 0.5, -24)], {"at": ["f173.0"]}),   # the orbit
    (178.87, 186.00, [59, 60], [(A + "slot_win", "f180.5", -26)], {}),
    (186.00, 188.80, [61], [], {"pol": 186.0, "end": True}),
]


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
    cfg = json.loads((ROOT / "edits" / f"{SLUG}.dialogue.json").read_text())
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
        d = max(F, need) if not op.get("flash") else F / 0.85
        k_loop = 1 if F / d >= MIN_SP else min(3, int(np.ceil(MIN_SP * d / F)))     # boomerang short shots under long lines
        sp = k_loop * F / d
        stretch = d / F if k_loop == 1 else 1 / sp        # 1x footage time -> beat time (line positions)
        if k_loop > 1:
            stretch = 1.0                                   # boomerang keeps real speed-ish; lines keep their spacing
        tt = lambda x: round(((float(x[1:]) - a) if isinstance(x, str) else (x if x >= 0 else F + x)) * (d / F if k_loop == 1 else 1), 3)
        src, ss = REC, a
        if "pol" in op:
            src, ss = POL[op["pol"]], a - op["pol"]
        look = ""
        if op.get("flash"):
            look = ("hue=s=0.35,eq=brightness='0.03+0.04*sin(t*37)':contrast=0.92:eval=frame,noise=alls=34:allf=t+u,"
                    "drawgrid=w=iw:h=6:t=2:c=black@0.18,vignette=PI/4,")
        chain = f"{CROP},fps=30,scale=1080:1920"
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
                      "transition": "cut", "grade": "none", "placeholder": None,
                      "override": {"motion": "none", "grade": "none", "transition": "cut"},
                      "line": lines[0] if lines else None, "line_ids": lines})
        for li, p in zip(lines, pos):
            places.append((li, t + p * (d / F if k_loop == 1 else 1) if not op.get("at") else t + p * (d / F if k_loop == 1 else 1)))
        for name, at, db in fx:
            sfx_extra.append({"sfx": name + ".mp3", "shot": n, "at": tt(at), "db": db + 6})
        if op.get("song"):
            song_at = t + pos[0] * (d / F if k_loop == 1 else 1)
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
    tail = 2.0                                          # white hold at the end
    D = max(t, fixed[-1][2] + 0.5) + tail
    wht = clipdir / f"shot_{len(BEATS) + 1:02d}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0xFCFAF0:s=1080x1920:r=30:d={D - t:.3f}", "-c:v", "libx264",
         "-pix_fmt", "yuv420p", wht])
    shots.append({"n": len(BEATS) + 1, "text": "", "start": round(t, 3), "end": round(D, 3), "dur": round(D - t, 3),
                  "src": str(wht.relative_to(ROOT)), "src_dur": round(D - t, 3), "motion": "none", "transition": "fog",
                  "grade": "none", "placeholder": None, "override": {"motion": "none", "grade": "none", "transition": "fog"},
                  "line": None})

    v = np.zeros(int((D + 0.5) * SR), np.float32)
    for li, s, e in fixed:
        k = int(s * SR); seg = segs[li][1]
        v[k:k + len(seg)] += seg[:max(0, len(v) - k)]
    echo_line = next(op["echo"] for *_x, op in BEATS if "echo" in op)
    es = next(s for li, s, e in fixed if li == echo_line)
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

    # music: TEMPOREX from the start, crossfade (1.5 s) into Sailor Song on "Because every summer...", out where muted
    X = 1.5
    tp, sl = CD / "m_temporex.wav", CD / "m_sailor.wav"
    run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", ROOT / "output/music/temporex_numbers.mp3", "-af",
         f"aresample=48000,atrim=0:{song_at + X:.3f},afade=t=out:st={song_at:.3f}:d={X}", "-ac", "2", tp])
    run(["ffmpeg", "-v", "error", "-y", "-i", ROOT / "output/music/sailor_song.mp3", "-af",
         f"aresample=48000,atrim=0:{D - song_at:.3f},afade=t=in:d={X},afade=t=out:st={max(0, D - song_at - 3):.3f}:d=3,"
         f"adelay={int(song_at * 1000)}|{int(song_at * 1000)}", "-ac", "2", sl])
    gain = "1"
    for a_, b_ in mutes:
        gain = f"({gain})*(1-0.9*min(1,max(0,min((t-{a_ - 0.4:.3f})/0.4,({b_ + 0.4:.3f}-t)/0.4))))"
    bed = CD / "music_bed.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", tp, "-i", sl, "-filter_complex",
         f"[0][1]amix=inputs=2:normalize=0:duration=longest,atrim=0:{D:.3f},volume='{gain}':eval=frame[m]", "-map", "[m]",
         "-ar", "48000", bed])

    data = {"slug": SLUG, "title": "Ellie's Wedding", "timing": "voice", "voice": str(vw.relative_to(ROOT)),
            "duration": round(D, 3), "shots": shots, "words": words, "music": {"file": str(bed.relative_to(ROOT)), "db": -15},
            "ambience": [], "sfx": [],
            "override": {"captions": {"style": "phrase", "font": "Montserrat ExtraBold", "size": 80, "y_pct": 0.74,
                                      "max_words": 3, "max_chars": 18,
                                      "emphasis": ["summer", "sunset", "last", "ellie", "promise", "miss", "theo", "aura", "smiled"]},
                         "audio": {"voice_db": 2, "duck_ratio": 1, "ending_swell_db": 0},
                         "music": {"file": str(bed.relative_to(ROOT)), "db": -15}, "sfx_auto": False, "sfx_extra": sfx_extra}}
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
