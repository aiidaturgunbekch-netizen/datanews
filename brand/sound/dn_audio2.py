"""DataNews brand audio v3 — positive TV-news style (all original synthesis).
D major, 122 BPM, I–V–vi–IV (D–A–Bm–G). Driving 16th staccato 'strings', pulsing 8th bass,
four-on-the-floor soft kick, claps on 2&4, offbeat open hats, bright bell motif.
"""
import numpy as np
from dn_audio import Buf, T, SR, hz, lp, hp, reverb, blip, norm, save, rng
BPM = 122; BEAT = 60 / BPM; BAR = 4 * BEAT
CH = [(50, [62, 66, 69]), (45, [61, 64, 69]), (47, [62, 66, 71]), (43, [62, 67, 71])]  # D A Bm G

def saw(f, t): return (t * f % 1) * 2 - 1
def stab(ms, sec, cut=3500, dec=14.0):
    t = T(sec); s = sum(saw(hz(m) * d, t) for m in ms for d in (0.995, 1.005)) / len(ms)
    return lp(s, cut) * np.exp(-t * dec) * np.minimum(1, t / 0.003)
def bell(m, sec=0.9, dec=4.5):
    t = T(sec); f = hz(m)
    s = np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*2.0*f*t)*np.exp(-t*6) + 0.25*np.sin(2*np.pi*3.0*f*t)*np.exp(-t*9) + 0.12*np.sin(2*np.pi*4.2*f*t)*np.exp(-t*12)
    return s * np.exp(-t * dec) * np.minimum(1, t / 0.002)
def kick():
    t = T(0.3); f = 50 + 90 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
def clap():
    n = int(0.18 * SR); x = hp(rng.standard_normal(n), 1200); x = lp(x, 7000)
    e = np.exp(-np.arange(n) / SR * 22); e[:int(.012*SR)] *= (np.sin(np.linspace(0, 6*np.pi, int(.012*SR)))**2 + .3)
    return x * e
def hat(open_=False):
    n = int((0.16 if open_ else 0.04) * SR)
    return hp(rng.standard_normal(n), 8000) * np.exp(-np.arange(n) / SR * (18 if open_ else 80))
def timp(m=38):
    t = T(1.0); f = hz(m) * (1 + 0.15 * np.exp(-t * 20))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * lp(rng.standard_normal(len(t)), 300) * np.exp(-t * 20)) * np.exp(-t * 4)

MOTIF = [(0, 74), (0.5, 78), (1.0, 81), (2.0, 83), (2.5, 81), (3.0, 78)]   # D F# A | B A F#  (bell, bars 1&3)

def bed(sec):
    b = Buf(sec)
    for k in range(int(np.ceil(sec / BAR)) + 1):
        t0 = k * BAR; root, tri = CH[k % 4]
        for q in range(4): b.add(kick() * 0.30, t0 + q * BEAT)
        for q in (1, 3): b.add(clap() * 0.16, t0 + q * BEAT, -0.05)
        for q in range(4): b.add(hat(True) * 0.05, t0 + q * BEAT + BEAT / 2, 0.25)
        for q in range(16): b.add(hat() * (0.03 if q % 2 else 0.018), t0 + q * BEAT / 4, -0.2)
        for q in range(8):                                    # pulsing 8th bass, octave bounce
            m = root - 12 + (12 if q % 2 else 0); t = T(BEAT / 2 * 0.9)
            bs = (np.sin(2 * np.pi * hz(m) * t) + 0.35 * lp(saw(hz(m), t), 900)) * np.minimum(1, t / .005) * np.exp(-t * 5)
            b.add(bs * 0.17, t0 + q * BEAT / 2)
        pat = [0, 1, 2, 1, 2, 1, 0, 1, 0, 1, 2, 1, 2, 1, 0, 2]  # driving 16th staccato ostinato
        for q in range(16):
            m = tri[pat[q]] + (12 if q in (4, 12) else 0)
            b.add(stab([m], 0.16, 4200, 22) * 0.10, t0 + q * BEAT / 4, (-0.4 if q % 2 else 0.4))
        b.add(stab([m - 12 for m in tri], BAR, 2200, 1.2) * 0.07, t0, 0)   # sustained warm chord under
        if k % 2 == 0:
            for at, m in MOTIF: b.add(bell(m) * 0.09, t0 + at * BEAT, 0.15)
        if k % 4 == 0: b.add(timp(38) * 0.18, t0)
    x = reverb(b.x, 1.3, 0.16); x = np.tanh(x * 1.4) / 1.4
    f = int(1.0 * SR); x[:int(0.2 * SR)] *= np.linspace(0, 1, int(0.2 * SR))[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x

def opener():
    """3 s: bright rising 'data signal' D6–F#6–A6–D7 on bells + chord hit with timpani, ring-out."""
    b = Buf(3.0)
    for i, m in enumerate([74, 78, 81]): b.add(bell(m + 12, 1.4, 3.0) * 0.36, 0.15 + i * 0.2, (-0.35, 0, 0.35)[i])
    b.add(bell(98, 1.8, 2.2) * 0.34, 0.75)
    b.add(stab([50, 62, 66, 69, 74], 2.0, 4500, 1.6) * 0.42, 0.75)
    b.add(timp(38) * 0.42, 0.75); b.add(kick() * 0.4, 0.75)
    t = T(0.7); sw = hp(rng.standard_normal(len(t)), 3000) * (t / 0.7) ** 2 * 0.05; b.add(sw, 0.05)
    x = reverb(b.x, 1.8, 0.28); x[-int(.5*SR):] *= np.linspace(1, 0, int(.5*SR))[:, None]
    return x

def closer():
    """3 s: immediate 'tarss' — big D chord hit at 0.1 s (logo flash) + timpani + bells, ring-out."""
    b = Buf(3.0)
    b.add(stab([38, 50, 62, 66, 69, 74], 2.6, 5000, 1.2) * 0.5, 0.1)
    b.add(timp(38) * 0.5, 0.1); b.add(kick() * 0.5, 0.1)
    t = T(0.1); b.add(hp(rng.standard_normal(len(t)), 2500) * (t / 0.1) ** 2 * 0.08, 0.0)
    for i, m in enumerate([86, 90, 93, 98]): b.add(bell(m, 2.0, 2.3) * 0.17, 0.1 + i * 0.08, (-0.3, -0.1, 0.1, 0.3)[i])
    x = reverb(b.x, 2.0, 0.3); x[-int(.8*SR):] *= np.linspace(1, 0, int(.8*SR))[:, None]
    return x

if __name__ == '__main__':
    save('dn_opener.wav', norm(opener(), .95)); save('dn_closer.wav', norm(closer(), .95))
    save('dn_bed_60s.wav', norm(bed(60))); save('bed_sogum.wav', norm(bed(45.6)))
    demo = np.concatenate([norm(opener(), .95), norm(bed(20)) * .6, norm(closer(), .95)])
    save('DataNews_brand_demo.wav', demo); print('ok')
