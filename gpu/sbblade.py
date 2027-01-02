"""The blade of long-form #20 and the sparks it throws, drawn over a linear picture with its distances.
A blade is a line of light: white inside, green round it, hidden by what stands in front of it; its glow is the blur of what can be seen of it. Nothing here is lit by it: that is done in Blender with a tube of the same size."""
import math, numpy as np, cv2; from numba import njit, prange
COL = np.float32([.10, 1., .22])
def basis(e, g): f = np.asarray(g, float) - e; f /= np.linalg.norm(f); x = np.cross(f, [0, 0, 1.]); x /= np.linalg.norm(x); return f, x, np.cross(x, f)
@njit(parallel=True, fastmath=True)
def core(W, H, E, F, X, Y, q, z, B, ww, rmin, out):      # B rows: start, direction, length, radius; ww = share of the exposure
    for j in prange(H):
        for i in range(W):
            a = (i + .5 - W / 2) / (W / 2) * q; b = (H / 2 - j - .5) / (W / 2) * q; d = F + X * a + Y * b; l = math.sqrt((d * d).sum()); c = 1 / l; d = d / l; w = s = 0.
            for k in range(len(B)):
                P = B[k, :3]; u = B[k, 3:6]; w0 = E - P; bb = (d * u).sum(); D = max(1e-9, 1 - bb * bb); uw = (u * w0).sum(); dw = (d * w0).sum(); t = min(max((uw - bb * dw) / D, 0.), B[k, 6]); v = P + u * t - E; r = (v * d).sum()
                if r <= 1e-6: continue
                h = math.sqrt(max(0., (v * v).sum() - r * r)); px = r * q / (W / 2); rb = B[k, 7] + B[k, 8] * t; R = max(rb, rmin * px); x = h / R
                if x > 3.2: continue
                if z[j, i] < r * c - R * 1.5: continue
                e = ww[k] * min(1., (rb / (rmin * px)) ** .35); aa = min(1., max(0., (1.35 - x) * R / px + .5)); w += e * min(1., max(0., (1. - x) * R / px + .5)) ; s += e * (aa * .5 + .8 * math.exp(-1.1 * x * x))
            out[j, i, 0] = w; out[j, i, 1] = s
def blade(L, z, e, g, fov, B, ww=None, gain=1., rmin=1.1, tint=COL):      # L = linear picture, z = distance along the view axis (m), B = list of (start, direction, length, radius[, how much wider per metre])
    H, W = L.shape[:2]; E = np.asarray(e, float); F, X, Y = basis(E, g); q = math.tan(math.radians(fov) / 2); B = np.array([np.r_[p, u, l, r, (w_ + [0.])[0]] for p, u, l, r, *w_ in B], float); ww = np.full(len(B), 1. / len(B)) if ww is None else np.asarray(ww, float); o = np.zeros((H, W, 2)); core(W, H, E, F, X, Y, q, z.astype('f8'), B, ww, rmin * W / 1920, o); o = o.astype('f4') * gain; w, s = o[..., 0], o[..., 1]; k = W / 1920; w_, h_ = W // 4, H // 4; sm = cv2.resize(np.minimum(w + .35 * s, 3), (w_, h_), interpolation=cv2.INTER_AREA)
    gl = cv2.GaussianBlur(s, (0, 0), 5 * k) * 1.1 + cv2.resize(cv2.GaussianBlur(sm, (0, 0), 5 * k) * 1.5 + cv2.GaussianBlur(sm, (0, 0), 16 * k) * 1.3 + cv2.GaussianBlur(sm, (0, 0), 50 * k) * .9, (W, H)); a = np.minimum(1, w)[..., None]
    return L * (1 - a) + w[..., None] * np.float32([5.5, 7., 5.8]) + (s * 2.2 * (1 - a[..., 0]) + gl)[..., None] * tint
def sparks(L, z, e, g, fov, P, V, c, r):      # points P (m), V = their way during the exposure, colours c, radius r
    H, W = L.shape[:2]; E = np.asarray(e, float); F, X, Y = basis(E, g); q = math.tan(math.radians(fov) / 2); G = np.zeros((H * W, 3), 'f4'); n = 9
    for s in np.linspace(-.5, .5, n):
        d = P + V * s - E; v = d @ F; k = v > .01; i = W / 2 + d[:, 0] * 0; px = W / 2 + d @ X / np.maximum(v, .01) / q * W / 2 - .5; py = H / 2 - d @ Y / np.maximum(v, .01) / q * W / 2 - .5; k &= (px > 1) & (py > 1) & (px < W - 3) & (py < H - 3); a = r[k] / v[k] / q * W / 2; px, py, vv, cc = px[k], py[k], v[k], c[k]; I, J = px.astype(int), py.astype(int); vis = z[J, I] > vv * .995; a = np.maximum(a, .0)
        for u, t, w in ((0, 0, (1 - px + I) * (1 - py + J)), (1, 0, (px - I) * (1 - py + J)), (0, 1, (1 - px + I) * (py - J)), (1, 1, (px - I) * (py - J))): m = ((J + t) * W + I + u)[vis]; val = (cc * (w * np.minimum(a, 1.6) ** 1.5 * 3.2 / n * 4)[:, None])[vis]; [np.add.at(G[:, h], m, val[:, h]) for h in range(3)]
    G = G.reshape(H, W, 3); k = W / 1920; return L + G + cv2.GaussianBlur(G, (0, 0), 1.6 * k) * 1.2 + cv2.GaussianBlur(G, (0, 0), 9 * k) * .7
