"""The front of the wave: a wall of dust, spray or snow torn off the ground, racing at Mach 2, drawn into a finished picture at its true distance.   wall(L, z, eye, tgt, fov, d, F, t, ..) -> picture
Dust starts `lag` metres behind the shock (the ground has to be torn up first) and climbs with distance behind it; the shock itself is a thin bright sheet (air squeezed to 2.7 times its density bends the light)."""
import sys, os, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, cv2; from numba import njit, prange; from kview import per, TILE
J = np.random.default_rng(1).random((64, 64)).astype('f4')
@njit(fastmath=True, inline='always')
def grid(g, lo, h, x, y, z):
    a, b, c = (x - lo[0]) / h - .5, (y - lo[1]) / h - .5, (z - lo[2]) / h - .5
    if a < 0 or b < 0 or a >= g.shape[0] - 1 or b >= g.shape[1] - 1 or c >= g.shape[2] - 1: return 0.
    c = max(c, 0.); i, j, k = int(a), int(b), int(c); e, f, q = a - i, b - j, c - k
    return ((g[i, j, k] * (1 - q) + g[i, j, k + 1] * q) * (1 - f) + (g[i, j + 1, k] * (1 - q) + g[i, j + 1, k + 1] * q) * f) * (1 - e) + ((g[i + 1, j, k] * (1 - q) + g[i + 1, j, k + 1] * q) * (1 - f) + (g[i + 1, j + 1, k] * (1 - q) + g[i + 1, j + 1, k + 1] * q) * f) * e
@njit(fastmath=True, inline='always')
def dens(x, y, z, dx, dy, F, t, um, lag, hk, top, ti, lod, g, lo, h):
    e = body(x, y, z, dx, dy, F, t, um, lag, hk, top, ti, lod)
    if g.shape[0] > 2 and e < .9:
        q = grid(g, lo, h, x, y, z)
        if q > .004: s = x * dx + y * dy - um * .8 * t; c = -x * dy + y * dx; n = per(ti, c / 48., z / 40., s / 60.) * .6 + (per(ti, c / 15., z / 13., s / 19.) * .5 if lod < 60 else 0.); e = min(1., e + max(0., min(.8, q) * (.75 + .9 * n)))
    return e
@njit(fastmath=True, inline='always')
def body(x, y, z, dx, dy, F, t, um, lag, hk, top, ti, lod):
    s = x * dx + y * dy; b = F - s - lag; c = -x * dy + y * dx
    n0 = per(ti, c / 21., z / 21. * .8, (s - um * t * .92) / 34.) if lod < 60 else 0.
    A = (s - um * .80 * t) / 96.; big = per(ti, c / 74. + 7., z / 60., A * .7); b2 = per(ti, c / 260., z / 230. + 3., (s - um * .75 * t) / 330.)
    b += 34. * big + 95. * b2 + 9. * n0
    if b <= 0: return 0.
    h = min(top, hk * (16. + 2.35 * b ** .80)) * (1 + .20 * b2 + .16 * big + .06 * n0); q = (h - z) / (.16 * h + 6.)
    if q <= 0: return 0.
    q = min(1., q); return q * q * (3 - 2 * q) * min(1., b / 26.) * max(.12, .72 + .30 * big + .30 * n0 + .22 * b2)
@njit(fastmath=True, parallel=True, cache=True)
def march(W, H, E, Fw, X, Y, q, dep, d, F, t, um, lag, hk, top, k, S, sun, sky, col, sh, far, ti, J, out, al, G, glo, gh):
    sc = max(1., hk / 1.3)
    for py in prange(H):
        for px in range(W):
            a = (2 * (px + .5) / W - 1) * q * W / H; b = (1 - 2 * (py + .5) / H) * q; x0, y0, z0 = Fw[0] + a * X[0] + b * Y[0], Fw[1] + a * X[1] + b * Y[1], Fw[2] + a * X[2] + b * Y[2]; l = math.sqrt(x0 * x0 + y0 * y0 + z0 * z0); x0 /= l; y0 /= l; z0 /= l
            t0 = 0.; t1 = min(far, dep[py, px] * l); r = E[0] * d[0] + E[1] * d[1] - (F - min(lag, 0. if G.shape[0] > 2 else lag) + (260. if G.shape[0] <= 2 else 10.) ); v = x0 * d[0] + y0 * d[1]
            # the half space behind the front, and the layer up to `top`
            if r > 0:
                if v >= -1e-6: continue
                t0 = max(t0, r / -v)
            elif v > 1e-6: t1 = min(t1, -r / v)
            zt = top * 1.45
            if E[2] > zt:
                if z0 >= -1e-6: continue
                t0 = max(t0, (E[2] - zt) / -z0)
            elif z0 > 1e-6: t1 = min(t1, (zt - E[2]) / z0)
            if t1 <= t0: continue
            tr = 1.; R = G_ = B = 0.; s = t0; st = max(5., .011 * s); s += st * J[py % 64, px % 64]
            while s < t1 and tr > .01:
                st = max(5., .011 * s); x, y, z = E[0] + x0 * s, E[1] + y0 * s, E[2] + z0 * s; e = dens(x, y, z, d[0], d[1], F, t, um, lag, hk, top, ti, st, G, glo, gh)
                if e > .004:
                    o = 0.
                    for j in range(4): u = (14., 42., 100., 210.)[j] * sc; o += dens(x + S[0] * u, y + S[1] * u, z + S[2] * u, d[0], d[1], F, t, um, lag, hk, top, ti, 99., G, glo, gh) * (20., 40., 85., 150.)[j] * sc
                    lt = .82 * math.exp(-o * k * .55) + .18 * math.exp(-o * k * .10); aa = 1 - math.exp(-e * k * st); w = tr * aa; am = min(1., .35 + max(0., z) / 220.); R += w * col[0] * (sun[0] * lt + sky[0] * am); G_ += w * col[1] * (sun[1] * lt + sky[1] * am); B += w * col[2] * (sun[2] * lt + sky[2] * am); tr *= 1 - aa
                s += st
            out[py, px, 0] = R; out[py, px, 1] = G_; out[py, px, 2] = B; al[py, px] = 1 - tr
