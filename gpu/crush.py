# Metal that bends, folds, tears and grinds, on the GPU (NVIDIA Warp). Nodes joined by springs (edges + diagonals resist stretch, second neighbours resist bending), each with its own yield and breaking strain;
# nodes also collide with each other and with the tools. The tools are driven by a motor with limited torque: load comes from the forces on the nodes, so it can slow down and jam. Units m, kg, s.
import numpy as np, warp as wp, math, time
wp.init(); wp.config.quiet = True
class Body:      # collects sheets and solids into one list of nodes, springs and triangles
    def __init__(S): S.X, S.M, S.K, S.F, S.I, S.J, S.k, S.y, S.b, S.T = [], [], [], [], [], [], [], [], [], []; S.n = 0
    def add(S, X, m, part):
        X = np.asarray(X, float); o = S.n; S.X.append(X); S.M.append(np.broadcast_to(m, len(X)).astype(float)); S.K.append(np.full(len(X), part)); S.n += len(X); return o
    def spring(S, i, j, k, y, b, t=0): i = np.asarray(i).ravel(); S.I.append(i); S.J.append(np.asarray(j).ravel()); S.k.append(np.full(len(i), float(k))); S.y.append(np.full(len(i), float(y))); S.b.append(np.full(len(i), float(b))); S.T.append(np.full(len(i), t))
    def patch(S, P, rho, c, part, y=.02, b=.25, bend=.8, closed=(False, False), th=0.):      # P (nu, nv, 3) grid of points; rho kg/m2 ; c wave speed (stiffness): k L = m c^2
        if th:      # a plate with real thickness: two layers tied together, so it resists bending
            U = np.gradient(P, axis=0) if not closed[0] else np.roll(P, -1, 0) - np.roll(P, 1, 0); V = np.gradient(P, axis=1) if not closed[1] else np.roll(P, -1, 1) - np.roll(P, 1, 1); n = np.cross(U, V); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12; kw = dict(y=y, b=b, bend=bend, closed=closed)
            A = S.patch(P + n * th / 2, rho / 2, c, part, **kw); B = S.patch(P - n * th / 2, rho / 2, c, part, **kw); E = float(S.k[-1].max()) / bend; S.spring(A, B, E, y, b); S.spring(A[:-1], B[1:], E * .7, y, b); S.spring(A[1:], B[:-1], E * .7, y, b); S.spring(A[:, :-1], B[:, 1:], E * .7, y, b); S.spring(A[:, 1:], B[:, :-1], E * .7, y, b); return A
        nu, nv = P.shape[:2]; a = np.linalg.norm(np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0])); du = np.linalg.norm(np.diff(P, axis=0), axis=2); dv = np.linalg.norm(np.diff(P, axis=1), axis=2); A = float(np.median(du) * np.median(dv)); m = rho * A; o = S.add(P.reshape(-1, 3), m, part); g = np.arange(nu * nv).reshape(nu, nv) + o
        if closed[0]: g = np.concatenate([g, g[:1]]); 
        if closed[1]: g = np.concatenate([g, g[:, :1]], 1)
        E = m * c * c      # force per unit strain
        S.spring(g[:-1], g[1:], E, y, b); S.spring(g[:, :-1], g[:, 1:], E, y, b); S.spring(g[:-1, :-1], g[1:, 1:], E * .6, y, b); S.spring(g[1:, :-1], g[:-1, 1:], E * .6, y, b)
        S.spring(g[:-2], g[2:], E * bend, y * 1.2, 9., 1); S.spring(g[:, :-2], g[:, 2:], E * bend, y * 1.2, 9., 1)
        q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4); S.F.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])); return g
    def panel(S, o, u, v, h, *a, **k):      # flat sheet from corner o along vectors u, v
        o, u, v = (np.asarray(q, float) for q in (o, u, v)); nu, nv = [max(2, int(round(np.linalg.norm(q) / h)) + 1) for q in (u, v)]; return S.patch(o + np.linspace(0, 1, nu)[:, None, None] * u + np.linspace(0, 1, nv)[None, :, None] * v, *a, **k)
    def tube(S, a, e1, r, h, *k, cap=True, **kw):      # round tube from a to b, r a number or a list of radii along it
        a, e1 = np.asarray(a, float), np.asarray(e1, float); d = e1 - a; L = np.linalg.norm(d); d /= L; e = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); e /= np.linalg.norm(e); f = np.cross(d, e); r = np.atleast_1d(r).astype(float); n = max(2, int(L / h) + 1); u = np.linspace(0, 1, n); R = np.interp(u, np.linspace(0, 1, len(r)), r) if len(r) > 1 else np.full(n, r[0]); m = max(6, int(round(2 * math.pi * R.max() / h))); t = np.arange(m) * 2 * math.pi / m
        return S.patch(a + (u * L)[:, None, None] * d + R[:, None, None] * (np.cos(t)[None, :, None] * e + np.sin(t)[None, :, None] * f), *k, closed=(False, True), **kw)
    def solid(S, lo, hi, h, rho, c, part, y=.03, b=.18):      # block of metal: lattice through and through, drawn by its skin
        lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.maximum(2, np.round((hi - lo) / h).astype(int) + 1); G = np.stack(np.meshgrid(*[np.linspace(l, u, k) for l, u, k in zip(lo, hi, n)], indexing='ij'), -1); m = rho * np.prod(hi - lo) / np.prod(n); g = np.arange(np.prod(n)).reshape(n) + S.add(G.reshape(-1, 3), m, part); E = m * c * c
        for d in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1)]:
            s = tuple(slice(max(0, -q), k - max(0, q)) for q, k in zip(d, n)); t = tuple(slice(max(0, q), k - max(0, -q)) for q, k in zip(d, n)); S.spring(g[s], g[t], E * (1 if sum(map(abs, d)) == 1 else .5), y, b)
        for ax in range(3):
            for e in (0, -1): q = np.take(g, e, ax); q = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); S.F.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))
        return g
    def weld(S, h, c, y=.03, b=.12, reach=1.3):      # join nearby nodes of different patches
        from scipy.spatial import cKDTree
        X = np.concatenate(S.X); pid = np.concatenate([np.full(len(x), i) for i, x in enumerate(S.X)]); M = np.concatenate(S.M); p = cKDTree(X).query_pairs(h * reach, output_type='ndarray'); p = p[pid[p[:, 0]] != pid[p[:, 1]]]
        if len(p): m = np.minimum(M[p[:, 0]], M[p[:, 1]]); S.I.append(p[:, 0]); S.J.append(p[:, 1]); S.k.append(m * c * c * .5); S.y.append(np.full(len(p), y)); S.b.append(np.full(len(p), b)); S.T.append(np.zeros(len(p), int))
    def arrays(S): return dict(X=np.concatenate(S.X), M=np.concatenate(S.M), part=np.concatenate(S.K).astype(np.int16), F=np.concatenate(S.F).astype(np.int32), I=np.concatenate(S.I).astype(np.int32), J=np.concatenate(S.J).astype(np.int32), k=np.concatenate(S.k), y=np.concatenate(S.y), b=np.concatenate(S.b), T=np.concatenate(S.T).astype(np.int32))
