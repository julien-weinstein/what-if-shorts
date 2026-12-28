# Dust and the air that carries it, on the GPU (Warp). Air on a staggered grid is pushed aside and dragged along by the solid pieces (and by the bullet); every snapped joint gives off powder,
# which the air carries (MacCormack), and which weighs the air down, so that thick clouds pour and roll along the ground. Units m, kg, s; density = kg of dust per cubic metre.
import numpy as np, warp as wp, math
wp.init(); F3 = wp.array3d(dtype=wp.float32)
@wp.func
def tri(a: wp.array3d(dtype=wp.float32), x: wp.float32, y: wp.float32, z: wp.float32):
    x = wp.clamp(x, 0.0, float(a.shape[0]) - 1.001); y = wp.clamp(y, 0.0, float(a.shape[1]) - 1.001); z = wp.clamp(z, 0.0, float(a.shape[2]) - 1.001); i = int(x); j = int(y); k = int(z); f = x - float(i); g = y - float(j); h = z - float(k)
    return ((a[i, j, k] * (1.0 - h) + a[i, j, k + 1] * h) * (1.0 - g) + (a[i, j + 1, k] * (1.0 - h) + a[i, j + 1, k + 1] * h) * g) * (1.0 - f) + ((a[i + 1, j, k] * (1.0 - h) + a[i + 1, j, k + 1] * h) * (1.0 - g) + (a[i + 1, j + 1, k] * (1.0 - h) + a[i + 1, j + 1, k + 1] * h) * g) * f
@wp.func
def vel(u: wp.array3d(dtype=wp.float32), v: wp.array3d(dtype=wp.float32), w: wp.array3d(dtype=wp.float32), p: wp.vec3): return wp.vec3(tri(u, p[0] + .5, p[1], p[2]), tri(v, p[0], p[1] + .5, p[2]), tri(w, p[0], p[1], p[2] + .5))      # p in cells, cell centres at whole numbers
@wp.kernel
def adv(a: F3, u: F3, v: F3, w: F3, o: wp.vec3, c: wp.float32, zero: wp.int32, out: F3):
    i, j, k = wp.tid(); p = wp.vec3(float(i), float(j), float(k)) + o; m = p - vel(u, v, w, p) * (.5 * c); q = p - vel(u, v, w, m) * c - o; r = tri(a, q[0], q[1], q[2])
    if zero == 1 and (q[0] < 0.0 or q[1] < 0.0 or q[0] > float(a.shape[0] - 1) or q[1] > float(a.shape[1] - 1) or q[2] > float(a.shape[2] - 1)): r = 0.0      # clean air blows in from outside
    out[i, j, k] = r
@wp.kernel
def corr(a: F3, f: F3, b: F3, u: F3, v: F3, w: F3, o: wp.vec3, c: wp.float32, out: F3):
    i, j, k = wp.tid(); p = wp.vec3(float(i), float(j), float(k)) + o; m = p - vel(u, v, w, p) * (.5 * c); q = p - vel(u, v, w, m) * c - o; I = wp.clamp(int(q[0]), 0, a.shape[0] - 2); J = wp.clamp(int(q[1]), 0, a.shape[1] - 2); K = wp.clamp(int(q[2]), 0, a.shape[2] - 2); lo = wp.float32(1.0e30); hi = wp.float32(-1.0e30)
    for A in range(2):
        for B in range(2):
            for C in range(2): e = a[I + A, J + B, K + C]; lo = wp.min(lo, e); hi = wp.max(hi, e)
    e = f[i, j, k] + .5 * (a[i, j, k] - b[i, j, k])
    if e < lo or e > hi: e = f[i, j, k]
    out[i, j, k] = e
