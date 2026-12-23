"""Shared helpers for cine shorts."""
from cine import *
YEL, ORA, CYA, RED, WHT = '#ffd84a', '#ff8a3c', '#7fe0ff', '#ff5b46', '#ffffff'
def hook(s, a, key, b, col=YEL, y=330, size=150):
    """What-if title: visible in full on frame 1, clears before the shot ends"""
    k = 86 / size; s.text([('What if' + (' ' + a if a in ('a', 'an') else ''), k, WHT)] + ([(a, k, WHT)] if a and a not in ('a', 'an') else []) + [(key, 1, col)] + ([(b, k, WHT)] if b else []), y + 70, size, col)
def cap(s, big, small=None, col=YEL, at=.12, y=400, size=128, out=99): s.text([(big, 1, col)] + ([(small, .42, WHT)] if small else []), y, size, col, at, out)
def cap2(s, small, big, col=YEL, at=.12, y=400, size=128, out=99): s.text([(small, .42, WHT), (big, 1, col)], y, size, col, at, out)
def ejecta(s, t, n, seed, c, ax, r0=.1, v=(.3, 1.2), ang=(.2, 1.1), size=.012, heat=1.2, cool=.5, grav=.0, sym=False, gain=1.):
    """rocks thrown from ring r0 around axis ax; ang = elevation above the contact plane (rad)"""
    g = np.random.default_rng(seed); ax = nrm(ax); e1 = nrm(np.cross(ax, [.3, .9, .2])); e2 = np.cross(ax, e1); a = g.uniform(0, 6.283, n); el = g.uniform(*ang, n); sp = v[0] + (v[1] - v[0]) * g.random(n) ** 1.7; sg = np.where(g.random(n) < .5, -1, 1) if sym else np.ones(n)
    rad = np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2; d = rad * np.cos(el)[:, None] + ax * (np.sin(el) * sg)[:, None]; P = np.asarray(c, float) + rad * r0 * g.uniform(.6, 1, n)[:, None] + d * (sp * t)[:, None] - ax * (.5 * grav * t * t * sg)[:, None]
    sz = size * np.minimum(9, .35 + .5 * g.pareto(1.9, n)); s.rocks.append((P, sz, np.maximum(.0, heat * g.uniform(.5, 1.2, n) * np.exp(-t * cool)), gain))
def swarm(s, n, seed, c, spread, size, heat=0., drift=(0, 0, 0), t=0, gain=1.):
    g = np.random.default_rng(seed); s.rocks.append((np.asarray(c, float) + g.normal(0, 1, (n, 3)) * np.asarray(spread, float) + np.asarray(drift, float) * t * g.uniform(.5, 1.5, n)[:, None], size * np.minimum(8, .4 + .5 * g.pareto(1.9, n)), heat * g.uniform(.4, 1.2, n), gain))
def meteors(s, t, n, seed, rate=1., z=(2000, 9000), size=9, heat=1.7, dirv=(-.35, -.8, -.25), speed=2600, x=6000, y=5200):
    """burning streaks falling over a ground scene"""
    g = np.random.default_rng(seed); d = nrm(dirv); ph = g.random(n); per = g.uniform(1.6, 3.4, n) / rate; k = ((t / per + ph) % 1.0) * per; P0 = np.stack([g.uniform(-x, x, n), np.full(n, y) * g.uniform(.6, 1.3, n), g.uniform(*z, n)], 1); 
    for j in range(7): Q = P0 + d * (speed * (k - j * .022))[:, None]; Q[:, 1] = np.where(Q[:, 1] < 5, -1e6, Q[:, 1]); s.rocks.append((Q, size * (1 - j * .11) * g.uniform(.5, 1.5, n), heat * (1 - j * .12), 1.0))
def figure(d, x, y, h, col, pose=0, S=4):
    """standing person silhouette, feet at (x, y), height h px"""
    X, Y, h = x * S, y * S, h * S; f = lambda a, b: (X + a * h, Y - b * h)
    d.ellipse([*f(-.065, 1.0), *f(.065, .865)], fill=col); w = lambda q: max(1, int(q * h))
    d.polygon([f(-.125, .83), f(.125, .83), f(.10, .47), f(-.10, .47)], fill=col); d.ellipse([*f(-.125, .865), *f(.125, .79)], fill=col)
    for sx in (-1, 1):
        d.line([f(sx * .055, .50), f(sx * .062, .26), f(sx * .07, 0)], fill=col, width=w(.085)); d.ellipse([*f(sx * .075 - .05, .03), *f(sx * .075 + .05, -.01)], fill=col)
        if pose == 1 and sx == 1: d.line([f(.11, .81), f(.24, .93), f(.33, 1.08)], fill=col, width=w(.055))   # pointing up
        elif pose == 2: d.line([f(sx * .11, .81), f(sx * .2, .97), f(sx * .06, 1.0)], fill=col, width=w(.055))   # hands on head
        else: d.line([f(sx * .115, .81), f(sx * .155, .62), f(sx * .145, .44)], fill=col, width=w(.055))
