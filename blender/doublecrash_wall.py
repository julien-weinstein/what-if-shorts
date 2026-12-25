# Crashes 6-8 with a wall that can break: car as in doublecrash_mpm.py, reinforced concrete 2 m thick, 10 m wide, 5 m high, standing on the ground.  python doublecrash_wall.py KMH T_ms [h] -> out/bl/dbl/wKMH.npz
# Concrete: elastic, cracks at FT in tension or once sheared EPC, then behaves as rubble (friction only).  Thickness from the modified NDRC formula: the engine is stopped at 1,600 km/h and shot through at 3,200.
import sys, math, time, numpy as np, numba as nb; sys.path.insert(0, 'blender'); import doublecrash_mpm as D_; from doublecrash_mpm import fill, dens, fly, zero, PC, Y, EF, CS, RS
CC = 2000.; FT = 8e6; FC = 40e6; EPC = .01; RC = 2400.; TH, WI, HT = 2., 10., 5.
@nb.njit(fastmath=True)
def w3(f): return (.5 * (1.5 - f) ** 2, .75 - (f - 1) ** 2, .5 * (f - .5) ** 2)
@nb.njit(fastmath=True)
def p2g(X, V, C, S, R, JP, J, D, M, R0, K, g, o, h, dt):
    ih = 1 / h
    for p in range(len(X)):
        if D[p] >= 2: continue
        b0, b1, b2 = int((X[p, 0] - o[0]) * ih - .5), int((X[p, 1] - o[1]) * ih - .5), int((X[p, 2] - o[2]) * ih - .5); f0, f1, f2 = (X[p, 0] - o[0]) * ih - b0, (X[p, 1] - o[1]) * ih - b1, (X[p, 2] - o[2]) * ih - b2; a, b, c = w3(f0), w3(f1), w3(f2); tr = C[p, 0, 0] + C[p, 1, 1] + C[p, 2, 2]
        if K[p] < 5:
            rho = max(R[p], 1.); pr = CS * CS * (rho - JP[p])
            if pr > PC and JP[p] < RS: JP[p] = min(RS, rho - PC / CS ** 2); pr = CS * CS * (rho - JP[p])
            if pr < 0 and D[p] >= 1: pr = 0.
            if pr < -PC: pr = -PC
            if tr < 0 and rho > .5 * R0[p]: pr += rho * min(.5 * h * CS * -tr + h * h * tr * tr, .3 * CS * CS)
        else:
            rho = RC / J[p]; pr = RC * CC * CC * (1 / J[p] - 1)
            if pr < 0 and D[p] >= 1: pr = 0.
            if tr < 0 and J[p] < 1.02: pr += rho * min(.3 * h * CC * -tr + h * h * tr * tr, .1 * CC * CC)
        k = -dt * M[p] / rho * 4 * ih * ih; m = M[p]; a00, a11, a22 = k * (S[p, 0] - pr), k * (S[p, 1] - pr), k * (S[p, 2] - pr); a01, a02, a12 = k * S[p, 3], k * S[p, 4], k * S[p, 5]
        for i in range(3):
            for j in range(3):
                ab = a[i] * b[j]
                for l in range(3):
                    ww = ab * c[l]; d0, d1, d2 = (i - f0) * h, (j - f1) * h, (l - f2) * h; q = g[b0 + i, b1 + j, b2 + l]
                    q[1] += ww * (m * (V[p, 0] + C[p, 0, 0] * d0 + C[p, 0, 1] * d1 + C[p, 0, 2] * d2) + a00 * d0 + a01 * d1 + a02 * d2); q[2] += ww * (m * (V[p, 1] + C[p, 1, 0] * d0 + C[p, 1, 1] * d1 + C[p, 1, 2] * d2) + a01 * d0 + a11 * d1 + a12 * d2); q[3] += ww * (m * (V[p, 2] + C[p, 2, 0] * d0 + C[p, 2, 1] * d1 + C[p, 2, 2] * d2) + a02 * d0 + a12 * d1 + a22 * d2)
