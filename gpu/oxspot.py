"""Clear places in the cities of long-form #17: is a camera inside a house, what blocks its view, where is there room for a table, a picnic, a person.   python3 gpu/oxspot.py"""
import numpy as np, sys; sys.path[:0] = ['gpu']; import oxfilm as F
RUN = dict(glass='c_glass', melon='c_melon', you='c_you')
def grid(run, R=2200, h=4.):      # height of what stands there, metres from the middle of the blast
    z = np.load(f'out/nb/{run}/city.npz'); X, Z, A, c = z['X'], z['Z'], z['A0'], z['c']; n = int(2 * R / h); G = np.zeros((n, n), 'f4'); a = A if A.ndim == 1 else A[:, 2]
    for p, s, w in zip(X, Z, a):
        x, y = p[:2] - c; r = np.hypot(s[0], s[1]) / 2
        if max(abs(x), abs(y)) > R - r - 9: continue
        i0, i1, j0, j1 = [int((v + R) / h) for v in (x - r, x + r, y - r, y + r)]; gx, gy = np.meshgrid((np.arange(i0, i1 + 1) + .5) * h - R - x, (np.arange(j0, j1 + 1) + .5) * h - R - y, indexing='ij'); u, v = gx * np.cos(w) + gy * np.sin(w), -gx * np.sin(w) + gy * np.cos(w); m = (np.abs(u) < s[0] / 2 + h / 2) & (np.abs(v) < s[1] / 2 + h / 2); G[i0:i1 + 1, j0:j1 + 1][m] = np.maximum(G[i0:i1 + 1, j0:j1 + 1][m], p[2] + s[2] / 2)
    return G, R, h
def at(g, p): G, R, h = g; i, j = int((p[0] + R) / h), int((p[1] + R) / h); return G[i, j] if 0 <= i < len(G) and 0 <= j < len(G) else 0.
if __name__ == '__main__':
    from scipy.ndimage import distance_transform_edt as D; g = {k: grid(v) for k, v in RUN.items()}
    for s in F.shots():
        if s['set'] not in g: continue
        for u in (0, 1):
            e, t, f = F.cam(s, u); e, t = np.array(e), np.array(t); w = np.linspace(0, 1, 800); P = e + (t - e) * w[:, None]; H = np.array([at(g[s['set']], p) for p in P]); b = np.flatnonzero(H > P[:, 2]); print(s['id'], u, 'camera %d m up, building there %d m' % (e[2], H[0]), 'blocked after %d of %d m' % (w[b[0]] * np.linalg.norm(t - e), np.linalg.norm(t - e)) if len(b) else 'clear')
    for k, r in (('glass', (60, 600)), ('melon', (150, 900)), ('you', (150, 900))):
        G, R, h = g[k]; d = D(G == 0) * h; i, j = np.indices(G.shape); x, y = (i + .5) * h - R, (j + .5) * h - R; q = np.hypot(x, y); d = np.where((q > r[0]) & (q < r[1]), d, 0); o = []
        for _ in range(4): m = np.unravel_index(d.argmax(), d.shape); o.append((round(x[m]), round(y[m]), round(float(d[m])))); d[np.hypot(x - x[m], y - y[m]) < 120] = 0
        print(k, 'free spots (x, y, room)', o)
