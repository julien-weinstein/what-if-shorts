"""The whole Earth with the wave crossing it (long-form #16).   python gpu/nbglobe.py HOURS OUT.jpg 'lat,lon,height_km:lat,lon,depth_km:FOV' [W]
Front: 2,470 km/h along great circles from New York; it meets itself at 40.75 S, 106.0 E after 8.1 h and comes back out. Sun: June 21, burst at 11:30 UT. Day map, clouds, heights and city lights: NASA (cine/tex)."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']; os.chdir(H_ + '/..')
import numpy as np, cv2; from numba import njit, prange; from functools import lru_cache; from kview import per
RE = 6371.; NY = (40.7549, -73.9840); V = 686 * 3.6; T0 = 11.5; HALF = math.pi * RE / V
vec = lambda la, lo: np.array([math.cos(math.radians(la)) * math.cos(math.radians(lo)), math.cos(math.radians(la)) * math.sin(math.radians(lo)), math.sin(math.radians(la))])
def sun(h): u = T0 + h; return vec(23.44, -15. * (u - 12))
@lru_cache(None)
def tex():
    a = np.fromfile('cine/tex/earth.raw', 'u1').reshape(2048, 4096, 4); b = np.fromfile('cine/tex/earth2.raw', 'u1').reshape(2048, 4096, 4); q = np.zeros((2048, 4096, 7), 'f4'); c = (a[..., :3] / 255.) ** 2.2; g = c.mean(-1, keepdims=True); q[..., :3] = np.clip(g + (c - g) * 1.12, 0, 1) * .85; q[..., 3] = a[..., 3] / 255.; q[..., 4] = b[..., 0] / 255.; q[..., 5] = b[..., 1] / 255.; q[..., 6] = b[..., 2] / 255.
    k = q[..., 3:4]; q[..., :3] = q[..., :3] * (1 - k) + k * (np.float32([.006, .022, .055]) + q[..., :3] * .35); q[..., 4] = np.clip(q[..., 4] * 1.0, 0, 1) ** 1.3; return q
@lru_cache(None)
def tiles():
    r = np.random.default_rng(4); n = 96; f = np.fft.fftfreq(n) * n; K = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None] ** 2); o = 0
    for i, k in enumerate((2.6, 5.2, 10.4, 20.8)): q = np.fft.ifftn(np.fft.fftn(r.normal(size=(n,) * 3)) * np.exp(-((K - k) / (k * .35)) ** 2)).real; o = o + q / q.std() * .62 ** i
    return np.clip(o / o.std(), -2.4, 2.4).astype('f4')
@njit(fastmath=True, inline='always')
def smp(T, u, v, c):
    h, w = T.shape[0], T.shape[1]; x = (u % 1.) * w - .5; y = min(max(v * h - .5, 0.), h - 1.001); i = int(math.floor(x)); f = x - i; j = int(y); g = y - j; a, b = i % w, (i + 1) % w; return (T[j, a, c] * (1 - f) + T[j, b, c] * f) * (1 - g) + (T[j + 1, a, c] * (1 - f) + T[j + 1, b, c] * f) * g
@njit(fastmath=True)
def puff(ti, x, y, z, fp):      # heaped clouds: round tops with creases between them, 0 to about 2
    wx = per(ti, x * 3.1 + 7, y * 3.1, z * 3.1); wy = per(ti, x * 3.1, y * 3.1 + 7, z * 3.1); x += .016 * wx; y += .016 * wy; z += .012 * (wx - wy)
    o = .62 * abs(per(ti, x * 5, y * 5, z * 5)) + .34 * wy
    q = min(1., 60. / fp); o += q * .55 * abs(per(ti, x * 21 + 3, y * 21, z * 21)); q = min(1., 18. / fp); o += q * .40 * abs(per(ti, x * 73, y * 73 + 5, z * 73)); q = min(1., 5. / fp); o += q * .24 * abs(per(ti, x * 250, y * 250, z * 250 + 9)); return o
@njit(fastmath=True)
def veil(ti, x, y, z, N, dn, dold, ph, sh, fp):      # height of the dust at a point of the globe and how thick it is. The wind carries it outward: two copies of the pattern drift and take turns (ph 0..1, sh km per turn)
    RE = 6371.; c = min(1., max(-1., x * N[0] + y * N[1] + z * N[2])); d = RE * math.acos(c); s1 = dn - d; s2 = dold - (math.pi * RE - d) if dold >= 0 else -1.
    if s1 <= 0: return 0., 0.
    a, b, g = x - N[0] * c, y - N[1] * c, z - N[2] * c; l = math.sqrt(a * a + b * b + g * g) + 1e-9; a /= l; b /= l; g /= l; o = 0.
    for k in range(2):
        f = (ph + .5 * k) % 1.; w = 1 - abs(2 * f - 1); e = max(-.5 * d, min(.5 * d, (f - .5) * sh)); u = (d - e) / RE; cu, su = math.cos(u), math.sin(u); o += w * puff(ti, N[0] * cu + a * su + .37 * k, N[1] * cu + b * su, N[2] * cu + g * su, fp)
    w = 5. + .7 * fp; lag = 16. * o; r1 = 1 - math.exp(-max(0., s1 - .25 * lag) / (w + 5)); h = r1 * (.42 + .95 * math.exp(-s1 / 110.)) * (.35 + o); t = r1 * (2.6 * math.exp(-s1 / 260.) + .9 * math.exp(-s1 / 1500.) + .22) * (.02 + .75 * o * o)
    if s2 > 0: r2 = 1 - math.exp(-max(0., s2 - .25 * lag) / (w + 5)); h += r2 * 1.1 * math.exp(-s2 / 110.) * (.35 + o); t += r2 * (3. * math.exp(-s2 / 300.) + .8 * math.exp(-s2 / 1500.)) * (.12 + o * o)
    return h, t
@njit(fastmath=True, parallel=True)
def draw(W, H, E, F, X, Y, q, S, N, T, ti, dn, dold, heat, zz, hc, img, ph, sh, dn_gap):      # dn_gap: radius in km of what is still untouched while a ring closes (0: it has met)
    # dn: distance of the front from New York along the surface (0..pi R), dold: after the meeting, distance of the second ring from the antipode (<0: not yet)
    RE = 6371.; RA = RE + 85.; PI = math.pi
    for py in prange(H):
        for px in range(W):
            a = (2 * (px + .5) / W - 1) * q * W / H; b = (1 - 2 * (py + .5) / H) * q; dx, dy, dz = F[0] + a * X[0] + b * Y[0], F[1] + a * X[1] + b * Y[1], F[2] + a * X[2] + b * Y[2]; l = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= l; dy /= l; dz /= l
            B = E[0] * dx + E[1] * dy + E[2] * dz; C = E[0] ** 2 + E[1] ** 2 + E[2] ** 2; D = B * B - C + RE * RE; Da = B * B - C + RA * RA; r = g = bl = 0.
            if D > 0 and B < 0:
                t = -B - math.sqrt(D); nx, ny, nz = (E[0] + dx * t) / RE, (E[1] + dy * t) / RE, (E[2] + dz * t) / RE; mu = max(.02, -(dx * nx + dy * ny + dz * nz)); fp = t * 2 * q / H; u = math.atan2(ny, nx) / (2 * PI) + .5; v = .5 - math.asin(min(1., max(-1., nz))) / PI
                n1 = per(ti, nx * 9, ny * 9, nz * 9); n2 = per(ti, nx * 41, ny * 41, nz * 41); n3 = per(ti, nx * 170, ny * 170, nz * 170); n4 = per(ti, nx * 640, ny * 640, nz * 640) if fp < 6 else 0.
                r, g, bl = smp(T, u, v, 0), smp(T, u, v, 1), smp(T, u, v, 2); sea = smp(T, u, v, 3); k_ = 1 + (.10 * n3 + .10 * n4) * (1 - sea); r *= k_; g *= k_; bl *= k_
                w_ = .0016 * n2 + .0007 * n3; cl = smp(T, u + w_, v + .0013 * n2, 5); cl = min(1., max(0., (cl * (1 + .30 * n3 + .22 * n4) - .10) * 1.35)); li = smp(T, u, v, 4)
                li = li * max(0., 1 + .8 * n4 + .5 * n3) if fp < 25 else li
                d = RE * math.acos(min(1., max(-1., nx * N[0] + ny * N[1] + nz * N[2]))); mus = nx * S[0] + ny * S[1] + nz * S[2]; day = min(1., max(0., (mus + .10) / .22)); day = day * day * (3 - 2 * day); du = math.exp(-((mus + .02) / .10) ** 2)
                back = dn - d; hl = 0.; df = PI * RE - d; ed = 0.; glow = 0.; wob = 7. * n2 + 3. * n3
                if back > 0:      # the wave has been here: clouds gone, lights out, dust and spray hanging
                    e = min(1., back / (10. + fp)); ht, tk = veil(ti, nx, ny, nz, N, dn, dold, ph, sh, fp); q_ = max(7., 2.2 * fp) / RE; tx, ty, tz = S[0] - nx * mus, S[1] - ny * mus, S[2] - nz * mus; tl = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-6; x2, y2, z2 = nx + tx / tl * q_, ny + ty / tl * q_, nz + tz / tl * q_; l = math.sqrt(x2 * x2 + y2 * y2 + z2 * z2); h2, _ = veil(ti, x2 / l, y2 / l, z2 / l, N, dn, dold, ph, sh, fp); slope = (ht - h2) * 62. / (q_ * RE)      # lit where it faces the sun
                    lit = min(1.75, max(.22, 1 + 1.15 * slope)) * (.72 + .28 * min(1.6, ht)); hz = 1 - math.exp(-tk); cl *= 1 - e; li *= max(0., 1 - back / 30.)
                    ax, ay, az = nx - N[0] * (nx * N[0] + ny * N[1] + nz * N[2]), ny - N[1] * (nx * N[0] + ny * N[1] + nz * N[2]), nz - N[2] * (nx * N[0] + ny * N[1] + nz * N[2]); al = math.sqrt(ax * ax + ay * ay + az * az) + 1e-9; wet = 0.
                    for m in range(3): sb = min(.8 * d, (25. + 95. * m) * (1 + .25 * n1)) / RE; x2, y2, z2 = nx - ax / al * sb + .004 * n2, ny - ay / al * sb, nz - az / al * sb + .004 * n1; l = math.sqrt(x2 * x2 + y2 * y2 + z2 * z2); wet += smp(T, math.atan2(y2, x2) / (2 * PI) + .5, .5 - math.asin(min(1., max(-1., z2 / l))) / PI, 3) / 3.
                    lit *= 1 + 1.1 * (1 - day); cr = (.50 * (1 - wet) + .60 * wet) * lit; cg = (.385 * (1 - wet) + .63 * wet) * lit; cb = (.265 * (1 - wet) + .66 * wet) * lit; bn = 1 - sea; r = r * (1 - hz) * (1 - (.25 + .30 * bn) * e) + hz * cr; g = g * (1 - hz) * (1 - (.28 + .36 * bn) * e) + hz * cg; bl = bl * (1 - hz) * (1 - (.30 + .40 * bn) * e) + hz * cb
                w = 2.5 + .75 * fp
                if dold < 0: ed = math.exp(-((back - w) / w) ** 2)
                if dold >= 0:
                    s = dold - df
                    ed = math.exp(-((s - w) / w) ** 2)
                if heat > 0:      # hot where the ring runs into itself; before that the air just behind the closing front glows and the middle is still untouched
                    x = (d if hc else df) / max(1., zz); x = ((d if hc else df) - dn_gap) / (.55 * dn_gap + 25.) if dn_gap > 0 else x
                    glow = 0. if dn_gap > 0 and x < 0 else heat * (math.exp(-x * x * 1.1) * max(.25, 1 + .32 * n3 + .28 * n4) * 3.2 + .30 * math.exp(-x / 2.4))
                cs = max(0., mus) * .92 + .05; hx, hy, hz_ = S[0] - dx, S[1] - dy, S[2] - dz; hn = math.sqrt(hx * hx + hy * hy + hz_ * hz_); sp = max(0., (nx * hx + ny * hy + nz * hz_) / hn) ** 75 * sea * (1 - cl) * (0. if back > 0 else 1.) * .13 * max(0., 1 + .35 * n2 + .25 * n3) * day; r = r * (1 - cl) + cl * .80; g = g * (1 - cl) + cl * .82; bl = bl * (1 - cl) + cl * .85
                L = cs * 1.55 * day; nm = 1 - .7 * day; tr = math.exp(-.10 / max(.06, mus + .10)); r = r * (L * (1 - .25 * du) + .055 * nm) + sp; g = g * (L * (.62 * tr + .38) * (1 - .10 * du) + .066 * nm) + sp * .9; bl = bl * (L * (.35 + .65 * tr) + .090 * nm) + sp * .7
                nt = 1 - day; q1 = li * nt * (1 - .75 * cl) * 2.6; r += q1 * 1.; g += q1 * .72; bl += q1 * .36; e = ed * (.16 + .42 * max(0., .8 + .5 * n2 + .3 * n3)); r += e * (.62 * day + .34 * nt); g += e * (.64 * day + .37 * nt); bl += e * (.68 * day + .46 * nt)
                r += glow * 1.5; g += glow * glow * .55 + glow * .50; bl += glow * glow * .22 + glow * .14
                pl = min(1. / mu, 9.); a_ = 1 - math.exp(-.045 * pl); ds = max(0., min(1., (mus + .16) / .36)); r = r * (1 - a_) + a_ * .22 * ds * (1 + 1.2 * du); g = g * (1 - a_) + a_ * .42 * ds; bl = bl * (1 - a_) + a_ * .85 * ds
            elif Da > 0 and B < 0:
                tm = -B; x, y, z = E[0] + dx * tm, E[1] + dy * tm, E[2] + dz * tm; l = math.sqrt(x * x + y * y + z * z); h = l - RE; mus = (x * S[0] + y * S[1] + z * S[2]) / l; ds = max(0., min(1., (mus + .20) / .40)); k = math.exp(-h / 14.) * 1.0; du = math.exp(-(mus / .13) ** 2); r += k * (.20 + .5 * du) * ds; g += k * .42 * ds; bl += k * .95 * ds
                d = RE * math.acos(min(1., max(-1., (x * N[0] + y * N[1] + z * N[2]) / l)))
                if heat > 0: e = heat * math.exp(-((d if hc else PI * RE - d) / max(1., zz) / 1.4) ** 2) * math.exp(-h / 25.); r += e * 2.; g += e * .9; bl += e * .3
            else:
                pass
            img[py, px, 0] += r; img[py, px, 1] += g; img[py, px, 2] += bl
def cam(c, W, H):
    e, g, f = c; E = vec(e[0], e[1]) * (RE + e[2]); G = vec(g[0], g[1]) * (RE + (g[2] if len(g) > 2 else 0)); F = G - E; F /= np.linalg.norm(F); up = np.array([0, 0, 1.]); 
    if len(e) > 3: up = vec(e[3], e[4])
    X = np.cross(F, up); X /= np.linalg.norm(X); return E, F, X, np.cross(X, F), math.tan(math.radians(f / 2)) * H / W
@lru_cache(None)
def sky(): r = np.random.default_rng(2); d = r.normal(0, 1, (9000, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); return d, .05 * r.pareto(1.6, 9000).clip(0, 14) + .02
def stars(E, F, X, Y, q, W, H):
    im = np.zeros((H, W, 3), 'f4'); d, b = sky(); z = d @ F; k = (z > .05) & ((d @ (E / np.linalg.norm(E)) > 0) | (np.linalg.norm(np.cross(d, E), axis=1) > RE + 90)); d, b, z = d[k], b[k], z[k]; x, y = W / 2 + d @ X / z / q * H / 2, H / 2 - d @ Y / z / q * H / 2; k = (x > 2) & (y > 2) & (x < W - 3) & (y < H - 3)
    for u, v, e in zip(x[k], y[k], b[k] * W / 1920): i, j = int(u), int(v); f, g = u - i, v - j; im[j, i] += e * (1 - f) * (1 - g); im[j, i + 1] += e * f * (1 - g); im[j + 1, i] += e * (1 - f) * g; im[j + 1, i + 1] += e * f * g
    return im
def state(h): return (h * V, -1., 0., 1.) if h < HALF else (math.pi * RE, (h - HALF) * V, 1.6 * math.exp(-(h - HALF) * 60 / 7.) if h - HALF < 1 else 0., 60. + 340 * (1 - math.exp(-(h - HALF) * 60 / 5.)))
def render(h, c, W, H, rate=.08):      # rate: hours in a second of film
    E, F, X, Y, q = cam(c, W, H); im = stars(E, F, X, Y, q, W, H); dn, dold, heat, zz = state(h)
    if h < HALF and HALF - h < .14: x = 1 - (HALF - h) / .14; heat = .55 * x ** 3; zz = 30 + (HALF - h) * V * .9      # it squeezes itself hotter on the way in
    if h > 12: b = h - 2 * HALF; heat, zz = (0., 1.) if b < -.14 else (.55 * (1 + b / .14) ** 3, 30 - b * V * .9) if b < 0 else (1.6 * math.exp(-b * 60 / 7.), 60. + 340 * (1 - math.exp(-b * 60 / 5.)))      # and once more when it is back over New York
    draw(W, H, E, F, X, Y, q, sun(h), vec(*NY), tex(), tiles(), dn, dold, heat, zz, h > 12, im, (h / (2.6 * rate)) % 1., min(520., .625 * V * 2.6 * rate), max(0., HALF - h if h < HALF else 2 * HALF - h if h > 12 else 0.) * V); g = cv2.GaussianBlur(np.clip(cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA) - .7, 0, 4), (0, 0), 9 * W / 1920); im += cv2.resize(g, (W, H)) * .35; return 1 - np.exp(-np.clip(im, 0, None) * 1.35)
def project(la, lo, c, W, H):      # x, y in the picture, or None behind the Earth
    E, F, X, Y, q = cam(c, W, H); p = vec(la, lo) * RE; d = p - E
    if d @ p > 0: return None
    z = d @ F; return (W / 2 + d @ X / z / q * H / 2, H / 2 - d @ Y / z / q * H / 2) if z > 0 else None
def dist(la, lo): return RE * math.acos(float(np.clip(vec(la, lo) @ vec(*NY), -1, 1)))
if __name__ == '__main__':
    O = []
    for a in sys.argv[2:]:
        h, c = a.split('|'); c = [tuple(float(v) for v in q.split(',')) for q in c.split(':')]; c[2] = c[2][0]; O.append((render(float(h), c, 960, 540)[..., ::-1] ** (1 / 2.2) * 255).astype('u1'))
    O += [O[0] * 0] * (-len(O) % 2); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(O[i:i + 2]) for i in range(0, len(O), 2)]))
