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
    return dict(lo=(-14, -14, 0), hi=(24, 11, 12), h=.25, fix=lambda X: (X[:, 2] < .2) & (np.abs(X[:, 1]) < 3.7) & (np.abs(X[:, 0]) < 4.4) | (np.abs(X[:, 1] + 9.4) < .05) & (X[:, 2] < .9))
SC = dict(yard=yard)
def main(name, kmh, out, N=120):
    os.makedirs(out, exist_ok=True); K = B.Kit(5); c = SC[name](K); A = K.arrays(fix=c['fix']); P = B.World(A, floor=c.get('floor', 0.)); P.settle(.25); U = kmh / 3.6; air = W_.Air(c['lo'], c['hi'], c['h'], U); t0 = time.time(); np.savez(out + '/geo.npz', f0=0, b=-1, U=U, **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')})
    ex = 25; dr = 1 / 30 / ex; ds = dr * air.vs; ns = max(1, math.ceil(ds / air.dt())); vm = max(3., .12 * U); print(name, kmh, 'parts', P.n, 'joints', len(A['ja']), 'cells', air.n, 'Mach', round(air.Us / air.c, 2), 'air steps a frame', ns * ex, flush=True); air.still(air.Us * .15); P.own = 0.
    nt = 60000; r = np.random.default_rng(1); lo, hi = [np.array(c[k], float) for k in ('lo', 'hi')]; tx = wp.array((lo + r.random((nt, 3)) * (hi - lo) * [1, 1, .45]).astype('f4'), dtype=wp.vec3, device=P.d); tv = wp.zeros(nt, dtype=wp.vec3, device=P.d)
    for f in range(N):
        x, q, on = P.state(); np.savez(f'{out}/{f:04d}.npz', x=x, q=q, on=np.packbits(on.astype(bool)), d=tx.numpy().astype('f4'), dv=tv.numpy().astype('f2'))
        if f % 10 == 0: v = np.linalg.norm(P.v.numpy(), axis=1); e = P.ext.numpy(); print(f, f'{time.time() - t0:.0f}s broken {(on == 0).mean():.3f} moving {(v > 1).mean():.3f} fastest {v.max():.0f} m/s push {e.sum(0).round(0)}', flush=True)
        for j in range(ex):
            g = min(1., (f + j / ex) / 15.); u = air.Us * (.15 + .85 * g * g * (3 - 2 * g)); wp.launch(B.place, len(P.s), [P.s, P.so, P.x, P.q, P.y], device=P.d); air.solid(P, vm)
            for _ in range(ns): air.step(ds / ns, u)
            air.blow(P, vm); P.run(dr); wp.launch(carry, nt, [tx, tv, f * ex + j, wp.vec3(*map(float, lo)), wp.vec3(*map(float, hi)), air.h, air.q, air.so, air.vs, dr, 5.], device=P.d)
if __name__ == '__main__': main(sys.argv[1], float(sys.argv[2]), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 120)
