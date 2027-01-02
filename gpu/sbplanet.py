"""The Earth cut through, the Moon cut through, and the blade that bends (long-form #20).   python3 gpu/sbplanet.py OUT W EX 'KIND,t|ex,ey,ez:tx,ty,tz:FOV' ..   km
 cut    you stand on the middle of the USA (z up there, the Earth's centre at z = -6371); the 16,777 km blade goes down through the planet; t = seconds
 ring   after the slam: the rock of the gap comes out along the whole circle; played 100 times faster, t = minutes / .6 (seconds of film)
 wide   Earth at 0, Moon at x = 384,400, true sizes; the blade leaves the hand at the speed of light, so a turn of the hand is seen further out later: r = c (t - t')
 moon   close to the Moon, frame round its centre, the Earth far away towards -x"""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]; os.chdir(H_ + '/..'); os.environ.setdefault('NUMBA_NUM_THREADS', '4')
import numpy as np, cv2, sbblade as SB, oxlook as O, oxglobe as G, lzspace as LZ; from numba import njit, prange; from functools import lru_cache
RE, RM, DM, C = 6371., 1737.4, 384400., 299792.458; G.AT['cut'] = (39., -98.); N = np.array([.80, -.60, 0.]); D = np.array([.60, .80, 0.]); SUN = (.35, -.80, .45); T0, TS = .5, 1.4      # N = normal of the cut, D = the side the blade starts on
def prog(t): a = min(1., max(0., (t - T0) / TS)); return a * a * (3 - 2 * a) * math.pi
def nz(P, s): ti = G.tiles(); q = np.clip(P.reshape(-1, 3) / s * 4, -1e5, 1e5).astype('f4'); return LZ.noise(ti, q).reshape(P.shape[:-1])
@njit(parallel=True, fastmath=True)
def curtain(W, H, E, F, X, Y, q, N_, top, w0, hot, ti, dist, sun, out, al):      # rays through the sheet of vapour that stands on the circle; E from the Earth's centre
    R_ = 6371.
    for j in prange(H):
        for i in range(W):
            a = (i + .5 - W / 2) / (W / 2) * q; b = (H / 2 - j - .5) / (W / 2) * q; d = F + X * a + Y * b; l = math.sqrt((d * d).sum()); d = d / l; B = (E * d).sum(); cc = (E * E).sum() - (R_ + top * 1.5) ** 2; di = B * B - cc
            if di <= 0: continue
            t0 = max(0., -B - math.sqrt(di)); t1 = min(-B + math.sqrt(di), dist[j, i])
            if t1 <= t0: continue
            en = (E * N_).sum(); dn = (d * N_).sum(); wm = w0 * 2.4
            if abs(dn) > 1e-6: u = (-wm - en) / dn; v = (wm - en) / dn; t0 = max(t0, min(u, v)); t1 = min(t1, max(u, v))
            elif abs(en) > wm: continue
            if t1 <= t0: continue
            n = 44; st = (t1 - t0) / n; T = 1.; r = g = bl = 0.; ph = ((i * 73 + j * 151) % 97) / 97.
            for k in range(n):
                p = E + d * (t0 + (k + ph) * st); rr = math.sqrt((p * p).sum()); h = rr - R_
                if h < -5: continue
                m = p / 900.; n1 = tri3(ti, m[0] * 12, m[1] * 12, m[2] * 12 - top * .010); n2 = tri3(ti, m[0] * 41 + 5, m[1] * 41, m[2] * 41 + top * .03); tl = top * (.92 + .22 * n1)
                if h > tl: continue
                v = (p * N_).sum(); we = w0 * (.30 + .70 * (max(h, 0.) / top) ** .7) * (1 + .22 * n1); de = math.exp(-(v / we) ** 2) * min(1., (tl - h) / (.35 * top + 3)) * max(0., .75 + .6 * n1 + .45 * n2) * .011 * math.exp(-max(h, 0.) / (.7 * top + 10)); a_ = 1 - math.exp(-de * st); w = T * a_; T *= 1 - a_; mu = max(0., min(1., (p * sun).sum() / rr * 2.5 + .45)); e = hot * 3.2 * math.exp(-max(h, 0.) / (20 + .16 * top)) * (.7 + .3 * n2); L = .62 * mu + .012; r += w * (L * .80 + e); g += w * (L * .66 + e * .36); bl += w * (L * .55 + e * .07)
            out[j, i, 0] = r; out[j, i, 1] = g; out[j, i, 2] = bl; al[j, i] = 1 - T
