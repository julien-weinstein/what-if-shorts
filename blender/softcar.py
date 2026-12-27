# Soft-body car in 3D: ~700 mass points joined by ~7000 metal beams that stretch, yield, stay bent and snap. x = forward, y = left, z = up. SI units.
# Checked against known cases by `python softcar.py test`: 56 km/h wall crash (real cars crush ~0.5-0.7 m and rebound at ~10-15 %), normal speed bump, rest on level ground, half time step.
import numpy as np, numba as nb, math, sys
WR = .32; WB = 1.3; TR = .76; NX = 21; NY = 7; ZL = [.20, .45, .70, .95, 1.20, 1.45]; XS = np.linspace(-2.1, 2.1, NX); YS = np.linspace(-.83, .83, NY)
def inside(i, j, k):
    x = XS[i]
    if k == 0 and abs(x) > 1.95: return False
    if k == 4: return -1.95 < x < .75
    if k == 5: return -1.7 < x < .15
    return not (abs(abs(x) - WB) < .36 and abs(YS[j]) > .5 and k < 2)
def build(FY=4500., yaw=0.):
    ID = -np.ones((NX, NY, 6), int); P = []; M = []; G = []
    for i in range(NX):
        for j in range(NY):
            for k in range(6):
                if not inside(i, j, k): continue
                ID[i, j, k] = len(P); x, y, z = XS[i], YS[j] * (1, 1, 1, .98, .88, .78)[k], ZL[k]
                if k == 3 and x > .8: z -= .16 * (x - .8) / 1.3 + .02
                P.append((x, y, z)); G.append((i, j, k)); M.append((1.7, 1.4, .9, .55, .32, .35)[k])
    P, M, G = np.array(P), np.array(M), np.array(G); M *= 760 / M.sum(); M[(P[:, 0] > .85) & (P[:, 0] < 1.75) & (abs(P[:, 1]) < .45) & (P[:, 2] < .75)] += 230. / ((P[:, 0] > .85) & (P[:, 0] < 1.75) & (abs(P[:, 1]) < .45) & (P[:, 2] < .75)).sum()
    d = (abs(P[:, 0] + .1) < .3) & (abs(P[:, 1] - .4) < .2) & (P[:, 2] < .8); M[d] += 75. / d.sum(); B = []
    for a, (i, j, k) in enumerate(G):
        for di, dj, dk in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1), (1, 1, 1), (1, -1, 1), (1, 1, -1), (1, -1, -1)]:
            q = (i + di, j + dj, k + dk)
            if 0 <= q[0] < NX and 0 <= q[1] < NY and 0 <= q[2] < 6 and ID[q] >= 0:
                b = ID[q]; xm = (P[a, 0] + P[b, 0]) / 2; km = (k + q[2]) / 2; f = FY * (1. if abs(xm) > 1.15 else 3.0) * (.55 if km > 3.4 else 1.) * (.55 if di and (dj or dk) else 1.); 
                if km > 2.9:     # cabin: pillars and roof skin around a hollow space; the roof as a whole holds ~4x the car's weight (~50 kN)
                    edge = j in (0, NY - 1) and q[1] in (0, NY - 1); f = (1500. if edge else 250.) if dk else (2500. if (edge or km > 4.4) else 600. if km > 3.4 else f)
                elif dk: f *= .30 if not (di or dj) else .5   # floor to window line: thin sheet, weak up-down
                B.append((a, b, f, .008))
    n = len(P); W = []          # wheels: hub points n..n+3; each is carried by 12 body points around it (arms: sideways / fore-aft, strut: up-down)
    for wx in (WB, -WB):
        for wy in (TR, -TR):
            h = len(P); P = np.vstack([P, [wx, wy, WR]]); M = np.append(M, 24.); s = np.sign(wy); a = []
            for k in (0, 1, 3):
                q = np.where(G[:, 2] == k)[0]; D = abs(abs(P[q, 0] - wx) - .42) * 3 + abs(P[q, 1] - s * .42); a += [q[(P[q, 0] - wx) * sg > .1][np.argsort(D[(P[q, 0] - wx) * sg > .1])[:2]] for sg in (-1, 1)]
            W.append((h, *np.concatenate(a)))
    typ = np.zeros(len(B), int); I = np.array([b[:2] for b in B]); F = np.array([b[2:4] for b in B]); L = np.linalg.norm(P[I[:, 0]] - P[I[:, 1]], axis=1)
    if yaw: c, s = math.cos(yaw), math.sin(yaw); P[:, :2] = P[:, :2] @ np.array([[c, s], [-s, c]])
    return dict(P=P, M=M, G=G, I=I, F=F, L=L, typ=typ, W=np.array(W), n=n)
