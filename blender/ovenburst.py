# The 150 m oven as sheet metal in the rocket blast.   python3 blender/ovenburst.py [spacing m] -> out/mw/burst.npz, one state per video frame
# Irregular triangles; sheet stretches and folds for good past its yield point, rips where it is overstretched (hot steel sooner), is pushed by the blast wave,
# then dragged by the gas streaming out of the fireball (radius and temperature from firesim.py), heats like thin oven steel and melts through at 1,800 K. Rips throw off scraps.
import sys, os, math, re, time; os.chdir('/home/user/what-if-shorts'); import numpy as np; from numba import njit; from scipy.spatial import Delaunay, cKDTree
# blast: 500 t of propellant taken as 100 t of TNT (published 20 % figure for range launches)
S = 150.; H, D = .58 * S, .72 * S; O = np.array([-.115 * S, 0, 32.]); W3 = 100000 ** (1 / 3); MA = 230.; NF = 134; SUB = 24; FPS = 50      # MA = kg per m2 with frames
FR = np.array([[float(q) for q in re.findall(r'(?:t|soot R) ([\d.]+)', l)] for l in open('out/mw/fire_rocket.log') if ' soot R ' in l]); FT = np.r_[0, FR[:, 0]]; RR = np.r_[14, FR[:, 1]] * 1.2
def build(h, g):
    x0, x1, xd = -S / 2, S / 2, .24 * S; W = [((x0, D / 2, 0), (S, 0, 0), (0, 0, H)), ((x0, -D / 2, H), (S, 0, 0), (0, D, 0)), ((x0, -D / 2, 0), (0, D, 0), (0, 0, H)), ((xd, -D / 2, 0), (0, D, 0), (0, 0, H)), ((x1, -D / 2, 0), (0, D, 0), (0, 0, H)), ((xd, -D / 2, 0), (.26 * S, 0, 0), (0, 0, H)), ((x0, -D / 2, 0), (.74 * S, 0, 0), (0, 0, H))]      # back top left divider right panel door
    P, F, K, n = [], [], [], 0
    for k, (o, u, v) in enumerate(W):
        o, u, v = map(np.array, (o, u, v)); a, b = np.linalg.norm(u), np.linalg.norm(v); na, nb = max(2, round(a / h)), max(2, round(b / h)); i, j = np.meshgrid(np.arange(na + 1), np.arange(nb + 1), indexing='ij'); q = np.stack([i / na * a, j / nb * b], -1).astype(float); q[1:-1, 1:-1] += g.uniform(-.36, .36, (na - 1, nb - 1, 2)) * [a / na, b / nb]; q = q.reshape(-1, 2); t = Delaunay(q + g.normal(0, 1e-6, q.shape)).simplices; e1, e2 = q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]; t = t[np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) > .05 * h * h]
        if k == 6: c = q[t].mean(1); t = t[~((np.abs(c[:, 0] / a - .5) < .395) & (np.abs(c[:, 1] / b - .5) < .37))]      # the window is glass, not sheet
        P.append(o + q[:, :1] * u / a + q[:, 1:] * v / b); F.append(t + n); K.append(np.full(len(t), k)); n += len(q)
    P = np.concatenate(P); F = np.concatenate(F); us, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); P = P[us]; tr = cKDTree(P); w = np.arange(len(P)); pr = tr.query_pairs(h * .30, output_type='ndarray')      # weld walls together along their shared edges
    for a, b in pr[np.argsort(pr[:, 0])]:
        on = lambda p: sum(map(int, (abs(abs(p[0]) - S / 2) < .01, abs(p[0] - xd) < .01, abs(abs(p[1]) - D / 2) < .01, abs(p[2] - H) < .01)))
        if on(P[a]) >= 2 and on(P[b]) >= 2: w[b] = w[a]
    return P, F, np.concatenate(K), w
def topo(T):      # edges (with the triangles on both sides) and bending pairs
    d = {}
    for f, (a, b, c) in enumerate(T):
        for i, j, o in ((a, b, c), (b, c, a), (c, a, b)): d.setdefault((min(i, j), max(i, j)), []).append((f, o))
    E = np.array(list(d)); EF = np.array([[v[0][0], v[1][0] if len(v) > 1 else -1] for v in d.values()]); B = [(v[0][1], v[1][1], k) for k, v in enumerate(d.values()) if len(v) == 2 and v[0][1] != v[1][1]]; return E, EF, np.array(B)
