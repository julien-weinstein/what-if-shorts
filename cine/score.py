"""Stereo cinematic soundtrack, fully synthesised (no samples). Cues: [time, 'name', gain=1, seconds=None].
Effects: hit, boom, rumble, whoosh, riser, roar, debris, wind, heart, suck. Bed: evolving low drone + pulse that builds, and a sub hit on chosen cuts."""
import numpy as np, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; rng = np.random.default_rng(5)
def T(s): return np.arange(int(SR * s)) / SR
def bp(x, lo, hi): 
    if lo and hi: return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
    return sosfilt(butter(3, hi, 'low', fs=SR, output='sos'), x) if hi else sosfilt(butter(2, lo, 'high', fs=SR, output='sos'), x)
def N(s): return rng.standard_normal(int(SR * s))
def st(f, s): return np.stack([f(N(s)), f(N(s))], 1)
def swp(a, b, s): return np.sin(2 * np.pi * np.cumsum(np.geomspace(a, b, int(SR * s))) / SR)
def nz(x, p=1.): return x / (np.abs(x).max() + 1e-9) * p
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def fade(n, a, b): t = np.arange(n) / SR; return np.clip(np.minimum(t / a, (n / SR - t) / b), 0, 1)
_ir = None
def verb(x, mix=.35):
    global _ir
    if _ir is None: t = T(3.2); _ir = np.stack([bp(N(3.2), 60, 5200) * np.exp(-t * 2.0) * np.minimum(1, t / .012) for _ in (0, 1)], 1); _ir /= np.sqrt((_ir**2).sum(0))
    w = np.stack([fftconvolve(x[:, c], _ir[:, c])[:len(x) + SR * 2] for c in (0, 1)], 1); y = np.zeros_like(w); y[:len(x)] = x; return y * (1 - mix * .5) + w * mix
def sfx(n, s=None):
    if n in ('hit', 'boom'):
        s = s or (3.5 if n == 'hit' else 5.5); k = int(SR * s); sub = swp(88 if n == 'hit' else 62, 27, s) * env(k, .003, .9 if n == 'hit' else 1.7); sub = np.tanh(sub * 2.2)
        body = st(lambda z: bp(z, 45, 420) * env(k, .002, .28 if n == 'hit' else .8), s); crack = st(lambda z: bp(z, 900, 7000) * env(k, .001, .09 if n == 'hit' else .35), s); return verb(nz(sub[:, None] * 1.0 + nz(body) * .8 + nz(crack) * .33), .4)
    s = s or 3; k = int(SR * s); t = T(s)
    if n == 'rumble': m = .6 + .4 * bp(N(s), None, 3) / .02 * .1; return nz(st(lambda z: bp(z, 22, 110), s) * fade(k, .4, .9)[:, None] * np.clip(m, .2, 1.2)[:, None] + st(lambda z: bp(z, 110, 380), s) * .25 * fade(k, .4, .9)[:, None], .8)
    if n == 'roar': return nz(st(lambda z: bp(z, 70, 900), s) * fade(k, s * .4, s * .35)[:, None] + st(lambda z: bp(z, 1200, 5000), s) * .22 * fade(k, s * .5, s * .3)[:, None], .7)
    if n == 'whoosh': e = np.exp(-((t - s * .55) / (s * .2))**2); p = 1 / (1 + np.exp(-(t - s * .55) * 9 / s)); x = bp(N(s), 180, 2600) * e; return verb(nz(np.stack([x * (1 - p * .8), x * (.2 + p * .8)], 1), .6), .25)
    if n == 'riser': e = (t / s)**2.6; x = st(lambda z: bp(z, 300, 5500), s) * e[:, None] + (swp(38, 76, s) * e * .8)[:, None]; x[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR))[:, None]; return nz(x, .7)
    if n == 'suck': e = (t / s)**3; return nz(st(lambda z: bp(z, 120, 1800), s) * e[:, None], .6)
    if n == 'wind': g = .55 + .45 * np.sin(2 * np.pi * .23 * t + 1); return nz(st(lambda z: bp(z, 160, 1100), s) * (g * fade(k, .6, .8))[:, None], .45)
    if n == 'debris':
        x = np.zeros((k, 2))
        for _ in range(int(s * 26)):
            q = rng.uniform(.03, .22); a = int(rng.uniform(0, max(.01, s - q)) * SR); m = int(q * SR); z = bp(rng.standard_normal(m), rng.uniform(60, 250), rng.uniform(500, 1800)) * env(m, .002, q * .25) * rng.uniform(.1, 1)**2; p = rng.random(); x[a:a+m, 0] += z * (1 - p); x[a:a+m, 1] += z * p
        return verb(nz(x * fade(k, .1, .8)[:, None], .7), .35)
    if n == 'heart':
        x = np.zeros(k); b = 0
        while b < s - .3:
            for o, g in ((0, 1), (.21, .7)): a = int((b + o) * SR); m = int(.22 * SR); z = swp(68, 38, .22) * env(m, .004, .06) * g; x[a:a+m] += z[:len(x[a:a+m])]
            b += .82
        return nz(np.stack([x, x], 1), .9)
    raise ValueError(n)