@nb.njit
def ground(x, z, h, L):   # -> distance along the normal, normal x, normal z   (level road + cosine bump at x = 0)
    if h <= 0 or abs(x) > L / 2 + 1.2 or z > h + 1.: return z, 0., 1.
    if abs(x) < L / 2:
        g = h * math.cos(math.pi * x / L); s = -h * math.pi / L * math.sin(math.pi * x / L)
        # a few Newton steps to the nearest point of the curve
        u = x
        for _ in range(4):
            gu = h * math.cos(math.pi * u / L); su = -h * math.pi / L * math.sin(math.pi * u / L); cu = -(math.pi / L) ** 2 * gu; f1 = (u - x) + (gu - z) * su; f2 = 1 + su * su + (gu - z) * cu
            if f2 < .2: f2 = 1 + su * su
            u = min(L / 2, max(-L / 2, u - f1 / f2))
        su = -h * math.pi / L * math.sin(math.pi * u / L); gu = h * math.cos(math.pi * u / L); q = math.sqrt(1 + su * su); nx, nz = -su / q, 1 / q; d = (x - u) * nx + (z - gu) * nz
        if z < 0.12 and z < d: return z, 0., 1.
        return d, nx, nz
    # beside the bump: level road, or the foot of the bump if that is nearer
    return z, 0., 1.
@nb.njit
def bumpface(x, z, h, L):   # nearest point of the bump for a wheel centre outside its footprint
    if h <= 0 or abs(x) > L / 2 + .5: return 9., 0., 1.
    bd = 9.; bn = (0., 1.); m = 60
    lo, hi = max(-L / 2, x - .5), min(L / 2, x + .5)
    for it in range(3):
        st = (hi - lo) / 12; bu = lo
        for i in range(13):
            u = lo + st * i; g = h * math.cos(math.pi * u / L); d = math.hypot(x - u, z - g)
            if d < bd: bd = d; bu = u; bn = ((x - u) / max(d, 1e-9), (z - g) / max(d, 1e-9))
        lo, hi = max(-L / 2, bu - st), min(L / 2, bu + st)
    if abs(x) < L / 2 and z < h * math.cos(math.pi * x / L): return -bd, -bn[0], -bn[1]
    return bd, bn[0], bn[1]
@nb.njit
def cen(X, W, w):
    c = np.zeros(3)
    for q in range(1, 13): c += X[W[w, q]]
    return c / 12
@nb.njit
def frame_(X, V, W, w):
    c = cen(X, W, w); cv = cen(V, W, w); fr = w if w < 2 else w - 2; fw = cen(X, W, fr) - cen(X, W, fr + 2); fw /= math.sqrt((fw ** 2).sum()) + 1e-9; le = cen(X, W, w & 2) - cen(X, W, (w & 2) + 1); le -= (le * fw).sum() * fw; le /= math.sqrt((le ** 2).sum()) + 1e-9; return fw, le, np.cross(fw, le), c, cv
