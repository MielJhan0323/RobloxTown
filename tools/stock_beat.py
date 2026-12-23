"""Original royalty-free 'aura' beat (no piano): dark minor synth pad, 808 sub bass, trap hats, snare/clap.
python tools/stock_beat.py [out.wav] [seconds] -> output/music/zero_aura_beat.wav"""
import sys
import numpy as np
import soundfile as sf

SR = 44100
BPM = 140
out = sys.argv[1] if len(sys.argv) > 1 else "output/music/zero_aura_beat.wav"
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 75.0
beat = 60.0 / BPM
N = int(secs * SR)
mix = np.zeros(N)
rng = np.random.default_rng(7)


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(sig, t):
    i = int(t * SR)
    if i >= N:
        return
    j = min(N, i + len(sig))
    mix[i:j] += sig[: j - i]


def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
    return e


# chords (A minor feel): Am - F - C - G  -> roots MIDI 57 53 48 55 ; dark pad = saw stack, lowpassed
prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]
bar = 4 * beat
nbars = int(secs / bar) + 1


def lowpass(x, a):
    y = np.zeros_like(x)
    acc = 0.0
    for k in range(len(x)):
        acc += a * (x[k] - acc)
        y[k] = acc
    return y


for b in range(nbars):
    root, ch = prog[b % 4]
    t0 = b * bar
    n = int(bar * SR)
    t = np.arange(n) / SR
    pad = np.zeros(n)
    for m in ch:
        for det in (-0.08, 0.0, 0.08):
            f = note(m + 12) * (1 + det / 100)
            pad += 2 * ((t * f) % 1) - 1
    pad = lowpass(pad / 9, 0.06) * (0.5 - 0.5 * np.cos(2 * np.pi * np.minimum(t / bar, 1)))  # swell per bar
    add(pad * 0.28, t0)
    intro = b < 2                                       # first 2 bars: pad only (rule line breathes)
    if intro:
        continue
    # 808: root on beat 1 and the "and" of 3, long decay with pitch drop
    for off in (0, 2.5 * beat):
        n8 = int(1.2 * SR)
        tt = np.arange(n8) / SR
        f = note(root - 24) * (1 + 0.6 * np.exp(-tt * 30))
        ph = 2 * np.pi * np.cumsum(f) / SR
        s808 = np.tanh(2.2 * np.sin(ph)) * env(n8, 0.002, 0.45)
        add(s808 * 0.55, t0 + off)
    # kick on 1, snare/clap on 3
    nk = int(0.3 * SR)
    tk = np.arange(nk) / SR
    kick = np.sin(2 * np.pi * np.cumsum(60 + 120 * np.exp(-tk * 40)) / SR) * env(nk, 0.001, 0.09)
    add(kick * 0.7, t0)
    ns = int(0.25 * SR)
    sn = rng.normal(0, 1, ns) * env(ns, 0.001, 0.07)
    sn = sn - lowpass(sn, 0.15)
    for off in (2 * beat, 6 * beat):
        add(sn * 0.35, t0 + off * 0.5 if off > 4 * beat else t0 + off)
    # trap hats: 8ths, with 16th/32nd rolls every other bar
    nh = int(0.04 * SR)
    hat = rng.normal(0, 1, nh) * env(nh, 0.0005, 0.012)
    hat = hat - lowpass(hat, 0.5)
    for k in range(8):
        add(hat * 0.16, t0 + k * beat / 2)
    if b % 2:
        for k in range(8):
            add(hat * 0.1, t0 + 3 * beat + k * beat / 8)

mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.8
fade = int(2.5 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
st = np.stack([mix, np.roll(mix, 220)], axis=1)   # slight stereo width
sf.write(out, st, SR)
print("beat ->", out, f"{secs:.0f}s")
