# Liquid and foam on the GPU (Warp): particles carry the liquid, a staggered grid makes it incompressible (APIC, free surface, warm-started red-black SOR). SI units, z up.
# Solids: a distance field on the grid (still) plus moving boxes/cylinders given each step. Fine drops feel the air. Checks: python foam.py dam | fall | rest | jet
import numpy as np, warp as wp, math, sys, time
wp.init(); F3 = wp.array3d(dtype=wp.float32); FW = wp.array3d(dtype=wp.float32); V1 = wp.array(dtype=wp.vec3); F1 = wp.array(dtype=wp.float32)
@wp.struct
class Body:      # upright-or-turned cylinder (R, half length H along its z) or box (half sizes b); p centre, q turn, v, w
    kind: wp.int32; p: wp.vec3; q: wp.quat; v: wp.vec3; w: wp.vec3; b: wp.vec3
@wp.func
def bsd(B: Body, x: wp.vec3):
    l = wp.quat_rotate_inv(B.q, x - B.p)
    if B.kind == 0: d = wp.vec2(wp.sqrt(l[0] * l[0] + l[1] * l[1]) - B.b[0], wp.abs(l[2]) - B.b[2]); return wp.min(wp.max(d[0], d[1]), 0.0) + wp.sqrt(wp.max(d[0], 0.0) ** 2.0 + wp.max(d[1], 0.0) ** 2.0)
    e = wp.vec3(wp.abs(l[0]) - B.b[0], wp.abs(l[1]) - B.b[1], wp.abs(l[2]) - B.b[2]); m = wp.max(e[0], wp.max(e[1], e[2]))
    return wp.min(m, 0.0) + wp.length(wp.vec3(wp.max(e[0], 0.0), wp.max(e[1], 0.0), wp.max(e[2], 0.0)))
@wp.func
def tri(a: F3, x: wp.float32, y: wp.float32, z: wp.float32):
    x = wp.clamp(x, 0.0, float(a.shape[0]) - 1.001); y = wp.clamp(y, 0.0, float(a.shape[1]) - 1.001); z = wp.clamp(z, 0.0, float(a.shape[2]) - 1.001); i = int(x); j = int(y); k = int(z); f = x - float(i); g = y - float(j); h = z - float(k)
    return ((a[i, j, k] * (1.0 - h) + a[i, j, k + 1] * h) * (1.0 - g) + (a[i, j + 1, k] * (1.0 - h) + a[i, j + 1, k + 1] * h) * g) * (1.0 - f) + ((a[i + 1, j, k] * (1.0 - h) + a[i + 1, j, k + 1] * h) * (1.0 - g) + (a[i + 1, j + 1, k] * (1.0 - h) + a[i + 1, j + 1, k + 1] * h) * g) * f
@wp.kernel
def mark(x: V1, on: wp.array(dtype=wp.int32), lo: wp.vec3, h: wp.float32, n: F3):
    i = wp.tid()
    if on[i] == 0: return
    p = (x[i] - lo) / h; a = int(p[0]); b = int(p[1]); c = int(p[2])
    if a >= 0 and b >= 0 and c >= 0 and a < n.shape[0] and b < n.shape[1] and c < n.shape[2]: wp.atomic_add(n, a, b, c, 1.0)
@wp.kernel
def p2g(x: V1, v: V1, C: wp.array(dtype=wp.mat33), on: wp.array(dtype=wp.int32), lo: wp.vec3, h: wp.float32, ax: wp.int32, u: F3, m: F3):
    n = wp.tid()
    if on[n] == 0: return
    o = wp.vec3(.5, .5, .5); o[ax] = 0.0; p = (x[n] - lo) / h - o; I = int(wp.floor(p[0])); J = int(wp.floor(p[1])); K = int(wp.floor(p[2]))
    for a in range(2):
        for b in range(2):
            for c in range(2):
                i = I + a; j = J + b; k = K + c
                if i >= 0 and j >= 0 and k >= 0 and i < u.shape[0] and j < u.shape[1] and k < u.shape[2]:
                    d = wp.vec3(float(i), float(j), float(k)) - p; w = (1.0 - wp.abs(d[0])) * (1.0 - wp.abs(d[1])) * (1.0 - wp.abs(d[2])); r = C[n] * (d * h); wp.atomic_add(u, i, j, k, w * (v[n][ax] + r[ax])); wp.atomic_add(m, i, j, k, w)