def skin(c):   # outer faces of the lattice (4 points each), wound so that the normal points outwards
    G = c['G']; ID = {tuple(g): i for i, g in enumerate(G)}; F = {}
    for i in range(NX - 1):
        for j in range(NY - 1):
            for k in range(5):
                q = [ID.get((i + a, j + b, k + d)) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
                if None in q: continue
                for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): t = [q[a] for a in f]; F.setdefault(tuple(sorted(t)), []).append((t, f, np.mean([c['P'][a] for a in q], 0)))
    out = []
    for v in F.values():
        if len(v) > 1: continue
        t, f, m = v[0]; p = c['P'][t]; N = np.cross(p[2] - p[0], p[3] - p[1]); out.append(t if N @ (p.mean(0) - m) > 0 else t[::-1])
    return np.array(out)
@nb.njit
def boxd(x, y, z, S):   # signed distance from a point to a solid block (tilted in the x-z plane); normal nx, ny, nz
    dx, dz = x - S[0], z - S[1]; lx, lz = dx * S[4] + dz * S[5], -dx * S[5] + dz * S[4]; ly = y - S[6]; qx, qz, qy = abs(lx) - S[2], abs(lz) - S[3], abs(ly) - S[7]
    if S[8] > 0: d = lz - S[3]; return (d if qx < 0 and qy < 0 and d > -1. else 9.), -S[5], 0., S[4]          # ramp: only its top surface counts
    if qx <= 0 and qz <= 0 and qy <= 0:
        if qx >= qz and qx >= qy: a = math.copysign(1., lx); return qx, a * S[4], 0., a * S[5]
        if qz >= qy: a = math.copysign(1., lz); return qz, -a * S[5], 0., a * S[4]
        return qy, 0., math.copysign(1., ly), 0.
    ex, ez, ey = max(qx, 0.) * math.copysign(1., lx), max(qz, 0.) * math.copysign(1., lz), max(qy, 0.) * math.copysign(1., ly); d = math.sqrt(ex * ex + ey * ey + ez * ez); return d, (ex * S[4] - ez * S[5]) / d, ey / d, (ex * S[5] + ez * S[4]) / d
