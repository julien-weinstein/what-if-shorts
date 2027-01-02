"""Two more scenes in space for long-form #20.   python3 gpu/sbmore.py OUT W EX 'KIND,t|ex,ey,ez:tx,ty,tz:FOV' ..   km
sats   14,000 satellites on their real kinds of orbits (most at 550 km), played 1,000 times faster; the 8,389 km blade whirls from the middle of the USA and clears the sky that can be seen from there (to 2,700 km away); the wreckage then runs along the orbits and hits the rest (in truth this takes years)
mars   frame round the middle of Mars; the Earth lies towards -x; slowed down while the blade passes, then sped up as in `moon` of sbplanet.py"""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]; os.chdir(H_ + '/..'); os.environ.setdefault('NUMBA_NUM_THREADS', '4')
import numpy as np, cv2, sbblade as SB, oxlook as O, oxglobe as G, sbplanet as P; from numba import njit, prange; from functools import lru_cache
RE, MU, RMA = 6371., 398600., 3389.5; WT0, WT1, TURNS = .7, 2.9, 7.
@lru_cache(None)
def fleet():
    r = np.random.default_rng(8); n = 14000; k = r.random(n); alt = np.where(k < .72, 550 + 12 * r.normal(0, 1, n), np.where(k < .82, 1200 + 15 * r.normal(0, 1, n), r.uniform(480, 900, n))); inc = np.radians(np.where(k < .45, 53., np.where(k < .6, 43., np.where(k < .72, 70., np.where(k < .82, 87.9, np.where(k < .93, 97.6, r.uniform(30, 82, n))))))); pl = np.round(r.random(n) * 72) / 72 * 2 * math.pi; ph = r.random(n) * 2 * math.pi; a = RE + alt; w = np.sqrt(MU / a ** 3) * 1000.      # a turn of the hand in 1/1000 of the time
    # the Earth's axis in the frame of the picture (z = 39 N, 98 W)
    ax = np.array([0, math.cos(math.radians(39)), math.sin(math.radians(39))]); e1 = np.array([1., 0, 0]); e2 = np.cross(ax, e1); nd = np.cos(pl)[:, None] * e1 + np.sin(pl)[:, None] * e2; q = np.cross(ax, nd); v = np.cos(inc)[:, None] * q + np.sin(inc)[:, None] * ax; return a, w, ph, nd, v
def where(t, a, w, ph, nd, v): u = ph + w * t; return a[:, None] * (np.cos(u)[:, None] * nd + np.sin(u)[:, None] * v)
def hand(t):      # the whirl: round and round, from the horizon up
    s = np.clip((t - WT0) / (WT1 - WT0), 0, 1); az = 2 * math.pi * TURNS * s + .6; el = np.radians(-2 + 92 * s ** 1.3); return np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)])
@lru_cache(None)
def deaths():
    a, w, ph, nd, v = fleet(); n = len(a); r = np.random.default_rng(3); T = np.full(n, 1e9); H0 = np.array([0, 0, RE])
    for t in np.arange(WT0, WT1, .01):      # swept: everything under the elevation the blade has reached has been passed
        s = (t - WT0) / (WT1 - WT0); el = math.radians(-2 + 92 * s ** 1.3); p = where(t, a, w, ph, nd, v) - H0; d = p / np.linalg.norm(p, axis=1, keepdims=True); e = np.arcsin(d[:, 2]); k = (e > math.radians(-2)) & (e < el) & (e > el - .25) & (T > 1e8); T[k] = t
    first = T < 1e8; m = np.flatnonzero(~first); u = r.random(len(m)); T[m] = WT1 + .6 + 1.05 * np.log((u * .995 + .004) / (1 - u * .995)) + 2.9; T[m] = np.maximum(T[m], WT1 + .1 + .5 * r.random(len(m))); print('swept', first.sum(), 'of', n); return T
@lru_cache(None)
def wreck(k=14):
    a, w, ph, nd, v = fleet(); T = deaths(); n = len(a); r = np.random.default_rng(5); i = np.repeat(np.arange(n), k); dv = r.normal(0, .055, len(i)); da = r.normal(0, 26, len(i)) * (1 + 2 * (r.random(len(i)) > .8)); tl = r.normal(0, .035, len(i)); N = np.cross(nd, v); v2 = v[i] + N[i] * tl[:, None]; v2 /= np.linalg.norm(v2, axis=1, keepdims=True); return i, dv, da, v2
