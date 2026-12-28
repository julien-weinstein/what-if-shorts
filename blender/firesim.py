# Fireballs from a fluid simulation (not drawn).   python3 blender/firesim.py rocket|car [scale] -> out/mw/fire_NAME/NNNN.npz, one per video frame
# Gas on a staggered grid: burning fuel makes hot gas that takes up more room (a divergence source), hot gas floats, eddies carry everything (MacCormack),
# soot forms where fuel burns, and the gas cools by radiating (fast where thin, slowly deep inside), so the outside goes dark first and hot gas shows through the cracks.
import sys, os, math, time; os.chdir('/home/user/what-if-shorts'); import numpy as np, scipy.fft as F, scipy.ndimage as ND; from numba import njit, prange
FPS = 30
if 'rocket' in sys.argv: FPS = 50      # shown at 60 % speed
@njit(fastmath=True, inline='always')
def tri(a, x, y, z):
    nx, ny, nz = a.shape; x = min(max(x, 0.), nx - 1.001); y = min(max(y, 0.), ny - 1.001); z = min(max(z, 0.), nz - 1.001); i, j, k = int(x), int(y), int(z); f, g, h = x - i, y - j, z - k
    return (((a[i, j, k] * (1 - h) + a[i, j, k + 1] * h) * (1 - g) + (a[i, j + 1, k] * (1 - h) + a[i, j + 1, k + 1] * h) * g) * (1 - f) + ((a[i + 1, j, k] * (1 - h) + a[i + 1, j, k + 1] * h) * (1 - g) + (a[i + 1, j + 1, k] * (1 - h) + a[i + 1, j + 1, k + 1] * h) * g) * f)
@njit(fastmath=True, parallel=True)
def adv(a, u, v, w, c, ox, oy, oz, out):      # values of a (whose nodes sit at +o cells from cell centres) moved with the flow; c = dt / h
    nx, ny, nz = a.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                x, y, z = i + ox, j + oy, k + oz; p = tri(u, x + .5, y, z); q = tri(v, x, y + .5, z); r = tri(w, x, y, z + .5); mx, my, mz = x - .5 * c * p, y - .5 * c * q, z - .5 * c * r; p = tri(u, mx + .5, my, mz); q = tri(v, mx, my + .5, mz); r = tri(w, mx, my, mz + .5); out[i, j, k] = tri(a, x - c * p - ox, y - c * q - oy, z - c * r - oz)
@njit(fastmath=True, parallel=True)
def corr(a, f, b, u, v, w, c, ox, oy, oz, out):   # MacCormack correction, limited to the values around the starting point
    nx, ny, nz = a.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                x, y, z = i + ox, j + oy, k + oz; p = tri(u, x + .5, y, z); q = tri(v, x, y + .5, z); r = tri(w, x, y, z + .5); X = min(max(x - c * p - ox, 0.), nx - 1.001); Y = min(max(y - c * q - oy, 0.), ny - 1.001); Z = min(max(z - c * r - oz, 0.), nz - 1.001); I, J, K = int(X), int(Y), int(Z); lo = 1e30; hi = -1e30
                for A in range(2):
                    for B in range(2):
                        for C in range(2): e = a[I + A, J + B, K + C]; lo = min(lo, e); hi = max(hi, e)
                e = f[i, j, k] + .5 * (a[i, j, k] - b[i, j, k]); out[i, j, k] = e if lo <= e <= hi else f[i, j, k]
@njit(fastmath=True, parallel=True)
def ease(a, S, dt, q, out):     # expanding gas magnifies the grid's own steps: smooth exactly as fast as it expands (q), plus a trace everywhere
    nx, ny, nz = a.shape; out[:] = a
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            for k in range(1, nz - 1):
                m = min(.15, q * S[i, j, k] * dt + .004); out[i, j, k] = a[i, j, k] + m * (a[i + 1, j, k] + a[i - 1, j, k] + a[i, j + 1, k] + a[i, j - 1, k] + a[i, j, k + 1] + a[i, j, k - 1] - 6 * a[i, j, k])
