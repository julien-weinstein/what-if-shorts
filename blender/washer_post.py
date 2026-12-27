# Dust, captions, sound and the final pieces of #192.   python3 blender/washer_post.py still f0,f1 OUT.jpg | part K N | sound      (FD = folder with the Blender frames)
import sys, os, math, subprocess; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'cine']
import numpy as np, cv2, bpost, washer_film as FM; from washer_film import sm, FPS, N
W, H = 1080, 1920; FD = os.environ.get('FD', 'out/wm/f'); WHT, YEL = '#ffffff', '#ffd23c'
def bell(s, a, b, r=.10): return sm((s - a) / r) * sm((b - s) / r)
#        (from, to, text, y, size, colour)
CAP = dict(hook=[(-1, 9, 'WHAT IF YOUR', 230, 100, WHT), (-1, 9, 'WASHING MACHINE', 350, 122, YEL), (-1, 9, 'NEVER STOPPED', 1430, 104, WHT), (-1, 9, 'SPEEDING UP?', 1562, 140, YEL)],
    walk=[(0, 9, '1,400 RPM', 290, 130, YEL), (.1, 9, 'With a brick in it.', 1530, 92, WHT)],
    fridge=[(0, 9, '2,000 RPM', 290, 130, YEL), (.1, 9, 'So we put the fridge on it.', 1530, 78, WHT)],
    bolt=[(0, 9, '2,100 RPM', 290, 130, YEL), (.1, 9, 'So we bolted it down.', 1530, 86, WHT)],
    wall=[(0, 9, '3,500 RPM', 290, 130, YEL), (1.7, 9, 'It went outside.', 1530, 96, WHT)],
    street=[(0, 9, '6,000 RPM', 290, 130, YEL), (.8, 9, 'It took the bins out.', 1530, 88, WHT)],
    rip=[(0, 9, '10,000 RPM', 290, 130, YEL)],
    sky=[(.25, 9, '80 metres up', 290, 104, YEL), (.9, 9, 'Spin cycle complete.', 1530, 88, WHT)],
    sock=[(1.35, 9, 'It found the missing sock.', 1560, 80, WHT)])
