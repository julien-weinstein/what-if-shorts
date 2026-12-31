"""Landmarks of long-form #16 under a blast wave that never fades: Mach 2, 355 kPa over normal, wind 429 m/s behind it, air 2.7 times as dense and over 200 C (Rankine-Hugoniot).
   python gpu/nbsim.py SCENE OUT FRAMES [SLOW]     SLOW = how many times slower than real it plays (30 pictures a second)   -> out/nb/OUT/geo.npz, NNNN.npz (x, q)
The wave runs along +x. Lattices (eiffel, bridge) feel the drag of the wind on every bar; solid things (pyramid, burj) sit in a computed gas flow (nbwind.py) that hits them, piles up and goes round them.
Everything stands in balance until the front reaches it; from then on its weight, the wind and its joints decide."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, build as B, nbwind as W_
C0 = 340.2; M = 2.; US = M * C0; UM = C0 * 2 / 2.4 * (M - 1 / M); RHO = 1.225 * 2.4 * M * M / (.4 * M * M + 2); P2 = 101325. * (1 + 2.8 / 2.4 * (M * M - 1)); C2 = math.sqrt(1.4 * P2 / RHO)
V3 = wp.array(dtype=wp.vec3); I1 = wp.array(dtype=wp.int32); F1 = wp.array(dtype=wp.float32)
@wp.func
def gust(p: wp.vec3, t: wp.float32, um: wp.float32):      # turbulence stirred up by everything already wrecked upwind, carried along with the wind
    q = wp.rand_init(3); g = wp.vec3(p[0] - um * .8 * t, p[1], p[2]); return wp.vec3(wp.noise(q, g / 31.0) + .5 * wp.noise(q, g / 11.0), wp.noise(q, (g + wp.vec3(311.0, 0.0, 0.0)) / 31.0) + .5 * wp.noise(q, (g + wp.vec3(97.0, 5.0, 0.0)) / 11.0), wp.noise(q, (g + wp.vec3(0.0, 711.0, 0.0)) / 31.0) + .5 * wp.noise(q, (g + wp.vec3(0.0, 55.0, 9.0)) / 11.0))
@wp.kernel
def drag(y: V3, pt: I1, ar: F1, x: V3, v: V3, m: F1, ns: F1, t: wp.float32, s0: wp.float32, us: wp.float32, um: wp.float32, rho: wp.float32, kd: wp.float32, ext: V3, etq: V3):
    n = wp.tid(); p = pt[n]; s = us * t - (y[n][0] - s0)
    if s < 0.0: return
    a = (wp.vec3(1.0, 0.0, 0.0) + gust(y[n], t, um) * .5) * (um * wp.min(1.0, .6 + .4 * wp.pow(wp.max(y[n][2], 1.0) / 60.0, .25))); r = a - v[p]; l = wp.length(r); f = r * l * (.5 * rho * ar[n] * kd); lm = m[p] / ns[p] * l * 90.0; e = wp.length(f)
    if e > lm: f = f * (lm / e)
    wp.atomic_add(ext, p, f); wp.atomic_add(etq, p, wp.cross(y[n] - x[p], f))
@wp.kernel
def hold(x: V3, v: V3, w: V3, m: F1, hit: F1, t: wp.float32, s0: wp.float32, us: wp.float32, g: wp.float32, ext: V3):      # not reached yet: at rest, in balance
    i = wp.tid()
    if us * t < x[i][0] - s0 and hit[i] == 0.0: ext[i] = ext[i] + wp.vec3(0.0, 0.0, m[i] * g) - v[i] * (m[i] * 30.0); return
    hit[i] = 1.0
def jt(a, b):
    s = {a, b}
    if s == {'glass'}: return (9e3, 5e3, .02)
    if 'glass' in s: return (2.6e4, 2e4, .02)
    if s == {'steel', 'slab'}: return (6e6, 5e6, .08)
    if s == {'slab'}: return (9e6, 9e6, .02)
    if s == {'steel'}: return (2e7, 2e7, .2)
    return (1e5, 1e4, .05)
def eiffel(K):      # real frame, 330 m; every bar its own part
    from eiffel_frame import build as EB, prof; N, E = EB(True); N = np.array(N); r = K.r
    for a, b, A, kind, sk, g in E:
        if sk == 0: d = max(.62, math.sqrt(A) * 2.6) if kind != 1 else max(.42, math.sqrt(A) * 2.4); e = N[b] - N[a]; e = e / np.linalg.norm(e); n = np.cross(e, (0, 0, 1.)) if abs(e[2]) < .95 else np.array([1., 0, 0]); K.plank(N[a], N[b], d, max(.10, .8 * A / d), n, 'steel', 1e3)
    for z, t in ((57.6, 4.6), (115.7, 3.6), (276.1, 3.2)):      # the three platforms: decks and the galleries round them
        o = float(prof(z)[0]) + (2.5 if z < 200 else 4.); w = float(prof(z)[1]); m = max(2, int(o / 6)); q = 2 * o / m
        for i in range(m):
            for j in range(m):
                u, v = -o + (i + .5) * q, -o + (j + .5) * q
                if z > 200 or max(abs(u), abs(v)) > o - 2 * w * .9: K.box((u, v, z + .4), (q * .97, q * .97, .12), 'steel')
            for sd in (-1, 1):
                for ax in (0, 1): u = -o + (i + .5) * q; c = (u, sd * o, z + t / 2 - .6) if ax == 0 else (sd * o, u, z + t / 2 - .6); K.part([(-q * .48, -t / 2), (q * .48, -t / 2), (q * .48, t / 2), (-q * .48, t / 2)], .10, c, (1., 0, 0) if ax == 0 else (0, 1., 0), (0, 0, 1.), 'steel')
    return dict(fix=lambda X: X[:, 2] < 5., r=.5, reach=.45, jf=lambda a, b: (3.6e6, 7e5, .22), dt=3e-4, s0=-150., kd=2.2, edge=130.)
def bridge(K):      # Golden Gate: towers 227 m, main span 1,280 m, side spans 343 m, roadway 67 m up, 27.4 m wide, main cables .92 m. x = with the wind (broadside), y = along the road
    up = np.array([0, 0, 1.]); L, S, zd, zt = 1280., 343., 67., 225.; r = K.r; seg = 16.
    for ty in (-L / 2, L / 2):      # towers: two legs of steel cells, getting thinner, with portal struts
        for sx in (-1, 1):
            zs = [4, 34, 64, 92, 122, 152, 182, 206, 227]
            for k in range(8):
                a = 1 - .055 * k; wx, wy, h = 9.5 * a, 16. * a, zs[k + 1] - zs[k]; c = np.array([sx * 13.7, ty, (zs[k] + zs[k + 1]) / 2])
                for ex, n, w in (((0, 1., 0), 1, wy), ((0, 1., 0), -1, wy)):
                    for q in (-1, 1): K.part([(-w / 4, -h / 2), (w / 4, -h / 2), (w / 4, h / 2), (-w / 4, h / 2)], 1., c + [n * wx / 2, q * w / 4, 0], ex, up, 'steel')
                for n in (-1, 1): K.part([(-wx / 2, -h / 2), (wx / 2, -h / 2), (wx / 2, h / 2), (-wx / 2, h / 2)], 1., c + [0, n * wy / 2, 0], (1., 0, 0), up, 'steel')
        for z, h in ((100, 13), (138, 11), (176, 10), (214, 11)):
            for n in (-1, 1): K.part([(-9.3, -h / 2), (9.3, -h / 2), (9.3, h / 2), (-9.3, h / 2)], 1., np.array([0, ty + n * 5., z]), (1., 0, 0), up, 'steel')
        for k in range(6):      # cross bracing below the road
            z0, z1 = 6 + 9.5 * k, 15.5 + 9.5 * k; a = (-9, 9) if k % 2 else (9, -9); K.plank((a[0], ty, z0), (a[1], ty, z1), 2.4, 1.2, (0, 1, 0), 'steel', 30.)
    ys = np.arange(-L / 2 - S, L / 2 + S + 1, seg)
    def cab(y): return zd + 7 + (zt - zd - 7) * (2 * y / L) ** 2 if abs(y) <= L / 2 else zt - (zt - zd - 2) * ((abs(y) - L / 2) / S) ** 1. - 18 * math.sin(math.pi * (abs(y) - L / 2) / S)
    camber = lambda y: zd + 4 * (1 - min(1, abs(2 * y / L)) ** 2) - 3
    n = int(L / seg) + 2 * int(S / seg); Y = np.linspace(-L / 2 - S, L / 2 + S, n + 1)
    for a, b in zip(Y[:-1], Y[1:]):
        za, zb = camber(a), camber(b); m = (a + b) / 2; zm = (za + zb) / 2; sl = np.array([0, b - a, zb - za]); ln = np.linalg.norm(sl); ey = sl / ln
        for x in (-10.3, -3.43, 3.43, 10.3): K.part([(-3.4, -ln / 2), (3.4, -ln / 2), (3.4, ln / 2), (-3.4, ln / 2)], .55, np.array([x, m, zm]), (1., 0, 0), ey, 'steel')
        for sx in (-1, 1):      # stiffening truss 7.6 m deep: chords, posts, diagonals
            x = sx * 13.7; K.plank((x, a, za - 7.6), (x, b, zb - 7.6), .9, .8, (1, 0, 0), 'steel', 30.); K.plank((x, a, za), (x, b, zb), .9, .8, (1, 0, 0), 'steel', 30.); K.plank((x, a, za - .4), (x, a, za - 7.2), .5, .4, (1, 0, 0), 'steel', 30.); K.plank((x, a, za - 7.2), (x, m, zm - .4), .55, .4, (1, 0, 0), 'steel', 30.); K.plank((x, m, zm - .4), (x, b, zb - 7.2), .55, .4, (1, 0, 0), 'steel', 30.); K.plank((x, a, cab(a)), (x, b, cab(b)), .92, .92, (1, 0, 0), 'steel', 30.)
            if cab(a) - za > 4 and abs(abs(a) - L / 2) > 9: K.plank((x, a, cab(a) - .3), (x, a, za + .3), .26, .26, (1, 0, 0), 'steel', 45.)
        K.plank((-13.3, a, za - 7.6), (13.3, a, za - 7.6), .7, .6, up, 'steel', 60.)
    return dict(fix=lambda X: (X[:, 2] < 24) & (np.abs(X[:, 0]) < 30) & (np.abs(np.abs(X[:, 1]) - L / 2) < 12) | (np.abs(X[:, 1]) > L / 2 + S - 6), r=.5, reach=.6, jf=lambda a, b: (1.5e7, 8e6, .3), dt=4e-4, s0=-120., kd=2.0, edge=140.)
def pyramid(K):      # loose blocks held by weight and friction alone: 215 m wide, 136 m tall (Khafre)
    n = int(os.environ.get('PYN', 26)); H = 136.; hh = H / n; r = K.r
    for k in range(n):
        w = 215. * (1 - (k + .3) / n); m = max(1, int(round(w / (hh * 1.5)))); s = w / m
        for i in range(m):
            for j in range(m): K.box((-w / 2 + (i + .5) * s, -w / 2 + (j + .5) * s, (k + .5) * hh), (s * .985, s * .985, hh * .99), 'slab')
    K.J.append((0, 1, None, 1., 1., .001)); return dict(lo=(-190, -190, 0), hi=(430, 190, 260), h=4.4, fix=lambda X: X[:, 2] < 1., r=.25 * hh, reach=-9., jf=jt, dt=7e-4 * 26 / n, s0=-170., mu=.65, flow=1, edge=60.)
def burj(K):      # 828 m: concrete core and three wings that step back as they rise, steel needle on top, glass skin
    lev = 12.; up = (0, 0, 1.); r = K.r; H = 600.; n = int(H / lev); rad = lambda w, z: max(0., (1 - ((z + 24 * w) / 640.) ** 1.35)) * 38
    for k in range(n):
        z = (k + .5) * lev; q = 11. * (1 - .35 * k / n)
        for a in range(6): A = a * math.pi / 3; e = np.array([math.cos(A), math.sin(A), 0]); t = np.array([-e[1], e[0], 0]); d = q * math.sqrt(3) / 2; K.part([(-q / 2, -lev / 2), (q / 2, -lev / 2), (q / 2, lev / 2), (-q / 2, lev / 2)], 1.2, e * d + [0, 0, z], t, up, 'slab')
        K.part([(q * math.cos(a * math.pi / 3 + math.pi / 6), q * math.sin(a * math.pi / 3 + math.pi / 6)) for a in range(6)], .8, (0, 0, (k + 1) * lev), (1., 0, 0), (0, 1., 0), 'slab')
        for w in range(3):
            R = q + round(rad(w, z) / 7.6) * 7.6; A = w * 2 * math.pi / 3 + .25; e = np.array([math.cos(A), math.sin(A), 0]); t = np.array([-e[1], e[0], 0]); wd = 9.; m = int(round((R - q) / 7.6))
            for j in range(m):
                a, b = q + j * 7.6, q + (j + 1) * 7.6; c = (a + b) / 2; K.part([(a, -wd), (b, -wd), (b, wd), (a, wd)], .7, (0, 0, (k + 1) * lev), e, t, 'slab'); K.part([(a, -lev / 2), (b, -lev / 2), (b, lev / 2), (a, lev / 2)], .9, (0, 0, z), e, up, 'slab')
                for sd in (-1, 1): K.part([(a, -lev * .47), (b, -lev * .47), (b, lev * .47), (a, lev * .47)], .12, t * sd * (wd + .6) + [0, 0, z], e, up, 'glass')
            if m: K.part([(-wd, -lev * .47), (wd, -lev * .47), (wd, lev * .47), (-wd, lev * .47)], .12, e * (R + .6) + [0, 0, z], t, up, 'glass')
    zs = np.arange(H, 829, 15.2)
    for a, b in zip(zs[:-1], zs[1:]):
        w = 5.2 * (1 - (a - H) / 240.) + .5
        for i in range(4): A = i * math.pi / 2; e = np.array([math.cos(A), math.sin(A), 0]); K.part([(-w, 0), (w, 0), (w, b - a), (-w, b - a)], .5, e * w + [0, 0, a], (-e[1], e[0], 0), up, 'steel')
    return dict(lo=(-160, -140, 0), hi=(520, 140, 900), h=8., fix=lambda X: X[:, 2] < 9., r=1., reach=1.3, jf=jt, dt=6e-4, s0=-140., flow=1, edge=110., jk=30.)
SC = dict(eiffel=eiffel, bridge=bridge, pyramid=pyramid, burj=burj)
def main(name, out, N, slow):
    os.makedirs(out, exist_ok=True); K = B.Kit(5); c = SC[name](K); A = K.arrays(fix=c['fix'], **{k: c[k] for k in ('r', 'reach', 'jf') if k in c}); A['js'][:, :2] *= c.get('jk', 1.); A['flex'] = (.05, .02); P = B.World(A, floor=0., dt=c['dt'], mu=c.get('mu', .5)); P.tame(c['edge']); P.vm = UM * 1.05; P.own = 0.; FT = 1 / 30 / slow; s0 = c['s0']; t0 = time.time(); hit = wp.zeros(P.n, dtype=wp.float32, device=P.d)
    np.savez(out + '/geo.npz', FT=FT, s0=s0, US=US, UM=UM, **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'M')}); air = None; ex = max(4, int(math.ceil(FT / .0013))); dr = FT / ex; print(name, 'parts', P.n, 'balls', len(A['s']), 'joints', len(A['ja']), f"mass {A['M'].sum() / 1e6:.0f} kt", 'parts of a frame', ex, flush=True)
    if c.get('flow'): air = W_.Air(c['lo'], c['hi'], c['h'], UM); air.inf = W_.U5(RHO, UM, 0., 0., P2); air.c = C2; air.still(0.); s0 = c['lo'][0]; ns = max(1, math.ceil(dr / air.dt())); print('air', air.n, 'steps a frame', ns * ex, flush=True)
    for f in range(N):
        x, q, on = P.state(); np.savez(f'{out}/{f:04d}.npz', x=x.astype('f4'), q=q.astype('f4'), on=np.packbits(on.astype(bool)))
        if air is not None and f % 2 == 0: r_ = air.q.numpy()[..., 0]; np.savez_compressed(f'{out}/a{f:04d}.npz', r=r_[::2, ::2, ::2].astype('f2'))
        if f % max(1, N // 12) == 0 or f == N - 1: v = np.linalg.norm(P.v.numpy(), axis=1); w = np.linalg.norm(P.w.numpy(), axis=1) / 6.28; print(f'{f} t {f * FT:.2f} {time.time() - t0:.0f}s broken {(on == 0).mean():.3f} moving {(v > 2).mean():.3f} median {np.median(v):.0f} fastest {v.max():.0f} m/s, turns/s 99% {np.percentile(w, 99):.1f} x {x[:, 0].mean():.0f} z {x[:, 2].mean():.0f}', flush=True)
        for j in range(ex):
            t = f * FT + j * dr; wp.launch(B.place, len(P.s), [P.s, P.so, P.x, P.q, P.y], device=P.d)
            if air is None: P.ext.zero_(); P.etq.zero_(); wp.launch(drag, len(P.s), [P.y, P.so, P.sa, P.x, P.v, P.m, P.ns, t, s0, US, UM, RHO, c['kd'], P.ext, P.etq], device=P.d)
            else:
                vm = .12 * UM; air.solid(P, vm)
                for _ in range(ns): air.step(dr / ns)
                air.blow(P, vm)
            wp.launch(hold, P.n, [P.x, P.v, P.w, P.m, hit, t, s0, US, 9.81, P.ext], device=P.d); P.run(dr)
    print('DONE', round(time.time() - t0))
if __name__ == '__main__': main(sys.argv[1], 'out/nb/' + sys.argv[2], int(sys.argv[3]), float(sys.argv[4]) if len(sys.argv) > 4 else 5.)
