"""Assemble a multi-character dialogue track from per-character ElevenLabs takes.
Line cut points (seconds in each take) are listed in edits/<slug>.dialogue.json:
{"takes": {"ACE": "path.mp3", ...}, "pitch": {"ACE": 2.0}, "gap": 0.3,
 "lines": [["ACE", start, end, "text", extra_gap], ...]}
python tools/assemble_dialogue.py <slug>  -> audio/voice/<slug>.mp3"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
SR = 48000


def load(path, semi):
    f = 2 ** (semi / 12)
    af = (f"asetrate={int(44100 * f)},aresample={SR}:resampler=soxr:precision=28" if semi
          else f"aresample={SR}:resampler=soxr")
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ROOT / path), "-ar", "44100", "-ac", "1", "-c:a", "pcm_f32le", "-f", "wav", "-"],
                       capture_output=True, check=True).stdout
    tmp = ROOT / "output" / "cache" / "dlg_tmp.wav"; tmp.parent.mkdir(parents=True, exist_ok=True); tmp.write_bytes(r)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(tmp), "-af", af, "-ac", "1", "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32), f


def main():
    slug = sys.argv[1]
    cfg = json.loads((ROOT / "edits" / f"{slug}.dialogue.json").read_text())
    takes = {k: load(v, cfg.get("pitch", {}).get(k, 0)) for k, v in cfg["takes"].items()}
    out, t = [], 0.0
    for i, (who, a, b, text, *extra) in enumerate(cfg["lines"]):
        y, f = takes[who]
        a2, b2 = max(0, a - 0.05) / f, (b + 0.12) / f          # resample shortens time by f
        seg = y[int(a2 * SR):int(b2 * SR)].copy()
        n = int(0.01 * SR); seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
        gap = (cfg.get("gap", 0.3) + (extra[0] if extra else 0)) if i else 0.1
        out += [np.zeros(int(gap * SR), np.float32), seg]
        t += gap
        print(f"{t:6.2f} {who:9s} {text}")
        t += len(seg) / SR
    out.append(np.zeros(int(0.5 * SR), np.float32))
    y = np.concatenate(out)
    wav = ROOT / "output" / "cache" / f"{slug}_dialogue.wav"; sf.write(wav, y, SR)
    dst = ROOT / "audio" / "voice" / f"{slug}.mp3"; dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af", "loudnorm=I=-16:TP=-1.5:LRA=9",
                    "-ar", "44100", "-b:a", "192k", str(dst)], check=True)
    print("->", dst, f"{len(y) / SR:.1f}s")


if __name__ == "__main__":
    main()
