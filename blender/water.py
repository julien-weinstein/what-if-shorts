# Water balloons at any size: a 3D free-surface water solver (particles + grid, FLIP, incompressible) wrapped in a stretched rubber skin that squeezes the water and rips.
# Used by balloon_sim.py.  SI units, z up, floor at z = 0.  `python3 blender/water.py test` runs the known cases (free fall, dam break front speed, balloon at rest).
import numpy as np, math, time, sys, os
from numba import njit, prange, set_num_threads, set_parallel_chunksize
from scipy import ndimage as nd
RHO = 1000.; fm = dict(fastmath=True, cache=True)
@njit(parallel=True, **fm)
def zero(a):
    for i in prange(a.shape[0]): a[i] = 0
@njit(**fm)
def order(X, lo, h, nx):      # particles sorted by x slab, so that slabs can be filled in parallel
    n = len(X); c = np.zeros(nx + 1, np.int64); k = np.empty(n, np.int32)
    for p in range(n): i = int((X[p, 0] - lo[0]) / h); i = min(max(i, 0), nx - 1); k[p] = i; c[i + 1] += 1
    for i in range(nx): c[i + 1] += c[i]
    s = c.copy(); o = np.empty(n, np.int64)
    for p in range(n): o[s[k[p]]] = p; s[k[p]] += 1
    return o, c
@njit(parallel=True, **fm)
def take(A, o):
    B = np.empty_like(A)
    for p in prange(len(o)): B[p] = A[o[p]]
    return B
@njit(parallel=True, **fm)
def p2g(X, V, c, lo, h, U, M, cnt):
    nx, ny, nz = cnt.shape; B = 4; nb = (nx + B - 1) // B
    for col in range(2):
        for b in prange((nb + 1 - col) // 2):
            q = 2 * b + col
            for p in range(c[q * B], c[min(nx, (q + 1) * B)]):
                gx, gy, gz = (X[p, 0] - lo[0]) / h, (X[p, 1] - lo[1]) / h, (X[p, 2] - lo[2]) / h; cnt[int(gx), int(gy), int(gz)] += 1
                for a in range(3):
                    x, y, z = gx - (0. if a == 0 else .5), gy - (0. if a == 1 else .5), gz - (0. if a == 2 else .5); i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); fx, fy, fz = x - i, y - j, z - k
                    for di in range(2):
                        for dj in range(2):
                            for dk in range(2):
                                ii, jj, kk = max(i + di, 0), max(j + dj, 0), max(k + dk, 0); w = (fx if di else 1 - fx) * (fy if dj else 1 - fy) * (fz if dk else 1 - fz); M[a, ii, jj, kk] += w; U[a, ii, jj, kk] += w * V[p, a]
@njit(parallel=True, **fm)
def norm(U, M, U0, g, dt, i0, i1):
    for i in prange(i0, i1):
        for a in range(3):
            for j in range(U.shape[2]):
                for k in range(U.shape[3]):
                    m = M[a, i, j, k]
                    if m > 0: u = U[a, i, j, k] / m; U0[a, i, j, k] = u; U[a, i, j, k] = u - (g * dt if a == 2 else 0.)
                    else: U0[a, i, j, k] = 0.
@njit(**fm)
def cells(cnt, solid, ID, i0, i1):      # list of water cells
    n = 0; nx, ny, nz = cnt.shape
    for i in range(i0, i1):
        for j in range(ny):
            for k in range(nz):
                if cnt[i, j, k] > 0 and not solid[i, j, k]: n += 1
    L = np.empty((n, 3), np.int32); n = 0
    for i in range(i0, i1):
        for j in range(ny):
            for k in range(nz):
                if cnt[i, j, k] > 0 and not solid[i, j, k]: L[n, 0] = i; L[n, 1] = j; L[n, 2] = k; ID[i, j, k] = n; n += 1
    return L
@njit(**fm)
def outer(PA, PW, i, j, k, ii, jj, kk):      # what the rubber presses with on this bit of surface
    if PW.shape[0] < 2: return 0.
    w = PW[ii, jj, kk] + PW[i, j, k]; return (PA[ii, jj, kk] + PA[i, j, k]) / w if w > 0 else 0.
