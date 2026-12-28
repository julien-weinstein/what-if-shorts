"""Simulations of long-form #10: the wind keeps doubling. The gas flow (wind.py) and the parts (build.py) push each other, 25 exchanges a frame.
   python wsim.py SCENE KMH OUT [frames]      saves geo.npz and NNNN.npz (x, q, on) at 30/s, plus tracer dust carried by the wind"""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, build as B, wind as W_
@wp.kernel
def carry(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), seed: wp.int32, lo: wp.vec3, hi: wp.vec3, h: wp.float32, q: W_.A5, so: W_.B3, vs: wp.float32, dt: wp.float32, top: wp.float32):      # dust and leaves too light to matter: they go where the air goes
    n = wp.tid(); r = wp.rand_init(seed, n); g = (x[n] - lo) / h; i = int(wp.floor(g[0])); j = int(wp.floor(g[1])); k = int(wp.floor(g[2]))
    if i < 0 or j < 0 or k < 0 or i >= q.shape[0] or j >= q.shape[1] or k >= q.shape[2]:
        x[n] = wp.vec3(lo[0] + .1 + wp.randf(r) * 2.0 * h, lo[1] + wp.randf(r) * (hi[1] - lo[1]), .05 + top * wp.randf(r) ** 2.0); v[n] = wp.vec3(0.0, 0.0, 0.0); return
    if so[i, j, k] == 0: a = W_.prim(q[i, j, k]); v[n] = v[n] + (wp.vec3(a[1], a[2], a[3]) * vs - v[n]) * wp.min(1.0, dt * 40.0)
    else: v[n] = v[n] * .5
    x[n] = x[n] + v[n] * dt
    if x[n][2] < .03: x[n] = wp.vec3(x[n][0], x[n][1], .03)
def yard(K):      # the house of the film and what stands around it; wind along +x, front door towards -y
    B.house(K, 8.4, 7.0, 2.7); r = K.r
    for x, y, w, d, h, a, m in [(-3.2, -6.2, .58, .72, 1.05, 8, 'light'), (-2.4, -6.1, .58, .72, 1.05, -5, 'light'), (1.2, -7., .55, .55, .8, 20, 'light'), (2.4, -7.3, .55, .55, .8, 70, 'light'), (1.8, -6.2, .9, .9, .7, 0, 'light'), (-5.6, -4.6, .5, .4, .4, 30, 'light'), (-5.5, -5.6, .4, .4, .35, 60, 'light'), (4.8, -6.4, .6, .4, .45, 15, 'light'), (6.2, -5.2, 1.4, .6, .5, 80, 'light')]: K.box((x, y, h / 2 + .03), (w, d, h), m, a)
    for x in np.arange(-9, 9, 2.0):      # garden fence: posts in the ground, two rails, boards
        K.plank((x, -9.4, .03), (x, -9.4, 1.5), .09, .09, (0, 1, 0), 'stud', 1.6)
        for z in (.4, 1.25): K.plank((x, -9.32, z), (x + 2., -9.32, z), .08, .035, (0, 1, 0), 'stud', 1.1)
        for u in np.arange(x + .08, x + 2., .165): K.plank((u, -9.28, .1), (u, -9.28, 1.55 + .05 * math.sin(u * 9)), .14, .02, (0, 1, 0), 'board', .9)
    def bolts(A):      # as built: walls bolted to the floor and floor to the ground, framing tied together; the roof only nailed on
        z = A['jp'][:, 2]; h = (np.abs(A['jp'][:, 1]) < 3.9) & (np.abs(A['jp'][:, 0]) < 4.6); g = np.array([B.MAT[B.NAMES[a]][0] > 400 and B.NAMES[a] not in ('glass', 'white', 'plaster') for a in A['mat']]); g = g[A['ja']] & g[A['jb']]; A['js'][h & g & (z < .5), :2] *= 9.; A['js'][h & g & (z >= .5) & (z < 2.7), :2] *= 2.5; A['js'][np.abs(A['jp'][:, 1] + 9.35) < .3, :2] *= .3      # an old fence
    return dict(tune=bolts, lo=(-14, -14, 0), hi=(24, 11, 12), h=.25, fix=lambda X: (X[:, 2] < .2) & (np.abs(X[:, 1]) < 3.7) & (np.abs(X[:, 0]) < 4.4) | (np.abs(X[:, 1] + 9.4) < .05) & (X[:, 2] < .9))