@njit(fastmath=True, parallel=True)
def forces(u, v, w, T, soot, dt, h, eps):     # buoyancy + vorticity confinement (gives back the small eddies the grid smears out)
    nx, ny, nz = T.shape; W = np.zeros((nx, ny, nz, 3), np.float32); m = np.zeros((nx, ny, nz), np.float32)
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            for k in range(1, nz - 1):
                a = ((w[i, j + 1, k] + w[i, j + 1, k + 1] - w[i, j - 1, k] - w[i, j - 1, k + 1]) - (v[i, j, k + 1] + v[i, j + 1, k + 1] - v[i, j, k - 1] - v[i, j + 1, k - 1])) / (4 * h); b = ((u[i, j, k + 1] + u[i + 1, j, k + 1] - u[i, j, k - 1] - u[i + 1, j, k - 1]) - (w[i + 1, j, k] + w[i + 1, j, k + 1] - w[i - 1, j, k] - w[i - 1, j, k + 1])) / (4 * h); c = ((v[i + 1, j, k] + v[i + 1, j + 1, k] - v[i - 1, j, k] - v[i - 1, j + 1, k]) - (u[i, j + 1, k] + u[i + 1, j + 1, k] - u[i, j - 1, k] - u[i + 1, j - 1, k])) / (4 * h); W[i, j, k, 0] = a; W[i, j, k, 1] = b; W[i, j, k, 2] = c; m[i, j, k] = math.sqrt(a * a + b * b + c * c)
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            for k in range(1, nz - 1):
                w[i, j, k] += dt * 9.81 * (1 - 290. / (.5 * (T[i, j, k] + T[i, j, k - 1])))
                if m[i, j, k] < 1e-3 or soot[i, j, k] < 1e-3: continue
                a, b, c = m[i + 1, j, k] - m[i - 1, j, k], m[i, j + 1, k] - m[i, j - 1, k], m[i, j, k + 1] - m[i, j, k - 1]; q = 1 / (math.sqrt(a * a + b * b + c * c) + 1e-6); a *= q; b *= q; c *= q; s = eps * h * dt; X, Y, Z = W[i, j, k]; u[i, j, k] += s * (b * Z - c * Y); v[i, j, k] += s * (c * X - a * Z); w[i, j, k] += s * (a * Y - b * X)
@njit(fastmath=True, parallel=True)
def div_(u, v, w, S, h, d):
    nx, ny, nz = S.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): d[i, j, k] = ((u[i + 1, j, k] if i + 1 < nx else u[i, j, k]) - u[i, j, k] + (v[i, j + 1, k] if j + 1 < ny else v[i, j, k]) - v[i, j, k] + (w[i, j, k + 1] if k + 1 < nz else w[i, j, k]) - w[i, j, k]) * h - S[i, j, k] * h * h
@njit(fastmath=True, parallel=True)
def grad_(u, v, w, p, h):
    nx, ny, nz = p.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): c = p[i, j, k]; u[i, j, k] -= (c - (p[i - 1, j, k] if i else -c)) / h; v[i, j, k] -= (c - (p[i, j - 1, k] if j else -c)) / h; w[i, j, k] = w[i, j, k] - (c - p[i, j, k - 1]) / h if k else 0.
@njit(fastmath=True, parallel=True)
def burn(T, fu, so, S, thin, n, dt, tau, E, Tb, cool, sy, h):     # chemistry and cooling
    nx, ny, nz = T.shape; tot = np.zeros(nx)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                f = fu[i, j, k]; S[i, j, k] = 0.; t = T[i, j, k]
                if f > 1e-4 and t > 650.: r = min(f, f * dt / tau * n[i, j, k]); fu[i, j, k] = f - r; S[i, j, k] = E * r / dt; t += (Tb * (.66 + .36 * min(n[i, j, k], 1.5)) - t) * min(1., 5. * r / (r + .03)) * min(1., 9. * r + .02); so[i, j, k] += r * sy
                so[i, j, k] *= math.exp(-dt * S[i, j, k] * .55); q = t / 2000.; t -= dt * cool * 2000. * q ** 4 * (.10 + 1.5 * math.exp(-thin[i, j, k])); T[i, j, k] = max(t, 290.); tot[i] += S[i, j, k] * h ** 3
    return tot.sum()
