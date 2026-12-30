"""The stepping of bigjet.py in compiled code for an ordinary processor (numba): same rules as crush.py (springs that yield and break, nodes that collide) plus ground and things in the way."""
import numpy as np, numba as nb, math; from scipy.spatial import cKDTree
J = nb.njit(cache=True, fastmath={'contract', 'reassoc', 'arcp', 'nsz'}, error_model='numpy')
@J
def bil(G, a, b):
    a = min(max(a, 0.), G.shape[0] - 1.01); b = min(max(b, 0.), G.shape[1] - 1.01); i = int(a); j = int(b); f = a - i; g = b - j; return (G[i, j] * (1 - g) + G[i, j + 1] * g) * (1 - f) + (G[i + 1, j] * (1 - g) + G[i + 1, j + 1] * g) * f
@J
def steps(n, dt, x, v, m, gr, I, K, k, y, b, L0, L, c, al, T, P, H, A, G, G0, SC, lo, gc, mu, pb, pd, Q, ql, qc, vmax, xr, body, skin):
    N = len(m); f = np.zeros((N, 3)); lim = .84 * H; have = Q.size > 1; idt = 1 / dt; hasT = G0.min() != G0.max()
    for q in range(n):
        if q % 4 == 0:      # is the list of close pairs still good?
            for ax in range(3):
                s = 0.
                for i in range(N): s += x[i, ax] - xr[i, ax]
                f[0, ax] = s / N
            sx, sy, sz = f[0, 0], f[0, 1], f[0, 2]; f[0, :] = 0.; w = 0.
            for i in range(N):
                e = (x[i, 0] - xr[i, 0] - sx) ** 2 + (x[i, 1] - xr[i, 1] - sy) ** 2 + (x[i, 2] - xr[i, 2] - sz) ** 2
                if e > w: w = e
            if w > (.42 * skin) ** 2: return q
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
            l = math.sqrt(l); dx /= l; dy /= l; dz /= l; M = m[i] * m[j] / (m[i] + m[j]); ux = v[i, 0] - v[j, 0]; uy = v[i, 1] - v[j, 1]; uz = v[i, 2] - v[j, 2]; un = ux * dx + uy * dy + uz * dz; ux -= dx * un; uy -= dy * un; uz -= dz * un; fn = M * (.02 * (lim - l) * idt * idt - .08 * min(un, 0.) * idt); lt = math.sqrt(ux * ux + uy * uy + uz * uz) + 1e-6; t = min(.35 * fn, .1 * M * lt * idt) / lt; X = dx * fn - ux * t; Y = dy * fn - uy * t; Z = dz * fn - uz * t; f[i, 0] += X; f[i, 1] += Y; f[i, 2] += Z; f[j, 0] -= X; f[j, 1] -= Y; f[j, 2] -= Z
        for i in range(N):
            a = (x[i, 0] - lo[0]) / gc; d = (x[i, 1] - lo[1]) / gc; g_in = a > 1 and d > 1 and a < G.shape[0] - 3 and d < G.shape[1] - 3
            h = bil(G, a, d) if g_in else 0.; p = h - x[i, 2]
            if p > 0:
                nx = ny = 0.; nz = 1.; ci = int(a + .5) if g_in else 0; cj = int(d + .5) if g_in else 0
                if g_in: nx = (bil(G, a - 1, d) - bil(G, a + 1, d)) / (2 * gc); ny = (bil(G, a, d - 1) - bil(G, a, d + 1)) / (2 * gc); r = 1 / math.sqrt(1 + nx * nx + ny * ny); nx *= r; ny *= r; nz = r; p *= nz
                vn = v[i, 0] * nx + v[i, 1] * ny + v[i, 2] * nz; cap = (pb + pd * max(0., G0[ci, cj] - x[i, 2])) * A; kk = .05 * m[i] * idt * idt; q_ = kk * p - .4 * m[i] * idt * min(vn, 0.) * min(1., p / (.02 * gc)); fn = min(q_, cap)
                if q_ > cap and g_in: G[ci, cj] = min(G[ci, cj], x[i, 2] + cap / kk)
                tx = v[i, 0] - nx * vn; ty = v[i, 1] - ny * vn; tz = v[i, 2] - nz * vn; l = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-6; t = min(mu * fn, .5 * m[i] * l * idt) / l; f[i, 0] += nx * fn - tx * t; f[i, 1] += ny * fn - ty * t; f[i, 2] += nz * fn - tz * t
                if g_in and l > 5.: SC[ci, cj] = 1.
            if have:
                a_ = int(math.floor((x[i, 0] - ql[0]) / qc)); b_ = int(math.floor((x[i, 1] - ql[1]) / qc)); c_ = int(math.floor((x[i, 2] - ql[2]) / qc))
                if a_ >= 0 and b_ >= 0 and c_ >= 0 and a_ < Q.shape[0] and b_ < Q.shape[1] and c_ < Q.shape[2]:
                    u = Q[a_, b_, c_]
                    if u > 0: l = math.sqrt(v[i, 0] ** 2 + v[i, 1] ** 2 + v[i, 2] ** 2); e = min(min(.2 * u, u / qc ** 3 * A * l * dt), .3 * m[i]); Q[a_, b_, c_] = u - e; f[i, 0] -= v[i, 0] * e * idt; f[i, 1] -= v[i, 1] * e * idt; f[i, 2] -= v[i, 2] * e * idt
            r = dt / m[i]; X = v[i, 0] + f[i, 0] * r; Y = v[i, 1] + f[i, 1] * r; Z = v[i, 2] + f[i, 2] * r - gr[i] * dt; s_ = math.sqrt(X * X + Y * Y + Z * Z)
            if s_ > vmax: s_ = vmax / s_; X *= s_; Y *= s_; Z *= s_
            v[i, 0] = X; v[i, 1] = Y; v[i, 2] = Z; x[i, 0] += X * dt; x[i, 1] += Y * dt; x[i, 2] += Z * dt; f[i, 0] = f[i, 1] = f[i, 2] = 0.
    return n
