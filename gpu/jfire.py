"""The burning fuel of a crash-landing with full tanks: gas simulation (blender/firesim.py) fed by the simulated plane.   python3 gpu/jfire.py STAGE F0 RATE FRAMES [CELL]      -> out/jj/fire/STAGE/NNNN.npz, one per film frame
Everything in 'normal jumbo' units: lengths / k, times / sqrt k. Tank volume goes with k^3, fireball width with the cube root of the fuel (k), landing speed and buoyancy with sqrt k, so one set of numbers holds at every size.
Fuel leaves each wing where its tanks are, moving with the wing: when the wing meets broken buildings (counted from jland.py) and when its skin tears (bigjet.py). It burns as spray, not all at once."""
import sys, os, time, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']; import numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '4'); import firesim as FS; from jstages import STAGE, ROOT
BOX = dict(k1=([-110, 330, 0], [110, 650, 175]), k10=([-120, -5, 0], [120, 290, 185]), k30=([-120, -20, 0], [120, 210, 190]), k100=([-125, -15, 0], [125, 260, 215]))
V0 = float(os.environ.get('VOL', 6.0e4)); PAR = dict(tau=.62, E=float(os.environ.get('EX', 6.)), Tb=2150., cool=float(os.environ.get('COOL', .022)), sy=1.7, eps=.14, size=24., amp=42.)
class Wings:
    def __init__(s, st):
        s.k = STAGE[st]['k']; s.d, s.L = f'{ROOT}/{st}/s', f'{ROOT}/{st}/L'; m = np.load(s.d + '/mesh.npz'); R, F = m['rest'], m['F']; s.FT = float(m['FT']); s.nf = sum(q[0].isdigit() for q in os.listdir(s.d)); s.F = F; s.c = {}
        s.W = [np.flatnonzero((g * R[:, 0] > 3.8) & (g * R[:, 0] < 27) & (m['part'] == 0) & (R[:, 1] > -20) & (R[:, 1] < 9)) for g in (-1, 1)]; s.fw = [np.isin(F, w).all(1) for w in s.W]; s.nb = min(s.nf, sum(q[0].isdigit() for q in os.listdir(s.L)))
    def at(s, i):
        i = min(max(i, 0), s.nf - 1)
        if i not in s.c: z = np.load(f'{s.d}/{i:04d}.npz'); al = np.unpackbits(z['al'])[:len(s.F)] == 1; s.c[i] = ([z['full'][w] / s.k for w in s.W], [1 - al[f].mean() for f in s.fw])
        if len(s.c) > 6: s.c.pop(min(s.c))
        return s.c[i]
    def pos(s, f): i = int(f); u = f - i; a, b = s.at(i), s.at(i + 1); return [p * (1 - u) + q * u for p, q in zip(a[0], b[0])], [p * (1 - u) + q * u for p, q in zip(a[1], b[1])]
    def hits(s, f):      # broken pieces of buildings within reach of each wing, as a share of the wing's span that is ploughing through something
        c = np.load(f'{s.L}/{min(int(f), s.nb - 1):04d}.npz'); x = c['x'][c['off'] >= 0] / s.k; o = []
        for w in s.pos(f)[0]:
            b = np.linspace(w[:, 0].min(), w[:, 0].max(), 13); n = 0
            for a, e in zip(b[:-1], b[1:]):
                q = w[(w[:, 0] >= a) & (w[:, 0] < e)]
                if len(q): n += ((x[:, 0] >= a) & (x[:, 0] < e) & (x[:, 1] > q[:, 1].min() - 2) & (x[:, 1] < q[:, 1].max() + 5) & (x[:, 2] < q[:, 2].max() + 3)).any()
            o.append(n / 12)
        return o
