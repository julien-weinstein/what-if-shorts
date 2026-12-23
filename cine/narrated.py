"""Narrated 16:9 videos on the cine engine: timeline from long/NAME/timing.json (made by long/tts_long.py), subtitles, and a stereo mix with the music ducked under the voice."""
import json, re, os, subprocess, numpy as np
from scipy.signal import fftconvolve
def timeline(d, pad=.8, ch_pad=1.6, lead=.5, tail=3.0, extra={}):
    T = json.load(open(d + '/timing.json')); t = lead; sc, vo, words, ch_at = [], [], [], []
    for ch in T:
        S = ch['scenes']; ch_at.append((ch['chapter'], t if sc else 0.))
        for i, s in enumerate(S):
            a0 = 0 if i == 0 else (S[i-1]['end'] + s['start']) / 2; a1 = ch['duration'] if i == len(S) - 1 else (s['end'] + S[i+1]['start']) / 2; at = t; st = 0. if not sc else t
            vo.append((ch['file'], a0, a1, at)); words += [(at + ws - a0, at + we - a0, w) for w, ws, we in ch['words'] if a0 <= ws < a1]
            t = at + (a1 - a0) + pad + extra.get(s['scene'], 0) + (ch_pad if i == len(S) - 1 else 0); sc.append([s['scene'], st, t - st])
    sc[-1][2] += tail; f = lambda x: round(x * 30) / 30; e = [f(x[1]) for x in sc] + [f(sc[-1][1] + sc[-1][2])]
    ph, cur = [], []
    for i, w in enumerate(words):   # subtitle breaks; a sentence's last one or two words are never left alone
        cur.append(w); near = any(re.search(r'[.?!,]$', q[2]) for q in words[i+1:i+3])
        if re.search(r'[.?!,]$', w[2]) and len(cur) >= 3 or re.search(r'[.?!]$', w[2]) or len(cur) >= 8 and not near: ph.append((cur[0][0], cur[-1][1], ' '.join(x[2] for x in cur))); cur = []
    if cur: ph.append((cur[0][0], cur[-1][1], ' '.join(x[2] for x in cur)))
    ph = [(a, max(b + .25, min(b + .9, ph[i+1][0] - .02)) if i + 1 < len(ph) else b + 1, x) for i, (a, b, x) in enumerate(ph)]; ph = [(a, min(b, ph[i+1][0]) if i + 1 < len(ph) else b, x) for i, (a, b, x) in enumerate(ph)]
    return dict(scenes=[(x[0], a, b - a) for x, a, b in zip(sc, e, e[1:])], voice=vo, phrases=ph, total=e[-1], chapters=ch_at)
def mix(d, TL, cues, out, roots, quiet=()):
    """roots: {chapter: (midi root, bpm, pulse on/off, gain)}; quiet: [(a, b)] near-silent spans"""
    import score as S; SR = S.SR; n = int(SR * TL['total']); V = np.zeros(n); C = {}
    for f, a0, a1, at in TL['voice']:
        if f not in C: C[f] = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', d + '/' + f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
        x = C[f][int(a0*SR):int(a1*SR)].copy(); k = min(len(x)//2, 600); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); i = int(at*SR); V[i:i+len(x)] += x[:n-i]
    V *= .9 / np.abs(V).max(); box = lambda z, s: np.convolve(z, np.ones(max(1, int(s*100))) / max(1, int(s*100)), 'same'); step = SR // 100; m = n // step; act = (np.abs(V[:m*step]).reshape(m, step).max(1) > .02).astype(float); talk = np.clip(box(box(act, .5), .35) * 2, 0, 1); talk = np.interp(np.arange(n), np.arange(m) * step, talk)
    M = np.zeros((n + 10 * SR, 2)); A = [a for _, a in TL['chapters']] + [TL['total']]; X = 2.5
    for (nm, a), b in zip(TL['chapters'], A[1:]):
        root, bpm, pul, g = roots[nm]; L = b - a + X; y = S.bed(L, root, [], bpm)
        if not pul: y = np.stack([S.bp(y[:, c], None, 480) for c in (0, 1)], 1)
        y *= S.fade(len(y), 2.0, X)[:, None] * g; i = int(a * SR); M[i:i+len(y)] += y
    g = np.ones(m)
    for a, b in quiet: g[int(a*100):int(b*100)] = .05
    M = M[:n] * np.interp(np.arange(n), np.arange(m) * step, box(g, .4))[:, None]; F = np.zeros((n + 12 * SR, 2))
    for c in cues:
        x = S.sfx(c[1], c[3] if len(c) > 3 else None) * (c[2] if len(c) > 2 else 1.); a = int(c[0]*SR)
        if c[1] in ('riser', 'suck'): a = max(0, a - len(x))
        F[a:a+len(x)] += x[:max(0, len(F)-a)]
    y = V[:, None] * 1.0 + M * (.62 - .40 * talk)[:, None] + F[:n] * (.72 - .40 * talk)[:, None]; y = np.tanh(y * 1.05); k = int(1.5 * SR); y[-k:] *= np.linspace(1, 0, k)[:, None]; raw = out + '.f32'; y.astype(np.float32).tofile(raw)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', raw, '-af', 'loudnorm=I=-14:TP=-2.5:LRA=11,alimiter=limit=0.74:attack=2:release=60:level=false', '-ar', str(SR), out], check=True); os.unlink(raw)
