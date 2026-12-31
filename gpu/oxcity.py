"""A city or a suburb round an explosion that keeps going (long-form #17): gpu/nbcity.py with a round front instead of a straight one.
   python3 gpu/oxcity.py PLACE OUT FRAMES KT X,Y [CELL]   env SLOW, BOX, TOP, VDOT (m3 of hot gas a second), R0 (radius of the detailed part), R1    -> out/nb/c_OUT/
KT = energy let out in the first second (it takes the place of a bomb of that size for the first blast); after it the growing ball of hot gas keeps pushing air outward: VDOT / (2 pi r^2)."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, nbcity as NC, nbmap as NM, landing as L; from dust import Air, splat
V3, F1, I1, F3 = L.V3, L.F1, L.I1, NC.F3; DR = 2.
def blast(kt, n=4000):      # overpressure (kPa) and arrival time at each distance (surface burst, scaled from 1 kt; Collins, Melosh & Marcus 2005)
    r = (np.arange(n) + .5) * DR; x = np.maximum(r / kt ** (1 / 3), 14.); p = 75000 * 290 / 4 / x * (1 + 3 * (290 / x) ** 1.3) / 1e3; U = 343 * np.sqrt(1 + 6 / 7 * p / 101.3); return p.astype('f4'), (np.cumsum(DR / U) - DR / U[0] / 2).astype('f4')
@wp.func
def look(a: F1, r: wp.float32): u = wp.min(r / 2.0, 3990.0); i = int(u); return a[i] + (a[i + 1] - a[i]) * (u - float(i))
@wp.func
def wind(p: wp.vec3, c: wp.vec3, P: F1, TA: F1, td: wp.float32, vd: wp.float32, t: wp.float32, z: wp.float32, sd: wp.int32):
    q = p - c; r = wp.max(wp.sqrt(q[0] * q[0] + q[1] * q[1]), 2.0); s = t - look(TA, r)
    if s < 0.0: return wp.vec3(0.0)
    k = look(P, r) / 101.3; um = 5.0 * k / 7.0 * 343.0 / wp.sqrt(1.0 + 6.0 * k / 7.0); e = um * wp.exp(-s / td) * wp.max(1.0 - s / (2.2 * td), -.25) + vd / (6.283 * r * r + 2.0 * z * z); e = wp.min(e, 420.0)
    st = wp.rand_init(sd); g = wp.vec3(p[0], p[1], p[2] - 6.0 * t) / z; n = wp.vec3(wp.noise(st, g), wp.noise(st, g + wp.vec3(31.0, 0.0, 7.0)), wp.noise(st, g + wp.vec3(0.0, 71.0, 3.0))) + .5 * wp.vec3(wp.noise(st, g * 2.3), wp.noise(st, g * 2.3 + wp.vec3(31.0, 0.0, 7.0)), wp.noise(st, g * 2.3 + wp.vec3(0.0, 71.0, 3.0)))
    return wp.vec3(q[0] / r, q[1] / r, .10 * wp.min(p[2] / z, 1.0)) * e + n * (.45 * e)
@wp.kernel
def fld(u: F3, ax: wp.int32, lo: wp.vec3, h: wp.float32, c: wp.vec3, P: F1, TA: F1, td: wp.float32, vd: wp.float32, t: wp.float32, z: wp.float32):
    i, j, k = wp.tid(); o = wp.vec3(.5); o[ax] = 0.0; u[i, j, k] = wind(lo + (wp.vec3(float(i), float(j), float(k)) + o) * h, c, P, TA, td, vd, t, z, 3)[ax]
    if ax == 2 and k == 0: u[i, j, k] = 0.0
@wp.kernel
def blow(x: V3, v: V3, w: V3, ang: V3, zz: V3, up: I1, st: F1, off: F1, ma: F1, heap: F1, src: F1, c: wp.vec3, P: F1, TA: F1, td: wp.float32, vd: wp.float32, dt: wp.float32, t: wp.float32, z: wp.float32):
    i = wp.tid(); s = zz[i]; L_ = wp.max(s[0], wp.max(s[1], s[2])); src[i] = 0.0; q = x[i] - c; r = wp.sqrt(q[0] * q[0] + q[1] * q[1]); since = t - look(TA, r)
    if since < 0.0: return
    a = wind(x[i], c, P, TA, td, vd, t, z, 3)
    if off[i] < 0.0:
        k = up[i]; lost = False
        if k >= 0: lost = off[k] >= 0.0 and t - off[k] > .10 + .25 * wp.randf(wp.rand_init(9, i))
        pr = look(P, r) * 1e3 * wp.exp(-since / td) + .6 * wp.dot(a, a) * 1.6
        if (pr > st[i] and since > wp.randf(wp.rand_init(7, i)) * .12) or lost: off[i] = t; v[i] = a * .05; src[i] = wp.max(s[0], s[1]) * s[2] * wp.min(ma[i], 1500.0) * .008
        else: return
    m = ma[i]; e = a - v[i]; f = .5 * 1.6 * 1.4 * wp.length(e) / m; v[i] = v[i] + e * (f * dt / (1.0 + f * dt)) - wp.vec3(0.0, 0.0, 9.81 * dt); n = wp.vec3(-a[1], a[0], 0.0) * (.36 * wp.length(a) / m / wp.max(s[2], 8.0) * 1.2 * dt); w[i] = L.capped(w[i] + n, w[i], wp.length(e) / L_); w[i] = w[i] / (1.0 + (.1 + .22 * L_ / m * wp.length(w[i])) * dt); y = x[i] + v[i] * dt; fl = heap[i]
    if y[2] < fl: src[i] = src[i] + ma[i] * s[0] * s[2] * 1.5e-5 * wp.length(v[i]) * dt; y = wp.vec3(y[0], y[1], fl); v[i] = wp.vec3(v[i][0], v[i][1], 0.0) * wp.exp(-1.6 * dt); w[i] = L.settle(w[i], ang[i], s, L_, dt)
    ang[i] = L.turned(ang[i], w[i] * dt); x[i] = y
@wp.kernel
def lift(den: F3, lo: wp.vec3, h: wp.float32, c: wp.vec3, P: F1, TA: F1, td: wp.float32, vd: wp.float32, dt: wp.float32, t: wp.float32, z: wp.float32):
    i, j = wp.tid(); a = wp.length(wind(lo + wp.vec3(float(i) + .5, float(j) + .5, .5) * h, c, P, TA, td, vd, t, z, 3)); q = wp.max(0.0, a - 18.0); den[i, j, 0] = den[i, j, 0] + wp.min(2.0e-5 * q * q, .25) * dt / h
if __name__ == '__main__':
    n, out, N, kt = sys.argv[1], 'out/nb/c_' + sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); cx, cy = map(float, sys.argv[5].split(',')); h = float(sys.argv[6]) if len(sys.argv) > 6 else 10.; E = lambda k, d: float(os.environ.get(k, d)); NM.use(n); os.makedirs(out, exist_ok=True); NC.FOC[n] = ((cx, cy), E('R0', 420), E('R1', 2300)); K, T = NC.build(n)
    vd = E('VDOT', 0); W = E('BOX', 500); P, TA = blast(kt); td = .28 * max(kt, .02) ** (1 / 3); FT = 1 / 30 / E('SLOW', 1); X, Z, B, Up, MA, KD, A0, ST = [K[q] for q in ('X', 'Z', 'B', 'U', 'MA', 'KD', 'A0', 'ST')]; m = len(X); A = Air([cx - W, cy - W, 0], [cx + W, cy + W, E('TOP', 200)], h); d = A.d; f = lambda a, t=wp.float32: wp.array(a, dtype=t, device=d); r = np.random.default_rng(9); z = max(9., 26 * kt ** (1 / 3))
    HP = np.where(KD == 0, .16 * np.minimum(Z[:, 2], 20.), .5 * Z.min(1) + np.where(KD >= 4, .8, 7.) * r.random(m) ** 2); V = lambda a: f(a.astype('f4'), wp.vec3); x, v, w, ang, zz = V(X), V(X * 0), V(X * 0), V(A0), V(Z); up, st, off, src, ma, hp, none = f(Up.astype('i4'), wp.int32), f(ST.astype('f4')), f(np.full(m, -1., 'f4')), f(np.zeros(m, 'f4')), f(MA.astype('f4')), f(HP.astype('f4')), f(np.zeros(m, 'f4')); P_, TA_ = f(P), f(TA); c = wp.vec3(cx, cy, 0.)
    np.savez(out + '/city.npz', X=X.astype('f4'), Z=Z.astype('f4'), B=B, U=Up, KD=KD, A0=A0.astype('f4'), T=T, dir=np.array([1., 0.]), s0=0., front=343., wind=100., kpa=100., lo=np.array([cx - W, cy - W, 0.]), h=h, FT=FT, c=np.array([cx, cy]), P=P, TA=TA); sub = max(3, math.ceil(FT * 260 / h)); dt = FT / sub; t = 0.; t0 = time.time(); lo = wp.vec3(*A.lo)
    print(n, 'buildings', len(T), 'parts', m, 'cells %.1f M' % (np.prod(A.n) / 1e6), 'kPa at 100/300/1000 m', *[round(float(P[int(q / DR)]), 1) for q in (100, 300, 1000)], flush=True)
    for q in range(N):
        o = off.numpy(); np.savez_compressed(f'{out}/{q:04d}.npz', x=x.numpy(), ang=ang.numpy().astype('f2'), off=o, den=A.den.numpy().astype('f2'))
        if q % max(1, N // 8) == 0 or q == N - 1: print(q, 't %.2f' % t, 'let go %.3f' % (o >= 0).mean(), 'dust %.2f kt' % (A.den.numpy().sum() * h ** 3 / 1e6), 'fastest %.0f' % np.linalg.norm(v.numpy(), axis=1).max(), '%.0f s' % (time.time() - t0), flush=True)
        for k in range(sub):
            [wp.launch(fld, A.u[a].shape, [A.u[a], a, lo, h, c, P_, TA_, td, vd, t, z], device=d) for a in range(3)]; wp.launch(blow, m, [x, v, w, ang, zz, up, st, off, ma, hp, src, c, P_, TA_, td, vd, dt, t, z], device=d); wp.launch(lift, A.n[:2], [A.den, lo, h, c, P_, TA_, td, vd, dt, t, z], device=d); A.occ.zero_(); A.mom.zero_(); wp.launch(splat, m, [x, v, none, src, lo, h, A.occ, A.mom, A.den], device=d); A.carry(A.den, wp.vec3(0., 0., 0.), dt / h, A.dt3, A.u, 1); wp.copy(A.den, A.dt3[2]); t += dt
    print('DONE', round(time.time() - t0), 's')