def splat(I, z, e, F, X, Y, q, p0, p1, col, size, hid=True):      # points drawn as short lines from p0 to p1
    H, W = I.shape[:2]; E0 = e + [0, 0, 0]; G_ = np.zeros((H * W, 3), 'f4')
    for s in np.linspace(0, 1, 5):
        p = p0 * (1 - s) + p1 * s; d = p - E0; f = d @ F; px = W / 2 + d @ X / f / q * W / 2 - .5; py = H / 2 - d @ Y / f / q * W / 2 - .5; k = (f > 0) & (px > 1) & (py > 1) & (px < W - 3) & (py < H - 3); i, j = px[k].astype(int), py[k].astype(int); ok = z[j, i] > f[k] - 30; i, j, fx, fy, c = i[ok], j[ok], (px[k] - px[k].astype(int))[ok], (py[k] - py[k].astype(int))[ok], (col[k] * size[k][:, None])[ok] / 5
        for u, v, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): m = (j + v) * W + i + u; [np.add.at(G_[:, h], m, c[:, h] * w) for h in range(3)]
    G_ = G_.reshape(H, W, 3); kk = W / 1920; return I + cv2.GaussianBlur(G_, (0, 0), .75 * kk) * 1.3 + cv2.GaussianBlur(G_, (0, 0), 4 * kk) * .8
def sats(t, c, W, H, dt, on=1.):
    I = G.render('cut', 0, c, W, H, sun=(.75, -.55, .30), fire=False).copy() * .8; e, d, l, q = P.rays(c, W, H); E = e + [0, 0, RE]; dn = d / l[..., None]; B = dn @ E; di = B * B - E @ E + RE * RE; hit = (di > 0) & (B < 0); z = np.where(hit, (-B - np.sqrt(np.maximum(di, 0))) / l, 1e9); _, F, X, Y, _ = P.cam(c); a, w, ph, nd, v = fleet(); T = deaths(); S = np.array([.75, -.55, .30]); S /= np.linalg.norm(S); k = (W / 1920) ** 2; r = np.random.default_rng(1); tw = r.random(len(a))
    al = t < T; p0, p1 = where(t - dt * .05, a, w, ph, nd, v), where(t + dt * .05, a, w, ph, nd, v); lit = np.where((p0 @ S > 0) | (np.linalg.norm(p0 - (p0 @ S)[:, None] * S, axis=1) > RE), 1., .25); C0 = np.float32([.80, .92, 1.15]) * (1.5 + 2.2 * tw[:, None] ** 3) * lit[:, None] * al[:, None]; o = np.array([0, 0, RE]); I = splat(I, z, E, F, X, Y, q, p0, p1, C0, np.full(len(a), 2.4 * k))
    ag = t - T; f = (ag > 0) & (ag < .35)
    if f.any(): I = splat(I, z, E, F, X, Y, q, p0[f], p1[f], np.float32([6., 3.2, 1.2]) * ((1 - ag[f] / .35) ** 2)[:, None], np.full(f.sum(), 9. * k))
    i, dv, da, v2 = wreck(); ag = t - T[i]; f = ag > 0
    if f.any(): i = i[f]; g = ag[f]; tau = 1 - np.exp(-g / .8); u = ph[i] + w[i] * t + dv[f] * g * 1.1; rr = a[i] + da[f] * tau; q0 = rr[:, None] * (np.cos(u)[:, None] * nd[i] + np.sin(u)[:, None] * v2[f]); u2 = u + w[i] * dt * .5; q1 = rr[:, None] * (np.cos(u2)[:, None] * nd[i] + np.sin(u2)[:, None] * v2[f]); h = np.exp(-g / .7)[:, None]; I = splat(I, z, E, F, X, Y, q, q0, q1, np.float32([.50, .44, .38]) + h * np.float32([2.4, .9, .2]), np.full(len(g), .62 * k))
    if on > 0 and t < WT1 + .25:
        gl = min(1., (WT1 + .25 - t) / .25); n = 1 if t < WT0 else 18; L = [(np.array([0, 0, 1.]), hand(t + dt * s * .5), 8388.6, 2.) for s in (np.linspace(-.5, .5, n) if n > 1 else (0.,))]; I = SB.blade(I, z, e, np.array(c[1], float), c[2], L, rmin=1.8, gain=gl)
    return I
