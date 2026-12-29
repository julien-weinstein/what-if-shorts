"""The indestructible car drives through things made of real parts (build.py). Its speed never drops; the world around it breaks.
   python gpu/fast.py SCENE KMH OUT FRAMES [SLOW]      saves geo.npz and NNNN.npz (x, q, on, car) 30 a second, SLOW times slower than real time"""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, build as B, warp as wp
def shell(step=.13):      # balls on the outside of the car: x forward, z up
    import importlib.util as U; src = open(os.path.dirname(os.path.abspath(__file__)) + '/herocar.py').read(); g = dict(np=np, math=math)
    for l in src.split('\n'):
        if l.startswith(('def ip', 'def smooth', 'BELT', 'BOT', 'WID', 'ROOF')): exec(l, g)
    sm = g['smooth']; P = []
    for x in np.arange(-2.15, 2.16, step):
        b, t, w = sm(x, g['BOT']), sm(x, g['BELT']), sm(x, g['WID']); r = sm(x, g['ROOF']) if -2.0 < x < 1.1 else t
        for z in np.arange(b + .04, t, step): P += [(x, s * w, z) for s in (-1, 1)]
        for z in np.arange(t, r, step): P += [(x, s * (w * .915 - .235 * (z - t) / .5), z) for s in (-1, 1)]
        e = w * .915 - .235 * max(0, r - t) / .5; P += [(x, y, r) for y in np.arange(-e, e + .01, step)] + [(x, y, b + .03) for y in np.arange(-w * .8, w * .8, step * 1.5)]
        if abs(x) > 2.05: P += [(x, y, z) for y in np.arange(-w, w, step) for z in np.arange(b, t, step)]
    return np.array(P)
def house(K): B.house(K, 8.4, 7.0, 2.7); return dict(fix=lambda X: X[:, 2] < .2, x0=-9., yaw=90.)
SC = dict(house=house)
def main(sc, kmh, out, n, slow=1.):
    t0 = time.time(); K = B.Kit(3); o = SC[sc](K); nb = len(K.X)
    if o.get('yaw'): a = math.radians(o['yaw']); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); K.X = [R @ q for q in K.X]; K.Q = [R @ q for q in K.Q]; K.J = [(j[0], j[1], None if j[2] is None else R @ j[2], *j[3:]) for j in K.J]
    c = K.box((-200., 0, 50.), (4.4, 1.7, 1.2), 'steel'); A = K.arrays(); ok = (A['ja'] != c) & (A['jb'] != c); [A.__setitem__(k, A[k][ok]) for k in ('ja', 'jb', 'jp', 'js')]; A['fix'] = o['fix'](A['X']); A['fix'][c] = False
    k = A['so'] != c; S = shell(); [A.__setitem__(u, A[u][k]) for u in ('s', 'so', 'w')]; A['s'] = np.r_[A['s'], S]; A['so'] = np.r_[A['so'], np.full(len(S), c)]; A['w'] = np.r_[A['w'], S + A['X'][c]]; A['rad'] = np.r_[np.full(k.sum(), A['r']), np.full(len(S), .085)]; A['M'][c] = 1.5e5; A['I'][c] = 1e9; o.get('tune') and o['tune'](A)
    v = kmh / 3.6; dt = min(1e-4, .012 / v); W = B.World(A, dt=dt); print(sc, 'parts', W.n, 'joints', len(A['ja']), 'balls', len(A['s']), 'mass t', round(A['M'][:c].sum() / 1000, 1), f'dt {dt:.1e} {time.time() - t0:.0f}s', flush=True); W.tame(min(5., .15 * v)); W.vm = max(12., 1.15 * v); W.settle(.15); X = W.x.numpy(); X[c] = (o['x0'], 0, .0); W.x.assign(X); q0 = W.q.numpy(); q0[c] = (0, 0, 0, 1); W.q.assign(q0); V = W.v.numpy(); V[c] = (v, 0, 0); W.v.assign(V); zero = np.zeros((W.n, 3), 'f4'); W.every = 1
    g = wp.zeros(1, dtype=wp.int32, device=W.d); os.makedirs(out, exist_ok=True); np.savez(out + '/geo.npz', car=c, slow=slow, kmh=kmh, **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')})
    def hold(S, t): wp.launch(keep, 1, [S.x, S.q, S.v, S.w, c, wp.vec3(float(o['x0'] + v * t), 0., 0.), wp.vec3(float(v), 0., 0.)], device=S.d)
    L = np.array([np.ptp(A['poly'][i:j], axis=0).max() for i, j in zip(A['po'], A['po'][1:])]); top = 0
    for f in range(n):
        hold(W, W.t); x, q, on = W.state(); np.savez(f'{out}/{f:04d}.npz', x=x, q=q, on=np.packbits(on.astype(bool)), car=x[c]); u = np.linalg.norm(W.v.numpy(), axis=1); u[c] = 0; w = np.linalg.norm(W.w.numpy(), axis=1); w[c] = 0
        if f % 10 == 0: m = W.on.numpy() == 0; fr = np.zeros(W.n, bool); fr[np.r_[A['ja'][m], A['jb'][m]]] = 1; print(f, f'{time.time() - t0:.0f}s car {x[c][0]:.1f} broken {m.mean():.3f} fastest {np.percentile(u, 99.5):.0f}/{u.max():.0f} m/s, turns/s of moving parts 95% {np.percentile(w[u > 1], 95) / 6.283 if (u > 1).any() else 0:.1f}', flush=True)
        W.run(1 / 30 / slow, act=hold)
@wp.kernel
def keep(x: B.V3, q: B.Q4, v: B.V3, w: B.V3, c: wp.int32, p: wp.vec3, u: wp.vec3): x[c] = p; v[c] = u; w[c] = wp.vec3(0.0); q[c] = wp.quat(0.0, 0.0, 0.0, 1.0)
if __name__ == '__main__': a = sys.argv; main(a[1], float(a[2]), a[3], int(a[4]), float(a[5]) if len(a) > 5 else 1.)
