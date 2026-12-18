"""Makes the channel's own sounds and the music beds under the show, from nothing but arithmetic. The opening theme too, until there's a recorded one: put that in studio/assets/sfx/theme.mp3, with its big moment 7.2 seconds in.
   python tools/sound.py chat            needs numpy, scipy and ffmpeg"""
import os, subprocess, sys, tempfile, wave
import numpy as np
from scipy.signal import butter, lfilter, fftconvolve
SR = 44100; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio', 'assets', 'sfx'); R = np.random.default_rng(1974); T = lambda d: np.arange(int(d * SR)) / SR; N = lambda d: R.standard_normal(int(d * SR))
def flt(x, f, k='low', o=2): b, a = butter(o, np.array(f) / (SR / 2), k); return lfilter(b, a, x)
def add(b, at, s, g=1.):
    i = int(at * SR); n = min(len(s), len(b) - i)
    if n > 0: b[i:i + n] += s[:n] * g
def fade(x, a=.004, r=.03): n, m = int(a * SR), int(r * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
IR = [flt(R.standard_normal(int(2.4 * SR)) * np.exp(-T(2.4) * 2.6), [180, 5200], 'band') for _ in 'LR']; IR = [i / np.sqrt(np.sum(i ** 2)) for i in IR]
def room(x, wet=.35): return np.stack([x * (1 - wet * .5) + wet * fftconvolve(x, i)[:len(x)] for i in IR], 1)
def save(n, x, peak=.8, q='112k'):
    x = x if x.ndim == 2 else np.stack([x, x], 1); x = x / np.abs(x).max() * peak
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as t: p = t.name
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-b:a', q, os.path.join(OUT, n + '.mp3')], check=True); os.remove(p)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def brass(f, d, v=1.):
    """A short brass stab: a bright wave that opens and closes."""
    t = T(d); vib = 1 + .0015 * np.sin(2 * np.pi * 5.2 * t); e = np.minimum(1, t / .025) * np.exp(-t * 1.6); return sum(np.sin(2 * np.pi * f * k * t * vib + k) / k * np.exp(-k * (.12 + .5 * np.exp(-t * 22) + t * .25)) for k in range(1, 12)) * e * v
def kick(d=.4): t = T(d); return np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t * 34)))) * np.exp(-t * 9) + flt(N(d), 3000) * np.exp(-t * 200) * .5
def snare(d=.3): t = T(d); return np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26) * .6 + flt(N(d), [900, 9000], 'band') * np.exp(-t * 17)
def hat(d=.06): return flt(N(d), 7000, 'high') * np.exp(-T(d) * 80)
def sweep(d, lo, hi, p=1.):
    t = T(d); w = np.zeros(len(t)); n = N(d)
    for a in range(0, len(t), 1024): k = a / len(t); q = np.sin(np.pi * k) ** p; seg = flt(n[max(0, a - 2048):a + 1024], [lo * (1 + 6 * q), hi * (1 + 5 * q)], 'band')[-min(1024, len(t) - a):]; w[a:a + len(seg)] = seg
    return w * np.sin(np.pi * t / d) ** 2
