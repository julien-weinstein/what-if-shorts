"""Long-form #19, stage 2: a hammer as heavy as a loaded truck (40 t) falls 14 m onto a parked car (sheet metal that yields, folds and tears: crush.py).   python gpu/thcar.py OUT FRAMES H SLOW
A car can take up about half a megajoule while it is crushed, the hammer brings 5.5: it does not slow down. Six cars stand in the row, the third one is hit; the picture set is fview.Parked."""
import sys, os, math, time; os.environ.setdefault('CW', '650'); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np; from crush import *; import things; from thsim import hammer
out, n, h, slow = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); os.makedirs(out, exist_ok=True); r = np.random.default_rng(2); P = []; HIT = 2; g = 9.81
for i in range(6):
    a = things.car(h); a['k'] = a['k'] / h * float(os.environ.get('SOFT', 1)); X = a['X']; s = 1 if i % 2 else -1; q = r.normal(0, .03); a['X'] = np.stack([s * X[:, 0] + X[:, 1] * math.sin(q) + 2.75 * i, s * X[:, 1] * math.cos(q) + r.uniform(-.3, .3) - .35, X[:, 2] - X[:, 2].min() + .01], 1); a['part'] = a['part'] + 10 * i; P.append(a)
o = np.cumsum([0] + [len(p['X']) for p in P]); XX = np.concatenate([p['X'] for p in P]); FF = np.concatenate([p['F'] + b for p, b in zip(P, o)]).astype('i4'); A = {k: np.array(P[HIT][k]) for k in ('X', 'M', 'part', 'k', 'y', 'b', 'T')}
for k in ('F', 'I', 'J'): A[k] = P[HIT][k].astype('i4')
S0 = hammer(.07); N = len(A['X']); cx = 2.75 * HIT + .05; cy = float(A['X'][:, 1].mean()) + float(os.environ.get('HY', 1.5)); z0 = 4.2; v0 = math.sqrt(2 * g * float(os.environ.get('FALL', 10.5))); way = lambda t: (z0 - v0 * t - g / 2 * t * t, -(v0 + g * t)); A['X'] = np.r_[A['X'], S0 + [cx, cy, z0]]; A['M'] = np.r_[A['M'], np.full(len(S0), 1e5)]; A['part'] = np.r_[A['part'], np.full(len(S0), 999)]; body = np.r_[np.zeros(N, 'i4'), np.ones(len(S0), 'i4')]
t = Tool(); t.a = 1e9; t.z0 = 0.; t.R = .85; t.L = 1e9; t.top = -1e9; t.kc = .02; t.mu = .5; t.floor = 0.; t.on = 0; t.n = 1; t.w = 1.; t.Rs = 0.; t.hook = 0.; t.slope = 0.; t.hx = cx; t.hy = cy; t.hr = .34; S = Sim(A, t, 130., h, body=body, damp=float(os.environ.get('DAMP', .4))); t0 = time.time(); np.savez(out + '/mesh.npz', F=FF, part=np.concatenate([p['part'] for p in P]), X=XX.astype('f4'), kmh=0, slow=slow, x0=0., zc=0.); print('nodes', N, 'springs', len(A['I']), 'dt', S.dt, flush=True); hx, hv = S.x[N:], S.v[N:]; sub = 8; nf = [len(p['F']) for p in P]; fo = np.cumsum([0] + nf)
for f in range(n):
    if f:
        for k in range(sub):
            z, v = way(S.t); z = max(z, -4.)
            if z > float(A['X'][:N][np.abs(A['X'][:N, 1] - cy) < .3][:, 2].max()) + .22: S.t += 1 / 30 / slow / sub; continue      # until it arrives the car simply stands there
            wp.copy(hx, wp.array((S0 + [cx, cy, z]).astype('f4'), dtype=wp.vec3, device=S.d)); wp.copy(hv, wp.array(np.tile([0, 0, v], (len(S0), 1)).astype('f4'), dtype=wp.vec3, device=S.d)); S.run(1 / 30 / slow / sub, 0., 0., 1., vmax=45.)
    x = XX.copy(); x[o[HIT]:o[HIT + 1]] = S.x.numpy()[:N]; al = np.ones(len(FF), bool); al[fo[HIT]:fo[HIT + 1]] = S.tris(); np.savez(f'{out}/{f:04d}.npz', x=x.astype('f4'), al=np.packbits(al), car=np.array([cx, cy, way(S.t)[0]]), t=S.t)
    if f % 10 == 0: vv = np.linalg.norm(S.v.numpy()[:N], axis=1); y = x[o[HIT]:o[HIT + 1]]; print(f, f'{time.time() - t0:.0f}s t {S.t:.3f} hammer z {way(S.t)[0]:.2f} torn {1 - al.mean():.3f} fastest {np.percentile(vv, 99.5):.0f} middle of the roof {np.percentile(y[np.abs(y[:, 1] - cy) < .3][:, 2], 95):.2f} ends {np.percentile(y[np.abs(y[:, 1] - cy) > 1.5][:, 2], 95):.2f}', flush=True)
print('DONE')