@wp.struct
class Tool:      # twin-shaft shredder: shafts along y at x = -a and +a, height z0, discs alternate between them
    a: wp.float32; z0: wp.float32; R: wp.float32; hook: wp.float32; w: wp.float32; n: wp.int32; Rs: wp.float32; L: wp.float32; slope: wp.float32; top: wp.float32; kc: wp.float32; mu: wp.float32; floor: wp.float32; on: wp.int32; hx: wp.float32; hy: wp.float32; hr: wp.float32
@wp.kernel
def springs(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), I: wp.array(dtype=wp.int32), J: wp.array(dtype=wp.int32), k: wp.array(dtype=wp.float32), y: wp.array(dtype=wp.float32), b: wp.array(dtype=wp.float32), L0: wp.array(dtype=wp.float32), L: wp.array(dtype=wp.float32), c: wp.array(dtype=wp.float32), alive: wp.array(dtype=wp.int32), T: wp.array(dtype=wp.int32), f: wp.array(dtype=wp.vec3)):
    s = wp.tid()
    if alive[s] == 0: return
    i = I[s]; j = J[s]; d = x[j] - x[i]; l = wp.length(d) + 1.0e-9; n = d / l; e = l / L[s] - 1.0
    if e > y[s]: L[s] = l / (1.0 + y[s]); e = y[s]
    elif e < -y[s]: L[s] = wp.max(l / (1.0 - y[s]), .12 * L0[s]); e = wp.max(e, -4.0 * y[s])
    if l > L0[s] * (1.0 + b[s]) or (T[s] == 1 and l > 1.6 * L0[s]):
        alive[s] = 0; return
    q = n * (k[s] * e + c[s] * wp.dot(v[j] - v[i], n)); wp.atomic_add(f, i, q); wp.atomic_sub(f, j, q)
