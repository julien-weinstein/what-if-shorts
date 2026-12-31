"""t2city.py for the places of long-form #16 (gpu/nbmap.py): the wave that never fades, coming from New York.   python3 gpu/nbcity.py PLACE KPA OUT FRAMES [CELL]   env SLOW = times slower than real   -> out/nb/OUT/city.npz + NNNN.npz
The wave is worked out, not drawn: front speed, wind behind it and its pressure follow from the overpressure (Rankine-Hugoniot); the pressure then stays for many seconds, because the explosion is that big.
Outside walls let go at 7 to 20 kPa, house walls at 9 to 22, concrete frames at 45 to 95. What has let go is carried by the wind and falls. x east, y north, metres from the city's centre."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, t2map as TM; from dust import Air, vel, F3; import landing as L; from towns import Kit; from scipy.spatial.transform import Rotation as Ro
V3, F1, I1 = L.V3, L.F1, L.I1; C0 = 343.
def front(k): p = k / 101.3; return C0 * math.sqrt(1 + 6 * p / 7), 5 * p / 7 * C0 / math.sqrt(1 + 6 * p / 7)      # speed of the front, wind behind it
FOC = dict(nyc=((1500, 0), 1., 8500.), chi=((250, 150), 1200., 3900.), par=((0, 0), 900., 2900.), dxb=((0, 0), 1100., 3400.), per=((60, 150), 1100., 3400.), lev=((-1200, 650), 420., 2300.), giz=((800, 300), 900., 3600.))
CLEAR = dict(par=[(0, 0, 85), (-70, 60, 60)], dxb=[(0, 0, 90)], giz=[(0, 0, 175), (490, 0, 60), (-334, -357, 160), (-572, -744, 80)])      # room for the landmark
import nbmap as NM; MN = {}; FINE = ('lev',)      # centre of the detailed part, its radius, radius of everything
def fine(K, x, y, w, d, a, H, r):      # timber house or barn: studs-and-boards panels, floors, rafters (towns.house), turned to its true direction
    from towns import house; i0 = len(K.P); m = K.n; w, d, a = (w, d, a) if w >= d else (d, w, a + math.pi / 2); n = max(1, min(3, int(round((H - 2) / 2.8)))); house(K, 0., 0., r, w, d, n, 1.6 if max(w, d) < 16 else 2.6); K.n = m; Q = Ro.from_rotvec([0, 0, a]); P = np.array(K.P[i0:]); P[:, :3] = Q.apply(P[:, :3]) + [x, y, 0]; P[:, 6:9] = (Q * Ro.from_rotvec(P[:, 6:9])).as_rotvec(); P[:, 13] *= 3.2; K.P[i0:] = [tuple(q) for q in P]
def rects(n):      # every building as a rectangle: centre, width, depth, turn, height
    z = np.load(f'{TM.OUT}/{MN.get(n, n)}_b.npz'); P, O, H = z['P'].astype(float), z['O'], z['H'].astype(float); c0 = np.zeros(2); R = np.zeros((len(H), 6)); r = np.random.default_rng(1)
    for i in range(len(H)):
        p = P[O[i]:O[i + 1]]; e = np.roll(p, -1, 0) - p; l = np.hypot(*e.T); a = math.atan2(*e[l.argmax()][::-1]); c, s = math.cos(a), math.sin(a); q = p @ np.array([[c, -s], [s, c]]); lo, hi = q.min(0), q.max(0); m = (lo + hi) / 2; x, y = p[:, 0], p[:, 1]; A = abs((x * np.roll(y, -1) - y * np.roll(x, -1)).sum()) / 2; w = hi - lo; f = min(1., math.sqrt(A / max(1., w.prod()))) ** .7; R[i] = (*(np.array([[c, -s], [s, c]]) @ m - c0), w[0] * f, w[1] * f, a, H[i] or (5.5 + 2.5 * r.random() if A < 260 else 7 + 5 * r.random()))
    return R
def build(n):
    R = rects(n); (fx, fy), r0, r1 = FOC[n]; d = np.hypot(R[:, 0] - fx, R[:, 1] - fy); o = d < r1; [np.logical_and(o, np.hypot(R[:, 0] - a, R[:, 1] - b) > c, out=o) for a, b, c in CLEAR.get(n, [])]; R, d = R[o], d[o]; K = Kit(); r = np.random.default_rng(4); T = []
    for (x, y, w, dp, a, H), q in zip(R, d):
        c, s = math.cos(a), math.sin(a); at = lambda u, v: (x + c * u - s * v, y + s * u + c * v); tn = (0, 0, a); sm = w * dp < 300 and H < 13
        if n in FINE and q < r0 and H < 16 and max(w, dp) < 60: fine(K, x, y, w, dp, a, H, r)
        elif sm:
            st = 9e3 * math.exp(r.uniform(0, .9))
            if q < r0 * 1.35:      # house: four walls and a roof of two halves
                W = [K.put((*at(e * w / 2, 0), H * .36), (.25, dp, H * .72), -1, 60., 4, st, tn) for e in (-1, 1)] + [K.put((*at(0, e * dp / 2), H * .36), (w, .25, H * .72), -1, 60., 4, st, tn) for e in (-1, 1)]
                for e in (-1, 1): K.put((*at(0, e * dp * .26), H * .80), (w + .6, dp * .53, .3), W[2 + (e > 0)], 40., 5, st * .8, tn)
            else: K.put((*at(0, 0), H / 2), (w, dp, H), -1, 900., 0, st, tn)
        elif q < r0 and (H > 26 or q < r0 * .6):      # tower: concrete core and floors, wall panels hung on the floors
            fr = 45e3 * math.exp(r.uniform(0, .75)); g = 12. if H < 170 else 15.; m = max(1, int(round(H / g))); h = H / m; core = -1; wl = 7e3 * math.exp(r.uniform(0, .5))
            for k in range(m):
                t = 1. if H < 120 else (1. if k < .72 * m else .82 if k < .9 * m else .62); wk, dk = w * t, dp * t; core = K.put((*at(0, 0), (k + .5) * h), (wk * .34, dk * .34, h), core, 2600., 2, fr, tn); F = [K.put((*at(e * wk * .25, 0), (k + 1) * h - .3), (wk * .5 - .3, dk - .5, .6), core, 1500., 2, fr * .8, tn) for e in (-1, 1)]
                nw, nd = max(1, int(round(wk / 26))), max(1, int(round(dk / 26)))
                for e in (-1, 1):
                    for i in range(nd): v = ((i + .5) / nd - .5) * dk; K.put((*at(e * wk / 2, v), (k + .5) * h), (.4, dk / nd, h), F[int(e > 0)], 160., 1, wl * r.uniform(.9, 1.5), tn)
                    for i in range(nw): u = ((i + .5) / nw - .5) * wk; K.put((*at(u, e * dk / 2), (k + .5) * h), (wk / nw, .4, h), F[int(u > 0)], 160., 1, wl * r.uniform(.9, 1.5), tn)
            if H > 60: q_ = r.uniform(.2, .4, 2); K.put((*at(0, 0), H + 3), (w * q_[0], dp * q_[1], 6.), core, 500., 3, fr * .5, tn)
        elif q < r0 * 1.7 and (max(w, dp) > 26 or H > 14):      # halls, blocks, the stadium: storeys of wall panels with roof plates on columns
            hole = w * dp > 22000 and H > 20; g = 22. if H < 14 else 26.; nu, nv = max(1, int(round(w / g))), max(1, int(round(dp / g))); m = max(1, int(round(H / 14))); h = H / m; st = 9e3 * math.exp(r.uniform(0, .8)); fr = 28e3 * math.exp(r.uniform(0, 1.)); prev = {}
            for k in range(m):
                new = {}
                for i in range(nu):
                    for j in range(nv):
                        u, v = ((i + .5) / nu - .5) * w, ((j + .5) / nv - .5) * dp; e_ = min(i, nu - 1 - i, j, nv - 1 - j)
                        if hole and e_ >= max(2, int(42 / g)): continue
                        if e_ > 0 and k < m - 1 and not hole: new[i, j] = prev.get((i, j), -1); continue
                        o_ = K.put((*at(u, v), (k + .5) * h), (1.2, 1.2, h), prev.get((i, j), -1), 2600., 2, fr, tn); new[i, j] = K.put((*at(u, v), (k + 1) * h - .3), (w / nu - .1, dp / nv - .1, .5), o_, 420. if H < 20 else 900., 2, fr * .6, tn)
                        for s_, on in ((-1, i == 0), (1, i == nu - 1)):
                            if on: K.put((*at(s_ * w / 2, v), (k + .5) * h), (.4, dp / nv, h), new[i, j], 160., 1, st * r.uniform(.8, 1.5), tn)
                        for s_, on in ((-1, j == 0), (1, j == nv - 1)):
                            if on: K.put((*at(u, s_ * dp / 2), (k + .5) * h), (w / nu, .4, h), new[i, j], 160., 1, st * r.uniform(.8, 1.5), tn)
                prev = new
        else: K.put((*at(0, 0), H / 2), (w, dp, H), -1, 6000., 0, (18e3 if H > 20 else 11e3) * math.exp(r.uniform(0, 1.2)), tn)      # far off: it caves in where it stands
        K.n += 1; T.append((x, y, H))
    return K.out(), np.array(T)
@wp.func
def wind(p: wp.vec3, d: wp.vec2, s0: wp.float32, U: wp.float32, um: wp.float32, td: wp.float32, t: wp.float32, sd: wp.int32):      # behind the front: strong wind, slower near the ground, with gusts
    s = U * t - (p[0] * d[0] + p[1] * d[1] - s0)
    if s < 0.0: return wp.vec3(0.0)
    e = um * wp.exp(-s / U / td) * wp.min(1.0, .55 + .45 * wp.pow(wp.max(p[2], 1.0) / 60.0, .25)); q = wp.rand_init(sd); g = wp.vec3(p[0] - d[0] * um * .7 * t, p[1] - d[1] * um * .7 * t, p[2]); n = wp.vec3(wp.noise(q, g / 55.0) + .5 * wp.noise(q, g / 23.0), wp.noise(q, (g + wp.vec3(311.0, 0.0, 0.0)) / 55.0) + .5 * wp.noise(q, (g + wp.vec3(97.0, 5.0, 0.0)) / 23.0), wp.noise(q, (g + wp.vec3(0.0, 711.0, 0.0)) / 55.0) + .5 * wp.noise(q, (g + wp.vec3(0.0, 55.0, 9.0)) / 23.0)); up = wp.min(1.0, wp.max(p[2], 0.0) / 30.0)
    return wp.vec3(d[0], d[1], 0.0) * e + wp.vec3(n[0], n[1], n[2] * up) * (.55 * e) + wp.vec3(0.0, 0.0, .10 * e * up * wp.exp(-s / 700.0))
@wp.kernel
def fld(u: F3, ax: wp.int32, lo: wp.vec3, h: wp.float32, d: wp.vec2, s0: wp.float32, U: wp.float32, um: wp.float32, td: wp.float32, t: wp.float32):
    i, j, k = wp.tid(); o = wp.vec3(.5); o[ax] = 0.0; p = lo + (wp.vec3(float(i), float(j), float(k)) + o) * h; u[i, j, k] = wind(p, d, s0, U, um, td, t, 3)[ax]
    if ax == 2 and k == 0: u[i, j, k] = 0.0
@wp.kernel
def blow(x: V3, v: V3, w: V3, ang: V3, z: V3, up: I1, st: F1, off: F1, ma: F1, heap: F1, kd: I1, src: F1, d: wp.vec2, s0: wp.float32, U: wp.float32, um: wp.float32, Ps: wp.float32, td: wp.float32, dt: wp.float32, t: wp.float32):
    i = wp.tid(); a = wind(x[i], d, s0, U, um, td, t, 3); s = z[i]; L_ = wp.max(s[0], wp.max(s[1], s[2])); src[i] = 0.0; since = t - (x[i][0] * d[0] + x[i][1] * d[1] - s0) / U
    if since < 0.0: return
    if off[i] < 0.0:
        k = up[i]; lost = False
        if k >= 0: lost = off[k] >= 0.0 and t - off[k] > .12 + .25 * wp.randf(wp.rand_init(9, i))
        P = Ps * wp.exp(-since / td); g = wp.randf(wp.rand_init(7, i))
        if (P > st[i] and since > g * .35) or lost: off[i] = t; v[i] = a * .04; src[i] = wp.max(s[0], s[1]) * s[2] * wp.min(ma[i], 1500.0) * .010
        else: return
    m = ma[i]; r = a - v[i]; f = .5 * 3.27 * 1.4 * wp.length(r) / m; v[i] = v[i] + r * (f * dt / (1.0 + f * dt)) - wp.vec3(0.0, 0.0, 9.81 * dt); n = wp.vec3(-a[1], a[0], 0.0) * (.36 * wp.length(a) / m / wp.max(s[2], 8.0) * 1.2 * dt); w[i] = L.capped(w[i] + n, w[i], wp.length(r) / L_); w[i] = w[i] / (1.0 + (.1 + .22 * L_ / m * wp.length(w[i])) * dt); y = x[i] + v[i] * dt; fl = heap[i]
    if y[2] < fl: src[i] = src[i] + ma[i] * s[0] * s[2] * 1.5e-5 * wp.length(v[i]) * dt; y = wp.vec3(y[0], y[1], fl); v[i] = wp.vec3(v[i][0], v[i][1], 0.0) * wp.exp(-1.6 * dt); w[i] = L.settle(w[i], ang[i], s, L_, dt)
    ang[i] = L.turned(ang[i], w[i] * dt); x[i] = y
@wp.kernel
def lift(den: F3, lo: wp.vec3, h: wp.float32, d: wp.vec2, s0: wp.float32, U: wp.float32, um: wp.float32, td: wp.float32, dt: wp.float32, t: wp.float32, soil: wp.array(dtype=wp.float32, ndim=2)):      # the wind behind the front picks up dirt and grit
    i, j = wp.tid(); p = lo + wp.vec3(float(i) + .5, float(j) + .5, .5) * h; a = wp.length(wind(p, d, s0, U, um, td, t, 3)); q = wp.max(0.0, a - 22.0); den[i, j, 0] = den[i, j, 0] + wp.min(2.6e-5 * q * q, .35) * dt / h * soil[i, j]
if __name__ == '__main__':
    n, kpa, out, N = sys.argv[1], float(sys.argv[2]), 'out/nb/' + sys.argv[3], int(sys.argv[4]); h = float(sys.argv[5]) if len(sys.argv) > 5 else 16.; NM.use(n); os.makedirs(out, exist_ok=True); K, T = build(n); (fx, fy), r0, r1 = FOC[n]; n0 = MN.get(n, n); dr = NM.way(n)[2]; U, um = front(kpa); td = float(os.environ.get('TD', 14.)); FT = 1 / 30 / float(os.environ.get('SLOW', 4))
    X, Z, B, Up, MA, KD, A0, ST = [K[q] for q in ('X', 'Z', 'B', 'U', 'MA', 'KD', 'A0', 'ST')]; m = len(X); lead = float(os.environ.get('LEAD', 1700.)); s0 = fx * dr[0] + fy * dr[1] - lead; W = float(os.environ.get('BOX', 1700.)); A = Air([fx - W, fy - W, 0], [fx + W, fy + W, float(os.environ.get('TOP', 420))], h); d = A.d; f = lambda a, t=wp.float32: wp.array(a, dtype=t, device=d); r = np.random.default_rng(9)
    big = r.random(m); HP = np.where(KD == 0, .16 * np.minimum(Z[:, 2], 20.), .5 * Z.min(1) + np.where(KD >= 4, .8, 7.) * big ** 2); x, v, w, ang, z, up, st, off, src, ma, hp, kd = f(X.astype('f4'), wp.vec3), f(X.astype('f4') * 0, wp.vec3), f(X.astype('f4') * 0, wp.vec3), f(A0.astype('f4'), wp.vec3), f(Z.astype('f4'), wp.vec3), f(Up.astype('i4'), wp.int32), f(ST.astype('f4')), f(np.full(m, -1., 'f4')), f(np.zeros(m, 'f4')), f(MA.astype('f4')), f(HP.astype('f4')), f(KD.astype('i4'), wp.int32)
    im = np.load(f'{TM.OUT}/{n0}.npy').astype('f4'); px = TM.A[n0][2]; HW = TM.A[n0][1]; gx, gy = fx - W + (np.arange(A.n[0]) + .5) * h, fy - W + (np.arange(A.n[1]) + .5) * h; ii = np.clip(((HW - gy) / px).astype(int), 0, im.shape[1] - 1); jj = np.clip(((gx + HW) / px).astype(int), 0, im.shape[2] - 1); sea = (im[2][ii][:, jj] > 1.12 * im[0][ii][:, jj]) & (im[0][ii][:, jj] < 900); soil = f(np.where(sea, .15, 1.).T.astype('f4').copy())
    np.savez(out + '/city.npz', X=X.astype('f4'), Z=Z.astype('f4'), B=B, U=Up, KD=KD, A0=A0.astype('f4'), T=T, dir=dr, s0=s0, front=U, wind=um, kpa=kpa, lo=np.array([fx - W, fy - W, 0.]), h=h, FT=FT); sub = max(1, math.ceil(FT * max(um * 1.6, 40) / h * 1.2), 2); dt = FT / sub; t = 0.; t0 = time.time(); D2 = wp.vec2(*map(float, dr)); none = f(np.zeros(m, 'f4')); pre = 0
    print(f'{n} {kpa} kPa: front {U:.0f} m/s, wind {um:.0f} m/s; buildings {len(T)}, parts {m}, air {np.prod(A.n) / 1e6:.1f} M cells, {sub} steps a frame', flush=True)
    for q in range(N):
        o = off.numpy(); np.savez_compressed(f'{out}/{q:04d}.npz', x=x.numpy(), ang=ang.numpy().astype('f2'), off=o, den=A.den.numpy().astype('f2'))
        if q % max(1, N // 10) == 0 or q == N - 1: print(f'{q:4d} t {t:4.1f}  let go {(o >= 0).mean():.3f}  frames {(o[KD == 2] >= 0).mean():.3f} walls {(o[KD == 1] >= 0).mean():.3f}  dust {A.den.numpy().sum() * h ** 3 / 1e6:.1f} kt  {time.time() - t0:.0f} s', flush=True)
        for k in range(sub):
            [wp.launch(fld, A.u[a].shape, [A.u[a], a, wp.vec3(*A.lo), h, D2, s0, U, um, td, t], device=d) for a in range(3)]; wp.launch(blow, m, [x, v, w, ang, z, up, st, off, ma, hp, kd, src, D2, s0, U, um, kpa * 1e3, td, dt, t], device=d)
            wp.launch(lift, A.n[:2], [A.den, wp.vec3(*A.lo), h, D2, s0, U, um, td, dt, t, soil], device=d); A.occ.zero_(); A.mom.zero_(); from dust import splat; wp.launch(splat, m, [x, v, none, src, wp.vec3(*A.lo), h, A.occ, A.mom, A.den], device=d); A.carry(A.den, wp.vec3(0., 0., 0.), dt / h, A.dt3, A.u, 1); wp.copy(A.den, A.dt3[2]); t += dt
    print('DONE', round(time.time() - t0), 's')