class Sim:
    def __init__(s, lo, hi, h, kap):
        s.h, s.lo = h, np.array(lo, float); s.n = [F.next_fast_len(int(round((b - a) / h))) for a, b in zip(lo, hi)]; z = lambda: np.zeros(s.n, 'f4'); s.u, s.v, s.w, s.fu, s.so, s.S, s.b1, s.b2, s.b3 = [z() for _ in range(9)]; s.T = z() + 290; s.kap = kap; s.solid = None; s.t = 0.; s.dr = 1.; e = [2 - 2 * np.cos(np.pi * (np.arange(n) + (1 if a < 2 else .5)) / n) for a, n in enumerate(s.n)]; s.L = -1 / (e[0][:, None, None] + e[1][None, :, None] + e[2][None, None]).astype('f4'); s.X = np.meshgrid(*[np.float32(s.lo[a] + (np.arange(n) + .5) * h) for a, n in enumerate(s.n)], indexing='ij', sparse=True)
    def noise(s, size, seed, oc=4):
        if not hasattr(s, 'K'): s.K = np.sqrt(np.fft.fftfreq(s.n[0], s.h)[:, None, None] ** 2 + np.fft.fftfreq(s.n[1], s.h)[None, :, None] ** 2 + np.fft.rfftfreq(s.n[2], s.h)[None, None] ** 2).astype('f4')
        w = F.rfftn(np.random.default_rng(seed).standard_normal(s.n, 'f4'), workers=4); r = 0      # the same in every direction, so no pattern along the grid
        for o in range(oc): k0 = 2 ** o / size / 1.6; q = F.irfftn(w * np.exp(-((s.K - k0) / (k0 * .4)) ** 2), s.n, workers=4); r = r + q / q.std() * .6 ** o
        return (r / r.std()).astype('f4')
    def project(s):
        for it in range(4 if s.solid is not None else 1):
            if s.solid is not None: s.wall()
            div_(s.u, s.v, s.w, s.S, s.h, s.b1); p = s.b1
            p = F.dct(F.dst(F.dst(p, 2, axis=0, workers=4), 2, axis=1, workers=4), 4, axis=2, workers=4); p *= s.L; p = F.idst(F.idst(F.idct(p, 4, axis=2, workers=4), 2, axis=1, workers=4), 2, axis=0, workers=4); grad_(s.u, s.v, s.w, p.astype('f4'), s.h)
        if s.solid is not None: s.wall()
    def wall(s): q = s.solid; s.u[q | np.roll(q, 1, 0)] = 0; s.v[q | np.roll(q, 1, 1)] = 0; s.w[q | np.roll(q, 1, 2)] = 0
    def stir(s, dt, size, amp):      # eddies stirred up by the uneven burning: random swirls, only where fuel burns, new ones all the time
        if not hasattr(s, 'P'): s.P = [[s.noise(size / 2 ** o, 50 + 9 * o + a, 2) for a in range(3)] for o in range(2)]; s.g = np.random.default_rng(77)
        m = np.minimum(1, s.fu * 6) + .25 * np.minimum(1, s.so * 2) * (s.T > 900)
        for o in range(2):
            j = [tuple(int(q) for q in s.t * np.array([[23, -17, 31], [-29, 19, 13], [11, 37, -23]][a]) * s.dr / s.h * (1 + o)) for a in range(3)]; A, B, C = [np.roll(s.P[o][a], j[a], (0, 1, 2)) for a in range(3)]; d = lambda f, ax: (np.roll(f, -1, ax) - np.roll(f, 1, ax)) * (size / 2 ** o / s.h * .12); k = amp * dt * m * (1, .75)[o]; s.u += k * (d(C, 1) - d(B, 2)); s.v += k * (d(A, 2) - d(C, 0)); s.w += k * (d(B, 0) - d(A, 1))
    def step(s, dt, tau, E, Tb, cool, sy, eps, size, amp):
        s.t += dt; ('s' in os.environ.get('TEST', '')) or s.stir(dt, size, amp); c = dt / s.h; O = dict(u=(-.5, 0, 0), v=(0, -.5, 0), w=(0, 0, -.5), T=(0, 0, 0), fu=(0, 0, 0), so=(0, 0, 0)); new = {}
        TEST = os.environ.get('TEST', '')
        for k, o in O.items():
            a = getattr(s, k); adv(a, s.u, s.v, s.w, c, *o, s.b1)
            if 'v' in TEST and k in 'uvw': new[k] = s.b1.copy(); continue
            adv(s.b1, s.u, s.v, s.w, -c, *o, s.b2); q = np.empty_like(a); corr(a, s.b1, s.b2, s.u, s.v, s.w, c, *o, q); new[k] = q
        for k in O: q = np.empty_like(s.T); ease(new[k], s.S, dt, .6, q); setattr(s, k, q)
        thin = ND.zoom(ND.gaussian_filter(s.so[::2, ::2, ::2], 1.4), [n / len(range(0, n, 2)) for n in s.n], order=1, grid_mode=True, mode='nearest') * s.kap * 9 * s.h * .5; q = burn(s.T, s.fu, s.so, s.S, thin, s.N, dt, tau, E, Tb, cool, sy, s.h); forces(s.u, s.v, s.w, s.T, s.so, dt, s.h, 0. if 'c' in os.environ.get('TEST', '') else eps); s.project(); return q
    def save(s, fn):
        m = s.so > .004; b = [np.flatnonzero(m.any(axis=tuple(j for j in range(3) if j != a))) for a in range(3)]; q = tuple(slice(max(0, i[0] - 2), i[-1] + 3) for i in b); np.savez(fn, T=s.T[q].astype('f2'), so=s.so[q].astype('f2'), lo=s.lo + [i.start * s.h for i in q], h=s.h)
