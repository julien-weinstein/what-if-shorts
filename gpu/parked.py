"""The car goes through a row of parked cars, side on. They are sheet metal that yields, folds and tears (crush.py); it is not.   python gpu/parked.py OUT KMH FRAMES H CARS [SLOW]     30 frames a second"""
import sys, os, math, time; os.environ.setdefault('CW', '650'); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np; from crush import *; import things, fast
out, kmh, n, h, nc = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); slow = float(sys.argv[6]) if len(sys.argv) > 6 else 1.; os.makedirs(out, exist_ok=True); r = np.random.default_rng(2); P, body = [], []
JET = nc == 0; zc = 4.35 if JET else 0.
if JET: a = things.jet(h); a['k'] = a['k'] / h; a['b'] = np.where(a['b'] < 1., a['b'] * float(os.environ.get('BR', .22)), a['b']);      # aircraft skin cracks at a few per cent of stretch once a crack runs, unlike car steel
if JET: X = a['X']; a['X'] = np.stack([X[:, 1], -X[:, 0], X[:, 2]], 1); P.append(a); body.append(np.zeros(len(X), 'i4')); nc = 1; x_ = float(a['X'][:, 0].min()) - 5.      # nose first: its length lies along the car's way
else: x_ = -9.
for i in range(0 if JET else nc):
    a = things.car(h); a['k'] = a['k'] / h * float(os.environ.get('SOFT', 1)); X = a['X']; s = 1 if i % 2 else -1; q = r.normal(0, .03); a['X'] = np.stack([s * X[:, 0] + X[:, 1] * math.sin(q) + 2.75 * i, s * X[:, 1] * math.cos(q) + r.uniform(-.3, .3) - .35, X[:, 2] - X[:, 2].min() + .01], 1); a['part'] = a['part'] + 10 * i; P.append(a); body.append(np.full(len(X), i, 'i4'))
o = np.cumsum([0] + [len(p['X']) for p in P]); A = {k: np.concatenate([p[k] for p in P]) for k in ('X', 'M', 'part', 'k', 'y', 'b', 'T')}
for k in ('F', 'I', 'J'): A[k] = np.concatenate([p[k] + b for p, b in zip(P, o)]).astype('i4')
S0 = fast.shell(.075 if not JET else .16) + [0, 0, zc]; N = len(A['X']); x0 = x_; H = S0 + [x0, 0, 0]; A['X'] = np.r_[A['X'], H]; A['M'] = np.r_[A['M'], np.full(len(H), 1e5)]; A['part'] = np.r_[A['part'], np.full(len(H), 999)]; body = np.r_[np.concatenate(body), np.full(len(H), nc, 'i4')]
t = Tool(); t.a = 1e9; t.z0 = 0.; t.R = .85; t.L = 1e9; t.top = -1e9; t.kc = .02; t.mu = .5; t.floor = 0.; t.on = 0; t.n = 1; t.w = 1.; t.Rs = 0.; t.hook = 0.; t.slope = 0.; S = Sim(A, t, 130., h, body=body); v0 = kmh / 3.6; t0 = time.time(); X0 = A['X'][:N].copy(); np.savez(out + '/mesh.npz', F=A['F'], part=A['part'][:N], X=X0.astype('f4'), kmh=kmh, slow=slow, x0=x0, zc=zc); print('nodes', N, 'springs', len(A['I']), 'dt', S.dt, flush=True)
hx, hv = S.x[N:], S.v[N:]; V0 = wp.array(np.tile([v0, 0, 0], (len(H), 1)).astype('f4'), dtype=wp.vec3, device=S.d); sub = 6
for f in range(n):
    if f:
        for k in range(sub): p = x0 + v0 * S.t; wp.copy(hx, wp.array((S0 + [p, 0, 0]).astype('f4'), dtype=wp.vec3, device=S.d)); wp.copy(hv, V0); S.run(1 / 30 / slow / sub, 0., 0., 1., vmax=2.2 * v0)
    x, al = S.x.numpy()[:N], S.tris(); np.savez(f'{out}/{f:04d}.npz', x=x.astype('f4'), al=np.packbits(al), car=np.array([x0 + v0 * S.t, 0, 0]))
    if f % 5 == 0: vv = np.linalg.norm(S.v.numpy()[:N], axis=1); print(f, f'{time.time() - t0:.0f}s car {x0 + v0 * S.t:.1f} torn {1 - al.mean():.3f} fastest {np.percentile(vv, 99.5):.0f}/{vv.max():.0f} m/s', *[f'{(x[body[:N] == i] - X0[body[:N] == i]).mean(0)[0]:.1f}' for i in range(nc)], flush=True)