@wp.kernel
def touch(grid: wp.uint64, x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), r: wp.array(dtype=wp.float32), body: wp.array(dtype=wp.int32), x0: wp.array(dtype=wp.vec3), h: wp.float32, dt: wp.float32, f: wp.array(dtype=wp.vec3)):
    i = wp.hash_grid_point_id(grid, wp.tid()); xi = x[i]; q = wp.hash_grid_query(grid, xi, h); j = wp.int32(0); a = wp.vec3(0.0)
    while wp.hash_grid_query_next(q, j):
        if j == i: continue
        d = xi - x[j]; l = wp.length(d); lim = r[i] + r[j]
        if l < lim and l > 1.0e-7:
            if wp.length(x0[i] - x0[j]) < 1.6 * lim and body[i] == body[j]: continue      # neighbours in the same sheet are held by springs
            n = d / l; mm = m[i] * m[j] / (m[i] + m[j]); u = v[i] - v[j]; un = wp.dot(u, n); ut = u - n * un
            fn = mm * (.02 * (lim - l) / (dt * dt) - .08 * wp.min(un, 0.0) / dt); lt = wp.length(ut) + 1.0e-6; a = a + n * fn - ut / lt * wp.min(.35 * fn, .1 * mm * lt / dt)
    wp.atomic_add(f, i, a)
@wp.func
def prof(t: Tool, th: wp.float32) -> wp.float32:      # hooked disc: radius climbs from R - hook to R, then drops at the tooth face
    p = th * wp.float32(t.n) / 6.2831853; p = p - wp.floor(p); return t.R - t.hook * (1.0 - p) * (1.0 - p)
@wp.kernel
def tool(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), t: Tool, ang: wp.array(dtype=wp.float32), om: wp.array(dtype=wp.float32), dt: wp.float32, f: wp.array(dtype=wp.vec3), tq: wp.array(dtype=wp.float32)):
    i = wp.tid(); X = x[i]; k = m[i] * t.kc / (dt * dt); g = m[i] / dt; F = wp.vec3(0.0)
    if t.on == 1:
        for s in range(2):
            sg = wp.float32(1 - 2 * s); cx = -t.a * sg; dx = X[0] - cx; dz = X[2] - t.z0; r = wp.sqrt(dx * dx + dz * dz) + 1.0e-9
            if r < t.R and wp.abs(X[1]) < t.L:
                w = om[0] * sg      # left shaft turns clockwise, right one the other way: both pull down in the middle
                u = X[1] / t.w - wp.float32(s) + 1000.0; q = u - 2.0 * wp.floor(u / 2.0); er = wp.vec3(dx / r, 0.0, dz / r); et = wp.vec3(dz / r, 0.0, -dx / r)
                vs = et * (w * r); th = wp.atan2(dx, dz) * sg - ang[0]; R = prof(t, th + 62.8318531)
                if q < 1.0:
                    if r < R:
                        pr = R - r; py = wp.min(q, 1.0 - q) * t.w; n = er; p = pr
                        if py < pr: 
                            p = py; n = wp.vec3(0.0, 1.0, 0.0)
                            if q < .5: n = wp.vec3(0.0, -1.0, 0.0)
                        ph = (th + 62.8318531) * wp.float32(t.n) / 6.2831853; ph = (1.0 - (ph - wp.floor(ph))) * 6.2831853 / wp.float32(t.n) * r      # distance back from the tooth face
                        if ph < p: p = ph; n = et * sg
                        rel = v[i] - vs; rn = wp.dot(rel, n); fn = k * wp.min(p, .02 * t.R) - .3 * g * wp.min(rn, 0.0); rt = rel - n * rn; lt = wp.length(rt) + 1.0e-6
                        P = n * fn - rt / lt * wp.min(t.mu * fn, .3 * g * lt); F = F + P; wp.atomic_add(tq, 0, wp.dot(P, et) * r * sg)
                elif r < t.Rs: F = F + er * (k * wp.min(t.Rs - r, .02 * t.R)) - (v[i] - vs) * (.1 * g)
    # hopper: sloping side walls down to the rotors, straight end walls; below them the scrap falls free
    for s in range(2):
        sg = wp.float32(1 - 2 * s); hw = t.a + t.R * 1.02; up = X[2] - t.z0; lim = hw + wp.max(0.0, up - t.R * .3) * t.slope
        if up < t.top and up > -t.R:
            p = X[0] * sg - lim
            if p > 0.0 and p < .3 * t.R: n = wp.normalize(wp.vec3(-sg, 0.0, t.slope)); vn = wp.dot(v[i], n); F = F + n * (k * wp.min(p, .02 * t.R) - .2 * g * wp.min(vn, 0.0)) 
            p = X[1] * sg - t.L
            if p > 0.0 and p < .3 * t.R: n = wp.vec3(0.0, -sg, 0.0); vn = wp.dot(v[i], n); F = F + n * (k * wp.min(p, .02 * t.R) - .2 * g * wp.min(vn, 0.0))
    p = t.floor - X[2]
    if t.hr > 0.0:      # the ground gives way under the hammer: a shaft of radius hr at (hx, hy)
        e = wp.vec3(X[0] - t.hx, X[1] - t.hy, 0.0); rr = wp.length(e)
        if rr < t.hr: p = 0.0
        elif p > .10: f[i] = f[i] - e * (m[i] * ((rr - t.hr) * 4.0e5 / rr)) - wp.vec3(v[i][0], v[i][1], 0.0) * (m[i] * 400.0); p = 0.0
    if p > 0.0: F = F + wp.vec3(0.0, 0.0, k * wp.min(p, .02 * t.R) - .3 * g * wp.min(v[i][2], 0.0)) - wp.vec3(v[i][0], v[i][1], 0.0) * (.05 * g)
    wp.atomic_add(f, i, F)