def rocket(sc=1.):      # ~500 t of kerosene and liquid oxygen, spilled from the middle of a 70 m rocket and lit
    h = 1.4 / sc; s = Sim((-180, -165, 0), (142, 165, 385), h, .30); X, Y, Z = s.X; X = X + 19.5; n, m = s.noise(26, 1), s.noise(11, 2); r = np.sqrt(X * X + Y * Y); zc = np.clip(Z, 16, 58); d = np.sqrt(r * r + (Z - zc) ** 2); R = 13 + 4.0 * n + 1.8 * m; s.fu = np.clip((R - d) / 3, 0, 1).astype('f4'); s.T += 1500 * s.fu; s.so = s.fu * .25; s.N = np.clip(1 + .7 * s.noise(17, 3), .12, 3).astype('f4'); q = (34 + 16 * n) * np.clip(1.5 - d / 30, 0, 1) / np.maximum(d, 3) * np.clip(d / 10, 0, 1); s.u = (q * X).astype('f4'); s.v = (q * Y).astype('f4'); s.w = (q * (Z - zc) + 6 * s.fu).astype('f4'); return s, dict(tau=float(os.environ.get('TAU', .80)), E=float(os.environ.get('EX', 7.4)), Tb=2150., cool=float(os.environ.get('COOL', .025)), sy=1.5, eps=.12, size=30., amp=60.), 134, 1
