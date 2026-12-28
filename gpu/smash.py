# Brick, concrete and rock that break into chunks, on the GPU (NVIDIA Warp). A solid is cut into irregular six-sided pieces that fit together exactly; every piece is a rigid body (moves and turns),
# glued to its neighbours at the shared faces. Glue stretches a little, then snaps. Loose pieces collide. A bullet is a rigid pointed cylinder that loses exactly the momentum it gives. Units m, kg, s.
import numpy as np, warp as wp, math
wp.init(); wp.config.quiet = True
class Rock:      # collects blocks into one list of pieces
    def __init__(S): S.V, S.C, S.M, S.K, S.A, S.B, S.P, S.E, S.b, S.Fc, S.Fb = [], [], [], [], [], [], [], [], [], [], []; S.n = S.nb = 0
    def block(S, lo, hi, h, rho=2000., c=2500., b=.0015, part=0, jit=.33, keep=None, seed=0, grain=5., soft=.45, shape=None, thick=None):      # keep(xyz of cell centres) -> bool mask, for holes and shapes; c = speed of sound in the solid, b = strain at which the glue snaps; grain = size of the lumps it tends to break into (in pieces), soft = strength of the glue between lumps
        lo, hi = np.asarray(lo, float), np.asarray(hi, float); h = np.broadcast_to(np.asarray(h, float), 3); n = np.maximum(1, np.round((hi - lo) / h).astype(int)); d = (hi - lo) / n; r = np.random.default_rng(seed + S.n)
        G = np.stack(np.meshgrid(*[np.linspace(l, u, k + 1) for l, u, k in zip(lo, hi, n)], indexing='ij'), -1); J = r.uniform(-jit, jit, G.shape) * d
        for ax in range(3): q = [slice(None)] * 4; q[3] = ax; q[ax] = 0; J[tuple(q)] = 0; q[ax] = -1; J[tuple(q)] = 0      # the outside stays flat
        G = G + J
        if shape is not None: G = shape(G)      # bend the finished grid into a roof, a cone, a hill
        I, Jj, K = np.meshgrid(*[np.arange(k) for k in n], indexing='ij'); cor = np.stack([G[I + a, Jj + e, K + f] for a in (0, 1) for e in (0, 1) for f in (0, 1)], 3); cen = cor.mean(3); on = np.ones(tuple(n), bool) if keep is None else keep(cen); idx = np.full(tuple(n), -1); idx[on] = np.arange(on.sum()) + S.n; m = int(on.sum())
        S.V.append(cor[on] - cen[on][:, None]); S.C.append(cen[on]); vol = np.prod(d); pt = np.full(m, part) if not callable(part) else part(cen[on]); rh = np.asarray(rho)[pt] if np.ndim(rho) else np.full(m, float(rho)); th = 1. if thick is None else thick(cen[on]); S.M.append(rh * vol * th); S.K.append(pt); rho = float(rh.mean()); face = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); fb = np.full((m, 6), -1)
        from scipy.spatial import cKDTree      # lumps of many sizes: big seeds are rare, small ones common, so cracks wander and rubble is uneven
        k = max(4, int(m / grain ** 3)); sd = cen[on][r.choice(m, min(m, k), replace=False)]; wt = r.pareto(1.6, len(sd)).clip(0, 6) * h.min() * grain * .22; dd, ii = cKDTree(sd).query(cen[on], k=min(8, len(sd))); dd, ii = dd.reshape(m, -1), ii.reshape(m, -1); lump = np.full(tuple(n), -1); lump[on] = ii[np.arange(m), (dd - wt[ii]).argmin(1)]
        def glue(i, j, li, lj, L, E): st = np.where(li == lj, 1.7, soft) * r.lognormal(0, .25, len(i)); S.A.append(i); S.B.append(j); S.E.append(np.full(len(i), E)); S.b.append(b * L * st); k = np.arange(len(i)) + S.nb; S.nb += len(i); return k
        for o in [(1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1)]:      # slanting glue across the edges, so that no direction is weaker than another
            a = tuple(slice(max(0, -q), k_ - max(0, q)) for q, k_ in zip(o, n)); e = tuple(slice(max(0, q), k_ - max(0, -q)) for q, k_ in zip(o, n)); i, j = idx[a], idx[e]; ok = (i >= 0) & (j >= 0)
            if ok.any(): L = float(np.linalg.norm(d * np.abs(o))); S.P.append((cen[a][ok] + cen[e][ok]) / 2); glue(i[ok], j[ok], lump[a][ok], lump[e][ok], L, rho * c * c * vol / L ** 2 * .5)
        for ax in range(3):
            a = tuple(slice(0, -1) if q == ax else slice(None) for q in range(3)); e = tuple(slice(1, None) if q == ax else slice(None) for q in range(3)); i, j = idx[a], idx[e]; ok = (i >= 0) & (j >= 0); li, lj = lump[a][ok], lump[e][ok]; S.P.append(cor[a][ok][:, face[2 * ax + 1]].mean(1)); i, j = i[ok], j[ok]; k = glue(i, j, li, lj, d[ax], rho * c * c * vol / d[ax] ** 2 * .6); fb[i - S.n, 2 * ax + 1] = k; fb[j - S.n, 2 * ax] = k      # stiffness = E A / L; strength varies from glue to glue
        S.Fb.append(fb); S.n += m; return idx
    def join(S, reach, c=2500., b=.0015, rho=2000.):      # glue touching blocks together
        from scipy.spatial import cKDTree
        X = np.concatenate(S.C); g = np.concatenate([np.full(len(c_), i) for i, c_ in enumerate(S.C)]); p = cKDTree(X).query_pairs(reach, output_type='ndarray'); p = p[g[p[:, 0]] != g[p[:, 1]]]; M = np.concatenate(S.M); L = np.linalg.norm(X[p[:, 0]] - X[p[:, 1]], axis=1) + 1e-9; m = np.minimum(M[p[:, 0]], M[p[:, 1]]); S.A.append(p[:, 0]); S.B.append(p[:, 1]); S.P.append((X[p[:, 0]] + X[p[:, 1]]) / 2); S.E.append(m * c * c / L ** 2 * .5); S.b.append(b * L); S.nb += len(p)
    def arrays(S): return dict(V=np.concatenate(S.V).astype('f4'), X=np.concatenate(S.C), M=np.concatenate(S.M), part=np.concatenate(S.K).astype('i2'), A=np.concatenate(S.A).astype('i4'), B=np.concatenate(S.B).astype('i4'), P=np.concatenate(S.P), k=np.concatenate(S.E), b=np.concatenate(S.b), Fb=np.concatenate(S.Fb).astype('i4'))
