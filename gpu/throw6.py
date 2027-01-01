"""Long-form #19, stage 2: a hammer as heavy as a loaded truck (40 t) is swung at door height through a row of six parked cars (sheet metal that yields, folds and tears: crush.py).   python gpu/throw6.py OUT FRAMES H SLOW KMH
The cars weigh 1.3 t each: by momentum the hammer loses a sixth of its speed in all, which is laid on evenly while it crosses the row."""
import sys, os, math, time; os.environ.setdefault('CW', '650'); sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np; from crush import *; import things; from thsim import hammer
out, n, h, slow, kmh = sys.argv[1], int(sys.argv[2]), *map(float, sys.argv[3:6]); os.makedirs(out, exist_ok=True); r = np.random.default_rng(2); P = []; A = {}; o = 0
for i in range(6):
    a = things.car(h); a['k'] = a['k'] / h * float(os.environ.get('SOFT', .5)); X = a['X']; s = 1 if i % 2 else -1; q = r.normal(0, .03); a['X'] = np.stack([s * X[:, 0] + X[:, 1] * math.sin(q) + 2.75 * i, s * X[:, 1] * math.cos(q) + r.uniform(-.3, .3) - .35, X[:, 2] - X[:, 2].min() + .01], 1); a['part'] = a['part'] + 10 * i
    for k in ('F', 'I', 'J'): a[k] = a[k] + o
    o += len(X); P.append(a)
A = {k: np.concatenate([p[k] for p in P]) for k in ('X', 'M', 'part', 'k', 'y', 'b', 'T', 'F', 'I', 'J')}
for k in ('F', 'I', 'J'): A[k] = A[k].astype('i4')
XX, FF = A['X'].copy(), A['F'].copy(); S0 = hammer(.07); N = len(XX); cy, cz = -.42, .74; v0 = kmh / 3.6; xs = -4.2; hp = np.array([xs, cy, cz]); A['X'] = np.r_[XX, S0 + hp]; A['M'] = np.r_[A['M'], np.full(len(S0), 1e5)]; A['part'] = np.r_[A['part'], np.full(len(S0), 999)]; body = np.r_[np.zeros(N, 'i4'), np.ones(len(S0), 'i4')]      # cars touch each other as one sheet body
t = Tool(); t.a = 1e9; t.z0 = 0.; t.R = .85; t.L = 1e9; t.top = -1e9; t.kc = .02; t.mu = .5; t.floor = 0.; t.on = 0; t.n = 1; t.w = 1.; t.Rs = 0.; t.hook = 0.; t.slope = 0.; S = Sim(A, t, 130., h, body=body, damp=float(os.environ.get('DAMP', .3))); t0 = time.time(); np.savez(out + '/mesh.npz', F=FF, part=A['part'][:N], X=XX.astype('f4'), kmh=0, slow=slow, x0=0., zc=0.); print('nodes', N, 'springs', len(A['I']), 'dt', S.dt, flush=True); hx, hv = S.x[N:], S.v[N:]; sub = 8; v = v0
for f in range(n):
    if f:
        for k in range(sub):
            d = 1 / 30 / slow / sub; u = np.clip((hp[0] + .9) / 15.6, 0, 1); v = v0 * (1 - .165 * u); hp = hp + [v * d, 0, 0]
            if hp[0] < -1.35: S.t += d; continue
            wp.copy(hx, wp.array((S0 + hp).astype('f4'), dtype=wp.vec3, device=S.d)); wp.copy(hv, wp.array(np.tile([v, 0, 0], (len(S0), 1)).astype('f4'), dtype=wp.vec3, device=S.d)); S.run(d, 0., 0., 1., vmax=60.)
    x = S.x.numpy()[:N]; al = S.tris(); np.savez(f'{out}/{f:04d}.npz', x=x.astype('f4'), al=np.packbits(al), car=hp, t=S.t)
    if f % 10 == 0: w = S.v.numpy()[:N]; print(f, f'{time.time() - t0:.0f}s t {S.t:.3f} hammer x {hp[0]:.2f} at {v * 3.6:.0f} km/h torn {1 - al.mean():.3f} fastest {np.percentile(np.linalg.norm(w, axis=1), 99.5):.0f} cars at', [round(float(x[(A['part'][:N] // 10) == i][:, 0].mean()), 1) for i in range(6)], flush=True)
print('DONE')