def car(sc=1.):        # petrol vapour and spray from the tank, inside an oven that is open at the front
    h = .065 / sc; S_ = 8.5; s = Sim((-6.6, -11.5, 0), (5.6, 3.6, 13), h, 5.); X, Y, Z = s.X; W_, H_, D_ = S_, S_ * .58, S_ * .72; th = max(S_ * .025, 2 * h); cw = W_ * .74; x0 = -W_ / 2; ox = (X > x0) & (X < W_ / 2) & (Y > -D_ / 2) & (Y < D_ / 2) & (Z < H_); cav = (X > x0 + th) & (X < x0 + cw) & (Y < D_ / 2 - th) & (Z > th) & (Z < H_ - th); s.solid = ox & ~cav
    n, m = s.noise(1.5, 1), s.noise(.6, 2); c = (PX(S_, .3), -.2, 1.3); a, b, e = X - c[0], Y - c[1], Z - c[2]; d = np.sqrt(a * a * .5 + b * b + e * e); s.fu = (np.clip((1.05 + .30 * n + .12 * m - d) / .2, 0, 1) * ~s.solid).astype('f4'); s.T += 1500 * s.fu; s.so = s.fu * .25; s.dr = .06; s.N = np.clip(1 + .7 * s.noise(.9, 3), .12, 3).astype('f4'); q = 5 * np.clip(1.4 - d / 2, 0, 1); s.u = (q * a).astype('f4'); s.v = (q * b).astype('f4'); s.w = (q * e).astype('f4'); return s, dict(tau=.24, E=3.9, Tb=2150., cool=.55, sy=1.3, eps=.12, size=1.7, amp=24.), 101, 3
def ball(sc=1.):       # a burst fuel tank in the open: a flattened cloud of fuel and vapour thrown out from 1 m up. Scaled to any size with Froude's rule (lengths x s, times x sqrt s)
    h = .12 / sc; s = Sim((-10.5, -10.5, 0), (10.5, 10.5, 19), h, 5.); X, Y, Z = s.X; s.solid = np.zeros(np.broadcast_shapes(X.shape, Y.shape, Z.shape), bool); n, m = s.noise(1.5, 1), s.noise(.6, 2); d = np.sqrt(X * X * .7 + Y * Y + (Z - 1.) ** 2 * 1.3); s.fu = np.clip((1.35 + .42 * n + .2 * m - d) / .25, 0, 1).astype('f4'); s.T += 1500 * s.fu; s.so = s.fu * .25; s.dr = .06; s.N = np.clip(1 + .7 * s.noise(.9, 3), .12, 3).astype('f4'); q = 6 * np.clip(1.5 - d / 2, 0, 1) * (1 + .5 * n); s.u = (q * X).astype('f4'); s.v = (q * Y).astype('f4'); s.w = (q * np.maximum(Z - .3, 0)).astype('f4'); return s, dict(tau=.24, E=3.9, Tb=2150., cool=.55, sy=1.3, eps=.12, size=1.7, amp=24.), 90, 3
PX = lambda S, dx=0: -.13 * S + dx
if __name__ == '__main__':
    name = sys.argv[1]; sc = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; out = os.environ.get('OUT', f'out/mw/fire_{name}'); os.makedirs(out, exist_ok=True); s, P, nf, sub = globals()[name](sc); s.project(); print(s.n, np.prod(s.n) / 1e6, 'M cells', flush=True)
    for f in range(int(os.environ.get('NF', nf))):
        t0 = time.time(); s.save(f'{out}/{f:04d}.npz')
        for _ in range(sub): q = s.step(1 / FPS / sub, **P)
        if f % 10 == 0 or f == nf - 1:
            hot = s.T > 1000; vm = np.sqrt(s.u ** 2 + s.v ** 2 + s.w ** 2).max(); V = hot.sum() * s.h ** 3; print(f, 't', round((f + 1) / FPS, 2), 'fuel', round(float(s.fu.sum() * s.h ** 3), 1), 'hot m3', round(V, 1), 'R', round((V * .75 / math.pi) ** (1 / 3), 2), 'soot R', round(((s.so > .02).sum() * s.h ** 3 * .75 / math.pi) ** (1 / 3), 2), 'top', round(float(s.lo[2] + np.flatnonzero((s.so > .02).any((0, 1))).max() * s.h), 1), 'vmax', round(float(vm), 1), 'Tmax', round(float(s.T.max())), round(time.time() - t0, 1), 's', flush=True)