def loop(M, n): M = M.copy(); k = len(M) - n; M[:k] += M[n:]; return M[:n]
def tone(f, d, ks=(1,), dec=0., a=.004, r=.04): t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.2 * np.exp(-t * dec * (1 + .35 * k)) for k in ks), a, r)
def bells(f, d, g=1., parts=((1, 1, 1.6), (2.76, .5, 2.6), (5.4, .25, 4.5), (8.9, .12, 7.))): t = T(d); return fade(sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * k) for r, a, k in parts), .001, .05) * g
def pluck(f, d=.9, b=1.): t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t * (1 + .0002 * k * k)) / k ** (1.1 / b) * np.exp(-t * (3 + 2.2 * k)) for k in range(1, 10)), .002, .05)
def vibes(f, d=1.6): t = T(d); return fade((np.sin(2 * np.pi * f * t) + .22 * np.sin(8 * np.pi * f * t) * np.exp(-t * 7)) * np.exp(-t * 1.9) * (1 + .28 * np.sin(2 * np.pi * 5.4 * t)), .002, .1)
def organ(f, d): t = T(d); v = t + .00035 * np.sin(2 * np.pi * 6.1 * t) / 1; return fade(sum(np.sin(2 * np.pi * f * k * v) * g for k, g in ((.5, .5), (1, 1), (1.5, .35), (2, .5), (3, .22), (4, .16))), .02, .06)
def piano(f, d=1.2): t = T(d); return fade(sum(np.sin(2 * np.pi * f * k * t * (1 + .00035 * k * k)) * .8 ** k * np.exp(-t * (1.6 + .7 * k)) for k in range(1, 9)) + flt(N(d), 2400) * np.exp(-t * 120) * .06, .002, .08)
def upright(f, d): t = T(d); return fade((np.sin(2 * np.pi * f * t) + .55 * np.sin(4 * np.pi * f * t) * np.exp(-t * 4) + .25 * np.sin(6 * np.pi * f * t) * np.exp(-t * 8)) * np.exp(-t * 2.1) + flt(N(d), 900) * np.exp(-t * 90) * .12, .004, .05)
def strings(f, d, a=.8): t = T(d); e = np.clip(np.minimum(t / a, (d - t) / a), 0, 1) ** .8; return sum(flt(2 * ((f * (1 + x) * t + p) % 1) - 1, min(2600, f * 5)) for x, p in ((-.0022, .1), (.0005, .43), (.0026, .77))) / 3 * e
def snap(): return flt(N(.09), [1500, 5200], 'band') * np.exp(-T(.09) * 70)
def brush(d=.22): return flt(N(d), [2200, 9000], 'band') * np.sin(np.pi * np.clip(T(d) / d, 0, 1)) ** .6
def ride(d=.5): t = T(d); return flt(N(d), 5500, 'high') * np.exp(-t * 14) * .6 + sum(np.sin(2 * np.pi * f * t) for f in (3170, 4210, 5430)) * np.exp(-t * 9) * .05
class Mix:
    def __init__(s, L, tail=2.): s.L = L; s.M = np.zeros((int((L + tail) * SR), 2))
    def lay(s, at, x, g=1., pan=0.):
        i = max(0, int(at * SR)); n = min(len(x), len(s.M) - i)
        if n > 0: s.M[i:i + n, 0] += x[:n] * g * (1 - pan) / 1.4; s.M[i:i + n, 1] += x[:n] * g * (1 + pan) / 1.4
    def out(s, name, wet=.2, peak=.6, q='128k'): m = s.M.mean(1); w = np.stack([fftconvolve(m, i)[:len(s.M)] for i in IR], 1); save(name, loop(s.M + w * wet, int(s.L * SR)), peak, q)
def common(tail=170):
    save('whoosh', room(sweep(.8, 180, 900), .25), .6); t = T(.12); save('tick', room(fade(np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 60) + .5 * np.sin(2 * np.pi * 2850 * t) * np.exp(-t * 80), .001, .03), .2), .5)
    d = 20; b = np.stack([flt(N(d), tail) * .5 + flt(N(d), [200, 1200], 'band') * .03 for _ in 'LR'], 1); x = int(1.5 * SR); r = np.linspace(0, 1, x)[:, None]; b[:x] = b[:x] * r + b[-x:] * (1 - r); save('room', b[:-x], .5, '96k')
def boom(): t = T(2.6); return fade(np.sin(2 * np.pi * (38 * t + 5 * (1 - np.exp(-t * 14)))) * np.exp(-t * 1.9) + flt(N(2.6), 240) * np.exp(-t * 6) * 1.6, .002, .5)

def horns(ns, d, v=1.): return sum(brass(hz(n), d, v) for n in ns)
def crash(d=2.2): return flt(N(d), 4200, 'high') * np.exp(-T(d) * 2.1) + flt(N(d), [2200, 5200], 'band') * np.exp(-T(d) * 5) * .4
def roll(d, a=.25, b=1.):
    x = np.zeros(int((d + .2) * SR)); at = 0.
    while at < d: add(x, at, snare(.12), (a + (b - a) * (at / d) ** 1.6) * R.uniform(.85, 1.1)); at += .042
    return x
