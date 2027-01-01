"""New York and the Earth from above for long-form #18 (km, z up from the Garden).   python3 gpu/lzspace.py KIND T OUT.jpg 'ex,ey,ez:tx,ty,tz:FOV' EX [W]
KIND: forty (240 dB) | isle (250 dB, a megaton on every beat) | tsar (270 dB) | coast (300 dB) | dino (330 dB: two asteroid impacts a second) | air (the air leaves) | bare (no air left)
T = seconds of film. Fronts that follow each other run together into fewer, stronger ones (a later front moves through air that is already moving), so from far away only the merged ones are drawn; isle plays in real time, the others are sped up."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']; os.chdir(H_ + '/..')
import numpy as np, cv2, oxlook as O, oxglobe as G, nbair as A; from kview import per; from tween import between; from functools import lru_cache; BEAT = 60 / 84; RE = 6371.; G.AT['ny'] = (40.7505, -73.9934); SUN = np.array([-.62, -.42, .50]); SUN /= np.linalg.norm(SUN); MT = 1.07
def blast(mt):      # km, s: where the front of one beat is
    W = mt * 1e3; r = np.geomspace(.02, 4000, 4000); x = r * 1e3 / W ** (1 / 3); p = 75000 * 290 / 4 / x * (1 + 3 * (290 / x) ** 1.3) / 101325; U = .343 * np.sqrt(1 + 6 / 7 * np.minimum(p, 3e4)); return r, p * 101.325, np.r_[0, np.cumsum(np.diff(r) / (.5 * (U[1:] + U[:-1])))]
_i = A.Crash.__init__
def crash(s, i): _i(s, i); s.E = MT * 4.184e15; s.Rc = .55; s.Rf = 1.; s.r, s.p, s.t = blast(MT * 2.5)
def shells(L, D, E, R, c, F, ground=None):      # as in lzview.py; D = distance along the ray
    H, W = L.shape[:2]; r_ = R.reshape(-1, 3).astype('f8'); d = D.reshape(-1); q = np.array(E, float) - np.array(c, float); B = r_ @ q; qq = q @ q; out = np.zeros(len(r_))
    for r, s in F:
        if s < .004: continue
        w = .02 * r; d2 = B * B - qq + r * r; ok = d2 > 0; sq = np.sqrt(np.maximum(d2, 0)); s3 = np.sqrt(np.maximum(0, B * B - qq + (r - w) ** 2))
        for t0, t1 in ((-B - sq, -B - s3), (-B + s3, -B + sq)): hit = ok & (t1 > 0) & (t0 < d); out += s * np.where(hit, 1 - np.exp(-np.maximum(0, np.minimum(t1, d) - np.maximum(t0, 0)) / (3.6 * w)), 0)
    a = np.clip(.42 * (1 - np.exp(-2. * out)), 0, .42).reshape(H, W, 1); return L * (1 - a) + a * np.float32([.80, .88, 1.]) * .75
def rings(L, D, E, R, F, glow=(1.5, 1.05, .74)):      # fronts on the ground seen from space: a bright line with a darker trough behind it
    H, W = L.shape[:2]; P = np.array(E, float) + R * D[..., None]; ok = D < 1e7; x, y, z = P[..., 0], P[..., 1], P[..., 2] + RE; d = RE * np.arctan2(np.hypot(x, y), z); ti = G.tiles(); n = np.zeros((H, W), 'f4'); u = np.stack([x, y, z], -1) / RE * 46; n = noise(ti, u.reshape(-1, 3).astype('f4')).reshape(H, W); o = L.copy()
    n2 = noise(ti, (u * 3.1).reshape(-1, 3).astype('f4')).reshape(H, W)
    for r, s, w in F:      # sharp outside, fading inward
        q = (r * (1 + .010 * n + .004 * n2) - d) / w; f = np.clip(q * 5 + 1, 0, 1) * np.exp(-np.maximum(q, 0) * 1.5) * ok; a = s * f * np.clip(.75 + .28 * n + .22 * n2, .15, 1.4); o = o * (1 - np.clip(.8 * a, 0, .9)[..., None]) + a[..., None] * np.float32(glow)
    return o
from numba import njit, prange
@njit(parallel=True, fastmath=True)
def noise(ti, u):
    o = np.empty(len(u), 'f4')
    for i in prange(len(u)): o[i] = per(ti, u[i, 0], u[i, 1], u[i, 2]) * .6 + per(ti, u[i, 0] * 2.7, u[i, 1] * 2.7, u[i, 2] * 2.7) * .4
    return o
def burn(L, D, E, R, r, q=1.):      # what the fronts have gone over: dark rubble, still glowing near the middle
    H, W = L.shape[:2]; P = np.array(E, float) + R * D[..., None]; d = RE * np.arctan2(np.hypot(P[..., 0], P[..., 1]), P[..., 2] + RE); z = max(.4, r / 7); ti = G.tiles(); v = (P / z * 4).reshape(-1, 3).astype('f4'); v[:, 2] = 0; v = np.clip(v, -1e5, 1e5); n = noise(ti, v).reshape(H, W) + .7 * noise(ti, v * 4.3).reshape(H, W); a = (np.clip((r * (1 + .05 * n) - d) / (.16 * r + 1e-3), 0, 1) ** .7 * (D < 1e7))[..., None] * q; g = L.mean(-1, keepdims=True); c = (g * .45 + .030) * np.float32([1.15, .92, .72]) * (1 + .30 * n[..., None]); e = np.exp(-(d / (.45 * r + 1e-3)) ** 2)[..., None] * np.clip(.25 + .5 * n[..., None], 0, 1.5); return L * (1 - a) + a * (c + e * np.float32([.50, .15, .03]))
def gas(d, t, mag, k, e, g, fov, W, H, dep, off=(0, 0, 0), sun=(1.25, 1.12, .95), sky=(.10, .12, .16), cold=None, L=300., e0=.03, box=0.):
    N = len([q for q in os.listdir(d) if q[0].isdigit()])
    def lay(j):
        q = O.load(f'{d}/{int(j):04d}.npz')
        if min(q['T'].shape) < 8: return np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4')
        if box:      # nothing may reach the walls of the simulated box
            X = [(np.arange(m) + .5) * float(q['h']) + o for m, o in zip(q['T'].shape, np.asarray(q['lo']))]; rr = np.sqrt(X[0][:, None, None] ** 2 + X[1][None, :, None] ** 2 + X[2][None, None] ** 2); w = np.clip((box - rr) / (.3 * box), 0, 1); w = (w * w * (3 - 2 * w)).astype('f4'); q['so'] *= w; q['T'] = 290 + (q['T'] - 290) * w
        if cold: q['T'] = np.minimum(q['T'], cold)
        q['h'] = float(q['h']) * mag; q['lo'] = np.asarray(q['lo']) * mag + np.array(off); q['d0'] = q['d0'] * mag; q['d1'] = q['d1'] * mag; return O.view(q, e, g, fov, W, H, k / mag, dep=np.minimum(dep, 1e8).astype('f4'), sund=SUN, sun=sun, sky=sky, alb=.30 if not cold else .85, L=L * mag, cold=.8 if not cold else 1., gself=.22, e0=e0)
    i = min(max(t * 30, 0), N - 1.01); return between(lay, i, N) if i > 0 else lay(0)
@njit(parallel=True, fastmath=True)
def rocky(u, mu, sea, ti, out):
    for i in prange(len(u)):
        if mu[i] < -1: continue
        x, y, z = u[i, 0], u[i, 1], u[i, 2]; f = lambda a, b, c: per(ti, a * 20, b * 20, c * 20) + .55 * per(ti, a * 55, b * 55, c * 55) + .35 * per(ti, a * 150, b * 150, c * 150) + .22 * per(ti, a * 420, b * 420, c * 420); n = f(x, y, z); dn = f(x + .0012, y + .0008, z + .0006) - n; l = max(0., mu[i] * (1 + .25 * n) + .55 * dn * (1 - .5 * mu[i])) * min(1., max(0., mu[i] * 9)); k = .17 + .035 * n; s = sea[i]; out[i, 0] = l * (k * (1 - s) + .11 * s) * 3.1; out[i, 1] = l * (k * .86 * (1 - s) + .10 * s) * 3.1; out[i, 2] = l * (k * .74 * (1 - s) + .098 * s) * 3.1
def bare(e, g, fov, W, H):      # no air, no water: hard shadows, black sky
    F = (g - e) / np.linalg.norm(g - e); X = np.cross(F, [0, 0, 1.]); X /= np.linalg.norm(X); Y = np.cross(X, F); img = np.asarray(G.stars(e, F, X, Y, math.tan(math.radians(fov) / 2) * H / W, W, H), 'f4') * .8; E, R, ln = O.rays(e, g, fov, W, H); o = E + np.array([0, 0, RE]); B = R @ o; disc = B * B - o @ o + RE * RE; hit = (disc > 0) & (B < 0); t = -B - np.sqrt(np.maximum(disc, 0)); P = (o + R * t[..., None]) / RE; q = P @ G.frame_(*G.AT['ny']); T = G.tex(); u = np.arctan2(q[..., 1], q[..., 0]) / (2 * np.pi) + .5; v = .5 - np.arcsin(np.clip(q[..., 2], -1, 1)) / np.pi; sea = cv2.remap(np.ascontiguousarray(T[..., 3]).astype('f4'), (u * T.shape[1]).astype('f4'), (v * T.shape[0]).astype('f4'), cv2.INTER_LINEAR); out = np.zeros((H * W, 3), 'f4'); rocky(q.reshape(-1, 3).astype('f4'), np.where(hit, P @ SUN, -9.).reshape(-1).astype('f4'), np.clip(sea, 0, 1).reshape(-1).astype('f4') / max(1., float(sea.max())), G.tiles(), out); return np.where(hit[..., None], out.reshape(H, W, 3), img), np.where(hit, t, 1e9)
def far_tsar(t): return 42 * max(0, t) ** .8
def render(kind, t, c, W, H, ring=1.):
    e, g, fov = c; e, g = np.array(e, float), np.array(g, float); E, R, ln = O.rays(e, g, fov, W, H)
    if kind in ('isle', 'forty'):
        MT, gs = (1.07, .0062) if kind == 'isle' else (.107, .0030)
        A.Crash.__init__ = crash; img, dep, s = A.render(1, -1., (tuple(e), tuple(g), fov), W, H, cloud=False, real=1, sun=tuple(SUN)); D = dep * ln; r, p, T = blast(MT); F = []
        for b in range(int(t / BEAT) + 1):
            x = t - b * BEAT
            if x > .02: q = float(np.interp(x, T, r)); F.append((q, min(.5, .30 * (float(np.interp(q, r, p)) / 20) ** .4) * min(1, max(0, 1.3 - q / 30))))
        first = float(np.interp(max(0, t), T, r)) if t > 0 else 0.; img = burn(img, D, E, R, first) if first > .05 else img; f, a = gas('out/ox/pool', t * .7 + .1, gs, .10, e, g, fov, W, H, dep); return shells(img * (1 - a[..., None]) + f, D, E, R, (0, 0, 0), F)
    if kind == 'bare': return bare(e, g, fov, W, H)[0]
    if kind == 'tsar':      # three Tsar Bombas a second; satellite map
        A.Crash.__init__ = crash; r, p, T = blast(300.); x_ = float(np.interp(far_tsar(t), r, T)) if t > 0 else -1.; img, dep, s = A.render(1, -1., (tuple(e), tuple(g), fov), W, H, cloud=False, real=1, sun=tuple(SUN)); D = dep * ln; F = []
        for b in range(int(t / BEAT) + 1):
            x = t - b * BEAT
            if x > .03: q = far_tsar(x); F.append((q, .85 * min(1, x / .3), .05 * q + .6))
        img = burn(img, D, E, R, far_tsar(t)) if t > .03 else img; img = rings(img, D, E, R, F); f, a = gas('out/ox/peak', t * .8 + .2, .030, .10, e, g, fov, W, H, dep); img = img * (1 - a[..., None]) + f; return shells(img, D, E, R, (0, 0, 0), [(q, .22 * max(0, 1 - q / 90)) for q, _, _ in F if q < 90])
    K = dict(tsar=(1., .8, .05), coast=(1.25, .8, .02), dino=(1.5, .7, 0.), air=(1., .6, 0.), bare=(1., 0., 0.))[kind]; far = dict(tsar=lambda t: 110 * max(0, t) ** .8, coast=lambda t: 1500 * max(0, t) ** .75, dino=lambda t: 3400 * max(0, t) ** .8, air=lambda t: 3e4, bare=lambda t: 3e4)[kind]; fr = far(t); S = SUN if kind != 'bare' else SUN
    img = bare(e, g, fov, W, H)[0] if kind == 'air' else G.render('ny', max(t, 0), (e, g, fov), W, H, sun=tuple(SUN), front=fr if t > 0 else 0., heat=K[1] * (math.exp(-max(0, t) / 5.) if kind in ('air',) else 1.) + (.0 if kind != 'dino' else .25), clear=0., fire=False)
    f_ = (g - e) / np.linalg.norm(g - e); B = R @ (E + [0, 0, RE]); disc = B * B - (np.sum((E + [0, 0, RE]) ** 2) - RE * RE); D = np.where((disc > 0) & (B < 0), -B - np.sqrt(np.maximum(disc, 0)), 1e9); dep = D / ln; BE = dict(tsar=3.2, coast=2.2, dino=1.2).get(kind)
    if BE and t > 0:      # merged fronts, one on every second beat of the music
        F = []
        for b in range(int(t / (2 * BEAT)) + 1):
            x = t - b * 2 * BEAT
            if x > .03: r = far(x); F.append((r, K[0] * ring * min(1, 1.5 * x) * (.9 if b else 1.), .035 * r + dict(tsar=1.5, coast=10, dino=40)[kind]))
        img = rings(img, D, E, R, F)
    if kind == 'tsar': f, a = gas('out/ox/peak', t * .8 + .2, .055, .10, e, g, fov, W, H, dep); img = img * (1 - a[..., None]) + f
    if kind == 'coast': f, a = gas('out/ox/peak', t * .7 + .2, .42, .10, e, g, fov, W, H, dep); img = img * (1 - a[..., None]) + f
    if kind == 'dino': f, a = gas('out/ox/lake', t * .8 + .15, 63.71, .16, e, g, fov, W, H, dep, off=(0, 0, -RE), L=30., box=0.); img = img * (1 - a[..., None]) + f
    if kind == 'air':
        f, a = gas('out/ox/seas', t * .6 + .25, 63.71, .0042 * max(.02, 1 - t / 6.6) ** 1.3, e, g, fov, W, H, dep, off=(0, 0, -RE), sun=(1.1, 1.2, 1.35), sky=(.05, .07, .12), cold=420., L=46., e0=.02, box=262.); img = img * (1 - a[..., None]) + f * np.float32([.72, .88, 1.1]); F = []
        for b in range(int((t + 6) / BEAT) + 1):
            x = t + 6 - b * BEAT; r = RE * (1.02 + .62 * x)
            if .1 < x and r < .72 * np.linalg.norm(E + [0, 0, RE]): F.append((r, .13 * 1.8 * ring * min(1, x / .3) * (RE * 1.5 / r) ** 1.7 * max(0, 1 - t / 6.6)))
        img = shells(img, D, E, R, (0, 0, -RE), F)
    return img
if __name__ == '__main__':
    kind, t, out, c, ex = sys.argv[1:6]; W = int(sys.argv[6]) if len(sys.argv) > 6 else 800; e, g, f = c.split(':'); L = render(kind, float(t), (eval(e), eval(g), float(f)), W, W * 9 // 16); cv2.imwrite(out, (O.film(O.bloom(L * float(ex)))[..., ::-1] * 255).astype('u1')); print('SAVED', out[-12:], flush=True)
