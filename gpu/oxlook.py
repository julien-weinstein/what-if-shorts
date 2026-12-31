"""How the camera sees the fire of gpu/oxfire.py (long-form #17).
What was wrong with earlier fire: it was painted evenly orange into a picture exposed for daylight. In real footage (NIST room fires, house fires, bomb tests) fire is far brighter than everything round it:
the hot parts burn out to yellow-white, only the thin or cooler parts stay orange, the lens spreads a glow, and the camera closes down until the surroundings are nearly black.
So: view() gives light in real proportions (black-body red : green : blue at the gas's own temperature), expo() closes the lens, film() lets each colour fill up by itself."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, cv2, scipy.ndimage as ND; from numba import njit, prange; import fireview as V; from firesim import tri; from kview import per
def thread(n=96, seed=4):      # ridged noise at five sizes: drawn out by the flow it becomes threads and sheets
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; K = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None] ** 2); o = 0
    for i, k in enumerate((3., 6., 12., 24.)): q = np.fft.ifftn(np.fft.fftn(r.normal(size=(n,) * 3)) * np.exp(-((K - k) / (k * .38)) ** 2)).real; q /= q.std(); o = o + (1 - 1.35 * np.abs(q)) * .62 ** i
    o = (o - o.mean()) / o.std(); return np.clip(o, -2.4, 2.4).astype('f4')
TILE = thread(); TT = np.arange(0, 9001, 10.); c2 = 1.4388e-2
def ramp():      # light of soot at each temperature, red = 1 at 1,700 K
    L = np.array([612e-9, 545e-9, 462e-9]); T = np.maximum(TT, 400)[:, None]; w = L ** -5 / (np.exp(c2 / (L * T)) - 1); r = (L ** -5 / (np.exp(c2 / (L * 1700.)) - 1))[0]; wb = L ** -5 / (np.exp(c2 / (L * 5200.)) - 1); return (w / r / (wb / wb[0]) * np.array([1, .80, .42])).astype('f4')      # film and soot take a little more of the green and blue; set beside NIST and house-fire footage
BB = ramp()
@njit(fastmath=True, parallel=True)
def march(T, so, sh, gl, d0, d1, wt, cyc, ti, L, aT, aS, e0, k, h, lo, E, R, W, H, dep, bb, sun, sky, alb, jit, tmax, stp, cold, dg, dlo, dh, dk, dcol, gp, gc, ds, out, al):
    mx, my, mz = dg.shape; dust = dk > 0.
    nx, ny, nz = T.shape; n = ti.shape[0]
    for py in prange(H):
        for px in range(W):
            x0, y0, z0 = R[py, px]; t0, t1 = 0., dep[py, px]
            for a, (o, d, m) in enumerate(((E[0], x0, nx), (E[1], y0, ny), (E[2], z0, nz))):
                q = 1 / (d if abs(d) > 1e-9 else 1e-9); a0 = (lo[a] - o) * q; a1 = (lo[a] + m * h - o) * q; t0 = max(t0, min(a0, a1)); t1 = min(t1, max(a0, a1))
            f0, f1 = t0, t1; J_ = jit[py % 64, px % 64]
            if dust:      # the dust of the simulated city may reach much further than the fire
                t0, t1 = 0., dep[py, px]
                for a, (o, d, m) in enumerate(((E[0], x0, mx), (E[1], y0, my), (E[2], z0, mz))): q = 1 / (d if abs(d) > 1e-9 else 1e-9); a0 = (dlo[a] - o) * q; a1 = (dlo[a] + m * dh - o) * q; t0 = max(t0, min(a0, a1)); t1 = min(t1, max(a0, a1))
                if f1 > f0: t0, t1 = min(t0, f0), max(t1, f1)
            if t1 <= t0: continue
            tr = 1.; r = g = b = 0.; st = h * stp; t = t0 + (dh * ds if dust and (t0 < f0 or f1 <= f0) else st) * J_
            while t < t1 and tr > .004:
                X, Y, Z = E[0] + x0 * t, E[1] + y0 * t, E[2] + z0 * t; inside = f1 > f0 and f0 <= t <= f1; ste = st if inside else (min(dh * ds, f0 - t + 1e-3) if t < f0 and f1 > f0 else dh * ds)
                if dust:
                    s = tri(dg, (X - dlo[0]) / dh - .5, (Y - dlo[1]) / dh - .5, (Z - dlo[2]) / dh - .5) * dk
                    if s > 1e-6:
                        e = n / (dh * 9.); N = per(ti, X * e, Y * e, Z * e) * .6 + per(ti, X * e * 2.7, Y * e * 2.7, Z * e * 2.7) * .4; s *= max(.1, 1 + .8 * N); a = 1 - math.exp(-s * ste); w = tr * a; q = gp / ((X - gc[0]) ** 2 + (Y - gc[1]) ** 2 + (Z - gc[2]) ** 2 + gc[3] * gc[3]); r += w * dcol[0] * (sun[0] * .55 + sky[0] + q); g += w * dcol[1] * (sun[1] * .55 + sky[1] + q * .62); b += w * dcol[2] * (sun[2] * .55 + sky[2] + q * .28); tr *= 1 - a
                if not inside: t += ste; continue
                x, y, z = (X - lo[0]) / h - .5, (Y - lo[1]) / h - .5, (Z - lo[2]) / h - .5; s = tri(so, x, y, z)
                if s > .002:
                    u, v, w = x * .5 - .25, y * .5 - .25, z * .5 - .25; N = 0.; e = n / L
                    for c in range(2):
                        D = d0 if c == 0 else d1; q = wt if c == 0 else 1 - wt
                        if q < .02: continue
                        A, B, C = X + tri(D[0], u, v, w) + cyc[c] * 17.3, Y + tri(D[1], u, v, w) + cyc[c] * 7.1, Z + tri(D[2], u, v, w) - cyc[c] * 11.9; N += q * (per(ti, A * e, B * e, C * e) * .62 + per(ti, A * e * 2.7 + 31, B * e * 2.7, C * e * 2.7) * .42)
                    N *= 1 / math.sqrt(wt * wt + (1 - wt) * (1 - wt)); q = min(1., max(0., (s * (1 + aS * N) - e0) / (1.5 * e0))); s = s * q * q * (3 - 2 * q) * max(.12, 1 + aS * N)
                    if cold < 1.: s *= cold + (1 - cold) * min(1., max(0., (tri(T, x, y, z) - 650.) / 550.))      # smoke that has cooled is thinned out by fresh air
                    if s > .001:
                        a = 1 - math.exp(-s * k * st); q = min(max(tri(T, x, y, z) * (1 + aT * (N - .15)), 0.), tmax) / 10; i = int(q); f = q - i; v = tri(sh, u, v, w); G = tri(gl, x * .25 - .4, y * .25 - .4, z * .25 - .4); w = tr * a
                        r += w * (bb[i, 0] * (1 - f) + bb[i + 1, 0] * f + alb * (sun[0] * v + sky[0] + G)); g += w * (bb[i, 1] * (1 - f) + bb[i + 1, 1] * f + alb * (sun[1] * v + sky[1] + G * .30)); b += w * (bb[i, 2] * (1 - f) + bb[i + 1, 2] * f + alb * (sun[2] * v + sky[2] + G * .05)); tr *= 1 - a
                t += st if s > .002 else h * 1.2
            out[py, px, 0] = r; out[py, px, 1] = g; out[py, px, 2] = b; al[py, px] = 1 - tr
def rays(eye, tgt, hfov, W, H):
    eye, tgt = np.asarray(eye, float), np.asarray(tgt, float); f = tgt - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); q = math.tan(math.radians(hfov / 2)); y, x = np.mgrid[0:H, 0:W]; R = f + (2 * (x + .5) / W - 1)[..., None] * q * r + ((1 - 2 * (y + .5) / H) * q * H / W)[..., None] * u; ln = np.linalg.norm(R, axis=2, keepdims=True); return eye, (R / ln).astype('f4'), ln[..., 0]
def load(fn): Z = np.load(fn); return {k: (Z[k].astype('f4') if Z[k].ndim > 2 else Z[k]) for k in Z.files}
def view(q, eye, tgt, hfov, W, H, k, dep=None, sund=(0, 0, 1), sun=(0, 0, 0), sky=(0, 0, 0), alb=.10, L=1.2, aT=.10, aS=.55, e0=.03, tmax=3200., gself=.5, stp=.5, cold=1., dust=None):      # dust: (density, corner, cell, strength, colour, glow strength, (x, y, z, radius) of the light)
    dg, dlo, dh, dk, dcol, gp, gc = dust if dust is not None else (np.zeros((2, 2, 2), 'f4'), (0, 0, 0), 1., 0., (.4, .36, .3), 0., (0, 0, 0, 1))
   
    T, so, h = q['T'], q['so'], float(q['h']); E, R, ln = rays(eye, tgt, hfov, W, H); s = np.array(sund, float); s /= np.linalg.norm(s); sh = np.zeros([max(2, n // 2) for n in so.shape], 'f4')
    if max(sun) > 0: V.shade(so, k, h, *s, sh)
    e = np.interp(T[::4, ::4, ::4], TT, BB[:, 0]).astype('f4') * np.minimum(1, so[::4, ::4, ::4] * k * h * 4); gl = ((ND.gaussian_filter(e, 1.5) * .5 + ND.gaussian_filter(e, 5) * .8) * gself).astype('f4'); D = np.full((H, W), 1e9, 'f4') if dep is None else (dep * ln).astype('f4'); out, al = np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4')
    march(T, so, sh, gl, q['d0'], q['d1'], float(q['wt']), q['cyc'].astype('f8'), TILE, L, aT, aS, e0, k, h, q['lo'].astype('f8'), E, R, W, H, D, BB, np.array(sun, 'f4'), np.array(sky, 'f4'), alb, V.JIT, tmax, stp, cold, dg, np.asarray(dlo, 'f8'), float(dh), float(dk), np.asarray(dcol, 'f8'), float(gp), np.asarray(gc, 'f8'), .7, out, al); return out, al
def bloom(x, a=.05, b=.06, c=.03):      # light spread in the lens and the film: grows with how far a part is burnt out
    H, W = x.shape[:2]; s = W / 1920; q = cv2.resize(np.minimum(x, 60), (W // 4, H // 4), interpolation=cv2.INTER_AREA); o = 0
    for w, r in ((a, 3), (b, 14), (c, 55)): o = o + w * cv2.GaussianBlur(q, (0, 0), r * s)
    return x + cv2.resize(o, (W, H)) * np.float32([1, .82, .62])
def film(x): x = np.maximum(x, 0); x = x * .9; return np.clip(1 - np.exp(-x * (1 + .25 * x) / (1 + .12 * x)), 0, 1) ** (1 / 2.2)
