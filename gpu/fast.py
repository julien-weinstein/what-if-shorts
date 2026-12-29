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
def market(K):      # supermarket 48 x 24 m: steel frame, sheet roof and walls, glass front, eight aisles of shelves with boxes
    r = K.r; X0, X1, Y, H = 0., 48., 12., 5.2; up = (0, 0, 1.)
    for x in np.arange(X0, X1 + .1, 8.):
        for y in (-Y, -4., 4., Y): K.plank((x, y, 0), (x, y, H), .22, .22, (1., 0, 0), 'steel', 3.)
        for a, b in ((-Y, -4.), (-4., 4.), (4., Y)): K.plank((x, a, H + .14), (x, b, H + .14), .26, .26, up, 'steel', 9.)
    for x in np.arange(X0, X1, 8.):
        for y in np.arange(-Y, Y + .1, 4.): K.plank((x, y, H + .34), (x + 8., y, H + .34), .14, .12, up, 'steel', 9.)
        for y in np.arange(-Y, Y, 2.): K.plank((x, y + 1., H + .44), (x + 8., y + 1., H + .44), 1.96, .05, up, 'sheet', 4.)
        for s in (-1, 1):
            for z in np.arange(.65, H, 1.3): K.plank((x, s * (Y + .16), z), (x + 8., s * (Y + .16), z), 1.27, .05, (0, s, 0), 'sheet', 4.)
    for y in np.arange(-Y, Y, 2.):      # front and back
        K.plank((X1 + .16, y, 2.6), (X1 + .16, y + 2., 2.6), 5.1, .06, (1., 0, 0), 'sheet', 2.)
        K.plank((X0 - .14, y, 4.35), (X0 - .14, y + 2., 4.35), 1.6, .05, (1., 0, 0), 'sheet', 2.)
        c = (X0 - .14, y + 1., 1.75); K.pane((X0 - .14, y + .05, .05), (0, 1., 0), up, 1.9, 3.45, .012)
        K.plank((X0 - .14, y, 0), (X0 - .14, y, 3.6), .08, .08, (1., 0, 0), 'steel', 4.)
    for y in (-10., -7.2, -1.4, 1.4, 7.2, 10.):      # shelves run along the car's way
        for x in np.arange(6., 42., 2.4):
            for e in (0, 2.3): K.plank((x + e, y - .45, 0), (x + e, y - .45, 2.1), .06, .05, (1., 0, 0), 'steel', 3.); K.plank((x + e, y + .45, 0), (x + e, y + .45, 2.1), .06, .05, (1., 0, 0), 'steel', 3.)
            for z in (.25, .85, 1.45, 2.05):
                K.plank((x - .02, y, z), (x + 2.34, y, z), .96, .03, up, 'sheet', 3.)
                for u in np.arange(x + .28, x + 2.2, .58): h = r.uniform(.26, .46); K.box((u, y + r.uniform(-.06, .06), z + .02 + h / 2), (.44, .66, h), 'light' if r.random() < .6 else 'soft')
    return dict(fix=lambda X: np.zeros(len(X), bool), foot=.3, x0=-16., r=.085, reach=.05, hollow=.12, thin=.05)
def tower(K):
    import wsim; wsim.tower(K, (17., 0.), 30., 30., 40, 3.6, 4, 1, 2); return dict(fix=lambda X: X[:, 2] < 2.2, x0=-24., r=.4, reach=.9, jf=wsim.jt, flex=(.05, .02), z=1.0, plan=[(70, 220.), (250, 1.)], dt2=2e-4)
SC = dict(house=house, market=market, tower=tower)
@wp.kernel
def blast(x: B.V3, v: B.V3, m: B.F1, A: B.F1, fix: B.I1, hit: B.I1, t: wp.float32, x0: wp.float32, z: wp.float32, vc: wp.float32, E: wp.float32, c: wp.int32):      # push of the air the car shoves aside (plan.md)
    i = wp.tid()
    if hit[i] == 1 or fix[i] == 1 or i == c: return
    d = wp.vec3(0.0, x[i][1], x[i][2] - z); R = wp.max(1.0, wp.length(d)); k = wp.sqrt(E / 1.2); Rs = k / 680.0; ta = wp.where(R < Rs, R * R / k, Rs * Rs / k + (R - Rs) / 340.0)
    if t - (x[i][0] - x0) / vc < ta: return
    hit[i] = 1; J = .25 * wp.sqrt(E * 1.2) * wp.min(1.0, wp.pow(Rs / R, .75)); v[i] = v[i] + d / R * (J * A[i] * .6 / m[i])
