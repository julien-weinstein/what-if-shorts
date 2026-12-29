# Short #199, first stage: a 2.2 m granite boulder (14 t) rolls over parked cars. The rock is a stiff braced shell with the rock's true weight; the cars are sheet metal (crush.py).   python gpu/rockcar.py OUT SECONDS [h] [cars]
import sys, os, math, time; os.environ.setdefault('CW', '80'); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np; from crush import *; from boulder import rock; import things
def scene(h, n=4, D=2.2):
    V, F = rock(D, 4 if h > .055 else 5); m = 2700 * math.pi / 6 * D ** 3 * .86 / len(V); E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); r = np.random.default_rng(1); u = V / np.linalg.norm(V, axis=1)[:, None]; I, J = [E[:, 0]], [E[:, 1]]
    for q in range(7): j = np.argmax(u @ (-u + r.normal(0, .55, u.shape)).T, 0) if len(u) < 3000 else r.permutation(len(u)); I.append(np.arange(len(u))); J.append(j)      # struts through the middle keep it rigid
    I, J = np.concatenate(I), np.concatenate(J); q = I != J; I, J = I[q], J[q]; P = [dict(X=V + [0, 0, 0], M=np.full(len(V), m), part=np.zeros(len(V), 'i2'), F=F, I=I, J=J, k=np.full(len(I), m * 420. ** 2 / h * .35), y=np.full(len(I), .5), b=np.full(len(I), 9.), T=np.zeros(len(I), 'i4'))]; body = [np.zeros(len(V), 'i4')]; r = np.random.default_rng(2)
    for i in range(n):
        a = things.car(h); a['k'] = a['k'] / h; X = a['X'].copy(); s = 1 if i % 2 else -1; q = r.normal(0, .03); a['X'] = np.stack([s * X[:, 1] * math.cos(q) + X[:, 0] * math.sin(q) + r.uniform(-.25, .25), -s * X[:, 0] + X[:, 1] * math.sin(q) + 2.15 * i, X[:, 2] - X[:, 2].min() + .01], 1); a['part'] = a['part'] + 10 * (i + 1); P.append(a); body.append(np.full(len(X), i + 1, 'i4'))
    o = np.cumsum([0] + [len(p['X']) for p in P]); A = {k: np.concatenate([p[k] for p in P]) for k in ('X', 'M', 'part', 'k', 'y', 'b', 'T')}
    for k in ('F', 'I', 'J'): A[k] = np.concatenate([p[k] + b for p, b in zip(P, o)]).astype('i4')
    return A, np.concatenate(body), o[1]
if __name__ == '__main__':
    out, T = sys.argv[1], float(sys.argv[2]); h = float(sys.argv[3]) if len(sys.argv) > 3 else .10; os.makedirs(out, exist_ok=True); A, body, nt = scene(h, int(sys.argv[4]) if len(sys.argv) > 4 else 4); X = A['X']; v0, D = 8.5, 2.2; X[:nt] += [0, -3.6, 3.1]; t = Tool(); t.a = 1e9; t.z0 = 0.; t.R = .85; t.L = 1e9; t.top = -1e9; t.kc = .02; t.mu = .6; t.floor = 0.; t.on = 0; t.n = 1; t.w = 1.; t.Rs = 0.; t.hook = 0.; t.slope = 0.
    np.savez(out + '/mesh.npz', F=A['F'], part=A['part'], X=X.astype('f4'), nt=nt); S = Sim(A, t, 130., h, body=body); v = np.zeros_like(X, 'f4'); c = X[:nt].mean(0); w = v0 / (D / 2); q = X[:nt] - c; v[:nt] = np.stack([q[:, 0] * 0, v0 + w * q[:, 2], 0.5 - w * q[:, 1]], 1); S.v.assign(v); n = int(T * 60); t0 = time.time(); print('nodes', len(X), 'rock', nt, 'springs', len(A['I']), 'dt', S.dt, 'mass', A['M'][:nt].sum(), A['M'][nt:].sum(), flush=True); E0 = None; d0 = np.linalg.norm(q, axis=1)
    for f in range(n + 1):
        if f: S.run(1 / 60, 0., 0., 1., vmax=120.)
        al = S.tris(); X = S.x.numpy(); np.savez(f'{out}/{f:04d}.npz', x=X.astype('f4'), al=np.packbits(al)); v = S.v.numpy(); E = (A['M'] * ((v ** 2).sum(1) / 2 + 9.81 * X[:, 2])).sum(); E0 = E0 or E
        if f % 15 == 0: c = X[:nt].mean(0); print(f, f'{time.time() - t0:.0f}s energy {E / E0:.3f} (no more than 1) rock at y {c[1]:.1f} z {c[2]:.2f} out of shape {np.abs(np.linalg.norm(X[:nt] - c, axis=1) - d0).max():.3f} m, cars flattened to', *[f'{np.percentile(X[body == i, 2], 97):.2f}' for i in range(1, body.max() + 1)], f'torn {1 - al.mean():.3f}', flush=True)