@nb.njit
def run(P, M, I, F, L0, typ, W, n, h, L, wall, v0, T, dt, every, vy0, vz0, BX, SK, gx, V0=np.zeros((0, 3)), ES=np.zeros((0, 4), np.int64), EP=np.zeros((1, 0)), ED=1., EV=1e9):      # ES, EP, ED: outside pressure (Pa) on panels ES, one row every ED seconds
    N = len(P); X = P.copy(); V = np.zeros((N, 3)); V[:, 0] = v0; V[:, 1] = vy0; V[:, 2] = vz0; V += V0 if len(V0) == N else np.zeros((N, 3)); LR = L0.copy(); K = F[:, 0] / (F[:, 1] * L0); al = np.ones(len(I)); om = np.full(4, math.sqrt(v0 * v0 + vz0 * vz0) / WR); an = np.zeros(4); steps = int(T / dt); nf = (steps - 1) // every + 1; OX = np.zeros((nf, N, 3), np.float32); OA = np.zeros((nf, 4), np.float32); OW = np.zeros((nf, 4, 4), np.float32); EN = np.zeros((nf, 3)); f = np.zeros((N, 3)); C = np.zeros(len(I)); work = 0.
    for b in range(len(I)): C[b] = .5 * math.sqrt(K[b] * 2 * M[I[b, 0]] * M[I[b, 1]] / (M[I[b, 0]] + M[I[b, 1]]))
    R0 = np.zeros((4, 3)); off = np.zeros((4, 2)); on = np.ones(4); AX = np.zeros((4, 3))
    for w in range(4): fw, le, up, c, cv = frame_(X, V, W, w); d = X[W[w, 0]] - c; R0[w, 0] = (d * fw).sum(); R0[w, 1] = (d * le).sum(); R0[w, 2] = (d * up).sum()
    driver = 1.; SKF = np.ones(len(SK))
    for q in range(len(SK)):
        e = np.cross(P[SK[q, 2]] - P[SK[q, 0]], P[SK[q, 3]] - P[SK[q, 1]]); fw, le, up, c, cv = frame_(X, V, W, 0)
        if abs((e * fw).sum()) > .6 * math.sqrt((e * e).sum()): SKF[q] = .35
    for s in range(steps):
        if s % every == 0:
            r = s // every; OX[r] = X.astype(np.float32); OA[r] = an.astype(np.float32); OW[r, :, :3] = AX.astype(np.float32); OW[r, :, 3] = on.astype(np.float32); ke = 0.; pe = 0.
            for a in range(N): ke += .5 * M[a] * (V[a, 0] ** 2 + V[a, 1] ** 2 + V[a, 2] ** 2); pe += M[a] * 9.81 * X[a, 2]
            EN[r, 0] = ke; EN[r, 1] = pe; EN[r, 2] = al.sum()
        for a in range(N): f[a, 0] = 0.; f[a, 1] = 0.; f[a, 2] = -9.81 * M[a]
        for b in range(len(I)):
            if al[b] == 0: continue
            i, j = I[b, 0], I[b, 1]; dx, dy, dz = X[j, 0] - X[i, 0], X[j, 1] - X[i, 1], X[j, 2] - X[i, 2]; l = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; vr = ((V[j, 0] - V[i, 0]) * dx + (V[j, 1] - V[i, 1]) * dy + (V[j, 2] - V[i, 2]) * dz) / l
            fe = K[b] * (l - LR[b]); st = LR[b] / L0[b]; fy = F[b, 0] * (1 + .8 * min(1., abs(st - 1)))
            if typ[b] == 0:
                if st < .45: fy *= 1 + 60 * (.45 - st)
                if abs(fe) > fy:
                    LR[b] = max(.12 * L0[b], l - math.copysign(fy / K[b], fe)); fe = math.copysign(fy, fe)
                    if st > 1.45: al[b] = 0; continue
            elif abs(fe) > F[b, 0]:
                LR[b] = l - math.copysign(F[b, 0] / K[b], fe); fe = math.copysign(F[b, 0], fe)
                if abs(LR[b] / L0[b] - 1) > .30: al[b] = 0; continue
            if st < .5 and fe < 0 and vr > 0: fe *= .12     # crushed-flat metal does not spring back
            fd = C[b] * vr; lim = F[b, 0] * .6; fd = max(-lim, min(lim, fd)); t = (fe + fd) / l; f[i, 0] += t * dx; f[i, 1] += t * dy; f[i, 2] += t * dz; f[j, 0] -= t * dx; f[j, 1] -= t * dy; f[j, 2] -= t * dz
        # air: pressure 1/2 rho v^2 cos^2 on every panel facing the wind (streamlined nose and tail count 0.35)
        for q in range(len(SK)):
            a, b, c_, d_ = SK[q, 0], SK[q, 1], SK[q, 2], SK[q, 3]; e0, e1, e2 = X[c_, 0] - X[a, 0], X[c_, 1] - X[a, 1], X[c_, 2] - X[a, 2]; g0, g1, g2 = X[d_, 0] - X[b, 0], X[d_, 1] - X[b, 1], X[d_, 2] - X[b, 2]; n0, n1, n2 = .5 * (e1 * g2 - e2 * g1), .5 * (e2 * g0 - e0 * g2), .5 * (e0 * g1 - e1 * g0); ar = math.sqrt(n0 * n0 + n1 * n1 + n2 * n2) + 1e-12
            u0, u1, u2 = .25 * (V[a, 0] + V[b, 0] + V[c_, 0] + V[d_, 0]), .25 * (V[a, 1] + V[b, 1] + V[c_, 1] + V[d_, 1]), .25 * (V[a, 2] + V[b, 2] + V[c_, 2] + V[d_, 2]); vn = (u0 * n0 + u1 * n1 + u2 * n2) / ar
            if vn <= 0: continue
            p_ = -.6 * 1.1 * SKF[q] * vn * vn / 4 * min(ar, .3) / ar
            for i in (a, b, c_, d_): f[i, 0] += p_ * n0; f[i, 1] += p_ * n1; f[i, 2] += p_ * n2
        for q in range(len(ES)):
            a, b, c_, d_ = ES[q, 0], ES[q, 1], ES[q, 2], ES[q, 3]; p_ = -EP[min(int(s * dt / ED), len(EP) - 1), q] * .125
            if p_ == 0: continue
            e0, e1, e2 = X[c_, 0] - X[a, 0], X[c_, 1] - X[a, 1], X[c_, 2] - X[a, 2]; g0, g1, g2 = X[d_, 0] - X[b, 0], X[d_, 1] - X[b, 1], X[d_, 2] - X[b, 2]; n0, n1, n2 = e1 * g2 - e2 * g1, e2 * g0 - e0 * g2, e0 * g1 - e1 * g0
            vi = -((V[a, 0] + V[b, 0] + V[c_, 0] + V[d_, 0]) * n0 + (V[a, 1] + V[b, 1] + V[c_, 1] + V[d_, 1]) * n1 + (V[a, 2] + V[b, 2] + V[c_, 2] + V[d_, 2]) * n2) / 4 / (math.sqrt(n0 * n0 + n1 * n1 + n2 * n2) + 1e-12); p_ *= max(0., 1 - max(0., vi) / EV) ** 2      # a panel running away from the water (speed EV) feels less of it
            for i in (a, b, c_, d_): f[i, 0] += p_ * n0; f[i, 1] += p_ * n1; f[i, 2] += p_ * n2
        for m in range(len(BX)):
            if boxd(X[0, 0], X[0, 1], X[0, 2], BX[m])[0] > 14 and BX[m, 8] == 0: continue
            for a in range(n):
                d, nx, ny, nz = boxd(X[a, 0], X[a, 1], X[a, 2], BX[m])
                if d >= 0: continue
                vn = V[a, 0] * nx + V[a, 1] * ny + V[a, 2] * nz; Nf = max(0., min(M[a] * 1.2e6 * -d - M[a] * 1500 * vn, M[a] * 4e4) * (1. if vn < 0 else 1 / (1 + 4 * vn * vn))); tx, ty, tz = V[a, 0] - vn * nx, V[a, 1] - vn * ny, V[a, 2] - vn * nz; q_ = -.5 * Nf * math.tanh(math.sqrt(tx * tx + ty * ty + tz * tz) / .2) / (math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-9); f[a, 0] += Nf * nx + q_ * tx; f[a, 1] += Nf * ny + q_ * ty; f[a, 2] += Nf * nz + q_ * tz
        # bodywork against road and wall
        for a in range(n):
            if X[a, 0] > gx and (X[a, 2] < h + .3 or X[a, 2] < .3):
                d, nx, nz = ground(X[a, 0], X[a, 2], h, L)
                if d < 0:
                    vn = V[a, 0] * nx + V[a, 2] * nz; k = M[a] * 1.2e6; Nf = max(0., min(k * -d - M[a] * 1500 * vn, M[a] * 4e4) * (1. if vn < 0 else 1 / (1 + 4 * vn * vn))); tx, tz = V[a, 0] - vn * nx, V[a, 2] - vn * nz; ty = V[a, 1]; vt = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-9; q = -.5 * Nf * math.tanh(vt / .2) / vt; f[a, 0] += Nf * nx + q * tx; f[a, 1] += q * ty; f[a, 2] += Nf * nz + q * tz
            if X[a, 0] > wall:
                d = X[a, 0] - wall; Nf = max(0., M[a] * (1.2e6 * d + 1500 * V[a, 0])); f[a, 0] -= Nf
        for w in range(4):
            H = W[w, 0]
            if on[w] > 0:
                fw, le, up, c, cv = frame_(X, V, W, w); d = X[H] - c; dv = V[H] - cv; AX[w] = le
                if up[2] < .5: driver = 0.
                if w < 2 and driver > 0:     # someone holds the lane (max 8 degrees of steering) until the car goes over
                    de = max(-.14, min(.14, -(.05 * c[1] + .8 * math.atan2(fw[1], fw[0]) + .03 * V[H, 1]))); AX[w] = le * math.cos(de) - fw * math.sin(de)
                a = (d * fw).sum() - R0[w, 0] - off[w, 0]; b_ = (d * le).sum() - R0[w, 1] - off[w, 1]; cmp_ = (d * up).sum() - R0[w, 2]; va, vb, vc = (dv * fw).sum(), (dv * le).sum(), (dv * up).sum()
                fa, fb = 2.5e6 * a, 2.5e6 * b_
                if abs(fa) > 40e3: off[w, 0] += a - math.copysign(.016, a); fa = math.copysign(40e3, fa)
                if abs(fb) > 40e3: off[w, 1] += b_ - math.copysign(.016, b_); fb = math.copysign(40e3, fb)
                fa += max(-1e4, min(1e4, 4e3 * va)); fb += max(-1e4, min(1e4, 4e3 * vb))
                fs = 2950. + 28e3 * cmp_ + 2600. * vc + (1.2e6 * (cmp_ - .09) * (1. if vc > 0 else .12) if cmp_ > .09 else 0.) + (6e5 * (cmp_ + .10) if cmp_ < -.10 else 0.); fs = max(-9e3, min(7e4, fs))
                if abs(off[w, 0]) > .14 or abs(off[w, 1]) > .12: on[w] = 0; al[w] = 0
                F3 = fa * fw + fb * le + fs * up; f[H] -= F3; tq = np.cross(d, F3); J = np.zeros((3, 3))    # same push and same twist on the 12 body points
                for q in range(1, 13):
                    e = X[W[w, q]] - c; e2 = (e * e).sum()
                    for i in range(3):
                        J[i, i] += e2
                        for j in range(3): J[i, j] -= e[i] * e[j]
                wv = np.linalg.solve(J, tq)
                for q in range(1, 13): e = X[W[w, q]] - c; f[W[w, q]] += F3 / 12 + np.cross(wv, e)
            else:                # a torn-off wheel slowly settles back upright
                AX[w] += 1.5 * dt * (np.array([0., 1., 0.]) - AX[w]); AX[w] /= math.sqrt((AX[w] ** 2).sum()) + 1e-9
            ax = AX[w]
            for side in range(2 + len(BX)):
                if side > 1:
                    d0, nx, ny_, nz = boxd(X[H, 0], X[H, 1], X[H, 2], BX[side - 2])
                    if d0 > WR or abs(ny_) > .5: continue
                    nq = math.sqrt(nx * nx + nz * nz); nx /= nq; nz /= nq
                elif X[H, 0] < gx: continue
                elif side == 0:
                    if h > 0 and abs(X[H, 0]) < L / 2 - .02: continue
                    d0, nx, nz = X[H, 2], 0., 1.
                else: d0, nx, nz = bumpface(X[H, 0], X[H, 2], h, L)
                na = nx * ax[0] + nz * ax[2]; re = WR * math.sqrt(max(0., 1 - na * na)) + .10 * abs(na); p = re - d0
                if p <= 0: continue
                vn = V[H, 0] * nx + V[H, 2] * nz; Nf = max(0., 220e3 * p - 700. * vn + (1.5e6 * (p - .09) * (1. if vn < 0 else .12) if p > .09 else 0.)); Nf = min(Nf, 1.6e5) * (1. if vn < 0 or p < .12 else 1 / (1 + .5 * vn * vn))
                # rolling direction = axle x normal
                tx, ty, tz = ax[1] * nz - 0 * ax[2], ax[2] * nx - ax[0] * nz, -ax[1] * nx; lt = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-9; tx /= lt; ty /= lt; tz /= lt
                vl = V[H, 0] * tx + V[H, 1] * ty + V[H, 2] * tz - om[w] * WR; sx, sy, sz = ax[0] - na * nx, ax[1], ax[2] - na * nz; ls = math.sqrt(sx * sx + sy * sy + sz * sz) + 1e-9; sx /= ls; sy /= ls; sz /= ls; vs = V[H, 0] * sx + V[H, 1] * sy + V[H, 2] * sz; vv = math.sqrt(vl * vl + vs * vs) + 1e-9; mu = .85 * Nf * math.tanh(vv / .6) / vv; fl, ft = -mu * vl, -mu * vs
                f[H, 0] += Nf * nx + fl * tx + ft * sx; f[H, 1] += fl * ty + ft * sy; f[H, 2] += Nf * nz + fl * tz + ft * sz; om[w] -= fl * WR / 1.1 * dt
            if X[H, 0] > wall - WR: f[H, 0] -= max(0., 3e5 * (X[H, 0] - wall + WR) + 3e3 * V[H, 0])
            an[w] += om[w] * dt
        for a in range(N):
            q = dt / M[a]; V[a, 0] += f[a, 0] * q; V[a, 1] += f[a, 1] * q; V[a, 2] += f[a, 2] * q; X[a, 0] += V[a, 0] * dt; X[a, 1] += V[a, 1] * dt; X[a, 2] += V[a, 2] * dt
    return OX, OA, EN, OW