class Sim:
    def __init__(S, A, H, body, damp=.12, cfl=.35):
        S.A = A; S.H = H; S.body = body; o = np.argsort(np.minimum(A['I'], A['J']), kind='stable'); S.o = o; S.x = A['X'].astype('f8').copy(); S.x0 = S.x.copy(); S.v = np.zeros_like(S.x); S.m = A['M'].astype('f8'); I, K, k = A['I'][o].astype('i8'), A['J'][o].astype('i8'), A['k'][o].astype('f8'); L = np.maximum(np.linalg.norm(S.x[I] - S.x[K], axis=1), .4 * H); mm = np.minimum(S.m[I], S.m[K]); q = np.zeros(len(S.m)); np.add.at(q, I, k / L); np.add.at(q, K, k / L); S.dt = float(cfl * 2 / math.sqrt((q / S.m).max() * 2)); S.sp = [I, K, k, A['y'][o].astype('f8'), A['b'][o].astype('f8'), L.copy(), L.copy(), damp * np.sqrt(k / L * mm), np.ones(len(I), 'u1'), A['T'][o].astype('i8')]; S.skin = .5 * H; S.pairs(); S.nb = 0
    def pairs(S): S.xr = S.x.copy(); lim = .84 * S.H; p = cKDTree(S.x).query_pairs(lim + S.skin, output_type='ndarray'); i, j = p.T; q = (S.body[i] == S.body[j]) & (((S.x0[i] - S.x0[j]) ** 2).sum(1) < (1.6 * lim) ** 2); S.P = p[~q].astype('i8') if (~q).any() else np.zeros((0, 2), 'i8')
    def run(S, n, dt, gr, *a):
        while n > 0:
            d = steps(n, dt, S.x, S.v, S.m, gr, *S.sp, S.P, S.H, *a, S.xr, S.body, S.skin); n -= d
            if n > 0: S.pairs(); S.nb += 1
    def tris(S):
        if not hasattr(S, 'e'):
            I, K = S.A['I'].astype(np.int64), S.A['J'].astype(np.int64); N = len(S.x); key = np.minimum(I, K) * N + np.maximum(I, K); o = np.argsort(key, kind='stable'); F = S.A['F'].astype(np.int64); S.e = []
            for a, b in ((0, 1), (1, 2), (2, 0)): q = np.minimum(F[:, a], F[:, b]) * N + np.maximum(F[:, a], F[:, b]); p = np.minimum(np.searchsorted(key[o], q), len(o) - 1); S.e.append(np.where(key[o][p] == q, o[p], -1))
        al = np.empty(len(S.o), 'u1'); al[S.o] = S.sp[8]; return np.all([np.where(e >= 0, al[e], 1) == 1 for e in S.e], 0)
