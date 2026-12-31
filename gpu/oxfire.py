"""Fire of long-form #17 (long/oxygen).   python3 gpu/oxfire.py SCENE FRAMES [CELL]  -> out/ox/SCENE/NNNN.npz, 30 a second (env SLOW = times slower than real)
The gas of blender/firesim.py (staggered grid, MacCormack, buoyancy, eddies, soot, radiation loss), with two new things:
 heat()  a radioactive heat source: watts in, hot air that takes up more room out (Q / (353 cp) m3 a second)
 skin()  surfaces that burn once they are hot: they give off fuel gas, the gas burns where it meets air
Where each bit of gas came from is stored too (d0, d1): fine structure hangs on the gas, so the flow itself draws it out into the threads and sheets of real flames."""
import sys, os, time, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']; os.environ.setdefault('NUMBA_NUM_THREADS', '4'); import numpy as np, firesim as FS; from numba import njit, prange
CP = 353 * 1005.      # J per m3 and kelvin x kelvin: heat needed to add 1 m3 of hot air at constant pressure
@njit(fastmath=True, parallel=True)
def warm(T, S, q, dt, cap):
    nx, ny, nz = T.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                if q[i, j, k] > 0.: t = T[i, j, k]; d = min(q[i, j, k] * t * dt / CP, cap - t if cap > t else 0.); T[i, j, k] = t + d; S[i, j, k] += q[i, j, k] / CP
@njit(fastmath=True, parallel=True)
def swirl(u, v, w, T, A, jx, jy, jz, amp, dt):      # gusty eddies wherever the gas is hot (noise in A: 3 x periodic box as big as the grid)
    nx, ny, nz = T.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                m = min(1., max(0., (T[i, j, k] - 380.) / 500.))
                if m > 0: a, b, c = (i + jx) % nx, (j + jy) % ny, (k + jz) % nz; q = m * amp * dt; u[i, j, k] += q * A[0, a, b, c]; v[i, j, k] += q * A[1, a, b, c]; w[i, j, k] += q * A[2, a, b, c]