@njit(fastmath=True)
def tri3(t, x, y, z):
    n = 96; i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); f, g, h = x - i, y - j, z - k; o = 0.
    for a in range(2):
        for b in range(2):
            for c in range(2): o += t[(i + a) % n, (j + b) % n, (k + c) % n] * (f if a else 1 - f) * (g if b else 1 - g) * (h if c else 1 - h)
    return o
def cam(c): e, g, f = c; e = np.array(e, float); F, X, Y = basis(e, g); return e, F, X, Y, math.tan(math.radians(f) / 2)
def basis(e, g): F = np.asarray(g, float) - e; F /= np.linalg.norm(F); up = np.array([0, 0, 1.]) if abs(F[2]) < .95 else np.array([0, 1., 0]); X = np.cross(F, up); X /= np.linalg.norm(X); return F, X, np.cross(X, F)
def rays(c, W, H): e, F, X, Y, q = cam(c); u = (np.arange(W) + .5 - W / 2) / (W / 2) * q; v = (H / 2 - np.arange(H) - .5) / (W / 2) * q; d = F + X * u[None, :, None] + Y * v[:, None, None]; return e, d, np.linalg.norm(d, axis=2), q
def seam(I, p, r, dist, q, W, n, done, s_, fan=0., heat=1.):      # the glowing cut on a ball: p = points from its middle
    s = r * np.arcsin(np.clip((p @ n) / r, -1, 1)); px = dist * q / (W / 2); w = np.maximum(s_ * np.clip(1 + .28 * nz(p, 420.) + .16 * nz(p, 130.), .35, 2), .75 * px); g = np.exp(-(s / w) ** 2) * np.minimum(1, (s_ / (.75 * px)) ** .5 + .45) * 9 + np.exp(-np.abs(s) / (5 * w + .012 * r)) * .55; return I + (g * done * heat)[..., None] * np.float32([1., .42, .09])