@njit(parallel=True, **fm)
def system(L, ID, cnt, solid, SV, U, h, dt, PA, PW):
    n = len(L); N = np.full((n, 6), -1, np.int32); D = np.zeros(n, np.float32); R = np.zeros(n, np.float32); nx, ny, nz = cnt.shape
    for q in prange(n):
        i, j, k = L[q]; r = 0.; d = 0
        for a in range(3):
            for s in range(2):
                ii, jj, kk = i + (2 * s - 1) * (a == 0), j + (2 * s - 1) * (a == 1), k + (2 * s - 1) * (a == 2); f0, f1, f2 = i + s * (a == 0), j + s * (a == 1), k + s * (a == 2)
                out = ii < 0 or jj < 0 or ii >= nx or jj >= ny or kk >= nz
                if kk < 0 and SV[0, 0, 0, 0] < 9e8: U[a, f0, f1, f2] = 0.; continue
                out = out or kk < 0
                if not out and solid[ii, jj, kk]: U[a, f0, f1, f2] = SV[a, ii, jj, kk] if SV.shape[1] > 1 else 0.
                else:
                    d += 1
                    if not out:
                        N[q, 2 * a + s] = ID[ii, jj, kk]
                        if ID[ii, jj, kk] < 0: r += outer(PA, PW, i, j, k, ii, jj, kk) * dt / (1000. * h)
                r -= (2 * s - 1) * U[a, f0, f1, f2]
        c = cnt[i, j, k] / 8.
        if PW.shape[0] > 1:      # keeps the volume right (inside the skin both ways: averaged over the cell and its neighbours)
            m = 1; t = c
            for z in range(6):
                if N[q, z] >= 0: u = L[N[q, z]]; t += cnt[u[0], u[1], u[2]] / 8.; m += 1
            if m == 7: t /= 7; r += max(-.25, min(.5, t - 1.)) * .10 * h / dt
            elif c > 1.05: r += min(.5, c - 1.05) * .10 * h / dt
        elif c > 1.05: r += min(.5, c - 1.05) * .12 * h / dt
        D[q] = d; R[q] = r
    return N, D, R
@njit(**fm)
def row(N, D, p, q):
    s = D[q] * p[q]
    for m in range(6):
        if N[q, m] >= 0: s -= p[N[q, m]]
    return s
@njit(parallel=True, **fm)
def dot(a, b):
    s = 0.
    for q in prange(len(a)): s += a[q] * b[q]
    return s
@njit(parallel=True, **fm)
def mul(N, D, p, o):
    for q in prange(len(D)): o[q] = row(N, D, p, q)
@njit(parallel=True, **fm)
def upd(x, r, z, p, Ap, I, a):
    for q in prange(len(x)): x[q] += a * p[q]; r[q] -= a * Ap[q]; z[q] = r[q] * I[q]
@njit(parallel=True, **fm)
def dire(p, z, be):
    for q in prange(len(p)): p[q] = z[q] + be * p[q]
def cg(N, D, R, x, tol, maxit):
    I = np.where(D > 0, 1 / np.maximum(D, 1), 0).astype('f4'); Ap = np.empty_like(D); mul(N, D, x, Ap); r = (R - Ap) * (D > 0); z = r * I; p = z.copy(); rz = dot(r, z); b2 = dot(R * (D > 0), R * I) + 1e-30; it = 0
    while it < maxit and rz > tol * tol * b2: mul(N, D, p, Ap); upd(x, r, z, p, Ap, I, np.float32(rz / (dot(p, Ap) + 1e-30))); rn = dot(r, z); dire(p, z, np.float32(rn / rz)); rz = rn; it += 1
    return it, math.sqrt(rz / b2)
@njit(parallel=True, **fm)
def project(L, ID, solid, U, x, PA, PW, kp, opened):      # subtract the pressure gradient; every face is written once (its upper cell owns it, or its lower cell if the upper one is not water)
    nx, ny, nz = ID.shape
    for q in prange(len(L)):
        i, j, k = L[q]
        for a in range(3):
            ii, jj, kk = i - (a == 0), j - (a == 1), k - (a == 2)
            if kk < 0:
                if opened: U[a, i, j, k] -= x[q]
            elif not (ii >= 0 and jj >= 0 and solid[ii, jj, kk]): m = ID[ii, jj, kk] if ii >= 0 and jj >= 0 else -1; U[a, i, j, k] -= x[q] - (x[m] if m >= 0 else outer(PA, PW, i, j, k, ii, jj, kk) * kp if ii >= 0 and jj >= 0 else 0.)
            ii, jj, kk = i + (a == 0), j + (a == 1), k + (a == 2)
            if ii >= nx or jj >= ny or kk >= nz or (ID[ii, jj, kk] < 0 and not solid[ii, jj, kk]): U[a, ii, jj, kk] += x[q] - (outer(PA, PW, i, j, k, ii, jj, kk) * kp if ii < nx and jj < ny and kk < nz else 0.)
@njit(**fm)
def samp(U, M, lo, h, x0, x1, x2, out):      # velocity from the faces that carry water; returns the share of them
    s = 0.
    for a in range(3):
        x, y, z = (x0 - lo[0]) / h - (0. if a == 0 else .5), (x1 - lo[1]) / h - (0. if a == 1 else .5), (x2 - lo[2]) / h - (0. if a == 2 else .5); i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); fx, fy, fz = x - i, y - j, z - k; v = 0.; ww = 0.
        if i < 0 or j < 0 or k < -1 or i + 1 >= U.shape[1] or j + 1 >= U.shape[2] or k + 1 >= U.shape[3]: out[a] = 0.; continue
        for di in range(2):
            for dj in range(2):
                for dk in range(2):
                    kk = max(k + dk, 0)
                    if M[a, i + di, j + dj, kk] > 0: w = (fx if di else 1 - fx) * (fy if dj else 1 - fy) * (fz if dk else 1 - fz); v += w * U[a, i + di, j + dj, kk]; ww += w
        out[a] = v / ww if ww > 1e-6 else 0.; s += ww / 3
    return s
