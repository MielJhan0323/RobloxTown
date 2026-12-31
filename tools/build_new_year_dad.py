"""New Year with Ellie's Dad: cut the user's Studio recording into beats, retime each beat to its voice line,
lay the ElevenLabs lines on that timeline, write edits/new-year-dad.json, then render captions + mix + video.
python tools/build_new_year_dad.py [--preview]"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
SLUG = "new-year-dad"
REC = "/mnt/user-data/uploads/19d57449-5f8b-427c-82ba-5bc18d21c57d/Screen Recording 2026-12-31 at 8.12.26 PM.mov"
AD_REC = "/mnt/user-data/uploads/d2ecd7cb-01a1-4cec-a3dc-d66f619ff8ff/Screen Recording 2026-12-31 at 4.07.03 PM.mov"
SR = 48000
A = "output/sfx/aura-drop/"
N = "output/sfx/new-year-dad/"
PIC = "output/music/piccolo_aura_loop.mp3"
SFX_DB = -16          # every effect sits well under the voice
PIC_DB = -17
SFX_BOOST = 5         # user: effects a bit louder (still under the voice)

# (footage start, end, line or None, [(sfx file, at, db)], opts)
# at < 0 counts back from the end of the beat; opts: src (other recording), flash (flashback look), slow (silent-beat speed)
BEATS = [
    (8.40, 10.20, 0, [(N + "fireworks", 0.0, -18)], {}),
    (10.20, 11.80, 1, [(A + "record_scratch", -0.35, SFX_DB)], {}),
    (90.22, 93.03, 2, [(N + "rewind", 0.0, SFX_DB)], {"src": AD_REC, "flash": True}),
    (11.80, 14.00, 3, [(A + "ding", 1.0, -18)], {}),
    (14.00, 15.00, 4, [(A + "ding", 0.15, -18)], {}),
    (15.00, 16.42, 5, [(N + "balloon", 0.2, SFX_DB)], {}),
    (16.42, 17.32, 6, [(A + "ding", 0.15, -18)], {}),
    (17.32, 18.92, 7, [(A + "boom", 0.0, -20)], {}),
    (18.92, 20.72, 8, [(A + "camera_click", 0.2, SFX_DB)], {}),
    (20.72, 21.62, 9, [(A + "ding", 0.15, -18)], {}),
    (21.62, 23.42, 10, [(N + "teleport", 0.0, -18), (N + "teleport", "f22.12", -18), (N + "teleport", "f22.72", -18)], {}),
    (23.42, 25.00, 11, [(A + "heartbeat", 0.0, -18)], {}),
    (25.00, 26.82, 12, [(A + "ominous_hit", 0.05, SFX_DB)], {}),
    (26.82, 28.42, 13, [(N + "knock", 0.1, SFX_DB)], {"music_off": True}),     # first doorstep shot: TEMPOREX out from here
    (28.42, 30.42, 14, [(A + "door_creak", 0.0, -18), (A + "boom", "f30.12", -20)], {"reverse_to": 30.12}),
    (30.42, 31.82, 15, [(A + "vine_boom", 0.0, SFX_DB)], {}),
    (31.82, 32.72, 16, [(N + "party_popper", 0.05, SFX_DB)], {}),
    (32.72, 33.92, 17, [(N + "clock_tick", 0.0, -18), (N + "clock_tick", 0.5, -18), (N + "clock_tick", 1.0, -18)], {}),
    (33.92, 34.50, 18, [], {"music_on": True}),      # TEMPOREX back for the impress attempts
    (34.50, 35.13, 19, [], {}),
    (35.13, 37.32, 20, [], {}),
    (37.32, 38.32, 21, [], {}),
    # the fire: no words - crickets, then the smoke alarm and the extinguisher
    (38.32, 39.72, None, [(N + "crickets", 0.0, -17), (N + "smoke_alarm", 0.7, SFX_DB), (N + "smoke_alarm", 1.7, SFX_DB),
                          (N + "extinguisher", 1.2, SFX_DB)], {"slow": 0.5, "music_off2": True}),
    (39.72, 41.12, 22, [(A + "impact", "f39.75", SFX_DB)], {"pic_tape": "start", "shake": ["f39.75", "f40.35"]}),
    (41.12, 42.10, None, [(A + "impact", "f41.42", SFX_DB)], {"pic_tape": "stop", "shake": ["f41.42"], "slow": 0.8}),
    (42.10, 43.72, None, [(N + "glass_break", 0.0, -14)], {}),      # no narration, just the glass
    (43.72, 45.72, 24, [], {}),
    (45.72, 46.62, 25, [(N + "clock_tick", 0.0, -18), (N + "clock_tick", 0.4, -18)], {"music_on3": True}),   # TEMPOREX back after the window
    (46.62, 47.62, 26, [(N + "scribble", 0.1, -18), (N + "scribble", 0.5, -18)], {}),
    (47.63, 48.22, 27, [], {}),
    (48.22, 48.72, 28, [], {}),
    (48.72, 49.32, 29, [], {}),
    (49.32, 51.12, 30, [(N + "fireworks", 0.0, -17), (N + "crowd_cheer", 0.1, -19)], {}),
    (51.12, 52.72, 31, [], {}),
    (52.72, 54.52, 32, [(A + "heart_pop", 0.9, -18)], {}),
    (54.52, 56.32, 33, [(A + "ding", 0.1, -18)], {}),
    (56.32, 57.72, 34, [(A + "impact", "f56.99", SFX_DB)], {"pic": "f56.99", "shake": ["f56.99"]}),
    (57.72, 59.32, 35, [(A + "twinkle", 0.1, -18)], {}),
    (59.32, 60.92, 36, [(A + "ding", 0.1, -18)], {}),
    (60.92, 61.92, 37, [(A + "record_scratch", 0.0, SFX_DB)], {}),
    (61.97, 64.50, 38, [(A + "impact", "f62.00", SFX_DB), (A + "boom", "f62.00", -21)], {"shake": ["f62.00"]}),
]


def shake_expr(times, amp=26, dur=0.35):
    if not times:
        return "0", "0"
    tx = "+".join(f"if(between(t,{a:.3f},{a + dur:.3f}),{amp}*sin((t-{a:.3f})*95)*(1-(t-{a:.3f})/{dur}),0)" for a in times)
    ty = "+".join(f"if(between(t,{a:.3f},{a + dur:.3f}),{amp * 0.8}*cos((t-{a:.3f})*80)*(1-(t-{a:.3f})/{dur}),0)" for a in times)
    return tx, ty


def run(cmd):
    subprocess.run([str(c) for c in cmd], check=True)


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def tape_stop(y, n_norm, n_stop, end_rate=0.25):
    """y plays normally for n_norm output samples, then slows (pitch falling, out of tune) over n_stop samples."""
    rate = np.concatenate([np.ones(n_norm), np.linspace(1.0, end_rate, n_stop) ** 1.5])
    rate *= 1 + 0.012 * np.sin(np.arange(len(rate)) / SR * 2 * np.pi * 5.5) * (np.arange(len(rate)) >= n_norm)   # wobble
    pos = np.cumsum(rate)
    pos = pos[pos < len(y) - 1]
    out = np.interp(pos, np.arange(len(y)), y).astype(np.float32)
    g = np.ones(len(out), np.float32); g[n_norm:] = np.linspace(1.0, 2.2, len(out) - n_norm) if len(out) > n_norm else 1
    out *= g                                    # the slow-down gets louder so it stays heard
    k = min(len(out), int(0.25 * SR)); out[-k:] *= np.linspace(1, 0, k)
    return out


def main():
    from assemble_dialogue import load
    cfg = json.loads((ROOT / "edits" / f"{SLUG}.dialogue.json").read_text())
    takes = {k: load(v, cfg.get("pitch", {}).get(k, 0)) for k, v in cfg["takes"].items()}
    segs = [None] * len(cfg["lines"])
    by_take = {}
    for i, (who, a, b, *_r) in enumerate(cfg["lines"]):
        by_take.setdefault(who, []).append((a, b, i))
    for who, items in by_take.items():
        y, f = takes[who]
        items.sort()
        env = np.convolve(y ** 2, np.ones(int(0.02 * SR)) / int(0.02 * SR), mode="same")

        def quiet(t0, t1):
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
    cd = ROOT / "output" / "cache" / SLUG; cd.mkdir(parents=True, exist_ok=True)
    shots, sfx_extra, t = [], [], 0.0
    lead = 0.08
    music_off_at = None
    pic_start = pic_stop = None
    for i, (a, b, li, fx, op) in enumerate(BEATS):
        F = b - a
        n = i + 1
        if li is None:
            d = F / op.get("slow", 1.3) if "slow" in op else F / 1.3
            text = ""
        else:
            L = len(segs[li][2]) / SR
            d = max(L + lead + 0.22, F / 1.5)
            text = segs[li][1]
        d = round(d, 3)
        sp = F / d
        tt = lambda x: round((float(x[1:]) - a) / sp, 3) if isinstance(x, str) else (x if x >= 0 else d + x)
        shakes = [tt(x) for x in op.get("shake", [])]
        src = op.get("src", REC)
        look = ("hue=s=0.35,eq=brightness='0.03+0.04*sin(t*37)':contrast=0.92:eval=frame,noise=alls=34:allf=t+u,"
                "drawgrid=w=iw:h=6:t=2:c=black@0.18,vignette=PI/4,"
                "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='◀◀':fontsize=110:fontcolor=white:"
                "borderw=5:bordercolor=black@0.6:x=110:y=h-330:alpha='if(lt(mod(t,0.8),0.55),1,0.25)',") if op.get("flash") else ""
        sx, sy = shake_expr(shakes)
        out = clipdir / f"shot_{n:02d}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{F:.3f}", "-i", src, "-an", "-vf",
             f"crop=728:1286:30:45,setpts=PTS/{sp:.4f},fps=30,scale=-2:2027,{look}"
             f"crop=1080:1920:x='(iw-1080)/2+{sx}':y='53+{sy}',"
             f"trim=end={d:.3f}", "-c:v", "libx264", "-crf", "16", "-preset", "fast", out])
        shots.append({"n": n, "text": text, "start": round(t, 3), "end": round(t + d, 3), "dur": d,
                      "src": str(out.relative_to(ROOT)), "src_dur": d, "motion": "none",
                      "transition": "flash" if op.get("flash") or (i and BEATS[i - 1][4].get("flash")) else "cut",
                      "grade": "none", "placeholder": None,
                      "override": {"motion": "none", "grade": "none",
                                   "transition": "flash" if op.get("flash") or (i and BEATS[i - 1][4].get("flash")) else "cut"},
                      "line": li})
        for name, at, db in fx:
            sfx_extra.append({"sfx": name + ".mp3", "shot": n, "at": tt(at), "db": db + SFX_BOOST})
        if op.get("music_off"):
            music_off_at = t
        if op.get("music_on"):
            music_on2 = t
        if op.get("music_off2"):
            music_off2 = t
        if op.get("music_on3"):
            music_on3 = t
        if "reverse_to" in op:   # reverse cymbal peaks exactly when the door stops
            sfx_extra.append({"sfx": A + "reverse.mp3", "shot": n, "at": round(tt(f"f{op['reverse_to']}") - 2.9, 3), "db": -15 + SFX_BOOST})
        if op.get("pic_tape") == "start":
            pic_start = (n, tt("f39.75"), t + tt("f39.75"))
        if op.get("pic_tape") == "stop":
            pic_stop = t + d
        if "pic" in op:
            at = tt(op["pic"])
            sfx_extra.append({"sfx": PIC, "shot": n, "at": at, "db": PIC_DB, "dur": round(d - at + 1.6, 3)})
        t += d
    # pose-off Piccolo: normal from Zero's pose, then it slows down and goes out of tune while the dad is on screen
    pn, pat, pabs = pic_start
    y = decode(PIC)
    y = np.tile(y, 3)
    stop_beat = next(sh for sh in shots if abs(sh["end"] - pic_stop) < 1e-3)
    tape = tape_stop(y, int((stop_beat["start"] - pabs) * SR), int(stop_beat["dur"] * SR))
    tp = cd / "piccolo_tapestop.wav"; sf.write(tp, tape, SR)
    sfx_extra.append({"sfx": str(tp.relative_to(ROOT)), "shot": pn, "at": pat, "db": PIC_DB + 3, "dur": round(len(tape) / SR, 3)})

    blk = clipdir / f"shot_{len(BEATS) + 1:02d}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=1080x1920:r=30:d=0.8", "-c:v", "libx264", blk])
    shots.append({"n": len(BEATS) + 1, "text": "", "start": round(t, 3), "end": round(t + 0.8, 3), "dur": 0.8,
                  "src": str(blk.relative_to(ROOT)), "src_dur": 0.8, "motion": "none", "transition": "cut", "grade": "none",
                  "placeholder": None, "override": {"motion": "none", "grade": "none", "transition": "cut"}, "line": None})
    D = t + 0.8

    v = np.zeros(int((D + 0.5) * SR), np.float32)
    for sh in shots:
        if sh["line"] is None:
            continue
        s = segs[sh["line"]][2]
        k = int((sh["start"] + lead) * SR)
        v[k:k + len(s)] += s[:max(0, len(v) - k)]
    vw = cd / "voice_timeline.wav"; sf.write(vw, v, SR)

    from faster_whisper import WhisperModel
    import scipy.signal as ss
    m = WhisperModel("small.en", compute_type="int8")
    words = []
    for sh in shots:
        if sh["line"] is None:
            continue
        a, b = sh["start"], sh["end"]
        y16 = ss.resample_poly(v[int(a * SR):int(b * SR)], 1, 3).astype(np.float32)
        res, _ = m.transcribe(y16, word_timestamps=True, language="en", initial_prompt=sh["text"])
        ws = [w for g in res for w in g.words]
        ref = sh["text"].replace("...", "… ").split()
        L = len(segs[sh["line"]][2]) / SR
        if len(ws) != len(ref):
            ws = None
        for j, rw in enumerate(ref):
            if ws:
                s0, e0 = a + ws[j].start, a + ws[j].end
            else:
                s0 = a + lead + L * j / len(ref); e0 = a + lead + L * (j + 1) / len(ref)
            words.append({"w": rw.replace("…", "..."), "s": round(s0, 3), "e": round(e0, 3), "shot": sh["n"]})

    # TEMPOREX: only until the first doorstep shot
    bed = cd / "music_bed.wav"
    off = music_off_at
    on2, off2 = music_on2, music_off2
    gain = (f"if(lt(t,{off - 0.1:.3f}),1,if(lt(t,{off + 0.25:.3f}),1-(t-{off - 0.1:.3f})/0.35,"
            f"if(lt(t,{on2:.3f}),0,if(lt(t,{on2 + 0.3:.3f}),(t-{on2:.3f})/0.3,if(lt(t,{off2:.3f}),1,"
            f"if(lt(t,{music_on3:.3f}),0,if(lt(t,{music_on3 + 0.3:.3f}),(t-{music_on3:.3f})/0.3,1)))))))")
    pw = [(sh["start"] + e["at"], sh["start"] + e["at"] + e["dur"]) for e in sfx_extra if e["sfx"] == PIC for sh in [shots[e["shot"] - 1]]]
    for a_, b_ in pw:   # no TEMPOREX under Ellie's Piccolo
        gain = f"({gain})*(1-min(1,max(0,min((t-{a_ - 0.3:.3f})/0.3,({b_ + 0.3:.3f}-t)/0.3))))"
    run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", ROOT / "output/music/temporex_numbers.mp3",
         "-af", f"aresample=48000,atrim=0:{D:.3f},volume='{gain}':eval=frame,afade=t=in:d=0.8,afade=t=out:st={D - 1.2:.3f}:d=1.2",
         "-ar", "48000", bed])
    data = {"slug": SLUG, "title": "New Year with Ellie's Dad", "timing": "voice", "voice": str(vw.relative_to(ROOT)),
            "duration": round(D, 3), "shots": shots, "words": words, "music": {"file": str(bed.relative_to(ROOT)), "db": -14},
            "ambience": [], "sfx": [],
            "override": {"captions": {"style": "phrase", "font": "Montserrat ExtraBold", "size": 84, "y_pct": 0.73,
                                      "max_words": 3, "max_chars": 18,
                                      "emphasis": ["family", "dad", "aura", "lord", "daughter", "window", "friend", "forever",
                                                   "midnight", "zero", "chores"]},
                         "audio": {"voice_db": 2, "duck_ratio": 1, "ending_swell_db": 0},
                         "music": {"file": str(bed.relative_to(ROOT)), "db": -14}, "sfx_auto": False, "sfx_extra": sfx_extra}}
    (ROOT / "edits" / f"{SLUG}.json").write_text(json.dumps(data, indent=1))
    print(f"{len(shots)} shots, {D:.1f}s, {len(words)} words, {len(sfx_extra)} sfx")

    import captions, audio, video
    captions.build(SLUG)
    mix = audio.mix(SLUG)
    out = video.render(SLUG, preview="--preview" in sys.argv, audio=mix)
    print("OUTPUT", out)


if __name__ == "__main__":
    main()