def earth(kind, t, c, W, H):
    I = G.render('cut', 0, c, W, H, sun=SUN, fire=False).copy(); e, d, l, q = rays(c, W, H); E = e + [0, 0, RE]; dn = d / l[..., None]; B = dn @ E; di = B * B - E @ E + RE * RE; hit = (di > 0) & (B < 0); dist = np.where(hit, -B - np.sqrt(np.maximum(di, 0)), 1e9); p = E + dn * np.where(hit, dist, 0)[..., None]; Z = np.array([0, 0, 1.]); ps = np.degrees(np.arctan2(p @ D, p[..., 2])) % 360; S = np.array(SUN) / np.linalg.norm(SUN)
    if kind == 'cut': a = math.degrees(prog(t)) * 2; done = np.clip((a - ps) / 1.5, 0, 1) * hit; I = np.where(hit[..., None], seam(I, p, RE, dist, q, W, N, done, 12.), I)
    else:
        s = np.abs(RE * np.arcsin(np.clip((p @ N) / RE, -1, 1))); T = t * 100.; fr = 4.2 * T; n1 = nz(p, 900.); n2 = nz(p, 210.); be = np.clip((fr * (1 + .05 * n1) - s) / (90 + .10 * fr), 0, 1) * hit; mu = np.clip(p @ S / RE, 0, 1); gr = nz(p + N * 45, 210.) - n2; gr2 = nz(p + np.array([0, 0, 60.]), 420.) - nz(p, 420.); dustc = np.float32([.25, .185, .135]) * np.clip(1 + 1.1 * gr + .9 * gr2 + .18 * n1, .25, 2.2)[..., None]; I = I * (1 - .86 * be[..., None]) + .86 * be[..., None] * dustc * (mu * 1.15 + .006)[..., None]; ed = np.exp(-((s - fr * (1 + .05 * n1)) / (60 + .05 * fr)) ** 2) * hit * np.clip(.35 + .5 * n2, 0, 1.2); I += (ed * (mu * .5 + .01))[..., None] * np.float32([1, .9, .78]); I = np.where(hit[..., None], seam(I, p, RE, dist, q, W, N, hit * 1., 22 + 9 * t), I); rain = np.clip((T - 260) / 260, 0, 1) * np.exp(-s / (500 + 2.2 * max(0, T - 200))) * hit * np.clip(.65 + .5 * n1 + .35 * n2, 0, 2); I += rain[..., None] * np.float32([.85, .22, .035])
        top = max(6., 3.0 * T - .5 * .0093 * T * T) if T < 322 else max(160., 484 - .05 * (T - 322)); k = 2 if W > 1000 else 1; w, h = W // k, H // k; o = np.zeros((h, w, 3)); al = np.zeros((h, w)); _, F, X, Y, _ = cam(c); curtain(w, h, E, F, X, Y, q, N, top, 20 + .55 * T, max(.18, 1.25 - t / 7), G.tiles(), cv2.resize(dist, (w, h), interpolation=cv2.INTER_NEAREST), S, o, al); o = cv2.resize(o.astype('f4'), (W, H)); al = cv2.resize(al.astype('f4'), (W, H)); I = I * (1 - al[..., None]) + o
    return I, np.where(hit, dist / l, 1e9), e
@lru_cache(None)
def moontex(): a = np.fromfile('cine/tex/moon.raw', 'u1').reshape(4096, 8192, 4); return (a[..., :3].astype('f4') / 255.) ** 2.0, a[..., 3].astype('f4') / 255.
def ball(c, W, H, mid, R, sun, moon=True):
    e, d, l, q = rays(c, W, H); E = e - mid; dn = d / l[..., None]; B = dn @ E; di = B * B - E @ E + R * R; hit = (di > 0) & (B < 0); dist = np.where(hit, -B - np.sqrt(np.maximum(di, 0)), 1e9); p = E + dn * np.where(hit, dist, 0)[..., None]; return e, d, l, q, hit, dist, p
def moon(t, c, W, H, n, done, heat=1., mid=(0, 0, 0), sun=(-.35, -.80, .30), I=None):
    e, d, l, q, hit, dist, p = ball(c, W, H, np.array(mid, float), RM, sun); I = np.zeros((H, W, 3), 'f4') if I is None else I; S = np.array(sun, float); S /= np.linalg.norm(S); u = p / RM; lo = np.arctan2(-u[..., 1], -u[..., 0]) + math.pi; la = np.arcsin(np.clip(u[..., 2], -1, 1)); T, hb = moontex(); mx, my = (lo / (2 * math.pi) * 8192 % 8191).astype('f4'), ((.5 - la / math.pi) * 4095).astype('f4'); al = cv2.remap(T, mx, my, cv2.INTER_LINEAR); hh = lambda a, b: cv2.remap(hb, (mx + a) % 8191, np.clip(my + b, 0, 4095), cv2.INTER_LINEAR); gx, gy = (hh(1.5, 0) - hh(-1.5, 0)) * 5., (hh(0, 1.5) - hh(0, -1.5)) * 5.; ea = np.stack([np.sin(lo - math.pi), -np.cos(lo - math.pi), 0 * lo], -1); no = np.cross(u, ea); m = u - ea * gx[..., None] + no * gy[..., None]; m /= np.linalg.norm(m, axis=2, keepdims=True) + 1e-9; mu = np.clip(m @ S, 0, 1) * np.clip((u @ S) * 8 + .6, 0, 1); I = np.where(hit[..., None], al * (mu * 1.5 + .004)[..., None], I)
    if done is not None: I = np.where(hit[..., None], seam(I, p, RM, dist, q, W, n, done(p) * hit, .36 + 5.5 * min(1, t / 6) if t > 0 else .36, heat=heat), I)
    return I, np.where(hit, dist / l, 1e9), e, p, hit, dist, q
