# Cine-engine shots (space, blasts, graphics) for the doubling crash.   WH=1920x1080 python3 space.py still 9000,9100 out.jpg | all
import os, sys; os.environ['WH'] = '1920x1080'; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import dfilm as FM; from kit3d import *; from functools import lru_cache
import cine as CN
CARR = '#ff6a4d'; C_L = 299792.458; F = font
@lru_cache(None)
def spr(n):   # car cut-out, trimmed, premultiplied, side light lifted
    a = np.asarray(Image.open(f'out/dc/spr/{n}.png').convert('RGBA')).astype('f4') / 255; ys, xs = np.nonzero(a[..., 3] > .02); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; a[..., :3] = np.clip(a[..., :3] * 1.25, 0, 1) ** .85 * a[..., 3:]; return a
def paste(img, n, x, y, w, rot=0., op=1., flip=False, bright=1.):
    a = spr(n); a = a[:, ::-1] if flip else a; a = a * np.float32([bright] * 3 + [1]); k = w / a.shape[1]; R = int(math.hypot(w, a.shape[0] * k) / 2) + 3; x0, y0, x1, y1 = int(x) - R, int(y) - R, int(x) + R, int(y) + R; X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if X1 <= X0 or Y1 <= Y0 or w < 1.5: return img
    if k < .5: a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); k = 1.
    M = cv2.getRotationMatrix2D((a.shape[1] / 2, a.shape[0] / 2), rot, k); M[:, 2] += [x - X0 - a.shape[1] / 2, y - Y0 - a.shape[0] / 2]; q = cv2.warpAffine(a, M, (X1 - X0, Y1 - Y0), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR) * op; r = img[Y0:Y1, X0:X1].astype('f4'); img[Y0:Y1, X0:X1] = np.clip(r * (1 - q[..., 3:]) + np.clip(q[..., :3], 0, 1) * 255, 0, 255).astype('u1'); return img
class Pen:   # sharp shapes and type, drawn at 2x
    def __init__(p, img): p.im = Image.fromarray(img).convert('RGBA'); p.o = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0)); p.d = ImageDraw.Draw(p.o, 'RGBA')
    def T(p, x, y, t, size, col=(255, 255, 255), an='mm', a=1., wt='Black', st=.06):
        if a > 0: p.d.text((x * 2, y * 2), t, font=F(size * 2, wt), fill=(*col, int(255 * min(1, a))), anchor=an, stroke_width=int(size * 2 * st), stroke_fill=(10, 14, 24, int(230 * min(1, a))))
    def L(p, P, col, w=4, a=1.): p.d.line([(x * 2, y * 2) for x, y in P], fill=(*col, int(255 * min(1, max(0, a)))), width=int(w * 2), joint='curve')
    def R(p, x0, y0, x1, y1, col, a=1., r=0, ol=None): p.d.rounded_rectangle([x0 * 2, y0 * 2, max(x0, x1) * 2, max(y0, y1) * 2], r * 2, fill=None if col is None else (*col, int(255 * min(1, max(0, a)))), outline=ol, width=5)
    def C(p, x, y, r, col, a=1.): p.d.ellipse([(x - r) * 2, (y - r) * 2, (x + r) * 2, (y + r) * 2], fill=(*col, int(255 * min(1, max(0, a)))))
    def done(p): p.im.alpha_composite(p.o.resize((W, H), Image.LANCZOS)); return np.asarray(p.im.convert('RGB')).copy()
YL, WT, CY, RD, GY = (255, 216, 74), (255, 255, 255), (127, 224, 255), (255, 98, 72), (150, 165, 190)
@lru_cache(None)
def plate(): y, x = np.mgrid[0:H, 0:W].astype('f4'); r = np.hypot((x / W - .5) * 1.2, y / H - .45); a = np.clip(1 - r * 1.15, 0, 1)[..., None]; g = np.random.default_rng(1).normal(0, 1.2, (H, W, 1)); im = np.float32([14, 20, 36]) + a * np.float32([26, 40, 66]) + g; return np.clip(im, 0, 255).astype('u1')
def pop(u, a): k = (u - a) / .2; return 0. if k <= 0 else 1 + .18 * math.sin(math.pi * k) * (1 - k) if k < 1 else 1.
def blank(s): s.cam([0, 0, 5], [0, 0, 0]); s.set(starI=0, sunDisc=0); s.flat = 1
def tw(sc, w, k=0, q=None): return FM.W(sc, w, k) - (q['a'] - FM.SC[sc][0]) / FPS
# ---------------------------------------------------------------- pieces
SITE = (-115.8, 37.2)
def mush(z, c, R, t, bright=1.):   # a mushroom cloud: rising cap, stem, skirt.  R = size, t = 0 (flash) .. 1 (full)
    k = 1 - math.exp(-t * 2.6); up = np.array([0, 1., 0]); c = np.asarray(c, float); top = c + up * R * (.35 + 2.0 * k); hot = 1.95 - .95 * ss(0, 1., t)
    z.vol(top, up, 1, len=R * (.55 + .55 * k), dens=5.5 / R, temp=hot, t=t * 3, seed=3); z.vol(top - up * R * .22, up, 0, r0=R * (.30 + .5 * k), len=R * (.35 + .55 * k), ang=-.30, thick=R * .22, dens=5 / R, temp=hot * .82, t=t * 3, seed=5)
    z.vol(c, up, 0, r0=R * .14, len=R * (.5 + 1.75 * k), ang=1.50, thick=R * .17, dens=6 / R, temp=hot * .78, t=t * 3, seed=7); z.vol(c, up, 0, r0=R * (.4 + .9 * k), len=R * (.4 + 1.1 * k), ang=.10, thick=R * .15, dens=4 / R, temp=hot * .62, t=t * 2, seed=9)