@lru_cache(None)
def marstex(): a = np.fromfile('cine/tex/planets.raw', 'u1')[:5 * 2048 * 1024 * 4].reshape(5, 1024, 2048, 4); return cv2.resize((a[MARS][..., :3].astype('f4') / 255.) ** 2.1, (8192, 4096), interpolation=cv2.INTER_CUBIC)
MARS = 2
def mars(t, c, W, H, dt):      # t = seconds of film; blade crosses between 1.0 and 1.5
    sun = np.array([-.55, -.70, .38]); sun /= np.linalg.norm(sun); n = np.array([.14, 0., 1.]); n /= np.linalg.norm(n); e, d, l, q, hit, dist, p = P.ball(c, W, H, np.zeros(3), RMA, sun); u = p / RMA; lo = np.arctan2(u[..., 1], u[..., 0]) + 2.2; la = np.arcsin(np.clip(u[..., 2], -1, 1)); T = marstex(); mx, my = ((lo / (2 * math.pi) % 1) * 8191).astype('f4'), ((.5 - la / math.pi) * 4095).astype('f4'); al = cv2.remap(T, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); n1, n2 = P.nz(p, 420.), P.nz(p, 130.); g1 = P.nz(p + sun * 14, 130.) - n2; g2 = P.nz(p + sun * 5, 46.) - P.nz(p, 46.); al = np.clip(al * (1 + .10 * n1 + .07 * n2)[..., None], 0, 1); mu = np.clip(u @ sun, 0, 1); sh = np.clip(1 - .55 * g1 - .45 * g2, .4, 1.6); I = np.where(hit[..., None], al * (mu * sh * 1.9 + .005)[..., None], 0).astype('f4')
    B = (d / l[..., None]) @ e; cl = np.sqrt(np.maximum(e @ e - B * B, 0)); rim = np.where(hit, .10 * np.exp(-(np.sqrt(np.maximum(0, RMA ** 2 - np.minimum(cl, RMA) ** 2))) / 500), np.exp(-(cl - RMA) / 32) * .20); pc = e + (d / l[..., None]) * (-B)[..., None]; I += (rim * np.clip(pc @ sun / RMA * 2 + .4, 0, 1))[..., None] * np.float32([.9, .62, .46])
    st = ~hit & (cl > RMA * 1.02); r = np.random.default_rng(3); s = r.normal(0, 1, (5200, 3)); s /= np.linalg.norm(s, axis=1, keepdims=True); m = .035 * r.pareto(1.4, 5200).clip(0, 12) + .02; _, F, X, Y, _ = P.cam(c); v = s @ F; k = v > .05; px = (W / 2 + s[k] @ X / v[k] / q * W / 2).astype(int); py = (H / 2 - s[k] @ Y / v[k] / q * W / 2).astype(int); ok = (px >= 0) & (py >= 0) & (px < W) & (py < H); ok[ok] &= st[py[ok], px[ok]]; np.add.at(I, (py[ok], px[ok]), m[k][ok][:, None] * np.float32([.95, .97, 1.])); z = np.where(hit, dist / l, 1e9)
    y = (np.clip((t - .8) / .9, 0, 1) * 2 - 1) * 5200; done = np.clip((y - p[..., 1]) / 40, 0, 1) * hit; ag = max(0., t - 1.3); I = np.where(hit[..., None], P.seam(I, p, RMA, dist, q, W, n, done, .8 + 16 * min(1, ag / 6), heat=1.), I)
    if ag > .1: o = np.zeros((H, W, 3)); aa = np.zeros((H, W)); RM = 1737.4; k = RM / RMA; P.fan(W, H, e * k, F, X, Y, q, n, 230 * ag, G.tiles(), np.where(hit, dist, 1e9) * k, o, aa, max(.3, 1.4 - ag / 6)); o[..., 1] *= .84; o[..., 2] *= .68; I = I * (1 - aa[..., None]) + o
    if t < 1.9: ys = [(np.clip((t + dt * s - .8) / .9, 0, 1) * 2 - 1) * 5200 for s in np.linspace(-.5, .5, 9)]; L = [(np.array([-9e4, v, 9e4 * .14]), np.array([1., 0, -.14]) / math.hypot(1, .14), 2.0e5, 1.2) for v in ys if abs(v) < 5150]; I = SB.blade(I, z, e, np.array(c[1], float), c[2], L, ww=np.full(len(L), 1 / 9.), rmin=2.) if L else I
    return I
def render(kind, t, c, W, H, dt=1 / 30, on=1.): c = (np.array(c[0], float), np.array(c[1], float), c[2]); return sats(t, c, W, H, dt, on) if kind == 'sats' else mars(t, c, W, H, dt)
if __name__ == '__main__':
    out, W, ex = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); H = W * 9 // 16
    for j, a in enumerate(sys.argv[4:]): t, c = a.split('|'); k, t = t.split(','); e, g, v = c.split(':'); t0 = time.time(); I = render(k, float(t), (eval(e), eval(g), float(v)), W, H); x = O.film(O.bloom(I.astype('f4') * ex)); cv2.imwrite(f'{out}{j}.jpg', (x[..., ::-1] * 255 + .5).clip(0, 255).astype('u1'), [1, 92]); print('SAVED', j, round(time.time() - t0, 1), flush=True)
