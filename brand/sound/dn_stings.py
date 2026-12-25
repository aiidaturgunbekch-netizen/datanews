"""Serious TV-news opener/closer v4 (original synthesis). D power-chord brass, low staccato strings,
toms build, sub impact, timpani, crash. Tempo 122 to match the bed."""
import numpy as np
from dn_audio import Buf, T, SR, hz, lp, hp, reverb, norm, save, rng
from dn_audio2 import kick, timp
from scipy.signal import lfilter, butter
BEAT = 60 / 122; S16 = BEAT / 4

def brass(ms, sec, att=0.04, dec=0.8, fmax=3200, fmin=500):
    t = T(sec); out = np.zeros(len(t))
    scoop = 1 - 0.02 * np.exp(-t * 40)
    for m in ms:
        for d in (0.994, 1.0, 1.006):
            ph = np.cumsum(hz(m) * d * scoop) / SR; out += (ph % 1) * 2 - 1
    out /= len(ms) * 3
    # filter envelope: open fast then close (block-wise)
    y = np.zeros_like(out); blk = 512
    for i in range(0, len(out), blk):
        tt = i / SR; fc = fmin + (fmax - fmin) * min(1, tt / att) * np.exp(-tt * 2.5)
        b, a = butter(2, max(fc, 200) / (SR / 2)); y[i:i+blk] = lfilter(b, a, out[max(0,i-2048):i+blk])[-len(out[i:i+blk]):]
    return y * np.minimum(1, t / 0.008) * np.exp(-t * dec)

def lowstr(m, sec=0.12):
    t = T(sec); s = sum(((t * hz(m) * d) % 1 * 2 - 1) for d in (0.997, 1.003)) / 2
    return lp(s, 1800) * np.exp(-t * 18) * np.minimum(1, t / 0.004)

def tom(m=45, sec=0.4):
    t = T(sec); f = hz(m) * (1 + 0.5 * np.exp(-t * 25))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.2 * lp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 30)) * np.exp(-t * 8)

def boom(sec=2.2):
    t = T(sec); f = 32 + 60 * np.exp(-t * 12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.8) * np.minimum(1, t / 0.003)

def crash(sec=2.6):
    t = T(sec); n = hp(rng.standard_normal(len(t)), 4500)
    met = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (3120, 4470, 5310, 6870, 8240)) * 0.15
    return (n + met) * np.exp(-t * 1.6) * np.minimum(1, t / 0.002)

def revswell(sec=0.9):
    t = T(sec); n = hp(rng.standard_normal(len(t)), 2500); return lp(n, 9000) * (t / sec) ** 3

POW = [38, 45, 50, 57, 62]          # D power chord, wide (D2 A2 D3 A3 D4)
POWH = [50, 57, 62, 69, 74]

def opener():
    b = Buf(3.0)
    # low staccato strings 16ths for 4 beats, accents on syncopation
    pat = [38, 38, 50, 38, 38, 50, 38, 45, 38, 38, 50, 38, 45, 47, 48, 49]
    for i, m in enumerate(pat): b.add(lowstr(m) * (0.32 if i % 4 == 0 else 0.22), i * S16, (-0.2 if i % 2 else 0.2))
    # brass stabs: beat 1, '&' of 2, beat 4
    for at, g in ((0.0, 0.34), (1.5 * BEAT, 0.30), (3 * BEAT, 0.30)):
        b.add(brass(POW, 0.35, 0.02, 4.0, 2600) * g, at); b.add(tom(43) * 0.25, at)
    # tom build in last beat
    for i in range(4): b.add(tom(45 + i * 2, 0.25) * (0.16 + 0.04 * i), 3 * BEAT + i * S16, (-0.3, -0.1, 0.1, 0.3)[i])
    b.add(revswell(4 * BEAT) * 0.10, 0.0)
    # IMPACT on bar 2 beat 1
    H = 4 * BEAT
    b.add(brass(POW + POWH[2:], 3.0 - H, 0.05, 0.9, 3400) * 0.5, H)
    b.add(boom() * 0.6, H); b.add(timp(38) * 0.45, H); b.add(kick() * 0.5, H); b.add(crash() * 0.09, H, 0.15)
    x = reverb(b.x, 2.0, 0.24); x[-int(.6*SR):] *= np.linspace(1, 0.35, int(.6*SR))[:, None]
    return x, H

def closer():
    b = Buf(3.0); H = 0.40
    b.add(revswell(H) * 0.12, 0.0)
    for at in (0.0, 0.16):                                  # ta-ta …
        b.add(brass(POW, 0.14, 0.01, 10, 2600) * 0.32, at); b.add(tom(43, 0.2) * 0.25, at); b.add(lowstr(38, 0.12) * 0.3, at)
    b.add(brass(POW + POWH[2:], 2.6, 0.04, 1.0, 3600) * 0.55, H)    # … TAAM
    b.add(boom() * 0.65, H); b.add(timp(38) * 0.5, H); b.add(kick() * 0.55, H); b.add(crash() * 0.1, H, -0.1)
    x = reverb(b.x, 2.2, 0.26); x[-int(.9*SR):] *= np.linspace(1, 0, int(.9*SR))[:, None]
    return x, H

if __name__ == '__main__':
    o, ho = opener(); c, hc = closer()
    save('dn_opener.wav', norm(o, .95)); save('dn_closer.wav', norm(c, .95)); print('hits', round(ho, 3), hc)
