# a striped sock falling and fluttering: cloth (stretch and bend springs) with air pressure on every triangle.  -> out/wm/sock.npz
import numpy as np, math
from numba import njit
from scipy.spatial import Delaunay
from scipy.sparse import coo_matrix
def shape(h=.012):      # flat outline of a sock, metres, leg up
    from matplotlib.path import Path; O = np.array([(-.045, .20), (.045, .20), (.045, .02), (.050, -.02), (.09, -.05), (.155, -.055), (.175, -.085), (.155, -.118), (.05, -.12), (-.02, -.105), (-.045, -.06)]); q = np.stack(np.meshgrid(np.arange(-.06, .19, h), np.arange(-.14, .22, h * .87)), -1); q[1::2, :, 0] += h / 2; q = q.reshape(-1, 2); q = q[Path(O).contains_points(q)]; T = Delaunay(q).simplices; e = np.linalg.norm(q[T] - q[np.roll(T, 1, 1)], axis=2).max(1); return q, T[e < h * 1.6]
@njit(fastmath=True)
def fly(X, V, T, E, L, B, LB, m, dt, n, out, every):
    N = len(X)
    for s in range(n):
        if s % every == 0: out[s // every] = X
        F = np.zeros((N, 3)); F[:, 2] = -9.81 * m
        for f in range(len(T)):
            a, b, c = T[f]; p, q = X[b] - X[a], X[c] - X[a]; nx, ny, nz = p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]; l = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12; v = (V[a] + V[b] + V[c]) / 3; vn = (v[0] * nx + v[1] * ny + v[2] * nz) / l; k = -.5 * 1.2 * 1.9 * abs(vn) * vn * l / 2 / 3; g = np.array([nx / l * k, ny / l * k, nz / l * k]) - v * (.006 * l)
            F[a] += g; F[b] += g; F[c] += g
        V += F / m * dt; Y = X.copy(); X += V * dt
        for r in range(3):
            for e in range(len(E)): a, b = E[e]; d = X[b] - X[a]; l = math.sqrt((d ** 2).sum()) + 1e-12; k = .5 * (l - L[e]) / l; X[a] += d * k; X[b] -= d * k
            for e in range(len(B)): a, b = B[e]; d = X[b] - X[a]; l = math.sqrt((d ** 2).sum()) + 1e-12; k = .03 * (l - LB[e]) / l; X[a] += d * k; X[b] -= d * k
        for i in range(N):
            if X[i, 2] < .012: X[i, 2] = .012; X[i, 0] = Y[i, 0]; X[i, 1] = Y[i, 1]
        V[:] = (X - Y) / dt * .9998
q, T = shape(); g = np.random.default_rng(3); P = np.stack([q[:, 0], .01 * np.sin(q[:, 1] * 20), q[:, 1]], 1); P = P @ np.array([[1, 0, 0], [0, .5, .866], [0, -.866, .5]]); P[:, 2] += 9.; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); s = np.sort(e, 1); k = s[:, 0] * 9999 + s[:, 1]; E = np.unique(s, axis=0); op = np.r_[T[:, 2], T[:, 0], T[:, 1]]; o = np.argsort(k, kind='stable'); k, op = k[o], op[o]; j = np.flatnonzero(k[1:] == k[:-1]); B = np.stack([op[j], op[j + 1]], 1); g.shuffle(E); D = lambda E: np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
n = 5 * 4000; out = np.zeros((5 * 120, len(P), 3)); m = .028 / len(P); V = np.zeros_like(P); V[:, 0] = .3; fly(P.copy(), V, T, E, D(E), B, D(B), m, 1 / 3960, 5 * 3960, out, 33); c = out.mean(1); land = np.flatnonzero(out[:, :, 2].max(1) < .1); print('points', len(P), 'fall speed', round(float((c[120, 2] - c[240, 2])), 2), 'm/s, lands at', land[0] / 120 if len(land) else None, 's; drift', c[-1, :2].round(2), 'finite', np.isfinite(out).all()); np.savez('out/wm/sock.npz', X=out.astype('f4'), T=T, q=q, dt=1 / 120)
