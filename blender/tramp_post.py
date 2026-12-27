# Captions, sound and the final pieces of #193.   python3 blender/tramp_post.py still f0,f1 OUT.jpg | part K N | sound      (FD = folder with the Blender frames)
import sys, os, math, subprocess; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'cine']
import numpy as np, cv2, bpost, tramp_film as FM; from tramp_film import sm, FPS, N
W, H = 1080, 1920; FD = os.environ.get('FD', 'out/tr/f'); WHT, YEL = '#ffffff', '#ffd23c'
def bell(s, a, b, r=.10): return sm((s - a) / r) * sm((b - s) / r)
CAP = dict(hook=[(-1, 9, 'WHAT IF YOU DROPPED', 230, 84, WHT), (-1, 9, 'A JUMBO JET', 356, 158, YEL), (-1, 9, 'ON A TRAMPOLINE?', 1500, 112, WHT)],
    ball=[(0, 9, '7 KG', 290, 140, YEL), (.1, 9, 'First, a bowling ball.', 1530, 84, WHT)],
    piano=[(0, 9, '230 KG', 290, 140, YEL), (.1, .62, 'A piano.', 1530, 96, WHT), (1.3, 9, 'B flat.', 1530, 120, WHT)],
    car=[(0, 9, '1.4 TONNES', 290, 130, YEL), (.1, 9, 'So we built a stronger one.', 1530, 78, WHT)],
    elephant=[(0, 9, '6 TONNES', 290, 140, YEL), (.1, .75, 'An elephant.', 1530, 92, WHT), (1.9, 9, 'The elephant is fine.', 1530, 84, WHT)],
    wide=[(0, 9, '276 TONNES', 250, 130, YEL), (.1, 9, 'So we built a MUCH stronger one.', 1590, 64, WHT)],
    under=[(2.15, 9, 'It holds.', 1560, 120, WHT)],
    up=[(.3, 9, '100 METRES UP', 290, 116, YEL), (1.5, 9, 'Cleared for take-off.', 1530, 88, WHT)])
def items(n, s): return [(t, W / 2, y, z, c, bell(s, a, b) if a >= 0 and b < 9 else (sm((s - a) / .10) if a > 0 else 1.), 1 + .10 * math.exp(-max(0, s - a) * 12) * (a > 0)) for a, b, t, y, z, c in CAP[n]]
YY, XX = np.mgrid[0:H, 0:W].astype('f4')
def frame(f):
    n, _, k, s, d, *_ = FM.FR[f]; im = cv2.imread(f'{FD}/{f:04d}.jpg')[..., ::-1]; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = np.clip(cv2.addWeighted(im, 1.4, cv2.GaussianBlur(im, (0, 0), 1.4), -.4, 0), 0, 255)
    vg = 1 - .18 * np.clip(np.hypot((XX / W - .5), (YY / H - .5)) * 1.5 - .4, 0, 1) ** 1.5; return bpost.text((im * vg[..., None]).astype('u1').copy(), items(n, s))
def turns(k):      # from the simulation: first touch, lowest point and leaving time of each bounce
    Z = FM.Zk(k); z = Z['bp'][:, 0, 2].astype(float); dt = float(Z['dt']); v = np.gradient(z, dt); a = np.gradient(v, dt); lo = [i for i in range(2, len(z) - 2) if z[i] < z[i - 1] and z[i] <= z[i + 1]]; out = []
    for i in lo:
        j = i
        while j > 1 and a[j] > -4: j -= 1
        e = i
        while e < len(z) - 2 and a[e] > -4: e += 1
        out.append((j * dt, i * dt, e * dt, float(-v[j])))
    if not out: j = np.flatnonzero((a > -4) & (np.arange(len(a)) * dt > .4))[0]; out = [(j * dt, j * dt + .3, j * dt + .6, float(-v[j]))]
    return [o for o in out if o[3] > .6]