@njit(**fm)
def sd(S, lo, h, x, y, z, n):      # distance to the solid (negative inside) and its normal
    gx, gy, gz = (x - lo[0]) / h - .5, (y - lo[1]) / h - .5, (z - lo[2]) / h - .5; i, j, k = int(gx), int(gy), int(gz)
    if gz < -2: return 9e9
    if gx < 1 or gy < 1 or i + 2 >= S.shape[0] or j + 2 >= S.shape[1] or k + 2 >= S.shape[2]: return 9e9
    if gz < 0: gz = 0.; k = 0
    fx, fy, fz = gx - i, gy - j, gz - k; d = 0.; n[0] = n[1] = n[2] = 0.
    for a in range(2):
        for b in range(2):
            for c in range(2): s = S[i + a, j + b, k + c]; wa, wb, wc = fx if a else 1 - fx, fy if b else 1 - fy, fz if c else 1 - fz; d += s * wa * wb * wc; n[0] += (2 * a - 1) * wb * wc * s; n[1] += (2 * b - 1) * wa * wc * s; n[2] += (2 * c - 1) * wa * wb * s
    l = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) + 1e-9; n[0] /= l; n[1] /= l; n[2] /= l; return d
@njit(parallel=True, **fm)
def g2p(X, V, W, U, U0, M, S, lo, hi, h, dt, flip, g, T, drag, PW, NC, opened):
    keep = np.ones(len(X), np.bool_)
    for p in prange(len(X)):
        a = np.zeros(3); b = np.zeros(3); n = np.zeros(3); samp(U, M, lo, h, X[p, 0], X[p, 1], X[p, 2], a); samp(U0, M, lo, h, X[p, 0], X[p, 1], X[p, 2], b); q = np.zeros(3); dv = 0.
        for c in range(3): q[c] = a[c] + flip * (V[p, c] - b[c]); dv += (V[p, c] - b[c]) ** 2
        if drag > 0: s = math.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2); e = 1 / (1 + drag * s * dt) if W[p, 1] > .5 else 1.; q[0] *= e; q[1] *= e; q[2] *= e
        m = np.zeros(3); w = samp(U, M, lo, h, X[p, 0] + .5 * dt * a[0], X[p, 1] + .5 * dt * a[1], X[p, 2] + .5 * dt * a[2], m)
        if w < .35: m[0], m[1], m[2] = a[0], a[1], a[2]
        lone = 1. if w < .75 else 0.; W[p, 1] += (lone - W[p, 1]) * min(1., dt / T * 8)
        for c in range(3): V[p, c] = q[c]; X[p, c] += dt * (q[c] if W[p, 1] > .7 else m[c])
        W[p, 0] += dt / T * (2.2 * min(1., math.sqrt(dv) / (.10 * math.sqrt(g * T * T * g) + 1e-9)) * (1 - W[p, 0]) - .22 * W[p, 0])      # foam: made where neighbouring water disagrees, fades slowly
        if PW.shape[0] > 1:      # the skin holds the water in
            i, j, k = int((X[p, 0] - lo[0]) / h), int((X[p, 1] - lo[1]) / h), int((X[p, 2] - lo[2]) / h)
            if 0 <= i < PW.shape[0] and 0 <= j < PW.shape[1] and 0 <= k < PW.shape[2] and PW[i, j, k] > 2.:
                w = PW[i, j, k]; e = 0.; nn = 0.; vr = 0.
                for c in range(3): q[c] = NC[i, j, k, c] / w; nn += q[c] ** 2
                nn = math.sqrt(nn)
                if nn > .5:
                    for c in range(3): e += q[c] * (X[p, c] - lo[c]); vr += q[c] / nn * (V[p, c] - NC[i, j, k, 3 + c] / w)
                    e = (e - NC[i, j, k, 6] / w) / nn + .3 * h
                    if e > 0:
                        for c in range(3): X[p, c] -= min(e, .5 * h) * q[c] / nn; V[p, c] -= max(vr, 0.) * q[c] / nn
        d = sd(S, lo, h, X[p, 0], X[p, 1], X[p, 2], n) - .1 * h
        if d < 0 and d > -1e8:
            vn = V[p, 0] * n[0] + V[p, 1] * n[1] + V[p, 2] * n[2]
            for c in range(3): X[p, c] -= d * n[c]; V[p, c] -= min(vn, 0.) * n[c]
        if opened:
            if X[p, 2] < lo[2] + 3 * h: keep[p] = False
        elif X[p, 2] < .05 * h: X[p, 2] = .05 * h * (1 + .5 * ((p * 7919) % 97) / 97); V[p, 2] = max(V[p, 2], 0.)
        if not (lo[0] + 3 * h < X[p, 0] < hi[0] - 3 * h and lo[1] + 3 * h < X[p, 1] < hi[1] - 3 * h and X[p, 2] < hi[2] - 3 * h): keep[p] = False
    return keep
