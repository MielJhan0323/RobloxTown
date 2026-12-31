"""Multi-character Kokoro voice track, tuned to the In This Town reference style:
one line at a time, per-character voice/speed/pitch, snappy 0.3 s gaps, punchy compression.
python tools/kokoro_cast.py <slug>   (reads '## Narration / dialogue' lines 'WHO: text' / 'WHO (narration): text')
-> audio/voice/<slug>.mp3 (+ per-line wavs in output/voice_takes/<slug>_lines/)"""
import re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
KD = ROOT / "output" / "stock" / "kokoro"
# voice, speed, pitch semitones (resample: also speeds up, like the reference's pitched kids)
CAST = {"ACE": ("am_puck", 1.0, 4.0), "ELLIE": ("af_bella", 1.0, 3.5), "AURA LORD": ("am_onyx", 0.82, -3.5),
        "KID": ("af_sky", 1.0, 5.5)}
# per-line overrides: (match text, voice or None, speed mult, extra gap before)
LINE_FX = [("You're so pathetic", "af_nicole", 0.85, 0.15), ("Ha.", "af_nicole", 1.0, 0.6),
           ("No, no, no, no", None, 1.25, 0), ("Please! I'm begging", None, 1.2, 0), ("Please. Forget it", None, 1.15, 0),
           ("I tripped. On nothing", None, 0.92, 0), ("One million...", None, 0.85, 0.2), ("...Your what", None, 0.85, 0.25),
           ("That's me. One million", None, 0.92, 0), ("What?", None, 1.2, 0), ("Pose. Now", None, 1.15, 0),
           ("Together!", None, 1.1, 0), ("You two? Pathetic", None, 0.9, 0.3), ("I've never said yes", None, 0.95, 0.15)]


def lines(slug):
    s = (ROOT / "scripts" / f"{slug}.md").read_text()
    body = s.split("## Narration / dialogue")[1].split("\n## ")[0]
    out = []
    for l in body.strip().splitlines():
        m = re.match(r"([A-Z ]+?)(?: \(narration\))?: (.+)", l.strip())
        if m:
            out.append((m[1].strip(), m[2].strip()))
    return out


def main():
    slug = sys.argv[1]
    from kokoro_onnx import Kokoro
    k = Kokoro(str(KD / "kokoro-v1.0.onnx"), str(KD / "voices-v1.0.bin"))
    tmp = ROOT / "output" / "voice_takes" / f"{slug}_lines"; tmp.mkdir(parents=True, exist_ok=True)
    SR = 48000
    track = []
    for i, (who, text) in enumerate(lines(slug)):
        voice, speed, semi = CAST[who]
        gap = 0.3
        for key, v2, sm, g in LINE_FX:
            if key in text:
                voice = v2 or voice; speed *= sm; gap += g
        a, sr = k.create(text, voice=voice, speed=min(speed, 1.6), lang="en-us")
        raw = tmp / f"{i:02d}_raw.wav"; sf.write(raw, a, sr)
        f = 2 ** (semi / 12)
        fx = (f"asetrate={int(sr * f)},aresample={SR},highpass=f=80,"
              "equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.0:g=4,equalizer=f=9000:t=q:w=1.0:g=2,"
              "acompressor=threshold=0.1:ratio=4:attack=3:release=90:makeup=2,"
              "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_threshold=-45dB:stop_duration=0.12")
        o = tmp / f"{i:02d}_{who.replace(' ', '')}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", fx, "-ac", "1", o], check=True)
        y, _ = sf.read(o)
        track.append(np.zeros(int(SR * gap))); track.append(y)
        print(f"{i:02d} {who:9s} {voice:9s} x{speed:.2f} {semi:+.1f}st {len(y)/SR:4.1f}s  {text}")
    y = np.concatenate(track[1:] + [np.zeros(int(SR * 0.4))])
    wav = tmp / "full.wav"; sf.write(wav, y, SR)
    out = ROOT / "audio" / "voice" / f"{slug}.mp3"; out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5:LRA=7",
                    "-ar", "44100", "-b:a", "192k", out], check=True)
    print("->", out, f"{len(y)/SR:.1f}s")


if __name__ == "__main__":
    main()