@nb.njit(fastmath=True)
def grid(g, o, h, dt, vm):
    hit = 0.
    for i in range(g.shape[0]):
        x = o[0] + i * h
        for j in range(g.shape[1]):
            for l in range(g.shape[2]):
                q = g[i, j, l]
                if q[0] <= 1e-6: q[1] = 0.; q[2] = 0.; q[3] = 0.; continue
                q[1] /= q[0]; q[2] /= q[0]; q[3] = q[3] / q[0] - 9.81 * dt; sp = math.sqrt(q[1] ** 2 + q[2] ** 2 + q[3] ** 2)
                if sp > vm: hit += q[0]; q[1] *= vm / sp; q[2] *= vm / sp; q[3] *= vm / sp
                if o[2] + l * h <= .02:
                    q[3] = max(0., q[3])
                    if 0 <= x <= TH: q[1] = 0.; q[2] = 0.      # foundation
    return hit
@nb.njit(fastmath=True)
def g2p1(p, X, V, C, S, R, JP, J, D, EP, M, R0, K, g, o, h, dt):
    ih = 1 / h; b0, b1, b2 = int((X[p, 0] - o[0]) * ih - .5), int((X[p, 1] - o[1]) * ih - .5), int((X[p, 2] - o[2]) * ih - .5); f0, f1, f2 = (X[p, 0] - o[0]) * ih - b0, (X[p, 1] - o[1]) * ih - b1, (X[p, 2] - o[2]) * ih - b2; a_, b_, c_ = w3(f0), w3(f1), w3(f2); v = np.zeros(3); c = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            for l in range(3):
                ww = a_[i] * b_[j] * c_[l]; q = g[b0 + i, b1 + j, b2 + l]; d = ((i - f0) * h, (j - f1) * h, (l - f2) * h)
                for r in range(3):
                    z = ww * q[1 + r]; v[r] += z
                    for s in range(3): c[r, s] += z * d[s]
    c *= 4 * ih * ih; V[p] = v; C[p] = c; X[p, 0] += dt * v[0]; X[p, 1] += dt * v[1]; X[p, 2] = max(.01, X[p, 2] + dt * v[2]); tr = c[0, 0] + c[1, 1] + c[2, 2]; con = K[p] >= 5
    if con: J[p] = min(3., max(.7, J[p] * (1 + dt * tr)))
    elif D[p] >= 1: return
    rs = RC * CC * CC if con else R0[p] * CS * CS; mu = .45 * rs; pr = RC * CC * CC * (1 / J[p] - 1) if con else 0.
    e0, e1, e2 = c[0, 0] - tr / 3, c[1, 1] - tr / 3, c[2, 2] - tr / 3; e3, e4, e5 = .5 * (c[0, 1] + c[1, 0]), .5 * (c[0, 2] + c[2, 0]), .5 * (c[1, 2] + c[2, 1]); o1, o2, o3 = .5 * (c[0, 1] - c[1, 0]), .5 * (c[0, 2] - c[2, 0]), .5 * (c[1, 2] - c[2, 1]); s0, s1, s2, s3, s4, s5 = S[p]
    r = (2 * (o1 * s3 + o2 * s4), 2 * (-o1 * s3 + o3 * s5), -2 * (o2 * s4 + o3 * s5), o1 * (s1 - s0) + o2 * s5 + o3 * s4, o1 * s5 - o3 * s3 + o2 * (s2 - s0), -o1 * s4 - o2 * s3 + o3 * (s2 - s1)); de = (e0, e1, e2, e3, e4, e5)
    for i in range(6): S[p, i] += dt * (2 * mu * de[i] + r[i])
    vm = math.sqrt(1.5 * (S[p, 0] ** 2 + S[p, 1] ** 2 + S[p, 2] ** 2 + 2 * (S[p, 3] ** 2 + S[p, 4] ** 2 + S[p, 5] ** 2))) + 1e-9
    if con: y = min(3e8, max(0., pr)) * 1.1 if D[p] >= 1 else min(3e8, FC * .5 + 1.4 * max(0., pr))
    else: y = Y
    if vm > y: EP[p] += (vm - y) / (3 * mu); S[p] *= y / vm
    if con:
        if D[p] < 1 and (EP[p] > EPC or -pr > FT): D[p] = 1
    elif EP[p] > EF or R[p] < .5 * JP[p]: D[p] = 1; S[p] = 0.
