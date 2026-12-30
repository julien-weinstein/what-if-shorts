"""njet.py plus rails: nodes on wheels are held on the rail until they climb it or are pushed off too hard; then they plough through ballast and soil like everything else.
Friction and sinking are per node."""
import numpy as np, numba as nb, math; from scipy.spatial import cKDTree
from njet import Sim as Base
J = nb.njit(cache=True, fastmath={'contract', 'reassoc', 'arcp', 'nsz'}, error_model='numpy')
@J
def steps(n, dt, x, v, m, I, K, k, y, b, L0, L, c, al, T, P, H, A, G, G0, SC, lo, gc, mu, pb, pd, rail, hold, x0, xr, skin, vmax, tail, vt):
    N = len(m); f = np.zeros((N, 3)); lim = .84 * H; idt = 1 / dt
    for q in range(n):
        if q % 4 == 0:
            sx = sy = sz = 0.; w = 0.
            for i in range(N):
                e = (x[i, 0] - xr[i, 0]) ** 2 + (x[i, 1] - xr[i, 1] - xr[i, 3]) ** 2 + (x[i, 2] - xr[i, 2]) ** 2
                if e > w: w = e
            if w > (.42 * skin) ** 2: return q
        for i in range(N): xr[i, 3] += xr[i, 4] * dt      # each train's own drift, so that a moving train does not need a new list all the time
        for s in range(len(I)):
            if not al[s]: continue
            i = I[s]; j = K[s]; dx = x[j, 0] - x[i, 0]; dy = x[j, 1] - x[i, 1]; dz = x[j, 2] - x[i, 2]; l = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; e = l / L[s] - 1
            if e > y[s]: L[s] = l / (1 + y[s]); e = y[s]
            elif e < -y[s]: L[s] = max(l / (1 - y[s]), .12 * L0[s]); e = max(e, -4 * y[s])
            if l > L0[s] * (1 + b[s]) or (T[s] == 1 and l > 1.6 * L0[s]): al[s] = 0; continue
            r = 1 / l; dx *= r; dy *= r; dz *= r; F = k[s] * e + c[s] * ((v[j, 0] - v[i, 0]) * dx + (v[j, 1] - v[i, 1]) * dy + (v[j, 2] - v[i, 2]) * dz); f[i, 0] += F * dx; f[i, 1] += F * dy; f[i, 2] += F * dz; f[j, 0] -= F * dx; f[j, 1] -= F * dy; f[j, 2] -= F * dz
        for s in range(len(P)):
            i = P[s, 0]; j = P[s, 1]; dx = x[i, 0] - x[j, 0]; dy = x[i, 1] - x[j, 1]; dz = x[i, 2] - x[j, 2]; l = dx * dx + dy * dy + dz * dz
            if l >= lim * lim or l < 1e-12: continue
            l = math.sqrt(l); dx /= l; dy /= l; dz /= l; M = m[i] * m[j] / (m[i] + m[j]); ux = v[i, 0] - v[j, 0]; uy = v[i, 1] - v[j, 1]; uz = v[i, 2] - v[j, 2]; un = ux * dx + uy * dy + uz * dz; ux -= dx * un; uy -= dy * un; uz -= dz * un; fn = M * (.02 * (lim - l) * idt * idt * (1. if un < 0 else .25) - .08 * min(un, 0.) * idt); lt = math.sqrt(ux * ux + uy * uy + uz * uz) + 1e-6; t = min(.35 * fn, .1 * M * lt * idt) / lt; X = dx * fn - ux * t; Y = dy * fn - uy * t; Z = dz * fn - uz * t; f[i, 0] += X; f[i, 1] += Y; f[i, 2] += Z; f[j, 0] -= X; f[j, 1] -= Y; f[j, 2] -= Z
        for i in range(N):
            a = (x[i, 0] - lo[0]) / gc; d = (x[i, 1] - lo[1]) / gc; g_in = a > 1 and d > 1 and a < G.shape[0] - 3 and d < G.shape[1] - 3
            h = 0.; ci = cj = 0
            if g_in: ci = int(a + .5); cj = int(d + .5); ia = int(a); jd = int(d); fa = a - ia; fd = d - jd; h = (G[ia, jd] * (1 - fd) + G[ia, jd + 1] * fd) * (1 - fa) + (G[ia + 1, jd] * (1 - fd) + G[ia + 1, jd + 1] * fd) * fa
            if rail[i] == 1:
                ex = x[i, 0] - x0[i]; p = -x[i, 2] + .0
                if abs(ex) > .06 or x[i, 2] > .07: rail[i] = 0
                else:
                    f[i, 0] -= max(-hold[i], min(hold[i], .02 * m[i] * idt * idt * ex)) + .05 * m[i] * idt * v[i, 0]
                    if p > 0: f[i, 2] += .05 * m[i] * idt * idt * p - .4 * m[i] * idt * min(v[i, 2], 0.)
            else:
                p = h - x[i, 2]
                if p > 0:
                    cap = (pb + pd * max(0., G0[ci, cj] - x[i, 2])) * A; kk = .05 * m[i] * idt * idt; q_ = kk * p - .4 * m[i] * idt * min(v[i, 2], 0.) * min(1., p / (.02 * gc)); fn = min(q_, cap)
                    if q_ > cap and g_in: G[ci, cj] = min(G[ci, cj], max(x[i, 2] + cap / kk, G0[ci, cj] - 6.))
                    tx = v[i, 0]; ty = v[i, 1]; l = math.sqrt(tx * tx + ty * ty) + 1e-6; t = min(mu * fn, .5 * m[i] * l * idt) / l; f[i, 0] -= tx * t; f[i, 1] -= ty * t; f[i, 2] += fn
                    if g_in and l > 1.: SC[ci, cj] = 1.
            r = dt / m[i]; X = v[i, 0] + f[i, 0] * r; Y = v[i, 1] + f[i, 1] * r; Z = v[i, 2] + f[i, 2] * r - 9.81 * dt; s_ = math.sqrt(X * X + Y * Y + Z * Z); w = 1 - dt * .0012 * s_; X *= w; Y *= w; Z *= w      # air drag on loose lumps and plates, small
            if s_ > vmax: s_ = vmax / s_; X *= s_; Y *= s_; Z *= s_
            v[i, 0] = X; v[i, 1] = Y; v[i, 2] = Z; x[i, 0] += X * dt; x[i, 1] += Y * dt; x[i, 2] += Z * dt; f[i, 0] = f[i, 1] = f[i, 2] = 0.
    return n
class Sim(Base):
    def __init__(S, A, H, body, side, rail, hold, damp=.12, cfl=.35): S.side = side; S.rail = rail; S.hold = hold; S.v = np.zeros_like(A['X'], 'f8'); super().__init__(A, H, body, damp, cfl)
    def pairs(S):
        d = np.zeros(len(S.x))
        for s in (0, 1): i = S.side == s; pass
        S.xr = np.c_[S.x, d * 0, d]; lim = .84 * S.H
        p = cKDTree(S.x).query_pairs(lim + S.skin, output_type='ndarray'); i, j = p.T; q = (S.body[i] == S.body[j]) & (((S.x0[i] - S.x0[j]) ** 2).sum(1) < (1.6 * lim) ** 2); S.P = p[~q].astype('i8') if (~q).any() else np.zeros((0, 2), 'i8')
    def run(S, n, dt, *a):
        while n > 0:
            d = steps(n, dt, S.x, S.v, S.m, *S.sp, S.P, S.H, *a, S.rail, S.hold, S.x0[:, 0], S.xr, S.skin, S.vmax, 0, 0.); n -= d
            if n > 0: S.pairs(); S.nb += 1