@wp.struct
class Slug:      # bullet flying along +x: tip at p.x, radius R, total length L, pointed over the first part N
    p: wp.vec3; v: wp.vec3; R: wp.float32; L: wp.float32; N: wp.float32; kc: wp.float32; mu: wp.float32; floor: wp.float32; fk: wp.float32
@wp.kernel
def bonds(x: wp.array(dtype=wp.vec3), q: wp.array(dtype=wp.quat), v: wp.array(dtype=wp.vec3), w: wp.array(dtype=wp.vec3), A: wp.array(dtype=wp.int32), B: wp.array(dtype=wp.int32), pa: wp.array(dtype=wp.vec3), pb: wp.array(dtype=wp.vec3), k: wp.array(dtype=wp.float32), c: wp.array(dtype=wp.float32), kr: wp.array(dtype=wp.float32), b: wp.array(dtype=wp.float32), alive: wp.array(dtype=wp.int32), f: wp.array(dtype=wp.vec3), tq: wp.array(dtype=wp.vec3)):
    s = wp.tid()
    if alive[s] == 0: return
    i = A[s]; j = B[s]; ra = wp.quat_rotate(q[i], pa[s]); rb = wp.quat_rotate(q[j], pb[s]); d = (x[j] + rb) - (x[i] + ra); l = wp.length(d); n = wp.normalize(ra - rb); st = wp.dot(d, n); sh = wp.length(d - n * st)
    dq = q[j] * wp.quat_inverse(q[i]); an = wp.vec3(dq[0], dq[1], dq[2]) * (2.0 * wp.sign(dq[3])); half = wp.length(ra)
    if st + .6 * sh + .7 * wp.length(an) * half > b[s] or sh > 3.0 * b[s] or st < -12.0 * b[s]:      # pulled apart, sheared, bent, or crushed (stone takes ~10 x more squeezing than pulling)
        alive[s] = 0; return
    u = (v[j] + wp.cross(w[j], rb)) - (v[i] + wp.cross(w[i], ra)); F = d * k[s] + u * c[s]; T = an * kr[s] + (w[j] - w[i]) * (c[s] * half * half * .3)
    wp.atomic_add(f, i, F); wp.atomic_sub(f, j, F); wp.atomic_add(tq, i, wp.cross(ra, F) + T); wp.atomic_sub(tq, j, wp.cross(rb, F) + T)