@nb.njit(parallel=True, fastmath=True)
def g2p(X, V, C, S, R, JP, J, D, EP, M, R0, K, g, o, h, dt):
    for p in nb.prange(len(X)):
        if D[p] < 2: g2p1(p, X, V, C, S, R, JP, J, D, EP, M, R0, K, g, o, h, dt)
if __name__ == '__main__':
    t0 = time.time(); kmh = float(sys.argv[1]); v = kmh / 3.6; Tm = float(sys.argv[2]) / 1e3; h = float(sys.argv[3]) if len(sys.argv) > 3 else .15
    c, F, X, M, V0, K = fill(h * .7); M *= 1350 / M.sum(); X[:, 0] -= X[:, 0].max() + .05; nc = len(X); q = h / 2; W = np.stack(np.meshgrid(np.arange(q / 2, TH, q), np.arange(-WI / 2 + q / 2, WI / 2, q), np.arange(q / 2, HT, q), indexing='ij'), -1).reshape(-1, 3); mw = RC * TH * WI * HT / len(W)
    X = np.concatenate([X, W]); M = np.concatenate([M, np.full(len(W), mw)]); K = np.concatenate([K, np.full(len(W), 5)]); N = len(X); V = np.zeros((N, 3)); V[:nc, 0] = v; C = np.zeros((N, 3, 3)); S = np.zeros((N, 6)); J = np.ones(N); D = np.zeros(N, int); EP = np.zeros(N); R = np.ones(N); R0 = np.ones(N)
    o = np.array([-6 // h * h, -9 // h * h, -3 * h]); g = np.zeros((int(17 / h), int(18 / h), int(10 / h), 4)); o[0] = -40 * h if h == .15 else o[0]; dt = .22 * h / (CC * 1.55 + v); ns = int(Tm / dt); ev = max(1, ns // 150); OUT = []; en = []; lim = 0.
    dens(X, D, M, R0, g, o, h); R0[nc:] = RC; JP = R0.copy(); E0 = .5 * (M * (V ** 2).sum(1)).sum(); print(f'{kmh:.0f}: car bits {nc}, wall bits {N - nc} ({M[nc:].sum() / 1e3:.0f} t), {ns} steps', flush=True)
    for s in range(ns):
        if s % ev == 0: OUT.append(X.astype('f4')); en.append(.5 * (M * (V ** 2).sum(1)).sum() / E0)
        zero(g); dens(X, D, M, R, g, o, h); p2g(X, V, C, S, R, JP, J, D, M, R0, K, g, o, h, dt); lim += grid(g, o, h, dt, 1.3 * v); g2p(X, V, C, S, R, JP, J, D, EP, M, R0, K, g, o, h, dt); z = D == 2; X[z] += V[z] * dt
        if s == 60: print(f'  {(time.time() - t0) / 60 * ns / 60:.1f} min expected', flush=True)
    np.savez(f'out/bl/dbl/w{kmh:.0f}.npz', X=np.array(OUT), dt=dt * ev, K=K, M=M, D=D, V=V.astype('f4'), nc=nc); w = K == 5; mv = np.linalg.norm(V, axis=1) > 3; thr = w & (V[:, 0] > 5); back = w & (V[:, 0] < -5); th = np.array([(w & (abs(X[:, 1]) < .5) & (abs(X[:, 2] - .7) < .4) & (D < 1)).sum()])
    print(f'  energy max {max(en):.3f} end {en[-1]:.3f}; wall cracked {100 * M[w & (D >= 1)].sum() / M[w].sum():.0f} %, thrown out the back {M[thr].sum() / 1e3:.1f} t at {np.median(V[thr, 0]) if thr.any() else 0:.0f} m/s (fastest 1 % {np.percentile(V[thr, 0], 99) if thr.any() else 0:.0f}), thrown back at the road {M[back].sum() / 1e3:.1f} t; car bits past the back face {100 * (X[:nc, 0] > TH).mean():.0f} %, deepest {np.percentile(X[:nc, 0], 98):.2f} m; momentum {(M * V[:, 0]).sum() / (1350 * v):.2f}; limit {lim / ns / M.sum() * 100:.4f} %; {time.time() - t0:.0f}s', flush=True)
