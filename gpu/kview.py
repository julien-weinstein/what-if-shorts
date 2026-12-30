"""Ray-marcher of blender/fireview.py with fine billows that travel with the simulated gas (see jfire.py: d0, d1 = where the gas came from)."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, math, scipy.ndimage as ND, scipy.fft as F; from numba import njit, prange; import fireview as V; from firesim import tri
def tile(n=96, seed=4):      # creased like a cauliflower: folded noise, the same on opposite sides
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; K = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None] ** 2); o = 0
    for i, k in enumerate((2.6, 5.2, 10.4, 20.8)): q = np.fft.ifftn(np.fft.fftn(r.normal(size=(n,) * 3)) * np.exp(-((K - k) / (k * .35)) ** 2)).real; o = o + np.abs(q / q.std()) * .62 ** i
    o = (o - o.mean()) / o.std(); return np.clip(o, -2.2, 2.2).astype('f4')
TILE = tile()
def ramp_():      # colours matched to NASA's 1984 crash test photographs (EC84-31808, -31809): red creases, orange, yellow-white where it is hottest
    T = V._T; r = np.exp(-17000. * (1 / np.maximum(T, 300) - 1 / 1900.)); q = T / 1900.; return np.stack([r, r * np.minimum(.8, .26 * np.minimum(q, 1.15) ** 3.), r * np.minimum(.5, .045 * np.minimum(q, 1.2) ** 7)], 1).astype('f4')
BB = ramp_()
def colour(I):      # soot lets red through best, so weak glow is deep red-orange and only the brightest gas turns yellow-white; set by eye against the same photographs
    return np.stack([I * 1.9, I * np.minimum(.80, .10 + .26 * I ** .9), I * np.minimum(.36, .001 + .022 * I ** 1.8)], -1).astype('f4')
@njit(fastmath=True, inline='always')
def per(a, x, y, z):
    n = a.shape[0]; x -= n * math.floor(x / n); y -= n * math.floor(y / n); z -= n * math.floor(z / n); i, j, k = int(x) % n, int(y) % n, int(z) % n; f, g, h = x - int(x), y - int(y), z - int(z); I, J, K = (i + 1) % n, (j + 1) % n, (k + 1) % n
    return ((a[i, j, k] * (1 - h) + a[i, j, K] * h) * (1 - g) + (a[i, J, k] * (1 - h) + a[i, J, K] * h) * g) * (1 - f) + ((a[I, j, k] * (1 - h) + a[I, j, K] * h) * (1 - g) + (a[I, J, k] * (1 - h) + a[I, J, K] * h) * g) * f
@njit(fastmath=True, parallel=True)
def march(T, so, du, sh, gl, d0, d1, wt, cyc, ti, L, aT, aS, e0, k, h, lo, E, R, W, H, dep, bb, sun, sky, alb, gain, jit, out, al, em):
    nx, ny, nz = T.shape; n = ti.shape[0]
    for py in prange(H):
        for px in range(W):
            x0, y0, z0 = R[py, px]; t0, t1 = 0., dep[py, px]
            for a, (o, d, m) in enumerate(((E[0], x0, nx), (E[1], y0, ny), (E[2], z0, nz))):
                q = 1 / (d if abs(d) > 1e-9 else 1e-9); a0 = (lo[a] - o) * q; a1 = (lo[a] + m * h - o) * q; t0 = max(t0, min(a0, a1)); t1 = min(t1, max(a0, a1))
            if t1 <= t0: continue
            tr = 1.; r = g = b = 0.; st = h * .45; t = t0 + st * jit[py % 64, px % 64]
            while t < t1 and tr > .006:
                X, Y, Z = E[0] + x0 * t, E[1] + y0 * t, E[2] + z0 * t; x, y, z = (X - lo[0]) / h - .5, (Y - lo[1]) / h - .5, (Z - lo[2]) / h - .5; s = tri(so, x, y, z)
                if s > .003:
                    u, v, w = x * .5, y * .5, z * .5; N = 0.
                    for c in range(2):
                        D = d0 if c == 0 else d1; q = wt if c == 0 else 1 - wt
                        if q < .01: continue
                        A, B, C = X + tri(D[0], u, v, w) + cyc[c] * 17.3, Y + tri(D[1], u, v, w) + cyc[c] * 7.1, Z + tri(D[2], u, v, w) - cyc[c] * 11.9; e = n / L; N += q * (per(ti, A * e, B * e, C * e) * .66 + per(ti, A * e * 3.1 + 31, B * e * 3.1, C * e * 3.1) * .50)
                    q = min(1., max(0., (s * (1 + aS * N) - e0) / (1.2 * e0))); s = s * q * q * (3 - 2 * q)      # a crisp, billowing edge
                    if s > .002:
                        a = 1 - math.exp(-s * k * st); q = min(max(tri(T, x, y, z) * (1 + aT * (N - .25)), 0.), 2990.) / 10; i = int(q); f = q - i; v = tri(sh, x * .5 - .25, y * .5 - .25, z * .5 - .25) * min(1.3, max(.3, 1 + .5 * N)); G = tri(gl, x * .25 - .4, y * .25 - .4, z * .25 - .4); w = tr * a; al_ = alb * max(.0, 1 - 7. * bb[i, 0]) ** 2; ds = tri(du, x * .5 - .25, y * .5 - .25, z * .5 - .25); a0, a1, a2 = al_ * (1 - ds) + ds * .40, al_ * (1 - ds) + ds * .31, al_ * (1 - ds) + ds * .22
                        q = gain * (bb[i, 0] * (1 - f) + bb[i + 1, 0] * f); em[py, px] += w * q; r += w * (a0 * (sun[0] * v + sky[0]) + alb * G); g += w * (a1 * (sun[1] * v + sky[1]) + alb * G * .30); b += w * (a2 * (sun[2] * v + sky[2]) + alb * G * .06); tr *= 1 - a
                t += st if s > .003 else h * 1.3
            out[py, px, 0] = r; out[py, px, 1] = g; out[py, px, 2] = b; al[py, px] = 1 - tr
def view(fn, eye, tgt, vfov, W, H, k, dep, gain, sund=V.SUN, sun=(1.5, 1.35, 1.15), sky=(.20, .25, .33), alb=.05, L=20., aT=.13, aS=.45, e0=.10):
    Z = np.load(fn); T, so = Z['T'].astype('f4'), Z['so'].astype('f4'); h = float(Z['h']); eye, tgt = np.asarray(eye, float), np.asarray(tgt, float); f = tgt - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); q = math.tan(math.radians(vfov / 2)); y, x = np.mgrid[0:H, 0:W]; X, Y = (2 * (x + .5) / W - 1) * q * W / H, (1 - 2 * (y + .5) / H) * q; R = f + X[..., None] * r + Y[..., None] * u; ln = np.linalg.norm(R, axis=2, keepdims=True); R = (R / ln).astype('f4')
    s = np.array(sund, float); s /= np.linalg.norm(s); sh = np.zeros([max(2, n // 2) for n in so.shape], 'f4'); V.shade(so, k, h, *s, sh); e = np.interp(T[::4, ::4, ::4], V._T, BB[:, 0]).astype('f4') * np.minimum(1, so[::4, ::4, ::4] * k * h * 4) * gain; gl = (ND.gaussian_filter(e, 1.5) * .22 + ND.gaussian_filter(e, 5) * .35).astype('f4'); D = (dep * ln[..., 0]).astype('f4'); out, al, em, cs = np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4'), np.zeros((H, W), 'f4'), np.ones((H, W), 'f4')
    du = Z['du'].astype('f4') if 'du' in Z.files else np.zeros((2, 2, 2), 'f4')      # share of the haze that is brown dust and not soot
    march(T, so, du, sh, gl, Z['d0'].astype('f4'), Z['d1'].astype('f4'), float(Z['wt']), Z['cyc'].astype('f8'), TILE, L, aT, aS, e0, k, h, Z['lo'].astype('f8'), eye, R, W, H, D, BB, np.array(sun, 'f4'), np.array(sky, 'f4'), alb, gain, V.JIT, out, al, em); out += colour(em); V.cast(so, k, h, Z['lo'].astype('f8'), eye, R, D, s, cs); return out, al, cs