def desert(s, u, blasts, y=420, look=640, fov=52, sh=0., red=0., amp=1500, base=.22):   # blasts = [(x, z, R, seconds since)] in view units
    s.sun = nrm([-.6, .42, -.25]); L = max([math.exp(-max(0, t) * 1.3) * (t >= 0) * R for *_, R, t in blasts] + [0]); s.set(ground=1, terrAmp=amp, cloudCov=.18, hazeKm=34, sunI=2.4, red=red); w = shake(u, sh); s.cam(v3(0, y, 0) + w, v3(0, look, 2600) + w, fov); C0 = s.C
    for x, zz, R, t in blasts:
        if t >= 0: s.light(v3(-x, 1.2 * R * 300, zz * 1000 - 1500), [9 * math.exp(-t * .9), 6 * math.exp(-t * .9), 3.6 * math.exp(-t * .9)])
    blasts = [(-x, *b) for x, *b in blasts]; act = [b for b in blasts if b[3] >= 0]
    if act:
        def sky(b):   # one pass per cloud: the tracer takes 8 volumes at most
            def f(z): z.C = (v3(0, y / 1000, 0),) + C0[1:]; z.set(starI=0, sunDisc=0); z.sun = s.sun; mush(z, (b[0], base, b[1]), b[2], b[3] * .30)
            return f
        def ov(img, dep, fr, uu, pool):
            for b in act: img = over(img, sky(b), fr, uu, pool)
            return img
        s.over = ov
    s.flash = sum(1.6 * math.exp(-t * 5) * min(1.4, R) for *_, R, t in act)