@wp.kernel
def bump(grid: wp.uint64, x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), w: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), r: wp.array(dtype=wp.float32), free: wp.array(dtype=wp.int32), x0: wp.array(dtype=wp.vec3), rm: wp.float32, ck: wp.float32, dt: wp.float32, f: wp.array(dtype=wp.vec3), tq: wp.array(dtype=wp.vec3)):
    i = wp.hash_grid_point_id(grid, wp.tid())
    if free[i] == 0: return      # a piece with all its glue whole is held by its neighbours
    xi = x[i]; Q = wp.hash_grid_query(grid, xi, r[i] + rm); j = wp.int32(0); a = wp.vec3(0.0); b = wp.vec3(0.0)
    while wp.hash_grid_query_next(Q, j):
        if j == i: continue
        d = xi - x[j]; l = wp.length(d); lim = r[i] + r[j]; l0 = wp.length(x0[i] - x0[j]); lim = wp.min(lim, wp.max(l0, .3 * lim))      # pieces that began closer than that only push once squeezed closer still
        if l < lim and l > 1.0e-9:
            n = d / l; mm = m[i] * m[j] / (m[i] + m[j]); u = v[i] - v[j] - wp.cross(w[i] * r[i] + w[j] * r[j], n); un = wp.dot(u, n); ut = u - n * un; g = mm / dt; fn = mm * ck * (lim - l) - .04 * g * wp.min(un, 0.0) 
            if un > 0.0: fn = fn * .15      # stone hardly bounces
            lt = wp.length(ut) + 1.0e-9; t = ut / lt * wp.min(.6 * fn, .05 * g * lt); a = a + n * fn - t; b = b + wp.cross(n, t) * r[i]
    wp.atomic_add(f, i, a); wp.atomic_add(tq, i, b)
@wp.kernel
def slug(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), r: wp.array(dtype=wp.float32), S: Slug, dt: wp.float32, f: wp.array(dtype=wp.vec3), P: wp.array(dtype=wp.vec3), brk: wp.array(dtype=wp.int32)):
    i = wp.tid(); d = x[i] - S.p; s = -d[0]; g = m[i] / dt      # s = distance behind the tip
    if s > -r[i] and s < S.L:
        u = wp.clamp(s / S.N, 0.0, 1.0); R = S.R * wp.sqrt(wp.max(0.0, u * (2.0 - u))); rad = wp.vec3(0.0, d[1], d[2]); l = wp.length(rad); p = R + r[i] * .6 - l
        if p > 0.0:
            sl = S.R / S.N * (1.0 - u) / wp.max(.15, wp.sqrt(wp.max(1.0e-6, u * (2.0 - u)))); e = rad / wp.max(l, 1.0e-6)
            if l < 1.0e-5: e = wp.vec3(0.0, 0.0, 1.0)
            n = wp.normalize(e + wp.vec3(sl, 0.0, 0.0)); rel = v[i] - S.v; rn = wp.dot(rel, n); fn = .5 * g * wp.max(0.0, -rn) + m[i] * S.kc / (dt * dt) * wp.min(p, .1 * S.R) * n[0] ; t = rel - n * rn; lt = wp.length(t) + 1.0e-9; F = n * fn - t / lt * wp.min(S.mu * fn, .2 * g * lt)
            f[i] = f[i] + F; wp.atomic_sub(P, 0, F * dt); brk[i] = 1
    q = S.floor + r[i] * .8 - x[i][2]
    if q > 0.0: fz = m[i] * S.fk * wp.min(q, r[i]) - .1 * g * wp.min(v[i][2], 0.0); h = wp.vec3(v[i][0], v[i][1], 0.0); lh = wp.length(h) + 1.0e-9; f[i] = f[i] + wp.vec3(0.0, 0.0, fz) - h / lh * wp.min(.6 * fz, .1 * g * lh)
