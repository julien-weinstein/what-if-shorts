"""New York round Madison Square Garden, hit by a concert (long-form #18): gpu/oxcity.py with one blast on EVERY beat, each as strong as the loudness says.
   python3 gpu/lzcity.py OUT FRAMES DB*BEATS,DB*BEATS,.. [CELL]    (the last loudness stays); 30 frames a second in real time.   env BOX, TOP, R0, R1   -> out/lz/c_OUT
Energy of one beat = power x 0.714 s (84 beats a minute); overpressure and arrival times of each front from Collins, Melosh & Marcus 2005, as in oxcity.py. Later, stronger fronts run faster and overtake."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../long/loud']
import numpy as np, warp as wp, nbcity as NC, nbmap as NM, landing as L, oxcity as OC; from calc import W as WATT, TNT; from dust import Air, splat
V3, F1, I1, F3 = L.V3, L.F1, L.I1, NC.F3; BEAT = 60 / 84; M = (-286.4, 1723.5); NR = 4000; DR = 2.
class Kit(NC.Kit):      # the Garden: a drum of concrete panels, 130 m across and 40 m high, with (ROOF=1) a cable roof in 5 rings
    def out(S):
        cx, cy = M; r = np.random.default_rng(3); n = 44; H = 40.; R = 65.
        for i in range(n):
            a = (i + .5) / n * 2 * math.pi; u = -1
            for k in range(4): u = S.put((cx + R * math.cos(a), cy + R * math.sin(a), (k + .5) * H / 4), (.7, 2 * math.pi * R / n - .25, H / 4 - .15), u, 420., 2, 42e3 * math.exp(r.uniform(-.2, .6)) * (1 - .1 * k), (0, 0, a))
        if os.environ.get('ROOF'):
            for j, (a0, a1, m) in enumerate(((3, 16, 8), (16, 30, 16), (30, 43, 24), (43, 54, 32), (54, 65, 40))):
                for i in range(m): a = (i + .5) / m * 2 * math.pi; c = (a0 + a1) / 2; S.put((cx + c * math.cos(a), cy + c * math.sin(a), H + 1.2 - .0016 * (65 * 65 - c * c) * .6), (a1 - a0 - .2, 2 * math.pi * c / m - .2, .45), -1, 151., 2, 2.2e3 * math.exp(r.uniform(0, 1.)), (0, 0, a))
        S.n += 1; return super().out()
NC.Kit = Kit
def kt(db): return WATT(db) * BEAT / TNT / 1e3
@wp.func
def at(a: F1, k: wp.int32, r: wp.float32): u = wp.min(r / 2.0, 3990.0); i = int(u); o = k * 4000; return a[o + i] + (a[o + i + 1] - a[o + i]) * (u - float(i))
@wp.func
def last(TA: F1, nb: wp.int32, r: wp.float32, t: wp.float32):      # the newest front that has passed here
    b = int(-1)
    for k in range(nb):
        if t > float(k) * 0.7142857 + at(TA, k, r): b = k
    return b
@wp.func
def wind(p: wp.vec3, c: wp.vec3, P: F1, TA: F1, TD: F1, nb: wp.int32, t: wp.float32):
    q = p - c; z_ = wp.max(0.0, q[2] - 8.0) * wp.clamp((260.0 - wp.sqrt(q[0] * q[0] + q[1] * q[1])) / 160.0, 0.0, 1.0); r = wp.max(wp.sqrt(q[0] * q[0] + q[1] * q[1] + z_ * z_), 2.0); b = last(TA, nb, r, t)
    if b < 0: return wp.vec3(0.0)
    e = float(0.0)
    for k in range(wp.max(0, b - 2), b + 1):
        s = t - float(k) * 0.7142857 - at(TA, k, r)
        if s > 0.0: g = at(P, k, r) / 101.3; um = 5.0 * g / 7.0 * 343.0 / wp.sqrt(1.0 + 6.0 * g / 7.0); e = e + um * wp.exp(-s / TD[k]) * wp.max(1.0 - s / (2.2 * TD[k]), -.25)
    e = wp.clamp(e, -60.0, 420.0); z = 30.0; st = wp.rand_init(3); g3 = wp.vec3(p[0], p[1], p[2] - 6.0 * t) / z; n = wp.vec3(wp.noise(st, g3), wp.noise(st, g3 + wp.vec3(31.0, 0.0, 7.0)), wp.noise(st, g3 + wp.vec3(0.0, 71.0, 3.0))) + .5 * wp.vec3(wp.noise(st, g3 * 2.3), wp.noise(st, g3 * 2.3 + wp.vec3(31.0, 0.0, 7.0)), wp.noise(st, g3 * 2.3 + wp.vec3(0.0, 71.0, 3.0)))
    return wp.vec3(q[0] / r, q[1] / r, wp.max(.10 * wp.min(p[2] / z, 1.0), z_ / r)) * e + n * (.45 * wp.abs(e))
@wp.kernel
def fld(u: F3, ax: wp.int32, lo: wp.vec3, h: wp.float32, c: wp.vec3, P: F1, TA: F1, TD: F1, nb: wp.int32, t: wp.float32):
    i, j, k = wp.tid(); o = wp.vec3(.5); o[ax] = 0.0; u[i, j, k] = wind(lo + (wp.vec3(float(i), float(j), float(k)) + o) * h, c, P, TA, TD, nb, t)[ax]
    if ax == 2 and k == 0: u[i, j, k] = 0.0
@wp.kernel
def blow(x: V3, v: V3, w: V3, ang: V3, zz: V3, up: I1, st: F1, off: F1, ma: F1, heap: F1, src: F1, c: wp.vec3, P: F1, TA: F1, TD: F1, nb: wp.int32, dt: wp.float32, t: wp.float32):
    i = wp.tid(); s = zz[i]; L_ = wp.max(s[0], wp.max(s[1], s[2])); src[i] = 0.0; q = x[i] - c; z_ = wp.max(0.0, q[2] - 8.0) * wp.clamp((260.0 - wp.sqrt(q[0] * q[0] + q[1] * q[1])) / 160.0, 0.0, 1.0); r = wp.sqrt(q[0] * q[0] + q[1] * q[1] + z_ * z_); b = last(TA, nb, r, t)
    if b < 0: return
    a = wind(x[i], c, P, TA, TD, nb, t); since = t - float(b) * 0.7142857 - at(TA, b, r)
    if off[i] < 0.0:
        k = up[i]; lost = False
        if k >= 0: lost = off[k] >= 0.0 and t - off[k] > .10 + .25 * wp.randf(wp.rand_init(9, i))
        pr = at(P, b, r) * 1e3 * wp.exp(-since / TD[b]) + .6 * wp.dot(a, a) * 1.6
        if (pr > st[i] and since > wp.randf(wp.rand_init(7, i)) * .12) or lost: off[i] = t; v[i] = a * .05; u_ = 14.0 + 12.0 * wp.randf(wp.rand_init(11, i)); v[i] = v[i] + wp.where(ma[i] == 151.0, wp.vec3(q[0] * .16, q[1] * .16, u_), wp.vec3(0.0));  src[i] = wp.max(s[0], s[1]) * s[2] * wp.min(ma[i], 1500.0) * .008
        else: return
    m = ma[i]; e = a - v[i]; f = .5 * 1.6 * 1.4 * wp.length(e) / m; v[i] = v[i] + e * (f * dt / (1.0 + f * dt)) - wp.vec3(0.0, 0.0, 9.81 * dt); n = wp.vec3(-a[1], a[0], 0.0) * (.36 * wp.length(a) / m / wp.max(s[2], 8.0) * 1.2 * dt); w[i] = L.capped(w[i] + n, w[i], wp.length(e) / L_); w[i] = w[i] / (1.0 + (.1 + .22 * L_ / m * wp.length(w[i])) * dt); y = x[i] + v[i] * dt; fl = heap[i]
    if y[2] < fl: src[i] = src[i] + ma[i] * s[0] * s[2] * 1.5e-5 * wp.length(v[i]) * dt; y = wp.vec3(y[0], y[1], fl); v[i] = wp.vec3(v[i][0], v[i][1], 0.0) * wp.exp(-1.6 * dt); w[i] = L.settle(w[i], ang[i], s, L_, dt)
    ang[i] = L.turned(ang[i], w[i] * dt); x[i] = y
@wp.kernel
def lift(den: F3, lo: wp.vec3, h: wp.float32, c: wp.vec3, P: F1, TA: F1, TD: F1, nb: wp.int32, dt: wp.float32, t: wp.float32):
    i, j = wp.tid(); a = wp.length(wind(lo + wp.vec3(float(i) + .5, float(j) + .5, .5) * h, c, P, TA, TD, nb, t)); q = wp.max(0.0, a - 18.0); den[i, j, 0] = den[i, j, 0] + wp.min(2.0e-5 * q * q, .25) * dt / h
if __name__ == '__main__':
    out, N = 'out/lz/c_' + sys.argv[1], int(sys.argv[2]); LV = [float(q.split('*')[0]) for q in sys.argv[3].split(',') for _ in range(int(q.split('*')[1]))]; h = float(sys.argv[4]) if len(sys.argv) > 4 else 12.; E = lambda k, d: float(os.environ.get(k, d)); NM.use('nyc'); os.makedirs(out, exist_ok=True); cx, cy = M; NC.FOC['nyc'] = ((cx, cy), E('R0', 520), E('R1', 2600)); NC.CLEAR['nyc'] = [(cx, cy, 72)]; K, T = NC.build('nyc'); T = np.vstack([T, [[cx, cy, 40.]]])      # the Garden itself is drawn by lzview.py
    nb = int(N / 30 / BEAT) + 1; DBS = [LV[min(k, len(LV) - 1)] for k in range(nb)]; KT = [kt(q) for q in DBS]; B_ = [OC.blast(q, NR) for q in KT]; PP, TT = np.concatenate([b[0] for b in B_]), np.concatenate([b[1] for b in B_]); TD_ = np.array([.28 * max(q, .02) ** (1 / 3) for q in KT], 'f4'); W = E('BOX', 900); FT = 1 / 30
    X, Z, B, Up, MA, KD, A0, ST = [K[q] for q in ('X', 'Z', 'B', 'U', 'MA', 'KD', 'A0', 'ST')]; m = len(X); A = Air([cx - W, cy - W, 0], [cx + W, cy + W, E('TOP', 260)], h); d = A.d; f = lambda a, t=wp.float32: wp.array(a, dtype=t, device=d); r = np.random.default_rng(9)
    HP = np.where(KD == 0, .16 * np.minimum(Z[:, 2], 20.), .5 * Z.min(1) + np.where(KD >= 4, .8, 7.) * r.random(m) ** 2); V = lambda a: f(a.astype('f4'), wp.vec3); x, v, w, ang, zz = V(X), V(X * 0), V(X * 0), V(A0), V(Z); up, st, off, src, ma, hp, none = f(Up.astype('i4'), wp.int32), f(ST.astype('f4')), f(np.full(m, -1., 'f4')), f(np.zeros(m, 'f4')), f(MA.astype('f4')), f(HP.astype('f4')), f(np.zeros(m, 'f4')); P_, TA_, TD = f(PP), f(TT), f(TD_); c = wp.vec3(cx, cy, 0.)
    np.savez(out + '/city.npz', X=X.astype('f4'), Z=Z.astype('f4'), B=B, U=Up, KD=KD, A0=A0.astype('f4'), T=T, dir=np.array([1., 0.]), s0=0., front=343., wind=100., kpa=100., lo=np.array([cx - W, cy - W, 0.]), h=h, FT=FT, c=np.array([cx, cy]), P=B_[-1][0], TA=B_[0][1], PK=np.stack([b[0] for b in B_]), TK=np.stack([b[1] for b in B_]), DB=DBS, KT=KT); sub = max(3, math.ceil(FT * 260 / h)); dt = FT / sub; t = 0.; t0 = time.time(); lo = wp.vec3(*A.lo)
    print('buildings', len(T), 'parts', m, 'cells %.1f M' % (np.prod(A.n) / 1e6), 'beats', nb, 'kt per beat', np.round(KT, 3), '\nkPa at 100/300/1000/2000 m', *[[round(float(b[0][int(q / DR) - (q == 8000)]), 1) for q in (100, 300, 1000, 2000)] for b in (B_[0], B_[-1])], flush=True)
    for q in range(N):
        o = off.numpy(); np.savez_compressed(f'{out}/{q:04d}.npz', x=x.numpy(), ang=ang.numpy().astype('f2'), off=o, den=A.den.numpy().astype('f2'))
        if q % max(1, N // 12) == 0 or q == N - 1: dd = np.linalg.norm(X[:, :2] - [cx, cy], axis=1); print(q, 't %.2f' % t, 'let go %.3f' % (o >= 0).mean(), 'furthest %.0f m' % (np.percentile(dd[o >= 0], 98) if (o >= 0).any() else 0), 'dust %.2f kt' % (A.den.numpy().sum() * h ** 3 / 1e6), 'fastest %.0f' % np.linalg.norm(v.numpy(), axis=1).max(), '%.0f s' % (time.time() - t0), flush=True)
        for k in range(sub):
            if k == 0: [wp.launch(fld, A.u[a].shape, [A.u[a], a, lo, h, c, P_, TA_, TD, nb, t], device=d) for a in range(3)]
            wp.launch(blow, m, [x, v, w, ang, zz, up, st, off, ma, hp, src, c, P_, TA_, TD, nb, dt, t], device=d); wp.launch(lift, A.n[:2], [A.den, lo, h, c, P_, TA_, TD, nb, dt, t], device=d); A.occ.zero_(); A.mom.zero_(); wp.launch(splat, m, [x, v, none, src, lo, h, A.occ, A.mom, A.den], device=d); A.carry(A.den, wp.vec3(0., 0., 0.), dt / h, A.dt3, A.u, 1); wp.copy(A.den, A.dt3[2]); t += dt
    print('DONE', round(time.time() - t0), 's')