def over(img, sky, fr, u, pool, gain=1.3):   # fire and smoke in front of the picture: its own light, and it hides what is behind
    z = Shot(); sky(z); h, w = img.shape[:2]; b, _ = trace(z, z, fr, 2, u, w // 2, h // 2, pool); b = np.maximum(cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC), 0) * gain; a = 1 - np.exp(-b.max(2, keepdims=True) * 9); smoke = np.float32([.16, .13, .115]) * a; return img * (1 - a) + b + smoke * np.clip(1 - b.max(2, keepdims=True) * 2, 0, 1)
UP = nrm([0, .62, .78]); SUN = nrm([-.75, .55, .30])
def orbit(s, u, blasts, dist=.17, ang=0., fov=46, lon=0):   # low over the Earth; blasts = [(east, north, size, seconds since)] in Earth radii around the site
    e = nrm(np.cross([0, 1, 0], UP)); n = np.cross(UP, e); s.sun = SUN; s.body([0, 0, 0], 1, 0, facing(SITE[0] + lon, SITE[1], UP), cloud=.75); s.cam(UP * (1 + dist) - n * dist * 2.45 + e * dist * (.5 + .05 * u), UP * (1 + dist * .26) + n * dist * .12, fov, roll=-5, up=UP); s.exp = 1.05
    for a, b, R, t in blasts:
        if t < 0: continue
        p = nrm(UP + e * a + n * b); k = 1 - math.exp(-t * .9); r = R * (.18 + .55 * k); s.heat(p, r, R * .35, ring=r + R * (1.0 + 1.5 * t), ringw=R * .22, temp=1.8 - .5 * k); s.vol(p, p, 1, len=R * (.45 + .9 * k), dens=5 / R * math.exp(-t * .10), temp=2.0 - .75 * k, t=t, seed=2); s.vol(p, p, 0, r0=r, len=R * (.4 + 2.1 * k), ang=.75, thick=R * (.12 + .15 * k), dens=4 / R * math.exp(-t * .25), temp=1.5 - .4 * k, t=t * 1.5, seed=4); s.light(p * (1 + R * 2.), [R * .9 * math.exp(-t * .5), R * .55 * math.exp(-t * .5), R * .3 * math.exp(-t * .5)]); s.flash = max(s.flash, 1.8 * math.exp(-t * 4))
def label(s, big, small, y=170, size=104, col=YEL, at=.15, x=960, out=99): s.text([(big, 1, col)] + ([(small, .42, WHT)] if small else []), y, size, col, at, out, x=x)
# ---------------------------------------------------------------- shots
def v_rule(s, u, d, q):
    blank(s); t0, t1, t2 = [tw('hundred', *a, q=q) for a in (('double',), ('four', 1), ('every',))]
    def post(img, uu, dd):
        p = Pen(plate()); p.T(480, 170, 'SPEED', 54, GY, st=0); p.T(1300, 170, 'ENERGY', 54, GY, st=0); n = 1 + (u > t0) + sum(u > t2 + .45 * i for i in range(2)); rows = [50, 100, 200, 400]
        for i in range(n):
            y = 280 + i * 165; a = pop(u, 0 if i == 0 else t0 if i == 1 else t2 + .45 * (i - 2)); p.T(480, y, f'{rows[i]} km/h', 74 * min(1.15, a), WT, a=min(1, a)); m = 4 ** i; ae = a if i != 1 else pop(u, t1); c = min(16, m); sz = {1: 64, 4: 64, 16: 50, 64: 27}[m]; g = sz * .14; rw = 1 if m < 64 else 3
            for j in range(m if m < 64 else 64):
                cc = 22 if m == 64 else 16; x = 980 + (j % cc) * (sz + g) * (.93 if m == 16 else 1); yy = y - (rw - 1) * (sz + g) / 2 + (j // cc) * (sz + g)
                if ae > 0: p.R(x, yy - sz / 2, x + sz * (.9 if m == 16 else 1), yy + sz / 2, YL if i else (255, 170, 60), a=min(1, ae) * cl((u - (t1 if i == 1 else t2 + .45 * (i - 2) if i > 1 else 0)) * 60 / m - j / m * 6 + 0 if i > 1 else 1), r=6)
        if u > t1: p.T(960, 905 if n < 4 else 905, '2× the speed = 4× the energy', 58 * min(1.1, pop(u, t1)), YL, a=pop(u, t1))
        return p.done()
    s.post = post
cl = FM.cl
def path(v, r0, T=9000, dt=4.):   # real orbit, km and s, launched sideways at radius r0
    P, V = np.array([0., r0]), np.array([v, 0.]); O = [P.copy()]
    for _ in range(int(T / dt)):
        a = -398600.4 * P / np.linalg.norm(P) ** 3; V2 = V + a * dt / 2; P = P + V2 * dt; V = V2 - 398600.4 * P / np.linalg.norm(P) ** 3 * dt / 2
        if np.linalg.norm(P) < 6371: break
        O.append(P.copy())
    return np.array(O) / 6371
PA, PB = path(25600 / 3.6 / 1000, 6371 * 1.055), path(51200 / 3.6 / 1000, 6371 * 1.03, 16000)
def fly_(s, u, d, P, D, tx, k0, cx=0.):   # the whole Earth, the car's real path, the car at its head
    s.sun = nrm([-.35, .75, .7]); s.body([0, 0, 0], 1, 0, facing(-60, 22, [0, .25, 1]), cloud=.8); s.cam([cx, .15, D], [cx, .12, 0], 40); s.exp = 1.05; P3 = np.concatenate([P, np.zeros((len(P), 1))], 1); X, Y, *_ = s.proj(P3, W, H); m = max(2, int(k0 * (len(P) - 1)))
    def post(img, uu, dd):
        p = Pen(img)
        if tx: a = np.linspace(0, 2 * np.pi, 121); c = s.proj(np.stack([1.055 * np.sin(a), 1.055 * np.cos(a), a * 0], 1), W, H); [p.L([(c[0][i], c[1][i]), (c[0][i + 1], c[1][i + 1])], CY, 3, .75) for i in range(0, 120, 2)]; p.T(1500, 215, 'orbit: 28,000 km/h', 40, CY, an='lm', a=(u - 1.2) * 4)
        p.L([(X[i], Y[i]) for i in range(0, m, 3)] + [(X[m], Y[m])], RD, 6); im = p.done(); r = math.degrees(math.atan2(-(Y[m] - Y[m - 2]), X[m] - X[m - 2])); return paste(im, 'side', X[m] + 14 * math.sin(math.radians(-r)), Y[m] - 26, 150 if tx else 130, r, bright=1.15)
    s.post = post
def v_ten(s, u, d, q): fly_(s, u, d, PA, 5.2 - .06 * u, 1, .03 + .92 * cl((u - .5) / (d - .9)))
def v_eleven(s, u, d, q): k = cl(u / d) ** 1.15; fly_(s, u, d, PB, 5.0 + 9.5 * k ** 1.5, 0, .012 + .42 * k ** 1.5, cx=2.6 * k ** 1.5)
def v_twelve(s, u, d, q):   # side by side round the Sun: the Earth is 5 % faster
    s.sun = nrm([-1, .12, .15]); s.body([.55, -.12, 0], .62, 0, facing(-30 + 6 * u, 15, [0, .1, 1]), cloud=.8); s.body([-9.2, 1.3, -16], 1.5, 4, rotY(.05 * u), atmo=0); s.cam([-.25, .1, 4.1], [-.15, 0, 0], 40); s.set(sunDisc=0, starI=.6); s.exp = 1.; g = np.random.default_rng(4); gl = starglow(s, [-9.2, 1.3, -16], 1.5, (2.2, 1.5, .8), 1.6, .8); s.over = gl
    def post(img, uu, dd):
        p = Pen(img); p.T(1290, 165, 'EARTH  107,000 km/h', 46, CY, a=(u - 2.2) * 4); p.T(560, 740, 'CAR  102,400 km/h', 46, RD, a=(u - .9) * 4)
        for i in range(26): y = g.uniform(60, 1020); x = (g.uniform(0, W + 600) - u * g.uniform(500, 900)) % (W + 600) - 300; p.L([(x, y), (x + g.uniform(60, 180), y)], WT, 1.5, .16)
        return paste(p.done(), 'side', 560 - 7 * u, 600 + 5 * math.sin(u * 1.7), 520, 1.5 * math.sin(u * 1.3), bright=1.2)
    s.post = post
def v_mountain(s, u, d, q):
    h = tw('twelve', 'mountain', q=q) + .25; desert(s, u, [(1.15, 8.0, .36, u - h)], amp=2700, y=800, look=1130, fov=38, base=1.15, sh=5 * math.exp(-max(0, u - h) * 2) * (u > h)); X, Y, *_ = s.proj(np.array([[-1150., 1200., 8000.]]), W, H); k = cl((u - h + .16) / .16)
    if h - .16 < u < h: o = s.over; s.over = beam((-200 + (X[0] + 200) * max(0, k - .5), 300 + (Y[0] - 300) * max(0, k - .5)), (-200 + (X[0] + 200) * k, 300 + (Y[0] - 300) * k), 5, (3, 1.4, .8), 14)
def v_three(s, u, d, q):
    hs = [.42, 1.72, 2.5]; desert(s, u, [(-.85, 2.7, .19, u - hs[0]), (-.12, 2.8, .30, u - hs[1]), (.80, 2.9, .48, u - hs[2])], sh=6 * sum(math.exp(-(u - h) * 3) for h in hs if u > h))
def gc(a, b, n=80):   # great circle between two (lon, lat)
    f = lambda p: v3(math.cos(math.radians(p[1])) * math.sin(math.radians(p[0])), math.sin(math.radians(p[1])), math.cos(math.radians(p[1])) * math.cos(math.radians(p[0]))); A, B = f(a), f(b); w = math.acos(A @ B); t = np.linspace(0, 1, n)[:, None]; return (np.sin((1 - t) * w) * A + np.sin(t * w) * B) / math.sin(w)
def v_nyl(s, u, d, q):
    R = facing(-37, 50, nrm([0, .12, 1])); s.sun = nrm([-.3, .6, .8]); s.body([0, 0, 0], 1, 0, R, cloud=.35, night=0); P = gc((-74, 40.7), (-.1, 51.5)) @ R; k = cl((u - .25) / (d - .9)); s.cam([0, .1, 2.85 - .05 * u], [0, .06, 0], 40); X, Y, *_ = s.proj(P * (1 + .10 * np.sin(np.linspace(0, np.pi, 80)))[:, None], W, H); m = max(1, int(k * 79))
    def post(img, uu, dd):
        p = Pen(img); p.L(list(zip(X[::4], Y[::4])), WT, 2, .35); p.L(list(zip(X[:m + 1], Y[:m + 1])), RD, 7); p.C(X[0], Y[0], 9, WT); p.C(X[-1], Y[-1], 9, WT); p.T(X[0] - 20, Y[0] + 48, 'NEW YORK', 42); p.T(X[-1] + 26, Y[-1] + 48, 'LONDON', 42); p.T(960, 170, f'{24.5 * k:.1f} s', 120, YL); im = p.done(); return paste(im, 'side', X[m], Y[m] - 24, 130, math.degrees(math.atan2(-(Y[m] - Y[m - 1]), X[m] - X[m - 1])), bright=1.2)
    s.post = post
def probe(p, x, y, k):   # Parker Solar Probe: white shield towards the Sun (left), dark body, small wings
    p.d.polygon([(2 * (x + a * k), 2 * (y + b * k)) for a, b in ((-60, -62), (-46, -70), (-46, 70), (-60, 62))], fill=(238, 236, 230, 255)); p.d.polygon([(2 * (x + a * k), 2 * (y + b * k)) for a, b in ((-46, -40), (0, -24), (0, 24), (-46, 40))], fill=(60, 64, 74, 255)); p.R(x, y - 26 * k, x + 62 * k, y + 26 * k, (120, 104, 70), r=3); p.R(x + 6 * k, y - 20 * k, x + 56 * k, y + 20 * k, (166, 142, 92), r=2)
    for sg in (-1, 1): p.d.polygon([(2 * (x + a * k), 2 * (y + sg * b * k)) for a, b in ((14, 26), (46, 26), (66, 66), (34, 66))], fill=(40, 62, 120, 255)); p.L([(x + 62 * k, y + sg * 12 * k), (x + 96 * k, y + sg * 44 * k)], (190, 190, 196), 2 * k)
def v_probe(s, u, d, q):   # the car (819,200) passes the fastest thing ever built (690,000)
    s.set(starI=.4, sunDisc=0); s.body([-3.6, -.3, -5], 2.6, 4, rotY(.04 * u), atmo=0); s.cam([0, 0, 5], [0, 0, 0], 40); s.over = starglow(s, [-3.6, -.3, -5], 2.6, (2.3, 1.4, .6), 1.2, .7); s.exp = .5
    def post(img, uu, dd): p = Pen(img); xp = 1380 + 0 * u; probe(p, xp, 380, 1.5); p.T(xp + 20, 545, 'fastest thing ever built', 38, WT); p.T(xp + 20, 592, 'Parker Solar Probe, 690,000 km/h', 32, GY); return paste(p.done(), 'side', -250 + 720 * u, 720, 430, 0, bright=1.25)
    s.post = post
def v_hiro(s, u, d, q):
    h = .75; desert(s, u, [(0, 3.0, .46, u - h)], sh=6 * math.exp(-max(0, u - h) * 2) * (u > h), red=.06 * (u > h)); label(s, '33 KILOTONS', 'two Hiroshimas', at=tw('sixteenb', 'two', q=q))
def v_dash(s, u, d, q):
    blank(s); k = cl((u - .5) / 2.4); n = int(k * 15.999); v = 50 * 2 ** n
    def post(img, uu, dd):
        im = plate().copy(); im[:] = (im * .5).astype('u1'); p = Pen(im); cx, cy, r = 960, 640, 430; p.d.arc([(cx - r) * 2, (cy - r) * 2, (cx + r) * 2, (cy + r) * 2], 160, 380, fill=(70, 84, 110, 255), width=16); f = (k * 15.999 + .5) / 16.5; p.d.arc([(cx - r) * 2, (cy - r) * 2, (cx + r) * 2, (cy + r) * 2], 160, 160 + 220 * f, fill=(*RD, 255), width=28)
        for i in range(17): a = math.radians(160 + 220 * i / 16); p.L([(cx + (r - 62) * math.cos(a), cy + (r - 62) * math.sin(a)), (cx + (r - 24) * math.cos(a), cy + (r - 24) * math.sin(a))], WT, 5, .8)
        a = math.radians(160 + 220 * f); p.L([(cx + 250 * math.cos(a), cy + 250 * math.sin(a)), (cx + 395 * math.cos(a), cy + 395 * math.sin(a))], RD, 12); p.T(cx, cy - 40, f'{v:,}', 128, WT, st=0); p.T(cx, cy + 58, 'km/h', 48, GY, st=0); return p.done()
    s.post = post
def v_twenty(s, u, d, q):
    w = lambda x, k=0: tw('twenty', x, k, q); hs = [w('seventeen') + .35, w('eighteen') + .35, w('nineteen') + .35]; e, h = w('each') - .1, w('crash') + .75
    if u < h - .75:
        desert(s, u, [(-1.0, 3.0, .20, u - hs[0]), (-.25, 3.1, .32, u - hs[1]), (.85, 3.3, .51, u - hs[2])], fov=56, look=760, sh=7 * sum(math.exp(-(u - x) * 3) for x in hs if u > x))
        for i, x in enumerate((355, 815, 1427)): s.text([(['130 kt', '530 kt', '2.1 Mt'][i], 1, YEL)], 870, 54, YEL, hs[i] + .5, x=x)
        [s.text([('×4', 1, WHT)], 805, 84, WHT, e + .35 * i, x=x) for i, x in enumerate((585, 1120))]
    else: desert(s, u, [(0, 3.2, .74, u - h)], fov=62, look=1000, sh=10 * math.exp(-max(0, u - h) * 1.6) * (u > h), red=.12 * (u > h)); label(s, '8.5 MEGATONS', 'a hydrogen bomb', at=w('hydrogen'))
    if u >= h - .75: s.flash *= .8
def v_big(s, u, d, q): h = .9; orbit(s, u, [(0, 0, .017, u - h)], dist=.10)
def v_tsar(s, u, d, q):
    orbit(s, u + 2, [(0, 0, .017, u + 1.1)], dist=.10); a, b = tw('twentytwo', 'fifty', q=q), tw('twentytwo', 'this', q=q)
    def post(img, uu, dd):
        p = Pen((img * (1 - .55 * cl(u * 3))).astype('u1')); r = 120
        def ball(x, y, r, f=1., al=1.):
            for j in range(12, 0, -1): p.C(x, y, r * (1 + j * .035), (255, 120, 40), .045 * al)
            for j in range(10): p.C(x, y, r * (1 - j * .1), (255, 140 + 11 * j, 50 + 19 * j), .92 * al)
            if f < 1: p.d.rectangle([(x - r * 1.5 + r * 3 * f) * 2, (y - r * 1.5) * 2, (x + r * 1.6) * 2, (y + r * 1.5) * 2], fill=(0, 0, 0, 0))
        ka = min(1, pop(u, .4)); ball(430, 470, r, al=ka); p.T(430, 700, '50 MEGATONS', 50, WT, a=(u - a) * 5); p.T(430, 752, 'biggest bomb ever set off', 34, GY, a=(u - .5) * 5)
        if u > b: [ball(1000 + 290 * j, 470, r, f=1. if j < 2 else .74) for j in range(3) if u > b + .22 * j]; p.T(1290, 700, '137 MEGATONS', 50, YL, a=(u - b - .3) * 5); p.T(1290, 752, 'one car', 34, GY, a=(u - b - .3) * 5)
        return p.done()
    s.post = post
@lru_cache(None)
def moonpng(k): return np.asarray(Image.open(f'out/dc/spr/moon{k}.png').convert('RGBA').resize((W, H), Image.LANCZOS)).astype('f4') / 255
def v_moon(s, u, d, q):   # the Earth is drawn at its true size for this lens (1.9 deg wide in an 8.6 deg view)
    m = q['mode']; up = nrm([0, math.tan(math.radians(4.35)), 1]); el = nrm([math.tan(math.radians(-3.3)), 0, 0]) * 0; dr = nrm([.058, .037, -1]); s.sun = nrm([.55, .35, .75]); s.cam([0, 0, 0], [0, 0, -1], 15.2); D = 60.3; c = dr * D; R = facing(SITE[0] + 18, 20, -dr); s.body(c, 1, 0, R, cloud=.8); s.set(sunDisc=0, starI=0); s.exp = 1.; h = 1.2 if m == 0 else -.4 if m == 1 else -6.; t = u - h
    ln = facing(SITE[0], SITE[1], [0, 0, 1])[:, 2]; p = c + (ln @ R); k = 1.0 if m == 0 else 1.6
    if t > 0: s.light(p + nrm(p - c) * .10, [k * .25 * math.exp(-t * .4), k * .16 * math.exp(-t * .4), k * .09 * math.exp(-t * .4)]); s.heat(p, .012 * k, .02 * k, ring=min(.05, .02 + .02 * t), ringw=.012, temp=1.8)
    X, Y, *_ = s.proj(p[None], W, H); t0 = tw('ten10', 'ten', q=q) if m == 2 else 9
    def over_(img, dep, fr, uu, pool):
        if t < 0: return img
        hh, ww = img.shape[:2]; f = ww / W; y, x = np.mgrid[0:hh, 0:ww].astype('f4'); r = np.hypot(x - X[0] * f, y - Y[0] * f) / f; b = k * (2.4 * math.exp(-t * .7) + .55 * math.exp(-max(0, t) * .08)); g = b * (4 * np.exp(-(r / 7) ** 2) + .5 * np.exp(-r / 26) + .05 * np.exp(-r / 160)); return img + g[..., None] * np.float32([1.3, 1., .72])
    s.over = over_; g = np.random.default_rng(6); ST = [(g.uniform(0, W), g.uniform(0, 640), g.uniform(.7, 1.7), g.uniform(.2, .8)) for _ in range(90)]
    def post(img, uu, dd):
        p = Pen(img); ex, ey, *_ = s.proj(c[None], W, H); [p.C(x, y, q_, (235, 240, 255), o) for x, y, q_, o in ST if math.hypot(x - ex[0], y - ey[0]) > 150]; img = p.done(); a = moonpng(1 if u > t0 else 0); j = 10 * math.exp(-(u - t0) * 9) * math.sin((u - t0) * 40) if u > t0 else 0; z = 1 + .010 * u; M = np.float32([[z, 0, (1 - z) * W / 2], [0, z, (1 - z) * H * .8 + j]]); a = cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REPLICATE); f = 1 + .5 * math.exp(-max(0, t) * 2.) * (t > 0); return np.clip(img * (1 - a[..., 3:]) + np.clip(a[..., :3] * f, 0, 1) * a[..., 3:] * 255, 0, 255).astype('u1')
    s.post = post
def v_pair(s, u, d, q): a, b = tw('twentyfour', 'twenty', q=q) + .45, tw('twentyfour', 'twenty', 1, q=q) + .45; orbit(s, u, [(-.055, -.02, .021, u - a), (.035, .01, .034, u - b)], dist=.14); label(s, '2,500 MEGATONS', None, at=tw('twentyfour', 'megatons', q=q) - .9)
def bar(p, y, f, lab=None, col=RD, a=1.):   # speed on a scale that ends at light
    x0, x1 = 260, 1660; p.R(x0, y - 16, x1, y + 16, (52, 66, 96), a, 16); p.R(x0, y - 16, x0 + (x1 - x0) * f, y + 16, col, a, 16); p.L([(x1, y - 95), (x1, y + 95)], CY, 7, a); p.T(x1, y - 130, 'SPEED OF LIGHT', 38, CY, a=a); p.T(x0, y + 62, '0', 36, GY, a=a, st=0); return x0 + (x1 - x0) * f
def v_light(s, u, d, q):
    blank(s); k = ss(.3, 2.0, u) * .388
    def post(img, uu, dd):
        p = Pen(plate()); x = bar(p, 600, k); p.T(960, 250, f'{k * 100:.0f} %', 190, YL); 
        if u > 3.2: a = cl((u - 3.2) * 3) * (.55 + .25 * math.sin(u * 4)); p.R(x, 584, 260 + 1400 * .777, 616, (255, 216, 74), a * .8, 0); p.T((x + 260 + 1400 * .777) / 2, 690, 'one more', 48, YL, a=(u - 3.2) * 4)
        return paste(p.done(), 'side', x - 100, 545, 220, 0, bright=1.25)
    s.post = post
def v_number(s, u, d, q):
    blank(s); w = lambda x, k=0: tw('start', x, k, q); a, b, c, e = w('eight') + .1, w('eight', 1), w('eight', 2), w('seventy')
    def post(img, uu, dd):
        p = Pen(plate()); f = F(400, 'Black'); y = 420; t = '838,860,800'; x = 960 - f.getlength(t) / 4; 
        for i, (g, at) in enumerate((('838,', a), ('860,', b), ('800', c))): p.T(x, y, g, 200, YL if u < e else WT, an='lm', a=(u - at) * 6); x += f.getlength(g) / 2
        p.T(960, 580, 'km/h', 70, GY, a=(u - c - .4) * 5, st=0); p.T(960, 780, '78 % of the speed of light', 74 * min(1.1, max(.01, pop(u, e))), CY, a=pop(u, e)); return p.done()
    s.post = post
def v_moonrace(s, u, d, q):   # Earth to Moon at true distance scale: 384,400 km / 233,000 km/s = 1.65 s, played in real time
    k = cl((u - .75) / 1.65); s.sun = nrm([-.4, .4, .8]); s.body([-26.5, 0, 0], 1, 0, facing(-60, 20, [0, 0, 1]), cloud=.8); s.body([26.5 + 0, 0, 0], .273, 1, facing(0, 0, [-.2, 0, 1])); s.cam([0, 0, 92], [0, 0, 0], 40); s.set(starI=.4); X, Y, *_ = s.proj(np.array([[-25.4, 0, 0], [26.2, 0, 0.]]), W, H); x = X[0] + (X[1] - X[0]) * k; s.exp = 1.3
    if 0 < k: s.over = beam((X[0], Y[0]), (x, Y[0]), 3.5, (3, 1.3, .7), 12 if k < 1 else 0)
    def post(img, uu, dd): p = Pen(img); p.T(X[0] - 14, Y[0] + 70, 'EARTH', 34, WT); p.T(X[1] + 6, Y[0] + 70, 'MOON', 34, WT); p.T(960, 330, f'{1.65 * k:.2f} s', 120, YL); p.T(960, 420, 'real time', 38, GY); return p.done()
    s.post = post
def v_last(s, u, d, q): orbit(s, u, [(0, 0, .062, u + .25)], dist=.17); s.flash = 5. * math.exp(-u * 1.9); label(s, '17,000 MEGATONS', None, at=.75, size=120)
def v_dots(s, u, d, q):   # 342 of the biggest bomb, in one parking space
    blank(s); a, b = tw('white', 'all', q=q) - .1, tw('white', 'all', 1, q=q) - .1
    def post(img, uu, dd):
        p = Pen(plate()); n = 342; cn = 38; g = np.random.default_rng(3); k = ss(b, b + 1.3, u); m = int(n * cl(u / 1.9)); z = 1 - .82 * k; cx, cy = 960, 470 + 60 * k
        if k > 0: p.R(cx - 135, cy - 255, cx + 135, cy + 255, (48, 50, 56), k); [p.L([(cx + sx * 135, cy - 255), (cx + sx * 135, cy + 255)], WT, 10, k) for sx in (-1, 1)]; p.L([(cx - 135, cy - 255), (cx + 135, cy - 255)], WT, 10, k)
        for i in range(m):
            x = (i % cn - (cn - 1) / 2) * 44; y = (i // cn - 4) * 62; bx, by = g.uniform(-105, 105), g.uniform(-220, 220); x = x * (1 - k) + bx * k; y = y * (1 - k) + by * k; p.C(cx + x, cy + y, 19 + 3 * k, (255, 120, 40), .35); p.C(cx + x, cy + y, 13, (255, 200, 90))
        p.T(960, 880, f'{m} × the biggest bomb ever', 62, YL, a=1 - k * 3); return p.done()
    s.post = post
@lru_cache(None)
def crat(): return np.asarray(Image.open('out/dc/spr/crater.png').convert('RGB'))
def v_crater(s, u, d, q):
    blank(s)
    def post(img, uu, dd):
        z = 1.10 - .025 * u; im = cv2.warpAffine(crat(), np.float32([[z, 0, (1 - z) * 960], [0, z, (1 - z) * 540]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); p = Pen(im); a = cl((u - 1.1) * 5); x0, x1, y = 960 - 455 * z, 960 + 455 * z, 330; p.L([(960 - 455 * z * a, y), (960 + 455 * z * a, y)], WT, 6, a); [p.L([(960 + sx * 455 * z * a, y - 22), (960 + sx * 455 * z * a, y + 22)], WT, 6, a) for sx in (-1, 1)]; p.T(960, y - 75, '10 KM', 110, YL, a=a); return p.done()
    s.post = post
def v_again(s, u, d, q):
    blank(s); k = u > tw('again', 'again', q=q)
    def post(img, uu, dd): p = Pen(plate()); a = pop(u, tw('again', 'again', q=q)) if k else 1; p.T(960, 470, '1,677,721,600' if k else '838,860,800', 170 * min(1.15, a), RD if k else WT); p.T(960, 610, 'km/h', 66, GY, st=0); return p.done()
    s.post = post
def v_limit(s, u, d, q):
    blank(s); w = lambda x, k=0: tw('no', x, k, q); a, b = w('double'), w('faster')
    def post(img, uu, dd):
        p = Pen(plate()); f = .777 + .215 * (1 - math.exp(-max(0, u - a) * .9)); sh = 0 if u < b else 5 * math.exp(-((u - b) % 1.6) * 5) * math.sin(u * 60); x = bar(p, 600, f)
        if u < 2.: p.T(960, 300, 'NO.', 200 * min(1.1, max(.01, pop(u, .1))), RD)
        elif u > b - .2: p.T(960, 250, '155 %', 150, RD, a=(u - b + .2) * 5 if u < w("that's") else 1 - (u - w("that's")) * 4); p.T(960, 352, 'of the speed of light', 44, GY, a=(u - b + .2) * 5 if u < w("that's") else 0)
        t = w("that's", 1)
        if u > t: p.d.ellipse([(960 - 120) * 2, (290 - 120) * 2, (960 + 120) * 2, (290 + 120) * 2], fill=(245, 245, 245, 255), outline=(215, 30, 30, 255), width=44); p.T(960, 268, '1,080', 58, (20, 22, 30), st=0); p.T(960, 322, 'MILLION', 28, (20, 22, 30), st=0)
        return paste(p.done(), 'side', x - 112 + sh, 545, 220, 0, bright=1.25)
    s.post = post
def beta(k): g = 1 + (1 / math.sqrt(1 - .777267 ** 2) - 1) * k; return math.sqrt(1 - 1 / g / g)
def v_curve(s, u, d, q):
    blank(s); w = lambda x, k=0: tw('why', x, k, q); st = [(0, 1, 'THIS CRASH', '77.7 %'), (w('double'), 2, '2× the energy', '88.8 %'), (w('ten'), 10, '10× the energy', '98.9 %'), (w('million') - .1, 1e6, '1,000,000× the energy', '99.9999999999 %')]
    def post(img, uu, dd):
        p = Pen(plate()); x = lambda e: 300 + math.log10(e) / 6 * 1240; y = lambda b: 760 - (b - .70) / .30 * 520; p.L([(230, 240), (1700, 240)], CY, 6); p.T(1700, 205, 'SPEED OF LIGHT', 36, CY, an='rm'); p.L([(230, 200), (230, 800), (1700, 800)], GY, 3, .7); p.T(1700, 838, 'energy', 34, GY, an='rm', st=0); p.T(214, 520, 'speed', 34, GY, an='rm', st=0); i = max(j for j in range(4) if u >= st[j][0]); e0 = math.log10(st[max(0, i - 1)][1]); e1 = math.log10(st[i][1]); L = e0 + (e1 - e0) * ss(0, 1.0, u - st[i][0]) if i else 0
        E = np.linspace(0, max(L, .001), 120); p.L([(x(10 ** z), y(beta(10 ** z)) + 5) for z in E], RD, 8); p.T(960, 520, st[i][3], 130 if i < 3 else 112, YL); p.T(960, 620, st[i][2], 48, WT); return paste(p.done(), 'side', x(10 ** L), y(beta(10 ** L)) + 46, 150, 0, bright=1.25)
    s.post = post
RC = [('fifty', 0, .92), ('hundred', 0, .78), ('twohundred', 1, .7), ('four', 2, .8), ('eight', 1, .6), ('seven', 2, .5), ('eightb', 1, .7), ('nine', 1, .3), ('sixteenb', 0, .55), ('twenty', 0, .9), ('pair', 0, .6), ('white', 0, .5)]; RN = [50, 100, 200, 400, 800, 3200, 6400, 12800, 1638400, 26214400, 419430400, 838860800]
def v_recap(s, u, d, q):   # earlier shots, half a second each
    blank(s); k = min(11, int(u / d * 12)); n, j, f = RC[k]; n = 'twentyfour' if n == 'pair' else n; z = [x for x in FM.S if x['sc'] == n][j]; fr = z['a'] + min(z['n'] - 2, int((f * z['n']) + (u - k * d / 12) * FPS))
    def post(img, uu, dd):
        im = None
        for g in (fr, fr - 1, fr + 1): 
            P = f"{os.environ.get('OUT', 'out/dc/f')}/{g:05d}.jpg"
            if im is None and os.path.exists(P): im = cv2.resize(cv2.imread(P)[..., ::-1], (W, H), interpolation=cv2.INTER_CUBIC)
        p = Pen(plate() if im is None else im); p.T(960, 480, f'{RN[k]:,} km/h', 130, YL); return p.done()
    s.post = post
def render(f, spp=3, sc=1., pool=None):
    i, u = FM.FR[f]; q = FM.S[i]; fn = globals()['v_' + q['fn']]; d = q['len']; s, s1 = Shot(), Shot(); fn(s, u, d, q); fn(s1, u + .5 / FPS, d, q); w, h = int(W * sc) // 8 * 8, int(H * sc) // 8 * 8
    if getattr(s, 'flat', 0): out = np.zeros((H, W, 3), 'u1')
    else:
        img, dep = trace(s, s1, f, spp, u + i * 7, w, h, pool)
        if s.over: img = s.over(img, dep, f, u, pool)
        out = finish(img, s, f, u); out = cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC) if (w, h) != (W, H) else out
    if s.post: out = s.post(out, u, d)
    captions(out, s, u, d); return out
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    if sys.argv[1] == 'still':
        fr = [int(x) for x in sys.argv[2].split(',')]; T = (634, 357); n = 3; im = Image.new('RGB', (T[0] * n, T[1] * ((len(fr) + n - 1) // n)))
        with ThreadPoolExecutor(int(os.environ.get('TH', 4))) as pool:
            for k, f in enumerate(fr):
                x = Image.fromarray(render(f, 2, .5, pool)).resize(T, Image.LANCZOS); ImageDraw.Draw(x).text((5, 5), f"{FM.S[FM.FR[f][0]].get('fn')} {f}", fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0)); im.paste(x, (k % n * T[0], k // n * T[1]))
        im.save(sys.argv[3], quality=90)
    else:
        out = os.environ.get('OUT', 'out/dc/f'); os.makedirs(out, exist_ok=True); cv2.setNumThreads(1); sc = float(os.environ.get('SC', 1)); L = [f for f in range(FM.TOT) if FM.S[FM.FR[f][0]]['kind'] == 'c' and FM.S[FM.FR[f][0]]['fn'] != 'recap']; L += [f for f in range(FM.TOT) if FM.S[FM.FR[f][0]].get('fn') == 'recap'] if len(sys.argv) > 2 else []
        for f in L:
            fn = f'{out}/{f:05d}.jpg'
            if os.path.exists(fn): continue
            try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            cv2.imwrite(fn + '.tmp.jpg', render(f, 3, sc)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 96]); os.replace(fn + '.tmp.jpg', fn); os.remove(fn + '.lock')