def items(n, s): return [(t, W / 2, y, z, c, bell(s, a, b) if a >= 0 and b < 9 else (sm((s - a) / .10) if a > 0 else 1.), 1 + .10 * math.exp(-max(0, s - a) * 12) * (a > 0)) for a, b, t, y, z, c in CAP[n]]
_w = {}
def dust(L, f):      # plaster dust: puffs shed by pieces of the wall while they move fast
    n, _, k, s, d, t, sp, _, at = FM.FR[f]
    if k != 'wall': return L
    if not _w: Z = np.load('out/wm/wall.npz'); _w.update(X=Z['SX'][:120], V=Z['SV'][:120])
    X, V = _w['X'], _w['V']; P, S_, A_ = [], [], []; pick = np.random.default_rng(4).permutation(X.shape[1])[:700]; dr = np.random.default_rng(5).normal(0, 1, (700, 3))
    for j in range(2, int(min(t, .95) * 120), 5):
        v = V[j][pick]; m = np.linalg.norm(v, axis=1) > 1.6; a = t - j / 120; P.append((X[j][pick] + v * .16 * (1 - math.exp(-a / .16)) + dr * .16 * math.sqrt(a) + [0, 0, .12 * a])[m]); S_.append(np.full(m.sum(), .10 + .42 * math.sqrt(a))); A_.append(np.full(m.sum(), math.exp(-a / .75)))
    if not P: return L
    P, S_, A_ = np.concatenate(P), np.concatenate(S_), np.concatenate(A_); c = FM.cam(f); e, g = np.array(c['eye']), np.array(c['tgt']); g = g - e; g /= np.linalg.norm(g); r = np.cross(g, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, g); D = FM.W(P, at) - e; z = D @ g; F = H / 2 / math.tan(math.radians(c['fov'] / 2)); F = FOC(c, F); ok = (z > .6) & (P[:, 2] > .02); D, z, S_, A_ = D[ok], z[ok], S_[ok], A_[ok]; q = 4; w, h = W // q, H // q; x, y, rad = (W / 2 + F * (D @ r) / z) / q, (H / 2 - F * (D @ u) / z) / q, F * S_ / z / q; T = np.zeros((h, w), 'f4')
    for lo, hi in ((0, 6), (6, 12), (12, 20), (20, 34), (34, 60), (60, 120)):
        m = (rad >= lo) & (rad < hi) & (x >= 0) & (x < w) & (y >= 0) & (y < h)
        if m.any(): B = np.bincount(y[m].astype(int) * w + x[m].astype(int), A_[m], w * h).reshape(h, w).astype('f4'); sg = float(np.median(rad[m])); T += cv2.GaussianBlur(B, (0, 0), sg * .7) * sg ** 2 * .16
    T = cv2.resize(1 - np.exp(-T), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * .62; return L * (1 - T) + np.float32([.60, .54, .45]) * T
def FOC(c, F): return F
YY, XX = np.mgrid[0:H, 0:W].astype('f4')
def frame(f):
    n, _, k, s, d, *_ = FM.FR[f]; im = cv2.imread(f'{FD}/{f:04d}.jpg')[..., ::-1]; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = np.clip(cv2.addWeighted(im, 1.4, cv2.GaussianBlur(im, (0, 0), 1.4), -.4, 0), 0, 255); L = dust((im / 255.).astype('f4') ** 2.2, f)
    im = np.clip(L, 0, 1) ** (1 / 2.2) * 255; vg = 1 - .18 * np.clip(np.hypot((XX / W - .5), (YY / H - .5)) * 1.5 - .4, 0, 1) ** 1.5; return bpost.text((im * vg[..., None]).astype('u1').copy(), items(n, s))
def knocks(k, T, lim):      # loudest contacts of a simulated run: sudden changes of velocity -> (time, strength)
    Z = np.load(f'out/wm/{k}.npz'); dt = float(Z['dt']); V = np.diff(Z['P'], axis=0) / dt; j = np.linalg.norm(V[6:] - V[:-6], axis=1); out = []
    for i in np.argsort(-j):
        t = (i + 6) * dt
        if j[i] < lim: break
        if t < T and all(abs(t - q) > .11 for q, _ in out): out.append((t, float(j[i])))
    return out
def sound():
    import score; SR = score.SR; A = FM.A0; g = np.random.default_rng(9); old = score.sfx; sh = {q[0]: q for q in FM.SHOTS}
    def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / d)
    def st(f): return np.stack([f(), f()], 1)
    def rpm(n): return dict(walk=lambda s: min(1400, 1400 * max(0, s + .8 - .4) / 2.8), fridge=lambda s: min(2000, 2000 * max(0, s + .55 - .3) / 2.3), bolt=lambda s: 600 + 2400 * min(1, max(0, (s + .4 - .2) / 2.4)), street=lambda s: 6000 + 1000 * (s + .15))[n]
    def sfx(n, s=None):
        if n[:5] == 'spin_':      # the machine itself: motor and belt note climbing with the real drum speed, and the brick thumping once per turn
            k = n[5:]; m = int(SR * s); t = np.arange(m) / SR; r = np.interp(t, np.linspace(0, s, 400), [rpm(k)(x) for x in np.linspace(0, s, 400)]) / 60; ph = 2 * np.pi * np.cumsum(r) / SR; lo = 10 if k != 'street' else 3.; x = np.stack([sum(np.sin(h * ph * lo + p) / h for h, p in ((1, 0), (2, 1.), (3, .4 + e), (5, 2.))) for e in (0, .7)], 1) * .16
            x += st(lambda: score.bp(g.standard_normal(m), 90, 700)) * (.25 + .75 * np.maximum(0, np.cos(ph)) ** 6)[:, None] * 1.0; x += np.sin(ph)[:, None] * .35 * (r > 18)[:, None]; x *= (np.minimum(1, t / .05) * np.minimum(1, (s - t) / .05) * np.clip(r / 20, .15, 1))[:, None]; return x / np.abs(x).max() * .7
        if n == 'clank': m = int(SR * .7); t = np.arange(m) / SR; f0 = g.uniform(150, 230); x = sum(np.sin(2 * np.pi * f0 * q * t) * np.exp(-t * (9 + 5 * i)) / (1 + .5 * i) for i, q in enumerate((1, 2.31, 3.87, 5.4, 7.9)))[:, None] * .4 + st(lambda: score.bp(g.standard_normal(m), 100, 3500)) * env(m, .001, .045)[:, None]; return score.verb(x / np.abs(x).max() * .8, .16)      # sheet-metal box hitting something hard
        if n == 'thud': m = int(SR * .4); x = st(lambda: score.bp(g.standard_normal(m), 40, 420)) * env(m, .002, .06)[:, None]; return x / np.abs(x).max() * .8
        if n == 'tear':      # steel ripping: many short bright creaks
            m = int(SR * s); x = st(lambda: score.bp(g.standard_normal(m), 500, 5200)) * (env(m, .004, s * .3) * (.4 + .6 * np.abs(score.bp(g.standard_normal(m), 8, 40)) * 6).clip(0, 2))[:, None]; return score.verb(x / np.abs(x).max() * .8, .2)
        if n == 'whir': m = int(SR * s); t = np.arange(m) / SR; x = st(lambda: score.bp(g.standard_normal(m), 250, 2600)) * (.55 + .45 * np.sin(2 * np.pi * 17 * t))[:, None] * np.minimum(1, (s - t) / .5)[:, None]; return x / np.abs(x).max() * .6
        if n == 'flop': m = int(SR * .25); x = st(lambda: score.bp(g.standard_normal(m), 80, 900)) * env(m, .004, .035)[:, None]; return x / np.abs(x).max() * .7
        return old(n, s)
    score.sfx = sfx; q = A; brk = (.0833 - .06) / .5; cues = [(0, 'hit', .9), (brk, 'boom', .8), (brk, 'debris', .9, 1.8), (.02, 'clank', .7)]
    for k in ('walk', 'fridge', 'bolt', 'street'):
        t0, d = sh[k][4], sh[k][3]; cues.append((q[k], 'spin_' + k, dict(walk=.55, fridge=.6, bolt=.65, street=.45)[k], d))
        ks = [(t, j) for t, j in knocks(k, t0 + d - .1, dict(walk=1.0, fridge=1.2, bolt=1.6, street=4.)[k]) if t > t0][:16]; cues += [(q[k] + t - t0, 'clank' if k == 'street' or j > 2.5 else 'thud', min(.8, .22 + .06 * j)) for t, j in ks]
    cues += [(q['fridge'] + 3.35, 'hit', .55), (q['fridge'] + 3.35, 'debris', .35, .5), (q['bolt'] + 1.31, 'hit', .9), (q['bolt'] + 1.31, 'clank', .8), (q['wall'] + (.0833 - .02) / .5, 'hit', 1.), (q['wall'] + .13, 'boom', .8), (q['wall'] + .13, 'debris', 1., 3.), (q['wall'] + .1, 'rumble', .5, 2.5), (q['wall'] + 3.95, 'riser', .5, 1.6), (q['rip'] + .5, 'hit', 1.), (q['rip'] + .5, 'boom', .9), (q['rip'] + .5, 'tear', .9, 1.9), (q['rip'] + .7, 'debris', .4, 1.6), (q['rip'] + .5, 'riser', .55, 1.5), (q['sky'], 'whir', .7, 2.4), (q['sky'], 'wind', .6, 2.4), (q['sock'], 'wind', .12, 3.1), (q['sock'] + 1.43, 'flop', .5)]
    os.makedirs('out/wm', exist_ok=True); score.build(cues, N / FPS, 'out/wm/mix.wav', dict(root=43, bpm=126, gain=.75, silence=[(q['sky'] + .4, N / FPS)]), [0])
if __name__ == '__main__':
    if sys.argv[1] == 'still': CW = int(os.environ.get('CW', 270)); R = [cv2.resize(frame(int(f)), (CW, CW * 16 // 9), interpolation=cv2.INTER_AREA) for f in sys.argv[2].split(',')]; c = int(os.environ.get('COL', 7)); R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])[..., ::-1])
    if sys.argv[1] == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = N * k // n, N * (k + 1) // n; out = f'out/wm/p{k:02d}.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE); [p.stdin.write(frame(f).tobytes()) for f in range(a, b)]; p.stdin.close(); assert p.wait() == 0
    if sys.argv[1] == 'sound': sound()
