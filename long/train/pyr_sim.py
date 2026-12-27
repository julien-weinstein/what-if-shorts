# The Great Pyramid as ~a third of a million-tonne slab of loose blocks round the track: 2,300 kg/m3 limestone.   python3 pyr_sim.py KMH [T]  -> out/tn/pyrKMH.npz
from core import *
def blocks(s=2.35):      # blocks of side s; 5.9 Mt in all; courses stepped in like the real thing
    B = []; n = int(146 / s)
    for k in range(n):
        w = 115.2 * (1 - k * s / 146.6); m = max(1, int(2 * w / s)); q = (np.arange(m) - (m - 1) / 2) * s; x, y = np.meshgrid(q + (s / 2 if k % 2 else 0), q + (s / 2 if k % 2 else 0), indexing='ij'); B.append(np.stack([x.ravel(), y.ravel(), np.full(m * m, (k + .5) * s)], 1))
    return np.concatenate(B), s
if __name__ == '__main__':
    P, s = blocks(); v = float(sys.argv[1]); T = float(sys.argv[2]) if len(sys.argv) > 2 else 8.; keep = (abs(P[:, 1]) < 150); P = P[keep]; W = World(wake=.05); g = np.random.default_rng(1); m = 2300 * s ** 3; print('blocks', len(P), 'Mt', len(P) * m / 1e9, flush=True); W.add(P, m, s * .62, grp=np.arange(len(P)), co=np.arange(len(P))); W.meta['pyr'] = dict(s=s)
    from scipy.spatial import cKDTree; P += g.uniform(-.04, .04, P.shape) * [s, s, 0]; W.K['X'][0] = P; lo_ = P[:, 2] > s; KT = cKDTree(P); d, nb = KT.query(P - [0, 0, s], 4, distance_upper_bound=.95 * s, workers=4); nb = np.where(np.isfinite(d), nb, len(P)); have = (nb < len(P)).sum(1)
    def af(w, t, tr):      # a block with at most one of its supports left starts to fall
        for r in range(2): mv = np.r_[(abs(w.X - w.X0) > .45 * s).any(1), False]; gone = (mv[nb] & (nb < len(P))).sum(1); w.act |= lo_ & (have - gone <= np.minimum(1, have - 1)) & (gone > 0)
    dt = min(1 / 1200, .25 * s / (v / 3.6) / 2); W.go(f'pyr{v:.0f}', T, -115.2 - 1.2 * v / 3.6 * .8, v=v / 3.6, dt=dt, fps=30, mu=.35, bo=.6, rel=99., after=af, cap=1.15 * v / 3.6)
