"""Aura Drop: cut the user's Studio recording into story beats, retime each beat to its voice line,
place the ElevenLabs lines on that timeline, write edits/aura-drop.json (Piccolo loop + CC0 SFX), then
render captions + mix + video with the normal pipeline (no planner, no voice_fx pitch).
python tools/build_aura_drop.py [--preview]"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
SLUG = "aura-drop"
REC = "/mnt/user-data/uploads/d2ecd7cb-01a1-4cec-a3dc-d66f619ff8ff/Screen Recording 2026-12-31 at 4.07.03 PM.mov"
SR = 48000
SFXD = "output/sfx/aura-drop/"
PIC = "output/music/piccolo_aura_loop.mp3"

# (footage start, footage end, dialogue line index or None, [(sfx, at, db), ...], piccolo (at, dur) or None)
BEATS = [
    (1.77, 3.53, 0, [("whoosh", 0.0, -12)], None),
    (3.53, 5.67, 1, [("door_creak", 0.1, -12), ("ding", 1.2, -10)], None),
    (5.67, 8.88, 2, [("record_scratch", 2.45, -10)], None),
    (8.88, 11.87, 3, [("splat", 0.8, -10)], None),
    (11.87, 18.97, 4, [("boom", 0.0, -9), ("glint", 0.8, -10), ("aura_rumble", 1.8, -12)], (0.8, 99)),
    (18.97, 23.15, 5, [("trip_whoosh", 0.9, -11), ("thud", 2.45, -8), ("gasp", 2.7, -12)], None),
    (23.15, 24.42, 6, [("slot_spin", 0.0, -11)], None),
    (24.42, 27.33, 7, [("glitch", 1.2, -12)], None),
    (27.33, 29.0, 8, [("point_down", 0.5, -18)], None),
    (29.0, 30.25, 9, [("camera_click", 0.15, -10)], None),
    (30.25, 32.3, 10, [("coin_jingle", 0.3, -11), ("point_down", 1.2, -18)], None),
    (32.3, 33.75, 11, [("whoosh", 0.7, -13)], None),
    (33.75, 36.48, 12, [("point_down", 0.2, -18), ("candle_out", -0.7, -9)], None),
    (36.48, 37.73, 13, [("drone", 0.0, -14)], None),
    (37.73, 39.6, 14, [("ominous_hit", 0.1, -8)], None),
    (39.6, 40.85, None, [], None),
    (40.85, 47.4, None, [("impact", 0.6, -8)], (0.0, 99)),
    (47.4, 49.83, 15, [("crowd_ooh", 2.2, -12)], None),
    (49.83, 52.35, 16, [], None),
    (52.35, 54.77, 17, [("ding", 1.45, -11)], None),
    (54.77, 55.72, 18, [], None),
    (55.72, 56.97, 19, [("vine_boom", 0.05, -8)], None),
    (56.97, 57.83, 20, [("record_scratch", 0.0, -10)], None),
    (57.83, 59.48, 21, [], None),
    (59.48, 61.35, 22, [("rizz", 0.2, -11), ("heart_pop", 0.9, -11)], None),
    (61.35, 65.82, 23, [("wind", 0.0, -16), ("thunder", 3.4, -11)], None),
    (65.82, 69.88, None, [("boom", 0.0, -8)], (0.0, 99)),
    (69.88, 72.21, 24, [("impact", 1.25, -9)], None),
    (72.21, 73.93, 25, [("impact", 0.0, -9)], None),
    (73.93, 76.35, 26, [("whoosh", 0.0, -12), ("ding", 0.7, -12), ("impact", 1.45, -8)], None),
    (76.35, 79.61, 27, [("impact", 0.2, -9), ("impact", 1.0, -9), ("impact", 1.8, -9)], None),
    (79.61, 80.38, None, [("whoosh", 0.0, -12)], None),
    (80.38, 84.85, 28, [("charge_up", 0.3, -10)], (0.0, 99)),
    (84.85, 86.88, None, [("beam", 0.0, -9), ("twinkle", 1.4, -11)], None),
    (86.88, 88.37, 29, [("slot_win", 0.0, -11)], None),
    (88.37, 90.22, 30, [("cheer", 0.0, -12), ("glint", 0.6, -10)], None),
    (90.22, 93.03, 31, [], None),
    (93.03, 95.9, 32, [], None),
]


# screen shake on the big poses: beat number -> output-seconds into the beat (each has an impact SFX at that time)
SHAKE = {29: [0.0], 30: [1.45], 31: [0.2, 1.0, 1.8]}
EXTRA_HIT = {}
# footage-time of the big pose snap in the aura beats: Piccolo, shake and impact all start on it
TAIL = {22: 0.78, 23: 0.12}         # beat -> silence after its line (default 0.22 s)
TAIL_SPEED = {22: 2.0, 23: 2.0}     # allow faster footage there so the beat can be short
POSE_AT = {5: 14.52, 17: 41.70, 27: 66.47, 33: 80.73}   # add impact sounds where the pose had none


def shake_expr(times, amp=26, dur=0.35):
    if not times:
        return "0", "0"
    tx = "+".join(f"if(between(t,{a:.3f},{a + dur:.3f}),{amp}*sin((t-{a:.3f})*95)*(1-(t-{a:.3f})/{dur}),0)" for a in times)
    ty = "+".join(f"if(between(t,{a:.3f},{a + dur:.3f}),{amp * 0.8}*cos((t-{a:.3f})*80)*(1-(t-{a:.3f})/{dur}),0)" for a in times)
    return tx, ty


def run(cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def main():
    from assemble_dialogue import load
    cfg = json.loads((ROOT / "edits" / f"{SLUG}.dialogue.json").read_text())
    takes = {k: load(v, cfg.get("pitch", {}).get(k, 0)) for k, v in cfg["takes"].items()}
    # cut each line at the quietest point of the pause before/after it (never into a neighbouring line)
    segs = [None] * len(cfg["lines"])
    by_take = {}
    for i, (who, a, b, *_r) in enumerate(cfg["lines"]):
        by_take.setdefault(who, []).append((a, b, i))
    for who, items in by_take.items():
        y, f = takes[who]
        items.sort()
        env = np.convolve(y ** 2, np.ones(int(0.02 * SR)) / int(0.02 * SR), mode="same")

        def quiet(t0, t1):   # take-seconds -> sample index of the quietest 20 ms in [t0, t1]
            i0, i1 = int(t0 / f * SR), max(int(t0 / f * SR) + 1, int(t1 / f * SR))
            i1 = min(i1, len(env) - 1)
            return i0 + int(np.argmin(env[i0:i1])) if i1 > i0 else i0
        for k, (a, b, i) in enumerate(items):
            pa = items[k - 1][1] if k else max(0.0, a - 0.4)
            nb = items[k + 1][0] if k + 1 < len(items) else b + 0.5
            s0 = quiet(max(pa, a - 0.35), a)
            s1 = quiet(b, min(nb, b + 0.45))
            seg = y[s0:s1].copy()
            loud = np.where(np.abs(seg) > 10 ** (-42 / 20))[0]
            if len(loud):
                k0, k1 = max(0, loud[0] - int(0.04 * SR)), min(len(seg), loud[-1] + int(0.06 * SR))
                seg = seg[k0:k1]
            n = int(0.012 * SR); seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
            segs[i] = (who, cfg["lines"][i][3], seg)
    clipdir = ROOT / "output" / "anim" / SLUG; clipdir.mkdir(parents=True, exist_ok=True)
    shots, sfx_extra, t = [], [], 0.0
    lead = 0.08
    for i, (a, b, li, fx, pic) in enumerate(BEATS):
        F = b - a
        if li is None:
            d = F / 1.3
            text = ""
        else:
            L = len(segs[li][2]) / SR
            d = max(L + lead + TAIL.get(i + 1, 0.22), F / TAIL_SPEED.get(i + 1, 1.5))
            text = segs[li][1]
        d = round(d, 3)
        n = i + 1
        out = clipdir / f"shot_{n:02d}.mp4"
        sp = F / d
        if n in POSE_AT:
            pt = round((POSE_AT[n] - a) / sp, 3)
            SHAKE[n] = SHAKE.get(n, []) + [pt]
            fx = [x for x in fx if x[0] not in ("impact",)] + [("impact", pt, -7)]
            pic = (pt, 99) if pic else None
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{F:.3f}", "-i", REC, "-an", "-vf",
             f"crop=798:1300:0:0,setpts=PTS/{sp:.4f},fps=30,scale=1080:-2,crop=1080:1760:0:(ih-1760)/2,"
             f"pad=1080:1920:0:80:black,scale=1140:2027,"
             f"crop=1080:1920:x='30+{shake_expr(SHAKE.get(i + 1, []))[0]}':y='53+{shake_expr(SHAKE.get(i + 1, []))[1]}',"
             f"trim=end={d:.3f}", "-c:v", "libx264", "-crf", "16", "-preset", "fast", out])
        shots.append({"n": n, "text": text, "start": round(t, 3), "end": round(t + d, 3), "dur": d,
                      "src": str(out.relative_to(ROOT)), "src_dur": d, "motion": "none", "transition": "cut",
                      "grade": "none", "placeholder": None, "override": {"motion": "none", "grade": "none", "transition": "cut"},
                      "line": li})
        for name, at, db in fx:
            at2 = at if at >= 0 else d + at
            sfx_extra.append({"sfx": SFXD + name + ".mp3", "shot": n, "at": at2, "db": db})
        for at in EXTRA_HIT.get(n, []):
            sfx_extra.append({"sfx": SFXD + "impact.mp3", "shot": n, "at": at, "db": -8})
        if pic:
            sfx_extra.append({"sfx": PIC, "shot": n, "at": pic[0], "db": -6, "dur": 0})
        t += d
    # Piccolo durations: run until the next beat that has no piccolo and has a non-aura line change -> fixed per spot
    pic_len = {5: 4.0, 17: None, 27: None, 33: None}
    for e in sfx_extra:
        if e["sfx"] == PIC:
            sh = shots[e["shot"] - 1]
            if e["shot"] == 5:
                e["dur"] = sh["dur"] - e["at"] + 0.3
            elif e["shot"] == 17:
                e["dur"] = sh["dur"] + shots[17]["dur"] * 0.6
            elif e["shot"] == 27:
                e["dur"] = sh["dur"] + 0.4
            else:   # Together -> through the beam
                e["dur"] = sh["dur"] + shots[33]["dur"] + 0.3
    # reverse cymbal swelling into Ellie's "dad" (its peak lands on the word)
    dad_shot = next(sh for sh in shots if sh["line"] == 31)
    w = [l for l in cfg["lines"]][31]
    dad_in_line = 1.55   # "dad" starts ~1.55 s into "Great. Now you have to meet my dad."
    sfx_extra.append({"sfx": SFXD + "reverse.mp3", "shot": dad_shot["n"], "at": round(lead + dad_in_line + 0.25 - 2.9, 3), "db": -8})
    # "You marry me.": reverse cymbal peaks on "marry", TEMPOREX drops out until "I've never said yes so fast!"
    marry = next(sh for sh in shots if sh["line"] == 19)
    yes = next(sh for sh in shots if sh["line"] == 22)
    L_marry = len(segs[19][2]) / SR
    sfx_extra.append({"sfx": SFXD + "reverse_short.mp3", "shot": marry["n"], "at": round(lead + L_marry, 3), "db": -7})
    pathetic = next(sh for sh in shots if sh["line"] == 14)
    ellie_pose = shots[16]   # beat 17: her aura pose, where the Piccolo takes over
    # heartbeat starts the moment TEMPOREX drops out after "pathetic"
    sfx_extra.append({"sfx": SFXD + "heartbeat.mp3", "shot": pathetic["n"], "at": round(lead + len(segs[14][2]) / SR, 3), "db": -7})
    dad_peak = dad_shot["start"] + lead + dad_in_line + 0.25
    music_off = [(dad_peak, 9999), (marry["start"] - 0.1, yes["start"] - 0.25), (pathetic["start"] - 0.1, ellie_pose["start"] + 0.5)]
    # rizz sting on every pose of the final pose battle (same frame as its shake)
    for n in (29, 30, 31, 33):
        for at in SHAKE.get(n, []):
            sfx_extra.append({"sfx": SFXD + "rizz.mp3", "shot": n, "at": at, "db": -10})
    # black hard cut at the end
    blk = clipdir / f"shot_{len(BEATS) + 1:02d}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=1080x1920:r=30:d=0.8", "-c:v", "libx264", blk])
    shots.append({"n": len(BEATS) + 1, "text": "", "start": round(t, 3), "end": round(t + 0.8, 3), "dur": 0.8,
                  "src": str(blk.relative_to(ROOT)), "src_dur": 0.8, "motion": "none", "transition": "cut", "grade": "none",
                  "placeholder": None, "override": {"motion": "none", "grade": "none", "transition": "cut"}, "line": None})
    D = t + 0.8

    # voice timeline
    v = np.zeros(int((D + 0.5) * SR), np.float32)
    for sh in shots:
        if sh["line"] is None:
            continue
        s = segs[sh["line"]][2]
        k = int((sh["start"] + lead) * SR)
        v[k:k + len(s)] += s[:max(0, len(v) - k)]
    cd = ROOT / "output" / "cache" / SLUG; cd.mkdir(parents=True, exist_ok=True)
    vw = cd / "voice_timeline.wav"; sf.write(vw, v, SR)

    # words for captions (whisper word timestamps on the timeline)
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", compute_type="int8")
    words = []
    for sh in shots:
        if sh["line"] is None:
            continue
        a, b = sh["start"], sh["end"]
        seg = v[int(a * SR):int(b * SR)]
        import scipy.signal as ss  # noqa
        y16 = ss.resample_poly(seg, 1, 3).astype(np.float32)
        res, _ = m.transcribe(y16, word_timestamps=True, language="en", initial_prompt=sh["text"])
        ws = [w for g in res for w in g.words]
        ref = sh["text"].replace("...", "… ").split()
        if len(ws) != len(ref):   # fall back: spread the script words over the line
            L = len(segs[sh["line"]][2]) / SR
            ws = None
        for j, rw in enumerate(ref):
            if ws:
                s0, e0 = a + ws[j].start, a + ws[j].end
            else:
                s0 = a + lead + L * j / len(ref); e0 = a + lead + L * (j + 1) / len(ref)
            words.append({"w": rw.replace("…", "..."), "s": round(s0, 3), "e": round(e0, 3), "shot": sh["n"]})

    wins = []
    for e in sfx_extra:
        if e["sfx"] == PIC:
            st = shots[e["shot"] - 1]["start"] + e["at"]; wins.append((st, st + e["dur"]))
    wins += music_off
    def mute(ws):   # volume expression that is 1 except inside the windows (0.35 s fades)
        return "*".join(f"(1-min(1,max(0,min((t-{a - 0.35:.3f})/0.35,({b + 0.35:.3f}-t)/0.35))))" for a, b in ws) or "1"
    # the rooftop fight ("Aura isn't given" -> the beam) gets the heavenly piano; TEMPOREX everywhere else
    fight = (shots[25]["start"] - 0.2, shots[34]["start"])
    bed = cd / "music_bed.wav"
    run(["ffmpeg", "-v", "error", "-y",
         "-stream_loop", "-1", "-i", ROOT / "output/music/temporex_numbers.mp3",
         "-stream_loop", "-1", "-i", ROOT / "output/music/heavenly_piano.mp3",
         "-filter_complex",
         f"[0:a]aresample=48000,atrim=0:{D:.3f},volume='{mute(wins + [fight])}':eval=frame[t];"
         f"[1:a]aresample=48000,atrim=0:{D:.3f},volume='(1-{mute([fight])})*{mute(wins)}*0.45':eval=frame[p];"
         f"[t][p]amix=inputs=2:normalize=0,afade=t=in:d=0.8,afade=t=out:st={D - 1.5:.3f}:d=1.5[o]",
         "-map", "[o]", "-ar", "48000", bed])
    data = {"slug": SLUG, "title": "Aura Drop", "timing": "voice", "voice": str(vw.relative_to(ROOT)), "duration": round(D, 3),
            "shots": shots, "words": words, "music": {"file": str(bed.relative_to(ROOT)), "db": -12}, "ambience": [], "sfx": [],
            "override": {"captions": {"style": "phrase", "font": "Montserrat ExtraBold", "size": 84, "y_pct": 0.73,
                                      "max_words": 4, "max_chars": 22,
                                      "emphasis": ["aura", "million", "pathetic", "ellie", "marry", "zero", "dad", "together", "mogged"]},
                         "audio": {"voice_db": 1, "duck_ratio": 1, "ending_swell_db": 0},
                         "music": {"file": str(bed.relative_to(ROOT)), "db": -12}, "sfx_auto": False, "sfx_extra": sfx_extra}}
    (ROOT / "edits" / f"{SLUG}.json").write_text(json.dumps(data, indent=1))
    print(f"{len(shots)} shots, {D:.1f}s, {len(words)} words, {len(sfx_extra)} sfx")

    import captions, audio, video
    captions.build(SLUG)
    mix = audio.mix(SLUG)
    out = video.render(SLUG, preview="--preview" in sys.argv, audio=mix)
    print("OUTPUT", out)


if __name__ == "__main__":
    main()