# ---- the bending blade
AZ0, AZ1, W0, WT = math.radians(118.), math.radians(-34.), .6, 1.5      # from, to, start, length of the swing
def hand(t): a = np.clip((np.asarray(t, float) - W0) / WT, 0, 1); a = a * a * (3 - 2 * a); return AZ0 + (AZ1 - AZ0) * a
def moment(az):      # when the hand points there
    from scipy.optimize import brentq; return brentq(lambda t: float(hand(t)) - az, W0, W0 + WT)
def spiral(t, L=536871., off=None, n=420):      # segments of the blade at time t; off = moment the switch is turned off
    r = np.linspace(RE, L, n + 1); e = t - r / C; k = np.ones(n + 1, bool) if off is None else e < off; th = hand(e); p = np.c_[np.cos(th) * r, np.sin(th) * r, 0 * r]; o = []
    for i in range(n):
        if k[i] and k[i + 1]: d = p[i + 1] - p[i]; l = np.linalg.norm(d); o.append((p[i], d / l, l * 1.02, .35))
    return o
def wide(t, c, W, H, off=None, done=True):
    e, F, X, Y, q = cam(c); I = np.zeros((H, W, 3), 'f4'); r = np.random.default_rng(3); s = r.normal(0, 1, (5200, 3)); s /= np.linalg.norm(s, axis=1, keepdims=True); m = .035 * r.pareto(1.4, 5200).clip(0, 12) + .02; v = s @ F; k = v > .05; px = (W / 2 + s[k] @ X / v[k] / q * W / 2).astype(int); py = (H / 2 - s[k] @ Y / v[k] / q * W / 2).astype(int); ok = (px >= 0) & (py >= 0) & (px < W) & (py < H); np.add.at(I, (py[ok], px[ok]), m[k][ok][:, None] * np.float32([.95, .97, 1.])); z = np.full((H, W), 1e9); SU = np.array([-.25, -.75, .55]); SU /= np.linalg.norm(SU); tm = moment(0.) + DM / C
    near = RE / np.linalg.norm(e) / q * W / 2 > 9
    if near: J, zj, _ = earth('ring', 11.5, (e + [0, 0, -RE], np.array(c[1], float) + [0, 0, -RE], c[2]), W, H); h = zj < 1e8; h2 = cv2.GaussianBlur(h.astype('f4'), (0, 0), 3) > .02; I = np.where(h2[..., None], J, I); z = np.where(h, zj, z)
    for mid, R, col, hot in (((0, 0, 0), RE, (.40, .25, .16), 1.), ((DM, 0, 0), RM, (.50, .49, .47), 1. if t > tm else 0.)):
        if near and R > 3000: continue
        mid = np.array(mid, float); ro = mid - e; f = ro @ F; x, y = W / 2 + ro @ X / f / q * W / 2, H / 2 - ro @ Y / f / q * W / 2; pr = R / f / q * W / 2; b = int(pr + 4); x0, y0 = int(x) - b, int(y) - b
        if x0 < 0 or y0 < 0 or x0 + 2 * b >= W or y0 + 2 * b >= H: continue
        ss = 4; g = (np.arange(2 * b * ss) + .5) / ss; U, V_ = np.meshgrid((g + x0 - x) / pr, -(g + y0 - y) / pr); rr = U * U + V_ * V_; w = np.sqrt(np.clip(1 - rr, 0, 1)); nn = U[..., None] * X + V_[..., None] * Y - w[..., None] * F; mu = np.clip(nn @ SU, 0, 1); n1 = nz(nn * 1000, 1400.); al = np.array(col)[None, None] * (1 + (.55 if R > 3000 else .18) * n1)[..., None].clip(.25, 2) + (np.clip(n1 - .6, 0, 1) * .5)[..., None] * (R > 3000); cl = al * (mu * 1.7 + .003)[..., None]; sq = np.abs(nn @ (N if R > 3000 else np.array([0, 0, 1.]))); cl += (np.exp(-(sq / (.05 if R < 3000 else .035)) ** 2) * 7 * hot + np.exp(-sq / .16) * .7 * hot)[..., None] * np.array([1., .42, .09]); a = (rr < 1).astype('f4'); cs = cv2.resize(cl * a[..., None], (2 * b, 2 * b), interpolation=cv2.INTER_AREA); A = cv2.resize(a, (2 * b, 2 * b), interpolation=cv2.INTER_AREA); I[y0:y0 + 2 * b, x0:x0 + 2 * b] = I[y0:y0 + 2 * b, x0:x0 + 2 * b] * (1 - A[..., None]) + cs; z[y0:y0 + 2 * b, x0:x0 + 2 * b][A > .5] = f
    B = spiral(t, off=off); return (SB.blade(I, z, e, np.array(c[1], float), c[2], B, ww=np.ones(len(B)), rmin=1.5) if len(B) else I)