def bed(D, root, cuts, bpm):
    k = int(SR * D); t = T(D)[:k]; x = np.zeros((k, 2)); f0 = 440 * 2 ** ((root - 69) / 12)
    for i, (semi, g) in enumerate(((0, 1), (12, .55), (19, .35), (24, .22), (27, .15), (31, .10))):   # minor, saw-ish strings
        for c in (0, 1):
            for dt in (-.0035, .0021): f = f0 * 2 ** (semi / 12) * (1 + dt * (1 if c else -1)); ph = 2 * np.pi * f * t + i; x[:, c] += g * (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph) + .2 * np.sin(4 * ph)) * (.7 + .3 * np.sin(2 * np.pi * (.05 + .017 * i) * t + i * 2 + c))
    x = np.stack([bp(x[:, c], None, 700) for c in (0, 1)], 1); x = nz(x) * (.35 + .65 * (t / D))[:, None]
    b = 60 / bpm / 2; pul = np.zeros(k); m = int(.3 * SR); one = np.tanh(swp(110, 52, .3) * 1.5) * env(m, .004, .07); j = 0
    while j * b < D - .4: a = int(j * b * SR); pul[a:a+m] += one[:len(pul[a:a+m])] * (.9 if j % 8 == 0 else .55 if j % 2 == 0 else .3) * (.25 + .75 * j * b / D); j += 1
    return x * .30 + (pul * .34)[:, None]
def build(cues, D, out, music, cuts):
    n = int(SR * D); mix = np.zeros((n + SR * 6, 2)); m = bed(D, music.get('root', 33), cuts, music.get('bpm', 100)); g = np.ones(n)
    for a, b in music.get('silence', []): i, j = int(a * SR), int(b * SR); g[i:j] = .04
    g = np.convolve(g, np.ones(2400) / 2400, 'same'); m = m[:n] * g[:, None] * music.get('gain', 1.); big = np.zeros(n)
    for c in cues:
        x = sfx(c[1], c[3] if len(c) > 3 else None) * (c[2] if len(c) > 2 else 1.); a = int(c[0] * SR)
        if c[1] in ('riser', 'suck') : a = max(0, a - len(x))   # these END on the cue
        q = min(len(x), len(mix) - a); mix[a:a+q] += x[:q]
        if c[1] in ('hit', 'boom') and a < n: L = min(n - a, SR); big[a:a+L] = np.maximum(big[a:a+L], np.exp(-np.arange(L) / SR * 3.5))
    x = mix[:n] * .9 + m * (1 - .6 * big)[:, None]; x = np.tanh(x * 1.15); x[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]; raw = out + '.f32'; x.astype(np.float32).tofile(raw)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-af', 'loudnorm=I=-14:TP=-2.5:LRA=11,alimiter=limit=0.74:attack=2:release=60:level=false', '-ar', str(SR), out], check=True); import os; os.unlink(raw)
