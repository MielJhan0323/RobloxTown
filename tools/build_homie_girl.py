"""My Best Friend Became a Girl?!: cut the user's Studio recording into the 21 shots, lay the ElevenLabs lines on them,
TEMPOREX under everything (out on the stunned beat + the evil grin), rizz on "kinda bad" and the grin.
python tools/build_homie_girl.py [--preview]"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_new_year_dad import run, SR
from build_ellies_wedding import cut_lines          # same line cutter (quiet points, trims, fades)

SLUG = "homie-girl"
REC = "/mnt/user-data/uploads/bf51325d-41d7-4aa9-a1aa-0be4d7beb9df/Screen Recording 2027-01-02 at 1.12.02 PM.mov"
CD = ROOT / "output" / "cache" / SLUG
CROP = "crop=726:1290:31:76"        # Studio viewport inside the 798x1384 recording (same layout as the wedding)
A, N, H = "output/sfx/aura-drop/", "output/sfx/new-year-dad/", "output/sfx/homie-girl/"
GAP, LEAD = 0.15, 0.05
FONT = ROOT / "tools/fonts/Montserrat-ExtraBold.otf"
CROWD = {17, 18, 19, 20}            # the guys talk over each other (allowed to overlap)

# line ids -> edits/homie-girl.dialogue.json
# (footage start, end, [line ids], [(sfx, at, db)], opts)   opts: at=[footage time per line], keep, cap (on-screen text), mute
BEATS = [
    (5.27, 7.27, [0], [(A + "vine_boom", 1.3, -8), (A + "record_scratch", 1.5, -16)], {"keep": True}),
    (7.27, 9.68, [1], [(A + "twinkle", 0.2, -14), (A + "candle_out", 1.6, -18)], {}),
    (9.68, 12.08, [2], [(N + "clock_tick", 0.0, -16), (A + "ding", 1.8, -16)], {}),
    (12.08, 14.10, [3], [(N + "party_popper", 0.1, -12), (N + "crowd_cheer", 0.2, -22)], {}),
    (14.10, 16.50, [21], [(A + "candle_out", 2.0, -14)], {"keep": True}),     # Jay (boy) whispers the wish
    (16.50, 18.10, [4], [(A + "heartbeat", 0.0, -12), (A + "drone", 0.0, -22)], {}),
    (18.10, 19.50, [5], [(N + "teleport", 0.0, -20), (A + "glitch", 0.2, -16), (A + "boom", 0.9, -10)], {"keep": True}),
    (19.50, 20.70, [6], [(A + "whoosh", 0.0, -14), (A + "impact", 0.1, -14)], {}),
    (20.70, 22.50, [7], [(A + "point_down", 0.0, -18)], {}),
    (22.50, 24.30, [8], [(A + "trip_whoosh", 0.0, -16)], {}),
    (24.30, 25.90, [9], [(A + "glint", 1.2, -14)], {}),
    (25.90, 27.70, [10], [(A + "crowd_ooh", 0.3, -20)], {}),
    (27.70, 28.90, [11], [(A + "record_scratch", 0.0, -10), (A + "gasp", 0.3, -14), (A + "thud", 0.5, -10)], {"keep": True}),
    (28.90, 30.70, [12], [(A + "whoosh", 0.0, -12), (A + "splat", 0.2, -16)], {}),
    (30.70, 33.90, [13], [(A + "heartbeat", 0.0, -12), (H + "rizz", 2.75, -8)], {"at": [31.7], "keep": True, "mute": True}),
    (33.90, 35.10, [14], [(A + "heart_pop", 0.1, -10), (N + "balloon", 0.3, -18)], {"keep": True}),
    (35.10, 36.50, [16], [(A + "heart_pop", 0.0, -12), (A + "crowd_ooh", 0.2, -22)], {}),
    (36.50, 38.70, [17, 18, 19, 20], [(A + "heart_pop", 0.0, -16), (A + "heart_pop", 0.55, -15), (A + "heart_pop", 1.15, -14),
                                      (A + "heart_pop", 1.5, -13)], {"at": [36.5, 37.05, 37.65, 38.0], "keep": True}),
    (38.70, 39.50, [], [(A + "gasp", 0.0, -14), (A + "vine_boom", 0.3, -12)], {"keep": True}),
    (39.50, 43.50, [15], [(A + "ominous_hit", 0.0, -12), (A + "thunder", 0.1, -22), (H + "rizz", 2.7, -6), (A + "glint", 2.8, -10)],
     {"at": [40.3], "keep": True, "mute": True}),
]


def main():
    cfg = json.loads((ROOT / "edits" / f"{SLUG}.dialogue.json").read_text())
    segs = cut_lines(cfg)
    for k, (txt, y) in enumerate(segs):            # same loudness for every line (no quiet Zero), whisper a bit lower
        rms = np.sqrt(np.mean(y ** 2)) + 1e-9
        g = min(10 ** (-18 / 20) / rms, 0.95 / (np.abs(y).max() + 1e-9))
        segs[k] = (txt, y * g * (0.7 if cfg["lines"][k][0] == "JAYB" else 1.0))
    clipdir = ROOT / "output" / "anim" / SLUG; clipdir.mkdir(parents=True, exist_ok=True)
    CD.mkdir(parents=True, exist_ok=True)
    shots, sfx_extra, places, mutes, t = [], [], [], [], 0.0
    for i, (a, b, lines, fx, op) in enumerate(BEATS):
        n, F = i + 1, b - a
        want = [x - a for x in op.get("at", [])]
        pos, cur = [], LEAD
        for k, li in enumerate(lines):
            s = want[k] if li in CROWD else max(cur, want[k] if k < len(want) else cur)
            pos.append(s); cur = s + len(segs[li][1]) / SR + GAP
        need = (cur - GAP + 0.3) if lines else 0
        if lines and not op.get("keep"):
            F = min(F, need + 0.1)                 # cut ~0.4 s after the last word: fast back-and-forth
        d = max(F, need)
        sp = F / d                                   # < 1 only when a line is longer than its footage (slow it a bit)
        look = ""
        if op.get("cap"):
            for j, ln in enumerate(op["cap"].split("|")):
                look += (f"drawtext=fontfile={FONT}:text='{ln}':fontsize=58:fontcolor=white:borderw=5:bordercolor=black:"
                         f"x=(w-tw)/2:y=h*0.70+{j * 74}:alpha='min(1,t/0.2)',")
        out = clipdir / f"shot_{n:02d}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{F:.3f}", "-i", REC, "-an", "-filter_complex",
             f"[0:v]{CROP},fps=30,scale=1080:1920,setpts=PTS/{sp:.4f},{look}trim=end={d:.3f}[v]",
             "-map", "[v]", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", out])
        d = round(d, 3)
        shots.append({"n": n, "text": " ".join(segs[li][0] for li in lines), "start": round(t, 3), "end": round(t + d, 3),
                      "dur": d, "src": str(out.relative_to(ROOT)), "src_dur": d, "motion": "none", "transition": "cut",
                      "grade": "none", "placeholder": None, "override": {"motion": "none", "grade": "none", "transition": "cut"},
                      "line": lines[0] if lines else None, "line_ids": lines})
        for li, p in zip(lines, pos):
            places.append((li, t + p * (d / F)))
        for name, at, db in fx:
            sfx_extra.append({"sfx": name + ".mp3", "shot": n, "at": round(at * d / F, 3), "db": db + 6})
        if op.get("mute"):
            mutes.append((t, t + d))
        t += d
    places.sort(key=lambda x: x[1])
    fixed = []
    for li, s in places:
        if fixed and li not in CROWD and s < fixed[-1][2] + 0.1:
            s = fixed[-1][2] + 0.1
        fixed.append((li, s, s + len(segs[li][1]) / SR))
    D = max(t, fixed[-1][2] + 0.3)
    assert all(f[2] <= fixed[j + 1][1] for j, f in enumerate(fixed[:-1]) if fixed[j + 1][0] not in CROWD), "voice lines overlap"

    v = np.zeros(int((D + 0.5) * SR), np.float32)
    for li, s, e in fixed:
        k = int(s * SR); seg = segs[li][1]
        v[k:k + len(seg)] += seg[:max(0, len(v) - k)]
    vw = CD / "voice_timeline.wav"; sf.write(vw, v, SR)

    # caption words from whisper on each placed line (fallback: spread evenly)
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
            s0, e0 = (s + ws[j].start, s + ws[j].end) if len(ws) == len(ref) else \
                     (s + (e - s) * j / len(ref), s + (e - s) * (j + 1) / len(ref))
            words.append({"w": rw.replace("…", "..."), "s": round(s0, 3), "e": round(e0, 3), "shot": shot})

    # music: TEMPOREX the whole way, dipped out on the stunned beat and the evil grin
    gain = "1"
    for a_, b_ in mutes:
        gain = f"({gain})*(1-0.95*min(1,max(0,min((t-{a_ - 0.2:.3f})/0.2,({b_ + 0.2:.3f}-t)/0.2))))"
    bed = CD / "music_bed.wav"
    run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", ROOT / "output/music/temporex_numbers.mp3", "-af",
         f"aresample=48000,atrim=0:{D:.3f},volume='{gain}':eval=frame,afade=t=out:st={max(0, D - 0.6):.3f}:d=0.6",
         "-ac", "2", bed])

    data = {"slug": SLUG, "title": "My Best Friend Became a Girl?!", "timing": "voice", "voice": str(vw.relative_to(ROOT)),
            "duration": round(D, 3), "shots": shots, "words": words, "music": {"file": str(bed.relative_to(ROOT)), "db": -20},
            "ambience": [], "sfx": [],
            "override": {"captions": {"style": "phrase", "font": "Montserrat ExtraBold", "size": 80, "y_pct": 0.74,
                                      "max_words": 3, "max_chars": 18,
                                      "emphasis": ["girl", "bro", "jay", "rina", "bad", "taken", "prettiest"]},
                         "audio": {"voice_db": 3, "duck_ratio": 3, "ending_swell_db": 0, "voice_clarity": True},
                         "music": {"file": str(bed.relative_to(ROOT)), "db": -20}, "sfx_auto": False, "sfx_extra": sfx_extra}}
    (ROOT / "edits" / f"{SLUG}.json").write_text(json.dumps(data, indent=1))
    print(f"{len(shots)} shots, {D:.1f}s, {len(words)} words, {len(sfx_extra)} sfx")

    import captions, audio, video
    captions.build(SLUG)
    mix = audio.mix(SLUG)
    out = video.render(SLUG, preview="--preview" in sys.argv, audio=mix)
    print("OUTPUT", out)


if __name__ == "__main__":
    main()
