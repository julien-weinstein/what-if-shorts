"""Shared helpers for cine shorts."""
from cine import *
YEL, ORA, CYA, RED, WHT = '#ffd84a', '#ff8a3c', '#7fe0ff', '#ff5b46', '#ffffff'
def hook(s, a, key, b, col=YEL, y=330, size=150):
    """What-if title: visible in full on frame 1, clears before the shot ends"""
    k = 86 / size; s.text([('What if', k, WHT)] + ([(a, k, WHT)] if a else []) + [(key, 1, col), (b, k, WHT)], y + 70, size, col)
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