_s = {}
def crowd(people, edge=None, col=(6, 7, 11), blur=1.0):
    """post hook: dark foreground figures. people = [(x, y, h, pose)], edge = [(x, y), ...] ground polygon top line"""
    key = repr((people, edge, col))
    def f(img, u, d):
        if key not in _s:
            S = 2; m = Image.new('L', (W * S, H * S), 0); dr = ImageDraw.Draw(m)
            if edge: dr.polygon([(x * S, y * S) for x, y in edge] + [(W * S, H * S), (0, H * S)], fill=255)
            for x, y, h, p in people: figure(dr, x, y, h, 255, p, S)
            _s[key] = cv2.GaussianBlur(np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255, (0, 0), blur)
        z = 1 + .012 * u; a = cv2.warpAffine(_s[key], np.float32([[z, 0, W/2*(1-z)], [0, z, H*(1-z)]]), (W, H))[..., None]; return (img * (1 - a) + np.float32(col) * a).astype(np.uint8)
    return f
def behind(sky, gain=1., tint=(1, 1, 1)):
    """over hook: put another shot (fn(shot)) behind everything, wherever the main shot sees open sky"""
    def f(img, dep, fr, u, pool):
        z = Shot(); sky(z); h, w = img.shape[:2]; b, _ = trace(z, z, fr, 2, u, w // 2, h // 2, pool); b = cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC); m = cv2.GaussianBlur((dep > 5e8).astype(np.float32), (0, 0), .7)[..., None]; return img + np.maximum(b, 0) * m * gain * np.float32(tint)
    return f
def dot_label(items, at=.4):
    """post hook: thin rings with labels. items = [(x, y, radius, text, tx, ty, size)]"""
    def f(img, u, d):
        k = clamp((u - at) * 5)
        if k <= 0: return img
        im = Image.fromarray(img).convert('RGB'); o = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0)); dr = ImageDraw.Draw(o); a = int(255 * k)
        for x, y, r, t, tx, ty, sz in items: dr.ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], outline=(127, 224, 255, a), width=5); dr.line([((x + (tx - x) * .12) * 2, (y + (ty - y) * .14) * 2), (tx * 2, ty * 2)], fill=(127, 224, 255, a), width=5)
        o = o.resize((W, H), Image.LANCZOS); im.paste(o, (0, 0), o); out = np.asarray(im).copy()
        for x, y, r, t, tx, ty, sz in items: put(out, textimg((t,), sz, WHT), tx, ty + (sz * .8 if ty > y else -sz * .8), 1, k)
        return out
    return f

def chain(*fs):
    """run several over hooks in order"""
    def f(img, dep, fr, u, pool):
        for g in fs: img = g(img, dep, fr, u, pool)
        return img
    return f
def tint(c):
    """over hook: multiply the HDR picture by a colour"""
    return lambda img, dep, fr, u, pool: img * np.float32(c)