@wp.kernel
def step(x: wp.array(dtype=wp.vec3), q: wp.array(dtype=wp.quat), v: wp.array(dtype=wp.vec3), w: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), J: wp.array(dtype=wp.float32), fix: wp.array(dtype=wp.int32), f: wp.array(dtype=wp.vec3), tq: wp.array(dtype=wp.vec3), g: wp.float32, dt: wp.float32, wm: wp.float32):
    i = wp.tid(); F = f[i]; T = tq[i]; f[i] = wp.vec3(0.0); tq[i] = wp.vec3(0.0)
    if fix[i] == 1: return
    v[i] = v[i] + (F / m[i] - wp.vec3(0.0, 0.0, g)) * dt; a = w[i] + T / J[i] * dt; l = wp.length(a)
    if l > wm: a = a * (wm / l)
    w[i] = a; x[i] = x[i] + v[i] * dt; q[i] = wp.normalize(q[i] + wp.quat(a[0], a[1], a[2], 0.0) * q[i] * (.5 * dt))
@wp.kernel
def loose(A: wp.array(dtype=wp.int32), B: wp.array(dtype=wp.int32), alive: wp.array(dtype=wp.int32), free: wp.array(dtype=wp.int32)):
    s = wp.tid()
    if alive[s] == 0: free[A[s]] = 1; free[B[s]] = 1