class Fire(FS.Sim):
    def eddies(s, sizes, seed=90):      # divergence-free noise at several sizes
        s.ED = []
        for n, z in enumerate(sizes): P = [s.noise(z, seed + 7 * n + a, 2) for a in range(3)]; d = lambda f, ax: (np.roll(f, -1, ax) - np.roll(f, 1, ax)); A = np.stack([d(P[2], 1) - d(P[1], 2), d(P[0], 2) - d(P[2], 0), d(P[1], 0) - d(P[0], 1)]); s.ED.append((z, (A / A.std()).astype('f4')))
    def gust(s, amp, dt):      # speeds of amp m/s at the biggest size, less at smaller ones (Kolmogorov: size ** 1/3), renewed as fast as such eddies turn over
        z0 = s.ED[0][0]
        for n, (z, A) in enumerate(s.ED): v = amp * (z / z0) ** (1 / 3); ta = z / v; r = np.random.default_rng(int(s.t / ta * .7) * 13 + n); j = [int(q) for q in r.integers(0, 500, 3)]; swirl(s.u, s.v, s.w, s.T, A, *j, v / ta * 1.2, dt)
    def __init__(s, lo, hi, h, kap, ph=.5):
        super().__init__(lo, hi, h, kap); s.PH = ph; s.c0 = [np.broadcast_to(q, s.T.shape).astype('f4').copy() for q in s.X]; s.C = [[q.copy() for q in s.c0] for _ in (0, 1)]; s.cy = [-1, -1]; s.tmp = np.empty_like(s.T); s.q = None; s.cap = 2300.; s.ga = 0.
    def track(s, dt):
        for m in (0, 1):
            c = int(s.t / s.PH + .5 * m)
            if c != s.cy[m]: s.cy[m] = c; s.C[m] = [q.copy() for q in s.c0]
            for a in range(3): FS.adv(s.C[m][a], s.u, s.v, s.w, dt / s.h, 0, 0, 0, s.tmp); s.C[m][a], s.tmp = s.tmp, s.C[m][a]
    def go(s, dt, vmax=60., **P):
        s.fu *= np.exp(-.9 * dt * np.minimum(s.S, 60)); np.clip(s.fu, 0, 1.4, out=s.fu); s.ga and s.gust(s.ga, dt); s.step(dt, **P)      # expanding gas thins the fuel; burn() inside sets S afresh for the next projection; the heat source is added on top and projected again
        if s.q is not None: warm(s.T, s.S, s.q, dt, s.cap); s.project()
        sp = np.sqrt(s.u ** 2 + s.v ** 2 + s.w ** 2); L = np.minimum(1, vmax / np.maximum(sp, 1e-3)); s.u *= L; s.v *= L; s.w *= L; s.track(dt)
        if s.solid is not None: q = s.solid; s.T[q] = 290; s.so[q] = 0; s.fu[q] = 0
    def keep(s, fn, pad=2):
        m = (s.so > .003) | (s.T > 700)
        if not m.any(): np.savez(fn, T=np.full((8,) * 3, 290, 'f2'), so=np.zeros((8,) * 3, 'f2'), lo=s.lo, h=s.h, d0=np.zeros((3, 4, 4, 4), 'f2'), d1=np.zeros((3, 4, 4, 4), 'f2'), wt=1., cyc=s.cy, t=s.t); return
        b = [np.flatnonzero(m.any(axis=tuple(j for j in range(3) if j != a))) for a in range(3)]; q = tuple(slice(max(0, e[0] - pad) // 2 * 2, e[-1] + 1 + pad) for e in b); D = [np.stack([(s.C[m_][a] - s.c0[a])[q][::2, ::2, ::2] for a in range(3)]).astype('f2') for m_ in (0, 1)]; g = [(s.t / s.PH + .5 * m_) % 1. for m_ in (0, 1)]
        np.savez(fn, T=s.T[q].astype('f2'), so=s.so[q].astype('f2'), lo=s.lo + [e.start * s.h for e in q], h=s.h, d0=D[0], d1=D[1], wt=1 - 2 * abs(g[0] - .5), cyc=s.cy, t=s.t)
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., x)))
def skin(s, m, rate, dt, T=1250., v=(0, 0, .6)):      # m: cells next to a burning surface (weights), rate: m of fuel gas a second
    a = m * rate * dt / s.h; s.fu += a; k = np.minimum(1, m * dt * 14); s.T += np.maximum(0, T - s.T) * k
    for F_, c in ((s.u, 0), (s.v, 1), (s.w, 2)): F_ += k * .3 * (v[c] - F_)