def render(kind, t, c, W, H, dt=1 / 30, on=1.):
    if kind in ('cut', 'ring'):
        I, z, e = earth(kind, t, c, W, H)
        if kind == 'ring' or on <= 0: return I
        k = 1 if t + dt < T0 or t - dt > T0 + TS else 14; B = []
        for s in (np.linspace(-.5, .5, k) if k > 1 else (0.,)): a = prog(t + dt * s * .5); u = D * math.cos(a) - np.array([0, 0, 1.]) * math.sin(a); B.append((np.array([0, 0, 2.]), u, 16777.2, .8))
        return SB.blade(I, z, e, np.array(c[1], float), c[2], B, rmin=1.8)
    if kind == 'sun':      # from behind the burning Earth; the blade leaves at the speed of light towards the Sun
        I, z, e = earth('ring', 9 + t, c, W, H); S = np.array(SUN) / np.linalg.norm(SUN); _, F, X, Y, q = cam(c); f = S @ F; x, y = W / 2 + S @ X / f / q * W / 2, H / 2 - S @ Y / f / q * W / 2; u, v = np.meshgrid(np.arange(W) + .5 - x, np.arange(H) + .5 - y); r = np.hypot(u, v) / (W / 1920); open_ = z > 1e8; g_ = (60 / (1 + (r / 5.) ** 2.6)) * open_ + .05 * np.exp(-r / 130) + .010 * np.exp(-r / 500); I = I + np.where(open_, g_, g_ * .25)[..., None] * np.float32([1., .93, .80])
        d0 = np.array([0., 0., 60.]); l = 1.496e8 * min(1., max(0., t - .5)) if t > .5 else 0.
        return SB.blade(I, z, e, np.array(c[1], float), c[2], [(d0, S, min(l, 4e6), .8)], rmin=1.8) if l > 1 else I
    if kind == 'wide': return wide(t, c, W, H)
    if kind == 'off': return wide(50., c, W, H, off=50. - t) if t > 0 else wide(50., c, W, H)
    if kind == 'moon':      # t = seconds after the blade reaches the middle; the sheet crosses in under a hundredth of a second, shown 100 times slower at first is not needed: one frame of light
        n = np.array([0., 0., 1.]); w = (float(hand(moment(0.) + .005)) - float(hand(moment(0.) - .005))) / .01; y = w * DM * t      # km along y
        sg = np.sign(w); I, z, e, p, hit, dist, q = moon(max(t, 0), c, W, H, n, (lambda p: np.clip((y * sg - p[..., 1] * sg) / 40, 0, 1)), heat=1.); h_, w_ = H, W; T = max(0., t)
        if T > .02: E = np.array(c[0], float); o = np.zeros((H, W, 3)); al = np.zeros((H, W)); _, F, X, Y, _ = cam(c); fan(W, H, E, F, X, Y, q, n, 3.4 * T * SP, G.tiles(), np.where(hit, dist, 1e9), o, al, max(.25, 1.3 - T / 6)); I = I * (1 - al[..., None]) + o
        ys = [w * DM * (t + dt * s) for s in np.linspace(-.5, .5, 9)]; B = [(np.array([-9e4, v * (1 - 9e4 / DM), 0]), np.array([1., v / DM, 0.]) / math.hypot(1, v / DM), 2.4e5, .35) for v in ys if abs(v) < 3e5]
        return SB.blade(I, z, e, np.array(c[1], float), c[2], B, ww=np.full(len(B), 1 / 9.), rmin=1.8) if B else I