def main(sc, kmh, out, n, slow=1.):
    t0 = time.time(); K = B.Kit(3); o = SC[sc](K); nb = len(K.X)
    if o.get('yaw'): a = math.radians(o['yaw']); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); K.X = [R @ q for q in K.X]; K.Q = [R @ q for q in K.Q]; K.J = [(j[0], j[1], None if j[2] is None else R @ j[2], *j[3:]) for j in K.J]
    c = K.box((-200., 0, 50.), (4.4, 1.7, 1.2), 'steel'); A = K.arrays(**{k: o[k] for k in ('r', 'reach', 'jf') if k in o}); ok = (A['ja'] != c) & (A['jb'] != c); [A.__setitem__(k, A[k][ok]) for k in ('ja', 'jb', 'jp', 'js')]; A['fix'] = o['fix'](A['X']); A['fix'][c] = False; lowz = np.array([(A['X'][i] + A['poly'][a:b] @ A['R'][i][:, :2].T)[:, 2].min() for i, (a, b) in enumerate(zip(A['po'], A['po'][1:]))]); o.get('foot') and A['fix'].__ior__((lowz < .02) & (A['mat'] == B.NAMES.index('steel')) & (np.arange(len(lowz)) != c) & ((np.abs(A['X'][:, 1]) > 2.) | True))
    k = A['so'] != c; S = shell(); [A.__setitem__(u, A[u][k]) for u in ('s', 'so', 'w')]; A['s'] = np.r_[A['s'], S]; A['so'] = np.r_[A['so'], np.full(len(S), c)]; A['w'] = np.r_[A['w'], S + A['X'][c]]; A['rad'] = np.r_[np.full(k.sum(), A['r']), np.full(len(S), .085)]; A['M'][c] = 1.5e5; A['I'][c] = 1e9; A['flex'] = o.get('flex', (.012, .03)); st = A['mat'] == B.NAMES.index('steel'); hol = o.get('hollow', 1.); A['M'][st] *= hol; A['I'][st] *= hol; sh = A['mat'] == B.NAMES.index('sheet'); A['M'][sh] *= o.get('thin', 1.); A['I'][sh] *= o.get('thin', 1.); o.get('tune') and o['tune'](A)
    v = kmh / 3.6; dt = min(1e-4, max(.012, .2 * o.get('r', .045)) / v); W = B.World(A, dt=dt); import collections; print(sc, 'parts', W.n, 'joints', len(A['ja']), 'balls', len(A['s']), 'mass t', round(A['M'][:c].sum() / 1000, 1), f'dt {dt:.1e} {time.time() - t0:.0f}s', flush=True); W.tame(min(5., .15 * v)); W.vm = max(12., 1.15 * v); W.settle(.15); W.run(.15); print('standing by itself: broken', round(float((W.on.numpy() == 0).mean()), 4), 'speed', round(float(np.percentile(np.linalg.norm(W.v.numpy(), axis=1), 99)), 2), 'moved', round(float(np.percentile(np.linalg.norm(W.x.numpy() - A['X'], axis=1), 99)), 3), flush=True); W.t = 0.; X = W.x.numpy(); X[c] = (o['x0'], 0, o.get('z', 0.)); W.x.assign(X); q0 = W.q.numpy(); q0[c] = (0, 0, 0, 1); W.q.assign(q0); V = W.v.numpy(); V[c] = (v, 0, 0); W.v.assign(V); zero = np.zeros((W.n, 3), 'f4'); W.every = 1
    g = wp.zeros(1, dtype=wp.int32, device=W.d); os.makedirs(out, exist_ok=True)
    E = .5 * 1.2 * 2.2 * v * v; hit = wp.zeros(W.n, dtype=wp.int32, device=W.d); area = wp.array(A['A'].astype('f4'), dtype=wp.float32, device=W.d); pl = o.get('plan') or [(int(1e9), slow)]; ph = np.concatenate([np.full(min(a, n), b) for a, b in pl])[:n]; ph = np.r_[ph, np.full(n - len(ph), ph[-1])]
    np.savez(out + '/geo.npz', car=c, slow=slow, plan=ph, kmh=kmh, **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')})
    def hold(S, t):
        if v > 330: wp.launch(blast, S.n, [S.x, S.v, S.m, area, S.fix, hit, t, float(o['x0']), float(o.get('z', 0.)) + .7, float(v), float(E), c], device=S.d)
        wp.launch(keep, 1, [S.x, S.q, S.v, S.w, c, wp.vec3(float(o['x0'] + v * t), 0., o.get('z', 0.)), wp.vec3(float(v), 0., 0.)], device=S.d)
    L = np.array([np.ptp(A['poly'][i:j], axis=0).max() for i, j in zip(A['po'], A['po'][1:])]); top = 0
    for f in range(n):
        hold(W, W.t); x, q, on = W.state(); np.savez(f'{out}/{f:04d}.npz', x=x, q=q, on=np.packbits(on.astype(bool)), car=x[c]); u = np.linalg.norm(W.v.numpy(), axis=1); u[c] = 0; w = np.linalg.norm(W.w.numpy(), axis=1); w[c] = 0
        if f % 10 == 0: m = W.on.numpy() == 0; fr = np.zeros(W.n, bool); fr[np.r_[A['ja'][m], A['jb'][m]]] = 1; print(f, f'{time.time() - t0:.0f}s car {x[c][0]:.1f} broken {m.mean():.3f} fastest {np.percentile(u, 99.5):.0f}/{u.max():.0f} m/s, turns/s of moving parts 95% {np.percentile(w[u > 1], 95) / 6.283 if (u > 1).any() else 0:.1f}', flush=True)
        if o.get('dt2') and ph[f] <= 2 and W.dt < o['dt2']:      # car gone, everything slow now: bigger time steps, same state
            N = B.World(A, dt=o['dt2']); N.tame(5.); N.vm = W.vm; N.every = 1; N.t = W.t; [getattr(N, k).assign(getattr(W, k)) for k in ('x', 'q', 'v', 'w', 'bent', 'used', 'on')]; W = N; print('time step now', W.dt, flush=True)
        W.run(1 / 30 / ph[f], act=hold)
@wp.kernel
def keep(x: B.V3, q: B.Q4, v: B.V3, w: B.V3, c: wp.int32, p: wp.vec3, u: wp.vec3): x[c] = p; v[c] = u; w[c] = wp.vec3(0.0); q[c] = wp.quat(0.0, 0.0, 0.0, 1.0)
if __name__ == '__main__': a = sys.argv; main(a[1], float(a[2]), a[3], int(a[4]), float(a[5]) if len(a) > 5 else 1.)