def box(s, lo, hi): X, Y, Z = s.X; return (X > lo[0]) & (X < hi[0]) & (Y > lo[1]) & (Y < hi[1]) & (Z > lo[2]) & (Z < hi[2])
# ---- one drop of water on a kitchen table: half of 470 MJ in 65 s, so 5 million watts at the start
ROOM = (2.4, 1.9, 2.55); TABLE = (0, -.35, .75, 1.5, .85); DROP = (.12, -.45, .765)
def kitchen(h):
    X_, Y_, Z_ = ROOM; s = Fire((-X_ - .1, -3.3, 0), (X_ + .1, Y_ + .1, Z_ + .1), h, 5., .45); X, Y, Z = s.X; B = lambda a, b: box(s, a, b); cx, cy, cz, w, d = TABLE
    s.solid = B((-9, Y_, -1), (9, 9, 9)) | B((-9, -9, -1), (-X_, 9, 9)) | B((X_, -9, -1), (9, 9, 9)) | B((-9, -9, Z_), (9, 9, 9)) | B((cx - w / 2, cy - d / 2, cz - .05), (cx + w / 2, cy + d / 2, cz)) | B((-9, Y_ - .62, -1), (9, 9, .92)) | B((-2.4, Y_ - .36, 1.5), (-.75, 9, 2.25)) | B((.75, Y_ - .36, 1.5), (2.4, 9, 2.25))
    n = s.noise(.35, 3); s.N = np.clip(1 + .6 * n, .15, 3).astype('f4'); near = lambda m: (np.roll(m, 1, 2) & ~s.solid); so = s.solid; r = np.sqrt((X - DROP[0]) ** 2 + (Y - DROP[1]) ** 2)
    adj = np.zeros(so.shape, bool)
    for a in (0, 1, 2):
        for e in (-1, 1): adj |= np.roll(so, e, a)
    adj &= ~so; pat = np.clip(.9 + .8 * s.noise(.28, 8), 0, 2.4).astype('f4'); D = np.sqrt((X - DROP[0]) ** 2 + (Y - DROP[1]) ** 2 + (Z - DROP[2]) ** 2); tab = adj & B((cx - w / 2 - .06, cy - d / 2 - .06, cz - .12), (cx + w / 2 + .06, cy + d / 2 + .06, cz + 2 * h)); rest = adj & ~tab; ig = D * (1 + .12 * s.noise(.5, 5))
    s.eddies((.7, .33, .15)); s.ga = 2.6; lum = [np.clip(1 + 1.1 * s.noise(.22, 20 + e), 0, 4).astype('f4') for e in range(2)]
    P = dict(tau=.20, E=5.5, Tb=2050., cool=.9, sy=1.5, eps=.32, size=.45, amp=16.)
    def feed(s, t, dt):
        Q = 5e6 * .5 ** (t / 64.5) * sm((t + .02) / .1); R = .16 + .34 * sm(t / 1.2); g = np.exp(-((X - DROP[0]) ** 2 + (Y - DROP[1]) ** 2 + (Z - DROP[2] - .5 * R) ** 2) / (R * R)) * ~s.solid; j = int(t * 3.0 / s.h); g = (g * np.roll(lum[0], j, 2) * np.roll(lum[1], -j // 2, 0)).astype('f4'); s.q = g * np.float32(.55 * Q / (g.sum() * s.h ** 3))      # about half the heat stays within half a metre, the rest escapes as gamma rays
        s.so += g * (1.2 * dt * sm(t / .1)); skin(s, (tab * pat * np.clip((t * 1.7 - ig) / .12, 0, 1)).astype('f4'), .30, dt); skin(s, (rest * pat * np.clip((t * .95 - .15 - ig) / .25, 0, 1)).astype('f4'), .13, dt)
    return s, P, feed, 4
if __name__ == '__main__':
    nm, N = sys.argv[1], int(sys.argv[2]); h = float(sys.argv[3]); out = 'out/ox/' + os.environ.get('NAME', nm); os.makedirs(out, exist_ok=True); [os.remove(out + '/' + q) for q in os.listdir(out)]; s, P, feed, sub = globals()[nm](h); FT = float(os.environ.get('FT', 1 / 30.)) / float(os.environ.get('SLOW', 1)); dt = FT / sub; t0 = time.time(); print(s.n, np.prod(s.n) / 1e6, 'M cells', flush=True)
    for i in range(N):
        s.keep(f'{out}/{i:04d}.npz')
        for j in range(sub): feed(s, s.t, dt); s.go(dt, **P)
        if i % 10 == 0 or i == N - 1: hot = s.T > 1000; print(i, 't %.2f' % s.t, 'hot %.2f m3' % (hot.sum() * h ** 3), 'Tmax %.0f' % s.T.max(), 'fuel %.3f' % (s.fu.sum() * h ** 3), 'soot max %.2f' % s.so.max(), 'vmax %.0f' % np.sqrt(s.u ** 2 + s.v ** 2 + s.w ** 2).max(), '%.0f s' % (time.time() - t0), flush=True)
    print('DONE')
