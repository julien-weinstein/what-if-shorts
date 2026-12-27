# Dust from the simulated wreckage: pieces that are hit or scrape the ground shed dust, which keeps their speed, slows in the air, spreads and settles.   python3 long/train/dust.py NAME  -> out/tn/d/NAME/0000.npz at 15 per second (the format of fireview.view)
import numpy as np, sys, os, math; from scipy.ndimage import map_coordinates, gaussian_filter; os.chdir('/home/user/what-if-shorts')
CFG = dict(car=([-6, -14, 0], [90, 14, 8], .5, .5), jam=([-10, -26, 0], [270, 26, 16], .9, .35), house=([-22, -28, 0], [130, 28, 24], .8, 1.0), jet=([-32, -42, 0], [140, 42, 26], 1., .5), eiffel=([-130, -130, 0], [160, 60, 80], 2.4, .5), eiffel_drop=([-130, -110, 0], [230, 110, 120], 2.6, .8), ship=([-44, -50, 0], [170, 50, 46], 1.1, .22), train2=([-20, -70, 0], [900, 70, 21], 1.7, 1.2), pyr100=([-175, -60, 0], [-30, 60, 70], 1.2, 1.), pyr3000=([-240, -150, 0], [700, 150, 210], 4., 1.))
def splat(D, P, w, lo, h):
    q = (P - lo) / h - .5; i = np.floor(q).astype(int); f = q - i; n = D.shape
    ok = ((i >= 0) & (i < np.array(n) - 1)).all(1); i, f, w = i[ok], f[ok], w[ok]; st = np.array([n[1] * n[2], n[2], 1]); b = i @ st; F = np.zeros(D.size)
    for a in (0, 1):
        for c in (0, 1):
            for d in (0, 1): F += np.bincount(b + a * st[0] + c * st[1] + d, w * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if c else 1 - f[:, 1]) * (f[:, 2] if d else 1 - f[:, 2]), minlength=D.size)
    D += F.reshape(n).astype('f4')
def save(fn, T, so, lo, h): np.savez_compressed(fn, T=T.astype('f2'), so=so.astype('f2'), lo=lo, h=h)
def main(k):
    lo, hi, h, g = CFG[k]; lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / h).astype(int); X = np.load(f'out/tn/x/{k}.npy', mmap_mode='r'); Z = np.load(f'out/tn/x/{k}_i.npz', allow_pickle=True); fps = float(Z['fps']); s = int(round(fps / 15)); dt = 1 / 15; I = np.flatnonzero(Z['mv']) if 'mv' in Z.files else slice(None); os.makedirs(f'out/tn/d/{k}', exist_ok=True)
    D = np.zeros(n, 'f4'); M = np.zeros((3, *n), 'f4'); G = np.stack(np.meshgrid(*[np.arange(q, dtype='f4') for q in n], indexing='ij')); x0 = np.array(X[0][I], float); v0 = x0 * 0; r = np.random.default_rng(1); N = len(x0); unit = g * 2.2 * (h ** -3) * (12. if k.startswith('pyr') else 40. if k.startswith('eiffel') else 3.2 if k == 'train2' else 1.)
    for f in range(0, (len(X) - 1) // s + 1):
        x1 = np.array(X[f * s][I], float); v = (x1 - x0) / dt; dv = np.linalg.norm(v - v0, axis=1); sp = np.linalg.norm(v, axis=1); e = (np.clip(dv - 2.5, 0, 40) * .022 + (x1[:, 2] < 1.6) * np.clip(sp - 2, 0, 30) * .02) * (sp > .8) * ((x1[:, 2] < 9) if k.startswith('eiffel') else 1); i = np.flatnonzero(e > 0)
        if len(i):
            w = e[i] * unit; u = r.random((len(i), 1)); P = x0[i] + (x1[i] - x0[i]) * u + r.normal(0, h * .5, (len(i), 3)); P[:, 2] = np.maximum(P[:, 2], .3); splat(D, P, w, lo, h); vv = v[i] * .55 + r.normal(0, 1.2, (len(i), 3))
            for c in range(3): splat(M[c], P, w * vv[:, c], lo, h)
        U = M / (D + 2e-3); U = np.clip(U, -45, 45) * dt / h; C = G - U; C[2] = np.maximum(C[2], 0); D = map_coordinates(D, C, order=1, mode='constant'); M = np.stack([map_coordinates(m, C, order=1, mode='constant') for m in M]); D = gaussian_filter(D, .42) * math.exp(-dt / 9); M = np.stack([gaussian_filter(m, .5) for m in M]) * math.exp(-dt / .7)
        save(f'out/tn/d/{k}/{f:04d}.npz', np.where(D > 1e-4, 300, 0), D * (1 + 0), lo, h); x0, v0 = x1, v
    print(k, n, 'frames', f + 1, 'max', D.max())
def big():      # the 36,000 km/h explosion: fine rock flour travels with the blocks but is stopped sooner by the air; the hottest rock glows
    Z = np.load('out/tn/pyrX.npz'); X, V, tt, hot = Z['X'], Z['V'].astype(float), Z['t'], Z['hot'].astype(float); print('hot', np.percentile(hot, [1, 50, 90, 98, 99, 99.9, 100])); os.makedirs('out/tn/d/pyrX', exist_ok=True); r = np.random.default_rng(0); N = len(V); kd = r.lognormal(math.log(.5), .5, N)[:, None]; T1 = tt[-1]; th = np.percentile(hot, 99); hw = np.clip(hot / th, 0, 3) * (hot > th * .5)
    times = np.r_[np.arange(0, .042, .0006), np.geomspace(.042, 22, 170)]; np.save('out/tn/d/pyrX/times.npy', times)
    for j, t in enumerate(times):
        if t <= T1: q = np.interp(t, tt, np.arange(len(tt))); a = min(int(q), len(tt) - 2); P = X[a] * (1 - q + a) + X[a + 1] * (q - a); w = hw * .5; ext = 6
        else: u = t - T1; P = X[-1] + V * ((1 - np.exp(-kd * u)) / kd); P[:, 2] -= np.minimum(4.9 * u * u, 6 * u); P[:, 2] = np.maximum(P[:, 2], .5); w = np.minimum(1, (t / .12)) * np.ones(N); ext = 10
        A = np.percentile(P[::7], [.6, 99.4], axis=0); lo, hi = A[0] - 12 - .1 * (A[1] - A[0]), A[1] + 12 + .1 * (A[1] - A[0]); lo[2] = 0; h = max(((hi - lo).prod() / 1.6e6) ** (1 / 3), 1.5); n = np.ceil((hi - lo) / h).astype(int); D, H = np.zeros(n, 'f4'), np.zeros(n, 'f4'); jit = r.normal(0, 1, P.shape) * (h * .6 + min(t, 6) * 6 * (t > T1)); P = P + jit; P[:, 2] = np.abs(P[:, 2]) + .1; splat(D, P, w * 3.4 / h ** 3, lo, h); splat(H, P, hw * 3.4 / h ** 3, lo, h); D, H = gaussian_filter(D, .9), gaussian_filter(H, .9); T = 300 + 2600 * np.clip(H / (D + 1e-4) * (6 if t > T1 else 1), 0, 1) ** .5 * math.exp(-t / .55); save(f'out/tn/d/pyrX/{j:04d}.npz', T, D * 3.0, lo, h)
    print('pyrX', len(times))
if __name__ == '__main__': big() if sys.argv[1] == 'pyrX' else main(sys.argv[1])