NOBX = np.zeros((0, 9)); NOSK = np.zeros((0, 4), int)
def block(x0, x1, z0, z1, wy, y=0., tilt=0.): return [(x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2, math.cos(tilt), math.sin(tilt), y, wy, 0.]
def ramp(th, hr, length=60., wy=2.2): c, s = math.cos(th), math.sin(th); return [-length / 2 * c + s * .5, hr - length / 2 * s - c * .5, length / 2, .5, c, s, 0., wy, 1.]   # straight ramp, lip at x = 0, z = hr, running down below ground
def jump(th, hr, kmh, T, blocks=(), dt=2.5e-5, fps=120, back=6., yaw=0., roll=0., FY=4500.):   # leave a straight ramp at angle th; the car starts `back` metres down the ramp
    c = build(FY); sk = skin(c); P = c['P'].copy(); q = math.cos(roll), math.sin(roll); P[:, 1:] = P[:, 1:] @ np.array([[q[0], q[1]], [-q[1], q[0]]]); q = math.cos(yaw), math.sin(yaw); P[:, :2] = P[:, :2] @ np.array([[q[0], q[1]], [-q[1], q[0]]]); s, k = math.sin(th), math.cos(th); P[:, 0] -= back; P = np.stack([P[:, 0] * k - P[:, 2] * s, P[:, 1], hr + P[:, 0] * s + P[:, 2] * k], 1); v = math.sqrt((kmh / 3.6) ** 2 + 19.62 * max(0, back - .5) * s); B = np.array([ramp(th, hr)] + list(blocks)); ev = max(1, round(1 / fps / dt))
    X, A, E, AW = run(P, c['M'], c['I'], c['F'], c['L'], c['typ'], c['W'], c['n'], 0., 0., 1e9, v * k * q[0], T, dt, ev, v * q[1], v * s, B, sk, -.6 * hr); return c, X, A, E, AW, ev * dt
def go(h, kmh, T, dt=2.5e-5, fps=240, wall=1e9, x0=None, yaw=0., vy=0., FY=4500., flip=0.):
    c = build(FY, yaw); P = c['P'].copy()
    if flip: P[:, 1:] *= -1; P[:, 2] += flip - P[:, 2].min()
    L = 4 * h; P[:, 0] += (-L / 2 - 6.) if x0 is None else x0; v = kmh / 3.6
    ev = max(1, round(1 / fps / dt)); X, A, E, AW = run(P, c['M'], c['I'], c['F'], c['L'], c['typ'], c['W'], c['n'], h, L, wall, v * math.cos(yaw), T, dt, ev, v * math.sin(yaw) + vy, 0., NOBX, NOSK, -1e9); global LAST; LAST = AW; return c, X, A, E, ev * dt
def pose(c, X):   # centre of mass, forward/left/up of the cabin
    m = c['M'][:, None]; cm = (X * m).sum(1) / m.sum(); G = c['G']; n = c['n']; cab = abs(XS[G[:, 0]]) < .9; low = cab & (G[:, 2] < 4); S = X[:, :n]; fwd = S[:, low & (G[:, 0] > 12)].mean(1) - S[:, low & (G[:, 0] < 8)].mean(1); lef = S[:, low & (G[:, 1] > 3)].mean(1) - S[:, low & (G[:, 1] < 3)].mean(1); fwd /= np.linalg.norm(fwd, axis=1)[:, None]; up = np.cross(fwd, lef); up /= np.linalg.norm(up, axis=1)[:, None]; return cm, fwd, up
if __name__ == '__main__':
    import time
    t0 = time.time(); w = sys.argv[1]
    def rep(tag, c, X, A, E, dt):
        cm, fw, up = pose(c, X); e = E[:, 0] + E[:, 1]; p = np.unwrap(np.arctan2(fw[:, 2], fw[:, 0])); v = np.gradient(cm, dt, axis=0); print(f'{tag}: up {cm[:, 2].max() - cm[0, 2]:.2f} m, pitch {np.degrees(p).min():.0f}..{np.degrees(p).max():.0f}, min up.z {up[:, 2].min():.2f} end {up[-1, 2]:.2f}, side {cm[-1, 1]:.1f}, end x {cm[-1, 0]:.1f} v {np.linalg.norm(v[-3]) * 3.6:.0f} km/h, snapped {int(E[0, 2] - E[-1, 2])}/{len(c["I"])}, energy max/start {e.max() / e[0]:.3f}, {time.time() - t0:.0f}s', flush=True); return cm, v
    if w == 'wall':
        c, X, A, E, dt = go(0., 56, .5, wall=0., x0=-2.6); G = c['G']; back = X[:, :c['n']][:, G[:, 0] < 6, 0].mean(1); cm, v = rep('wall 56', c, X, A, E, dt); front0 = 2.1 - XS[:6].mean(); print('  crush max', round(float(front0 + back.max()), 2), 'm, left over', round(float(front0 + back[-1]), 2), ' rebound', round(float(-v[-30:, 0].mean() * 3.6), 1), 'km/h of 56', 'nodes', len(X[0]))
    if w == 'roof':
        c, X, A, E, dt = go(0., 0, 1.2, flip=1.); G = c['G']; h = lambda t: float(X[t][:c['n']][(G[:, 2] == 3) & (abs(XS[G[:, 0]] + .7) < .7), 2].mean() - X[t][:c['n']][G[:, 2] == 5, 2].mean()); cm, v = rep('dropped 1 m on its roof', c, X, A, E, dt); print('  cabin height', round(h(0), 2), 'm -> lowest', round(min(h(t) for t in range(len(X))), 2), 'end', round(h(-1), 2), ' back up at', round(float(v[:, 2].max()), 1), 'm/s of 4.4')
    if w == 'rest': rep('rest', *go(0., 0, 2.))
    if w == 'bump': rep('15cm @ ' + sys.argv[2], *go(.15, float(sys.argv[2]), 6.6 / (float(sys.argv[2]) / 3.6) + 1.2))
    if w == 'h': rep(f'{sys.argv[2]} m @ {sys.argv[3]}', *go(float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), dt=float(sys.argv[5]) if len(sys.argv) > 5 else 2.5e-5, yaw=.02))
