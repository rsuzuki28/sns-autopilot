"""Original lo-fi BGM generator (no third-party music, so no licence issues).
usage: python scripts/make_bgm.py out.wav seconds [seed]
"""
import sys, wave
import numpy as np

SR = 44100

def note(f, dur, amp=0.2, kind='sine'):
    t = np.arange(int(SR * dur)) / SR
    if kind == 'sine':
        w = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    else:  # soft square-ish for bass
        w = np.tanh(3 * np.sin(2 * np.pi * f * t))
    env = np.minimum(1, t / 0.02) * np.exp(-t * 2.5)
    return amp * w * env

def kick(dur=0.25):
    t = np.arange(int(SR * dur)) / SR
    f = 110 * np.exp(-t * 18) + 45
    return 0.9 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)

def hat(rng, dur=0.05):
    t = np.arange(int(SR * dur)) / SR
    return 0.12 * rng.standard_normal(len(t)) * np.exp(-t * 60)

def snare(rng, dur=0.18):
    t = np.arange(int(SR * dur)) / SR
    return (0.35 * rng.standard_normal(len(t)) + 0.2 * np.sin(2 * np.pi * 190 * t)) * np.exp(-t * 18)

def mtof(m): return 440 * 2 ** ((m - 69) / 12)

PROGS = [  # (root midi, chord intervals) per bar
    [(57, [0, 3, 7, 10]), (53, [0, 4, 7, 11]), (60, [0, 4, 7, 11]), (55, [0, 4, 7, 10])],  # Am7 Fmaj7 Cmaj7 G7
    [(62, [0, 3, 7, 10]), (55, [0, 4, 7, 10]), (60, [0, 4, 7, 11]), (57, [0, 3, 7, 10])],  # Dm7 G7 Cmaj7 Am7
]

def make(seconds, seed=0, bpm=92):
    rng = np.random.default_rng(seed)
    prog = PROGS[seed % len(PROGS)]
    beat = 60 / bpm
    bar = beat * 4
    n = int(SR * (seconds + 1))
    out = np.zeros(n)
    def add(sig, at):
        i = int(at * SR)
        if i >= n: return
        j = min(n, i + len(sig)); out[i:j] += sig[: j - i]
    t, b = 0.0, 0
    while t < seconds:
        root, iv = prog[b % 4]
        for k in iv:  # pad chord
            add(note(mtof(root + k), bar * 1.1, 0.07), t)
        add(note(mtof(root - 24), bar * 0.9, 0.25, 'sq'), t)
        for s in range(8):  # melody sparkle
            if rng.random() < 0.35:
                add(note(mtof(root + 12 + rng.choice(iv)), beat * 0.9, 0.06), t + s * beat / 2)
        for q in range(4):
            bt = t + q * beat
            if q in (0, 2): add(kick(), bt)
            if q in (1, 3): add(snare(rng), bt)
            add(hat(rng), bt); add(hat(rng) * 0.6, bt + beat / 2)
        t += bar; b += 1
    out = out[: int(SR * seconds)]
    # warm low-pass + vinyl noise
    k = np.ones(6) / 6; out = np.convolve(out, k, mode='same')
    out += 0.004 * rng.standard_normal(len(out))
    fade = int(SR * 1.5); out[-fade:] *= np.linspace(1, 0, fade); out[: int(SR * 0.3)] *= np.linspace(0, 1, int(SR * 0.3))
    out = out / (np.abs(out).max() + 1e-9) * 0.8
    return (out * 32767).astype(np.int16)

if __name__ == '__main__':
    path, sec = sys.argv[1], float(sys.argv[2]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    a = make(sec, seed)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())
    print(path, len(a) / SR)