def basis(e, g): f = np.asarray(g, float) - np.asarray(e, float); f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); return f, r, np.cross(r, f)
VEIL = .5      # strength of the thin shining layer of the front itself; it fades out as the front reaches the camera (it used to vanish in one frame)
GRAIN = float(os.environ.get('GRAIN', 1))      # 1: pieces smeared widely right in front of the camera, whose distance is speckled, get a smooth share of haze
def edges(L, z, O, A, out, al, D):      # rims of things in front of the dust: a smeared or half-covered pixel is part thing, part background, and each part gets its own dust
    H, W = z.shape; h, w = D.shape; r = max(3, int(round(4 * W / 1440))); K = np.ones((2 * r + 1,) * 2, 'u1'); up = lambda a, m=cv2.INTER_LINEAR: cv2.resize(a, (W, H), interpolation=m); L = L.astype('f4'); z = np.maximum(z, 1); lz = np.log(z); lo, hi = cv2.erode(lz, K), cv2.dilate(lz, K); E = hi - lo > .22
    if not E.any(): return L * (1 - al[..., None]) + out
    mid = (lo + hi) / 2; near = (lz < mid) & E; B = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); s1 = 2.6 * W / 1440
    def mean(X, m, s): m = m.astype('f4'); b = B(m, s); return B(X * (m[..., None] if X.ndim == 3 else m), s), b
    # dust in front of the near part and of the far part, from the coarse picture
    k = np.ones((2 * max(2, r // 2 + 1) + 1,) * 2, 'u1'); d = np.log(np.maximum(D, 1)); l0, h0 = cv2.erode(d, k), cv2.dilate(d, k); m0 = (l0 + h0) / 2; nl = d <= m0; R = []
    for m in (nl, ~nl): (a, b), (c, _) = mean(O.astype('f4'), m, 2.2), mean(A.astype('f4'), m, 2.2); b = b + 1e-5; R += [up(a / b[..., None]), up(c / b), up(np.minimum(1, b * 50))]
    on, an, qn, of, af, qf = R; mixw = lambda v, q, d_: v * (q[..., None] if v.ndim == 3 else q) + d_ * (1 - (q[..., None] if v.ndim == 3 else q)); on, an, of, af = mixw(on, qn, out), mixw(an, qn, al), mixw(of, qf, out), mixw(af, qf, al)
    e3 = np.ones((3, 3), 'u1'); far = E & ~near; sf, sn = cv2.erode(far.astype('u1'), e3) > 0, cv2.erode(near.astype('u1'), e3) > 0
    (a, b), (c, q) = mean(L, sf, s1 * 1.6), mean(L, far, s1 * 1.6); Bg = np.where((b > .01)[..., None], a / (b[..., None] + 1e-6), c / (q[..., None] + 1e-6))
    (a, b), (c, q) = mean(L, sn, s1), mean(L, near, s1); Fn = c / (q[..., None] + 1e-6); Fg = np.where((b > .02)[..., None], a / (b[..., None] + 1e-6), Bg + (Fn - Bg) / np.clip(q, .2, 1)[..., None]); Fg = np.clip(Fg, 0, 1.2)
    v = Fg - Bg; n = (v * v).sum(-1); c = np.clip(((L - Bg) * v).sum(-1) / (n + 1e-6), 0, 1); c0 = np.clip(B(near.astype('f4'), .8 * W / 1440), 0, 1); t = n / (n + .004); nr = near.astype('u1') * 255; gr = np.clip((B(cv2.absdiff(nr, cv2.medianBlur(nr, 5)).astype('f4') / 255, 3. * W / 1440) - .10) / .08, 0, 1) * GRAIN; wide = B(near.astype('f4'), 4.5 * W / 1440); t = t * (1 - gr); c0 = c0 * (1 - gr) + wide * gr; c = (c * t + c0 * (1 - t))[..., None]
    an, af = an[..., None], af[..., None]; p, q = c * Fg, (1 - c) * Bg; X = np.maximum(0, p * (1 - an) + q * (1 - af) + (L - p - q) * (1 - c * an - (1 - c) * af)) + c * on + (1 - c) * of; g = B(cv2.dilate(E.astype('f4'), np.ones((3, 3), 'u1')), .8)[..., None]
    return (L * (1 - al[..., None]) + out) * (1 - g) + X * g
def wall(L, dep, eye, tgt, fov, d, F, t, um=429., lag=60., hk=1., top=700., k=.020, sund=(-.4, -.5, .7), sun=(1.5, 1.35, 1.15), sky=(.30, .36, .45), col=(.50, .42, .33), sheet=.35, hz=(.62, .68, .76), far=16000., half=1, den=None):
    H, W = L.shape[:2]; h, w = H // half, W // half; f, r, u = basis(eye, tgt); q = math.tan(math.radians(fov) / 2) * H / W; D = cv2.resize(np.minimum(dep, 1e6).astype('f4'), (w, h), interpolation=cv2.INTER_NEAREST); out, al = np.zeros((h, w, 3), 'f4'), np.zeros((h, w), 'f4'); S = np.array(sund, float); S /= np.linalg.norm(S)
    march(w, h, np.asarray(eye, float), f, r, u, q, D, np.asarray(d, float), float(F), float(t), um, lag, hk, top, k, S, np.array(sun, float), np.array(sky, float), np.array(col, float), 0., far, TILE, J, out, al, *((den[0].astype('f4'), np.asarray(den[1], float), float(den[2])) if den else (np.zeros((2, 2, 2), 'f4'), np.zeros(3), 1.)))
    O, A = out, al
    if half > 1: out, al = [cv2.resize(cv2.GaussianBlur(a, (0, 0), .6), (W, H), interpolation=cv2.INTER_CUBIC) for a in (out, al)]
    else: out, al = [cv2.GaussianBlur(a, (0, 0), .8) for a in (out, al)]
    if sheet > 0:      # length of each sight line inside the first metres behind the shock
        yy, xx = np.mgrid[0:H, 0:W]; a, b = (2 * (xx + .5) / W - 1) * q * W / H, (1 - 2 * (yy + .5) / H) * q; R = f + a[..., None] * r + b[..., None] * u; v = R @ np.r_[d, 0.]; v = np.where(np.abs(v) < 1e-5, 1e-5, v); s = (F - np.dot(np.asarray(eye)[:2], d)) / v; ln = np.linalg.norm(R, axis=-1); z = eye[2] + R[..., 2] * s; vis = (s > 0) & (s < dep) & (z < 5000); th = np.minimum(1., .06 * ln / np.abs(v)) * vis * (1 - np.exp(-np.maximum(dep - s, 0) * ln / 260.)) * np.exp(-np.clip(z, 0, None) / 2600.) * np.exp(-np.maximum(s, 0) * ln / 9000.); th = cv2.GaussianBlur(th.astype('f4'), (0, 0), 1.2 * W / 1920); q_ = min(1., abs(F - float(np.dot(np.asarray(eye)[:2], d))) / 900.); th = th * VEIL * q_ * q_ * (3 - 2 * q_); L = L * (1 - sheet * th[..., None] * .6) + np.float32(sun) * .5 * (sheet * th)[..., None]
    if np.isfinite(D).all(): return edges(L, np.minimum(dep, 1e5).astype('f4'), O, A, out, al, D)
    return L * (1 - al[..., None]) + out
if __name__ == '__main__':      # looks at the wall alone
    import time; W, H = 960, 540; O = []
    for F, e, g, v in ((-600, (900, -500, 120), (-300, 0, 160), 55), (-150, (300, -900, 60), (-150, 0, 140), 60), (200, (900, 900, 500), (0, 0, 100), 55), (-2500, (300, -300, 30), (-2000, 0, 220), 50)):
        f, r, u = basis(e, g); q = math.tan(math.radians(v) / 2) * H / W; yy, xx = np.mgrid[0:H, 0:W]; a, b = (2 * (xx + .5) / W - 1) * q * W / H, (1 - 2 * (yy + .5) / H) * q; R = f + a[..., None] * r + b[..., None] * u; dep = np.where(R[..., 2] < -1e-3, -e[2] / np.minimum(R[..., 2], -1e-3), 1e6); L = np.where((dep < 1e5)[..., None], np.float32([.16, .17, .10]), np.float32([.35, .50, .75])).astype('f4'); t0 = time.time(); im = wall(L, dep, e, g, v, np.array([1., 0]), F, 0.); print(round(time.time() - t0, 1)); O.append(np.clip(im, 0, 1) ** (1 / 2.2))
    cv2.imwrite(sys.argv[1], (np.vstack([np.hstack(O[:2]), np.hstack(O[2:])])[..., ::-1] * 255).astype('u1'))
