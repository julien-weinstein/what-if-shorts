"""The car crosses a city so fast that only its shock wave is seen.   python gpu/strip.py TOWN KMH OUT CELL RADIUS TOP FRAMES     30 frames a second, real time; the car runs along y at x = 0
Energy per metre E = 1/2 rho CdA v^2. Line blast: front R = (E/rho)^1/4 t^1/2 until it slows to sound at Rs = sqrt(E/rho)/680; pressure there about 1 bar, falling as R^-1.24 (35 kPa, houses flattened, at 100 m for 100,000 km/h: calc.py); push J = 1/4 sqrt(E rho), falling as R^-3/4."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, towns; from dust import Air; import landing as L; from landing import V3, F1, I1, F3
@wp.kernel
def front(x: V3, v: V3, w: V3, z: V3, st: F1, off: F1, ma: F1, src: F1, hit: I1, t: wp.float32, y0: wp.float32, vc: wp.float32, E: wp.float32, ox: wp.float32):
    i = wp.tid()
    if hit[i] == 1: return
    d = wp.vec3(x[i][0] + ox, 0.0, x[i][2] - 1.0); R = wp.max(2.0, wp.length(d)); k = wp.sqrt(E / 1.2); Rs = k / 680.0; ta = wp.where(R < Rs, R * R / k, Rs * Rs / k + (R - Rs) / 340.0)
    if t - (x[i][1] - y0) / vc < ta: return
    hit[i] = 1; p = 1.0e5 * wp.pow(Rs / R, 1.24); s = z[i]
    if p < st[i]: return
    J = .25 * wp.sqrt(E * 1.2) * wp.min(1.0, wp.pow(Rs / R, .75)); g = wp.rand_init(3, i); dv = wp.min(J / ma[i], 600.0) * (.6 + .8 * wp.randf(g)); e = wp.normalize(d / R + wp.vec3(0.0, .12 * (wp.randf(g) - .5), .10 + .25 * wp.randf(g))); v[i] = v[i] + e * dv; w[i] = w[i] + wp.vec3(-e[1], e[0], .3 * (wp.randf(g) - .5)) * wp.min(4.0, .12 * dv / wp.max(s[2], 3.0))
    if off[i] < 0.0: off[i] = t
    src[i] = src[i] + wp.max(s[0], s[1]) * s[2] * ma[i] * .006
@wp.kernel
def gale(u: F3, ax: wp.int32, lo: wp.vec3, h: wp.float32, t0: wp.float32, t1: wp.float32, y0: wp.float32, vc: wp.float32, E: wp.float32, ox: wp.float32):      # the air behind the front moves outwards, over the ground too
    i, j, k = wp.tid(); p = lo + wp.vec3(float(i), float(j), float(k)) * h + wp.vec3(.5, .5, .5) * h; p[ax] = p[ax] - .5 * h; d = wp.vec3(p[0] + ox, 0.0, p[2]); R = wp.max(h, wp.length(d)); q = wp.sqrt(E / 1.2); Rs = q / 680.0; ta = wp.where(R < Rs, R * R / q, Rs * Rs / q + (R - Rs) / 340.0) + (p[1] - y0) / vc
    if ta < t0 or ta >= t1: return
    a = wp.where(ox > 0.0, wp.min(420.0, .4 * q / R), 150.0 * wp.min(1.6, wp.pow(Rs / R, 1.1))); u[i, j, k] = u[i, j, k] + d[ax] / R * a
if __name__ == '__main__':
    town, kmh, out, h, R, top, n = sys.argv[1], float(sys.argv[2]), sys.argv[3], *map(float, sys.argv[4:7]), int(sys.argv[7]); os.makedirs(out, exist_ok=True); K = towns.TOWN[town](); X, Z, B, U, MA, KD, A0, ST = [K[q] for q in ('X', 'Z', 'B', 'U', 'MA', 'KD', 'A0', 'ST')]; vc = kmh / 3.6; BL = float(os.environ.get('BALL', 0)); SCH = [tuple(float(u) for u in q.split(':')) for q in os.environ.get('SCHED', '').split(',') if q]; SLOW = np.concatenate([np.full(int(a), b) for a, b in SCH] + [np.ones(2000)])      # SCHED=70:70,40:10 : the first 70 frames 70 times slower than real, 40 more 10 times slower, then real time
    E = .5 * 1.2 * (math.pi * BL * BL if BL else 2.2) * vc * vc; W = R * 1.35; A = Air([-W, -W, 0], [W, W, top], h); d = A.d; f = lambda a, t=wp.float32: wp.array(np.asarray(a), dtype=t, device=d); m = len(X); rr = np.random.default_rng(9).random(m); big = min(9., 6 * float(np.cbrt(np.median(Z.prod(1))))); HP = np.where(KD == 0, .22 * np.minimum(Z[:, 2], Z[:, 0]), .05 * big + big * rr ** 2)
    x, v, w, ang, z, up, s, off, src, ma, hp = f(X.astype('f4'), wp.vec3), f(X.astype('f4') * 0, wp.vec3), f(X.astype('f4') * 0, wp.vec3), f(A0.astype('f4'), wp.vec3), f(Z.astype('f4'), wp.vec3), f(U.astype('i4'), wp.int32), f(ST.astype('f4')), f(np.full(m, -1., 'f4')), f(np.zeros(m, 'f4')), f(MA.astype('f4')), f(HP.astype('f4')); hit = f(np.zeros(m, 'i4'), wp.int32); far = f(np.full((1, 3), 1e7, 'f4'), wp.vec3); G = wp.HashGrid(16, 16, 16, device=d); G.build(far, 10.); lump = f(np.zeros(m, 'f4')); om, fo = [wp.zeros(A.n, dtype=wp.vec3, device=d) for _ in range(2)]; FT = 1 / 30; ox = float(os.environ.get('OFF', 0)); q_ = math.sqrt(E / 1.2); ta = lambda r: r * r / q_ if r < q_ / 680 else (q_ / 680) ** 2 / q_ + (r - q_ / 680) / 340; t = ta(max(0., ox - R)) - .8 if ox else 0.;      # OFF = how many metres the track lies to the west; the clock starts .8 s before the front arrives
    t0 = time.time(); N3 = wp.vec3i(*A.n); lo = wp.vec3(*A.lo)
    np.savez(out + '/city.npz', X=X, Z=Z, B=B, U=U, KD=KD, A0=A0, meta=np.array([FT, 0, W, h])); np.savez(out + '/run.npz', kmh=kmh, y0=-R, E=E, off=ox, ball=BL, slow=SLOW[:n]); print(f'{town} {m} pieces, {E / 4.184e9:.3g} t TNT a metre, front falls to sound at {math.sqrt(E / 1.2) / 680:.0f} m, crosses in {2 * R / vc:.3f} s; air cells {A.n}', flush=True)
    for q in range(n):
        dt = FT / float(SLOW[q]); wp.launch(L.lumps, m, [x, v, w, ang, z, up, s, off, *A.u, lo, h, G.id, far, far, 1., dt, t, src, ma, hp], device=d); wp.launch(front, m, [x, v, w, z, s, off, ma, src, hit, t + dt, -R, vc, E, ox], device=d); [wp.launch(gale, A.u[a].shape, [A.u[a], a, lo, h, t, t + dt, -R, vc, E, ox], device=d) for a in range(3)]
        A.step(dt, x, v, lump, src, its=20); wp.launch(L.curl, A.n, [*A.u, om, N3], device=d); wp.launch(L.swirl, A.n, [om, A.den, dt, h, .35, q, fo, N3], device=d); [wp.launch(L.addf, A.u[a].shape, [fo, a, A.u[a], N3], device=d) for a in range(3)]; wp.launch(L.scour, A.n[:2], [A.u[0], A.u[1], A.den, h, dt], device=d); t += dt
        np.savez_compressed(f'{out}/{q:04d}.npz', x=x.numpy(), ang=ang.numpy(), off=off.numpy(), den=A.den.numpy().astype('f2'))
        if q % 10 == 0 or q == n - 1: o = off.numpy() >= 0; vv = np.linalg.norm(v.numpy(), axis=1); print(f'{q} {time.time() - t0:.0f}s down {o.mean():.2f}, out to {np.percentile(np.abs(X[o, 0]), 95) if o.any() else 0:.0f} m, pieces up to {np.percentile(vv, 99.5):.0f} m/s, dust {A.mass() / 1e6:.2f} kt', flush=True)
