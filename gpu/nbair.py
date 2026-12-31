"""t2air.py moved to New York for long-form #16: 100 megatons over Times Square, and a front that stops fading at Mach 2 (9 km out).
The crash seen from the air and from space: real satellite map on a round Earth, and the blast worked out from the energy of each crash.
   python3 gpu/t2air.py CRASH T OUT.jpg 'ex,ey,ez:tx,ty,tz:FOV' [W]      (km; x east, y north, z up, from the crash; CRASH 1-25, T seconds after the hit; T < 0: not yet)
Shock front: speed from its own overpressure (Rankine-Hugoniot) with Collins, Melosh & Marcus' pressure against distance. Rock thrown out: ballistic, speed falling with distance from the centre (Housen & Holsapple 2011).
The fireball below about 1 Gt can be replaced by the gas simulation (gpu/t2boom.py), laid in by gpu/kview.py."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../long/two-trains', H_ + '/../blender']; os.chdir(H_ + '/..')
import numpy as np, calc, cv2; from numba import njit, prange; from functools import lru_cache
RE = 6371.; MAP = 'out/nb/map/'; LEV = [('nyc', 6., .005), ('nycw', 30., .015), ('nyr', 150., .06), ('nyx', 520., .24)]
@lru_cache(None)
def world():      # the rest of the planet (NASA Blue Marble)
    a = (cv2.imread('out/mw/earth4k.jpg')[..., ::-1].astype('f4') / 255) ** 2.2; g = a.mean(-1, keepdims=True); return np.ascontiguousarray(np.clip(g + (a - g) * 1.1, 0, 1) * .75)
@lru_cache(None)
def layers():      # every level with its smaller copies, brightened alike; prepared once, then read from disk
    import json; fn = MAP + 'air'; have = [q for q in LEV if os.path.exists(MAP + q[0] + '.npy')]
    if not os.path.exists(fn + '.json') or len(json.load(open(fn + '.json'))['lev']) < len(have):
        dim, info, off = [], [], [0]; PM, PH = None, 1.
        with open(fn + '.tmp', 'wb') as F_:
            for n, H, m in have:
                a = np.load(MAP + n + '.npy', mmap_mode='r'); k = 2 if a.shape[1] > 6000 else 1; a = np.stack([cv2.resize(np.asarray(a[c]).astype('f4'), None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA) for c in range(3)], -1) / 1e4; no = a.sum(-1) <= 0; g = a.mean(-1, keepdims=True); a = np.clip(g + (a - g) * 1.35, 0, 1).astype('f4'); sea = (a[..., 2] > 1.05 * a[..., 0]) & (a[..., 0] < .06); a[sea] = a[sea] * .8 + np.float32([.004, .018, .035]); a[no] = [.012, .035, .070]; ld = ~sea & ~no; c_ = a.shape[0] // 2; w_ = max(8, int(c_ * min(1., PH / H))); y_ = slice(c_ - w_, c_ + w_); PM is not None and a.__imul__(np.float32(np.clip(PM / a[y_, y_][ld[y_, y_]].mean(0), .6, 1.7))); PM, PH = a[ld].mean(0), H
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
        s.i = i; s.kmh = 0; s.E = 4.184e17; W = s.E / 4.184e12; s.Rc = .9; s.Rf = min(.044 * W ** .4, 3 * .002 * s.E ** (1 / 3) / 1e3)      # km: fireball of a surface burst (Glasstone & Dolan), and from about a gigatonne three times the vapour plume of Collins et al.
        r = np.geomspace(max(s.Rf * .5, 1e-3), 3000, 4000); x = r * 1e3 / W ** (1 / 3); p = 75000 * 290 / 4 / x * (1 + 3 * (290 / x) ** 1.3) / 101325; U = .343 * np.sqrt(1 + 6 / 7 * np.minimum(p, 3e4)); s.r, s.p = r, p * 101.325; s.t = np.r_[0, np.cumsum(np.diff(r) / (.5 * (U[1:] + U[:-1])))]
    def front(s, t):
        if t <= 0: return 0.
        j = int(np.argmax(s.p < 354.6)); return float(np.interp(t, s.t, s.r)) if t < s.t[j] else float(s.r[j] + .686 * (t - s.t[j]))
    def real(s, t): return float(np.interp(t, s.t, s.r)), float(np.interp(np.interp(t, s.t, s.r), s.r, s.p))      # a blast that fades as they do: km, kPa
    def kpa(s, r): return max(354.6, float(np.interp(r, s.r, s.p)))
    def curtain(s, t, nr=360, nz=200):      # rock in the air at time t, as density over distance and height
        Rt = s.Rc / 1.25; g = 9.81e-3; x = np.linspace(.10, 1., 1500) * Rt; v = np.minimum(1.05 * np.sqrt(g * Rt) * (x / Rt) ** -1.9 * np.clip((1 - x / Rt) / .12, .15, 1) ** .3, 11.); m = x ** 2; T0 = .8 * np.sqrt(Rt / g); t0 = T0 * (x / Rt) ** 2.2; S = []
        for a, wa in zip(np.radians(np.linspace(36, 60, 25)), np.hanning(27)[1:-1]): tt = np.maximum(0, t - t0); r = x + v * np.cos(a) * tt; z = v * np.sin(a) * tt - .5 * g * tt * tt / (1 + np.maximum(0, v * tt * .35 / RE)); ok = (z > 0) & (t > t0); S.append(np.c_[r, z, m * wa][ok])
        S = np.concatenate(S)
        if len(S) < 5: return np.zeros((8, 8), 'f4'), 1., 1.
        far = Rt * (3. + 3.5 * min(1., t / T0 / 3)); rm, zm = min(np.max(S[:, 0]) * 1.05, far) + .1 * Rt, min(np.max(S[:, 1]) * 1.05, far) + .1 * Rt; from scipy.ndimage import gaussian_filter as gf; d, _, _ = np.histogram2d(S[:, 0], S[:, 1], (nr, nz), ((0, rm), (0, zm)), weights=S[:, 2]); rr = (np.arange(nr) + .5) / nr * rm; d = gf(d, 1.6); vol = .45 * Rt ** 3; frag = .035 * Rt      # km3 thrown out; blocks and streamers stand for this size
        d *= vol / (25 * m.sum() * .52) * nr * nz / (rm * zm) / (2 * np.pi * (rr[:, None] + .05 * Rt)) * 1.5 / frag; ed = np.clip((1 - np.arange(nz) / nz) / .25, 0, 1) * np.clip((1 - np.arange(nr) / nr) / .25, 0, 1)[:, None]; return (d * ed).astype('f4'), float(rm), float(zm)
    def done(s, t): Rt = s.Rc / 1.25; return min(1., max(0., t / (1.6 * math.sqrt(Rt / 9.81e-3))))      # how far the crater has opened
@njit(fastmath=True, parallel=True, cache=True)
def draw(W, H, eye, F, X, Y, q, sun, D, off, dim, info, ti, tn, P, cur, cr, cz, fl, fa, fd, WT, nt, rain, FL, CT, img, dep):
    RE = 6371.; t, Rs, Rc, Rf, op, hot, dust, white, glow, ring, veil, stem = P; nl = len(dim); Rw = ring if ring > 0 else Rs      # ring: the front, where it has run ahead of the wrecked ground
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
                    if Hh > 800: e = math.sqrt(mx * mx + my * my) / Hh      # the widest map fades out in a ring, no corners
                    if e >= 1: continue
                    w = min(1., (1 - e) / (.32 if Hh > 800 else .08)) * (1 - wl); u, v = mx / Hh * .5 + .5, .5 - my / Hh * .5; r += w * smp(D, off[k], dim[k], u, v, 0); g += w * smp(D, off[k], dim[k], u, v, 1); bl += w * smp(D, off[k], dim[k], u, v, 2); wl += w
                    if wl > .995: break
                if wl < 1:
                    LA, LO = .7113072, -1.2912644; ex, ny_ = gx / RE, gy / RE; up = gz / RE; sl = up * math.sin(LA) + ny_ * math.cos(LA); la = math.asin(min(1., max(-1., sl))); lo = LO + math.atan2(ex, up * math.cos(LA) - ny_ * math.sin(LA)); hh, ww = WT.shape[0], WT.shape[1]; wx = (lo / 6.2831853 + .5) % 1. * ww - .5; wy = min(max((.5 - la / 3.14159265) * hh - .5, 0.), hh - 1.001); wx = min(max(wx, 0.), ww - 1.001); ii, jj = int(wx), int(wy); ff, gg = wx - ii, wy - jj; c0 = 1 - wl
                    r += c0 * ((WT[jj, ii, 0] * (1 - ff) + WT[jj, ii + 1, 0] * ff) * (1 - gg) + (WT[jj + 1, ii, 0] * (1 - ff) + WT[jj + 1, ii + 1, 0] * ff) * gg); g += c0 * ((WT[jj, ii, 1] * (1 - ff) + WT[jj, ii + 1, 1] * ff) * (1 - gg) + (WT[jj + 1, ii, 1] * (1 - ff) + WT[jj + 1, ii + 1, 1] * ff) * gg); bl += c0 * ((WT[jj, ii, 2] * (1 - ff) + WT[jj, ii + 1, 2] * ff) * (1 - gg) + (WT[jj + 1, ii, 2] * (1 - ff) + WT[jj + 1, ii + 1, 2] * ff) * gg)
                if fp < .004: q_ = min(1., (.004 - fp) / .003); dt_ = 1 + q_ * (.26 * per(ti, mx * 95, my * 95, 1.) + .20 * per(tn, mx * 330, my * 330, 5.)); dt_ = max(.35, dt_); r *= dt_; g *= dt_; bl *= dt_      # hedges, furrows: finer than the satellite sees
                nx, ny, nz = gx / RE, gy / RE, gz / RE; sh = max(0., nx * sun[0] + ny * sun[1] + nz * sun[2])
                if t > 0:
                    n1 = per(ti, mx / Rs * 40 + 9, my / Rs * 40, 3.) if Rs > 0 else 0.
                    if d < Rs:      # behind the front: flattened, burnt, dusty
                        s_ = d / Rs; ix, iy = mx / max(d, 1e-6), my / max(d, 1e-6); st_ = per(tn, ix * 26, iy * 26, s_ * 2.6) * .6 + per(tn, ix * 61, iy * 61, s_ * 5.) * .4; dz = max(0., s_ - .35) / .65; k_ = veil * min(1., (1 - s_) * 30) * (.16 + .50 * dz ** 1.8) * max(.1, 1 + .55 * st_ + .25 * n1); k_ = min(.95, max(0., k_)); so = 1. if ring <= 0 else min(1., (1 - s_) / .55) ** 1.5 * min(1., ring / Rs); k_ *= so; bu = so * min(1., veil * 1.1 * max(0., 1 - s_ / .62)) * max(0., .85 + .3 * n1)      # burnt ground nearer in
                        q_ = 1 - .72 * bu; r = r * q_ + .012 * bu; g = g * q_ + .009 * bu; bl = bl * q_ + .007 * bu; r = r * (1 - k_) + k_ * .235; g = g * (1 - k_) + k_ * .190; bl = bl * (1 - k_) + k_ * .142
                    if rain > 0 and d < rain:      # rock coming back down through the air glows
                        w = per(ti, gx / RE * 70, gy / RE * 70, gz / RE * 70); w2 = per(tn, gx / RE * 190, gy / RE * 190, gz / RE * 190); e = min(1., (rain - d) / (.18 * rain)) * max(0., .34 + .26 * w + .24 * w2); r *= 1 - .75 * min(1., e * 2); g *= 1 - .8 * min(1., e * 2); bl *= 1 - .85 * min(1., e * 2); r += e * 1.15; g += e * e * .42; bl += e * e * .03
                    if d < Rc * 2.4 * op and op > 0:      # the crater itself: bowl, rim, thrown-out blanket
                        s = d / (Rc * op); hp = (4 * s ** 3 * .36 * (1 / (1 + math.exp((s - .93) * 13))) - .9 * math.exp(-((s - 1.12) / .16) ** 2) * (s - 1.12) / .16) * .9; ix, iy = mx / max(d, 1e-6), my / max(d, 1e-6); ang = math.atan2(my, mx); w = 5.
                        n2 = per(ti, mx / Rc * 11, my / Rc * 11, 7.) * .5 + per(ti, mx / Rc * 34, my / Rc * 34, 2.) * .35 + per(tn, math.cos(ang) * 14, math.sin(ang) * 14, s * 2.) * .4; e = 1 / math.sqrt(1 + hp * hp); sh2 = max(.10, (-ix * hp * e) * sun[0] + (-iy * hp * e) * sun[1] + e * sun[2] + .13 * n2); m = min(1., max(0., (1.75 + .30 * per(tn, math.cos(ang) * 9, math.sin(ang) * 9, 3.) - s) / .7)); w_ = 1 / (1 + math.exp(-(s - .86) * 16)); c0 = .12 + .035 * n2 + w_ * (.085 + .02 * n2); r = r * (1 - m) + m * c0 * 1.12; g = g * (1 - m) + m * c0 * .92; bl = bl * (1 - m) + m * c0 * .75; sh = sh * (1 - m) + m * sh2
                    if d < Rc * 1.15 * max(op, .15):
                        s = d / (Rc * max(op, .15)); f = max(0., 1.05 - s); n3 = per(ti, mx / Rc * 16 + 3, my / Rc * 16, 11.); n4 = per(ti, mx / Rc * 43, my / Rc * 43, 3.); G = glow * f ** .4 * (.10 + .75 * math.exp(-7. * n3 * n3) + .50 * math.exp(-5. * n4 * n4) + 1.1 * max(0., f - .72));      # a crust with glowing cracks
                        r += G * 3.; g += G * 1.0 * min(1., .30 + G * .3); bl += G * .02
                    if Rs > 0: w = .006 * Rw + 1.2 * fp; e = math.exp(-((d - Rw) / w) ** 2) * white * (.55 - .50 * nt) * min(1., max(.1, .75 + .45 * n1)); r += (.85 - r) * e; g += (.86 - g) * e; bl += (.88 - bl) * e
                v_ = (r + g + bl) / 3; ur = min(1., max(0., (v_ - .115) * 11)) * max(0., 1 - 9 * max(0., abs(r - bl) - .035)) * max(0., 1 - fp / .10) if nt > 0 else 0.
                if nt > 0:
                    for k in range(CT.shape[0]): q1 = ((mx - CT[k, 0]) ** 2 + (my - CT[k, 1]) ** 2) / CT[k, 2] ** 2; ur += .95 * math.exp(-q1 * 1.5) * max(0., .62 + .50 * per(tn, (mx * .83 + my * .56) * 9 / CT[k, 2], (my * .83 - mx * .56) * 9 / CT[k, 2], k * 3.7) + .55 * per(tn, (mx * .6 - my * .8) * 27 / CT[k, 2], (my * .6 + mx * .8) * 27 / CT[k, 2], k * 1.3)) if q1 < 6 else 0.
                    ur += min(1., max(0., per(tn, mx * .93 + my * .37 + 3, my * .93 - mx * .37, 8.) * .8 + per(ti, mx * .071 - my * .052, my * .083 + mx * .031, 5.) * .9 - 1.85) * 2.2) * max(0., 1 - fp / .9) * max(0., 1 - bl * 1.6 / max(r + g, 1e-3)); ur = min(1.3, ur)      # villages
                if ur > 0 and Rs > 0 and d < Rs: ur *= max(0., 1 - (Rs - d) / (.06 * Rs))      # the lights go out behind the front
                q1 = ox + dx * tg; q2 = oy + dy * tg; q3 = oz + dz * tg - RE - FL[1]; q4 = q1 * q1 + q2 * q2 + q3 * q3 + .3 * FL[1] ** 2; fi = FL[0] * FL[1] ** 2 / q4 * max(.05, -(q1 * nx + q2 * ny + q3 * nz) / math.sqrt(q4)); dl = 1 - .982 * nt
                r *= 2.1 * sh * dl + fi * 1.; g *= 2.1 * sh * dl + fi * .52; bl *= 1.8 * sh * dl + fi * .20; tw = .6 + .5 * per(tn, mx * 9, my * 9, 1.) if fp < .06 else .8; r += nt * ur * tw * 1.1; g += nt * ur * tw * .66; bl += nt * ur * tw * .26
            # through the air: blue haze, dust, thrown rock, fireball
            Lm = tg if hit else (-B + math.sqrt(max(0., B * B - (ox * ox + oy * oy + oz * oz - (RE + 90.) ** 2))) if B * B - (ox * ox + oy * oy + oz * oz - (RE + 90.) ** 2) > 0 else 0.); t0 = 0.; c2 = ox * ox + oy * oy + oz * oz - (RE + 90.) ** 2
            if c2 > 0: di = B * B - c2; t0 = -B - math.sqrt(di) if di > 0 else 1e9
            if t0 < Lm and t0 < 1e8:
                tau = 0.; N = 24; st = (Lm - t0) / N
                for k in range(N): s = t0 + (k + .5) * st; z = math.sqrt((ox + dx * s) ** 2 + (oy + dy * s) ** 2 + (oz + dz * s) ** 2) - RE; tau += math.exp(-max(z, 0.) / 7.) * st
                mu = max(0., dx * sun[0] + dy * sun[1] + dz * sun[2]); ph = .75 * (1 + mu * mu) * (1 - .97 * nt); amb = 1 - .97 * nt; hz = .0010 * tau; R_, G_, B_ = 1 - math.exp(-tau * .0022 - hz), 1 - math.exp(-tau * .0046 - hz), 1 - math.exp(-tau * .0100 - hz); r = r * (1 - R_) + R_ * (.52 * ph + .10 * amb); g = g * (1 - G_) + G_ * (.58 * ph + .14 * amb); bl = bl * (1 - B_) + B_ * (.66 * ph + .22 * amb)
            if t > 0:
                Rm = max(cr if dust > 0 else 0., Rf * 3.2 if hot > 0 else 0., Rw * 1.05 if white > 0 else 0.); zt = max(cz if dust > 0 else 0., Rf * 3.2 if hot > 0 else 0., Rs * .05)
                zx, zy, zz = ox, oy, oz - RE; bb = zx * dx + zy * dy + zz * dz; RR = math.sqrt(Rm * Rm + zt * zt) * 1.02; cc = zx * zx + zy * zy + zz * zz - RR * RR; di = bb * bb - cc
                if di > 0:
                    s0 = max(0., -bb - math.sqrt(di)); s1 = min(tg, -bb + math.sqrt(di)); tr = 1.; er = eg = eb = 0.; tf = 1.; f0 = f1 = f2 = 0.; far = 0
                    if s1 > s0:
                        N = 110; st = (s1 - s0) / N; jt = per(tn, px * 7.31, py * 5.77, 1.) * .22 + .5
                        for k in range(N):
                            s = s0 + (k + jt) * st
                            if far == 0 and s > fd: far = 1; tf = tr; f0 = er; f1 = eg; f2 = eb; tr = 1.; er = 0.; eg = 0.; eb = 0.      # what follows lies behind the fireball
                            x, y, z_ = ox + dx * s, oy + dy * s, oz + dz * s; h = math.sqrt(x * x + y * y); rad = math.sqrt(h * h + z_ * z_); z = rad - RE; d = RE * math.atan2(h, z_)
                            if z < 0: continue
                            dn = 0.; em = 0.; alb = .30; lit = 1.
                            if dust > 0 and d < cr and z < cz:      # rays and clumps in the curtain of rock
                                i, j = int(d / cr * (cur.shape[0] - 1)), int(z / cz * (cur.shape[1] - 1)); c = cur[i, j]
                                if c * cr > .02:
                                    u, v = x / h, y / h; n = per(tn, u * 19, v * 19, d / cr * 3.) * .55 + per(tn, u * 47 + 5, v * 47, z / cz * 9 + d / cr * 7) * .45; q1 = 75. / cr; b1 = per(ti, x * q1, y * q1, z * q1); b2 = per(ti, (x + sun[0] * .02 * cr) * q1, (y + sun[1] * .02 * cr) * q1, (z + sun[2] * .02 * cr) * q1); k_ = max(0., .55 + .95 * n + .55 * b1); dn += dust * c * k_ * k_ * 1.6; lit = min(1.5, max(.25, .85 + .55 * (b1 - b2) + .35 * (x * sun[0] + y * sun[1]) / d))
                            if white > 0 and abs(d - Rw * .985) < .035 * Rw and z < .045 * Rw: n = per(ti, x / Rw * 90, y / Rw * 90, z / Rw * 90); dn += 5. * white / Rw * max(0., .7 + .6 * n) * math.exp(-z / (.018 * Rw)) * math.exp(-((d - Rw * .985) / (.014 * Rw)) ** 2); alb = .55
                            if hot > 0:
                                zc = stem; rr = math.sqrt(d * d + (z - zc) * (z - zc) * 1.15); n = per(ti, x / Rf * 13, y / Rf * 13, (z - t * 0) / Rf * 13) * .16 + per(ti, x / Rf * 37, y / Rf * 37, z / Rf * 37) * .09; e = (Rf * op ** 0 * (1. + n) - rr) / (.10 * Rf)
                                if e > 0: e = min(1., e); dn += e * 7. / Rf; em = e * hot * max(.02, 1.15 + 1.0 * n * 3 - .75 * (rr / Rf) ** 3)
                            if dn > 0:
                                a_ = 1 - math.exp(-dn * st); w = tr * a_; li = (1 - .93 * nt) * lit * (.55 + .5 * min(1., z / (.35 * max(cz, 1e-6)))); q_ = min(em, 6.); er += w * (alb * 1.05 * li + q_ * 1.9); eg += w * (alb * .88 * li + q_ * min(.86, .12 + .30 * q_)); eb += w * (alb * .74 * li + q_ * min(.62, .01 + .055 * q_ * q_)); tr *= 1 - a_
                                if tr < .01 and far == 1: break
                    if far == 0: tf = tr; f0 = er; f1 = eg; f2 = eb; tr = 1.; er = 0.; eg = 0.; eb = 0.
                    A_ = 1 - fa[py, px]; r = f0 + tf * (fl[py, px, 0] + A_ * (r * tr + er)); g = f1 + tf * (fl[py, px, 1] + A_ * (g * tr + eg)); bl = f2 + tf * (fl[py, px, 2] + A_ * (bl * tr + eb))
                else: A_ = 1 - fa[py, px]; r = fl[py, px, 0] + A_ * r; g = fl[py, px, 1] + A_ * g; bl = fl[py, px, 2] + A_ * bl
            img[py, px, 0] = r; img[py, px, 1] = g; img[py, px, 2] = bl; dep[py, px] = tg if hit else 1e6
def cam(c): e, g, f = c if not isinstance(c, str) else [[float(v) for v in q.split(',')] for q in c.split(':')]; f = f[0] if hasattr(f, '__len__') else f; return np.array(e, float), np.array(g, float), float(f)
def basis(e, g): F = g - e; F /= np.linalg.norm(F); X = np.cross(F, [0, 0, 1.]); X /= np.linalg.norm(X); return F, X, np.cross(X, F)
def project(p, c, W, H):      # map km -> picture
    e, g, f = cam(c); F, X, Y = basis(e, g); d = math.hypot(p[0], p[1]); th = d / RE; q = np.array([p[0] / max(d, 1e-9) * math.sin(th), p[1] / max(d, 1e-9) * math.sin(th), math.cos(th)]) * (RE + (p[2] if len(p) > 2 else 0)) - [0, 0, RE] - e; k = math.tan(math.radians(f) / 2); z = q @ F; return W / 2 + q @ X / z / k * W / 2, H / 2 - q @ Y / z / k * W / 2, z
_P = __import__('json').load(open(H_ + '/t2places.json')); CITY = np.array([[*_P[k], r] for k, r in dict(chicago=34, newyork=42, cleveland=17, pittsburgh=16, columbus=15, cincinnati=15, toledo=9, akron=9, youngstown=7, detroit=26, buffalo=12, erie=6, warren=4, indianapolis=16, washington=26, philadelphia=28, dayton=10, milwaukee=15, toronto=27, boston=26).items()] + [[-53, -78, 7], [-190, 5, 4], [175, 160, 5], [-280, -30, 5], [-370, 25, 6], [-290, 130, 8], [-330, 200, 8], [240, 180, 9], [360, 170, 9], [-120, -30, 4], [-30, 25, 3], [-135, -85, 4], [-260, 85, 6], [330, -110, 6], [430, -10, 7], [120, -190, 4], [-95, -260, 5], [560, -10, 9]], float)      # city lights: km, radius
SUN = np.array([-.42, .38, .82]); SUN /= np.linalg.norm(SUN)
BOOM = 'out/tt/boom'      # two explosions, so that they don't all look alike
def boom(i): return ('out/nb/boom', .12)      # folder, time step
import kview as KV
def cloud(s, t, e, g, f, W, H, gain=None, sun=None, nt=0.):      # the gas simulation, sized for this crash
    BOOM, DT = boom(s.i); n = sum(q[0].isdigit() for q in os.listdir(BOOM)) if os.path.isdir(BOOM) else 0; k = s.Rf / 10; u = t / math.sqrt(k * 1e3); k *= 1 + 1.7 * (lambda q: q * q * (3 - 2 * q))(min(1., max(0., (t - 25) / 170.)))      # in the thin air 20-40 km up the cloud swells: the real Tsar Bomba's reached 64 km high and 95 km across
   
    if not n or t <= 0: return None
    F, X, Y = basis(e, g); q = math.tan(math.radians(f) / 2); y, x = np.mgrid[0:H, 0:W]; R = F + ((2 * (x + .5) / W - 1) * q)[..., None] * X + ((1 - 2 * (y + .5) / H) * q * H / W)[..., None] * Y; ln = np.linalg.norm(R, axis=2); R = R / ln[..., None]; o = e + [0, 0, RE]; B = R @ o; C = o @ o - RE * RE; d = B * B - C; tg = np.where((d > 0) & (B < 0), -B - np.sqrt(np.maximum(d, 0)), 1e9)
    from tween import between; return between(lambda j: KV.view(f'{BOOM}/{j:04d}.npz', e / k, g / k, math.degrees(2 * math.atan(q * H / W)), W, H, .9, dep=(tg / k / ln).astype('f4'), gain=gain or 1.1 * (1 + 2.0 * math.exp(-u * 2.2)), sund=SUN if sun is None else sun, sun=tuple(v * (1 - .95 * nt) for v in ((2.1, 1.85, 1.55) if sun is None or sun[2] > .4 else (2.2, 1.35, .75))), sky=tuple(v * (1 - .95 * nt) for v in (.30, .34, .42)), alb=(.22 + .22 * min(1., u / 5)) * (1. if s.i < 20 else .55), L=16., aT=.2, aS=.5, e0=.03), u / DT, n)
def render(i, t, c, W=1920, H=1080, **o):
    e, g, f = cam(c); F, X, Y = basis(e, g); D, off, dim, info = layers(); s = Crash(i); cur, cr, cz = s.curtain(t) if t > 0 else (np.zeros((8, 8), 'f4'), 1., 1.); img, dep = np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4'); op = s.done(t) if t > 0 else 0.; tf = 2.2 * math.sqrt(s.Rf / 9.81e-3); u = max(0., t) / tf
    rain = float(o.pop('rain', 0)); nt = float(o.pop('night', 0)); sun = o.pop('sun', None); sun = SUN if sun is None else np.array(sun, float) / np.linalg.norm(sun); cl = cloud(s, t, e, g, f, W, H, sun=sun, nt=nt) if o.pop('cloud', True) else None; fl, fa = (cl[0].astype('f4'), np.clip(cl[1], 0, 1).astype('f4')) if cl else (np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4')); fd = float(np.linalg.norm(e - [0, 0, s.Rf]))
    uf = max(0., t) / math.sqrt(s.Rf * 100); FL = np.array([(7. * math.exp(-uf * 1.1) if cl and t > 0 else 0.) * (.35 + .65 * nt), s.Rf * (1.4 + 1.2 * uf)]); d = dict(op=op, hot=0., dust=1. if t > 0 else 0., white=max(0., min(1., s.kpa(max(s.front(t), 1e-3)) / 12)) if t > 0 else 0., glow=1.2 * math.exp(-u * .25) * min(1., (s.Rc / 4) ** .5), veil=.85, stem=0.); rl = o.pop('real', 0); d.update(o); rk, rp = s.real(t) if rl and t > 0 else (0., 0.); d['white'] = min(1., (rp / 14) ** 1.25) if rl else d['white']; P = (float(t), 60 * (1 - math.exp(-rk / 45)) if rl else s.front(t), s.Rc, s.Rf, d['op'], d['hot'], d['dust'], d['white'], d['glow'], rk, d['veil'], d['stem'])
    draw(W, H, e, F, X, Y, math.tan(math.radians(f) / 2) * H / W, sun, D, off, dim, info, tile(), tile(False), P, cur, cr, cz, fl, fa, fd, world(), nt, rain, FL, CITY, img, dep)
    if cl: hot = np.maximum(cl[0] - .8, 0); hot = cv2.resize(np.minimum(hot, 3), (W // 4, H // 4), interpolation=cv2.INTER_AREA); k = W / 1920; img += cv2.resize(cv2.GaussianBlur(hot, (0, 0), 6 * k) * .10 + cv2.GaussianBlur(hot, (0, 0), 40 * k) * .10, (W, H)) * np.float32([1, .7, .45])
    return img, dep, s
def film(x, ex=1.): x = np.maximum(0, x) * ex; x = x * (1 + x / 9.) / (1 + x) * 1.32; return np.clip(x, 0, 1) ** (1 / 2.2)
if __name__ == '__main__':
    import time; i, t, out, c = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3], sys.argv[4]; W = int(sys.argv[5]) if len(sys.argv) > 5 else 1280; render(i, t, c, 64, 36); t0 = time.time(); im, dep, s = render(i, t, c, W, W * 9 // 16); print(f'crash {i} t {t}: front {s.front(t):.1f} km, {s.kpa(max(1e-3, s.front(t))):.0f} kPa, crater radius {s.Rc:.2f}, fireball {s.Rf:.2f}; {time.time() - t0:.1f} s'); cv2.imwrite(out, (film(im)[..., ::-1] * 255).astype('u1'), [1, 92])