@wp.kernel
def norm(u: F3, m: F3, g: wp.float32):
    i, j, k = wp.tid()
    if m[i, j, k] > 1.0e-6: u[i, j, k] = u[i, j, k] / m[i, j, k] - g
    else: u[i, j, k] = 0.0
@wp.func
def solid(sd: F3, B: wp.array(dtype=Body), nb: wp.int32, lo: wp.vec3, h: wp.float32, i: wp.int32, j: wp.int32, k: wp.int32):      # -1 none, -2 still ground or building, else body number
    if k < 0: return -2
    if i < 0 or j < 0 or i >= sd.shape[0] or j >= sd.shape[1] or k >= sd.shape[2]: return -1
    if sd[i, j, k] < 0.0: return -2
    x = lo + wp.vec3(float(i) + .5, float(j) + .5, float(k) + .5) * h
    for q in range(nb):
        if bsd(B[q], x) < 0.0: return q
    return -1
@wp.kernel
def types(n: F3, sd: F3, B: wp.array(dtype=Body), nb: wp.int32, lo: wp.vec3, h: wp.float32, ty: wp.array3d(dtype=wp.int8)):      # 0 air, 1 liquid, 2 still solid, 3+ body
    i, j, k = wp.tid(); s = solid(sd, B, nb, lo, h, i, j, k)
    if s == -2: ty[i, j, k] = wp.int8(2)
    elif s >= 0: ty[i, j, k] = wp.int8(3 + s)
    elif n[i, j, k] > 0.0: ty[i, j, k] = wp.int8(1)
    else: ty[i, j, k] = wp.int8(0)
@wp.func
def tyat(ty: wp.array3d(dtype=wp.int8), i: wp.int32, j: wp.int32, k: wp.int32):
    if k < 0: return 2
    if i < 0 or j < 0 or i >= ty.shape[0] or j >= ty.shape[1] or k >= ty.shape[2]: return 0
    return int(ty[i, j, k])
@wp.kernel
def walls(u: F3, ax: wp.int32, ty: wp.array3d(dtype=wp.int8), B: wp.array(dtype=Body), lo: wp.vec3, h: wp.float32):
    i, j, k = wp.tid(); a = wp.vec3i(i, j, k); b = a; b[ax] = b[ax] - 1; s = tyat(ty, a[0], a[1], a[2]); t = tyat(ty, b[0], b[1], b[2]); m = wp.max(s, t)
    if m == 2: u[i, j, k] = 0.0
    elif m > 2: q = B[m - 3]; o = wp.vec3(.5, .5, .5); o[ax] = 0.0; x = lo + (wp.vec3(float(i), float(j), float(k)) + o) * h; V = q.v + wp.cross(q.w, x - q.p); u[i, j, k] = V[ax]
@wp.kernel
def div(u: F3, v: F3, w: F3, n: F3, ty: wp.array3d(dtype=wp.int8), rest: wp.float32, kd: wp.float32, d: F3):
    i, j, k = wp.tid(); d[i, j, k] = 0.0
    if ty[i, j, k] == wp.int8(1): d[i, j, k] = u[i + 1, j, k] - u[i, j, k] + v[i, j + 1, k] - v[i, j, k] + w[i, j, k + 1] - w[i, j, k] - kd * wp.clamp(n[i, j, k] / rest - 1.0, 0.0, 1.5)
@wp.func
def pr(p: F3, ty: wp.array3d(dtype=wp.int8), i: wp.int32, j: wp.int32, k: wp.int32):
    if tyat(ty, i, j, k) == 1: return p[i, j, k]
    return 0.0
