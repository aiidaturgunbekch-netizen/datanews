"""DataNews brand audio v2 — all original synthesis.
 opener(): 3.0 s 'data signal' — 3 rising blips (dots), 4th high blip, riser, impact at 2.4 s (logo flash)
 closer(): 3.0 s — descending notes, three 'dot' ticks, final chord hit at 1.2 s (logo flash), shimmer tail
 bed(sec): news bed, A minor 104 BPM, Am–F–C–G
"""
import numpy as np
from scipy.signal import lfilter, butter, fftconvolve
from scipy.io import wavfile
SR = 44100; BPM = 104; BEAT = 60 / BPM; BAR = 4 * BEAT
rng = np.random.default_rng(11)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, fc, o=2): b, a = butter(o, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc, o=2): b, a = butter(o, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def T(sec): return np.arange(int(sec * SR)) / SR

class Buf:
    def __init__(s, sec): s.x = np.zeros((int(sec * SR), 2))
    def add(s, sig, at, pan=0.0, g=1.0):
        i = int(at * SR); n = min(len(sig), len(s.x) - i)
        if n <= 0: return
        s.x[i:i + n, 0] += sig[:n] * g * (1 - max(pan, 0)); s.x[i:i + n, 1] += sig[:n] * g * (1 + min(pan, 0))

def reverb(x, sec=1.8, wet=0.25):
    t = T(sec); ir = np.stack([rng.standard_normal(len(t)) * np.exp(-t * 3.2) for _ in range(2)], 1)
    ir[:, 0] = lp(ir[:, 0], 6000); ir[:, 1] = lp(ir[:, 1], 6000); ir /= np.abs(ir).sum(0).max() / 6
    y = np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)
    return x * (1 - wet) + y * wet

def blip(m, sec=0.7, bright=0.45, dec=6.0):
    t = T(sec); f = hz(m)
    s = np.sin(2 * np.pi * f * t) + bright * np.sin(2 * np.pi * 2 * f * t) + 0.15 * np.sin(2 * np.pi * 3.01 * f * t)
    return s * np.exp(-t * dec) * np.minimum(1, t / 0.004)

def chord(ms, sec, cut=2500, att=0.02, dec=1.5):
    t = T(sec)
    s = sum(((t * hz(m) * d) % 1 * 2 - 1) for m in ms for d in (0.996, 1.004))
    return lp(s, cut) * np.minimum(1, t / att) * np.exp(-t * dec) / len(ms)

def boom(sec=1.2):
    t = T(sec); f = 38 + 90 * np.exp(-t * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5)

def riser(sec):
    t = T(sec); n = rng.standard_normal(len(t))
    out = np.zeros_like(n); seg = int(0.05 * SR)
    for i in range(0, len(n), seg):           # stepped filter sweep 400 Hz -> 9 kHz
        fc = 400 * (9000 / 400) ** (i / len(n)); out[i:i + seg] = lp(n[i:i + seg + 0], fc)[:len(out[i:i + seg])]
    return out * (t / sec) ** 2.2

def opener():
    b = Buf(3.0)
    for i, m in enumerate([81, 84, 88]):                 # A5 C6 E6 — the three dots
        b.add(blip(m), i * 0.25, (-0.45, 0, 0.45)[i], 0.32)
    b.add(blip(93, 1.2, 0.6, 4.0), 0.75, 0, 0.30)        # A6 high 'signal'
    b.add(chord([69, 72, 76, 83], 2.2, 3000, 0.6, 0.6), 0.75, 0, 0.22)   # Am(add9) swell
    b.add(riser(1.4), 1.0, 0, 0.10)
    b.add(boom(), 2.4, 0, 0.55)                          # impact = logo flash
    b.add(chord([57, 64, 69, 72, 76], 0.9, 4500, 0.005, 3.0), 2.4, 0, 0.35)
    b.add(blip(88, 0.6, 0.5, 7), 2.4, -0.3, 0.18); b.add(blip(93, 0.6, 0.5, 7), 2.45, 0.3, 0.16)
    x = reverb(b.x, 1.6, 0.3); x[-int(0.15 * SR):] *= np.linspace(1, 0.6, int(0.15 * SR))[:, None]
    return x

