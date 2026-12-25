# Rough clip of the doubling crash, plain drawing, real simulation.  python doublecrash_rough.py K -> out/rough/dblK.mp4 (attempt K); 'join' -> out/rough/doublecrash.mp4
import sys, cv2, subprocess, math; sys.path.insert(0, 'blender'); import numpy as np
W, H, FPS = 1280, 720, 30; SPD = [50, 100, 200, 400, 800, 1600]; WIN = [.30, .24, .16, .08, .042, .023]; POST = [1.5, .9, .9, 1.3, 1.6, 1.8]
if sys.argv[1] == 'join':
    open('out/rough/l.txt', 'w').write(''.join(f"file 'dbl{k}.mp4'\n" for k in range(6))); subprocess.run('ffmpeg -v error -y -f concat -i out/rough/l.txt -c copy -movflags +faststart out/rough/doublecrash.mp4', shell=True, check=True); sys.exit()
from softcar import build, skin, WR
K_ = int(sys.argv[1]); kmh = SPD[K_]; v = kmh / 3.6; mpm = kmh >= 400; c = build(yaw=.01); n = c['n']; Fq = skin(c); G = c['G']
gl = np.array([(G[f, 2] >= 3).all() and G[f, 2].min() < 5 for f in Fq]); col = np.where(gl[:, None], [80, 58, 44], [45, 40, 215]).astype(float); lt = np.array([-.35, -.55, .75]); lt /= np.linalg.norm(lt)
if mpm:
    from scipy.spatial import cKDTree
    Z = np.load(f'out/bl/dbl/m{kmh}.npz'); X, dt, FLY, dtf, K = Z['X'], float(Z['dt']), Z['FLY'], float(Z['dtf']), Z['K']; P0 = c['P'].copy(); P0[:, 0] += X[0][:, 0].max() - P0[:n, 0].max(); _, nn = cKDTree(X[0]).query(P0); off = P0 - X[0][nn]; T1 = (len(X) - 1) * dt; PC_ = np.array([[45, 40, 215], [190, 170, 140], [95, 95, 100], [70, 90, 120], [30, 30, 30]], float); rng = np.random.default_rng(3); pc = PC_[K] * rng.uniform(.65, 1.1, (len(K), 1)); ps = rng.uniform(.02, .06, len(K)); sub = np.arange(len(K))
    from doublecrash_mpm import fly       # pieces: Grady fragment size (sqrt(24) Kc / (rho c rate))^(2/3), steel, rate = speed / 1 m
    size = (math.sqrt(24) * 60e6 / (7800 * 5000 * v)) ** (2 / 3); Q0 = X[0]; seeds = Q0[rng.permutation(len(Q0))]; keep = []
    for q_ in seeds:
        if not keep or np.min(((np.array(keep) - q_) ** 2).sum(1)) > (size * .8) ** 2: keep.append(q_)
    _, cl = cKDTree(np.array(keep)).query(Q0 + rng.normal(0, size * .12, Q0.shape)); nc = len(keep); cnt = np.maximum(1, np.bincount(cl, minlength=nc)); CX = np.stack([np.stack([np.bincount(cl, x[:, a_], nc) / cnt for a_ in range(3)], 1) for x in X]); ce = np.bincount(cl, minlength=nc) > 0; CX = CX[:, ce]; nc = len(CX[0]); md = np.array([np.bincount(K[cl == k]).argmax() for k in np.nonzero(ce)[0]]); V1 = (CX[-1] - CX[-4]) / (3 * dt); FLY = fly(CX[-1].astype(float), V1, .66 / rng.uniform(25, 90, nc) * np.where(md == 2, .3, 1), 2.5, 1 / 2000, 20); dtf = .01; X_ = X; pc = PC_[md] * rng.uniform(.65, 1.1, (nc, 1)); ps = size * rng.uniform(.35, .75, nc)
    ax = rng.normal(size=(nc, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; a1 = np.cross(ax, rng.normal(size=(nc, 3))); a1 /= np.linalg.norm(a1, axis=1)[:, None]; a2 = np.cross(ax, a1); sh_ = rng.uniform(.5, 1.2, (nc, 4)); sp_ = rng.uniform(-1, 1, nc) * np.minimum(40, np.linalg.norm(V1, axis=1) / size * .15); print(kmh, 'pieces', nc, f'{size * 100:.0f} cm')
    e0 = np.linalg.norm(P0[Fq] - np.roll(P0[Fq], 1, 1), axis=2).max(1)
    def state(t):
        if t < T1: s = max(0, t) / dt; k = min(int(s), len(X) - 2); q = X[k] + (X[k + 1] - X[k]) * (s - k); cq = CX[k] + (CX[k + 1] - CX[k]) * (s - k)
        else: s = (t - T1) / dtf; k = min(int(s), len(FLY) - 2); cq = FLY[k] + (FLY[k + 1] - FLY[k]) * min(1, s - k); q = X[-1]
        if t < 0: q = q + [v * t, 0, 0]
        N = q[nn] + off; e = np.linalg.norm(N[Fq] - np.roll(N[Fq], 1, 1), axis=2).max(1); return N, cq, (e < 1.45 * e0) & (t < T1), np.full(4, max(t, -9) * v / WR)
else:
    Z = np.load(f'out/bl/dbl/{kmh}.npz'); X, A, dt = Z['X'], Z['A'], float(Z['dt']); al = np.ones(len(Fq), bool)
    def state(t):
        s = min(max(0, t) / dt, len(X) - 1.001); k = int(s); N = X[k] + (X[k + 1] - X[k]) * (s - k); return (N + [v * t, 0, 0] if t < 0 else N), None, al, A[k] + min(0, t) * v / WR
t0c = .5 / v; pre = .9 if kmh < 400 else .6; post = POST[K_]; rate = WIN[K_] / 2.3; slow = kmh > 50
TL = [(i / FPS - pre, 0) for i in range(int((pre + post) * FPS))] + ([(-WIN[K_] * .12 + i / FPS * rate, 1) for i in range(int(2.6 * FPS))] if slow else [])
FL = H / 2 / math.tan(math.radians(21)); Pp = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 20 -pix_fmt yuv420p out/rough/dbl{K_}.mp4'.split(), stdin=subprocess.PIPE)
def txt(im, s, x, y, k, cl):
    for c_, t in (((25, 25, 25), 14), (cl, 4)): cv2.putText(im, s, (x, y), cv2.FONT_HERSHEY_DUPLEX, k, c_, t, cv2.LINE_AA)
eye = np.array([-6.5, -11.5, 3.2]) if kmh < 400 else np.array([-8.5, -12.5, 3.6]); tg = np.array([-2.4, 0, 1.3]); f = tg - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f)
def pr(p): q = np.atleast_2d(p) - eye; d = np.maximum(q @ f, .3); return np.stack([W / 2 + q @ r / d * FL, H / 2 - q @ u / d * FL], 1), d
bg = np.full((H, W, 3), (238, 208, 168), 'u1'); hz = int(H / 2 + f[2] / math.hypot(f[0], f[1]) * FL); bg[max(0, hz):] = (110, 165, 130)
def poly(im, p, c_): cv2.fillPoly(im, [np.clip(pr(p)[0], -9000, 9000).astype('i4')], c_, cv2.LINE_AA)
for b in range(-60, 0, 2): poly(bg, [(b, -3, 0), (b + 2, -3, 0), (b + 2, 3, 0), (b, 3, 0)], (100, 100, 104) if b % 4 else (94, 94, 98))
poly(bg, [(-.0, -6, 0), (0, 6, 0), (0, 6, 5), (0, -6, 5)], (172, 178, 184)); poly(bg, [(0, -6, 0), (3, -6, 0), (3, -6, 5), (0, -6, 5)], (135, 140, 146)); poly(bg, [(0, -6, 5), (3, -6, 5), (3, 6, 5), (0, 6, 5)], (205, 210, 214))
for y in (-3, 0, 3): q = pr([(0, y, 0), (0, y, 5)])[0].astype('i4'); cv2.line(bg, tuple(int(z) for z in q[0]), tuple(int(z) for z in q[1]), (150, 156, 162), 2, cv2.LINE_AA)
for t, sl in TL:
    N, q, ok, an = state(t); im = bg.copy(); nd = N[:n] if q is None else q; ov = im.copy(); s2 = pr(np.stack([nd[:, 0], nd[:, 1], nd[:, 2] * 0 + .01], 1))[0]
    if q is None or t < .02 / 1: cv2.fillPoly(ov, [cv2.convexHull(np.clip(pr(np.stack([N[:n, 0], N[:n, 1], N[:n, 0] * 0 + .01], 1))[0], -9000, 9000).astype('f4')).astype('i4')], (40, 40, 40)) if ok.mean() > .7 else None; im = cv2.addWeighted(ov, .4, im, .6, 0)
    V = N[Fq]; nr = np.cross(V[:, 2] - V[:, 0], V[:, 3] - V[:, 1]); nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-9; br = np.clip(.62 + .42 * (nr @ lt), .3, 1.1); P2, d = pr(N); items = [(d[Fq[b]].mean(), 0, b) for b in range(len(Fq)) if ok[b]]
    if q is None or ok.mean() > .9: items += [(d[n + w] - .25, 1, w) for w in range(4)]
    if q is not None and t > 0:
        Q2, dq = pr(q); vis = np.nonzero((Q2[:, 0] > -20) & (Q2[:, 0] < W + 20) & (Q2[:, 1] > -20) & (Q2[:, 1] < H + 20) & (np.linalg.norm(q - CX[0] - [v * min(t, T1), 0, 0], axis=1) > .3))[0]; items += [(dq[b], 2, b) for b in vis]
    lf = np.array([0, 1., 0]) if q is not None else N[:n][G[:, 1] > 4].mean(0) - N[:n][G[:, 1] < 2].mean(0); lf = lf / np.linalg.norm(lf)
    for _, ty, b in sorted(items, key=lambda e: -e[0]):
        if ty == 0: cv2.fillPoly(im, [np.clip(P2[Fq[b]], -9000, 9000).astype('i4')], tuple(float(z) for z in np.minimum(255, col[b] * br[b])), cv2.LINE_AA)
        elif ty == 2: th = sp_[b] * max(0, t) + b; e1 = a1[b] * math.cos(th) + ax[b] * math.sin(th); w_ = np.array([e1 * sh_[b, 0], a2[b] * sh_[b, 1], -e1 * sh_[b, 2], -a2[b] * sh_[b, 3]]) * ps[b] * .6; nn_ = np.cross(e1, a2[b]); cv2.fillPoly(im, [np.clip(pr(q[b] + w_)[0], -9000, 9000).astype('i4')], tuple(float(z) for z in np.minimum(255, pc[b] * (.6 + .5 * abs(nn_ @ lt)))), cv2.LINE_AA)
        else:
            e1 = np.cross(lf, [0, 0, 1.]); e1 /= np.linalg.norm(e1) + 1e-9; e2 = np.cross(lf, e1); th = np.linspace(0, 2 * np.pi, 22); o = lf * (.08 if b % 2 == 0 else -.08)
            for R, c_, oo in ((WR, (28, 28, 28), -o), (WR, (28, 28, 28), o), (.2, (195, 195, 195), o)): cv2.fillPoly(im, [np.clip(pr(N[n + b] + oo + R * (np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2))[0], -9000, 9000).astype('i4')], c_, cv2.LINE_AA)
    txt(im, f'{kmh:,} km/h', 50, 110, 2.6, (60, 210, 255)); txt(im, f'crash {K_ + 1} of 25', 54, 165, 1., (255, 255, 255)); txt(im, f'SLOW MOTION  {1 / rate:.0f}x slower' if sl else 'real speed', 54, H - 45, 1., (255, 255, 255)); Pp.stdin.write(im.tobytes())
Pp.stdin.close(); Pp.wait(); print(K_, len(TL) / FPS, 's')