@njit(fastmath=True)
def wind(x, y, z, t, R, Rd, M, out):      # gas streaming out from the growing fireball, with eddies
    dx, dy, dz = x - O0, y - O1, z - 25.; r = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-3; s = Rd * r / R if r < R else Rd * (R / r) ** 2; a = s / r; w0 = w1 = w2 = 0.
    for m in range(len(M)): p = math.sin(M[m, 0] * x + M[m, 1] * y + M[m, 2] * z + M[m, 3] + M[m, 7] * t); w0 += M[m, 4] * p; w1 += M[m, 5] * p; w2 += M[m, 6] * p
    q = (8 + .38 * s) * min(1., (R / r) ** 2); out[0] = dx * a + q * w0; out[1] = dy * a + q * w1; out[2] = max(dz * a, 0.) + q * w2 + (12. if r < R else 0.); return r
O0, O1 = float(O[0]), 0.; CY = 350e6 * .0004 / MA; SK = 4
@njit(fastmath=True)
def heat(T, r, R, dt, m): q = 2 * ((2300. - 500 * (r / R) ** 2) ** 4 - T ** 4) if r < R else .5 * 1700. ** 4 * (R / r) ** 2 - 2 * (T ** 4 - 290. ** 4); return min(1850., T + dt * (.8 * 5.67e-8 * q + (200 * (2100 - T) if r < R else 0.)) / (m * 650.))      # inside: fire on both sides; outside: its glow on one side
@njit(fastmath=True)
def step(X, V, Tn, w, E, L, e0, eb, ps, EF, eo, BP, LB, F, ok, area, t, dt, R, Rd, M, vb, ta, SX, SV, ST, SB, Sm, SZ, ns, slow):
    n = len(X); u = np.zeros(3); W = np.zeros(3); Y = X.copy()
    for i in range(n):
        if ta[i] <= t < ta[i] + dt: V[i] += vb[i]
        V[i, 2] -= 9.81 * dt; r = math.sqrt((X[i, 0] - O0) ** 2 + X[i, 1] ** 2 + (X[i, 2] - 25) ** 2); Tn[i] = heat(Tn[i], r, R * 1.2, dt, 3.1)
    for f in range(len(F) if slow else 0):       # drag on each piece of sheet, along its own normal, so torn sheet flaps and folds
        if not ok[f]: continue
        a, b, c = F[f]; p = X[b] - X[a]; q = X[c] - X[a]; nx, ny, nz = p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]; l = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; nx /= l; ny /= l; nz /= l; g = (X[a] + X[b] + X[c]) / 3; r = wind(g[0], g[1], g[2], t, R, Rd, M, W)
        v0, v1, v2 = W[0] - (V[a, 0] + V[b, 0] + V[c, 0]) / 3, W[1] - (V[a, 1] + V[b, 1] + V[c, 1]) / 3, W[2] - (V[a, 2] + V[b, 2] + V[c, 2]) / 3; vn = v0 * nx + v1 * ny + v2 * nz; k = .5 * (.45 if r < R else 1.2) * 1.6 * abs(vn) / MA * dt * SK; k = min(k, .4) * vn
        for i in (a, b, c): V[i, 0] += k * nx * .6; V[i, 1] += k * ny * .6; V[i, 2] += k * nz * .6
    for i in range(n): X[i] += V[i] * dt
    for e in range(len(E)):
        if not eo[e]: continue
        a, b = E[e]; d0, d1, d2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-9; s = l / L[e] - 1; Tm = .5 * (Tn[a] + Tn[b]); soft = 1. if Tm < 800 else max(.12, 1 - (Tm - 800) / 900)
        cm = CY * dt * dt * soft / e0[e]      # the pull of the sheet stops growing at the yield stress of steel (350 MPa x 0.4 mm of skin, carrying MA kg/m2): past that it stretches or folds for good
        if l - L[e] > 2 * cm: L[e] = l - 2 * cm; ps[e] = max(ps[e], L[e] / e0[e] - 1)
        elif L[e] - l > 2 * cm: L[e] = max(l + 2 * cm, .35 * e0[e])
        if ps[e] > eb[e] * soft or Tm > 1800:       # ripped, or melted through: the triangles along this edge go to scraps
            eo[e] = False
            for q in range(2):
                f = EF[e, q]
                if f >= 0 and ok[f]:
                    ok[f] = False
                    for m in range(2):
                        if ns < len(SX): a_, b_, c_ = F[f]; h1, h2 = np.random.random(), np.random.random(); h2 *= 1 - h1; j = (a_, b_, c_)[np.random.randint(3)]; SX[ns] = X[a_] * (1 - h1 - h2) + X[b_] * h1 + X[c_] * h2; SV[ns] = V[j] + np.array([np.random.normal(0, 7), np.random.normal(0, 7), np.random.normal(2, 7)]); ST[ns] = Tn[j] + 60; SB[ns] = t; SZ[ns] = math.sqrt(area[f]) * (.25 + .55 * np.random.random() ** 2) * (.45 if Tm > 1700 else 1.); Sm[ns] = 6 + 60 * np.random.random() ** 3; ns += 1
            continue
        k = .5 * (l - L[e]) / l; X[a, 0] += k * d0; X[a, 1] += k * d1; X[a, 2] += k * d2; X[b, 0] -= k * d0; X[b, 1] -= k * d1; X[b, 2] -= k * d2
    for e in range(len(BP)):        # bending: folds stay folded
        a, b, m = BP[e]
        if not eo[m] or not ok[EF[m, 0]] or not ok[EF[m, 1]]: continue
        d0, d1, d2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-9; s = l / LB[e] - 1
        cm = .25 * CY * dt * dt / LB[e]
        if l - LB[e] > 2 * cm: LB[e] = l - 2 * cm
        elif LB[e] - l > 2 * cm: LB[e] = max(l + 2 * cm, .2)
        k = .5 * (l - LB[e]) / l; X[a, 0] += k * d0; X[a, 1] += k * d1; X[a, 2] += k * d2; X[b, 0] -= k * d0; X[b, 1] -= k * d1; X[b, 2] -= k * d2
    for i in range(n):
        if X[i, 2] < .1: X[i, 2] = .1; X[i, 0] = Y[i, 0] + (X[i, 0] - Y[i, 0]) * .8; X[i, 1] = Y[i, 1] + (X[i, 1] - Y[i, 1]) * .8
        V[i] = (X[i] - Y[i]) / dt
    dt = dt * SK
    for i in range(ns if slow else 0):          # scraps
        if t < SB[i]: continue
        r = wind(SX[i, 0], SX[i, 1], SX[i, 2], t, R, Rd, M, W); v0, v1, v2 = W[0] - SV[i, 0], W[1] - SV[i, 1], W[2] - SV[i, 2]; k = min(.5, .5 * (.45 if r < R else 1.2) * 1.1 * math.sqrt(v0 * v0 + v1 * v1 + v2 * v2) / Sm[i] * dt); SV[i, 0] += k * v0; SV[i, 1] += k * v1; SV[i, 2] += k * v2 - 9.81 * dt; SX[i] += SV[i] * dt; ST[i] = heat(ST[i], r, R * 1.2, dt, 4. + .1 * Sm[i])
        if SX[i, 2] < .1: SX[i, 2] = .1; SV[i] *= .6; SV[i, 2] = abs(SV[i, 2]) * .3
    return ns