@wp.kernel
def sor(p: F3, d: F3, ty: wp.array3d(dtype=wp.int8), col: wp.int32, om: wp.float32):
    i, j, k = wp.tid()
    if (i + j + k) % 2 != col: return
    if ty[i, j, k] != wp.int8(1): p[i, j, k] = 0.0; return
    c = 0.0
    if tyat(ty, i - 1, j, k) < 2: c += 1.0
    if tyat(ty, i + 1, j, k) < 2: c += 1.0
    if tyat(ty, i, j - 1, k) < 2: c += 1.0
    if tyat(ty, i, j + 1, k) < 2: c += 1.0
    if tyat(ty, i, j, k - 1) < 2: c += 1.0
    if tyat(ty, i, j, k + 1) < 2: c += 1.0
    if c > 0.0: p[i, j, k] = wp.max(0.0, p[i, j, k] + om * ((pr(p, ty, i - 1, j, k) + pr(p, ty, i + 1, j, k) + pr(p, ty, i, j - 1, k) + pr(p, ty, i, j + 1, k) + pr(p, ty, i, j, k - 1) + pr(p, ty, i, j, k + 1) - d[i, j, k]) / c - p[i, j, k]))      # never pulls: liquid may leave a wall freely
@wp.kernel
def grad(u: F3, m: F3, ax: wp.int32, p: F3, ty: wp.array3d(dtype=wp.int8)):
    i, j, k = wp.tid(); a = wp.vec3i(i, j, k); b = a; b[ax] = b[ax] - 1; s = tyat(ty, a[0], a[1], a[2]); t = tyat(ty, b[0], b[1], b[2])
    if wp.max(s, t) >= 2: m[i, j, k] = 1.0; return
    if s == 1 or t == 1: u[i, j, k] = u[i, j, k] - (pr(p, ty, a[0], a[1], a[2]) - pr(p, ty, b[0], b[1], b[2])); m[i, j, k] = 1.0
    else: m[i, j, k] = 0.0
@wp.kernel
def spread(u: F3, m: F3, u2: F3, m2: F3):      # carry the speed a few cells out into the air next to the liquid
    i, j, k = wp.tid(); u2[i, j, k] = u[i, j, k]; m2[i, j, k] = m[i, j, k]
    if m[i, j, k] > 0.0: return
    s = 0.0; c = 0.0
    for a in range(3):
        for e in range(2):
            q = wp.vec3i(i, j, k); q[a] = q[a] + 2 * e - 1
            if q[a] >= 0 and q[a] < u.shape[a] and m[q[0], q[1], q[2]] > 0.0: s += u[q[0], q[1], q[2]]; c += 1.0
    if c > 0.0: u2[i, j, k] = s / c; m2[i, j, k] = 1.0
@wp.func
def gat(u: F3, ax: wp.int32, x: wp.vec3, lo: wp.vec3, h: wp.float32):      # value and slope
    o = wp.vec3(.5, .5, .5); o[ax] = 0.0; p = (x - lo) / h - o; I = int(wp.floor(p[0])); J = int(wp.floor(p[1])); K = int(wp.floor(p[2])); s = 0.0; g = wp.vec3(0.0)
    for a in range(2):
        for b in range(2):
            for c in range(2):
                i = wp.clamp(I + a, 0, u.shape[0] - 1); j = wp.clamp(J + b, 0, u.shape[1] - 1); k = wp.clamp(K + c, 0, u.shape[2] - 1); f = p - wp.vec3(float(I), float(J), float(K)); wx = f[0]; wy = f[1]; wz = f[2]; dx = 1.0; dy = 1.0; dz = 1.0
                if a == 0: wx = 1.0 - wx; dx = -1.0
                if b == 0: wy = 1.0 - wy; dy = -1.0
                if c == 0: wz = 1.0 - wz; dz = -1.0
                q = u[i, j, k]; s += q * wx * wy * wz; g += wp.vec3(dx * wy * wz, wx * dy * wz, wx * wy * dz) * (q / h)
    return wp.vec4(s, g[0], g[1], g[2])
