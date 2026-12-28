# The water of #194: the whale's recorded motion pushed through the free-surface solver of water.py.   python3 blender/whale_water.py pool|sea  -> out/wh/w_NAME/0000.npz ... (30 per second)
import sys, os, time, math, pickle; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender']
import numpy as np; from numba import njit, prange; import water as WA; from water import Sim, surface
@njit(parallel=True, cache=True, fastmath=True)
def voxel(X, V, lo, h, solid, SV):      # cells inside the soft whale (17 rings of 3 x 3 points), and how fast they move
    nr = len(X) // 9; nx, ny, nz = solid.shape
    a0 = [max(0, int((X[:, a].min() - lo[a]) / h) - 3) for a in range(3)]; a1 = [int((X[:, a].max() - lo[a]) / h) + 4 for a in range(3)]
    for i in prange(a0[0], min(nx, a1[0])):
        for j in range(a0[1], min(ny, a1[1])):
            for k in range(a0[2], min(nz, a1[2])):
                p0, p1, p2 = lo[0] + (i + .5) * h, lo[1] + (j + .5) * h, lo[2] + (k + .5) * h; bd = 9e9; bg = 0; bt = 0.
                for g in range(nr - 1):
                    a, b = 9 * g + 4, 9 * g + 13; e0, e1, e2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; t = ((p0 - X[a, 0]) * e0 + (p1 - X[a, 1]) * e1 + (p2 - X[a, 2]) * e2) / (e0 * e0 + e1 * e1 + e2 * e2 + 1e-9); t = min(1., max(-.3 if g == 0 else 0., t)); d = (p0 - X[a, 0] - t * e0) ** 2 + (p1 - X[a, 1] - t * e1) ** 2 + (p2 - X[a, 2] - t * e2) ** 2
                    if d < bd: bd = d; bg = g; bt = t
                a, b = 9 * bg, 9 * bg + 9; t = max(0., bt); ww = 0.; hh = 0.; yy = 0.; zz = 0.; q = (p0, p1, p2)
                for c in range(3):
                    w = .5 * ((1 - t) * (X[a + 7, c] - X[a + 1, c]) + t * (X[b + 7, c] - X[b + 1, c])); u = .5 * ((1 - t) * (X[a + 5, c] - X[a + 3, c]) + t * (X[b + 5, c] - X[b + 3, c])); d_ = q[c] - (1 - bt) * X[a + 4, c] - bt * X[b + 4, c]; ww += w * w; hh += u * u; yy += w * d_; zz += u * d_
                if yy * yy / ww / max(ww, .2 * h * h) + zz * zz / hh / max(hh, .2 * h * h) < 1.:
                    solid[i, j, k] = 1
                    for c in range(3): SV[c, i, j, k] = (1 - t) * V[a + 4, c] + t * V[b + 4, c]
def cfg(k):
    R = np.load(f'out/wh/{k}.npz', allow_pickle=True); X = R['X'].astype(float); c = X.mean(1)
    if k == 'pool': i = int(np.argmax(X[:, 0:9, 0].max(1) > -3.)); return X, i, 116, (-8., -24., -3.2), (84., 24., 20.), .40
    i = int(np.argmax(X[:, :, 2].min(1) < 3.)); x = c[i, 0]; return X, i, 110, (x - 62., -72., -28.), (x + 128., 72., 66.), 1.0
def main(k, still=0):
    X, i0, N, lo, hi, h = cfg(k); dz = -lo[2]; lo = (lo[0], lo[1], 0.); hi = (hi[0], hi[1], hi[2] + dz); X = X + [0, 0, dz]      # the solver's own floor is z = 0, so everything is lifted by dz while it runs
    s = Sim(lo, hi, h, T={'pool': 1.2, 'sea': 3.}[k], drag={'pool': .01, 'sea': .003}[k], tol=float(os.environ.get('TOL', 4e-3))); s.dg = float(os.environ.get('DG', 1.0006)); x, y, z = s.mid(); z = z - dz; g = np.broadcast_to
    if k == 'pool': wall = (z < 0) & ~((x > 1) & (x < 51) & (abs(y) < 12.5) ); lev = -.4; box = lambda a, b, c: (a > 1) & (a < 51) & (abs(b) < 12.5) & (c - dz < lev)
    else: e = 5 * h; wall = ((x < lo[0] + e) | (x > hi[0] - e) | (y < lo[1] + e) | (y > hi[1] - e)) & (z < 5.); lev = -.6; box = lambda a, b, c: (a > lo[0] + e) & (a < hi[0] - e) & (abs(b) < hi[1] - e) & (c - dz < lev)
    wall = g(wall, s.n).copy(); s.fill(box, lo, (hi[0], hi[1], dz)); out = f'out/wh/w_{k}'; os.makedirs(out, exist_ok=True); t0 = time.time(); f1 = 0; ck = out + '.ck'
    if os.path.exists(ck): s, f1 = pickle.load(open(ck, 'rb')); f1 += 1
    print(k, 'grid', s.n, 'particles', len(s.X), 'whale frame', i0, flush=True); n = len(X)
    def solid(t):      # t in 1/60 s
        a = min(n - 1, int(t)); b = min(n - 1, a + 1); u = t - int(t); P = X[a] * (1 - u) + X[b] * u; V = (X[b] - X[a]) * 60.; m = wall.astype('u1'); SV = np.zeros((3, *s.n), 'f4'); still or voxel(P, V, np.array(s.lo), h, m, SV); s.setsolid(m > 0); s.SV = SV
    if still:      # known case: undisturbed water must keep its level and stay calm
        for f in range(still): solid(i0); s.advance(1 / 30); z = s.X[:, 2] - dz; print(f, 'level', np.percentile(z, 99.5).round(2), 'mean', z.mean().round(3), 'speed', np.linalg.norm(s.V, axis=1).mean().round(3), 'it', s.it, round(time.time() - t0, 1), flush=True)
        return
    for f in range(f1, N):
        if f:
            for q in range(2): solid(i0 + 2 * f - 2 + q + .5); s.advance(1 / 60)
        else: s.U[:] = 0; s.M[:] = 0
        S = surface(s, spray=50000); S['P'] = S['P'] - np.float32([0, 0, dz]); S['D'] = S['D'] - np.float32([0, 0, dz]); np.savez(f'{out}/{f:04d}.npz', **{a: b.astype('f4') if b.dtype == 'f8' else b for a, b in S.items()})
        if f % 20 == 19: pickle.dump((s, f), open(ck + 'x', 'wb'), 4); os.replace(ck + 'x', ck)
        if f % 5 == 0: print(f, 'v', np.percentile(np.linalg.norm(s.V, axis=1), [50, 99, 99.9]).round(1), 'top', S['P'][:, 2].max().round(1), 'tris', len(S['F']), 'drops', len(S['D']), 'left', len(s.X), 'it', getattr(s, 'it', 0), round(time.time() - t0), 's', flush=True)
if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0)