def closer():
    b = Buf(3.0)
    for i, m in enumerate([88, 84, 81]):                 # E6 C6 A5 descending
        b.add(blip(m, 0.5), i * 0.16, (0.4, 0, -0.4)[i], 0.26)
    for i in range(3):                                   # three 'dots' ticks
        b.add(blip(100, 0.12, 0.2, 40), 0.6 + i * 0.16, (-0.3, 0, 0.3)[i], 0.22)
    b.add(boom(1.5), 1.2, 0, 0.5)                        # final hit = logo flash
    b.add(chord([45, 57, 64, 69, 72, 76], 1.8, 4000, 0.005, 1.6), 1.2, 0, 0.38)
    b.add(blip(93, 1.6, 0.6, 2.5), 1.2, 0, 0.2)
    sh = hp(rng.standard_normal(int(1.6 * SR)), 6000) * np.exp(-T(1.6) * 2.5) * 0.05
    b.add(sh, 1.2, 0.2)
    x = reverb(b.x, 2.0, 0.35); x[-int(0.6 * SR):] *= np.linspace(1, 0, int(0.6 * SR))[:, None]
    return x

def bed(sec):
    b = Buf(sec)
    CH = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]
    for k in range(int(np.ceil(sec / BAR)) + 1):
        t0 = k * BAR; root, tri = CH[k % 4]
        t = T(BAR + 0.6)
        pad = sum(((t * hz(m + 12) * d) % 1 * 2 - 1) for m in tri for d in (0.995, 1.005))
        pad = lp(pad, 1200) * np.minimum(1, t / 0.4) * np.minimum(1, (BAR + 0.6 - t) / 0.5) * 0.035
        b.add(pad, t0, -0.3); b.add(np.roll(pad, 400), t0, 0.3)
        for kk, ln in ((0, 1.7), (2, 1.3), (3.5, 0.45)):
            t = T(ln * BEAT); f = hz(root - 12)
            bs = (np.sin(2 * np.pi * f * t) + 0.2 * lp((t * f % 1) * 2 - 1, 400)) * np.minimum(1, t / 0.01) * np.minimum(1, (ln * BEAT - t) / 0.05)
            b.add(bs * 0.2, t0 + kk * BEAT)
        pat = [0, 1, 2, 1, 0, 2, 1, 2]
        for kk in range(8):
            m = tri[pat[kk]] + 12 + (12 if kk == 7 else 0)
            b.add(lp(blip(m, 0.5, 0.3, 9), 3200) * 0.06, t0 + kk * BEAT / 2, 0.35 if kk % 2 else -0.35)
        for kk in (0, 2):
            t = T(0.35); f = 45 + 70 * np.exp(-t * 30)
            b.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 0.3, t0 + kk * BEAT)
        for kk in range(16):
            h = hp(rng.standard_normal(int(0.05 * SR)), 7000) * np.exp(-T(0.05) * 90)
            b.add(h * (0.045 if kk % 4 == 2 else 0.022), t0 + kk * BEAT / 4, 0.2)
        for kk in (1, 3):
            r = lp(hp(rng.standard_normal(int(0.12 * SR)), 1500), 6000) * np.exp(-T(0.12) * 35)
            b.add(r * 0.055, t0 + kk * BEAT, -0.1)
        if k % 4 == 0:                                   # brand motif echo every 4 bars, very soft
            for i, m in enumerate([81, 84, 88]): b.add(blip(m, 0.5) * 0.05, t0 + i * BEAT / 2, (-0.4, 0, 0.4)[i])
    x = reverb(b.x, 1.4, 0.18)
    x = np.tanh(x * 1.3) / 1.3
    f = int(1.0 * SR); x[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x

def norm(x, peak=0.89): return x / (np.abs(x).max() / peak)
def save(path, x): wavfile.write(path, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))

if __name__ == '__main__':
    import sys
    save('dn_opener.wav', norm(opener())); save('dn_closer.wav', norm(closer()))
    save('dn_bed_60s.wav', norm(bed(60)))
    full = np.concatenate([norm(opener()), norm(bed(30)) * 0.8, norm(closer())])
    save('dn_brand_demo.wav', norm(full)); print('ok')
