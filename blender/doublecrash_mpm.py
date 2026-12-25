# The same crash once the metal flows (from ~800 km/h, where rho v^2 >> crush strength): material-point method, solid wall at x = 0.  python doublecrash_mpm.py KMH [T_ms] [h] -> out/bl/dbl/mKMH.npz
# Material: sheet metal smeared over one grid cell; crushes at Pc until almost solid, then stiff; tears (loses all tension and shear) once strained past EF. After the hit every torn bit flies on its own (gravity, air drag, bounce).
import sys, math, numpy as np, numba as nb; sys.path.insert(0, 'blender')
from softcar import build, skin, NX, NY, XS
PC = 6e5; Y = 6e5; EF = .45; CS = 700.; RS = 4000.
def fill(h):   # particles: body skin and floor (sheet), engine and wheels (solid), seats and trim (light); returns x, mass, volume, part
    c = build(yaw=.01); P = c['P']; F = skin(c); q = h / 2; X, M, V, K = [], [], [], []
    seen = set()
    for f in F:
        a, b, d, e = P[f]; nu = max(1, int(np.linalg.norm(b - a) / q + .5)); nv = max(1, int(np.linalg.norm(e - a) / q + .5)); ar = .5 * np.linalg.norm(np.cross(d - a, e - b)); glass = a[2] > .9 and d[2] > .9 and min(a[2], b[2], d[2], e[2]) < 1.4
        for i in range(nu):
            for j in range(nv):
                u, v = (i + .5) / nu, (j + .5) / nv; X.append((1 - u) * (1 - v) * a + u * (1 - v) * b + u * v * d + (1 - u) * v * e); M.append((25 if glass else 33) * ar / nu / nv); V.append(ar / nu / nv * h); K.append(1 if glass else 0)
    def box(lo, hi, mass, k):
        g = np.stack(np.meshgrid(*[np.arange(l + q / 2, u, q) for l, u in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3); X.extend(g); M.extend([mass / len(g)] * len(g)); V.extend([q ** 3] * len(g)); K.extend([k] * len(g))
    box((1.0, -.4, .35), (1.75, .4, .85), 230, 2); box((-.9, -.6, .4), (.3, .6, .95), 110, 3); box((-1.7, -.6, .3), (1.0, .6, .4), 160, 2)
    for w in range(4): x, y, z = P[c['n'] + w]; box((x - .28, y - .1, z - .28), (x + .28, y + .1, z + .28), 24, 4)
    return c, F, np.array(X), np.array(M), np.array(V), np.array(K)
@nb.njit(parallel=True, fastmath=True)
def zero(g):
    for i in nb.prange(g.shape[0]): g[i] = 0.
@nb.njit(fastmath=True)
def dens(X, D, M, R, g, o, h):   # mass on the grid, then the density each bit sees
    ih = 1 / h
    for ph in range(2):
        for p in range(len(X)):
            if D[p] >= 2: continue
            b0, b1, b2 = int((X[p, 0] - o[0]) * ih - .5), int((X[p, 1] - o[1]) * ih - .5), int((X[p, 2] - o[2]) * ih - .5)
            if b0 < 0 or b1 < 0 or b2 < 0 or b0 > g.shape[0] - 3 or b1 > g.shape[1] - 3 or b2 > g.shape[2] - 3: D[p] = 2; continue
            f0, f1, f2 = (X[p, 0] - o[0]) * ih - b0, (X[p, 1] - o[1]) * ih - b1, (X[p, 2] - o[2]) * ih - b2; r = 0.
            w = ((.5 * (1.5 - f0) ** 2, .75 - (f0 - 1) ** 2, .5 * (f0 - .5) ** 2), (.5 * (1.5 - f1) ** 2, .75 - (f1 - 1) ** 2, .5 * (f1 - .5) ** 2), (.5 * (1.5 - f2) ** 2, .75 - (f2 - 1) ** 2, .5 * (f2 - .5) ** 2))
            for i in range(3):
                for j in range(3):
                    for l in range(3):
                        ww = w[0][i] * w[1][j] * w[2][l]
                        if ph == 0: g[b0 + i, b1 + j, b2 + l, 0] += ww * M[p]
                        else: r += ww * g[b0 + i, b1 + j, b2 + l, 0]
            if ph: R[p] = r * ih ** 3
@nb.njit(fastmath=True)
def step(X, V, C, S, R, JP, D, M, R0, g, o, h, dt, lo, nodes, NV):
    N = len(X); ih = 1 / h; hi = lo.copy(); n0, n1, n2 = g.shape[:3]
    for p in range(N):
        if D[p] >= 2: continue
        b0, b1, b2 = int((X[p, 0] - o[0]) * ih - .5), int((X[p, 1] - o[1]) * ih - .5), int((X[p, 2] - o[2]) * ih - .5)
        if b0 < 0 or b1 < 0 or b2 < 0 or b0 > n0 - 3 or b1 > n1 - 3 or b2 > n2 - 3: D[p] = 2; continue
        f0, f1, f2 = (X[p, 0] - o[0]) * ih - b0, (X[p, 1] - o[1]) * ih - b1, (X[p, 2] - o[2]) * ih - b2
        w = ((.5 * (1.5 - f0) ** 2, .75 - (f0 - 1) ** 2, .5 * (f0 - .5) ** 2), (.5 * (1.5 - f1) ** 2, .75 - (f1 - 1) ** 2, .5 * (f1 - .5) ** 2), (.5 * (1.5 - f2) ** 2, .75 - (f2 - 1) ** 2, .5 * (f2 - .5) ** 2))
        rho = max(R[p], 1.); pr = CS * CS * (rho - JP[p])
        if pr > PC and JP[p] < RS: JP[p] = min(RS, rho - PC / CS ** 2); pr = CS * CS * (rho - JP[p])      # crushes for good, until nearly solid
        if pr < 0 and D[p] >= 1: pr = 0.
        if pr < -PC: pr = -PC
        tr = C[p, 0, 0] + C[p, 1, 1] + C[p, 2, 2]
        if tr < 0 and rho > .5 * R0[p]: pr += rho * min(.5 * h * CS * -tr + h * h * tr * tr, .3 * CS * CS)      # shock heating (artificial viscosity)
        k = -dt * M[p] / rho * 4 * ih * ih; m = M[p]
        a00, a11, a22 = k * (S[p, 0] - pr), k * (S[p, 1] - pr), k * (S[p, 2] - pr); a01, a02, a12 = k * S[p, 3], k * S[p, 4], k * S[p, 5]
        for i in range(3):
            for j in range(3):
                for l in range(3):
                    ww = w[0][i] * w[1][j] * w[2][l]; d0, d1, d2 = (i - f0) * h, (j - f1) * h, (l - f2) * h; q = g[b0 + i, b1 + j, b2 + l]
                    q[1] += ww * (m * (V[p, 0] + C[p, 0, 0] * d0 + C[p, 0, 1] * d1 + C[p, 0, 2] * d2) + a00 * d0 + a01 * d1 + a02 * d2); q[2] += ww * (m * (V[p, 1] + C[p, 1, 0] * d0 + C[p, 1, 1] * d1 + C[p, 1, 2] * d2) + a01 * d0 + a11 * d1 + a12 * d2); q[3] += ww * (m * (V[p, 2] + C[p, 2, 0] * d0 + C[p, 2, 1] * d1 + C[p, 2, 2] * d2) + a02 * d0 + a12 * d1 + a22 * d2)
@nb.njit(parallel=True, fastmath=True)
def grid(g, o, h, dt, vm):
    hit = 0.
    for i in nb.prange(g.shape[0]):
        x = o[0] + i * h
        for j in range(g.shape[1]):
            for l in range(g.shape[2]):
                q = g[i, j, l]
                if q[0] <= 1e-9: continue
                q[1] /= q[0]; q[2] /= q[0]; q[3] = q[3] / q[0] - 9.81 * dt
                sp = math.sqrt(q[1] ** 2 + q[2] ** 2 + q[3] ** 2)
                if sp > vm: hit += q[0]; q[1] *= vm / sp; q[2] *= vm / sp; q[3] *= vm / sp
                if x >= -.02 and q[1] > 0: imp = q[1]; q[1] = 0.; t = math.sqrt(q[2] ** 2 + q[3] ** 2) + 1e-9; s = max(0., 1 - .15 * imp / t); q[2] *= s; q[3] *= s
                if o[2] + l * h <= .02 and q[3] < 0: q[3] = 0.
    return hit
@nb.njit(fastmath=True)
def one(p, X, V, C, S, R, JP, D, EP, M, R0, g, o, h, dt, G_):
    ih = 1 / h
    if D[p] >= 2: return
    b0, b1, b2 = int((X[p, 0] - o[0]) * ih - .5), int((X[p, 1] - o[1]) * ih - .5), int((X[p, 2] - o[2]) * ih - .5); f0, f1, f2 = (X[p, 0] - o[0]) * ih - b0, (X[p, 1] - o[1]) * ih - b1, (X[p, 2] - o[2]) * ih - b2
    w = ((.5 * (1.5 - f0) ** 2, .75 - (f0 - 1) ** 2, .5 * (f0 - .5) ** 2), (.5 * (1.5 - f1) ** 2, .75 - (f1 - 1) ** 2, .5 * (f1 - .5) ** 2), (.5 * (1.5 - f2) ** 2, .75 - (f2 - 1) ** 2, .5 * (f2 - .5) ** 2))
    v0 = v1 = v2 = 0.; c00 = c01 = c02 = c10 = c11 = c12 = c20 = c21 = c22 = 0.
    for i in range(3):
        for j in range(3):
            for l in range(3):
                ww = w[0][i] * w[1][j] * w[2][l]; q = g[b0 + i, b1 + j, b2 + l]; d0, d1, d2 = (i - f0) * h, (j - f1) * h, (l - f2) * h; a, b, c = ww * q[1], ww * q[2], ww * q[3]
                v0 += a; v1 += b; v2 += c; c00 += a * d0; c01 += a * d1; c02 += a * d2; c10 += b * d0; c11 += b * d1; c12 += b * d2; c20 += c * d0; c21 += c * d1; c22 += c * d2
    k = 4 * ih * ih; V[p, 0] = v0; V[p, 1] = v1; V[p, 2] = v2; C[p, 0, 0] = c00 = c00 * k; C[p, 0, 1] = c01 = c01 * k; C[p, 0, 2] = c02 = c02 * k; C[p, 1, 0] = c10 = c10 * k; C[p, 1, 1] = c11 = c11 * k; C[p, 1, 2] = c12 = c12 * k; C[p, 2, 0] = c20 = c20 * k; C[p, 2, 1] = c21 = c21 * k; C[p, 2, 2] = c22 = c22 * k
    X[p, 0] = min(-.005, X[p, 0] + dt * v0); X[p, 1] += dt * v1; X[p, 2] = max(.01, X[p, 2] + dt * v2)
    tr = c00 + c11 + c22; r0 = R0[p]
    if D[p] < 1:
        mu = r0 * CS * CS * .4; e0, e1, e2 = c00 - tr / 3, c11 - tr / 3, c22 - tr / 3; e3, e4, e5 = .5 * (c01 + c10), .5 * (c02 + c20), .5 * (c12 + c21); o1, o2, o3 = .5 * (c01 - c10), .5 * (c02 - c20), .5 * (c12 - c21); s0, s1, s2, s3, s4, s5 = S[p]
        r = (2 * (o1 * s3 + o2 * s4), 2 * (-o1 * s3 + o3 * s5), -2 * (o2 * s4 + o3 * s5), o1 * (s1 - s0) + o2 * s5 + o3 * s4, o1 * s5 - o3 * s3 + o2 * (s2 - s0), -o1 * s4 - o2 * s3 + o3 * (s2 - s1)); de = (e0, e1, e2, e3, e4, e5)
        for i in range(6): S[p, i] += dt * (2 * mu * de[i] + r[i])
        vm = math.sqrt(1.5 * (S[p, 0] ** 2 + S[p, 1] ** 2 + S[p, 2] ** 2 + 2 * (S[p, 3] ** 2 + S[p, 4] ** 2 + S[p, 5] ** 2)))
        if vm > Y: EP[p] += (vm - Y) / (3 * mu); S[p] *= Y / vm
        if EP[p] > EF or R[p] < .5 * JP[p]: D[p] = 1; S[p] = 0.
@nb.njit(parallel=True, fastmath=True)
def back(X, V, C, S, R, JP, D, EP, M, R0, g, o, h, dt, G_):
    for p in nb.prange(len(X)): one(p, X, V, C, S, R, JP, D, EP, M, R0, g, o, h, dt, G_)
@nb.njit(parallel=True)
def fly(X, V, SZ, T, dt, ev):   # torn bits after the hit: gravity, drag of a bit of size SZ (areal density ~ steel sheet), bounces
    nf = int(T / dt) // ev + 1; O = np.zeros((nf, len(X), 3), np.float32)
    for p in nb.prange(len(X)):
        x = X[p].copy(); v = V[p].copy()
        for s in range(nf * ev):
            if s % ev == 0: O[s // ev, p] = x.astype(np.float32)
            sp = math.sqrt((v * v).sum()); v *= 1 / (1 + dt * SZ[p] * sp); v[2] -= 9.81 * dt; x += v * dt
            if x[2] < .02 and v[2] < 0: x[2] = .02; v[2] *= -.25; v[0] *= .6; v[1] *= .6
            if x[0] > -.01 and x[2] < 5 and abs(x[1]) < 6 and v[0] > 0: x[0] = -.01; v[0] *= -.1
    return O
if __name__ == '__main__':
    import time; t0 = time.time(); kmh = float(sys.argv[1]); v = kmh / 3.6; Tm = float(sys.argv[2]) / 1e3 if len(sys.argv) > 2 else 4.6 / v * 1.7; h = float(sys.argv[3]) if len(sys.argv) > 3 else .07; tag = sys.argv[4] if len(sys.argv) > 4 else ''
    c, F, X, M, V0, K = fill(h); M *= 1350 / M.sum(); X[:, 0] -= X[:, 0].max() + .05; sh = X[:, 0].min(); N = len(X); globals()['CS'] = CS; V = np.zeros((N, 3)); V[:, 0] = v; C = np.zeros((N, 3, 3)); S = np.zeros((N, 6)); R = np.ones(N); D = np.zeros(N, int); EP = np.zeros(N)
    o = np.array([-5.6 // h * h, -5 // h * h, -3 * h]); g = np.zeros((int((3 * h - o[0]) / h), int(10 / h), int(6 / h), 4)); R0 = R.copy(); dens(X, D, M, R0, g, o, h); JP = R0.copy(); dt = .2 * h / (CS * 2.6 + v); ns = int(Tm / dt); ev = max(1, int(ns / 160)); OUT = []; mom = []
    print(f'{kmh:.0f} km/h: {N} bits, {ns} steps, dt {dt:.1e}, areas kg {[round(M[K == k].sum()) for k in range(5)]}', flush=True); E0 = .5 * (M * (V ** 2).sum(1)).sum()
    lim = 0.
    for s in range(ns):
        if s % ev == 0: OUT.append(X.astype('f4')); mom.append(.5 * (M * (V ** 2).sum(1)).sum() / E0)
        zero(g); dens(X, D, M, R, g, o, h); step(X, V, C, S, R, JP, D, M, R0, g, o, h, dt, o, 0, 0); lim += grid(g, o, h, dt, 1.3 * v); back(X, V, C, S, R, JP, D, EP, M, R0, g, o, h, dt, 0); q = D == 2; X[q] += V[q] * dt
    sp = np.linalg.norm(V, axis=1); V *= np.minimum(1, 1.3 * v / np.maximum(sp, 1e-9))[:, None]
    rng = np.random.default_rng(1); SZ = .5 * 1.2 * 1.1 / rng.uniform(8, 60, N); SZ[K == 2] *= .15; fd = 1 / 2000; FLY = fly(X, V, SZ, 2.5, fd, 20)
    np.savez(f'out/bl/dbl/m{kmh:.0f}{tag}.npz', X=np.array(OUT), dt=dt * ev, FLY=FLY, dtf=fd * 20, K=K, M=M, D=D, V=V.astype('f4')); sp = np.linalg.norm(V, axis=1); Z = X
    print(f'  torn {100 * M[D >= 1].sum() / M.sum():.0f} % of the mass; energy kept as motion {mom[-1] * 100:.0f} % (max {max(mom):.3f}); sideways spray p50/p95/max {np.percentile(np.hypot(V[:, 1], V[:, 2]), 50) / v:.2f}/{np.percentile(np.hypot(V[:, 1], V[:, 2]), 95) / v:.2f}/{np.hypot(V[:, 1], V[:, 2]).max() / v:.2f} of impact speed; back-bounce {-V[:, 0].min() / v:.2f}; thickness left {-np.percentile(X[:, 0], 5):.2f} m, spread y {np.ptp(np.percentile(X[:, 1], [3, 97])):.1f} z {np.percentile(X[:, 2], 97):.1f}; speed limit touched {lim / ns / M.sum() * 100:.4f} % of the mass per step; momentum check {(M * V[:, 0]).sum() / (M.sum() * v):.3f}; {time.time() - t0:.0f}s', flush=True)
