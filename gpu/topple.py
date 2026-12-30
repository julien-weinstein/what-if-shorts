"""Short #201: skyscrapers falling like dominoes.   python gpu/topple.py STAGE [cells]   -> out/tp/STAGE/s/NNNN.npz  (same files as bigjet.py, so jland.py and jview.py read them)
Each tower is a cage of columns, beams, braces and floors that is SF times as strong as it needs to be to stand (columns thinner towards the top), breaks at BRK stretch and crushes beyond that. Such a tower behaves the same at every size, only slower: time goes with the square root of height.
The first one is felled like a tree: its columns are cut on the side it should fall to. Lengths in units of the first tower's height."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, njet
ROOT = os.path.dirname(os.path.abspath(__file__)) + '/../out/jj'
SF, YLD, BRK, RHO = 4.0, .012, .05, 300.      # strength over need, stretch at which it gives, at which it snaps, kg per m3 of building
def tower(W, H, h, y0, part, rho=RHO, g=9.81):
    sf = SF
    n = max(3, int(round(W / h)) + 1); m = max(6, int(round(H / h)) + 1); X, id_ = [], {}; mid = n // 2
    for k in range(m):
        for i in range(n):
            for j in range(n):
                fl = k % 3 == 0 or k == m - 1
                if i in (0, n - 1) or j in (0, n - 1) or (i == mid or j == mid) or fl: id_[i, j, k] = len(X); X.append(((i / (n - 1) - .5) * W, y0 + (j / (n - 1) - .5) * W, k / (m - 1) * H))
    X = np.array(X); N = len(X); I, J, K, T = [], [], [], []; C = np.array([i in (0, n - 1) or j in (0, n - 1) or i == mid or j == mid for (i, j, k) in id_]); w_ = np.where(C, 1., .25); M = rho * W * W * H * w_ / w_.sum(); F, per = [], C.sum() / m; dz = H / (m - 1); dx = W / (n - 1)
    need = lambda k: rho * W * W * (H - k * dz) * g / per + rho * W * W * dz * g / per      # weight a column carries at level k
    def s(a, b, f, t=0): I.append(a); J.append(b); K.append(f / YLD); T.append(t)
    for (i, j, k), a in id_.items():
        q = need(k)
        if (i, j, k + 1) in id_: s(a, id_[i, j, k + 1], sf * q)
        for di, dj in ((1, 0), (0, 1)):
            b = id_.get((i + di, j + dj, k)); u = id_.get((i + di, j + dj, k + 1)); c = id_.get((i, j, k + 1))
            if b is None: continue
            s(a, b, sf * q * .35)
            if u is not None and c is not None: s(a, u, sf * q * .30); s(b, c, sf * q * .30)
            wall = (di and j in (0, n - 1)) or (dj and i in (0, n - 1))
            if (k % 3 == 0 or k == m - 1) and di and (i + 1, j + 1, k) in id_ and (i, j + 1, k) in id_: s(a, id_[i + 1, j + 1, k], sf * q * .3); s(b, id_[i, j + 1, k], sf * q * .3)      # floor plates
            if wall and u is not None: F += [(a, b, u), (a, u, c)] if (di and j == 0) or (dj and i == n - 1) else [(a, u, b), (a, c, u)]
        if (i, j) == (0, 0) and (k % 4 == 0 or k == m - 1):      # roofs and storeys: diagonal ties across the plan
            s(id_[0, 0, k], id_[n - 1, n - 1, k], sf * q * .3); s(id_[0, n - 1, k], id_[n - 1, 0, k], sf * q * .3)
    top = [id_[i, j, m - 1] for i, j in ((0, 0), (n - 1, 0), (n - 1, n - 1), (0, n - 1))]; F += [(top[0], top[1], top[2]), (top[0], top[2], top[3])]
    return dict(X=X, M=M, I=np.array(I), J=np.array(J), k=np.array(K), y=np.full(len(I), YLD), b=np.full(len(I), BRK), T=np.zeros(len(I), int), F=np.array(F), part=np.full(N, part)), id_, (n, m)
def join(L):
    o = {}; off = np.cumsum([0] + [len(a['X']) for a in L]); [o.__setitem__(q, np.concatenate([a[q] + (off[i] if q in 'IJF' else 0) for i, a in enumerate(L)])) for q in L[0]]; return o, np.repeat(np.arange(len(L)), np.diff(off)).astype('i4')
E_ = lambda k, v: float(os.environ.get(k, v)); SF = E_('SF', SF); BRK = E_('BRK', BRK); YLD = E_('YLD', YLD)
SIM = dict(H0=1., n=1, ratio=1.7, gap=.62, slim=6.5)
STAGE = dict(t200=dict(SIM, S=200., T=18., FT=1 / 30), t828=dict(SIM, S=828., T=36., FT=1 / 15), t3k=dict(SIM, S=3000., T=68., FT=1 / 8), t10k=dict(SIM, S=10000., T=125., FT=1 / 5), test=dict(H0=1., S=100., ratio=E_('RATIO', 1.7), n=3, slim=E_('SLIM', 6.), gap=E_('GAP', .62), T=26., FT=1 / 10))      # H0 x S = metres of the first tower
if __name__ == '__main__':
    st = sys.argv[1]; P = STAGE[st]; cells = float(sys.argv[2]) if len(sys.argv) > 2 else 8; S = P['S']; out = f'{ROOT}/{st}{os.environ.get("TAG", "")}/s'; os.makedirs(out, exist_ok=True); [os.remove(out + '/' + q) for q in os.listdir(out)]
    Hs = [P['H0'] * S * P['ratio'] ** i for i in range(P['n'])]; h = Hs[0] / P['slim'] / cells; y = 0.; L = []; info = []
    for i, H in enumerate(Hs):
        W = H / P['slim']; A, id_, (n, m) = tower(W, H, h, y, i); L.append(A); info.append((y, W, H, n, m)); y += W / 2 + P['gap'] * H + W * P['ratio'] / 2
        if i == 0: kill = [a for (p, q, k), a in id_.items() if q > (n - 1) * .35 and k <= 1]
    A, body = join(L); cut = np.isin(A['I'], kill) & np.isin(A['J'], kill) & (abs(A['X'][A['I'], 2] - A['X'][A['J'], 2]) > .3 * h); G = np.zeros((40, 200)); gc = Hs[-1] * .05; lo = np.array([-gc * 20, -gc * 40]); sim = njet.Sim(A, h * 1.05, body, damp=.10); foot = A['X'][:, 2] < .01 * h
    N = len(A['X']); FT = P['FT']; ns = max(1, math.ceil(FT / sim.dt)); dt = FT / ns; gr = np.full(N, 9.81); print(f'{st}: {[round(H) for H in Hs]} m, {N} nodes, {len(A["I"])} springs, dt {dt:.1e}, {ns * P["T"] / FT:.0f} steps', flush=True); np.savez(out + '/mesh.npz', F=A['F'], part=A['part'], X=A['X'].astype('f4'), n0=N, body=body, k=S / 70., FT=FT, info=np.array(info), rest=A['X'].astype('f4') / S, gx=np.array([-1., 1.]), gy=np.array([-1., 1.]), G0=np.zeros((2, 2))); t0 = time.time(); SC = G * 0; a = sim.sp[8]
    ar = (h * h * .8, G, G, SC, lo, gc, .6, 5e9, 0., np.zeros((1, 1, 1)), np.zeros(3), 1., 400.); m_ = 140; k0 = A['k'].copy()
    for it in range(3):      # design as an engineer does: load it, read the force in every member, make each member SF times as strong as that, load it again
        sim = njet.Sim(A, h * 1.05, body, damp=.10); ns = max(1, math.ceil(FT / sim.dt)); dt = FT / ns; I_, J_, k_, y_, b_, L_, L0_ = sim.sp[:7]; y0_, b0_ = y_.copy(), b_.copy(); y_[:] = 9.; b_[:] = 9.; q = max(4, int(1.2 * math.sqrt(Hs[-1] / 9.81) / dt / m_))
        for u in range(m_): sim.run(q, dt, gr * min(1., u / (m_ * .6)), *ar); sim.v *= .80
        l = np.linalg.norm(sim.x[I_] - sim.x[J_], axis=1); f = abs(k_ * (l / L_ - 1))
        if it < 2: d_ = abs(A['X'][I_] - A['X'][J_]); col = (d_[:, 2] > .3 * h) & (d_[:, :2].max(1) < .01 * h); c = np.maximum(SF * f, np.where(col, .5, E_('BRACE', 2.)) * k0[sim.o] * YLD); A['k'][sim.o] = c / YLD
    y_[:] = y0_; b_[:] = b0_; a = sim.sp[8]
    print('settled: broken', round(1 - a.mean(), 4), 'tops', [round(float(sim.x[body == i][:, 2].max() / H), 3) for i, H in enumerate(Hs)], round(time.time() - t0), 's', flush=True); sim.v[:] = 0
    ci, cj = sim.sp[0], sim.sp[1]; c_ = np.isin(ci, kill) & np.isin(cj, kill) & (abs(sim.x[ci, 2] - sim.x[cj, 2]) > .3 * h); a[c_] = 0 if not os.environ.get('STAND') else a[c_]
    pick = np.random.default_rng(1).choice(N, min(N, 6000), replace=False)
    for fr in range(int(P['T'] / FT) + 1):
        np.savez(f'{out}/{fr:04d}.npz', full=sim.x.astype('f4'), al=np.packbits(sim.tris()), x=sim.x[pick].astype('f4'), pose=np.array([0, 0, 0, 1, *sim.x.mean(0)]), vol=S ** 3 / P['slim'] ** 2 / len(pick), G=np.zeros((2, 2), 'f4'), SC=np.packbits(np.zeros((2, 2), bool)))
        if fr % max(1, int(P['T'] / FT / 13)) == 0: print(f'{fr * FT:5.1f} s ' + ' | '.join(f'top z {sim.x[body == i][:, 2].max() / Hs[i]:.2f} y {(sim.x[body == i][-1, 1] - info[i][0]) / Hs[i]:.2f} broken {1 - a[np.isin(ci, np.flatnonzero(body == i))].mean():.2f}' for i in range(len(Hs))) + f' | fastest {np.linalg.norm(sim.v, axis=1).max():.0f} m/s  {time.time() - t0:.0f} s', flush=True)
        if not np.isfinite(sim.x).all(): print('BLOWN UP'); break
        sim.run(ns, dt, gr, *ar)
    print('DONE')
