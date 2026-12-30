"""The crash seen from the air and from space: real satellite map on a round Earth, and the blast worked out from the energy of each crash.
   python3 gpu/t2air.py CRASH T OUT.jpg 'ex,ey,ez:tx,ty,tz:FOV' [W]      (km; x east, y north, z up, from the crash; CRASH 1-25, T seconds after the hit; T < 0: not yet)
Shock front: speed from its own overpressure (Rankine-Hugoniot) with Collins, Melosh & Marcus' pressure against distance. Rock thrown out: ballistic, speed falling with distance from the centre (Housen & Holsapple 2011).
The fireball below about 1 Gt can be replaced by the gas simulation (gpu/t2boom.py), laid in by gpu/kview.py."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../long/two-trains', H_ + '/../blender']; os.chdir(H_ + '/..')
import numpy as np, calc, cv2; from numba import njit, prange; from functools import lru_cache
RE = 6371.; MAP = 'out/tt/map/'; LEV = [('site', 6., .005), ('county', 40., .02), ('region', 150., .06), ('ohio', 520., .24), ('east', 950., .42)]
@lru_cache(None)
def layers():      # every level with its smaller copies, brightened alike; prepared once, then read from disk
    import json; fn = MAP + 'air'; have = [q for q in LEV if os.path.exists(MAP + q[0] + '.npy')]
    if not os.path.exists(fn + '.json') or len(json.load(open(fn + '.json'))['lev']) < len(have):
        dim, info, off = [], [], [0]
        with open(fn + '.tmp', 'wb') as F_:
            for n, H, m in have:
                a = np.load(MAP + n + '.npy', mmap_mode='r'); k = 2 if a.shape[1] > 6000 else 1; a = np.stack([cv2.resize(np.asarray(a[c]).astype('f4'), None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA) for c in range(3)], -1) / 1e4; no = a.sum(-1) <= 0; g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * 1.35, 0, 1).astype('f4'); sea = (a[..., 2] > 1.05 * a[..., 0]) & (a[..., 0] < .06); a[sea] = a[sea] * .8 + np.float32([.004, .018, .035]); a[no] = [.012, .035, .070]
                while min(a.shape[:2]) > 60: (np.clip(a, 0, 1) ** .5 * 255 + .5).astype('u1').tofile(F_); dim.append(a.shape[0]); info.append((H, 2 * H / a.shape[0])); off.append(off[-1] + a.size); a = cv2.resize(a, (a.shape[1] // 2, a.shape[0] // 2), interpolation=cv2.INTER_AREA)
        os.replace(fn + '.tmp', fn + '.u8'); json.dump(dict(dim=dim, info=info, off=off, lev=[q[0] for q in have]), open(fn + '.json', 'w'))
    j = json.load(open(fn + '.json')); return np.fromfile(fn + '.u8', 'u1'), np.array(j['off'], 'i8'), np.array(j['dim'], 'i8'), np.array(j['info'], float)
@njit(fastmath=True, inline="always", cache=True)
def smp(D, o, n, u, v, c):
    x = min(max(u * n - .5, 0.), n - 1.001); y = min(max(v * n - .5, 0.), n - 1.001); i, j = int(x), int(y); f, g = x - i, y - j; p = o + (j * n + i) * 3 + c; r = n * 3; q = ((D[p] * (1 - f) + D[p + 3] * f) * (1 - g) + (D[p + r] * (1 - f) + D[p + r + 3] * f) * g) / 255.; return q * q
@njit(fastmath=True, inline="always", cache=True)
def per(a, x, y, z):
    n = a.shape[0]; x -= n * math.floor(x / n); y -= n * math.floor(y / n); z -= n * math.floor(z / n); i, j, k = int(x) % n, int(y) % n, int(z) % n; f, g, h = x - int(x), y - int(y), z - int(z); I, J, K = (i + 1) % n, (j + 1) % n, (k + 1) % n
    return ((a[i, j, k] * (1 - h) + a[i, j, K] * h) * (1 - g) + (a[i, J, k] * (1 - h) + a[i, J, K] * h) * g) * (1 - f) + ((a[I, j, k] * (1 - h) + a[I, j, K] * h) * (1 - g) + (a[I, J, k] * (1 - h) + a[I, J, K] * h) * g) * f
@lru_cache(None)
def tile(fold=True):
    r = np.random.default_rng(4); n = 96; f = np.fft.fftfreq(n) * n; K = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None] ** 2); o = 0
    for i, k in enumerate((2.6, 5.2, 10.4, 20.8)): q = np.fft.ifftn(np.fft.fftn(r.normal(size=(n,) * 3)) * np.exp(-((K - k) / (k * .35)) ** 2)).real; q = q / q.std(); o = o + (np.abs(q) if fold else q) * .62 ** i
    return np.clip((o - o.mean()) / o.std(), -2.4, 2.4).astype('f4')
class Crash:      # numbers of one crash
    def __init__(s, i):
        s.i = i; s.kmh = 50 * 2 ** (i - 1); v = s.kmh / 3.6; s.E = calc.energy(v); W = s.E / 4.184e12; s.Rc = calc.crater(s.E) / 2; s.Rf = .002 * s.E ** (1 / 3) / 1e3      # km
        r = np.geomspace(max(s.Rf * .5, 1e-3), 3000, 4000); x = r * 1e3 / W ** (1 / 3); p = 75000 * 290 / 4 / x * (1 + 3 * (290 / x) ** 1.3) / 101325; U = .343 * np.sqrt(1 + 6 / 7 * np.minimum(p, 3e4)); s.r, s.p = r, p * 101.325; s.t = np.r_[0, np.cumsum(np.diff(r) / (.5 * (U[1:] + U[:-1])))]
    def front(s, t): return float(np.interp(t, s.t, s.r)) if t > 0 else 0.
    def kpa(s, r): return float(np.interp(r, s.r, s.p))
    def curtain(s, t, nr=360, nz=200):      # rock in the air at time t, as density over distance and height
        Rt = s.Rc / 1.25; g = 9.81e-3; x = np.linspace(.06, 1., 1500) * Rt; v = 1.05 * np.sqrt(g * Rt) * (x / Rt) ** -1.9 * np.clip((1 - x / Rt) / .12, .15, 1) ** .3; v = np.minimum(v, 11.); m = x ** 1.; T0 = .8 * np.sqrt(Rt / g); t0 = T0 * (x / Rt) ** 2.2; rng = np.random.default_rng(3); S = []
        for a in np.radians(np.linspace(38, 58, 15)): tt = np.maximum(0, t - t0); gz = g; r = x + v * np.cos(a) * tt; z = v * np.sin(a) * tt - .5 * gz * tt * tt / (1 + np.maximum(0, v * tt * .35 / RE)); ok = (z > 0) & (t > t0); S.append(np.c_[r, z, m][ok])
        S = np.concatenate(S) if S else np.zeros((0, 3))
        if len(S) < 5: return np.zeros((8, 8), 'f4'), 1., 1.
        rm, zm = np.percentile(S[:, 0], 99) * 1.1 + .1 * Rt, np.percentile(S[:, 1], 99) * 1.12 + .05 * Rt; d, _, _ = np.histogram2d(S[:, 0], S[:, 1], (nr, nz), ((0, rm), (0, zm)), weights=S[:, 2]); rr = (np.arange(nr) + .5) / nr * rm; from scipy.ndimage import gaussian_filter as gf; d = gf(d, 2.2) / (rr[:, None] + .15 * Rt); return (d / (np.percentile(d[d > 0], 97) + 1e-12)).astype('f4'), float(rm), float(zm)
    def done(s, t): Rt = s.Rc / 1.25; return min(1., max(0., t / (1.6 * math.sqrt(Rt / 9.81e-3))))      # how far the crater has opened
@njit(fastmath=True, parallel=True, cache=True)
def draw(W, H, eye, F, X, Y, q, sun, D, off, dim, info, ti, tn, P, cur, cr, cz, img, dep):
    RE = 6371.; t, Rs, Rc, Rf, op, hot, dust, white, glow, cloudy, veil, stem = P; nl = len(dim)
    for py in prange(H):
        for px in range(W):
            a = (2 * (px + .5) / W - 1) * q * W / H; b = (1 - 2 * (py + .5) / H) * q; dx, dy, dz = F[0] + a * X[0] + b * Y[0], F[1] + a * X[1] + b * Y[1], F[2] + a * X[2] + b * Y[2]; l = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= l; dy /= l; dz /= l
            ox, oy, oz = eye[0], eye[1], eye[2] + RE; B = ox * dx + oy * dy + oz * dz; C = ox * ox + oy * oy + oz * oz - RE * RE; disc = B * B - C; hit = disc > 0 and B < 0; tg = -B - math.sqrt(disc) if hit else 1e9; r = g = bl = 0.
            if hit and tg < 0: hit = False; tg = 1e9
            if hit:
                gx, gy, gz = ox + dx * tg, oy + dy * tg, oz + dz * tg; h = math.sqrt(gx * gx + gy * gy); th = math.atan2(h, gz); d = RE * th; mx, my = (gx / h * d, gy / h * d) if h > 1e-9 else (0., 0.); cosi = max(.03, -(dx * gx + dy * gy + dz * gz) / RE); fp = tg * 2 * q / H / math.sqrt(cosi)      # size of a pixel on the ground, km
                wl = 0.
                for k in range(nl):
                    Hh, s_ = info[k]
                    if s_ < fp * .75 and k + 1 < nl and info[k + 1, 1] > s_: continue
                    e = max(abs(mx), abs(my)) / Hh
                    if e >= 1: continue
                    w = min(1., (1 - e) / .08) * (1 - wl); u, v = mx / Hh * .5 + .5, .5 - my / Hh * .5; r += w * smp(D, off[k], dim[k], u, v, 0); g += w * smp(D, off[k], dim[k], u, v, 1); bl += w * smp(D, off[k], dim[k], u, v, 2); wl += w
                    if wl > .995: break
                if wl < 1: r += (1 - wl) * .05; g += (1 - wl) * .065; bl += (1 - wl) * .05
                nx, ny, nz = gx / RE, gy / RE, gz / RE; sh = max(0., nx * sun[0] + ny * sun[1] + nz * sun[2])
                if t > 0:
                    n1 = per(ti, mx / Rs * 40 + 9, my / Rs * 40, 3.) if Rs > 0 else 0.
                    if d < Rs:      # behind the front: flattened, burnt, dusty
                        ag = (Rs - d) / Rs; k_ = min(1., ag * 9) * veil * min(1., max(0., 1.25 - .55 * d / Rs)) * (.82 + .14 * n1); k_ = min(.97, max(0., k_)); r = r * (1 - k_) + k_ * (.235 + .03 * n1); g = g * (1 - k_) + k_ * (.185 + .025 * n1); bl = bl * (1 - k_) + k_ * (.135 + .02 * n1)
                    if d < Rc * 1.9 * op and op > 0:      # the crater itself: bowl, rim, thrown-out blanket
                        s = d / (Rc * op); hp = (4 * s ** 3 * .36 * (1 / (1 + math.exp((s - .92) * 22))) - .9 * math.exp(-((s - 1.12) / .16) ** 2) * (s - 1.12) / .16) * .9; ix, iy = mx / max(d, 1e-6), my / max(d, 1e-6); ang = math.atan2(my, mx); w = 5.
                        n2 = per(ti, mx / Rc * 11, my / Rc * 11, 7.) * .5 + per(ti, mx / Rc * 34, my / Rc * 34, 2.) * .35 + per(tn, math.cos(ang) * 14, math.sin(ang) * 14, s * 2.) * .4; e = 1 / math.sqrt(1 + hp * hp); sh2 = max(.10, (-ix * hp * e) * sun[0] + (-iy * hp * e) * sun[1] + e * sun[2] + .13 * n2); m = min(1., max(0., (1.75 - s) / .5)); c0 = .13 + .035 * n2 if s < .95 else .21 + .04 * n2; r = r * (1 - m) + m * c0 * 1.12; g = g * (1 - m) + m * c0 * .92; bl = bl * (1 - m) + m * c0 * .75; sh = sh * (1 - m) + m * sh2
                    if d < Rc * 1.15 * max(op, .15):
                        s = d / (Rc * max(op, .15)); f = max(0., 1.05 - s); n3 = per(ti, mx / Rc * 16 + 3, my / Rc * 16, 11.); G = glow * f ** .5 * max(0., .55 + .55 * n3); r += G * 3.; g += G * .85 * min(1., .35 + G * .3); bl += G * .10
                    if Rs > 0: w = .012 * Rs + 2 * fp; e = math.exp(-((d - Rs) / w) ** 2) * white; r += (.85 - r) * e; g += (.86 - g) * e; bl += (.88 - bl) * e
                r *= 1.55 * sh; g *= 1.52 * sh; bl *= 1.45 * sh
            # through the air: blue haze, dust, thrown rock, fireball
            Lm = tg if hit else (-B + math.sqrt(max(0., B * B - (ox * ox + oy * oy + oz * oz - (RE + 90.) ** 2))) if B * B - (ox * ox + oy * oy + oz * oz - (RE + 90.) ** 2) > 0 else 0.); t0 = 0.; c2 = ox * ox + oy * oy + oz * oz - (RE + 90.) ** 2
            if c2 > 0: di = B * B - c2; t0 = -B - math.sqrt(di) if di > 0 else 1e9
            if t0 < Lm and t0 < 1e8:
                tau = 0.; N = 24; st = (Lm - t0) / N
                for k in range(N): s = t0 + (k + .5) * st; z = math.sqrt((ox + dx * s) ** 2 + (oy + dy * s) ** 2 + (oz + dz * s) ** 2) - RE; tau += math.exp(-max(z, 0.) / 7.) * st
                mu = max(0., dx * sun[0] + dy * sun[1] + dz * sun[2]); ph = .75 * (1 + mu * mu); hz = .0022 * tau; R_, G_, B_ = 1 - math.exp(-tau * .0032 - hz), 1 - math.exp(-tau * .0068 - hz), 1 - math.exp(-tau * .0150 - hz); r = r * (1 - R_) + R_ * (.52 * ph + .10); g = g * (1 - G_) + G_ * (.58 * ph + .14); bl = bl * (1 - B_) + B_ * (.66 * ph + .22)
            if t > 0:
                Rm = max(cr if dust > 0 else 0., Rf * 3.2 if hot > 0 else 0., Rs * 1.05 if white > 0 else 0.); zt = max(cz if dust > 0 else 0., Rf * 3.2 if hot > 0 else 0., Rs * .05)
                zx, zy, zz = ox, oy, oz - RE; bb = zx * dx + zy * dy + zz * dz; RR = math.sqrt(Rm * Rm + zt * zt) * 1.02; cc = zx * zx + zy * zy + zz * zz - RR * RR; di = bb * bb - cc
                if di > 0:
                    s0 = max(0., -bb - math.sqrt(di)); s1 = min(tg, -bb + math.sqrt(di)); tr = 1.; er = eg = eb = 0.
                    if s1 > s0:
                        N = 110; st = (s1 - s0) / N; jt = per(tn, px * 7.31, py * 5.77, 1.) * .22 + .5
                        for k in range(N):
                            s = s0 + (k + jt) * st; x, y, z_ = ox + dx * s, oy + dy * s, oz + dz * s; h = math.sqrt(x * x + y * y); rad = math.sqrt(h * h + z_ * z_); z = rad - RE; d = RE * math.atan2(h, z_)
                            if z < 0: continue
                            dn = 0.; em = 0.; alb = .30
                            if dust > 0 and d < cr and z < cz:      # rays and clumps in the curtain of rock
                                i, j = int(d / cr * (cur.shape[0] - 1)), int(z / cz * (cur.shape[1] - 1)); c = cur[i, j]
                                if c > .004: u, v = x / h, y / h; n = per(ti, u * 21, v * 21, d / cr * 5) * .6 + per(tn, u * 47 + 5, v * 47, z / cz * 12 + d / cr * 9) * .55 + per(ti, x / cr * 60, y / cr * 60, z / cr * 60) * .35; k_ = max(0., .75 + .75 * n); dn += dust * c * k_ * 26. / cr
                            if white > 0 and abs(d - Rs * .985) < .035 * Rs and z < .045 * Rs: n = per(ti, x / Rs * 90, y / Rs * 90, z / Rs * 90); dn += 9. * white / Rs * max(0., .7 + .6 * n) * math.exp(-z / (.018 * Rs)) * math.exp(-((d - Rs * .985) / (.014 * Rs)) ** 2); alb = .55
                            if hot > 0:
                                zc = stem; rr = math.sqrt(d * d + (z - zc) * (z - zc) * 1.15); n = per(ti, x / Rf * 13, y / Rf * 13, (z - t * 0) / Rf * 13) * .16 + per(ti, x / Rf * 37, y / Rf * 37, z / Rf * 37) * .09; e = (Rf * op ** 0 * (1. + n) - rr) / (.10 * Rf)
                                if e > 0: e = min(1., e); dn += e * 7. / Rf; em = e * hot * max(.02, 1.15 + 1.0 * n * 3 - .75 * (rr / Rf) ** 3)
                            if dn > 0:
                                a_ = 1 - math.exp(-dn * st); w = tr * a_; li = .85 + .30 * min(1., z / (.4 * max(cz, 1e-6))); q_ = min(em, 6.); er += w * (alb * 1.05 * li + q_ * 1.9); eg += w * (alb * .88 * li + q_ * min(.86, .12 + .30 * q_)); eb += w * (alb * .74 * li + q_ * min(.62, .01 + .055 * q_ * q_)); tr *= 1 - a_
                                if tr < .01: break
                    r = r * tr + er; g = g * tr + eg; bl = bl * tr + eb
            img[py, px, 0] = r; img[py, px, 1] = g; img[py, px, 2] = bl; dep[py, px] = tg if hit else 1e6
def cam(c): e, g, f = c if not isinstance(c, str) else [[float(v) for v in q.split(',')] for q in c.split(':')]; f = f[0] if hasattr(f, '__len__') else f; return np.array(e, float), np.array(g, float), float(f)
def basis(e, g): F = g - e; F /= np.linalg.norm(F); X = np.cross(F, [0, 0, 1.]); X /= np.linalg.norm(X); return F, X, np.cross(X, F)
def project(p, c, W, H):      # map km -> picture
    e, g, f = cam(c); F, X, Y = basis(e, g); d = math.hypot(p[0], p[1]); th = d / RE; q = np.array([p[0] / max(d, 1e-9) * math.sin(th), p[1] / max(d, 1e-9) * math.sin(th), math.cos(th)]) * (RE + (p[2] if len(p) > 2 else 0)) - [0, 0, RE] - e; k = math.tan(math.radians(f) / 2); z = q @ F; return W / 2 + q @ X / z / k * W / 2, H / 2 - q @ Y / z / k * W / 2, z
SUN = np.array([-.42, .38, .82]); SUN /= np.linalg.norm(SUN)
def render(i, t, c, W=1920, H=1080, **o):
    e, g, f = cam(c); F, X, Y = basis(e, g); D, off, dim, info = layers(); s = Crash(i); cur, cr, cz = s.curtain(t) if t > 0 else (np.zeros((8, 8), 'f4'), 1., 1.); img, dep = np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4'); op = s.done(t) if t > 0 else 0.; tf = 2.2 * math.sqrt(s.Rf / 9.81e-3); u = max(0., t) / tf; hot = 5. * math.exp(-3.2 * u) * (1 if t > 0 else 0); Rf = s.Rf * min(1., .35 + 1.1 * u ** .4) * (1 + .5 * u)
    d = dict(op=op, hot=hot if hot > .03 else 0., dust=1. if t > 0 else 0., white=max(0., min(1., s.kpa(max(s.front(t), 1e-3)) / 12)) if t > 0 else 0., glow=1.2 * math.exp(-u * .25) * min(1., (s.Rc / 4) ** .5), veil=.85, stem=s.Rf * (.4 + 1.3 * u)); d.update(o); P = (float(t), s.front(t), s.Rc, Rf, d['op'], d['hot'], d['dust'], d['white'], d['glow'], 0., d['veil'], d['stem'])
    draw(W, H, e, F, X, Y, math.tan(math.radians(f) / 2) * H / W, SUN, D, off, dim, info, tile(), tile(False), P, cur, cr, cz, img, dep); return img, dep, s
def film(x, ex=1.): x = np.maximum(0, x) * ex; x = x * (1 + x / 9.) / (1 + x) * 1.32; return np.clip(x, 0, 1) ** (1 / 2.2)
if __name__ == '__main__':
    import time; i, t, out, c = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4]; W = int(sys.argv[5]) if len(sys.argv) > 5 else 1280; render(i, t, c, 64, 36); t0 = time.time(); im, dep, s = render(i, t, c, W, W * 9 // 16); print(f'crash {i} t {t}: front {s.front(t):.1f} km, {s.kpa(max(1e-3, s.front(t))):.0f} kPa, crater radius {s.Rc:.2f}, fireball {s.Rf:.2f}; {time.time() - t0:.1f} s'); cv2.imwrite(out, (film(im)[..., ::-1] * 255).astype('u1'), [1, 92])
