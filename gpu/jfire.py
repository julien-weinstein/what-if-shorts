"""The burning fuel of a crash-landing with full tanks: gas simulation (blender/firesim.py) fed by the simulated plane.   python3 gpu/jfire.py STAGE F0 RATE FRAMES [CELL]      -> out/jj/fire/STAGE/NNNN.npz, one per film frame
Everything in 'normal jumbo' units: lengths / k, times / sqrt k. Tank volume goes with k^3, fireball width with the cube root of the fuel (k), landing speed and buoyancy with sqrt k, so one set of numbers holds at every size.
Fuel leaves each wing where its tanks are, moving with the wing: when the wing meets broken buildings (counted from jland.py) and when its skin tears (bigjet.py). It burns as spray, not all at once."""
import sys, os, time, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']; import numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '4'); import firesim as FS; from jstages import STAGE, ROOT
BOX = dict(k1=([-110, 330, 0], [110, 650, 175]), k10=([-120, -5, 0], [120, 290, 185]), k30=([-120, -20, 0], [120, 210, 190]), k100=([-125, -15, 0], [125, 260, 215]), k300=([-130, -10, 0], [130, 230, 215]))
V0 = float(os.environ.get('VOL', 1.6e4)); PAR = dict(tau=float(os.environ.get('TAU', .45)), E=float(os.environ.get('EX', 6.)), Tb=2150., cool=float(os.environ.get('COOL', .06)), sy=float(os.environ.get('SY', 2.6)), eps=float(os.environ.get('EPS', .35)), size=float(os.environ.get('SZ', 14)), amp=float(os.environ.get('AMP', 70)))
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
    VM = float(os.environ.get('VMAX', 110)); PH = 1.1; ph = [-1, -1]; C_ = [[np.broadcast_to(q_, s.T.shape).astype('f4').copy() for q_ in s.X] for _ in (0, 1)]; tmp = np.empty_like(s.T)
    # each wing tank is divided into compartments: every one bursts at its own moment (most of its fuel at once as spray), the rest leaks out behind the plane
    NC = 5; cell = [np.clip(((np.abs(W.pos(f0)[0][a][pick[a], 0]) - 4) / 23 * NC).astype(int), 0, NC - 1) for a in (0, 1)]; fuel = np.array([.30, .26, .20, .14, .10]); wait = r.permutation(2 * NC).reshape(2, NC) / (2 * NC) * float(os.environ.get('SPREAD', 1.5)) + r.uniform(0, .1, (2, NC)); born = np.full((2, NC), 1e9); t_ = 0.; B0 = float(os.environ.get('BURST', .7))
    gz = None
    if 'terrain' in STAGE[st]:      # flames climb over the mountains
        xg, yg = X[:, 0, 0], Y[0, :, 0]; A_, B_ = np.meshgrid(xg * W.k, yg * W.k, indexing='ij'); gz = (STAGE[st]['terrain'](A_, B_) / W.k).astype('f4'); s.solid = np.broadcast_to(Z, s.T.shape) < gz[:, :, None]
    print(st, 'cells %.1f M' % (np.prod(s.n) / 1e6), 'step %.4f x %d' % (dt, sub), flush=True); T0 = time.time()
    for i in range(N):
        m = s.so > .004; fn = f'{out}/{i:04d}.npz'
        if m.any():
            b_ = [np.flatnonzero(m.any(axis=tuple(j_ for j_ in range(3) if j_ != a))) for a in range(3)]; q = tuple(slice(max(0, e[0] - 2) // 2 * 2, e[-1] + 3) for e in b_); D = [np.stack([(C_[m_][a] - s.X[a])[q][::2, ::2, ::2] for a in range(3)]).astype('f2') for m_ in (0, 1)]; g_ = [(t_ / PH + .5 * m_) % 1. for m_ in (0, 1)]
            np.savez(fn, T=s.T[q].astype('f2'), so=s.so[q].astype('f2'), lo=s.lo + [e.start * h for e in q], h=h, d0=D[0], d1=D[1], wt=1 - 2 * abs(g_[0] - .5), cyc=ph)
        else: np.savez(fn, T=np.full((4, 4, 4), 290, 'f2'), so=np.zeros((4, 4, 4), 'f2'), lo=s.lo, h=h)
        f = f0 + i * rate; hit = W.hits(f); p1, t1 = W.pos(f + rate)
        for j in range(sub):
            g = f + rate * j / sub; P, tn = W.pos(g); Q = W.pos(g + rate / sub)[0]
            t_ += dt
            for a in (0, 1):
                V = (Q[a] - P[a]) / dt
                for c_ in range(NC):
                    if born[a, c_] > 1e8 and (hit[a] > .05 or t1[a] > .01): born[a, c_] = t_ + wait[a, c_]
                age = t_ - born[a]; F0 = lambda q: np.where(q > 0, B0 * (1 - np.exp(-np.maximum(q, 0) / .16)) + (1 - B0) * (1 - np.exp(-np.maximum(q, 0) / 3.)), 0); rel = fuel * (F0(age) - F0(age - dt)); left[a] -= rel.sum(); vol = V0 / 2
                if rel.sum() * vol < .5: continue
                w = grow[a] * rel[cell[a]]; w = w / np.maximum(1e-9, np.bincount(cell[a], grow[a], NC)[cell[a]])
                for e in range(26):
                    if vol * w[e] < .05: continue
                    q = P[a][pick[a][e]]; R = min(9., max(2.0 * h, (3 * vol * w[e] / 4 / math.pi * 3.) ** (1 / 3) * 1.5)); c = q + [r.normal(0, 1.5), r.normal(-3, 2.5), 1.5 + r.exponential(2.0)]; c[2] = c[2] if gz is None else max(c[2], 1.5 + gz[min(max(int((c[0] - s.lo[0]) / h), 0), gz.shape[0] - 1), min(max(int((c[1] - s.lo[1]) / h), 0), gz.shape[1] - 1)]); I = tuple(slice(max(0, int((c[b] - 2.2 * R - s.lo[b]) / h)), max(1, int((c[b] + 2.2 * R - s.lo[b]) / h) + 2)) for b in range(3)); x, y, z = X[I[0]], Y[:, I[1]], Z[:, :, I[2]]
                    if min(x.size, y.size, z.size) < 2: continue
                    G = np.exp(-((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) / (.55 * R * R)).astype('f4'); add = G * (vol * w[e] / max(1e-3, G.sum() * h ** 3)); s.fu[I] = np.minimum(1.6, s.fu[I] + add); m = np.clip(add * 14, 0, .55); s.T[I] += (1500 - s.T[I]) * m * (s.T[I] < 1500); s.so[I] += add * .22; k3 = V[pick[a][e]] * float(os.environ.get('CARRY', .3)) + [math.copysign(6., q[0]) * r.random(), 0, 7. * r.random()]
                    for F_, b in ((s.u, 0), (s.v, 1), (s.w, 2)): F_[I] += m * (np.float32(k3[b]) - F_[I])
            q = s.step(dt, **PAR); sp = np.sqrt(s.u ** 2 + s.v ** 2 + s.w ** 2); lim = np.minimum(1, VM / np.maximum(sp, 1e-3)); s.u *= lim; s.v *= lim; s.w *= lim      # single cells would otherwise run away
            for m_ in (0, 1):      # where each bit of gas came from: lets kfire.py hang fine billows on the gas, so they roll with it. Two sets, renewed in turn
                cyc = int(t_ / PH + .5 * m_)
                if cyc != ph[m_]: ph[m_] = cyc; C_[m_] = [np.broadcast_to(q_, s.T.shape).astype('f4').copy() for q_ in s.X]
                for a in range(3): FS.adv(C_[m_][a], s.u, s.v, s.w, dt / h, 0, 0, 0, tmp); C_[m_][a], tmp = tmp, C_[m_][a]
        to = t1
        if i % 10 == 0 or i == N - 1: hot = s.T > 1000; b = s.so > .03; Yb = np.flatnonzero(b.any((0, 2))); print(i, "t' %.2f" % (i * dt0), 'tanks left %.2f %.2f' % tuple(left), 'hit %.2f %.2f' % tuple(hit), 'hot %.0f m3' % (hot.sum() * h ** 3), 'smoke y %s top %.0f wide %.0f' % ((s.lo[1] + Yb[[0, -1]] * h).round() if len(Yb) else '-', s.lo[2] + np.flatnonzero(b.any((0, 1))).max() * h if len(Yb) else 0, b.any((1, 2)).sum() * h), 'vmax %.0f' % np.sqrt(s.u ** 2 + s.v ** 2 + s.w ** 2).max(), '%.0f s' % (time.time() - T0), flush=True)