@wp.kernel
def g2p(x: V1, v: V1, C: wp.array(dtype=wp.mat33), on: wp.array(dtype=wp.int32), tau: F1, n: F3, u0: F3, u1: F3, u2: F3, sd: F3, B: wp.array(dtype=Body), nb: wp.int32, lo: wp.vec3, h: wp.float32, dt: wp.float32, g: wp.float32, rest: wp.float32, wind: wp.vec3, foam: F1, fk: wp.float32):
    i = wp.tid()
    if on[i] == 0: return
    a = gat(u0, 0, x[i], lo, h); b = gat(u1, 1, x[i], lo, h); c = gat(u2, 2, x[i], lo, h); V = wp.vec3(a[0], b[0], c[0]); p = (x[i] - lo) / h; I = int(p[0]); J = int(p[1]); K = int(p[2]); hi = wp.vec3(float(n.shape[0]), float(n.shape[1]), float(n.shape[2]))
    if p[0] < 1.0 or p[1] < 1.0 or p[0] > hi[0] - 2.0 or p[1] > hi[1] - 2.0 or p[2] < -.5: on[i] = 0; return
    s = 0.0; m = 0.0
    if p[2] < hi[2] - 1.0:
        for aa in range(-1, 2):
            for bb in range(-1, 2):
                for cc in range(-1, 2): s += n[wp.clamp(I + aa, 0, n.shape[0] - 1), wp.clamp(J + bb, 0, n.shape[1] - 1), wp.clamp(K + cc, 0, n.shape[2] - 1)]
    s = s / (27.0 * rest)      # how full it is around here: 1 inside the liquid, near 0 for a lone drop
    lone = wp.clamp((.22 - s) / .14, 0.0, 1.0); W = v[i] - wp.vec3(0.0, 0.0, g * dt); V = V * (1.0 - lone) + W * lone
    if lone > 0.0: r = wind - V; k = dt / tau[i] * (1.0 + .15 * wp.length(r)) * lone; V = V + r * (k / (1.0 + k))
    v[i] = V; C[i] = wp.mat33(a[1], a[2], a[3], b[1], b[2], b[3], c[1], c[2], c[3]) * (1.0 - lone)
    q = x[i] + V * dt; e = .25 * h
    for nn in range(nb):
        d = bsd(B[nn], q)
        if d < e: gx = wp.vec3(bsd(B[nn], q + wp.vec3(e, 0.0, 0.0)) - d, bsd(B[nn], q + wp.vec3(0.0, e, 0.0)) - d, bsd(B[nn], q + wp.vec3(0.0, 0.0, e)) - d); gx = wp.normalize(gx + wp.vec3(1.0e-9, 0.0, 0.0)); q = q + gx * (e - d); Vb = B[nn].v + wp.cross(B[nn].w, q - B[nn].p); r = v[i] - Vb; rn = wp.dot(r, gx); v[i] = v[i] - gx * wp.min(rn, 0.0)
    z = (q - lo) / h - wp.vec3(.5); d = tri(sd, z[0], z[1], z[2])
    if d < e and z[2] < hi[2] - 2.0:
        gx = wp.vec3(tri(sd, z[0] + .5, z[1], z[2]) - tri(sd, z[0] - .5, z[1], z[2]), tri(sd, z[0], z[1] + .5, z[2]) - tri(sd, z[0], z[1] - .5, z[2]), tri(sd, z[0], z[1], z[2] + .5) - tri(sd, z[0], z[1], z[2] - .5)); gx = wp.normalize(gx + wp.vec3(0.0, 0.0, 1.0e-9)); q = q + gx * wp.min(e - d, h); rn = wp.dot(v[i], gx); v[i] = v[i] - gx * wp.min(rn, 0.0) * (1.0 + .25 * lone)
    fl = lo[2] + .15 * h
    if q[2] < fl: q[2] = fl; v[i] = wp.vec3(v[i][0], v[i][1], wp.max(v[i][2], -.25 * lone * v[i][2]))
    x[i] = q; foam[i] = foam[i] * wp.exp(-dt * fk)