@njit
def seed_(s): np.random.seed(s)
def main(h=1.25):
    t0 = time.time(); g = np.random.default_rng(4); seed_(4); P, F, K, w = build(h, g); nd = np.unique(w); back = np.full(len(P), -1); back[nd] = np.arange(len(nd)); m = back[w]; X = P[nd].astype(float); T = m[F]; gd = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); F, K, T = F[gd], K[gd], T[gd]; E, EF, BP = topo(T); q = np.arange(len(E)); g.shuffle(q); iq = np.argsort(q); E, EF = E[q], EF[q]; BP[:, 2] = iq[BP[:, 2]]; g.shuffle(BP); print(len(X), 'points', len(T), 'triangles', len(E), 'edges', round(time.time() - t0, 1), 's', flush=True)
    L = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); LB = np.linalg.norm(X[BP[:, 0]] - X[BP[:, 1]], axis=1); area = np.linalg.norm(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), axis=1) / 2; mode = lambda x, lam, n: sum(np.sin(x @ (a := g.normal(0, 1, 3)) / np.linalg.norm(a) * 2 * np.pi / (lam * g.uniform(.7, 1.6)) + g.uniform(0, 6)) for _ in range(n)) / math.sqrt(n / 2)
    c = X[E].mean(1); eb = np.clip(.20 * np.exp(.50 * mode(c, 14, 9) + .45 * mode(c, 5, 9) + .22 * g.normal(0, 1, len(c))), .05, 1.2); e = X - O; r = np.linalg.norm(e, axis=1); u = e / r[:, None]; N = np.zeros((len(X), 3)); fn = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); fn *= np.sign((fn * (X[T].mean(1) - O)).sum(1))[:, None]; [np.add.at(N, T[:, a], fn) for a in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    cosf = np.clip((u * N).sum(1), 0, 1); imp = 420 * W3 / (r / W3) ** .95 * (.35 + .65 * cosf) * (1 + .16 * mode(X, 34, 8) + .07 * mode(X, 9, 8)); vb = np.minimum(imp / MA, 105)[:, None] * (.35 * u + .65 * N); ta = r / 1100.; print('blast m/s', np.percentile(np.linalg.norm(vb, axis=1), [5, 50, 95]).round())
    M = np.array([[*(lambda k: k / np.linalg.norm(k) * 2 * np.pi / g.uniform(10, 45))(g.normal(0, 1, 3)), g.uniform(0, 6.28), *g.normal(0, .55, 3), g.uniform(-4, 4)] for _ in range(14)])
    ng = 7000; n = 90000 + ng + 1; SX, SV, ST, SB, Sm, SZ = np.zeros((n, 3)), np.zeros((n, 3)), np.full(n, 290.), np.full(n, 1e9), np.full(n, 20.), np.full(n, .5); SX[0] = -45, 0, H + 2.5; SV[0] = -8, -6, 44; Sm[0] = 330; SB[0] = .08; a = slice(1, ng + 1); SX[a] = np.stack([-.5 * S + .74 * S * g.uniform(.11, .89, ng), np.full(ng, -D / 2 - 1), H * g.uniform(.13, .87, ng)], 1); q = SX[a] - O; rr = np.linalg.norm(q, axis=1); SB[a] = rr / 1100; SV[a] = q / rr[:, None] * g.uniform(45, 125, ng)[:, None] + g.normal(0, 9, (ng, 3)); Sm[a] = g.uniform(15, 60, ng); SZ[a] = .25 + 1.3 * g.random(ng) ** 3; ns = ng + 1
    V, Tn, ok, eo, ps, Yb = np.zeros_like(X), np.full(len(X), 290.), np.ones(len(T), bool), np.ones(len(E), bool), np.zeros(len(E)), []; e0 = L.copy(); dt = 1 / FPS / SUB; out = dict(X=[], V=[], T=[], ok=[], SX=[], SV=[], ST=[], ns=[]); t = 0.
    for f in range(NF):
        for s in range(SUB if f else SUB // 2): R = np.interp(t, FT, RR); Rd = max(0., (np.interp(t + .04, FT, RR) - np.interp(max(0, t - .04), FT, RR)) / (.04 + min(t, .04))); ns = step(X, V, Tn, w, E, L, e0, eb, ps, EF, eo, BP, LB, T, ok, area, t, dt, R, Rd, M, vb, ta, SX, SV, ST, SB, Sm, SZ, ns, s % SK == 0); t += dt
        [out[k].append(np.asarray(v).copy()) for k, v in dict(X=X.astype('f4'), V=V.astype('f4'), T=Tn.astype('f4'), ok=ok, SX=SX[:ns].astype('f4'), SV=SV[:ns].astype('f4'), ST=ST[:ns].astype('f4'), ns=ns).items()]
        if f in (0, 5, 10, 20, 30, 45, 60, 90, 133): v = np.linalg.norm(V, axis=1); print(f, 't', round(t, 2), 'R', round(R), 'sheet left %', round(ok.mean() * 100), 'v', np.percentile(v, [50, 99]).round(), 'reach', np.percentile(np.linalg.norm(X - O, axis=1), [50, 99]).round(), 'T', np.percentile(Tn, [50, 95]).round(), 'scraps', ns, 'nan', np.isnan(X).any(), round(time.time() - t0), 's', flush=True)
    Z = lambda k: np.concatenate([np.concatenate([x, np.zeros((ns - len(x), *x.shape[1:]), x.dtype)])[None] for x in out[k]]); np.savez(os.environ.get('OUT', 'out/mw/burst.npz'), X=np.array(out['X']), V=np.array(out['V']), T=np.array(out['T']), ok=np.array(out['ok']), SX=Z('SX'), SV=Z('SV'), ST=Z('ST'), ns=np.array(out['ns']), SB=SB[:ns], SZ=SZ[:ns], ng=ng, F=F, K=K, P=P, m=m)
if __name__ == '__main__': main(*map(float, sys.argv[1:]))
