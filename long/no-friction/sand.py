# 30,000 grains of "sand" (big ones). First they settle into a pile WITH friction, then friction -> 0. Discrete-element method, numba.
import numpy as np, numba as nb, time, math
OUT = '/home/user/what-if-shorts/out/nf/'
@nb.njit(parallel=True, fastmath=True, cache=True)
def forces(X, V, W, R, head, nxt, cell, lo, n, F, Q, mu, k, c, g, kr):
    N = len(X)
    for i in nb.prange(N):
        fx = fy = 0.; fz = -g * R[i] ** 3; tx = ty = tz = 0.; m = R[i] ** 3
        ci = (int((X[i, 0] - lo[0]) / cell), int((X[i, 1] - lo[1]) / cell), int((X[i, 2] - lo[2]) / cell))
        def_ = 0
        d = R[i] - X[i, 2]
        if d > 0:   # floor
            fn = max(0., k * d - c * m * V[i, 2]); fz += fn; ux = V[i, 0] - W[i, 1] * R[i]; uy = V[i, 1] + W[i, 0] * R[i]; u = math.sqrt(ux * ux + uy * uy) + 1e-9; ft = min(mu * fn, .3 * c * m * u); fx -= ft * ux / u; fy -= ft * uy / u; ty += ft * ux / u * R[i]; tx -= ft * uy / u * R[i]
        for a in range(max(0, ci[0] - 1), min(n[0], ci[0] + 2)):
            for b in range(max(0, ci[1] - 1), min(n[1], ci[1] + 2)):
                for e in range(max(0, ci[2] - 1), min(n[2], ci[2] + 2)):
                    j = head[(a * n[1] + b) * n[2] + e]
                    while j >= 0:
                        if j != i:
                            x = X[i, 0] - X[j, 0]; y = X[i, 1] - X[j, 1]; z = X[i, 2] - X[j, 2]; q = x * x + y * y + z * z; s = R[i] + R[j]
                            if q < s * s and q > 1e-14:
                                q = math.sqrt(q); x /= q; y /= q; z /= q; vx = V[i, 0] - V[j, 0]; vy = V[i, 1] - V[j, 1]; vz = V[i, 2] - V[j, 2]; vn = vx * x + vy * y + vz * z; me = m * R[j] ** 3 / (m + R[j] ** 3) * 2; fn = max(0., k * (s - q) - c * me * vn)
                                wx = W[i, 0] * R[i] + W[j, 0] * R[j]; wy = W[i, 1] * R[i] + W[j, 1] * R[j]; wz = W[i, 2] * R[i] + W[j, 2] * R[j]
                                tx_ = vx - vn * x - (wy * z - wz * y); ty_ = vy - vn * y - (wz * x - wx * z); tz_ = vz - vn * z - (wx * y - wy * x); u = math.sqrt(tx_ ** 2 + ty_ ** 2 + tz_ ** 2) + 1e-9; ft = min(mu * fn, .5 * c * me * u) / u
                                fx += fn * x - ft * tx_; fy += fn * y - ft * ty_; fz += fn * z - ft * tz_; tx += R[i] * (y * ft * tz_ - z * ft * ty_); ty += R[i] * (z * ft * tx_ - x * ft * tz_); tz += R[i] * (x * ft * ty_ - y * ft * tx_)
                        j = nxt[j]
        F[i, 0] = fx / m; F[i, 1] = fy / m; F[i, 2] = fz / m; I = .4 * m * R[i] ** 2; w = math.sqrt(W[i, 0] ** 2 + W[i, 1] ** 2 + W[i, 2] ** 2) + 1e-9; Q[i, 0] = tx / I - kr * W[i, 0]; Q[i, 1] = ty / I - kr * W[i, 1]; Q[i, 2] = tz / I - kr * W[i, 2]
@nb.njit(cache=True)
def grid(X, head, nxt, cell, lo, n):
    head[:] = -1
    for i in range(len(X)):
        a = int((X[i, 0] - lo[0]) / cell); b = int((X[i, 1] - lo[1]) / cell); e = int((X[i, 2] - lo[2]) / cell); a = min(max(a, 0), n[0] - 1); b = min(max(b, 0), n[1] - 1); e = min(max(e, 0), n[2] - 1); h = (a * n[1] + b) * n[2] + e; nxt[i] = head[h]; head[h] = i
def run():
    g = np.random.default_rng(3); r0 = .034; H, RB = 1.75, 2.35; s = r0 * 2.02; P = [];
    for k in range(int(H / (s * .82))):
        z = r0 + k * s * .82; rr = RB * (1 - z / H) + .02; ax = np.arange(-RB, RB, s); a, b = np.meshgrid(ax + (k % 2) * s / 2, ax + (k % 2) * s / 2); q = np.hypot(a, b) < rr; P.append(np.stack([a[q], b[q], np.full(q.sum(), z)], 1))
    X = np.concatenate(P); X += g.normal(0, .002, X.shape); N = len(X); R = r0 * g.uniform(.86, 1.06, N); V = np.zeros_like(X); W = np.zeros_like(X); F = np.zeros_like(X); Q = np.zeros_like(X); cell = 2.13 * r0; LX = 15.; lo = np.array([-LX, -LX, -.2]); n = np.array([int(2 * LX / cell) + 1, int(2 * LX / cell) + 1, int(2.4 / cell) + 1]); head = np.empty(n.prod(), 'i4'); nxt = np.empty(N, 'i4'); G = 9.81; dt = 5e-4; k = 1.6e5 * r0 ** 3 * 1.; c = 55.; print('grains', N, flush=True); S = []; t0 = time.time(); hold = 1.0; T = 5.2; ns = int(T / dt)
    pre = 1400
    for i in range(pre): grid(X, head, nxt, cell, lo, n); forces(X, V, W, R, head, nxt, cell, lo, n, F, Q, 1.6, k, c, G, 60.); V += F * dt; V *= .996; W += Q * dt; X += V * dt
    print('settled: height', X[:, 2].max().round(2), 'speed', np.abs(V).max().round(3), round(time.time() - t0), flush=True); 
    for i in range(ns):
        on = i * dt < hold
        if i % 32 == 0: grid(X, head, nxt, cell, lo, n) if False else None
        if i % 21 == 0: S.append(X.astype('f4').copy())
        grid(X, head, nxt, cell, lo, n); forces(X, V, W, R, head, nxt, cell, lo, n, F, Q, 1.6 if on else 0., k, c, G, 60. if on else 0.); V += F * dt; W += Q * dt
        if on: V *= .997; W *= .99
        X += V * dt
        if i % 2000 == 0: print(round(i * dt, 2), 'height', np.percentile(X[:, 2], 99.9).round(2), 'reach', np.percentile(np.hypot(X[:, 0], X[:, 1]), 99).round(2), round(time.time() - t0), 's', flush=True)
        if time.time() - t0 > 900: break
    np.savez_compressed(OUT + 'sand.npz', X=np.array(S), R=R.astype('f4'), fps=1 / (21 * dt), off=hold); print('saved', len(S))
run()
