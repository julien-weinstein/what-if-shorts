# Buildings made of real parts, on the GPU (Warp). Every part (stud, board, sheet, pane, brick, sofa) is a flat outline with a thickness, a rigid body; long boards are cut into lengths whose
# ends are jagged splinters that fit together. Joints are springs that bend for good (nails, plaster, steel) and then tear. Contact: small balls spread over every part. Units m, kg, s.
# Checks: python build.py rest | plank | drop
import numpy as np, warp as wp, math, sys, time; from scipy.spatial import cKDTree
wp.init()
#          density, bend strength Pa, bend for good before breaking (rad), balls' friction
MAT = dict(stud=(480, 4.0e7, .05), board=(480, 3.5e7, .06), roof=(900, 1.5e7, .03), glass=(2500, 4e7, .002), brick=(1900, 6e5, .002), plaster=(800, 3e6, .02), steel=(7850, 2.5e8, 1.2), sheet=(7850, 2.5e8, 2.), soft=(90, 1e6, 1.5), white=(700, 2e7, .4), floor=(550, 3.5e7, .05), body=(900, 5e7, .5), light=(28, 1e6, .5), slab=(2400, 6e6, .01))
NAMES = list(MAT)
#          joint between two different parts: pull N, turn N m, bend for good before tearing (rad)
def joint(a, b):
    s = {a, b}
    if 'glass' in s: return (300., 6., .04)
    if s == {'brick'}: return (9000., 90., .015)
    if 'brick' in s: return (1500., 30., .02)
    if 'light' in s: return (60., 2., .3)
    if 'soft' in s or 'white' in s: return (250., 5., .3)
    if s <= {'steel', 'sheet'}: return (3.0e4, 1.5e3, .35)
    if s == {'stud'}: return (4500., 160., .35)
    if 'roof' in s: return (900., 20., .4)
    if 'plaster' in s: return (500., 12., .15)
    return (1900., 45., .5)
