# Turns the raw crash runs into things to draw: car pieces (Grady size), wall blocks and concrete bits, with their free flight afterwards.  blender python pieces.py -> out/dc/p400.npz ...
# Simulation axes: x = into the wall (face at 0), y = left, z = up.
import sys, math, numpy as np, numba as nb; sys.path[:0] = ['blender']; from scipy.spatial import cKDTree
SPD = [400, 800, 1600, 3200, 6400]; TH, WI, HT = 2., 10., 5.; NC = (5, 25, 12)
@nb.njit(parallel=True)
def fly(X, V, SZ, wall, T, dt, ev, zg=.04):
    nf = int(T / dt) // ev + 1; O = np.zeros((nf, len(X), 3), np.float32)
    for p in nb.prange(len(X)):
        x = X[p].copy(); v = V[p].copy()
        for s in range(nf * ev):
            if s % ev == 0: O[s // ev, p] = x.astype(np.float32)
            v *= 1 / (1 + dt * SZ[p] * math.sqrt((v * v).sum())); v[2] -= 9.81 * dt; x += v * dt
            if x[2] < zg and v[2] < 0: x[2] = zg; v[2] *= -.22; v[0] *= .55; v[1] *= .55
            if wall and x[0] > -.01 and x[2] < HT and abs(x[1]) < WI / 2 and v[0] > 0: x[0] = -.01; v[0] *= -.1
    return O
def group(X, seeds_from, size, rng):   # tie particles to seeds; returns the mean path of each group
    Q0 = X[0][seeds_from]; keep = []; pts = Q0[rng.permutation(len(Q0))]; T = None; cell = {}; r = size * .8
    for q in pts:   # Poisson-disc by hashing
        k = tuple((q // r).astype(int)); ok = True
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for c in (-1, 0, 1):
                    for z in cell.get((k[0] + a, k[1] + b, k[2] + c), ()):
                        if ((z - q) ** 2).sum() < r * r: ok = False
        if ok: cell.setdefault(k, []).append(q); keep.append(q)
    _, cl = cKDTree(np.array(keep)).query(Q0 + rng.normal(0, size * .12, Q0.shape)); n = len(keep); cnt = np.bincount(cl, minlength=n); g = cnt > 0; C = np.stack([np.stack([np.bincount(cl, x[seeds_from][:, a], n)[g] / cnt[g] for a in range(3)], 1) for x in X]); return C, cl, np.nonzero(g)[0]
def corners():   # jittered block corners of the wall
    r = np.random.default_rng(12); G = np.stack(np.meshgrid(*[np.linspace(0, 1, n + 1) for n in NC], indexing='ij'), -1) * [TH, WI, HT] - [0, WI / 2, 0]; s = np.array([TH, WI, HT]) / NC; J = r.uniform(-.34, .34, G.shape) * s
    for a in range(3): sl = [slice(None)] * 3; sl[a] = [0, -1]; J[tuple(sl) + (a,)] = 0
    return (G + J).astype('f4')
def cells(): G = corners(); i, j, k = np.meshgrid(*[np.arange(n) for n in NC], indexing='ij'); i, j, k = i.ravel(), j.ravel(), k.ravel(); return np.stack([G[i + a, j + b, k + c] for a, b, c in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))], 1)
if __name__ == '__main__':
    for kmh in SPD:
        rng = np.random.default_rng(kmh); v = kmh / 3.6; w = kmh >= 3200; Z = np.load(f'out/bl/dbl/{"w" if w else "m"}{kmh}.npz'); X = Z['X'][::2]; dt = float(Z['dt']) * 2; K = Z['K']; size = max(.065, (math.sqrt(24) * 60e6 / (7800 * 5000 * v)) ** (2 / 3)); D = {}
        car = np.nonzero(K < 5)[0]; C, cl, gi = group(X, car, size, rng); n = len(C[0]); C[..., 1:] = C[0][:, 1:] + (C[..., 1:] - C[0][:, 1:]) * (1 + rng.normal(0, .22, (n, 1))) + np.linalg.norm(C[..., 1:] - C[0][:, 1:], axis=2)[..., None] * rng.normal(0, .16, (1, n, 2)); C[..., 2] = np.maximum(C[..., 2], .03); kc = K[car]; V1 = np.clip((C[-1] - C[-4]) / (3 * dt), -1.3 * v, 1.3 * v); md = np.array([np.bincount(kc[cl == g]).argmax() for g in gi])
        # air drag: half x density x drag number / (mass per area): sheet metal ~6-30 kg/m2, engine lumps 60-300
        dr = np.where(md == 2, .60 / rng.uniform(60, 300, n), .60 / rng.uniform(6, 30, n)); D.update(C=C.astype('f4'), F=fly(C[-1].astype(float), V1, dr, not w, 4., 1 / 2000, 20), k=md, s=size * rng.uniform(.35, .75, n), v=V1.astype('f4'))
        if kmh >= 1600:
            W = np.load(f'out/bl/dbl/w{kmh}.npz') if not w else Z; XW = W['X'][::2]; dtw = float(W['dt']) * 2; Kw = W['K']; wi = np.nonzero(Kw == 5)[0]; P0 = XW[0][wi]; Q = cells(); cen = Q.mean(1); _, ci = cKDTree(cen).query(P0); m = len(cen); cnt = np.maximum(1, np.bincount(ci, minlength=m)); B = np.stack([np.stack([np.bincount(ci, x[wi][:, a] - P0[:, a], m) / cnt for a in range(3)], 1) for x in XW]); VB = np.stack([np.bincount(ci, W['V'][wi][:, a], m) / cnt for a in range(3)], 1); brk = np.bincount(ci, (W['D'][wi] >= 1) * 1., m) / cnt; mv = (brk > .6) & (kmh > 2000); T1 = len(C) * dt
            G = fly((B[-1] + cen).astype(float), VB.astype(float), np.full(m, .0006), False, 4., 1 / 2000, 20, .17) - cen; G[:, ~mv] = B[-1][~mv]; sp = np.linalg.norm(W['V'][wi], axis=1); br = np.nonzero((W['D'][wi] >= 1) & (sp > 4))[0]; br = br[rng.permutation(len(br))[:3500]]; D.update(B=B.astype('f4'), G=G.astype('f4'), bdt=dtw, bv=VB.astype('f4'), mv=mv, R=XW[:, wi[br]].astype('f4'), RF=fly(XW[-1][wi[br]].astype(float), W['V'][wi[br]].astype(float), np.full(len(br), .004), False, 4., 1 / 2000, 20), rs=rng.uniform(.03, .13, len(br)) * rng.uniform(.6, 1.5, len(br))); print('   blocks moving', int(mv.sum()), 'of', m, 'bits', len(br), 'block drift max', float(np.abs(B[-1]).max()))
        np.savez(f'out/dc/p{kmh}.npz', dt=dt, v0=v, **D); print(kmh, 'pieces', n, f'{size * 100:.0f} cm', 'time covered ms', len(C) * dt * 1e3, flush=True)
