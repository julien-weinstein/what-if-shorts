"""The wave meets Mount Everest: a computed gas flow (nbwind.py) over the real mountains, tearing off snow and ice.   python gpu/nbeve.py OUT FRAMES [CELL]    -> out/nb/OUT/NNNN.npz for gpu/kview.py, 10 a second of real time
Grid turned so that the wave runs along +x; heights above 4,800 m."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, nbwind as W_, nbsim as N, nbmap as NM; from scipy.ndimage import map_coordinates; from numba import njit, prange
BASE = 4800.; FT = .1
def ground(x, y):      # height at turned coordinates
    Z = np.load('out/nb/map/eve_z.npy'); d = NM.way('eve')[2]; E, Nn = x * d[0] - y * d[1], x * d[1] + y * d[0]; return map_coordinates(Z, [(16000 - Nn) / 20 - .5, (E + 16000) / 20 - .5], order=1, mode='nearest') - BASE
@njit(parallel=True, fastmath=True)
def carry(a, u, c, so, out):
    n, m, l = a.shape
    for i in prange(n):
        for j in range(m):
            for k in range(l):
                if so[i, j, k]: out[i, j, k] = 0.; continue
                x = i - u[i, j, k, 0] * c; y = j - u[i, j, k, 1] * c; z = k - u[i, j, k, 2] * c
                if x < 0: out[i, j, k] = a[0, j, k]; continue
                x = min(x, n - 1.001); y = min(max(y, 0.), m - 1.001); z = min(max(z, 0.), l - 1.001); p, q, r = int(x), int(y), int(z); f, g, h = x - p, y - q, z - r; s = w = 0.
                for A in range(2):
                    for B in range(2):
                        for C in range(2):
                            if so[p + A, q + B, r + C]: continue
                            e = (f if A else 1 - f) * (g if B else 1 - g) * (h if C else 1 - h); s += e * a[p + A, q + B, r + C]; w += e
                out[i, j, k] = s / w if w > 1e-6 else 0.
if __name__ == '__main__':
    out, F = 'out/nb/' + sys.argv[1], int(sys.argv[2]); h = float(sys.argv[3]) if len(sys.argv) > 3 else 60.; os.makedirs(out, exist_ok=True); lo, hi = (-5400, -3900, 0), (5400, 3900, 5600); A = W_.Air(lo, hi, h, N.UM); A.inf = W_.U5(N.RHO, N.UM, 0., 0., N.P2); A.c = N.C2; A.still(0.); n = A.n; X, Y = np.meshgrid(lo[0] + (np.arange(n[0]) + .5) * h, lo[1] + (np.arange(n[1]) + .5) * h, indexing='ij'); G = ground(X, Y); so = (((np.arange(n[2]) + .5) * h)[None, None] < G[..., None]); A.so.assign(so.astype('i4')); a = np.zeros(n, 'f4'); b = a.copy()
    top = np.minimum(so.sum(2), n[2] - 2); I, J = np.indices(n[:2]); gx, gy = np.gradient(G, h); sl = np.hypot(gx, gy); left = (float(os.environ.get('SNOW', 3.2)) * np.clip(1.5 - sl * .75, .12, 1)).astype('f4'); fr = np.random.default_rng(1).lognormal(0, .7, n[:2]); from scipy.ndimage import gaussian_filter as gf; left *= gf(fr, 1.); dt = A.dt(); sub = max(1, math.ceil(FT / dt)); dt = FT / sub; t0 = time.time(); print(n, np.prod(n) / 1e6, 'M', sub, 'steps', flush=True)
    for f in range(F):
        q = a; k = np.flatnonzero((q > .002).any((1, 2))); w = np.flatnonzero((q > .002).any((0, 1))); K = slice(0, (k[-1] + 3) // 4 * 4 + 4 if len(k) else 8); Wz = slice(0, (w[-1] + 3) // 4 * 4 + 4 if len(w) else 8); q = q[K, :, Wz]; s2 = tuple((v + 1) // 2 for v in q.shape); z = np.zeros((3, *s2), 'f2'); np.savez_compressed(f'{out}/{f:04d}.npz', T=np.full(q.shape, 270., 'f2'), so=q.astype('f2'), lo=np.array(lo, float), h=h, d0=z, d1=z, wt=1., cyc=[0, 0], t=f * FT, left=left.astype('f2'))
        for _ in range(sub):
            A.step(dt); p = A.q.numpy(); u = p[..., 1:4] / p[..., :1]; carry(a, u, dt / h, so, b); a, b = b, a; sp = np.linalg.norm(u[I, J, top], axis=-1); r = np.minimum(left, np.clip(sp - 60, 0, 400) / 400 * 2.6 * dt); left -= r; r_ = r / 1.3
            for kk, wt in ((0, .55), (1, .30), (2, .15)): a[I, J, np.minimum(top + kk, n[2] - 1)] += (r_ * wt).astype('f4')
        if f % 5 == 0: print(f, f'{time.time() - t0:.0f} s  snow in the air {a.sum():.0f}  fastest {np.linalg.norm(u, axis=-1).max():.0f}  left {left.mean():.2f}', flush=True)
    print('DONE')
