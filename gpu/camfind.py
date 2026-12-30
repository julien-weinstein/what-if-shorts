"""Find cameras that see the subject large, whole and unblocked.   python3 gpu/camfind.py STAGE f,f,f [upright fov]   (cameras in 1/k metres, standing still)"""
import sys, os, numpy as np, numba as nb; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from jstages import STAGE
st, fr = sys.argv[1], [int(q) for q in sys.argv[2].split(',')]; fov = float(sys.argv[3]) if len(sys.argv) > 3 else 58.; asp = float(os.environ.get('ASP', 9 / 16)); R = os.path.dirname(os.path.abspath(__file__)) + '/../out/jj/' + st; k = STAGE[st]['k']; c = np.load(R + '/L/city.npz'); X, Z = c['X'] / k, c['Z'] / k; big = Z[:, 2] + X[:, 2] > 4; lo, hi = (X - Z / 2)[big].astype('f8'), (X + Z / 2)[big].astype('f8')
P = []; r = np.random.default_rng(1)
for f in fr: x = np.load(f'{R}/s/{f:04d}.npz')['full'] / k; P.append(x[r.integers(0, len(x), 90)])
P = np.array(P, 'f8')
@nb.njit(parallel=False, cache=True)
def vis(e, P, lo, hi):
    o = np.ones(len(P))
    for i in range(len(P)):
        d = P[i] - e
        for b in range(len(lo)):
            a0, a1 = 0., .985
            for j in range(3):
                if abs(d[j]) < 1e-9:
                    if e[j] < lo[b, j] or e[j] > hi[b, j]: a1 = -1.
                    continue
                t0, t1 = (lo[b, j] - e[j]) / d[j], (hi[b, j] - e[j]) / d[j]
                if t0 > t1: t0, t1 = t1, t0
                a0, a1 = max(a0, t0), min(a1, t1)
            if a0 < a1: o[i] = 0.; break
    return o
def look(e, g): z = (e - g) / np.linalg.norm(e - g); x = np.cross([0, 0, 1.], z); x /= np.linalg.norm(x); return np.array([x, np.cross(z, x), z])
OUT = []; ty = np.tan(np.radians(fov / 2)); tx = ty * asp; SX = os.environ.get('SIDE', '1')
for az in np.radians(np.arange(-40, 221 if SX == '0' else 81, 12)):
    for D in (70, 85, 100, 120):
        for h in (34, 46, 60, 78, 100):
            m = P.reshape(-1, 3); g = np.array([0, np.median(m[:, 1]) * .8 + 6, np.median(m[:, 2]) * .9 + 4]); e = np.array([D * np.cos(az), 30 + D * np.sin(az), h]); M = look(e, g); q = (m - e) @ M.T; u, v = q[:, 0] / -q[:, 2] / tx, q[:, 1] / -q[:, 2] / ty; ins = (abs(u) < .98) & (abs(v) < .96) & (q[:, 2] < 0)
            if ins.mean() < .7 or ((e > lo - 2) & (e < hi + 2)).all(1).any(): continue
            a = vis(e, m, lo, hi) * ins; OUT.append((a.mean(), min(a.reshape(len(fr), -1).mean(1)), np.ptp(u[ins]) * np.ptp(v[ins]) / 4, e.round(), g.round(), np.degrees(az)))
OUT.sort(key=lambda o: -(o[0] + .6 * o[1]) * o[2] ** .4)
for o in OUT[:9]: print('seen %.2f worst %.2f fills %.2f  ' % o[:3], ','.join('%g' % q for q in o[3]) + ':' + ','.join('%g' % q for q in o[4]) + f':{fov:g}:0', ' angle %d' % o[5])