class Foam:
    def __init__(S, lo, hi, h, cap, sd=None, ppc=8, bodies=4, dev=None, kd=.4, foamlife=6.):
        S.d = dev or ('cuda:0' if wp.is_cuda_available() else 'cpu'); S.lo = np.asarray(lo, float); S.h = h; S.n = n = tuple(int(math.ceil((b - a) / h)) for a, b in zip(lo, hi)); z = lambda s, t=wp.float32: wp.zeros(s, dtype=t, device=S.d); S.ppc = ppc; S.vol = h ** 3 / ppc; S.cap = cap; S.N = 0; S.kd = kd; S.fk = 1 / foamlife
        sh = [(n[0] + 1, n[1], n[2]), (n[0], n[1] + 1, n[2]), (n[0], n[1], n[2] + 1)]; S.u = [z(s) for s in sh]; S.m = [z(s) for s in sh]; S.t = [z(s) for s in sh]; S.tm = [z(s) for s in sh]; S.p, S.dv, S.cnt = z(n), z(n), z(n); S.ty = z(n, wp.int8)
        S.sd = wp.full(n, 1e3, dtype=wp.float32, device=S.d) if sd is None else wp.array(np.asarray(sd, 'f4'), dtype=wp.float32, device=S.d); S.x, S.v, S.C, S.on, S.tau, S.foam = z(cap, wp.vec3), z(cap, wp.vec3), z(cap, wp.mat33), z(cap, wp.int32), z(cap), z(cap); S.B = wp.array([Body() for _ in range(bodies)], dtype=Body, device=S.d); S.nb = 0; S.T = 0.; S.rng = np.random.default_rng(1)
    def centres(S): return np.stack(np.meshgrid(*[S.lo[i] + (np.arange(S.n[i]) + .5) * S.h for i in range(3)], indexing='ij'), -1)
    def add(S, x, v, tau=.25, foam=1.):      # tau: how fast a lone drop is slowed by the air (s), spread over a wide range of sizes
        k = min(len(x), S.cap - S.N)
        if k <= 0: return
        f = lambda a, t: wp.array(np.asarray(a, 'f4')[:k], dtype=t, device=S.d); c = lambda D, a, t: wp.copy(D, f(a, t), dest_offset=S.N, count=k); c(S.x, x, wp.vec3); c(S.v, v, wp.vec3); c(S.tau, tau * np.exp(S.rng.normal(0, .8, len(x))), wp.float32); c(S.foam, np.broadcast_to(np.asarray(foam, 'f4'), len(x)).copy(), wp.float32); wp.copy(S.on, wp.ones(k, dtype=wp.int32, device=S.d), dest_offset=S.N, count=k); S.N += k
    def body(S, L):
        o = []
        for b in L: B = Body(); B.kind = b['kind']; B.p = wp.vec3(*map(float, b['p'])); B.q = wp.quat(*map(float, b.get('q', (0, 0, 0, 1)))); B.v = wp.vec3(*map(float, b.get('v', (0, 0, 0)))); B.w = wp.vec3(*map(float, b.get('w', (0, 0, 0)))); B.b = wp.vec3(*map(float, b['b'])); o.append(B)
        S.nb = len(o)
        if o: S.B = wp.array(o, dtype=Body, device=S.d)
    def step(S, dt, g=9.81, its=50, wind=(0., 0., 0.)):
        L = lambda k, s, a: wp.launch(k, s, a, device=S.d); lo = wp.vec3(*S.lo); N = max(1, S.N); S.cnt.zero_(); L(mark, N, [S.x, S.on, lo, S.h, S.cnt]); L(types, S.n, [S.cnt, S.sd, S.B, S.nb, lo, S.h, S.ty])
        for a in range(3): S.u[a].zero_(); S.m[a].zero_(); L(p2g, N, [S.x, S.v, S.C, S.on, lo, S.h, a, S.u[a], S.m[a]]); L(norm, S.u[a].shape, [S.u[a], S.m[a], g * dt if a == 2 else 0.]); L(walls, S.u[a].shape, [S.u[a], a, S.ty, S.B, lo, S.h])
        L(div, S.n, [*S.u, S.cnt, S.ty, float(S.ppc), S.kd * S.h / dt * .5, S.dv])
        for i in range(its): L(sor, S.n, [S.p, S.dv, S.ty, 0, 1.75]); L(sor, S.n, [S.p, S.dv, S.ty, 1, 1.75])
        for a in range(3):
            L(grad, S.u[a].shape, [S.u[a], S.m[a], a, S.p, S.ty])
            for r in range(2): L(spread, S.u[a].shape, [S.u[a], S.m[a], S.t[a], S.tm[a]]); S.u[a], S.t[a] = S.t[a], S.u[a]; S.m[a], S.tm[a] = S.tm[a], S.m[a]
        L(g2p, N, [S.x, S.v, S.C, S.on, S.tau, S.cnt, *S.u, S.sd, S.B, S.nb, lo, S.h, dt, g, float(S.ppc), wp.vec3(*map(float, wind)), S.foam, S.fk]); S.T += dt
    def vmax(S): v = S.v.numpy()[:S.N][S.on.numpy()[:S.N] > 0]; return float(np.sqrt((v ** 2).sum(1)).max()) if len(v) else 0.
    def get(S): o = S.on.numpy()[:S.N] > 0; return S.x.numpy()[:S.N][o], S.v.numpy()[:S.N][o], S.foam.numpy()[:S.N][o], S.tau.numpy()[:S.N][o]