def tower(K, at=(0, 0), W=30., D=30., nf=40, fh=3.6, nb=4, lev=1, glass=2):      # office tower: steel columns, concrete floors, a concrete core, glass skin
    x0, y0 = at; H = fh * lev; xs, ys = np.linspace(-W / 2, W / 2, nb + 1) + x0, np.linspace(-D / 2, D / 2, nb + 1) + y0; n = nf // lev; r = K.r; bw, bd = W / nb, D / nb; up = (0, 0, 1.); c0 = len(K.X)
    for x in xs:
        for y in ys: K.nm += 1; m = K.nm - 1; I = [K.part([(0, -.45), (H, -.45), (H, .45), (0, .45)], .5, (x, y, k * H), up, (1., 0, 0), 'steel', m) for k in range(n)]; K.J += [(I[k], I[k + 1], np.array([x, y, (k + 1) * H]), 9e6 * lev ** .5, 1.7e6 * lev, .16) for k in range(n - 1)]
    for k in range(1, n + 1):
        for i in range(nb):
            for j in range(nb): K.box((xs[i] + bw / 2, ys[j] + bd / 2, k * H), (bw * .97, bd * .97, .34 * lev), 'slab')
        cz = (k - .5) * H; q = bw * .8
        for ex, ey, o in (((1., 0, 0), up, (0, -q, 0)), ((1., 0, 0), up, (0, q, 0)), ((0, 1., 0), up, (-q, 0, 0)), ((0, 1., 0), up, (q, 0, 0))): K.part([(-q * .9, -H * .46), (q * .9, -H * .46), (q * .9, H * .46), (-q * .9, H * .46)], .4, np.array([x0, y0, cz]) + o, ex, ey, 'slab')
        for i in range(nb):      # the skin
            for u in range(glass):
                a = (i + (u + .5) / glass); w = bw / glass * .97
                for o, ex in (((x0 - W / 2 + a * bw, y0 - D / 2 - .75, cz), (1., 0, 0)), ((x0 - W / 2 + a * bw, y0 + D / 2 + .75, cz), (1., 0, 0)), ((x0 - W / 2 - .75, y0 - D / 2 + a * bd, cz), (0, 1., 0)), ((x0 + W / 2 + .75, y0 - D / 2 + a * bd, cz), (0, 1., 0))):
                    ex = np.array(ex); s = r.uniform(-.3, .3) * w; zz = r.uniform(-.25, .25) * H; I = [K.part(p, .05, o, ex, up, 'glass') for p in ([(-w / 2, -H * .48), (s, zz), (-w / 2, H * .48)], [(-w / 2, -H * .48), (w / 2, -H * .48), (s, zz)], [(w / 2, -H * .48), (w / 2, H * .48), (s, zz)], [(-w / 2, H * .48), (s, zz), (w / 2, H * .48)])]; K.J += [(I[e], I[(e + 1) % 4], None, 9e3 * lev, 5e3 * lev, .02) for e in range(4)]
def jt(a, b):      # joints of big buildings (N, N m, rad)
    s = {a, b}
    if s == {'glass'}: return (9e3, 5e3, .02)
    if 'glass' in s: return (2.6e4, 2e4, .02)
    if s == {'steel', 'slab'}: return (2.2e6, 8e5, .08)
    if s == {'slab'}: return (2.5e6, 1.0e6, .02)
    if s == {'steel'}: return (5e6, 1.2e6, .2)
    return (1e5, 1e4, .05)
def one(K): tower(K); return dict(lo=(-70, -80, 0), hi=(210, 80, 180), h=1.6, fix=lambda X: X[:, 2] < 2.2, r=.55, reach=.75, jf=jt, dt=3e-4, dust=60., snap=2)
def city(K):
    r = np.random.default_rng(3)
    for i in range(4):
        for j in range(3): tower(K, (i * 78., (j - 1) * 72. + (10 if i % 2 else -8)), 32., 32., int(r.choice([10, 14, 18, 24, 30, 36])) * 2 if (i, j) != (0, 1) else 44, 3.6, 3, 2, 1)
    return dict(lo=(-110, -150, 0), hi=(450, 150, 210), h=3., fix=lambda X: X[:, 2] < 3.8, r=.8, reach=1.1, jf=jt, dt=5e-4, dust=90., snap=2)
def eiffel(K):      # the tower's real frame (long/train/eiffel_sim.py): every bar its own part
    from eiffel_frame import build as EB; N, E = EB(); N = np.array(N); seen = set()
    for a, b, A, kind, sk, g in E:
        if sk == 0: d = math.sqrt(A) * 2.2; e = N[b] - N[a]; e = e / np.linalg.norm(e); n = np.cross(e, (0, 0, 1.)) if abs(e[2]) < .95 else np.array([1., 0, 0]); K.plank(N[a], N[b], max(.5, d), max(.12, A / max(.5, d)), n, 'steel', 1e3)
    def j(a, b): return (6e6, 1.1e6, .35)
    return dict(lo=(-120, -110, 0), hi=(420, 110, 340), h=2.8, fix=lambda X: X[:, 2] < 5., r=.5, reach=.45, jf=j, dt=3e-4, dust=80., snap=2)
