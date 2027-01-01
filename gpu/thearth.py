"""The Earth in long-form #19: cut open with the hammer's path, and the end.   python3 gpu/thearth.py cut|bang|lava T OUT.jpg 'ex,ey,ez:tx,ty,tz:FOV' EX [W]
Frame as in oxglobe.py: km, z up from the named place; cut: origin New York, the Earth's centre at z = -6371. T for cut = minutes after the drop, for bang = seconds of film after the hammer lets go (sped up), lava = after it.
Path: inside the Earth gravity stays close to 1 g down to the core; the time through is the worked-out 38.3 minutes (calc.py), drawn as a swing that starts with the speed of New York's turning Earth. The ground turns on meanwhile, so the line bends."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']; os.chdir(H_ + '/..')
import numpy as np, cv2, oxlook as O, oxglobe as G, lzspace as L; RE = 6371.; OM = 2 * math.pi / 86164 * 60; HT = 38.3; NY = (40.7484, -73.9857); G.AT['ny'] = NY; G.AT['io'] = (40.757, -93.3188)
def path(t):      # minutes -> km in the frame of New York, turning with the Earth
    a, o = math.radians(NY[0]), math.radians(NY[1]); P = RE * np.array([math.cos(a) * math.cos(o), math.cos(a) * math.sin(o), math.sin(a)]); V = OM * np.array([-P[1], P[0], 0]); t = np.atleast_1d(np.asarray(t, float)); w = math.pi / HT; p = P[None] * np.cos(w * t)[:, None] + V[None] / w * np.sin(w * t)[:, None]; c, s = np.cos(-OM * t), np.sin(-OM * t); q = np.stack([p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c, p[:, 2]], 1); return q @ G.frame_(*NY).T - [0, 0, RE]
LAY = [(0, (1.9, 1.55, 1.05)), (1180, (1.8, 1.35, .75)), (1230, (1.55, .92, .26)), (3430, (1.25, .58, .10)), (3500, (.80, .22, .035)), (5650, (.50, .095, .018)), (5720, (.36, .062, .015)), (6250, (.17, .036, .013)), (6330, (.07, .045, .030)), (6371, (.06, .045, .035))]
def cutaway(img, D, E, R, az, half):      # a slice taken out of the globe; both faces end in the line under New York
    H, W = D.shape; out = img.copy(); dep = D.copy(); A = [math.radians(az - half), math.radians(az + half)]; P = E + R * np.minimum(D, 1e8)[..., None]; ph = np.degrees(np.arctan2(P[..., 1], P[..., 0])); inw = (np.abs((ph - az + 180) % 360 - 180) < half) & (D < 1e7); dep[inw] = 1e9; out[inw] = 0; ti = G.tiles()
    for a in A:
        u = np.array([math.cos(a), math.sin(a), 0]); n = np.array([-math.sin(a), math.cos(a), 0]); d = R @ n; t = -(E @ n) / np.where(np.abs(d) < 1e-9, 1e-9, d); Q = E + R * t[..., None]; s = Q @ u; z = Q[..., 2] + RE; r = np.hypot(s, z); ok = (t > 0) & (s > 0) & (r < RE) & (t < dep)
        q = np.stack([s / 520, z / 520, np.full(s.shape, a * 7)], -1).reshape(-1, 3).astype('f4'); q = np.clip(q, -1e4, 1e4); n1 = L.noise(ti, q).reshape(H, W); n2 = L.noise(ti, q * 4).reshape(H, W); rr = r + 55 * n1 + 20 * n2; c = np.stack([np.interp(rr, [l[0] for l in LAY], [l[1][k] for l in LAY]) for k in range(3)], -1); c *= (1 + .16 * n1 + .10 * n2)[..., None]; c *= (.82 if a == A[0] else 1.)
        for b in (1220, 3480, 5700): c *= (1 - .35 * np.exp(-((r - b) / 22) ** 2))[..., None]
        out[ok] = c[ok]; dep[ok] = t[ok]
    hole = inw & (dep > 1e8); out[hole] = .0; return out, dep
def proj(E, g, fov, W, H, p): F = (g - E) / np.linalg.norm(g - E); up = np.array([0, 0, 1.]) if abs(F[2]) < .95 else np.array([0, 1., 0]); X = np.cross(F, up); X /= np.linalg.norm(X); Y = np.cross(X, F); d = np.asarray(p) - E; z = d @ F; k = W / 2 / math.tan(math.radians(fov) / 2); return np.stack([W / 2 + d @ X / z * k, H / 2 - d @ Y / z * k], -1), z
SPR = []
def sprite(img, c, size, ang):      # the hammer itself, far bigger than it is
    if not SPR:
        q = 'gpu/data/hammer.png'; SPR.append(cv2.imread(q, -1)[..., [2, 1, 0, 3]].astype('f4') / 255 if os.path.exists(q) else None)
    if SPR[0] is None: return img
    s = SPR[0]; h, w = s.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, size / max(h, w)); M[:, 2] += [c[0] - w / 2, c[1] - h / 2]; p = np.dstack([s[..., :3] ** 2.2 * s[..., 3:], s[..., 3]]); m = size / max(h, w); p = cv2.GaussianBlur(p, (0, 0), max(.01, .45 / m)) if m < 1 else p; q = cv2.warpAffine(p, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR); return img * (1 - q[..., 3:]) + q[..., :3] * 1.25
def cut(t, c, W, H, open_=1.):
    e, g, fov = c; E, g = np.array(e, float), np.array(g, float); _, R, ln = O.rays(E, g, fov, W, H); az = math.degrees(math.atan2(E[1], E[0])); S = np.array([math.cos(math.radians(az - 38)), math.sin(math.radians(az - 38)), .62]); S /= np.linalg.norm(S)
    img = G.render('ny', 0, (E, g, fov), W, H, sun=tuple(S), front=0., heat=0., clear=0., fire=False); B = R @ (E + [0, 0, RE]); disc = B * B - (np.sum((E + [0, 0, RE]) ** 2) - RE * RE); D = np.where((disc > 0) & (B < 0), -B - np.sqrt(np.maximum(disc, 0)), 1e9)
    if open_ > .01: img, D = cutaway(img, D, E, R, az, 52 * open_)
    if t <= 0: return img
    q = np.linspace(0, t, 400); p, z = proj(E, g, fov, W, H, path(q)); k = W / 1920; lay = np.zeros((H, W), 'f4'); pts = np.round(p * 8).astype('i4').reshape(-1, 1, 2)
    for i in range(0, 399, 3): a = .30 + .70 * math.exp(-(t - q[i + 1]) / 14); cv2.polylines(lay, [pts[i:i + 4]], False, a, max(1, round(5 * k)), cv2.LINE_AA, 3)
    glow = cv2.GaussianBlur(lay, (0, 0), 9 * k) * 1.5 + cv2.GaussianBlur(lay, (0, 0), 28 * k) * 1.8; img = img + glow[..., None] * np.float32([.25, .75, 1.6]); a = np.clip(lay, 0, 1)[..., None]; img = img * (1 - a) + a * np.float32([1.3, 1.9, 2.5]); d = p[-1] - p[-2]; return sprite(img, p[-1], 270 * k, 180 - math.degrees(math.atan2(-d[1], d[0])) - 90 + 180)
def front(t): return 2000 * max(0, t) ** 1.2
def melt(img, D, E, R, r, t):      # ground the front has gone over: rock as bright as a furnace, darkening very slowly at the far end
    H, W = D.shape; P = E + R * np.minimum(D, 1e8)[..., None]; x, y, z = P[..., 0], P[..., 1], P[..., 2] + RE; d = RE * np.arctan2(np.hypot(x, y), z); ti = G.tiles(); u = (np.stack([x, y, z], -1) / RE).reshape(-1, 3).astype('f4'); n = L.noise(ti, u * 14).reshape(H, W); m = L.noise(ti, u * 60).reshape(H, W); k = L.noise(ti, u * 230).reshape(H, W); mu = np.clip(-(R * np.stack([x, y, z], -1) / RE).sum(-1), 0, 1)
    b = np.clip(.80 + .34 * n + .24 * m + .16 * k, .05, 1.6) * np.exp(-np.maximum(t - 6, 0) / 16); c = np.stack([2.6 * b ** 1.5, .95 * b ** 3., .22 * b ** 5.5], -1) * (.45 + .55 * mu)[..., None]; c *= (1 + 1.4 * np.exp(-np.maximum(r - d, 0) / 900))[..., None]; a = np.clip((r * (1 + .03 * n + .012 * m) - d) / 260, 0, 1) * (D < 1e7); img = img * (1 - a[..., None]) + c * a[..., None]
    q = (d - r * (1 + .03 * n)) / 130; f = np.exp(-q * q) * (D < 1e7); return img + (f * (r < 19800))[..., None] * np.float32([2.2, 1.7, 1.2]) * 1.3
def bang(t, c, W, H):
    e, g, fov = c; E, g = np.array(e, float), np.array(g, float); _, R, ln = O.rays(E, g, fov, W, H); S = np.array([-.5, -.62, .60]); S /= np.linalg.norm(S); L.SUN = S; img = G.render('io', 0, (E, g, fov), W, H, sun=tuple(S), front=0., heat=0., clear=0., fire=False); B = R @ (E + [0, 0, RE]); o2 = np.sum((E + [0, 0, RE]) ** 2); disc = B * B - (o2 - RE * RE); D = np.where((disc > 0) & (B < 0), -B - np.sqrt(np.maximum(disc, 0)), 1e9)
    if t <= 0: return img
    r = front(t); img = melt(img, D, E, R, r, t); b = np.sqrt(np.maximum(0, o2 - B * B)); hz = np.exp(-np.maximum(b - RE, 0) / 210) * (D > 1e8) * (B < 0); img = img + hz[..., None] * np.float32([1.6, .55, .13]) * min(1., max(0., r - 2500) / 9000) * math.exp(-max(0, t - 8) / 18)      # boiling rock above the edge
    f, a = L.gas('out/ox/lake', min(4.6, t * .55 + .12), 63.71 * 1.5, .16 / 1.5 * math.exp(-max(0, t - 3.5) / 2.5), E, g, fov, W, H, D / ln, off=(0, 0, -RE), L=30., box=0.); return img * (1 - a[..., None]) + f
def render(k, t, c, W, H, **o): return cut(t, c, W, H, **o) if k == 'cut' else bang(t, c, W, H)
if __name__ == '__main__':
    k, t, out, c, ex = sys.argv[1:6]; W = int(sys.argv[6]) if len(sys.argv) > 6 else 800; e, g, f = c.split(':'); I = render(k, float(t), (eval(e), eval(g), float(f)), W, W * 9 // 16); cv2.imwrite(out, (O.film(O.bloom(I * float(ex)))[..., ::-1] * 255).astype('u1')); print('SAVED', out[-12:], flush=True)
