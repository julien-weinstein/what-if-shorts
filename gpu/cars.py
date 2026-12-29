# Stage 1: a real-sized monster truck lands on a row of parked cars. Everything is sheet metal that yields and folds (crush.py).   python gpu/cars.py OUT SECONDS [h] [cars]
import sys, os, math, time; os.environ.setdefault('CW', '650'); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np; from crush import *; from bigtruck import truck; import things
def scene(h, n=5):
    P = [truck(h, 1.)]; T = P[0]; body = [np.zeros(len(T['X']), 'i4')]; r = np.random.default_rng(2)
    for i in range(n):
        a = things.car(h); a['k'] = a['k'] / h * float(os.environ.get('SOFT', 1)); X = a['X'].copy(); s = 1 if i % 2 else -1; q = r.normal(0, .03); a['X'] = np.stack([s * X[:, 1] * math.cos(q) + X[:, 0] * math.sin(q) + r.uniform(-.25, .25), -s * X[:, 0] + X[:, 1] * math.sin(q) + 2.15 * i, X[:, 2] - X[:, 2].min() + .01], 1); a['part'] = a['part'] + 10 * (i + 1); P.append(a); body.append(np.full(len(X), i + 1, 'i4'))
    o = np.cumsum([0] + [len(p['X']) for p in P]); A = {k: np.concatenate([p[k] for p in P]) for k in ('X', 'M', 'part', 'k', 'y', 'b', 'T')}
    for k in ('F', 'I', 'J'): A[k] = np.concatenate([p[k] + b for p, b in zip(P, o)]).astype('i4')
    return A, np.concatenate(body), o[1]
if __name__ == '__main__':
    out, T = sys.argv[1], float(sys.argv[2]); h = float(sys.argv[3]) if len(sys.argv) > 3 else .10; os.makedirs(out, exist_ok=True); A, body, nt = scene(h, int(sys.argv[4]) if len(sys.argv) > 4 else 5); X = A['X']; vy, vz = 9.5, 0.; ti = math.radians(float(os.environ.get('PIT', 4))); Y = X[:nt].copy(); X[:nt, 1], X[:nt, 2] = Y[:, 1] * math.cos(ti) - Y[:, 2] * math.sin(ti), Y[:, 1] * math.sin(ti) + Y[:, 2] * math.cos(ti); X[:nt, 1] += -6.2; X[:nt, 2] += 4.6 - X[:nt, 2].min(); t = Tool(); t.a = 1e9; t.z0 = 0.; t.R = .85; t.L = 1e9; t.top = -1e9; t.kc = .02; t.mu = .5; t.floor = 0.; t.on = 0; t.n = 1; t.w = 1.; t.Rs = 0.; t.hook = 0.; t.slope = 0.
    np.savez(out + '/mesh.npz', F=A['F'], part=A['part'], X=X.astype('f4'), nt=nt); S = Sim(A, t, 130., h, body=body); v = np.zeros_like(X, 'f4'); v[:nt] = [0, vy, vz]; S.v.assign(v); n = int(T * 60); t0 = time.time(); print('nodes', len(X), 'truck', nt, 'springs', len(A['I']), 'dt', S.dt, 'mass', A['M'][:nt].sum(), A['M'][nt:].sum(), flush=True); E0 = None
    for f in range(n + 1):
        if f: S.run(1 / 60, 0., 0., 1., vmax=120.)
        al = S.tris(); X = S.x.numpy(); np.savez(f'{out}/{f:04d}.npz', x=X.astype('f4'), al=np.packbits(al)); v = S.v.numpy(); E = (A['M'] * ((v ** 2).sum(1) / 2 + 9.81 * X[:, 2])).sum(); E0 = E0 or E
        if f % 15 == 0: c = np.average(X[:nt], weights=A['M'][:nt], axis=0); print(f, f'{time.time() - t0:.0f}s energy {E / E0:.3f} (no more than 1) truck at y {c[1]:.1f} z {c[2]:.2f}, cars flattened to', *[f'{np.percentile(X[body == i, 2], 97):.2f}' for i in range(1, body.max() + 1)], f'torn {1 - al.mean():.3f}', flush=True)
