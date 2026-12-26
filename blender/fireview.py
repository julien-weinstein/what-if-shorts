# Ray-marcher for the simulated fire: glowing gas (black-body colours) behind and inside soot that the Sun and sky light and that shades itself.
import numpy as np, math, scipy.ndimage as ND; from numba import njit, prange
from firesim import tri
_T = np.arange(0, 3001, 10.); _c2 = 1.4388e-2
def _bb(T): L = np.array([610e-9, 545e-9, 460e-9]); T = np.maximum(T, 300)[:, None]; w = L ** -5 / (np.exp(_c2 / (L * T)) - 1); r = (L ** -5 / (np.exp(_c2 / (L * 1900.)) - 1)); return (w / r[0] * np.array([1, .66, .36]) * np.minimum(1, (T / 1900) ** np.array([0, 1.2, 2.]))).astype('f4')
BB = _bb(_T)       # red channel = 1 at 1,900 K
@njit(fastmath=True, parallel=True)
def shade(so, k, h, sx, sy, sz, out):      # how much sunlight reaches each (coarse) cell
    nx, ny, nz = out.shape; Nx, Ny, Nz = so.shape
    for i in prange(nx):
        for j in range(ny):
            for l in range(nz):
                x, y, z = i * 2 + .5, j * 2 + .5, l * 2 + .5; t = 0.
                for m in range(90):
                    x += sx * 2.5; y += sy * 2.5; z += sz * 2.5
                    if x < 0 or y < 0 or z < 0 or x > Nx - 1 or y > Ny - 1 or z > Nz - 1 or t > 6: break
                    t += so[int(x), int(y), int(z)] * k * h * 2.5
                out[i, j, l] = math.exp(-t)
@njit(fastmath=True, parallel=True)
def march(T, so, sh, gl, k, h, lo, E, R, W, H, dep, bb, sun, sky, alb, gain, jit, out, al):
    nx, ny, nz = T.shape
    for py in prange(H):
        for px in range(W):
            d0, d1, d2 = R[py, px]; t0, t1 = 0., dep[py, px]
            for a, (o, d, n) in enumerate(((E[0], d0, nx), (E[1], d1, ny), (E[2], d2, nz))):
                q = 1 / (d if abs(d) > 1e-9 else 1e-9); a0 = (lo[a] - o) * q; a1 = (lo[a] + n * h - o) * q; t0 = max(t0, min(a0, a1)); t1 = min(t1, max(a0, a1))
            if t1 <= t0: continue
            tr = 1.; r = g = b = 0.; st = h * .7; t = t0 + st * jit[py % 64, px % 64]
            while t < t1 and tr > .004:
                x, y, z = (E[0] + d0 * t - lo[0]) / h - .5, (E[1] + d1 * t - lo[1]) / h - .5, (E[2] + d2 * t - lo[2]) / h - .5; s = tri(so, x, y, z)
                if s > .003:
                    a = 1 - math.exp(-s * k * st); q = min(tri(T, x, y, z), 2990.) / 10; i = int(q); f = q - i; v = tri(sh, x * .5 - .25, y * .5 - .25, z * .5 - .25); G = tri(gl, x * .25 - .4, y * .25 - .4, z * .25 - .4); w = tr * a
                    r += w * (gain * (bb[i, 0] * (1 - f) + bb[i + 1, 0] * f) + alb * (sun[0] * v + sky[0] + G)); g += w * (gain * (bb[i, 1] * (1 - f) + bb[i + 1, 1] * f) + alb * (sun[1] * v + sky[1] + G * .42)); b += w * (gain * (bb[i, 2] * (1 - f) + bb[i + 1, 2] * f) + alb * (sun[2] * v + sky[2] + G * .10)); tr *= 1 - a
                t += st if s > .003 else h * 1.4
            out[py, px, 0] = r; out[py, px, 1] = g; out[py, px, 2] = b; al[py, px] = 1 - tr
@njit(fastmath=True, parallel=True)
def cast(so, k, h, lo, E, R, D, s, out):      # shadow of the smoke on whatever the pixel shows
    H, W = D.shape; nx, ny, nz = so.shape; st = 2.5
    for py in prange(H // 4):
        for px in range(W // 4):
            d = D[py * 4 + 2, px * 4 + 2]; v = 1.
            if d < 5000:
                x, y, z = [(E[a] + R[py * 4 + 2, px * 4 + 2, a] * d - lo[a]) / h - .5 for a in range(3)]; t = 0.
                for m in range(260):
                    x += s[0] * st; y += s[1] * st; z += s[2] * st
                    if z > nz - 1 or t > 5: break
                    if 0 <= x < nx - 1 and 0 <= y < ny - 1 and z >= 0: t += so[int(x), int(y), int(z)] * k * h * st
                v = math.exp(-t)
            out[py * 4:py * 4 + 4, px * 4:px * 4 + 4] = v
SUN = (-.464, -.687, .559)      # same as the Blender sky (elevation 34, rotation 214)
JIT = np.random.default_rng(0).random((64, 64)).astype('f4')
def view(fn, eye, tgt, vfov, W, H, k, dep=None, gain=1.35, sund=SUN, sun=(1.9, 1.75, 1.5), sky=(.28, .36, .48), alb=.075):
    Z = np.load(fn); T, so = Z['T'].astype('f4'), Z['so'].astype('f4'); h = float(Z['h']); eye, tgt = np.asarray(eye, float), np.asarray(tgt, float); f = tgt - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); q = math.tan(math.radians(vfov / 2)); y, x = np.mgrid[0:H, 0:W]; X, Y = (2 * (x + .5) / W - 1) * q * W / H, (1 - 2 * (y + .5) / H) * q; R = f + X[..., None] * r + Y[..., None] * u; ln = np.linalg.norm(R, axis=2, keepdims=True); R = (R / ln).astype('f4')
    s = np.array(sund, float); s /= np.linalg.norm(s); sh = np.zeros([max(2, n // 2) for n in so.shape], 'f4'); shade(so, k, h, *s, sh); e = np.interp(T[::4, ::4, ::4], _T, BB[:, 0]).astype('f4') * np.minimum(1, so[::4, ::4, ::4] * k * h * 4) * gain; gl = (ND.gaussian_filter(e, 1.5) * .8 + ND.gaussian_filter(e, 5) * 1.6).astype('f4'); D = np.full((H, W), 1e9, 'f4') if dep is None else (dep * ln[..., 0]).astype('f4')      # dep = distance along the view axis
    out, al = np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4'); march(T, so, sh, gl, k, h, Z['lo'].astype('f8'), eye, R, W, H, D, BB, np.array(sun, 'f4'), np.array(sky, 'f4'), alb, gain, JIT, out, al); cs = np.ones((H, W), 'f4')
    if dep is not None: cast(so, k, h, Z['lo'].astype('f8'), eye, R, D, s, cs)
    return out, al, cs
def film(L):     # like a camera: each colour fills up by itself, so the hottest fire turns yellow and cooler fire stays deep orange
    return 1 - np.exp(-np.maximum(L, 0))