@wp.kernel
def splat(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), vol: wp.array(dtype=wp.float32), src: wp.array(dtype=wp.float32), lo: wp.vec3, h: wp.float32, occ: F3, mom: wp.array3d(dtype=wp.vec3), den: F3):
    n = wp.tid(); p = (x[n] - lo) / h - wp.vec3(.5); I = int(wp.floor(p[0])); J = int(wp.floor(p[1])); K = int(wp.floor(p[2]))
    for a in range(2):
        for b in range(2):
            for c in range(2):
                i = I + a; j = J + b; k = K + c
                if i >= 0 and j >= 0 and k >= 0 and i < occ.shape[0] and j < occ.shape[1] and k < occ.shape[2]: t = (1.0 - wp.abs(p[0] - float(i))) * (1.0 - wp.abs(p[1] - float(j))) * (1.0 - wp.abs(p[2] - float(k))); q = t * vol[n] / (h * h * h); wp.atomic_add(occ, i, j, k, q); wp.atomic_add(mom, i, j, k, v[n] * q); wp.atomic_add(den, i, j, k, t * src[n] / (h * h * h))
@wp.kernel
def bullet(lo: wp.vec3, h: wp.float32, tip: wp.vec3, sp: wp.float32, R: wp.float32, L: wp.float32, N: wp.float32, occ: F3, mom: wp.array3d(dtype=wp.vec3)):
    i, j, k = wp.tid(); d = lo + wp.vec3(float(i) + .5, float(j) + .5, float(k) + .5) * h - tip; s = -d[0]
    if s > 0.0 and s < L:
        u = wp.min(1.0, s / N); r = R * wp.sqrt(wp.max(0.0, u * (2.0 - u))); q = wp.clamp((r - wp.sqrt(d[1] * d[1] + d[2] * d[2])) / h + .5, 0.0, 1.0)
        if q > 0.0: occ[i, j, k] = occ[i, j, k] + q; mom[i, j, k] = mom[i, j, k] + wp.vec3(sp * q, 0.0, 0.0)
@wp.kernel
def push(u: F3, ax: wp.int32, occ: F3, mom: wp.array3d(dtype=wp.vec3), den: F3, gdt: wp.float32):      # air next to a piece moves with it; dusty air is heavy
    i, j, k = wp.tid(); a = wp.vec3i(i, j, k); b = a; b[ax] = b[ax] - 1
    if b[ax] < 0 or a[ax] >= occ.shape[ax]:
        if ax == 2 and k == 0: u[i, j, k] = 0.0
        return
    o = occ[a[0], a[1], a[2]] + occ[b[0], b[1], b[2]]
    if ax == 2: c = .5 * (den[a[0], a[1], a[2]] + den[b[0], b[1], b[2]]); u[i, j, k] = u[i, j, k] - gdt * c / (1.2 + c)
    if o > 1.0e-6: s = (mom[a[0], a[1], a[2]][ax] + mom[b[0], b[1], b[2]][ax]) / o; u[i, j, k] = u[i, j, k] + (s - u[i, j, k]) * wp.min(1.0, o)
@wp.kernel
def div(u: F3, v: F3, w: F3, d: F3): i, j, k = wp.tid(); d[i, j, k] = u[i + 1, j, k] - u[i, j, k] + v[i, j + 1, k] - v[i, j, k] + w[i, j, k + 1] - w[i, j, k]
@wp.func
def at(p: wp.array3d(dtype=wp.float32), i: wp.int32, j: wp.int32, k: wp.int32):      # open sides and top (0), solid ground
    if i < 0 or j < 0 or i >= p.shape[0] or j >= p.shape[1] or k >= p.shape[2]: return 0.0
    return p[i, j, wp.max(k, 0)]
@wp.kernel
def sor(p: F3, d: F3, col: wp.int32, om: wp.float32):
    i, j, k = wp.tid()
    if (i + j + k) % 2 != col: return
    p[i, j, k] = p[i, j, k] + om * ((at(p, i - 1, j, k) + at(p, i + 1, j, k) + at(p, i, j - 1, k) + at(p, i, j + 1, k) + at(p, i, j, k - 1) + at(p, i, j, k + 1) - d[i, j, k]) / 6.0 - p[i, j, k])
@wp.kernel
def grad(u: F3, ax: wp.int32, p: F3):
    i, j, k = wp.tid()
    if ax == 2 and k == 0: return
    b = wp.vec3i(i, j, k); b[ax] = b[ax] - 1; u[i, j, k] = u[i, j, k] - (at(p, i, j, k) - at(p, b[0], b[1], b[2]))