def crowd(d, up=.25, down=1.4, claps=26., whoop=5):
    """A studio audience: lots of hands, and some people who can't help themselves."""
    t = T(d); e = np.clip(np.minimum(t / up, (d - t) / down), 0, 1); x = np.zeros(len(t))
    for _ in range(int(claps * d * 6)): at = R.uniform(0, d - .06); f = R.uniform(900, 2100); add(x, at, flt(N(.03), [f * .7, f * 1.6], 'band') * np.exp(-T(.03) * 190), R.uniform(.3, 1.) ** 2 * e[int(at * SR)])
    r = np.zeros(len(t))
    for _ in range(26):                                                              # the roar: voices on ah, each a little different
        f = R.uniform(170, 420); ph = 2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * R.uniform(.3, 1.2) * t + R.uniform(0, 6)) + .012 * np.sin(2 * np.pi * R.uniform(5, 7) * t))) / SR; r += sum(np.sin(ph * k) / k for k in range(1, 9)) * np.clip(np.sin(np.pi * np.clip((t / d - R.uniform(-.1, .25)) * R.uniform(1., 1.6), 0, 1)), 0, 1)
    x = x * 1.1 + (flt(r, [600, 1300], 'band') * .030 + flt(N(d), [500, 2400], 'band') * .16) * e
    for _ in range(whoop): at = R.uniform(.1, max(.2, d - 1.2)); q = T(.55); f0 = R.uniform(520, 820); add(x, at, flt(sum(np.sin(2 * np.pi * np.cumsum(f0 * k * (1 + .7 * np.sin(np.pi * q / .62))) / SR) / k for k in range(1, 5)), [500, 3200], 'band') * np.sin(np.pi * q / .55) ** .7, .10)
    return x

