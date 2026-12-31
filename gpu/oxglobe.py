"""The Earth from space for long-form #17, with the simulated plasma in front of it.   python3 gpu/oxglobe.py KIND T OUT.jpg 'ex,ey,ez:tx,ty,tz:FOV' EX [W]
Kilometres; z = straight up from the place (KIND burj: Dubai, lake: Lake Michigan, seas: the Pacific side); the middle of the Earth is at (0, 0, -6371). T = seconds of film in that scene."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']; os.chdir(H_ + '/..')
import numpy as np, cv2, oxlook as O; from numba import njit, prange; from functools import lru_cache; from nbglobe import tex, tiles, smp, stars; from kview import per; RE = 6371.
AT = dict(burj=(25.197, 55.274), lake=(43.9, -87.0), seas=(8., -150.), peak=(27.988, 86.925))
def frame_(la, lo): a, o = math.radians(la), math.radians(lo); return np.array([[-math.sin(o), math.cos(o), 0], [-math.sin(a) * math.cos(o), -math.sin(a) * math.sin(o), math.cos(a)], [math.cos(a) * math.cos(o), math.cos(a) * math.sin(o), math.sin(a)]])      # rows: east, north, up
@lru_cache(None)
def mask(kind):      # which water has changed
    w = np.fromfile('cine/tex/earth.raw', 'u1').reshape(2048, 4096, 4)[..., 3].astype('f4') / 255.; h, W = w.shape; la, lo = 90 - (np.arange(h) + .5) / h * 180, (np.arange(W) + .5) / W * 360 - 180
    if kind == 'lake': b = ((la > 41.5) & (la < 46.15))[:, None] & ((lo > -88.2) & (lo < -84.75))[None]; n = cv2.connectedComponentsWithStats((w * b > .4).astype('u1')); k = 1 + n[2][1:, 4].argmax() if n[0] > 1 else 0; return cv2.GaussianBlur((n[1] == k).astype('f4') if k else w * b, (0, 0), .8)
    return w if kind == 'seas' else w * 0
@njit(fastmath=True, parallel=True)
def draw(W, H, E, M, F, X, Y, q, S, T, K, ti, img, dep, glow, front, heat, clear):      # E in the frame of the place, M turns it into Earth coordinates
    for py in prange(H):
        for px in range(W):
            a = (2 * (px + .5) / W - 1) * q; b = (1 - 2 * (py + .5) / H) * q * H / W; dx, dy, dz = F[0] + a * X[0] + b * Y[0], F[1] + a * X[1] + b * Y[1], F[2] + a * X[2] + b * Y[2]; l = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= l; dy /= l; dz /= l
            ox, oy, oz = E[0], E[1], E[2] + 6371.; B = ox * dx + oy * dy + oz * dz; C = ox * ox + oy * oy + oz * oz; disc = B * B - C + 6371. ** 2; r = g = bl = 0.; dep[py, px] = 1e9
            if disc > 0 and B < 0:
                t = -B - math.sqrt(disc); dep[py, px] = t / l; x, y, z = (ox + dx * t) / 6371., (oy + dy * t) / 6371., (oz + dz * t) / 6371.; mus = x * S[0] + y * S[1] + z * S[2]; mu = max(.03, -(x * dx + y * dy + z * dz)); day = min(1., max(0., mus * 6 + .4))
                u, v, w = M[0, 0] * x + M[1, 0] * y + M[2, 0] * z, M[0, 1] * x + M[1, 1] * y + M[2, 1] * z, M[0, 2] * x + M[1, 2] * y + M[2, 2] * z; tu, tv = math.atan2(v, u) / 6.2831853 + .5, .5 - math.asin(max(-1., min(1., w))) / 3.14159265
                r, g, bl = smp(T, tu, tv, 0), smp(T, tu, tv, 1), smp(T, tu, tv, 2); sea = smp(T, tu, tv, 3); cl = smp(T, tu, tv, 5); li = smp(T, tu, tv, 4); k = K[min(2047, int(tv * 2048)), int(tu * 4096) % 4096]; kk = smp(K.reshape(2048, 4096, 1), tu, tv, 0); d = 6371. * math.acos(min(1., max(-1., z)))
                n = per(ti, u * 210, v * 210, w * 210) * .5 + per(ti, u * 570, v * 570, w * 570) * .35; n2 = per(ti, u * 60, v * 60, w * 60); be = 0.
                if front > 0: be = min(1., max(0., (front - d) / (60. + .02 * front) + .35 * n2 * .5))
                cl *= (1 - be) * (1 - clear * kk); L = max(0., mus) * 1.45 * day; hx, hy, hz = S[0] - dx, S[1] - dy, S[2] - dz; hn = math.sqrt(hx * hx + hy * hy + hz * hz); sp = max(0., (x * hx + y * hy + z * hz) / hn) ** 70 * sea * (1 - cl) * .22 * day * (1 - be)
                if be > 0: s_ = .55 + .3 * n; r, g, bl = r * (1 - be) + be * .10 * s_, g * (1 - be) + be * .07 * s_, bl * (1 - be) + be * .055 * s_
                r, g, bl = (r * (1 - cl) + cl * .8) * (L + .004) + sp, (g * (1 - cl) + cl * .82) * (L + .005) + sp * .92, (bl * (1 - cl) + cl * .85) * (L + .008) + sp * .8; e = li * (1 - day) * (1 - cl) * .5 * (1 - be); r += e; g += e * .72; bl += e * .36
                if be > 0 and heat > 0: e = be * heat * max(0., .55 + .5 * n + .4 * n2) * math.exp(-max(0., front - d) / (.22 * front + 60)); r += e * .9; g += e * .30; bl += e * .06
                if front > 0: ed = math.exp(-((d - front) / (9. + .006 * front)) ** 2) * heat; r += ed * 2.2; g += ed * 1.5; bl += ed * .9
                if kk > .01 and glow > 0: e = glow * kk * max(.35, 1 + .22 * n + .16 * n2); r += e; g += e * min(.95, .45 + .10 * e); bl += e * min(.80, .13 + .09 * e)
                pl = min(1 / mu, 11.); at = 1 - math.exp(-.05 * pl); ds = max(0., min(1., (mus + .14) / .34)); r = r * (1 - at) + at * .20 * ds; g = g * (1 - at) + at * .42 * ds; bl = bl * (1 - at) + at * .90 * ds
            elif B < 0:
                h = math.sqrt(max(0., C - B * B)) - 6371.; tm = -B; mus = ((ox + dx * tm) * S[0] + (oy + dy * tm) * S[1] + (oz + dz * tm) * S[2]) / 6400.; ds = max(0., min(1., (mus + .18) / .36)); k_ = math.exp(-h / 16.) * .9; r = k_ * .22 * ds; g = k_ * .45 * ds; bl = k_ * 1. * ds
                if h > 40: k_ = 0.
            img[py, px, 0] += r; img[py, px, 1] += g; img[py, px, 2] += bl
def fires(kind, t, spin=0.):
    n, rate, mag, k, L = dict(peak=('peak', 1., 2.2, .10 / 2200, 580.), burj=('dome', 1., .40, .10 / 400, 105.), lake=('lake', 1., 63.71, .16 / 63710, 1.9e3), seas=('seas', 1., 63.71, .16 / 63710, 2.1e3))[kind]; d = 'out/ox/' + os.environ.get('FT_' + kind, n); N = len([q for q in os.listdir(d) if q[0].isdigit()]); j = int(round(min(max(t * 30 * rate, 0), N - 1))); q = O.load(f'{d}/{j:04d}.npz')
    if kind in ('seas', 'lake'):      # nothing may reach the walls of the simulated box
        a, b, c = [(np.arange(m) + .5) * float(q['h']) + o for m, o in zip(q['T'].shape, np.asarray(q['lo']))]; ed = 1.
        for v, ax in ((a, 0), (b, 1), (c, 2)): w = np.clip(np.minimum(v - v[0], v[-1] - v) / 38., 0, 1); w = (w * w * (3 - 2 * w)).reshape([-1 if i == ax else 1 for i in range(3)]); ed = ed * w
        if kind == 'seas': rr = np.sqrt(a[:, None, None] ** 2 + b[None, :, None] ** 2 + c[None, None] ** 2); w = np.clip((250 - rr) / 60, 0, 1); ed = ed * w * w * (3 - 2 * w)
        q['T'] = (290 + (q['T'] - 290) * ed).astype('f4'); q['so'] = (q['so'] * ed).astype('f4')
    q['h'] = float(q['h']) * mag; q['lo'] = np.asarray(q['lo']) * mag + ([0, 0, -RE] if kind in ('lake', 'seas') else 0); q['d0'] = q['d0'] * mag; q['d1'] = q['d1'] * mag; return q, k * 1000, L      # kilometres
def render(kind, t, c, W, H, sun=(-.55, -.35, .55), glow=0., front=0., heat=1., clear=0., fire=True, tf=None):
    e, g, fov = c; e, g = np.array(e, float), np.array(g, float); F = g - e; F /= np.linalg.norm(F); up = np.array([0, 0, 1.]) if abs(F[2]) < .95 else np.array([0, 1., 0]); X = np.cross(F, up); X /= np.linalg.norm(X); Y = np.cross(X, F); q = math.tan(math.radians(fov) / 2); S = np.array(sun, float); S /= np.linalg.norm(S); img, dep = np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4')
    st = np.asarray(stars(e, F, X, Y, q * H / W, W, H), 'f4'); img += st * .5; draw(W, H, e, frame_(*AT[kind]), F, X, Y, q, S, tex(), mask(kind), tiles(), img, dep, glow, front, heat, clear); img[dep < 1e8] -= 0
    if fire and (tf if tf is not None else t) >= 0:
        z, k, L = fires(kind, tf if tf is not None else t)
        if min(z['T'].shape) >= 8:
            R, _, ln = O.rays(e, g, fov, W, H); f, a = O.view(z, e, g, fov, W, H, k, dep=np.minimum(dep, 1e8), sund=S, sun=(1.2, 1.12, 1.), sky=(.03, .04, .06), alb=.30, L=L, gself=.25, cold=.55, e0=.02); img = img * (1 - a[..., None]) + f
    return img
if __name__ == '__main__':
    kind, t, out, c, ex = sys.argv[1:6]; W = int(sys.argv[6]) if len(sys.argv) > 6 else 960; e, g, f = c.split(':'); o = eval('dict(' + os.environ.get('O', '') + ')'); L = render(kind, float(t), (eval(e), eval(g), float(f)), W, W * 9 // 16, **o); cv2.imwrite(out, (O.film(O.bloom(L * float(ex)))[..., ::-1] * 255).astype('u1'))