class Kit:
    def __init__(S, seed=0): S.r = np.random.default_rng(seed); S.poly, S.t, S.X, S.Q, S.mat, S.mem, S.J, S.uv0 = [], [], [], [], [], [], [], []; S.nm = 0
    def part(S, P, t, o, ex, ey, mat, mem=None):      # outline P (m x 2) in the plane ex, ey through o
        P = np.asarray(P, float); x, y = P[:, 0], P[:, 1]; X, Y = np.roll(x, -1), np.roll(y, -1); cr = x * Y - X * y; A = cr.sum() / 2
        if abs(A) < 1e-7: return -1
        if A < 0: P = P[::-1]; x, y = P[:, 0], P[:, 1]; X, Y = np.roll(x, -1), np.roll(y, -1); cr = x * Y - X * y; A = cr.sum() / 2
        c = np.array([((x + X) * cr).sum(), ((y + Y) * cr).sum()]) / (6 * A); ex, ey = np.asarray(ex, float), np.asarray(ey, float); R = np.stack([ex, ey, np.cross(ex, ey)], 1); S.poly.append(P - c); S.uv0.append(c); S.t.append(t); S.X.append(np.asarray(o) + ex * c[0] + ey * c[1]); S.Q.append(R); S.mat.append(NAMES.index(mat))
        if mem is None: mem = S.nm; S.nm += 1
        S.mem.append(mem); return len(S.poly) - 1
    def box(S, c, size, mat, yaw=0., sub=(1, 1)):      # flat box; size = (x, y, z); drawn as an outline in x-y with z as thickness
        a = math.radians(yaw); ex, ey = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); w, d, h = size; return S.part([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)], h, c, ex, ey, mat)
    def plank(S, a, b, w, t, n, mat, seg=.8, jag=1.6):      # board from a to b, width w, thickness t, face pointing along n; grain runs along it
        a, b, n = np.asarray(a, float), np.asarray(b, float), np.asarray(n, float); L = np.linalg.norm(b - a); ex = (b - a) / L; n = n - ex * (n @ ex); n /= np.linalg.norm(n); ey = np.cross(n, ex); k = max(1, int(round(L / seg * S.r.uniform(.8, 1.2)))); cut = [None] * (k + 1); at = np.linspace(0, L, k + 1); at[1:-1] += S.r.uniform(-.3, .3, k - 1) * L / k; m = 7
        for i in range(k + 1): z = np.zeros(m) if i in (0, k) else np.clip(S.r.uniform(-1, 1, m) * jag * w * .5 * np.where(np.arange(m) % 2, 1, .35), -.42 * L / k, .42 * L / k); cut[i] = np.stack([at[i] + z, np.linspace(-w / 2, w / 2, m)], 1) if i not in (0, k) else np.array([[at[i], -w / 2], [at[i], w / 2]])
        S.nm += 1; mem = S.nm - 1; I = [S.part(np.concatenate([cut[i], cut[i + 1][::-1]]), t, a, ex, ey, mat, mem) for i in range(k)]; sg, ben = MAT[mat][1:3]; W = w * t * min(w, t) / 6
        for i in range(k - 1): S.J.append((I[i], I[i + 1], a + ex * at[i + 1], sg * w * t * .5, sg * W, ben))
        return I
    def pane(S, o, ex, ey, w, h, t=.004, n=9, mat='glass'):      # window: shards fanning out from a random point
        ex, ey = np.asarray(ex, float), np.asarray(ey, float); c = np.array([w, h]) * S.r.uniform(.3, .7, 2); per = 2 * (w + h); s = np.sort((np.arange(n) + S.r.uniform(-.3, .3, n)) / n * per % per)
        def at(q): q = q % per; return np.array([q, 0]) if q < w else np.array([w, q - w]) if q < w + h else np.array([w - (q - w - h), h]) if q < 2 * w + h else np.array([0, per - q])
        cor = [0, w, w + h, 2 * w + h]; S.nm += 1; mem = S.nm - 1; O = []
        for i in range(n):
            a, b = s[i], s[(i + 1) % n] + (per if i == n - 1 else 0); mid = [q + k * per for k in (0, 1) for q in cor if a < q + k * per < b]; P = [at(a), *[at(q) for q in mid], at(b)]; f = S.r.uniform(.35, .7); inn = [c + (p - c) * f for p in (P[0], P[-1])]; O.append((S.part([inn[0], *P, inn[1]], t, o, ex, ey, mat, mem), S.part([c, inn[0], inn[1]], t, o, ex, ey, mat, mem)))
        m = o + ex * c[0] + ey * c[1]
        for i in range(n): S.J.append((O[i][0], O[(i + 1) % n][0], None, 260., 3.5, .015)); S.J.append((O[i][0], O[i][1], None, 260., 3.5, .015)); S.J.append((O[i][1], O[(i + 1) % n][1], None, 260., 3.5, .015))
        return O
    def tiles(S, o, ex, ey, W, H, w, h, t, mat, mask=None, stag=.5):      # bricks or shingles over a face, centre plane through o
        ex, ey = np.asarray(ex, float), np.asarray(ey, float); S.nm += 0
        for j in range(int(round(H / h))):
            x = -(j % 2) * stag * w
            while x < W - 1e-6:
                a, b = max(0, x), min(W, x + w); x += w
                if b - a > .15 * w and (mask is None or mask((a + b) / 2, (j + .5) * h)): S.part([(a, j * h), (b, j * h), (b, (j + 1) * h), (a, (j + 1) * h)], t, o, ex, ey, mat)
    def arrays(S, r=.045, reach=.035, fix=lambda x: np.zeros(len(x), bool), jf=None):
        jf = jf or joint; n = len(S.poly); X = np.array(S.X); R = np.array(S.Q); A = np.zeros(n); I = np.zeros((n, 3)); sp = []; so = []
        for i, P in enumerate(S.poly):
            x, y = P[:, 0], P[:, 1]; Xx, Y = np.roll(x, -1), np.roll(y, -1); cr = x * Y - Xx * y; A[i] = cr.sum() / 2; m = MAT[NAMES[S.mat[i]]][0] * A[i] * S.t[i]; ixx = m * ((y * y + y * Y + Y * Y) * cr).sum() / 12 / A[i]; iyy = m * ((x * x + x * Xx + Xx * Xx) * cr).sum() / 12 / A[i]; tt = m * S.t[i] ** 2 / 12; I[i] = ixx + tt, iyy + tt, ixx + iyy; I[i] = np.maximum(I[i], m * (.5 * r) ** 2)
            lo, hi = P.min(0), P.max(0); d = 3.2 * r; g = [np.linspace(l + min(.8 * r, (h - l) / 2), h - min(.8 * r, (h - l) / 2), max(1, int(math.ceil((h - l - 1.6 * r) / d)) + 1)) if h - l > 1.7 * r else np.array([(l + h) / 2]) for l, h in zip(lo, hi)]; G = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 2)
            ins = np.zeros(len(G), bool)
            for (x1, y1), (x2, y2) in zip(P, np.roll(P, -1, 0)): c = (y1 > G[:, 1]) != (y2 > G[:, 1]); ins ^= c & (G[:, 0] < (x2 - x1) * (G[:, 1] - y1) / (y2 - y1 + 1e-12) + x1)
            G = G[ins] if ins.any() else np.zeros((1, 2)); zs = [0.] if S.t[i] < 2.2 * r else np.linspace(-S.t[i] / 2 + r, S.t[i] / 2 - r, max(2, int(S.t[i] / (3.2 * r)) + 1))
            for z in zs: sp.append(np.c_[G, np.full(len(G), z)]); so.append(np.full(len(G), i))
        s = np.concatenate(sp); so = np.concatenate(so); w = X[so] + np.einsum('nij,nj->ni', R[so], s); mem = np.array(S.mem); T = np.array(S.t); M = np.array([MAT[NAMES[k]][0] for k in S.mat]) * A * T; J = list(S.J)
        tr = cKDTree(w); pr = tr.query_pairs(2 * r + reach + .06, output_type='ndarray') if reach > -5 else np.zeros((0, 2), int); a, b = so[pr[:, 0]], so[pr[:, 1]]; k = mem[a] != mem[b]; pr, a, b = pr[k], a[k], b[k]; dist = np.linalg.norm(w[pr[:, 0]] - w[pr[:, 1]], axis=1)      # nail parts that touch
        def gap(i, j, p):      # distance from point p to part j (as a slab outline box)
            q = np.einsum('nji,nj->ni', R[j], p - X[j]); lo = np.array([S.poly[u].min(0) for u in j]).reshape(-1, 2); hi = np.array([S.poly[u].max(0) for u in j]).reshape(-1, 2); e = np.maximum(np.maximum(lo - q[:, :2], q[:, :2] - hi), 0); return np.sqrt((e ** 2).sum(1) + np.maximum(np.abs(q[:, 2]) - T[j] / 2, 0) ** 2)
        if len(pr):
            g = np.minimum(gap(a, b, w[pr[:, 0]]) - T[a] / 2, gap(b, a, w[pr[:, 1]]) - T[b] / 2); ok = g < reach; pr, a, b = pr[ok], a[ok], b[ok]; key = np.minimum(a, b).astype(np.int64) * n + np.maximum(a, b); u, inv = np.unique(key, return_inverse=True); c = np.zeros((len(u), 3)); cnt = np.bincount(inv); np.add.at(c, inv, (w[pr[:, 0]] + w[pr[:, 1]]) / 2); c /= cnt[:, None]
            for q, p, z in zip(u, c, cnt): i, j = int(q // n), int(q % n); F, tq, be = jf(NAMES[S.mat[i]], NAMES[S.mat[j]]); f = min(3., .7 + .3 * z); J.append((i, j, p, F * f, tq * f, be))
        ja, jb = np.array([j[0] for j in J]), np.array([j[1] for j in J]); jp = np.array([(X[j[0]] + X[j[1]]) / 2 if j[2] is None else j[2] for j in J]); st = np.array([j[3:] for j in J]); st[:, :2] *= S.r.lognormal(0, .3, len(J))[:, None]
        return dict(X=X, R=R, M=M, I=I, mat=np.array(S.mat), mem=mem, T=T, A=A, poly=np.concatenate(S.poly), po=np.cumsum([0] + [len(p) for p in S.poly]), uv0=np.array(S.uv0), s=s, so=so, w=w, ja=ja, jb=jb, jp=jp, js=st, r=r, fix=fix(X))
V3 = wp.array(dtype=wp.vec3); Q4 = wp.array(dtype=wp.quat); I1 = wp.array(dtype=wp.int32); F1 = wp.array(dtype=wp.float32)
@wp.kernel
def joints(ja: I1, jb: I1, pa: V3, pb: V3, q0: Q4, k: F1, kr: F1, c: F1, cr: F1, Fm: F1, Tm: F1, be: F1, x: V3, q: Q4, v: V3, w: V3, bent: V3, used: F1, on: I1, f: V3, tq: V3, soft: wp.float32):
    n = wp.tid()
    if on[n] == 0: return
    a = ja[n]; b = jb[n]; ra = wp.quat_rotate(q[a], pa[n]); rb = wp.quat_rotate(q[b], pb[n]); d = x[b] + rb - x[a] - ra; u = v[b] + wp.cross(w[b], rb) - v[a] - wp.cross(w[a], ra); Fe = d * k[n]; L = wp.length(Fe)
    if L > Fm[n] * soft: on[n] = 0; return
    F = Fe + u * c[n]; r = wp.mul(q[b], wp.mul(q0[n], wp.quat_inverse(q[a])))      # turn of b against a since the start, in world directions
    if r[3] < 0.0: r = -r
    th = wp.vec3(r[0], r[1], r[2]) * 2.0; loc = wp.quat_rotate_inv(q[a], th); e = loc - bent[n]; T = wp.length(e) * kr[n]
    if T > Tm[n] * soft:
        over = wp.length(e) - Tm[n] / kr[n]; bent[n] = bent[n] + wp.normalize(e) * over; used[n] = used[n] + over; e = loc - bent[n]
        if used[n] > be[n]: on[n] = 0; return
    G = wp.quat_rotate(q[a], e) * kr[n] + (w[b] - w[a]) * cr[n]
    wp.atomic_add(f, a, F); wp.atomic_sub(f, b, F); wp.atomic_add(tq, a, wp.cross(ra, F) + G); wp.atomic_sub(tq, b, wp.cross(rb, F) + G)
@wp.kernel
def place(s: V3, so: I1, x: V3, q: Q4, y: V3): i = wp.tid(); y[i] = x[so[i]] + wp.quat_rotate(q[so[i]], s[i])
@wp.kernel
def touch(grid: wp.uint64, y: V3, y0: V3, so: I1, rad: F1, rm: wp.float32, x: V3, v: V3, w: V3, m: F1, ns: F1, ck: wp.float32, dt: wp.float32, mu: wp.float32, floor: wp.float32, f: V3, tq: V3, gmu: wp.float32):
    i = wp.hash_grid_point_id(grid, wp.tid()); a = so[i]; p = y[i]; ra = p - x[a]; va = v[a] + wp.cross(w[a], ra); Q = wp.hash_grid_query(grid, p, rad[i] + rm); j = wp.int32(0); F = wp.vec3(0.0); G = wp.vec3(0.0)
    while wp.hash_grid_query_next(Q, j):
        b = so[j]
        if b == a: continue
        d = p - y[j]; l = wp.length(d); l0 = wp.length(y0[i] - y0[j]); lim = wp.min(rad[i] + rad[j], wp.max(l0 * .98, .2 * (rad[i] + rad[j])))
        if l < lim and l > 1.0e-7:
            n = d / l; ma = m[a] / ns[a]; mb = m[b] / ns[b]; mm = m[a] * m[b] / (m[a] + m[b]); mm = wp.min(mm, 3.0 * (ma + mb)); u = va - v[b] - wp.cross(w[b], y[j] - x[b]); un = wp.dot(u, n); fn = mm * ck * (lim - l)
            if un > 0.0: fn = fn * .25
            fn = wp.max(0.0, fn - .1 * mm / dt * wp.min(un, 0.0)); ut = u - n * un; lt = wp.length(ut) + 1.0e-9; c = n * fn - ut / lt * wp.min(mu * fn, .15 * mm / dt * lt); F = F + c; G = G + wp.cross(ra, c)
    z = floor + rad[i] * .6 - p[2]
    if z > 0.0: mm = m[a] / ns[a] * 1.5; fn = mm * ck * z; fn = wp.where(va[2] > 0.0, fn * .2, fn) - .2 * mm / dt * wp.min(va[2], 0.0); h = wp.vec3(va[0], va[1], 0.0); lh = wp.length(h) + 1.0e-9; c = wp.vec3(0.0, 0.0, fn) - h / lh * wp.min(gmu * fn, .2 * mm / dt * lh); F = F + c; G = G + wp.cross(ra, c)
    wp.atomic_add(f, a, F); wp.atomic_add(tq, a, G)
@wp.kernel
def move(x: V3, q: Q4, v: V3, w: V3, m: F1, I: V3, fix: I1, ext: V3, ar: V3, wind: wp.vec3, f: V3, tq: V3, dt: wp.float32, g: wp.float32, calm: wp.float32, etq: V3, own: wp.float32, wl: F1, wd: F1, vm: wp.float32):
    i = wp.tid(); F = f[i] + ext[i]; T = tq[i] + etq[i]; f[i] = wp.vec3(0.0); tq[i] = wp.vec3(0.0)
    if fix[i] == 1: return
    r = wp.quat_rotate_inv(q[i], wind - v[i]); D = wp.quat_rotate(q[i], wp.vec3(r[0] * wp.abs(r[0]) * ar[i][0], r[1] * wp.abs(r[1]) * ar[i][1], r[2] * wp.abs(r[2]) * ar[i][2])) * (.7 * own)      # air drag, face by face
    ld = wp.length(D); lm = m[i] / dt * .5 * wp.length(r)
    if ld > lm: D = D * (lm / ld)
    v[i] = (v[i] + ((F + D) / m[i] - wp.vec3(0.0, 0.0, g)) * dt) * calm; sp = wp.length(v[i])
    if sp > vm: v[i] = v[i] * (vm / sp)      # nothing leaves much faster than what hit it
    L = wp.quat_rotate_inv(q[i], T); W = wp.quat_rotate_inv(q[i], w[i]); W = W + wp.cw_div(L - wp.cross(W, wp.cw_mul(I[i], W)) * .0, I[i]) * dt; l = wp.length(W)
    W = W / (1.0 + wd[i] * l * dt)      # air brakes the turning of a plate (grows with the square of the spin)
    l = wp.length(W)
    if l > wl[i]: W = W * (wl[i] / l)
    w[i] = wp.quat_rotate(q[i], W) * calm * (1.0 - .4 * dt); x[i] = x[i] + v[i] * dt; q[i] = wp.normalize(q[i] + wp.quat(w[i][0], w[i][1], w[i][2], 0.0) * q[i] * (.5 * dt))
def m2q(R):      # rotation matrices -> quaternions x y z w
    from scipy.spatial.transform import Rotation as Ro; return Ro.from_matrix(R).as_quat()
class World:
    def __init__(S, A, dt=1e-4, floor=0., mu=.5, dev=None):
        S.d = dev or ('cuda:0' if wp.is_cuda_available() else 'cpu'); S.A = A; S.dt = dt; S.floor = floor; S.mu = mu; f = lambda a, t=wp.float32: wp.array(np.asarray(a, 'i4' if t == wp.int32 else 'f4'), dtype=t, device=S.d); n = S.n = len(A['X']); q = m2q(A['R']); S.x, S.q, S.v, S.w = f(A['X'], wp.vec3), f(q, wp.quat), f(np.zeros((n, 3)), wp.vec3), f(np.zeros((n, 3)), wp.vec3); S.m, S.I, S.fix = f(A['M']), f(A['I'], wp.vec3), f(A['fix'], wp.int32)
        S.f, S.tq, S.ext, S.etq = [f(np.zeros((n, 3)), wp.vec3) for _ in range(4)]; S.own = 1.; b = np.array([A['poly'][i:j].max(0) - A['poly'][i:j].min(0) for i, j in zip(A['po'], A['po'][1:])]); S.ar = f(np.stack([b[:, 1] * A['T'], b[:, 0] * A['T'], A['A']], 1), wp.vec3); S.s, S.so = f(A['s'], wp.vec3), f(A['so'], wp.int32); S.y, S.y0 = f(A['w'], wp.vec3), f(A['w'], wp.vec3); rad = A.get('rad', np.full(len(A['s']), A['r'])); S.rad = f(rad); S.rm = float(rad.max()); S.ns = f(np.bincount(A['so'], minlength=n)); S.sa = f((A['A'] / np.bincount(A['so'], minlength=n))[A['so']]); S.wl = f(np.full(n, 120.)); S.wd = f(np.zeros(n)); S.g = wp.HashGrid(128, 128, 64, device=S.d); S.ck = .06 / dt ** 2
        a, b, p = A['ja'], A['jb'], A['jp']; mm = A['M'][a] * A['M'][b] / (A['M'][a] + A['M'][b]); T = lambda i: np.einsum('nji,nj->ni', A['R'][i], p - A['X'][i]); pa, pb = T(a), T(b); Ia, Ib = A['I'][a].min(1), A['I'][b].min(1); mi = np.minimum(1 / (1 / A['M'][a] + (pa ** 2).sum(1) / Ia), 1 / (1 / A['M'][b] + (pb ** 2).sum(1) / Ib)); deg = np.maximum(np.bincount(np.r_[a, b], minlength=n)[a], np.bincount(np.r_[a, b], minlength=n)[b])
        k = mi / deg * .5 / dt ** 2; kr = np.minimum(Ia, Ib) / deg * .25 / dt ** 2; from scipy.spatial.transform import Rotation as Ro; q0 = (Ro.from_quat(q[b]).inv() * Ro.from_quat(q[a])).as_quat(); js = A['js']; fx = A.get('flex')      # flex = (metres, radians) a joint gives before it reaches its strength: stops stiff joints snapping at a fraction of a millimetre
        S.J = [f(a, wp.int32), f(b, wp.int32), f(pa, wp.vec3), f(pb, wp.vec3), f(q0, wp.quat), f(np.minimum(k, js[:, 0] / fx[0]) if fx else k), f(np.minimum(kr, js[:, 1] / fx[1]) if fx else kr), f(.35 * k * dt), f(.35 * kr * dt), f(js[:, 0]), f(js[:, 1]), f(js[:, 2])]; S.bent, S.used, S.on = f(np.zeros((len(a), 3)), wp.vec3), f(np.zeros(len(a))), f(np.ones(len(a)), wp.int32); S.t = 0.
    def run(S, T, g=9.81, wind=(0, 0, 0), soft=1., calm=1., act=None):
        n = max(1, int(round(T / S.dt))); L = lambda k, m, a: wp.launch(k, m, a, device=S.d); W = wp.vec3(*map(float, wind))
        for i in range(n):
            if act and i % getattr(S, "every", 5) == 0: act(S, S.t + i * S.dt)
            L(joints, len(S.J[0]), [*S.J, S.x, S.q, S.v, S.w, S.bent, S.used, S.on, S.f, S.tq, soft]); L(place, len(S.s), [S.s, S.so, S.x, S.q, S.y])
            if i % getattr(S, 'gn', 10) == 0: S.g.build(S.y, 2.05 * S.rm)
            L(touch, len(S.s), [S.g.id, S.y, S.y0, S.so, S.rad, S.rm, S.x, S.v, S.w, S.m, S.ns, S.ck, S.dt, S.mu, S.floor, S.f, S.tq, getattr(S, 'gmu', .65)]); L(move, S.n, [S.x, S.q, S.v, S.w, S.m, S.I, S.fix, S.ext, S.ar, W, S.f, S.tq, S.dt, g, calm, S.etq, S.own, S.wl, S.wd, getattr(S, 'vm', 1e9)])
        S.t += T
    def tame(S, edge):      # no edge turns faster than `edge` m/s, and turning plates are braked by the air (torque = .6 rho Cd A r^3 w^2 / 2)
        A = S.A; r = np.array([np.ptp(A['poly'][i:j], axis=0).max() / 2 for i, j in zip(A['po'], A['po'][1:])]); S.wl.assign(np.minimum(120., edge / np.maximum(r, .05)).astype('f4')); S.wd.assign((.6 * 1.2 * 1.2 * .5 * A['A'] * r ** 3 / A['I'].min(1)).astype('f4'))
    def settle(S, T=.4): S.run(T, soft=1e6, calm=1 - 4 * S.dt * 5); S.v.zero_(); S.w.zero_(); S.t = 0.
    def state(S): return S.x.numpy(), S.q.numpy(), S.on.numpy()
    def energy(S): A = S.A; v, w = S.v.numpy(), S.w.numpy(); return (.5 * A['M'] * (v ** 2).sum(1)).sum() + 9.81 * (A['M'] * S.x.numpy()[:, 2]).sum()
def house(K, W=8.4, D=7., H=2.7, z0=0., pitch=38., shed=False, chimney=True, inside=True):      # timber house on a floor deck, front door towards -y
    r = K.r; st = .6; x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2; zf = z0 + (.0 if shed else .28); up = np.array([0, 0, 1.]); th = .022
    if not shed:
        for y in np.arange(y0 + .02, y1, .55): K.plank((x0, y, z0 + .12), (x1, y, z0 + .12), .20, .05, (0, 1, 0), 'stud', 1.6)
    for x in np.arange(x0 + .1, x1, .2): K.plank((x, y0, zf - .02), (x, y1, zf - .02), .198, .025, up, 'floor', 1.1)
    op = [('y', y0, -.5, .5, 0, 2.1, 'door'), ('y', y0, -3.2, -1.7, .9, 2.1, 'win'), ('y', y0, 1.7, 3.2, .9, 2.1, 'win'), ('y', y1, -2.6, -1.1, .9, 2.1, 'win'), ('y', y1, 1.1, 2.6, .9, 2.1, 'win'), ('x', x0, -.8, .8, .9, 2.1, 'win'), ('x', x1, -.8, .8, .9, 2.1, 'win')] if not shed else [('y', y0, -.45, .45, 0, 1.95, 'door'), ('x', x0, -.35, .35, 1., 1.6, 'win')]
    rise = math.tan(math.radians(pitch)) * D / 2
    for ax, c, a0, a1 in (('y', y0, x0, x1), ('y', y1, x0, x1), ('x', x0, y0, y1), ('x', x1, y0, y1)):
        out = np.sign(c); P = (lambda u, z, o=0.: np.array([u, c + out * o, zf + z])) if ax == 'y' else (lambda u, z, o=0.: np.array([c + out * o, u, zf + z])); nr = np.array([0, out, 0.]) if ax == 'y' else np.array([out, 0, 0.]); O = [o for o in op if o[0] == ax and o[1] == c]; al = np.array([1., 0, 0]) if ax == 'y' else np.array([0, 1., 0]); top = lambda u: H if ax == 'y' else H + max(0, rise * (1 - abs(u) / (D / 2)))
        inn = lambda u, z, e=0.: any(o[2] - e < u < o[3] + e and o[4] - e < z < o[5] + e for o in O)
        K.plank(P(a0, .025), P(a1, .025), .09, .045, up, 'stud', 1.8); K.plank(P(a0, H - .02), P(a1, H - .02), .09, .045, up, 'stud', 1.8)
        for u in np.linspace(a0 + .03, a1 - .03, int((a1 - a0) / st) + 1):
            cu = [0.05, H - .045]; o = [q for q in O if q[2] - .02 < u < q[3] + .02]
            for s0, s1 in ([(cu[0], o[0][4]), (o[0][5], cu[1])] if o else [(cu[0], cu[1])]):
                if s1 - s0 > .12: K.plank(P(u, s0), P(u, s1), .045 if ax == 'x' else .045, .09, nr, 'stud', 1.0)
            if ax == 'x' and top(u) - H > .25: K.plank(P(u, H), P(u, top(u) - .12), .045, .09, nr, 'stud', 1.0)
        for o in O:
            for u in (o[2], o[3]): K.plank(P(u, max(.05, o[4] - .05)), P(u, o[5] + .05), .05, .1, nr, 'stud', 1.2)
            K.plank(P(o[2], o[5]), P(o[3], o[5]), .05, .1, nr, 'stud', 1.2)
            if o[6] == 'win': K.plank(P(o[2], o[4]), P(o[3], o[4]), .05, .12, nr, 'stud', 1.2); m = (o[2] + o[3]) / 2; [K.pane(P(q + .03, o[4] + .03, .02), al, up, (o[3] - o[2]) / 2 - .06, o[5] - o[4] - .06) for q in (o[2], m)]; K.plank(P(m, o[4]), P(m, o[5]), .05, .05, nr, 'stud', 1.5)
            q = .086; [K.plank(P(o[2] - .10, z, q), P(o[3] + .10, z, q), .13, .025, nr, 'white', 1.6) for z in ((o[4] - .03, o[5] + .04) if o[6] == 'win' else (o[5] + .04,))]; [K.plank(P(u, o[4] + (.04 if o[6] == 'win' else 0), q), P(u, o[5] - .03, q), .10, .025, nr, 'white', 1.2) for u in (o[2] - .02, o[3] + .02)]
            if o[6] != 'win': K.plank(P((o[2] + o[3]) / 2, .02, .02), P((o[2] + o[3]) / 2, o[5] - .02, .02), o[3] - o[2] - .06, .04, nr, 'white', 1.1, .3)
        bw = .185; z = bw / 2; i = 0
        while z < (H if ax == 'y' else H + rise) + .02:      # boards outside, sheets of plaster inside
            half = (a1 - a0) / 2 if z < H or ax == 'y' else (D / 2) * (1 - (z - H) / rise)
            if half < .15: break
            e = [-half - (.06 if z < H else 0)]; 
            while e[-1] < half: e.append(min(half + (.06 if z < H else 0), e[-1] + r.uniform(1.5, 2.6)))
            for u, v in zip(e, e[1:]):
                L = [(u, v)]
                for o in O:
                    if o[4] - bw * .4 < z < o[5] + bw * .4: L = [q for s in L for q in ((s[0], min(s[1], o[2])), (max(s[0], o[3]), s[1])) if q[1] - q[0] > .08]
                for s in L: K.plank(P(s[0], z, .045 + th / 2 + .002), P(s[1], z, .045 + th / 2 + .002), bw * .985, th, nr, 'board', .75)
            z += bw; i += 1
        if not shed:
            for u in np.arange(a0 + .06, a1 - .06, .9):
                for zz in (0.05, 1.35):
                    if not inn(min(u + .45, a1 - .3), zz + .6, .3): K.part([(0, 0), (min(.89, a1 - u - .06), 0), (min(.89, a1 - u - .06), 1.28), (0, 1.28)], .012, P(u, zz, -.055), al, up, 'plaster')
    ov = .35 if not shed else .15; a = math.radians(pitch); ca, sa = math.cos(a), math.sin(a); L = (D / 2 + ov) / ca; ztop = zf + H + rise + .06
    K.plank((x0 - ov, 0, ztop - .02), (x1 + ov, 0, ztop - .02), .16, .04, (0, 1, 0), 'stud', 1.6)
    for s in (-1, 1):
        dn = np.array([0, s * ca, -sa]); nn = np.array([0, s * sa, ca]); o = np.array([0, 0, ztop])
        for x in np.linspace(x0, x1, int(W / .6) + 1): K.plank(o + [x, 0, 0] + dn * .03, o + [x, 0, 0] + dn * L, .045, .14, nn, 'stud', 1.2)
        if not shed:
            for x in np.linspace(x0, x1, int(W / 1.2) + 1): K.plank((x, 0, zf + H + .02), (x, s * D / 2, zf + H + .02), .14, .045, (1, 0, 0), 'stud', 1.3)
        q = .10
        while q < L: K.plank(o + [x0 - ov, 0, 0] + dn * q + nn * .085, o + [x1 + ov, 0, 0] + dn * q + nn * .085, .17, .022, nn, 'board', 1.1); q += .19
        K.tiles(o + [x0 - ov, 0, 0] + dn * L + nn * .108, (1, 0, 0), -dn, W + 2 * ov, L, .5 if not shed else .4, .30, .012, 'roof')
    if chimney and not shed:
        for z in np.arange(zf + H + rise * .45, ztop + .9, .11):
            j = int(round(z / .11)); c = np.array([W * .27, D * .16]); [K.box((c[0] + dx * (1 if j % 2 else 1), c[1] + dy, z), (sx, sy, .105), 'brick') for dx, dy, sx, sy in ((-.2, .11, .22, .44), (.2, -.11, .22, .44), (.09, .22, .36, .22), (-.09, -.22, .36, .22))]
    if inside:
        F = lambda x, y, z, s, m, w=0: K.box((x, y, zf + z), s, m, w); F(-2.6, 1.6, .28, (2., .9, .45), 'soft', 8); F(-2.6, 2.05, .62, (2., .25, .6), 'soft', 8); F(2.7, 1.9, .3, (2., 1.5, .4), 'soft'); F(3.5, -1.8, .9, (.65, .65, 1.7), 'white'); F(2.75, -1.8, .45, (.6, .6, .86), 'white'); F(-3., -1.6, .3, (1.6, .75, .5), 'white', 90); F(-.9, 1.1, .72, (1.5, .85, .05), 'floor', 12)
        for i, j in ((-.6, .3), (.6, .3), (-.6, -.3), (.6, -.3)): F(-.9 + i, 1.1 + j, .36, (.07, .07, .68), 'floor')
def cyl(K, c, R, L, axis, mass, t='body'):      # smooth body that rams things (the bottle); returns its number
    ex = np.asarray(axis, float); i = K.part([(-L / 2, -R), (L / 2, -R), (L / 2, R), (-L / 2, R)], 2 * R, c, ex, np.cross([0, 0, 1.], ex) if abs(ex[2]) < .9 else np.array([0, 1., 0]), t); K.J = [j for j in K.J if i not in j[:2]]; return i
if __name__ == '__main__':
    m = sys.argv[1]; t0 = time.time(); K = Kit(1)
    if m == 'plank':      # a 45 x 95 mm stud held at one end and loaded at the other must break when load x arm reaches the joint's strength
        K.plank((0, 0, 1), (2.4, 0, 1), .045, .095, (0, 0, 1), 'stud', .6); A = K.arrays(); n = len(A['X']); A['fix'] = np.arange(n) == 0; S = World(A); e = np.zeros((n, 3), 'f4'); arm = A['X'][-1, 0] - A['jp'][:, 0]
        for F in range(20, 6000, 20):
            e[-1, 2] = -F; S.ext.assign(e); S.run(.02, g=0.)
            if not S.on.numpy().all(): print('breaks at', F, 'N, by hand', round(float((A['js'][:, 1] / arm).min())), 'N'); break
    if m == 'who':
        house(K); A = K.arrays(fix=lambda X: X[:, 2] < .2); S = World(A); S.settle(.3); S.run(.3); on = S.on.numpy() == 0; from collections import Counter; print(Counter(tuple(sorted((NAMES[A['mat'][i]], NAMES[A['mat'][j]]))) for i, j in zip(A['ja'][on], A['jb'][on]))); v = np.linalg.norm(S.v.numpy(), axis=1) > .3; print(Counter(NAMES[i] for i in A['mat'][v]), np.round(A['X'][v][:15], 1).tolist())
    if m in ('rest', 'drop'):
        house(K); A = K.arrays(fix=(lambda X: X[:, 2] < .2) if m == 'rest' else (lambda X: np.zeros(len(X), bool))); print('parts', len(A['X']), 'joints', len(A['ja']), 'balls', len(A['s']), 'mass t', round(A['M'].sum() / 1000, 2), f'{time.time() - t0:.0f}s', flush=True); S = World(A); S.settle(.3); x0 = S.x.numpy().copy()
        lo = np.bincount(np.r_[A['ja'], A['jb']], minlength=S.n) == 0; print('parts without any joint', lo.sum(), [NAMES[i] for i in A['mat'][lo]][:12], np.round(A['X'][lo][:12], 1).tolist())
        if m == 'drop': S.v.assign(np.tile([0, 0, -18.], (S.n, 1)).astype('f4')); e0 = S.energy()
        for k in range(6): S.run(.1); x, q, on = S.state(); print(f't {S.t:.1f} broken {(on == 0).mean():.3f} mean height {(x[:, 2] * A["M"]).sum() / A["M"].sum():.2f} fastest {np.linalg.norm(S.v.numpy(), axis=1).max():.1f} moved mm {np.median(np.linalg.norm(x - x0, axis=1)) * 1000:.1f}' + (f' energy {S.energy() / e0:.3f}' if m == 'drop' else '') + f' {time.time() - t0:.0f}s', flush=True)