def pyramid(K):      # loose blocks, 5.8 m high courses: 230 m wide, 139 m tall, about 6 million tonnes, held by weight and friction alone
    n = int(os.environ.get('PYN', 24)); hh = 139. / n; r = K.r
    for k in range(n):
        w = 230. * (1 - (k + .3) / n); m = max(1, int(round(w / (9. * 24 / n)))); s = w / m
        for i in range(m):
            for j in range(m):
                if 1 < i < m - 2 and 1 < j < m - 2 and k < n - 3 and (i + j) % 2 == 0 and False: continue
                K.box((-w / 2 + (i + .5) * s, -w / 2 + (j + .5) * s, (k + .5) * hh), (s * .985, s * .985, hh * .99), 'slab')
    K.J.append((0, 1, None, 1., 1., .001))
    return dict(lo=(-230, -210, 0), hi=(560, 210, 270), h=4., fix=lambda X: X[:, 2] < 1., r=1.45 * 24 / n, reach=-9., jf=jt, dt=1e-3 * 24 / n, dust=120., snap=2, mu=.65)
SC = dict(yard=yard, tower=one, city=city, eiffel=eiffel, pyramid=pyramid)
def main(name, kmh, out, N=120):
    os.makedirs(out, exist_ok=True); K = B.Kit(5); c = SC[name](K); A = K.arrays(fix=c['fix'], **{k: c[k] for k in ('r', 'reach', 'jf') if k in c}); c['tune'](A) if 'tune' in c else None; P = B.World(A, floor=c.get('floor', 0.), dt=c.get('dt', 1e-4), mu=c.get('mu', .5)); P.settle(.25); U = kmh / 3.6; air = W_.Air(c['lo'], c['hi'], c['h'], U); t0 = time.time(); np.savez(out + '/geo.npz', f0=0, b=-1, U=U, **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')})
    ex = 25; dr = 1 / 30 / ex; ds = dr * air.vs; ns = max(1, math.ceil(ds / air.dt())); vm = max(3., .12 * U); print(name, kmh, 'parts', P.n, 'joints', len(A['ja']), 'cells', air.n, 'Mach', round(air.Us / air.c, 2), 'air steps a frame', ns * ex, flush=True); air.still(air.Us * .15); P.own = 0.
    nt = 60000; r = np.random.default_rng(1); lo, hi = [np.array(c[k], float) for k in ('lo', 'hi')]; tx = wp.array((lo + r.random((nt, 3)) * (hi - lo) * [1, 1, .45]).astype('f4'), dtype=wp.vec3, device=P.d); tv = wp.zeros(nt, dtype=wp.vec3, device=P.d)
    for f in range(N):
        x, q, on = P.state(); np.savez(f'{out}/{f:04d}.npz', x=x, q=q, on=np.packbits(on.astype(bool)), d=tx.numpy().astype('f4'), dv=tv.numpy().astype('f2'))
        if c.get('snap') and U > 300: q_, r_ = air.fields_small(c['snap']); np.savez_compressed(f'{out}/a{f:04d}.npz', T=q_, r=r_)
        if f % 10 == 0: v = np.linalg.norm(P.v.numpy(), axis=1); e = P.ext.numpy(); print(f, f'{time.time() - t0:.0f}s broken {(on == 0).mean():.3f} moving {(v > 1).mean():.3f} fastest {v.max():.0f} m/s push {e.sum(0).round(0)}', flush=True)
        for j in range(ex):
            g = min(1., (f + j / ex) / 15.); u = air.Us * (.15 + .85 * g * g * (3 - 2 * g)); wp.launch(B.place, len(P.s), [P.s, P.so, P.x, P.q, P.y], device=P.d); air.solid(P, vm)
            for _ in range(ns): air.step(ds / ns, u)
            air.blow(P, vm); P.run(dr); wp.launch(carry, nt, [tx, tv, f * ex + j, wp.vec3(*map(float, lo)), wp.vec3(*map(float, hi)), air.h, air.q, air.so, air.vs, dr, c.get('dust', 5.)], device=P.d)
if __name__ == '__main__': main(sys.argv[1], float(sys.argv[2]), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 120)