class Sim:
    def __init__(S, A, fixed=None, cfl=.22, damp=.06, floor=-1e9, dev=None):
        S.d = dev or ('cuda:0' if wp.is_cuda_available() else 'cpu'); f = lambda a, ty=wp.float32: wp.array(a, dtype=ty, device=S.d); S.A = A; n = len(A['X']); X = A['X'].astype('f4'); r = (np.abs(A['V']).mean((1, 2))).astype('f4') * .95; J = .4 * A['M'] * (r * 1.3) ** 2; a, b = A['A'], A['B']; pa, pb = A['P'] - A['X'][a], A['P'] - A['X'][b]; ha = np.linalg.norm(pa, axis=1)
        K = np.zeros(n); np.add.at(K, a, A['k']); np.add.at(K, b, A['k']); S.dt = float(cfl * 2 / math.sqrt((K / A['M']).max() * 2.5)); mm = np.minimum(A['M'][a], A['M'][b]); S.x, S.v, S.w, S.f, S.tq = f(X, wp.vec3), *[f(np.zeros((n, 3), 'f4'), wp.vec3) for _ in range(4)]; S.x0 = f(X, wp.vec3); S.q = f(np.tile(np.float32([0, 0, 0, 1]), (n, 1)), wp.quat); S.m, S.J, S.r = f(A['M']), f(J), f(r); S.rm = float(r.max()); S.fix = f(np.zeros(n, 'i4') if fixed is None else fixed.astype('i4'), wp.int32); S.free = f(np.zeros(n, 'i4'), wp.int32); S.hit = f(np.zeros(n, 'i4'), wp.int32)
        S.bd = [f(a, wp.int32), f(b, wp.int32), f(pa.astype('f4'), wp.vec3), f(pb.astype('f4'), wp.vec3), f(A['k']), f(damp * 2 * np.sqrt(A['k'] * mm)), f(A['k'] * ha ** 2 * .5), f(A['b']), f(np.ones(len(a), 'i4'), wp.int32)]; S.g = wp.HashGrid(160, 160, 160, device=S.d); S.P = f(np.zeros((1, 3), 'f4'), wp.vec3); S.S = Slug(); iz = int(A['X'][:, 2].argmin()); S.S.floor = float(floor if floor < -1e8 else min(floor, A['X'][iz, 2] - r[iz] * .8)); S.S.fk = float((K / A['M']).max() * .1); S.ck = float((K / A['M']).max() * .12); S.t = 0.; S.Mb = 0.
    def shoot(S, tip, speed, R, L, mass, nose=None): S.S.p = wp.vec3(*tip); S.S.v = wp.vec3(speed, 0., 0.); S.S.R = R; S.S.L = L; S.S.N = nose or L * .55; S.S.kc = .02; S.S.mu = .15; S.Mb = mass; S.vb = np.array([speed, 0., 0.]); S.pb = np.array(tip, float)
    def shock(S, cd=.3, a=340.):      # line energy = air drag per metre flown
        v = S.vb[0]; S.R0 = math.sqrt(.5 * 1.2 * v * v * cd * math.pi * S.S.R ** 2 / 101325.); S.beta = math.sqrt((v / a) ** 2 - 1); S.tp = .6 * S.S.L / v; A = S.A; F = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); n = np.zeros((len(A['X']), 4), 'f4')
        for k in range(6): o = A['Fb'][:, k] < 0; Q = A['V'][o][:, F[k]]; n[o, :3] += .5 * np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])
        S.aim = wp.array(n, dtype=wp.vec4, device=S.d); return S.R0
    def run(S, T, g=9.81, every=6):
        n = max(1, int(math.ceil(T / S.dt))); dt = T / n; N = len(S.A['X']); vm = float(np.abs(S.vb).max()) if S.Mb else 50.
        for k in range(n):
            wp.launch(bonds, len(S.bd[0]), [S.x, S.q, S.v, S.w, *S.bd, S.f, S.tq], device=S.d)
            if k % every == 0: wp.launch(loose, len(S.bd[0]), [S.bd[0], S.bd[1], S.bd[8], S.free], device=S.d); S.g.build(S.x, 2.1 * S.rm)
            wp.launch(bump, N, [S.g.id, S.x, S.v, S.w, S.m, S.r, S.free, S.x0, S.rm, S.ck, dt, S.f, S.tq], device=S.d); wp.launch(slug, N, [S.x, S.v, S.m, S.r, S.S, dt, S.f, S.P, S.hit], device=S.d)
            if hasattr(S, 'aim'): wp.launch(wave, N, [S.x, S.aim, S.S, S.R0, S.beta, S.tp, S.f], device=S.d)
            wp.launch(step, N, [S.x, S.q, S.v, S.w, S.m, S.J, S.fix, S.f, S.tq, g, dt, .15 / dt], device=S.d)
            if S.Mb:
                if k % 8 == 7 or k == n - 1: S.vb = S.vb + np.array([float(S.P.numpy()[0][0]) / S.Mb, 0, 0]); S.vb = S.vb * (S.vb[0] > 4.); S.P.zero_(); S.S.v = wp.vec3(*S.vb)
                S.pb = S.pb + S.vb * dt; S.S.p = wp.vec3(*S.pb)
        S.t += T
    def settle(S, T, k=40):      # let it take its own weight before the show, with glue that cannot snap and the motion damped out
        b = S.bd[7]; S.bd[7] = wp.array(b.numpy() * 1e3, dtype=wp.float32, device=S.d); m, S.Mb = S.Mb, 0.; p = S.S.p; S.S.p = wp.vec3(-1e9, 0., 0.); a = S.__dict__.pop('aim', None)
        for i in range(k): S.run(T / k); S.v.assign(S.v.numpy() * .8); S.w.assign(S.w.numpy() * .8)
        S.v.zero_(); S.w.zero_(); S.bd[7] = b; S.Mb = m; S.S.p = p; S.P.zero_()
        if a is not None: S.aim = a
        S.t = 0.
    def state(S): return S.x.numpy(), S.q.numpy(), S.bd[8].numpy()
    def energy(S): m, v, w, J = S.m.numpy().astype(float), S.v.numpy(), S.w.numpy(), S.J.numpy(); return .5 * (m * (v ** 2).sum(1)).sum() + .5 * (J * (w ** 2).sum(1)).sum() + (.5 * S.Mb * S.vb[0] ** 2 if S.Mb else 0)