class Air:
    def __init__(S, lo, hi, h, dev=None):
        S.d = dev or ('cuda:0' if wp.is_cuda_available() else 'cpu'); S.lo, S.h = np.asarray(lo, float), h; S.n = n = tuple(int(math.ceil((b - a) / h)) for a, b in zip(lo, hi)); z = lambda s, t=wp.float32: wp.zeros(s, dtype=t, device=S.d); S.u = [z((n[0] + 1, n[1], n[2])), z((n[0], n[1] + 1, n[2])), z((n[0], n[1], n[2] + 1))]; S.t = [[z(a.shape) for a in S.u] for _ in range(3)]; S.den, S.occ, S.p, S.dv = z(n), z(n), z(n), z(n); S.dt3 = [z(n) for _ in range(3)]; S.mom = z(n, wp.vec3)
    def L(S, k, shape, a): wp.launch(k, shape, a, device=S.d)
    def carry(S, a, o, c, t, U, zero=0): S.L(adv, a.shape, [a, *U, o, c, zero, t[0]]); S.L(adv, a.shape, [t[0], *U, o, -c, zero, t[1]]); S.L(corr, a.shape, [a, t[0], t[1], *U, o, c, t[2]])
    def step(S, dt, x, v, vol, src, slug=None, g=9.81, its=60):      # x, v = Warp arrays of the pieces; vol m3 each; src = kg of dust each gives off during this step
        n = S.n; c = dt / S.h; O = [wp.vec3(-.5, 0, 0), wp.vec3(0, -.5, 0), wp.vec3(0, 0, -.5)]
        for a, o, *t in zip(S.u, O, *S.t): S.carry(a, o, c, t, S.u)
        S.carry(S.den, wp.vec3(0, 0, 0), c, S.dt3, S.u, 1); S.den, S.dt3[2] = S.dt3[2], S.den; S.u, S.t[2] = S.t[2], S.u; S.occ.zero_(); S.mom.zero_(); S.L(splat, len(x), [x, v, vol, src, wp.vec3(*S.lo), S.h, S.occ, S.mom, S.den])
        if slug is not None: S.L(bullet, n, [wp.vec3(*S.lo), S.h, slug.p, slug.v[0], slug.R, slug.L, slug.N, S.occ, S.mom])
        for ax in range(3): S.L(push, S.u[ax].shape, [S.u[ax], ax, S.occ, S.mom, S.den, g * dt])
        S.L(div, n, [*S.u, S.dv])
        for i in range(its): S.L(sor, n, [S.p, S.dv, 0, 1.85]); S.L(sor, n, [S.p, S.dv, 1, 1.85])
        for ax in range(3): S.L(grad, S.u[ax].shape, [S.u[ax], ax, S.p])
    def mass(S): return float(S.den.numpy().sum()) * S.h ** 3
if __name__ == '__main__':      # check: a heavy lump of dusty air falls, spreads along the ground, and keeps its mass
    import time; A = Air([-6, -6, 0], [6, 6, 6], .25); X = np.stack(np.meshgrid(*[np.linspace(-1, 1, 12)] * 2, np.linspace(2, 4, 12), indexing='ij'), -1).reshape(-1, 3).astype('f4'); f = lambda a, t=wp.float32: wp.array(a, dtype=t, device=A.d); m = len(X); t0 = time.time()
    for k in range(40):
        A.step(.05, f(X, wp.vec3), f(X * 0, wp.vec3), f(np.zeros(m, 'f4')), f(np.full(m, 8. / m if k == 0 else 0., 'f4')))
        if k % 8 == 7: D = A.den.numpy(); z = (np.arange(A.n[2]) + .5) * A.h; r = np.abs((np.arange(A.n[0]) + .5) * A.h - 6); A.L(div, A.n, [*A.u, A.dv]); print(f't {(k + 1) * .05:.1f} mass {A.mass():.2f} height {(D.sum((0, 1)) * z).sum() / D.sum():.2f} width {(D.sum((1, 2)) * r).sum() / D.sum():.2f} fastest {np.abs(A.u[2].numpy()).max():.1f} leak {np.abs(A.dv.numpy()).max():.3f}', round(time.time() - t0, 1), 's')