def needle(a, b, wd, bright=1., streak=0., glow=0.):
    """over hook: a polished steel sewing needle; a = eye end, b = point (1080x1920 px), wd = width px"""
    def f(img, dep, fr, u, pool):
        h, w = img.shape[:2]; k = w / W; A, B = np.float32(a) * k, np.float32(b) * k; L = float(np.linalg.norm(B - A)); d = (B - A) / L; y, x = np.mgrid[0:h, 0:w].astype(np.float32); px, py = x - A[0], y - A[1]; s = (px * d[0] + py * d[1]) / L; q = (-px * d[1] + py * d[0]) / (wd * k / 2)
        r = np.where(s < .16, .80 + .55 * np.maximum(0, np.sin(np.clip((s + .02) / .18, 0, 1) * np.pi)) ** .8, np.where(s < .45, 1., 1 - np.clip((s - .45) / .55, 0, 1) ** 1.7)); r = np.where((s < 0) | (s > 1), 0, r) * np.sqrt(np.clip(s / .012, 0, 1)); aa = 2.2 / (wd * k); m = np.clip((r - np.abs(q)) / aa + .5, 0, 1) * (r > 0)
        e = np.clip(1 - ((s - .085) / .058) ** 2, 0, 1) ** .5 * .55; hole = np.clip((e - np.abs(q)) / aa + .5, 0, 1) * (e > 0); m = m * (1 - hole); n = np.clip(q / np.maximum(r, .02), -1, 1)
        c = .10 + .9 * np.exp(-((n + .45) / .16) ** 2) * 3.4 + .35 * np.exp(-((n - .55) / .22) ** 2) + .22 * np.clip(-n, 0, 1); c = c * (.8 + .2 * np.sin(s * 40 + n * 2)); C = np.dstack([c * .95, c * 1.0, c * 1.12]).astype(np.float32) * bright; rim = np.exp(-((np.abs(q) - e - .10) / .10) ** 2) * (e > .02); C += (rim * 1.1 * bright)[..., None].astype(np.float32)
        out = img * (1 - m[..., None]) + C * m[..., None]
        if glow: g = np.exp(-np.maximum(np.abs(q) - r, 0) * .5) * np.exp(-np.abs(s - .95) * 5) * glow; out = out + np.dstack([g * .7, g * .85, g * 1.2]).astype(np.float32)
        return out.astype(np.float32)
    return f
def beam(p0, p1, wd, col=(1.6, 2.0, 3.0), head=0.):
    """over hook: a line of light between two pixel positions (1080x1920)"""
    def f(img, dep, fr, u, pool):
        h, w = img.shape[:2]; k = w / W; A, B = np.float32(p0) * k, np.float32(p1) * k; d = B - A; L2 = float(d @ d); y, x = np.mgrid[0:h, 0:w].astype(np.float32); t = np.clip(((x - A[0]) * d[0] + (y - A[1]) * d[1]) / L2, 0, 1); r = np.hypot(x - A[0] - t * d[0], y - A[1] - t * d[1]) / (wd * k); g = (np.exp(-r * r) * 3 + .22 / (1 + (r * .35) ** 2.4)) * (.15 + .85 * t); 
        if head: rr = np.hypot(x - B[0], y - B[1]) / (head * k); g = g + 4 * np.exp(-rr * rr) + .7 / (1 + rr ** 2.6)
        return img + g[..., None].astype(np.float32) * np.float32(col)
    return f
def boomline(s, c, a, t, R=1., dens=8, temp=1.6, grow=1.):
    """a standard big impact at point c (outward axis a): fireball, two ejecta curtains, heat ring; t = 0..2, R = size"""
    r = R * (.12 + .5 * t * grow); s.heat(c, r + .1 * R, .22 * R, ring=r + R * (.25 + .8 * t * grow), ringw=.07 * R, temp=1.6); s.vol(c, a, 0, r0=r * .8, len=R * (.35 + 1.5 * t * grow), ang=.62, thick=R * (.05 + .05 * t), dens=dens / R * math.exp(-t * .5), temp=temp, t=t * 2); s.vol(c, a, 1, len=R * (.3 + .8 * t * grow), dens=dens * .5 / R, temp=temp * 1.08, t=t)
def starglow(s, c, r, col=(.35, .75, 2.2), core=2.2, halo=1.):
    """over hook: make a star read as blinding: white-hot centre, coloured limb, wide coloured halo. c, r in world units; call after s.cam"""
    x, y, _, p = s.proj(np.asarray(c, float)[None], W, H); X, Y, R = x[0], y[0], p[0] * r
    def f(img, dep, fr, u, pool):
        h, w = img.shape[:2]; k = w / W; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); q = np.hypot(xx - X * k, yy - Y * k) / (R * k); vis = (dep >= (dep[min(h - 1, max(0, int(Y * k))), min(w - 1, max(0, int(X * k)))] - r * .5)).astype(np.float32); z = np.sqrt(np.clip(1 - q * q, 0, 1)); o = np.maximum(q - 1, 0); g = np.where(q < 1, .55 + core * z, halo * (.55 * np.exp(-o * 5) + .16 * np.exp(-o * 1.3))) * np.where(q < 1, vis, .35 + .65 * vis); return img + g[..., None].astype(np.float32) * np.float32(col)
    return f