@wp.kernel
def move(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), f: wp.array(dtype=wp.vec3), g: wp.float32, dt: wp.float32, vmax: wp.float32):
    i = wp.tid(); a = v[i] + (f[i] / m[i] + wp.vec3(0.0, 0.0, -g)) * dt; s = wp.length(a)
    if s > vmax: a = a * (vmax / s)
    v[i] = a; x[i] = x[i] + a * dt; f[i] = wp.vec3(0.0)
class Sim:
    def __init__(S, A, t, c, h, body=None, damp=.12, cfl=.35, dev=None):
        S.d = dev or ('cuda:0' if wp.is_cuda_available() else 'cpu'); f = lambda a, ty=wp.float32: wp.array(a, dtype=ty, device=S.d); S.A = A; X = A['X'].astype('f4'); L = np.maximum(np.linalg.norm(A['X'][A['I']] - A['X'][A['J']], axis=1), .4 * h); mm = np.minimum(A['M'][A['I']], A['M'][A['J']])
        K = np.zeros(len(X)); np.add.at(K, A['I'], A['k'] / L); np.add.at(K, A['J'], A['k'] / L); S.dt = float(cfl * 2 / math.sqrt((K / A['M']).max() * 2)); S.h = h; S.t = 0.; S.om = 0.; S.jam = 0.
        S.x, S.v, S.f = f(X, wp.vec3), f(np.zeros_like(X), wp.vec3), f(np.zeros_like(X), wp.vec3); S.x0 = f(X, wp.vec3); S.m = f(A['M']); S.r = f(np.full(len(X), .42 * h)); S.body = f(body if body is not None else np.zeros(len(X), 'i4'), wp.int32)
        S.sp = [f(A['I'], wp.int32), f(A['J'], wp.int32), f(A['k']), f(A['y']), f(A['b']), f(L), f(L), f(damp * np.sqrt(A['k'] / L * mm)), f(np.ones(len(L), 'i4'), wp.int32), f(A['T'], wp.int32)]; S.g = wp.HashGrid(128, 128, 128, device=S.d); S.tool = t; S.ang = f([0.]); S.w = f([0.]); S.tq = f([0.]); S.a_ = 0.
    def run(S, T, w0, tmax, inertia, g=9.81, vmax=60., every=4):      # advance T seconds; motor holds speed w0 with at most tmax of torque
        n = max(1, int(round(T / S.dt))); dt = T / n; N = len(S.m); work = 0.
        for q in range(n):
            wp.launch(springs, len(S.sp[0]), [S.x, S.v, *S.sp, S.f], device=S.d)
            if q % every == 0: S.g.build(S.x, .84 * S.h)
            wp.launch(touch, N, [S.g.id, S.x, S.v, S.m, S.r, S.body, S.x0, .84 * S.h, dt, S.f], device=S.d)
            wp.launch(tool, N, [S.x, S.v, S.m, S.tool, S.ang, S.w, dt, S.f, S.tq], device=S.d); wp.launch(move, N, [S.x, S.v, S.m, S.f, g, dt, vmax], device=S.d)
            if q % 16 == 15 or q == n - 1:
                k = q % 16 + 1; load = float(S.tq.numpy()[0]) / k; S.tq.zero_(); drive = min(tmax, max(-tmax, (w0 - S.om) * inertia / .004)); S.om = max(0., S.om + (drive - load) / inertia * dt * k); S.a_ += S.om * dt * k; S.w.fill_(S.om); S.ang.fill_(S.a_); S.load = load
        S.t += T
    def tris(S):      # triangles whose three edges still hold
        if not hasattr(S, 'e'):
            I, J = S.A['I'].astype(np.int64), S.A['J'].astype(np.int64); N = len(S.A['X']); key = np.minimum(I, J) * N + np.maximum(I, J); o = np.argsort(key, kind='stable'); F = S.A['F'].astype(np.int64); S.e = []
            for a, b in ((0, 1), (1, 2), (2, 0)): q = np.minimum(F[:, a], F[:, b]) * N + np.maximum(F[:, a], F[:, b]); p = np.minimum(np.searchsorted(key[o], q), len(o) - 1); S.e.append(np.where(key[o][p] == q, o[p], -1))
        al = S.sp[8].numpy(); return np.all([np.where(e >= 0, al[e], 1) == 1 for e in S.e], 0)