def chat():
    common(140); q = .45                                                              # 133 and a third beats a minute, so the fifth bar lands at 7.2 seconds
    X = Mix(15.6, 1.2); B4 = lambda b, k=0.: (b * 4 + k) * q
    CH = [(36, (60, 64, 69, 74)), (33, (61, 64, 67, 70)), (38, (60, 65, 69, 72)), (31, (59, 65, 69, 76)), (36, (64, 67, 72, 76)), (41, (63, 67, 72, 77)), (31, (62, 65, 71, 77))]
    for b, (r, n) in enumerate(CH):
        big = b >= 4; nx = CH[min(b + 1, 6)][0]
        for k, m in enumerate((r, r + 4, r + 7, nx + (1 if nx <= r else -1))): X.lay(B4(b, k), upright(hz(m + 12 if m < 33 else m), q + .12), .42 if big else .34)
        for k in (0, 1, 1.66, 2, 3, 3.66): X.lay(B4(b, k), ride(), .10 if big else .06, .25)
        for k in (1, 3): X.lay(B4(b, k), snap(), .26, -.2); big and X.lay(B4(b, k), snare(.2), .22)
        for k in ((0, 2) if not big else (0, 1.66, 2)): X.lay(B4(b, k), kick(), .34 if big else .2)
        if not big:
            for k, d in (((.66, .2), (2, .3)), ((1.66, .25), (3, .25)), ((.66, .2), (1.66, .2), (3, .3)), ())[b]: X.lay(B4(b, k), fade(horns(n, d), .003, .05), .07 + .012 * b)
            for k, j in (((0, 3), (.66, 2), (1, 3), (2.66, 1)), ((0, 2), (1, 3), (2, 2)), ((0, 3), (.66, 2), (1, 3), (2.66, 3)), ((0, 3),))[b]: X.lay(B4(b, k), vibes(hz(n[j] + 12), .9), .10, .35)
    X.lay(B4(3), roll(4 * q), .26); X.lay(B4(3), sweep(4 * q, 300, 1500, .6), .25)
    for k, m in enumerate((67, 69, 71, 74, 76, 77, 79, 83)): X.lay(B4(3, 2 + k * .25), fade(brass(hz(m), .13), .002, .03), .15 + .01 * k)
    TUNE = ((0, 84, .62), (.66, 79, .3), (1, 81, .3), (1.66, 84, .62), (3, 79, .3), (3.66, 81, .3), (4, 84, .6), (4.66, 86, .3), (5, 87, .55), (5.66, 86, .3), (6.33, 84, .5), (7, 81, .55), (8, 83, .3), (8.66, 86, .3), (9, 89, .9), (10.33, 88, .3), (10.66, 86, .3), (11, 83, .5))
    for k, m, d in TUNE: X.lay(B4(4, k), fade(horns((m, m - 12), d, 1.) + .5 * horns((m - 5,), d), .003, .04), .16, -.12); X.lay(B4(4, k), bells(hz(m + 12), .8), .035, .4)
    for b in (4, 5, 6):
        for k, d in ((1, .22), (2.66, .3)): X.lay(B4(b, k), fade(horns(CH[b][1], d), .003, .05), .09, .2)
    X.lay(B4(4), crash(), .34, .2); X.lay(B4(4), crowd(4.5, .1, 2.5, 18, 4), .16); X.lay(B4(6, 3), roll(q), .2)
    for at, v in ((B4(7), 1.), (B4(7, .66), .7), (B4(7, 1.33), 1.1)): X.lay(at, fade(horns((60, 64, 67, 72, 76, 79), .25 if at < B4(7, 1) else 1.6), .003, .06 if at < B4(7, 1) else .6), .13 * v); X.lay(at, kick(), .5); X.lay(at, snare(.25), .3)
    X.lay(B4(7, 1.33), crash(), .34, -.2); X.lay(B4(7, 1.33), bells(hz(96), 1.6), .06, .3); M = X.M.copy(); m = M.mean(1); M += np.stack([fftconvolve(m, i)[:len(M)] for i in IR], 1) * .2; M[-int(.8 * SR):] *= np.linspace(1, 0, int(.8 * SR))[:, None]; save('theme', M, .85, '160k')

    w = np.zeros(int(1.9 * SR))
    for at, ns, d in ((0, (60, 64, 67, 72), .16), (.15, (60, 64, 69, 74), .16), (.30, (62, 67, 71, 79), 1.1)): add(w, at, fade(horns(ns, d), .003, .05 if d < .5 else .4), .3); add(w, at, snare(.15), .3)
    add(w, .3, kick(), 1.); add(w, .3, crash(1.5), .3); save('sting', room(w, .26), .75)
    c = np.zeros(int(2.2 * SR))                                                        # right answer: three bells up and a big chord
    for i, m in enumerate((79, 84, 88)): add(c, i * .075, bells(hz(m), 1.4), .5)
    add(c, .22, bells(hz(91), 1.8), .6); add(c, .22, fade(horns((64, 67, 72, 76), .9), .004, .4), .26); add(c, .22, kick(), .6); save('correct', room(c, .3), .7)
    t = T(1.05); z = np.sign(np.sin(2 * np.pi * 116 * t)) * .5 + np.sign(np.sin(2 * np.pi * 118.6 * t)) * .5 + np.sign(np.sin(2 * np.pi * 232.8 * t)) * .22; b = np.zeros(int(1.4 * SR)); add(b, 0, flt(N(.05), [200, 2600], 'band') * np.exp(-T(.05) * 90), 1.5); add(b, .03, fade(flt(z, [90, 2600], 'band'), .004, .12), .8); save('buzzer', room(b, .14), .62)
    d = np.zeros(int(2.9 * SR)); add(d, 0, flt(roll(2.4, .3, 1.), [120, 5200], 'band'), .8); add(d, 0, flt(roll(2.4, .2, 1.), 300), .5); save('drum', room(d, .22), .6)
    save('cheer', room(crowd(4.2, .18, 2.2, 30, 7), .3), .7, '128k'); d = np.zeros(int(1.5 * SR)); add(d, 0, bells(1960, 1.4), 1.); save('ding', room(d, .3), .5)
    s = np.zeros(int(1.9 * SR))
    for i in range(16): add(s, i * .055, bells(hz((84, 88, 91, 93, 96, 100)[(i * 5) % 6] + 12 * (i // 11)), .7), .4 * (1 - i / 22))
    save('sparkle', room(s, .35), .45); sad = np.zeros(int(2.8 * SR))
    for i, (m, d) in enumerate(((62, .4), (61, .4), (60, .4), (59, 1.3))): t = T(d); ph = 2 * np.pi * np.cumsum(hz(m) * (1 + (.02 * np.sin(2 * np.pi * 5.6 * t) - .04 * t / d if i == 3 else 0) * np.ones(len(t)))) / SR; add(sad, i * .45, fade(sum(np.sin(ph * k) / k ** 1.15 for k in range(1, 11)) * (.7 + .3 * np.sin(2 * np.pi * 3.2 * t)), .03, .12), .5)
    save('wah', room(flt(sad, 2100), .25), .6)

    def swing(name, bpm, CH, peak, kit, lead, bass=.36):
        q = 60 / bpm; X = Mix(len(CH) * 4 * q)
        for i, (r, n) in enumerate(CH):
            o = i * 4 * q; nx = CH[(i + 1) % len(CH)][0]
            for at, m in enumerate((r, r + 4 if (n[0] - r) % 12 in (4, 0) else r + 3, r + 7, nx + (1 if nx <= r else -1))): X.lay(o + at * q, upright(hz(m), q + .1), bass)
            for at in ((.66, 2.66), (1.66, 3))[i % 2]: X.lay(o + at * q, sum(organ(hz(x), .2) for x in n), .030, -.35)
            for at in (0, 1, 1.66, 2, 3, 3.66): X.lay(o + at * q, ride(), .06 * kit, .25)
            for at in (1, 3): X.lay(o + at * q, snap(), .17 * kit, -.15)
            X.lay(o, kick(), .16 * kit); X.lay(o + 2.66 * q, kick(), .08 * kit)
            for at, k in lead[i % len(lead)]: X.lay(o + at * q, vibes(hz(n[k % 4] + 12 * (k // 4))), .08, .3)
        X.out(name, .2, peak)
    J = [(36, (64, 67, 69, 74)), (33, (61, 64, 67, 71)), (38, (60, 65, 69, 72)), (31, (59, 65, 69, 71)), (36, (64, 67, 69, 74)), (41, (63, 67, 69, 72)), (38, (60, 65, 69, 72)), (31, (59, 62, 65, 69))]
    swing('bed', 133.333, J, .6, 1., [[(0, 3), (.66, 2), (2, 1), (2.66, 2)], [(1, 4)], [(0, 3), (1.66, 2), (2, 3)], [(1, 5), (2, 4)]]); swing('soft', 72, [(41, (57, 60, 64, 67)), (38, (60, 65, 69, 72)), (43, (58, 62, 65, 69)), (36, (58, 64, 67, 69))] * 2, .5, .45, [[(0, 3), (2, 2)], [(1, 4)], [(0, 2), (2.66, 3)], [(1, 5)]])
    X = Mix(16 * .5)                                                                   # thinking time. One beat is half a second, so it sits on the clock
    R_ = [(48, (60, 63, 67)), (48, (60, 63, 68)), (46, (58, 62, 65)), (43, (59, 62, 65))]
    for b, (r, n) in enumerate(R_):
        o = b * 2.
        for e in range(8): X.lay(o + e * .25, tone(hz(r + (0, 12, 7, 12)[e % 4]), .2, (1, 2, 3), 9), .30 if e % 4 == 0 else .18, .18 * (-1) ** e)
        for e in range(4): X.lay(o + e * .5, flt(N(.05), [1400, 4200], 'band') * np.exp(-T(.05) * 90), .24 if e % 2 == 0 else .13); e % 2 or X.lay(o + e * .5, kick(), .20)
        for k, m in (((.5, 2), (.75, 1), (1.25, 2)), ((.5, 2), (1., 1), (1.25, 0)), ((.5, 2), (.75, 1), (1.25, 2)), ((.5, 0), (.75, 1), (1.5, 2)))[b]: X.lay(o + k, pluck(hz(n[m] + 12), .6), .16, .25); X.lay(o + k, vibes(hz(n[m] + 12), .8), .05, .35)
        X.lay(o, sum(organ(hz(x), 1.5) for x in n), .012, -.3)
    X.out('think', .16, .55)
if __name__ == '__main__': os.makedirs(OUT, exist_ok=True); globals()[sys.argv[1]](); print(sorted(os.listdir(OUT)))