def fill(F, a, b, foam=0.): g = F.h / 2; X = np.stack(np.meshgrid(*[np.arange(p + g / 2, q, g) for p, q in zip(a, b)], indexing='ij'), -1).reshape(-1, 3); X += F.rng.uniform(-.2, .2, X.shape) * g; F.add(X, X * 0, foam=foam); return len(X)
if __name__ == '__main__':
    m = sys.argv[1]; t0 = time.time()
    if m == 'dam':      # Martin and Moyce 1952: 0.057 m column, front position Z/a against t*sqrt(2g/a): 1.0->~1.5 at .8, 2.5 at 1.6?, 4 at ~2.6
        a = .5; F = Foam([-.1, -.1, 0], [3.2, .4, 1.2], .02, 400000, sd=None); c = F.centres(); sd = np.minimum(np.minimum(c[..., 0], 1e3), np.minimum(c[..., 1], .3 - c[..., 1])); F.sd = wp.array(sd.astype('f4'), dtype=wp.float32, device=F.d); fill(F, [0, 0, 0], [a, .3, a]); n0 = F.N; dt = .002
        for k in range(301):
            F.step(dt)
            if k % 50 == 0: x, v, *_ = F.get(); T = F.T * math.sqrt(2 * 9.81 / a); print('t* %.2f front/a %.2f (measured about %.2f) height/a %.2f kept %.3f E %.3f' % (T, np.quantile(x[:, 0], .998) / a, np.interp(T, [0, .8, 1.2, 1.6, 2.0, 2.5, 3.2], [1, 1.22, 1.55, 2.0, 2.6, 3.4, 4.8]), np.quantile(x[:, 2], .998) / a, len(x) / n0, (.5 * (v ** 2).sum(1) + 9.81 * x[:, 2]).mean() / (9.81 * a / 2)), flush=True)
    if m == 'rest':
        F = Foam([0, 0, 0], [1, 1, 1], .025, 300000); c = F.centres(); F.sd = wp.array(np.minimum(np.minimum(c[..., 0] - .05, .95 - c[..., 0]), np.minimum(c[..., 1] - .05, .95 - c[..., 1])).astype('f4'), dtype=wp.float32, device=F.d); fill(F, [.05, .05, 0], [.95, .95, .5]); z0 = F.get()[0][:, 2].mean()
        for k in range(300): F.step(.004)
        x, v, *_ = F.get(); print('rest: mean height %.4f was %.4f  speed %.4f m/s kept %d of %d' % (x[:, 2].mean(), z0, np.sqrt((v ** 2).sum(1)).mean(), len(x), F.N))
    print('seconds', round(time.time() - t0, 1), F.d)