@wp.kernel
def wave(x: wp.array(dtype=wp.vec3), aim: wp.array(dtype=wp.vec4), S: Slug, R0: wp.float32, beta: wp.float32, tp: wp.float32, f: wp.array(dtype=wp.vec3)):      # shock wave of a body flying faster than sound: pressure rises at once on a cone behind the tip, falls below normal, then recovers
    i = wp.tid(); d = x[i] - S.p; r = wp.max(S.R, wp.sqrt(d[1] * d[1] + d[2] * d[2])); t = (-d[0] - r * beta) / S.v[0]
    if t < 0.0 or t > 2.0 * tp: return
    q = r / R0; p = 101325.0 * wp.min(8.0, .4503 / (wp.pow(1.0 + 4.803 * q * q, .375) - 1.0)) * (1.0 - t / tp)      # strength with distance: Plooster's fit for a cylindrical blast
    a = aim[i]; e = wp.vec3(0.0, d[1], d[2]) / r
    if a[1] * e[1] > 0.0 or p < 0.0: e = wp.vec3(0.0, e[1], 0.0)
    f[i] = f[i] + wp.vec3(0.0, e[1], wp.max(e[2], 0.0)) * (2.0 * p * wp.max(0.0, -(a[1] * d[1] + a[2] * d[2]) / r))
def skin(A, x, q, alive, rest=False):      # triangles to draw: outside faces and faces whose glue has snapped
    F = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); fb = A['Fb']; sh = (fb < 0) | (alive[np.maximum(fb, 0)] == 0); c, k = np.nonzero(sh); V = A['V'][c[:, None], F[k]]; u = q[c][:, None, :3]; w = q[c][:, None, 3:]; t = 2 * np.cross(u, V); Y = x[c][:, None] + V + w * t + np.cross(u, t); return (Y, c, fb[c, k] < 0, A['X'][c][:, None] + V) if rest else (Y, c, fb[c, k] < 0)      # quads (n, 4, 3), piece, was it an outside face
if __name__ == '__main__':
    import sys, time; t0 = time.time()
    if sys.argv[1] == 'rest':      # a wall standing on the ground must stand still and keep its glue
        R = Rock(); R.block([0, 0, 0], [.4, 4, 3], .2); A = R.arrays(); S = Sim(A, floor=0.); S.run(.6); x = S.state(); print('dt', S.dt, 'pieces', len(A['X']), 'snapped', (x[2] == 0).sum(), 'sank mm', round(float((A['X'][:, 2] - x[0][:, 2]).mean() * 1000), 3), 'energy', S.energy(), round(time.time() - t0, 1), 's')
    if sys.argv[1] == 'brick':
        R = Rock(); R.block([0, -.1075, 0], [.1025, .1075, .065], float(sys.argv[2])); A = R.arrays(); S = Sim(A, floor=0.); S.shoot([-.002, 0, .034], 850., .0039, .030, .0095); e0 = S.energy(); print('pieces', len(A['X']), 'dt', S.dt, 'mass', A['M'].sum())
        for k in range(8): S.run(.00005); x, q, al = S.state(); v = S.v.numpy(); print(f'{S.t * 1e6:.0f} us bullet {S.vb[0]:.0f} m/s snapped {(al == 0).mean():.2f} energy {S.energy() / e0:.3f} fastest {np.linalg.norm(v, axis=1).max():.0f} median {np.median(np.linalg.norm(v, axis=1)):.1f} momentum {(S.m.numpy() * v[:, 0]).sum() + .0095 * S.vb[0]:.3f} of {.0095 * 850:.3f}', flush=True)
