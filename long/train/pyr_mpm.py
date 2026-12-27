# The Great Pyramid hit by the train at 10 km/s (36,000 km/h): shock, crushed and part-vaporised rock.  Material points; pressure = cold curve + Grueneisen heat term.   pyr_mpm.py [h] [km/s]  -> out/tn/pyrX.npz
import sys, os, math, time; os.chdir('/home/user/what-if-shorts'); import numpy as np, numba as nb
RHO0 = 2300.; C0 = 2800.; GAM = 1.0; TA = 14.6
@nb.njit(fastmath=True)
def wts(f): return (.5 * (1.5 - f) ** 2, .75 - (f - 1) ** 2, .5 * (f - .5) ** 2)
@nb.njit(parallel=True, fastmath=True)
def p2g(X, V, C, S, R, U, M, G, o, h, dt, ord_, st):      # particles sorted by x slab; slabs 3 apart never share nodes
    ih = 1 / h; G[:] = 0.; nx = G.shape[0]
    for col in range(3):
        for sl in nb.prange((nx - col + 2) // 3):
            s = sl * 3 + col
            if s >= nx: continue
            for q in range(st[s], st[s + 1]):
                p = ord_[q]; g0, g1, g2 = (X[p, 0] - o[0]) * ih, (X[p, 1] - o[1]) * ih, (X[p, 2] - o[2]) * ih; b0, b1, b2 = int(g0 - .5), int(g1 - .5), int(g2 - .5)
                if b0 < 0 or b1 < 0 or b2 < 0 or b0 > nx - 3 or b1 > G.shape[1] - 3 or b2 > G.shape[2] - 3: continue
                w0, w1, w2 = wts(g0 - b0), wts(g1 - b1), wts(g2 - b2); m = M[p]; k = dt * m / R[p] * 4 * ih * ih * S[p]
                for i in range(3):
                    for j in range(3):
                        for l in range(3):
                            w = w0[i] * w1[j] * w2[l]; d0, d1, d2 = (i - g0 + b0) * h, (j - g1 + b1) * h, (l - g2 + b2) * h; c = G[b0 + i, b1 + j, b2 + l]; c[0] += w * m
                            c[1] += w * (m * (V[p, 0] + C[p, 0, 0] * d0 + C[p, 0, 1] * d1 + C[p, 0, 2] * d2) + k * d0); c[2] += w * (m * (V[p, 1] + C[p, 1, 0] * d0 + C[p, 1, 1] * d1 + C[p, 1, 2] * d2) + k * d1); c[3] += w * (m * (V[p, 2] + C[p, 2, 0] * d0 + C[p, 2, 1] * d1 + C[p, 2, 2] * d2) + k * d2)
@nb.njit(parallel=True, fastmath=True)
def grid(G, o, h, dt, fr, vt, cap):
    P = 0.
    for i in nb.prange(G.shape[0]):
        x = o[0] + i * h
        for j in range(G.shape[1]):
            y = o[1] + j * h
            for l in range(G.shape[2]):
                c = G[i, j, l]
                if c[0] < 1e-3: c[1] = c[2] = c[3] = 0.; continue
                for a in (1, 2, 3): c[a] /= c[0]
                q = math.sqrt(c[1] ** 2 + c[2] ** 2 + c[3] ** 2); lim = cap * min(1., math.sqrt(c[0] / (.05 * RHO0 * h ** 3)))      # nodes with hardly any rock on them would otherwise run away
                if q > lim:
                    for a in (1, 2, 3): c[a] *= lim / q
                z = o[2] + l * h
                if x < fr and x > fr - 1500 and abs(y) < 1.5 and z < 4.9:
                    if c[1] < vt: P += c[0] * (vt - c[1]); c[1] = vt
                if z <= .01 and c[3] < 0: c[3] = 0.
    return P
@nb.njit(parallel=True, fastmath=True)
def g2p(X, V, C, S, R, U, M, G, o, h, dt, hot):
    ih = 1 / h
    for p in nb.prange(len(X)):
        g0, g1, g2 = (X[p, 0] - o[0]) * ih, (X[p, 1] - o[1]) * ih, (X[p, 2] - o[2]) * ih; b0, b1, b2 = int(g0 - .5), int(g1 - .5), int(g2 - .5)
        if b0 < 0 or b1 < 0 or b2 < 0 or b0 > G.shape[0] - 3 or b1 > G.shape[1] - 3 or b2 > G.shape[2] - 3:
            for a in range(3): X[p, a] += dt * V[p, a]
            continue
        w0, w1, w2 = wts(g0 - b0), wts(g1 - b1), wts(g2 - b2); v = np.zeros(3); B = np.zeros((3, 3))
        for i in range(3):
            for j in range(3):
                for l in range(3):
                    w = w0[i] * w1[j] * w2[l]; c = G[b0 + i, b1 + j, b2 + l]; d = ((i - g0 + b0) * h, (j - g1 + b1) * h, (l - g2 + b2) * h)
                    for a in range(3):
                        v[a] += w * c[a + 1]
                        for b in range(3): B[a, b] += w * c[a + 1] * d[b]
        for a in range(3):
            V[p, a] = v[a]; X[p, a] += dt * v[a]
            for b in range(3): C[p, a, b] = B[a, b] * 4 * ih * ih
        tr = C[p, 0, 0] + C[p, 1, 1] + C[p, 2, 2]; q = 0.
        if tr < 0: q = R[p] * (1.5 * h * h * tr * tr - .2 * h * C0 * tr)
        tr = max(-.25 / dt, min(.25 / dt, tr)); th = GAM * R[p] * U[p]; U[p] = min(6e7, max(0., U[p] * math.exp(-GAM * tr * dt) - dt * max(0., S[p] - th) / R[p] * tr)); R[p] = min(3 * RHO0, max(.02 * RHO0, R[p] / (1 + dt * max(-.3 / dt, tr)))); mu = R[p] / RHO0 - 1
        S[p] = max(0., RHO0 * C0 * C0 * mu * (1 + 1.2 * max(0., mu))) + GAM * R[p] * U[p] + q; hot[p] = max(hot[p], U[p])
if __name__ == '__main__':
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 4.; vt = float(sys.argv[2]) * 1e3 if len(sys.argv) > 2 else 1e4; t0 = time.time(); g = np.random.default_rng(1); s = h / 2; n = int(146.6 / s); P = []
    for k in range(n): w = 115.2 * (1 - (k + .5) * s / 146.6); q = np.arange(-w + s / 2, w, s); q -= q.mean(); x, y = np.meshgrid(q, q, indexing='ij'); P.append(np.stack([x.ravel(), y.ravel(), np.full(x.size, (k + .5) * s)], 1))
    X = np.concatenate(P); X += g.uniform(-.2, .2, X.shape) * s; X[:, 2] = np.maximum(.05, X[:, 2]); N = len(X); M = np.full(N, 5.9e9 / N); V = np.zeros((N, 3)); C = np.zeros((N, 3, 3)); R = np.full(N, RHO0); S = np.zeros(N); U = np.zeros(N); hot = np.zeros(N); X0 = X.copy(); PAD = 60.; o = np.array([-115.2 - PAD, -115.2 - PAD, -2 * h]); G = np.zeros((int((2 * (115.2 + PAD) + 60) / h), int(2 * (115.2 + PAD) / h), int(250 / h), 4)); fr = -116.; E0 = .5 * 1e7 * vt ** 2; t = 0.; O, TT, FR = [X.astype('f4')], [0.], [fr]; print(N, 'points, grid', G.shape, flush=True); st = 0; nxt = .002
    while t < .042:
        vm = max(vt, np.abs(V).max(), 1.5 * math.sqrt((S / R).max()), 3 * C0 if t < .05 else C0); dt = .2 * h / (vm + C0); b = np.clip(((X[:, 0] - o[0]) / h - .5).astype(int), 0, G.shape[0] - 1); od = np.argsort(b, kind='stable'); sl = np.searchsorted(b[od], np.arange(G.shape[0] + 1)); p2g(X, V, C, S, R, U, M, G, o, h, dt, od, sl); fr += vt * dt; vt -= grid(G, o, h, dt, fr, vt, 1e4) / 1e7; g2p(X, V, C, S, R, U, M, G, o, h, dt, hot); t += dt; st += 1
        ke = .5 * (M * (V ** 2).sum(1)).sum(); lost = E0 - ke - (M * U).sum() - .5e7 * vt ** 2; near = (abs(X[:, 1]) < 1.5 * h) & (X[:, 2] < 4.9 + h) & (X[:, 0] > fr - 4 * h) & (X[:, 0] < fr + 2 * h) & (U < 4.9e7)      # what the impact turns to heat goes into the rock it hits
        if lost > 0 and near.any() and fr < 125: U[near] = np.minimum(5e7, U[near] + lost / M[near].sum())
        if t > nxt: O.append(X.astype('f4')); TT.append(t); FR.append(fr); nxt += .002
        if st % 40 == 0: print(f'step {st} t {t * 1e3:.1f} ms front {fr:.0f} m train {vt / 1e3:.2f} km/s  rock: motion {ke:.2e} heat {(M * U).sum():.2e} J, train kept {.5 * 1e7 * vt ** 2 / E0:.2f}, sum/start {(ke + (M * U).sum() + .5e7 * vt ** 2) / E0:.3f}  {time.time() - t0:.0f}s', flush=True)
    sp = np.linalg.norm(V, axis=1); print('speeds m/s p5/50/95', np.percentile(sp, [5, 50, 95]).round(), 'max', sp.max().round(), 'vaporised (U>10 MJ/kg) %', (hot > 1e7).mean() * 100, 'glowing (>1.2 MJ/kg) %', (hot > 1.2e6).mean() * 100); np.savez('out/tn/pyrX.npz', X=np.array(O), t=np.array(TT), fr=np.array(FR), V=V.astype('f4'), X0=X0.astype('f4'), hot=hot.astype('f4'), U=U.astype('f4'), vt=vt, s=s)