def sound():
    import score; SR = score.SR; A = FM.A0; g = np.random.default_rng(9); old = score.sfx; sh = {q[0]: q for q in FM.SHOTS}
    def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / d)
    def st(f): return np.stack([f(), f()], 1)
    def boing(f0, d, amt=1.):      # taut mat and springs: a low thump, then steel springs ringing with a falling wobble
        m = int(SR * d); t = np.arange(m) / SR; x = np.sin(2 * np.pi * np.cumsum(f0 * (1 + .55 * np.exp(-t * 9))) / SR) * np.exp(-t * 3.2 / d) * np.minimum(1, t / .004); r = sum(np.sin(2 * np.pi * f * t * (1 + .004 * np.sin(2 * np.pi * 6 * t)) + g.uniform(0, 6)) * np.exp(-t * g.uniform(3, 8) / d) for f in f0 * g.uniform(5, 30, 14)) / 14; return score.verb(((x * .8 + r * .55 * amt)[:, None] + st(lambda: score.bp(g.standard_normal(m), 60, 900)) * env(m, .003, .04)[:, None] * .5), .18)
    def sfx(n, s=None):
        if n[:5] == 'boing': x = boing(float(n[5:]), s); return x / np.abs(x).max() * .85
        if n == 'chord':      # every piano string at once, struck hard, with the wood
            m = int(SR * 3.0); t = np.arange(m) / SR; x = np.zeros((m, 2))
            for k in g.choice(np.arange(8, 70), 26, replace=False):
                f = 27.5 * 2 ** (k / 12) * (1 + g.normal(0, .004)); a = g.uniform(.4, 1) / (1 + k / 30); d = g.uniform(0, .05); y = sum(np.sin(2 * np.pi * f * h * math.sqrt(1 + 4e-4 * h * h) * t + g.uniform(0, 6)) * np.exp(-t * (1.0 + .5 * h + k * .02)) / h for h in range(1, 7)); y *= a * (t > d); p = g.uniform(.3, .7); x += y[:, None] * [p, 1 - p]
            x += st(lambda: score.bp(g.standard_normal(m), 120, 2600)) * env(m, .002, .06)[:, None] * 6; return score.verb(x / np.abs(x).max() * .85, .3)
        if n == 'rip': m = int(SR * s); x = st(lambda: score.bp(g.standard_normal(m), 700, 6500)) * (env(m, .01, s * .4) * np.clip(.3 + np.abs(score.bp(g.standard_normal(m), 20, 90)) * 5, 0, 2))[:, None]; return x / np.abs(x).max() * .75
        if n == 'strain':      # huge cables stretching
            m = int(SR * s); t = np.arange(m) / SR; u = t / s; f = 34 + 26 * u; x = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR + 2.2 * np.sin(2 * np.pi * (3 + h) * t)) / h for h in (1, 2, 3, 5))[:, None] * .5 + st(lambda: score.bp(g.standard_normal(m), 90, 600)) * .8; x *= (u ** 1.4 * np.minimum(1, (s - t) / .15))[:, None]; return x / np.abs(x).max() * .75
        if n == 'fall': m = int(SR * s); t = np.arange(m) / SR; x = st(lambda: score.bp(g.standard_normal(m), 200, 1500)) * ((t / s) ** 2.)[:, None]; return x / np.abs(x).max() * .6
        if n == 'trumpet':      # elephant
            m = int(SR * .95); t = np.arange(m) / SR; f = np.interp(t, [0, .12, .5, .95], [330, 560, 640, 420]) * (1 + .02 * np.sin(2 * np.pi * 27 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.tanh(2.2 * sum(np.sin(h * ph) / h ** .7 for h in range(1, 9)) * (.7 + .3 * np.sin(2 * np.pi * 43 * t))) * np.minimum(1, t / .05) * np.minimum(1, (.95 - t) / .25); x = score.bp(x, 300, 4200); return score.verb(np.stack([x, x], 1) / np.abs(x).max() * .5, .3)
        return old(n, s)
    score.sfx = sfx; q = A; cues = [(0, 'hit', .7), (0, 'riser', .6, 1.95), (0, 'fall', .6, 1.95)]
    for k, f0 in (('ball', 95), ('car', 52)):
        t0, d = sh[k][4], sh[k][3]
        for j, (a, b, e, v) in enumerate(turns(k)):
            if t0 < a < t0 + d - .1: cues.append((q[k] + a - t0, f'boing{f0}', min(.95, .35 + v * .09), 1.3 if k == 'ball' else 2.0))
            if k == 'car' and t0 < a < t0 + d - .1: cues.append((q[k] + a - t0, 'hit', .45))
    a, b, *_ = turns('piano')[0]; p = q['piano'] + a - .30; cues += [(q['piano'], 'fall', .5, a - .30), (p, 'boing80', .5, .8), (p + .06, 'rip', .8, .5), (p + .13, 'chord', 1.0), (p + .14, 'hit', .6), (q['car'], 'fall', .4, .7)]
    a, *_ = turns('elephant')[0]; p = q['elephant'] + a - .35; cues += [(q['elephant'], 'fall', .5, a - .35), (p, 'boing44', .7, 1.0), (p + .22, 'rip', .95, .9), (p + .62, 'boom', .8), (p + .62, 'hit', .6), (q['elephant'] + 2.0, 'trumpet', .55)]
    tch = [x for x in turns('jumbo') if x[0] > 5][0]; un = q['under'] + (tch[1] - 6.25) / .5; cues += [(q['wide'], 'hit', .5), (q['wide'], 'fall', .8, 2.6), (q['wide'], 'riser', .5, 2.6), (q['under'], 'boom', 1.), (q['under'], 'rumble', .8, 2.6), (q['under'], 'strain', .95, un - q['under']), (un + .75, 'boing30', .95, 3.0), (un + .75, 'rumble', .7, 2.), (q['up'], 'hit', .7), (q['up'], 'wind', .7, 3.5), (q['up'], 'boing38', .5, 2.2)]
    print('touch', tch, 'lowest at film second', round(un, 2)); score.build(cues, N / FPS, 'out/tr/mix.wav', dict(root=45, bpm=122, gain=.75, silence=[(q['under'], un + .75)]), [0])
if __name__ == '__main__':
    if sys.argv[1] == 'still': CW = int(os.environ.get('CW', 270)); R = [cv2.resize(frame(int(f)), (CW, CW * 16 // 9), interpolation=cv2.INTER_AREA) for f in sys.argv[2].split(',')]; c = int(os.environ.get('COL', 7)); R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])[..., ::-1])
    if sys.argv[1] == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = N * k // n, N * (k + 1) // n; out = f'out/tr/p{k:02d}.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE); [p.stdin.write(frame(f).tobytes()) for f in range(a, b)]; p.stdin.close(); assert p.wait() == 0
    if sys.argv[1] == 'sound': sound()
