"""Find where each script line sits inside one long voice take (faster-whisper words + sequence match).
python tools/align_take.py <slug> <WHO>   -> rewrites that speaker's [start, end] in edits/<slug>.dialogue.json"""
import difflib, json, re, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())


def main():
    slug, who = sys.argv[1], sys.argv[2]
    p = ROOT / "edits" / f"{slug}.dialogue.json"; cfg = json.loads(p.read_text())
    take = ROOT / cfg["takes"][who]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(take), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32)
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", compute_type="int8")
    lines = [(i, l) for i, l in enumerate(cfg["lines"]) if l[0] == who]
    prompt = " ".join(l[3] for _, l in lines)
    segs, _ = m.transcribe(y, word_timestamps=True, language="en", initial_prompt=prompt[:800], vad_filter=False)
    hw = [(norm(w.word), w.start, w.end) for g in segs for w in g.words if norm(w.word)]
    sw = []
    for i, l in lines:
        for w in l[3].split():
            if norm(w):
                sw.append((norm(w), i))
    sm = difflib.SequenceMatcher(a=[w for w, _ in sw], b=[w for w, *_ in hw], autojunk=False)
    hit = {}
    for a0, b0, n in sm.get_matching_blocks():
        for k in range(n):
            hit[a0 + k] = b0 + k
    for i, l in lines:
        idx = [k for k, (_, li) in enumerate(sw) if li == i]
        got = [hit[k] for k in idx if k in hit]
        if not got:
            print("NO MATCH", l[3]); continue
        a, b = hw[min(got)][1], hw[max(got)][2]
        # extend to cover unmatched first/last words (e.g. a scream) using neighbours
        if idx[0] not in hit and min(got) > 0:
            a = max(hw[min(got) - 1][2] + 0.02, a - 1.2)
        if idx[-1] not in hit and max(got) + 1 < len(hw):
            b = min(hw[max(got) + 1][1] - 0.02, b + 1.2)
        cfg["lines"][i][1], cfg["lines"][i][2] = round(a, 3), round(b, 3)
        print(f"{a:6.2f}-{b:6.2f} {len(got)}/{len(idx)} {l[3]}")
    p.write_text(json.dumps(cfg, indent=1))


if __name__ == "__main__":
    main()