SP = 20.
@njit(parallel=True, fastmath=True)
def fan(W, H, E, F, X, Y, q, N_, top, ti, dist, out, al, hot):      # rock vapour leaving the Moon along the cut: no air, little weight, so it just flies on
    for j in prange(H):
        for i in range(W):
            a = (i + .5 - W / 2) / (W / 2) * q; b = (H / 2 - j - .5) / (W / 2) * q; d = F + X * a + Y * b; l = math.sqrt((d * d).sum()); d = d / l; en = (E * N_).sum(); dn = (d * N_).sum(); w0 = 14 + .30 * top; wm = 2.2 * w0
            if abs(dn) < 1e-6: continue
            u = (-wm - en) / dn; v = (wm - en) / dn; t0 = max(0., min(u, v)); t1 = min(max(u, v), dist[j, i])
            if t1 <= t0: continue
            n = 40; st = (t1 - t0) / n; T = 1.; r = g = bl = 0.; ph = ((i * 73 + j * 151) % 97) / 97.
            for k in range(n):
                p = E + d * (t0 + (k + ph) * st); rr = math.sqrt((p * p).sum()); h = rr - 1737.4
                if h < -3 or h > top * 1.9: continue
                s = 1737.4 / rr; m = p * s / 90.; f = h / (top + 1); n1 = tri3(ti, m[0] * 1.2, m[1] * 1.2, 3. + f * 2.); n2 = .6 * tri3(ti, m[0] * 4.1, m[1] * 4.1, 7. + f * 5.) + .55 * tri3(ti, m[0] * 11.3, m[1] * 11.3, m[2] * 9. + f * 9.) + .4 * tri3(ti, m[0] * 27., m[1] * 27., m[2] * 27. + f * 14.); v = (p * N_).sum(); we = 5 + w0 * (.12 + .88 * f) * (1 + .2 * n1); tl = top * max(.2, .9 + .30 * n1 + .22 * n2)
                if h > tl: continue
                de = math.exp(-(v / we) ** 2) * (1 - h / tl) * max(0., .35 + .6 * n1 + .8 * n2) * .013 / (1 + top / 500.); a_ = 1 - math.exp(-de * st); w = T * a_; T *= 1 - a_; e = hot * 2.6 * math.exp(-4. * f) ; r += w * (.42 + e); g += w * (.38 + e * .38); bl += w * (.34 + e * .08)
            out[j, i, 0] = r; out[j, i, 1] = g; out[j, i, 2] = bl; al[j, i] = 1 - T
if __name__ == '__main__':
    out, W, ex = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); H = W * 9 // 16
    for j, a in enumerate(sys.argv[4:]): t, c = a.split('|'); k, t = t.split(','); e, g, v = c.split(':'); t0 = time.time(); I = render(k, float(t), (eval(e), eval(g), float(v)), W, H); x = O.film(O.bloom(I.astype('f4') * ex)); cv2.imwrite(f'{out}{j}.jpg', (x[..., ::-1] * 255 + .5).clip(0, 255).astype('u1'), [1, 94]); print('SAVED', j, round(time.time() - t0, 1), flush=True)