if __name__ == '__main__':
    st, f0, rate, N = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); h = float(sys.argv[5]) if len(sys.argv) > 5 else 1.4; out = f'{ROOT}/fire/' + os.environ.get('NAME', st); os.makedirs(out, exist_ok=True); [os.remove(out + '/' + q) for q in os.listdir(out)]
    W = Wings(st); s = FS.Sim(*BOX[st], h, .30); s.N = np.clip(1 + .7 * s.noise(15, 3), .12, 3).astype('f4'); s.dr = .5; X, Y, Z = s.X; r = np.random.default_rng(5); dt0 = rate * W.FT / math.sqrt(W.k); sub = max(1, math.ceil(dt0 / .034)); dt = dt0 / sub; left = [1., 1.]; to = W.pos(f0)[1]; pick = [r.choice(len(w), 26, replace=False) for w in W.W]; grow = [r.uniform(.5, 1.6, 26) for _ in W.W]
    print(st, 'cells %.1f M' % (np.prod(s.n) / 1e6), 'step %.4f x %d' % (dt, sub), flush=True); T0 = time.time()
    for i in range(N):
        s.save(f'{out}/{i:04d}.npz') if (s.so > .004).any() else np.savez(f'{out}/{i:04d}.npz', T=np.full((4, 4, 4), 290, 'f2'), so=np.zeros((4, 4, 4), 'f2'), lo=s.lo, h=h); f = f0 + i * rate; hit = W.hits(f); p1, t1 = W.pos(f + rate)
        for j in range(sub):
            g = f + rate * j / sub; P, tn = W.pos(g); Q = W.pos(g + rate / sub)[0]
            for a in (0, 1):
                V = (Q[a] - P[a]) / dt; v = np.linalg.norm(V.mean(0)); hole = .62 * hit[a] * min(1., v / 45.) + 2.2 * max(0., t1[a] - to[a]) / dt0 + .30 * tn[a]; out_ = left[a] * (1 - math.exp(-dt * hole)); left[a] -= out_; vol = out_ * V0 / 2
                if vol < 1.: continue
                w = grow[a] / grow[a].sum()      # the spray leaves at many points along the tank
                for e in range(26):
                    q = P[a][pick[a][e]]; R = min(9., max(2.0 * h, (3 * vol * w[e] / 4 / math.pi * 3.) ** (1 / 3) * 1.5)); c = q + [r.normal(0, 1.5), r.normal(-3, 2.5), 1.5 + r.exponential(2.0)]; I = tuple(slice(max(0, int((c[b] - 2.2 * R - s.lo[b]) / h)), max(1, int((c[b] + 2.2 * R - s.lo[b]) / h) + 2)) for b in range(3)); x, y, z = X[I[0]], Y[:, I[1]], Z[:, :, I[2]]
                    if min(x.size, y.size, z.size) < 2: continue
                    G = np.exp(-((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) / (.55 * R * R)).astype('f4'); add = G * (vol * w[e] / max(1e-3, G.sum() * h ** 3)); s.fu[I] = np.minimum(1.6, s.fu[I] + add); m = np.clip(add * 14, 0, .55); s.T[I] += (1500 - s.T[I]) * m * (s.T[I] < 1500); s.so[I] += add * .22; k3 = V[pick[a][e]] * .55 + [math.copysign(6., q[0]) * r.random(), 0, 7. * r.random()]
                    for F_, b in ((s.u, 0), (s.v, 1), (s.w, 2)): F_[I] += m * (np.float32(k3[b]) - F_[I])
            q = s.step(dt, **PAR)
        to = t1
        if i % 10 == 0 or i == N - 1: hot = s.T > 1000; b = s.so > .03; Yb = np.flatnonzero(b.any((0, 2))); print(i, "t' %.2f" % (i * dt0), 'tanks left %.2f %.2f' % tuple(left), 'hit %.2f %.2f' % tuple(hit), 'hot %.0f m3' % (hot.sum() * h ** 3), 'smoke y %s top %.0f wide %.0f' % ((s.lo[1] + Yb[[0, -1]] * h).round() if len(Yb) else '-', s.lo[2] + np.flatnonzero(b.any((0, 1))).max() * h if len(Yb) else 0, b.any((1, 2)).sum() * h), 'vmax %.0f' % np.sqrt(s.u ** 2 + s.v ** 2 + s.w ** 2).max(), '%.0f s' % (time.time() - T0), flush=True)