# ---- the rubber
def icosphere(n):
    t = (1 + 5 ** .5) / 2; V = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float); V /= np.linalg.norm(V[0]); F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(n):
        e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(3, -1) + len(V); m = V[u].mean(1); m /= np.linalg.norm(m, axis=1)[:, None]; V = np.concatenate([V, m]); a, b, c = inv; F = np.concatenate([np.stack(q, 1) for q in ((F[:, 0], a, c), (F[:, 1], b, a), (F[:, 2], c, b), (a, b, c))])
    return V, F
def topo(F): e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, inv, = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(-1); o = np.argsort(inv, kind='stable'); f = np.tile(np.arange(len(F)), 3)[o].reshape(-1, 2); return u, f
@njit(**fm)
def skin(B, BV, F, ok, E, EF, L0, eo, lim, T0, lam0, ms, ar, U, M, S, lo, h, dt, ns, pm, g, t, hole, spread, PA, PW, sm, NC):
    n = len(B); f = np.zeros((n, 3)); N = np.zeros((n, 3)); w3 = np.zeros(3); no = np.zeros(3); dq = dt / ns; g0 = lam0 - 1 / lam0 ** 2; P = np.zeros((n, 3)); on = np.zeros(n); pv = np.zeros(n); Av = np.zeros(n)
    for v in range(n):
        s = samp(U, M, lo, h, B[v, 0], B[v, 1], B[v, 2], w3); on[v] = s
        P[v] = w3
    for q in range(ns):
        f[:] = 0; N[:] = 0
        for i in range(len(F)):
            if ok[i]:
                a, b, c = F[i]; x1, y1, z1 = B[b, 0] - B[a, 0], B[b, 1] - B[a, 1], B[b, 2] - B[a, 2]; x2, y2, z2 = B[c, 0] - B[a, 0], B[c, 1] - B[a, 1], B[c, 2] - B[a, 2]; nx, ny, nz = y1 * z2 - z1 * y2, z1 * x2 - x1 * z2, x1 * y2 - y1 * x2
                for v in (a, b, c): N[v, 0] += nx; N[v, 1] += ny; N[v, 2] += nz
        for e in range(len(E)):
            if not eo[e]: continue
            a, b = E[e]; d0, d1, d2 = B[b, 0] - B[a, 0], B[b, 1] - B[a, 1], B[b, 2] - B[a, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-12; la = l / L0[e]
            if la > lim[e] or (t > hole and spread[e] < (t - hole)):
                eo[e] = False
                for m in range(2):
                    if EF[e, m] >= 0: ok[EF[e, m]] = False
                continue
            k = T0 * .577 * L0[e] * lam0 * (la - 1 / (la * la)) / g0 if la > 1 else -.02 * T0 * L0[e] * (1 - la); k /= l
            # slight damping along the edge
            vr = ((BV[b, 0] - BV[a, 0]) * d0 + (BV[b, 1] - BV[a, 1]) * d1 + (BV[b, 2] - BV[a, 2]) * d2) / (l * l); k += .15 * ms * ar / dq * .06 * vr
            f[a, 0] += k * d0; f[a, 1] += k * d1; f[a, 2] += k * d2; f[b, 0] -= k * d0; f[b, 1] -= k * d1; f[b, 2] -= k * d2
        for v in range(n):
            l = math.sqrt(N[v, 0] ** 2 + N[v, 1] ** 2 + N[v, 2] ** 2); mv = ms * ar
            if l > 0 and on[v] > .3:      # lying on the water: slides freely along it, moves with it in and out, and presses on it
                nx, ny, nz = N[v] / l; fn = f[v, 0] * nx + f[v, 1] * ny + f[v, 2] * nz; vn = BV[v, 0] * nx + BV[v, 1] * ny + BV[v, 2] * nz; pn = P[v, 0] * nx + P[v, 1] * ny + P[v, 2] * nz
                for c in range(3): c_ = (nx, ny, nz)[c]; BV[v, c] += (f[v, c] - fn * c_) / mv * dq + (pn - vn) * c_; fr = .5 * dq * math.sqrt(T0 / ms) / h * .12; BV[v, c] += fr * (P[v, c] - BV[v, c])
                pv[v] -= fn / ns; Av[v] = l / 6
            else:
                for c in range(3): BV[v, c] += f[v, c] / mv * dq
                BV[v, 2] -= g * dq
                sp = math.sqrt(BV[v, 0] ** 2 + BV[v, 1] ** 2 + BV[v, 2] ** 2); k = 1 / (1 + .6 * sp / ms * dq); BV[v] *= k
            for c in range(3): B[v, c] += BV[v, c] * dq
            d = sd(S, lo, h, B[v, 0], B[v, 1], B[v, 2], no) - .35 * h
            if d < 0 and d > -1e8:
                vn = BV[v, 0] * no[0] + BV[v, 1] * no[1] + BV[v, 2] * no[2]
                for c in range(3): B[v, c] -= d * no[c]; BV[v, c] = (BV[v, c] - min(vn, 0.) * no[c]) * .97
            if lo[2] == 0 and B[v, 2] < .1 * h: B[v, 2] = .1 * h; BV[v, 2] = max(BV[v, 2], 0.); BV[v, 0] *= .9; BV[v, 1] *= .9
    d1 = np.zeros(n); d2 = np.zeros(n)
    for it in range(sm):      # spread each point's push over its neighbourhood (about 3 cells)
        d1[:] = pv; d2[:] = Av
        for e in range(len(E)):
            if eo[e]: a, b = E[e]; d1[a] += pv[b]; d1[b] += pv[a]; d2[a] += Av[b]; d2[b] += Av[a]
        for v in range(n): pv[v] = d1[v] / 7; Av[v] = d2[v] / 7
    for v in range(n):
        if Av[v] <= 0: continue
        i, j, k = int((B[v, 0] - lo[0]) / h), int((B[v, 1] - lo[1]) / h), int((B[v, 2] - lo[2]) / h); q = min(max(pv[v] / Av[v], 0.), 8 * T0 * 3.5 / math.sqrt(n * ar))
        for di in range(-1, 2):
            for dj in range(-1, 2):
                for dk in range(-1, 2):
                    ii, jj, kk = i + di, j + dj, k + dk
                    if 0 <= ii < PA.shape[0] and 0 <= jj < PA.shape[1] and 0 <= kk < PA.shape[2]:
                        w = 1. / (1 + di * di + dj * dj + dk * dk); PA[ii, jj, kk] += w * q; PW[ii, jj, kk] += w
                        l = math.sqrt(N[v, 0] ** 2 + N[v, 1] ** 2 + N[v, 2] ** 2) + 1e-30
                        for c in range(3): NC[ii, jj, kk, c] += w * N[v, c] / l; NC[ii, jj, kk, 3 + c] += w * BV[v, c]
                        NC[ii, jj, kk, 6] += w * (N[v, 0] * (B[v, 0] - lo[0]) + N[v, 1] * (B[v, 1] - lo[1]) + N[v, 2] * (B[v, 2] - lo[2])) / l
class Sim:
    def __init__(s, lo, hi, h, solid=None, g=9.81, flip=.97, T=None, drag=0., tol=2e-3, open_=False):  # dg = tiny extra stiffness that keeps the pressure solve stable
        s.dg = 1.0006
        s.lo = np.array(lo, 'f8'); n = np.ceil((np.array(hi) - s.lo) / h).astype(int); s.n = tuple(n); s.hi = s.lo + n * h; s.h = h; s.g = g; s.flip = flip; s.T = T or math.sqrt(1 / g); s.drag = drag; s.tol = tol; s.U = np.zeros((3, *(n + 1)), 'f4'); s.U0 = np.zeros_like(s.U); s.M = np.zeros_like(s.U); s.cnt = np.zeros(s.n, 'i4'); s.ID = np.full(s.n, -1, 'i4'); s.PR = np.zeros(s.n, 'f4'); s.SV = np.zeros((3, 1, 1, 1), 'f4'); s.open = open_; s.SV += 1e9 * open_; s.PA = s.PW = np.zeros((1, 1, 1), 'f4'); s.NC = np.zeros((1, 1, 1, 7), 'f4'); s.X = np.zeros((0, 3), 'f4'); s.V = np.zeros((0, 3), 'f4'); s.W = np.zeros((0, 2), 'f4'); s.t = 0.; s.sh = None; s.shn = 8; s.kc = float(os.environ.get('KC', .6)); s.B = None; s.L = None; s.setsolid(np.zeros(s.n, bool) if solid is None else solid(*s.mid()))
    def mid(s): return np.meshgrid(*[s.lo[a] + (np.arange(s.n[a]) + .5) * s.h for a in range(3)], indexing='ij', sparse=True)
    def setsolid(s, m):
        s.solid = np.broadcast_to(m, s.n).astype('u1').copy(); s.S = np.full(s.n, 9e9, 'f4')
        if s.solid.any(): b = nd.find_objects(s.solid)[0]; b = tuple(slice(max(0, q.start - 6), q.stop + 6) for q in b); m = np.pad(s.solid[b], ((0, 0), (0, 0), (1, 0)), mode='edge'); s.S[b] = ((nd.distance_transform_edt(m == 0) - .5 * (m == 0)) - (nd.distance_transform_edt(m) - .5 * (m > 0))).astype('f4')[..., 1:] * s.h
    def ball(s, c, r, v=(0, 0, 0), seed=0): s.fill(lambda x, y, z: (x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2 < r * r, np.array(c) - r, np.array(c) + r, v, seed)
    def fill(s, f, a, b, v=(0, 0, 0), seed=0):      # 8 particles per cell, jittered
        g = np.random.default_rng(seed); q = s.h / 2; i0 = np.floor((np.array(a) - s.lo) / q).astype(int); i1 = np.ceil((np.array(b) - s.lo) / q).astype(int)
        for i in range(i0[0], i1[0], 16): P = np.stack(np.meshgrid(np.arange(i, min(i + 16, i1[0])), np.arange(i0[1], i1[1]), np.arange(i0[2], i1[2]), indexing='ij'), -1).reshape(-1, 3); P = s.lo + (P + .5 + g.uniform(-.35, .35, P.shape)) * q; P = P[f(P[:, 0], P[:, 1], P[:, 2])]; s.X = np.concatenate([s.X, P.astype('f4')])
        s.V = np.tile(np.array(v, 'f4'), (len(s.X), 1)); s.W = np.zeros((len(s.X), 2), 'f4')
    def rubber(s, c, r, v, T0, ms, lim, lam0=2.4, sub=6, seed=0, hole=1e9, at=(0, 0, -1), rate=1.):      # T0 tension N/m at the start, ms kg/m2, lim = stretch at which it rips
        P, F = icosphere(sub); g = np.random.default_rng(seed); E, EF = topo(F); s.F = F; s.E = E; s.EF = EF; s.B = np.array(c) + P * r; s.BV = np.tile(np.array(v, float), (len(P), 1)); s.L0 = np.linalg.norm(s.B[E[:, 0]] - s.B[E[:, 1]], axis=1) / lam0
        for _ in range(600):      # let the tension even out before the drop
            d = P[E[:, 1]] - P[E[:, 0]]; l = np.linalg.norm(d, axis=1); q = l * r / s.L0; k = ((q - 1 / q ** 2) / l * s.L0 / s.L0.mean() * .05 * l.mean())[:, None] * d; f_ = np.stack([np.bincount(E[:, 0], k[:, a], len(P)) - np.bincount(E[:, 1], k[:, a], len(P)) for a in range(3)], 1); P = P + f_; P /= np.linalg.norm(P, axis=1)[:, None]
        s.B = np.array(c) + P * r; q = np.linalg.norm(s.B[E[:, 0]] - s.B[E[:, 1]], axis=1) / s.L0; print('skin stretch', np.percentile(q, [0, 50, 100]).round(2)); s.bok = np.ones(len(F), bool); s.eo = np.ones(len(E), bool); m = P[E].mean(1); f = sum(np.sin(m @ (g.normal(0, 1, 3) * k) + g.uniform(0, 6)) / k ** .5 for k in (3, 5, 8, 13, 21) for _ in range(3)); s.lim = lim * np.clip(1 + .10 * f / f.std() + .06 * g.normal(0, 1, len(E)), .88, 1.4); s.PA = np.zeros(s.n, 'f4'); s.PW = np.zeros(s.n, 'f4'); s.NC = np.zeros((*s.n, 7), 'f4'); s.bp = (T0, lam0, ms, 4 * np.pi * r * r / len(P)); s.hole = hole; s.sp = np.full(len(E), 1e9); d = np.arccos(np.clip(m @ (np.array(at) / np.linalg.norm(at)), -1, 1)) * r; s.sp[d < .12 * r] = 0.; s.dlen = s.L0.min() * lam0
    def step(s, dt):
        X, h = s.X, s.h; o, c = order(X, s.lo, h, s.n[0]); s.X, s.V, s.W = take(X, o), take(s.V, o), take(s.W, o); i0 = max(0, int((s.X[:, 0].min() - s.lo[0]) / h) - 2); i1 = min(s.n[0], int((s.X[:, 0].max() - s.lo[0]) / h) + 4); [(zero(a[:, i0:i1 + 1].swapaxes(0, 1))) for a in (s.U, s.M)]; zero(s.cnt)
        if s.L is not None: s.PR[s.L[:, 0], s.L[:, 1], s.L[:, 2]] = s.x; s.ID[s.L[:, 0], s.L[:, 1], s.L[:, 2]] = -1
        p2g(s.X, s.V, c, s.lo, h, s.U, s.M, s.cnt); norm(s.U, s.M, s.U0, s.g, dt, i0, i1 + 1)
        if s.sh is not None: s.sh.step(s, dt, s.shn)
        s.L = cells(s.cnt, s.solid, s.ID, i0, i1); N, D, R = system(s.L, s.ID, s.cnt, s.solid, s.SV, s.U, h, dt, s.PA, s.PW); s.x = s.PR[s.L[:, 0], s.L[:, 1], s.L[:, 2]].copy(); s.PR[s.L[:, 0], s.L[:, 1], s.L[:, 2]] = 0; D = D * np.float32(s.dg) if s.solid.any() else D; s.it, s.err = cg(N, D, R, s.x, s.tol, 400); project(s.L, s.ID, s.solid, s.U, s.x, s.PA, s.PW, dt / (1000. * h), s.open); s.dt = dt
        if s.B is not None: zero(s.PA); zero(s.PW); zero(s.NC); T0, l0, ms, ar = s.bp; ns = max(2, int(math.ceil(dt * 2.2 * math.sqrt(T0 * 2 / ms) / s.dlen))); skin(s.B, s.BV, s.F, s.bok, s.E, s.EF, s.L0, s.eo, s.lim, T0, l0, ms, ar, s.U, s.M, s.S, s.lo, h, dt, ns, RHO * h ** 3 / 8, s.g, s.t, s.hole, s.sp, s.PA, s.PW, 6, s.NC)
        k = g2p(s.X, s.V, s.W, s.U, s.U0, s.M, s.S, s.lo, s.hi, h, dt, s.flip, s.g, s.T, s.drag, s.PW, s.NC, s.open); s.t += dt
        if not k.all(): s.X, s.V, s.W = s.X[k], s.V[k], s.W[k]
    def pressure(s, P):      # Pa at points (nearest water cell)
        i = np.clip(((P - s.lo) / s.h).astype(int), 0, np.array(s.n) - 1); q = np.zeros(s.n, 'f4') if False else None; id_ = s.ID[i[:, 0], i[:, 1], i[:, 2]]; return np.where(id_ >= 0, s.x[np.maximum(id_, 0)], 0) * RHO * s.h / s.dt
    def advance(s, T, cfl=2.5, mx=99):
        e = s.t + T; n = 0
        while s.t < e - 1e-9 and n < mx: v = np.percentile(np.abs(s.V[::max(1, len(s.V) // 200000)]), 99.7) + 1e-6; dt = min(e - s.t, cfl * s.h / v, .6 * math.sqrt(s.h / s.g) * 2, s.kc * math.sqrt(1000 * s.h ** 3 / s.bp[0]) if s.B is not None and s.eo.mean() > .5 else 9); dt = (e - s.t) / math.ceil((e - s.t) / dt - 1e-6); s.step(dt); n += 1
        return n
@njit(parallel=True, **fm)
def splat(X, W, c, lo, h, D, F):      # particle density and foam on the drawing grid (X sorted by x slab of this grid)
    nx = D.shape[0]; B = 4
    for col in range(2):
        for b in prange((nx // B + 2 - col) // 2):
            q = 2 * b + col
            for p in range(c[min(nx, q * B)], c[min(nx, (q + 1) * B)]):
                x, y, z = (X[p, 0] - lo[0]) / h, (X[p, 1] - lo[1]) / h, (X[p, 2] - lo[2]) / h; i, j, k = int(x), int(y), int(z); fx, fy, fz = x - i, y - j, z - k
                if i < 0 or j < 0 or k < 0 or i + 1 >= nx or j + 1 >= D.shape[1] or k + 1 >= D.shape[2]: continue
                for di in range(2):
                    for dj in range(2):
                        for dk in range(2): w = (fx if di else 1 - fx) * (fy if dj else 1 - fy) * (fz if dk else 1 - fz); D[i + di, j + dj, k + dk] += w; F[i + di, j + dj, k + dk] += w * W[p, 0]
@njit(parallel=True, **fm)
def blur(A, ax):      # one [1 2 1] pass
    B = np.empty_like(A); s = np.zeros(3, np.int64); s[ax] = 1; nx, ny, nz = A.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): B[i, j, k] = .5 * A[i, j, k] + .25 * (A[max(i - s[0], 0), max(j - s[1], 0), max(k - s[2], 0)] + A[min(i + s[0], nx - 1), min(j + s[1], ny - 1), min(k + s[2], nz - 1)])
    return B
@njit(parallel=True, **fm)
def look(A, lo, h, P):
    o = np.zeros(len(P), np.float32)
    for p in prange(len(P)):
        x, y, z = (P[p, 0] - lo[0]) / h, (P[p, 1] - lo[1]) / h, (P[p, 2] - lo[2]) / h; i, j, k = int(x), int(y), int(z)
        if i < 0 or j < 0 or k < 0 or i + 1 >= A.shape[0] or j + 1 >= A.shape[1] or k + 1 >= A.shape[2]: continue
        fx, fy, fz = x - i, y - j, z - k
        for di in range(2):
            for dj in range(2):
                for dk in range(2): o[p] += A[i + di, j + dj, k + dk] * (fx if di else 1 - fx) * (fy if dj else 1 - fy) * (fz if dk else 1 - fz)
    return o
@njit(parallel=True, **fm)
def vels(U, M, lo, h, P):
    o = np.zeros((len(P), 3), np.float32)
    for p in prange(len(P)): a = np.zeros(3); samp(U, M, lo, h, P[p, 0], P[p, 1], P[p, 2], a); o[p, 0] = a[0]; o[p, 1] = a[1]; o[p, 2] = a[2]
    return o
def surface(s, k=.75, passes=2, spray=60000, iso=.42):      # -> water surface (vertices, triangles, foam, velocity) and loose drops
    from skimage.measure import marching_cubes; h = s.h * k; lo = np.maximum(s.X.min(0) - 5 * h, s.lo - [0, 0, 3 * h]); hi = s.X.max(0) + 5 * h; n = np.ceil((hi - lo) / h).astype(int) + 1; X = s.X; o, c = order(X, lo, h, n[0]); X, W, V = take(X, o), take(s.W, o), take(s.V, o); D = np.zeros(n, 'f4'); F = np.zeros(n, 'f4'); splat(X, W, c, lo, h, D, F)
    if not s.open and lo[2] < 0: kz = int(round(-lo[2] / h)); D[:, :, :kz + 1] = np.maximum(D[:, :, :kz + 1], D[:, :, kz + 1:kz + 2]); F[:, :, :kz + 1] = np.maximum(F[:, :, :kz + 1], F[:, :, kz + 1:kz + 2])
    for _ in range(passes):
        for a in range(3): D = blur(D, a); F = blur(F, a)
    f = np.divide(F, D, out=np.zeros_like(F), where=D > 1e-4); full = 8 * k ** 3; E = np.minimum(D / full, 1.4); v, t, _, _ = marching_cubes(E, iso); P = (lo + v * h).astype('f4'); d = look(E, lo, h, X); i = np.flatnonzero(d < iso * .8); i = i if len(i) <= spray else np.random.default_rng(1).choice(i, spray, False)
    return dict(P=P, F=t[:, ::-1].astype('i4'), foam=look(f, lo, h, P), v=vels(s.U, s.M, s.lo, s.h, P), D=X[i], Dv=V[i])
if __name__ == '__main__' and sys.argv[1] == 'test':
    W = sys.argv[2:] or ['a', 'b', 'c']
    if 'a' in W: t0 = time.time(); s = Sim((-1, -1, 0), (1, 1, 2), .04); s.ball((0, 0, 1.5), .3); z = s.X[:, 2].mean(); [s.advance(1 / 60) for _ in range(20)]; print('free fall', round(z - s.X[:, 2].mean(), 4), 'theory', round(4.905 * (1 / 3) ** 2, 4), 'spread', s.X.std(0).round(3), round(time.time() - t0), 's')
    if 'b' in W: a = .5; t0 = time.time(); s = Sim((-.6, 0, 0), (2.2, .24, .7), .02, lambda x, y, z: (x < 0) | (y < .08) | (y > .16)); s.fill(lambda x, y, z: (x > 0) & (x < a) & (y > .08) & (y < .16) & (z < a), (0, 0, 0), (a, .3, a)); F = [(s.advance(1 / 60), np.percentile(s.X[:, 0], 99.8))[1] for i in range(24)]; v = np.diff(F)[10:20].mean() * 60; print('dam break: front at t=.3 s', round(F[17], 3), 'speed', round(v, 2), 'm/s; measured (Martin & Moyce) ~1.6-1.8 sqrt(ga) =', round(1.6 * math.sqrt(9.81 * a), 2), '-', round(1.8 * math.sqrt(9.81 * a), 2), round(time.time() - t0), 's')
    R = .05; t0 = time.time(); s = Sim((-.1, -.1, 0), (.1, .1, .2), R / 16); s.ball((0, 0, R + .002), R); s.rubber((0, 0, R + .002), R, (0, 0, 0), 60., .15, 99, sub=5)
    for i in range(40):
        n = s.advance(1 / 100)
        if i % 8 == 7: d = np.linalg.norm(s.X - s.B.mean(0), axis=1); print('at rest', i, 'far %', round((d > 1.35 * R).mean() * 100, 2), 'rms v', np.sqrt((s.V ** 2).sum(1).mean()).round(3), 'steps', n, 'size', np.ptp(s.B, 0).round(4), 'speed', np.abs(s.V).max().round(2), 'it', s.it, 'volume', round(abs(np.einsum('ij,ij->i', s.B[s.F[:, 0]], np.cross(s.B[s.F[:, 1]], s.B[s.F[:, 2]])).sum() / 6) / (4.19 * R ** 3), 3), round(time.time() - t0), 's', flush=True)
