"""Dust for a finished fast.py run: every snapped joint gives off powder, real air (dust.py) carries it.   python gpu/fdust.py FOLDER H x0,y0,z0 x1,y1,z1 [share of the mass]     writes dNNNN.npz"""
import sys, os, glob, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp; from dust import Air; import build as B
d, h = sys.argv[1], float(sys.argv[2]); lo, hi = [[float(q) for q in a.split(',')] for a in sys.argv[3:5]]; share = float(sys.argv[5]) if len(sys.argv) > 5 else 1.
G = np.load(d + '/geo.npz'); FR = sorted(glob.glob(d + '/[0-9]*.npz')); A = Air(lo, hi, h); F = dict(slab=.012, brick=.012, plaster=.05, stud=.0006, board=.0006, floor=.0004, roof=.004, glass=.001); df = np.array([F.get(n, 0.) for n in B.NAMES])[G['mat']] * share; M = G['M']; ja, jb = G['ja'], G['jb']; n = len(M); c = int(G['car'])
deg = np.maximum(1, np.bincount(np.r_[ja, jb], minlength=n)); per = M * df / deg; po, P, T, R = G['po'], G['poly'], G['T'], G['R']; own, loc = [], []; r = np.random.default_rng(2)
for i in range(n):      # powder and air drag act at points spread over each piece
    if i == c: continue
    p = P[po[i]:po[i + 1]]; k = int(np.clip(np.ptp(p, 0).prod() / h ** 2 * 1.5, 1, 40)); w = r.dirichlet(np.ones(len(p)), k); own.append(np.full(k, i)); loc.append(np.c_[w @ p, r.uniform(-.5, .5, k) * T[i]])
g = np.linspace(-.8, .8, max(2, int(1.7 / h) + 1)); C = np.stack(np.meshgrid(np.arange(-2, 2.1, h), g, np.arange(.3, 1.45, h), indexing='ij'), -1).reshape(-1, 3); C = C[:0] if c < 0 else C; own = np.r_[np.concatenate(own), np.full(len(C), c)]; loc = np.r_[np.concatenate(loc), C]; cnt = np.bincount(own, minlength=n); area = np.array([.5 * abs(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])) for q in (P[a:b] for a, b in zip(po, po[1:]))]); V = area * T; V[c] = 7. if c >= 0 else V[c]; vol = wp.array((V[own] / cnt[own]).astype('f4'), dtype=wp.float32, device=A.d)
def put(z): x, q = z['x'], z['q']; u, w = q[own, :3], q[own, 3:]; t = 2 * np.cross(u, loc); return (x[own] + loc + w * t + np.cross(u, t)).astype('f4')
ROCK = len(ja) < 5; first = np.full(n, 10 ** 6)      # loose blocks (the pyramid): each gives off its powder over the half second after it first moves
z0 = np.load(FR[0]); Y0 = put(z0); on0 = np.unpackbits(z0['on'])[:len(ja)]; t0 = time.time(); pl = G['plan']
for f, p in enumerate(FR):
    z = np.load(p); Y = put(z); on = np.unpackbits(z['on'])[:len(ja)]; br = (on0 == 1) & (on == 0); s = np.bincount(ja[br], per[ja[br]], n) + np.bincount(jb[br], per[jb[br]], n)
    if ROCK: mv = np.linalg.norm(z['x'] - z0['x'], axis=1) > 1.; first = np.where(mv & (first > f), f, first); mv[c] = 0; s = np.where((f - first >= 0) & (f - first < 15), M * share / 15, 0.); s[c] = 0
    s = (s[own] / np.maximum(cnt[own], 1)); dt = 1 / 30 / pl[max(0, f - 1)]; v = (Y - Y0) / dt; v0 = wp.array(v.astype('f4'), dtype=wp.vec3, device=A.d); top = np.percentile(np.linalg.norm(v, axis=1), 99.9); k = int(np.clip(np.ceil(top * dt / h / 1.5), 1, 6))
    for i in range(k): a = (i + 1) / k; A.step(dt / k, wp.array((Y0 + (Y - Y0) * a).astype('f4'), dtype=wp.vec3, device=A.d), v0, vol, wp.array((s / k).astype('f4'), dtype=wp.float32, device=A.d), its=24)
    D = A.den.numpy(); m = float(D.max()); np.savez_compressed(f'{d}/d{f:04d}.npz', d=np.round(np.sqrt(np.clip(D / max(m, 1e-9), 0, 1)) * 255).astype('u1'), m=m, lo=lo, h=h); Y0, on0 = Y, on
    if f % 20 == 0: print(f, f'{time.time() - t0:.0f}s dust {A.mass():.0f} kg, thickest {m:.3f} kg/m3', flush=True)
