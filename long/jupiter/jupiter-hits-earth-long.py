"""Long-form #5: What if Jupiter hit Earth?   WH=1920x1080 python3 cine/cine.py long/jupiter/jupiter-hits-earth-long.py render
All numbers from sim/fall.py (output: sim/fall.txt). Jupiter on an ellipse from 5.2 AU to 1 AU: 2.73 years, 8.8 km/s relative to Earth, 57.8 km/s at contact.
  Same width as the Moon 16.5 days out; its tide equals the Moon's at 11.1 d, 10x at 4.3 d, 100x at 37 h, 1000x at 12.6 h. (Tide = M/d^3.)
  Moon unbound at 3.3 million km (2.3 d); 72 runs with different Moon phases: 53 flung away (74%), 19 hit Jupiter (26%).
  Solid Earth tide from the Moon ~30 cm twice a day; x1000 = hundreds of metres. ~10% of people live below 10 m elevation (McGranahan et al. 2007).
  Radiation: Io's orbit ~36 Sv/day, lethal in hours; Earth's air is 1,030 g/cm2 = ~10 m of water. Moons: disc of (R_E + R_moon), focusing, over each orbit's circumference, summed over 4 moons ~2%.
  Weight at contact, near side: tidal pull = GM/R^2 - GM/(R+Re)^2 = 0.40 g, so 60% is left. Lift-off would need a centre distance of 55,000 km, inside Jupiter (71,500 km).
  Fluid Roche limit 2.44 R_J (1.326/5.51)^(1/3) = 108,000 km, 9.6 min before contact, 49 km/s. Earth sinks its own diameter in 220 s = 3 min 40 s.
  Energy 1.0e34 J = 40x Earth's binding energy, 1/210 of Jupiter's (2.1e36 J). Rock dissolves in Jupiter's metallic hydrogen (Wilson & Militzer 2012). 317.8 + 1 = 318.8 Earths.
Lengths in Earth radii in space shots."""
import os, sys, math; D_ = os.path.dirname(os.path.abspath(__file__)); from kit3d import *; import narrated
TL = narrated.timeline(D_, extra=dict(verdict=.3, sky=1.0, far=.6, count=1.0, hook=.2)); SC = {n: (a, d) for n, a, d in TL['scenes']}
RJ = 10.97; JC = '#ffc98a'; GRN = '#7df0a0'
def say(sc, x):
    """time inside scene sc when the phrase containing x starts, on the frame grid"""
    a, d = SC[sc]; return round((next(p[0] for p in TL['phrases'] if x in p[2] and a - .3 <= p[0] < a + d) - a) * 30) / 30
def cuts(s, u, d, L):
    """hard cuts inside a scene: L = [(start, fn(s, u, d))]; both motion-blur samples of a frame stay in the same cut"""
    f = math.floor(u * 30 + .02) / 30 + .001; i = max(j for j, (t, _) in enumerate(L) if j == 0 or f >= t); a = L[i][0]; b = L[i+1][0] if i + 1 < len(L) else d; L[i][1](s, max(0., u - a), b - a)
def jup(s, c, tilt=.10, rot=2.0, r=RJ, **k): s.body(c, r, 5, rotZ(tilt) @ rotY(rot), **k)
def sky(s, deg, az, el, tilt=.12, rot=2.0, dist=1000, type=5, **k):
    """a world of apparent width deg in a ground scene, centre at azimuth az / elevation el (degrees; az 0 = straight ahead)"""
    a, e = math.radians(az), math.radians(el); dr = v3(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); s.body(dr * dist, dist * math.sin(math.radians(deg / 2)), type, facing(0, 0, -dr) if type == 1 else rotZ(tilt) @ rotY(rot), **k)
def big(s, a, b=None, col=YEL, at=.12, x=None, y=250, size=120, out=99, k=.38): s.text([(a, 1, col)] + ([(b, k, WHT)] if b else []), y, size, col, at, out, x=x)
# ---- countdown readout, from the simulation table
_T = [(float(p[0]), float(p[1]), float(p[6])) for p in (l.split() for l in open(D_ + '/sim/fall.txt')) if len(p) == 8 and p[0][0].isdigit()]
_t = np.array([x[0] for x in _T])[::-1]; _d = np.array([x[1] for x in _T])[::-1]
def dist(t): return float(np.exp(np.interp(math.log(max(t, 1e-3)), np.log(_t), np.log(_d))))     # million km between centres
def width(t): return 2 * math.degrees(math.asin(min(1, .071492 / dist(t))))
def tstr(t): h = t * 24; return f'{t:.0f} DAYS' if t >= 2.95 else f'{t:.1f} DAYS' if t >= 2 else f'{h:.0f} HOURS' if h >= 2.95 else f'{int(h*60):d} MIN' if h*60 >= 2 else f'{int(h*3600):d} SEC'
_pan = {}
def lab(t, size, col):
    k = (t, size, col)
    if k not in _pan:
        if len(_pan) > 900: _pan.clear()
        f = font(size, 'ExtraBold'); a = Image.new('RGBA', (620, int(size * 2)), (0, 0, 0, 0)); m = Image.new('L', a.size, 0); ImageDraw.Draw(a).text((4, size * .4), t, font=f, fill=col); ImageDraw.Draw(m).text((4, size * .4), t, font=f, fill=255, stroke_width=2, stroke_fill=255); A = np.asarray(a).astype(np.float32) / 255; h = np.clip(cv2.GaussianBlur(np.asarray(m).astype(np.float32) / 255, (0, 0), 4) * 1.6, 0, 1) * .75; al = A[..., 3:4]; _pan[k] = np.dstack([A[..., :3] * al, al + h[..., None] * (1 - al)])
    return _pan[k]
CLOCK = dict(sixteen=(16.5, 14), eleven=(11, 9.5), tenth=(4.3, 3.4), moonlost=(2.3, 1.7), wave=(37/24, 33/24), coast=(33/24, 30/24), verdict=(29/24, 27/24), inland=(15/24, 14/24), bulge=(13/24, 12/24), quakes=(12/24, 9/24))
def hud(img, n, u, d):
    t = lerp(*CLOCK[n], u / d); dd = dist(t); x, y = 64, 48; op = min(1, u * 4 + .3); tide = (11.362 / dd) ** 3
    for a, b, col in (('TIME LEFT', tstr(t), YEL), ('DISTANCE', f'{dd:.1f} million km', '#ffffff'), ('PULL ON THE SEA', f'{tide:.1f}× the Moon' if tide < 9.5 else f'{round(tide, -1 if tide > 95 else 0):,.0f}× the Moon', CYA)): put(img, lab(a, 28, '#c8d2e2'), x + 310, y + 14, 1, op); put(img, lab(b, 52, col), x + 310, y + 62, 1, op); y += 118
SUS = ['RADIATION', 'GRAVITY', 'FLYING MOONS', 'THE SEA', 'THE SKY ON FIRE']
def board(st, x=1500, y=300, size=60, at=0., steps=None, gap=104):
    """post hook: the suspects. st = {index: 'no' | 'yes'}; steps = {index: time it appears}; at = when the last verdict lands"""
    def f(img, u, d):
        for i, n in enumerate(SUS):
            t0 = steps[i] if steps else 0
            if u < t0: continue
            q = st.get(i); new = q and i == list(st)[-1]; q = q if not new or u >= at else None; pop = 1 + .25 * math.exp(-(u - max(t0, at if new and q else 0)) * 10) * bool(steps or (new and q))
            put(img, textimg((n,), size, '#8b93a3' if q == 'no' else ORA if q == 'yes' else WHT), x, y + i * gap, pop, .55 if q == 'no' else 1)
            if q == 'no': w = font(size).getlength(n) / 2 + 14; cv2.line(img, (int(x - w), y + i * gap), (int(x + w), y + i * gap), (120, 235, 155), 7, cv2.LINE_AA)
        return img
    return f
def verdict_(s, yes, at, x=None, y=880, size=120): s.text([('GUILTY' if yes else 'NOT GUILTY', 1, ORA if yes else GRN)], y, size, ORA if yes else GRN, at, 99, x=x)
def subtitle(img, t):
    for a, b, x in TL['phrases']:
        if a <= t < b: T = textimg((x,), 46, WHT); put(img, T, W / 2, 1000, min(1, 1700 / T.shape[1]), min(1, .4 + (t - a) * 9))
# ---- building blocks
def crash(s, u, t, a, c, sink, R=1.4, e_burn=.35):
    """Earth meeting the cloud tops: c = Jupiter's centre, a = outward direction of the contact point"""
    hp = c + a * RJ; s.body(hp + a * (1 - sink), 1, 0, facing(-80 + 2 * u, 15, [0, .1, 1]), burn=e_burn, cloud=.7, melt=.05 + .05 * t, seed=4); s.heat(hp, R * (.7 + .5 * t), .5, ring=R * (1.3 + 1.6 * t), ringw=.22 * R, temp=1.7); s.vol(hp, a, 0, r0=R * (.62 + .35 * t), len=R * (.5 + 1.5 * t), ang=.55, thick=.10 * R, dens=5 / R, temp=1.75, t=t * 2); s.vol(hp, a, 1, len=R * (.75 + .5 * t), dens=3 / R, temp=1.9, t=t, seed=3); s.light(hp + a * 1.2 + v3(0, 0, 1.5), [7, 3.2, 1.3]); ejecta(s, t + .1, 3600, 5, hp, a, R * .7, v=(.6, 3.6), ang=(.05, 1.0), size=.018, heat=1.9, grav=.35)
def flood(s, u, h, cam=240, look=300, deg=6, az=14, el=22, fov=62, sun=(.65, .32, -.35), amp=3., city=420, sh=0., roll=0):
    """a drowned city: the water stands h metres above the streets"""
    s.sun = nrm(sun); s.set(ground=1, seaAmp=amp, cityH=city, cloudCov=.45, tsuZ=-26000, tsuH=h * 2.05, tsuW=9000, hazeKm=17); q = shake(u, sh); s.cam(v3(0, cam, 0) + q, v3(20, look, 800) + q, fov, roll=roll); sky(s, deg, az, el); s.exp = 1.08
def earth(s, c=(0, 0, 0), lon=-80, lat=15, r=1, **k): s.body(c, r, 0, facing(lon, lat, [0, .05, 1]), **k)
# ---- scenes
def hook(s, u, d):
    def a(s, u, d):
        s.sun = nrm([-.35, .42, .85]); c = v3(-7.5, -3.8, -3.5); n = nrm([.80, .46, .40]); t = .22 + .20 * u; crash(s, u, t, n, c, .10 + .10 * u); jup(s, c, .25, 2.35 + .02 * u); sh = shake(u, .07 * math.exp(-u)); s.cam(v3(1.0, 2.6, 13.4 - .45 * u) + sh, v3(.8, 2.6, 0) + sh, 58, roll=-5 + u); s.flash = .5 * math.exp(-u * 5); s.exp = .85; s.text([('What if JUPITER', .62, WHT), ('HIT EARTH?', 1, ORA)], 230, 170, ORA, 0.0)
    def b(s, u, d): dusk(s, u, 30 + u)
    cuts(s, u, d, [(0, a), (say('hook', 'And long'), b)])
def dusk(s, u, deg, el=26, az=9, people=True, fov=62):
    s.sun = nrm([-.80, .20, -.05]); s.set(ground=1, cityH=430, cityLit=.12, cloudCov=.25, hazeKm=20, starI=.4, skyGain=.6); s.exp = 1.4; s.cam([0, 270, 0], [0, 395 + 8 * u, 800], fov); sky(s, deg, az, el, rot=2.0 + .03 * u)
    if people: s.post = crowd([(430, 985, 215, 0), (520, 988, 205, 0), (640, 990, 150, 0)], [(0, 985), (1920, 985)])
def belts_(s, u, k=0., e=True):
    s.sun = nrm([-.6, .3, .7]); n = nrm([.10, 1, .22]); c = v3(-3.0, 0, -14); jup(s, c, -.10, 2.0 + .03 * u); g = np.random.default_rng(3); m = 5200; r = 14.5 + 12 * g.random(m) ** 1.3; an = g.uniform(0, 6.283, m) + u * 5 / r ** .5; e1 = nrm(np.cross(n, [0, 0, 1])); e2 = np.cross(n, e1); z = g.normal(0, 1, m) * 1.3; P = c + (np.cos(an) * r)[:, None] * e1 + (np.sin(an) * r)[:, None] * e2 + n * z[:, None]; s.rocks.append((P, .030 * g.uniform(.4, 1.3, m), 1.5, 1.5)); s.vol(c, n, 2, r0=13.5, len=28, thick=.05, dens=.10, temp=1.0, t=u)
    base = lambda img, dep, fr, u_, pool: np.dstack([img[..., 0] * .80, img[..., 1] * .72, img[..., 2] * 1.5 + img[..., 0] * .35 * (dep > 5e8)]).astype(np.float32); s.over = base; s.cam(v3(1, 4.5, 30 - .5 * u), v3(-1, .3, -8), 50, roll=-7)
def moonsrun(s, u, d, k):
    """Earth falling past the Galilean moons towards Jupiter"""
    s.sun = nrm([-.75, .35, .55]); jup(s, [4.0, 1.5, -46 + 18 * k], .15, 2.1 + .02 * u); earth(s, [.0, -.35, 0], lon=-70 + 3 * u); s.cam([.2, .35, 5.6], [.35, .1, 0], 52, roll=-4 + 2 * k); L = []
    for i, (nm, t, r, x, y, sp) in enumerate((('Callisto', 8, .38, -2.6, .9, 0.), ('Ganymede', 1, .41, 3.1, -.9, .22), ('Europa', 1, .245, -2.3, -.95, .44), ('Io', 10, .286, 2.5, 1.0, .64))):
        z = -34 + 62 * (k - sp) / .42; z = z if -36 < z < 5.0 else None
        p = v3(x, y, z) if z is not None else v3(0, 0, 60); s.body(p, r, t, rotY(i + .1 * u))
        if z is not None:
            X, Y, zz, pr = s.proj(p[None], W, H); q = s.proj(v3(0, -.35, 0)[None], W, H); clear = (math.hypot(X[0] - q[0][0], Y[0] - q[1][0]) - q[3][0]) / 60 if zz[0] > q[2][0] else 1   # no label while the moon is hidden behind Earth
            L.append((nm, X[0], Y[0], pr[0] * r, zz[0], clamp(clear)))
    def f(img, uu, dd):
        for nm, X, Y, R, z, cl in L:
            if cl > .02 and 60 < X < W - 60 and 1.5 < z < 30: put(img, textimg((nm,), 44, WHT), X, Y - R - 40, 1, cl * clamp((30 - z) / 6))
        return img
    s.post = f
def pick(s, u, d):
    P = lambda x: say('pick', x)
    def intro(s, u, d): s.sun = nrm([-.6, .35, .7]); jup(s, [6.5, 2.0, -22], .12, 2.0); earth(s, [-1.0, -.35, 0], lon=-85 + 4 * u); s.cam([0, .1, 5.0 - .2 * u], [0, .1, 0], 50)
    def rad(s, u, d): belts_(s, u); big(s, 'RADIATION', None, '#c9b8ff', .05, y=860, size=150)
    def grav(s, u, d):
        s.sun = nrm([-.85, .22, .0]); s.set(ground=1, terrAmp=2300, cloudCov=.1, hazeKm=26, starI=.4); s.cam([0, 760, 0], [0, 1180 + 20 * u, 2400], 64); sky(s, 40, 6, 36); g = np.random.default_rng(6); n = 420; Q = np.stack([g.uniform(-900, 900, n), 420 + g.uniform(0, 700, n) + 130 * u, g.uniform(500, 2200, n)], 1); s.rocks.append((Q, 3.2 * np.minimum(7, .4 + .5 * g.pareto(1.9, n)), 0., 1.)); s.exp = 1.25; big(s, 'GRAVITY', None, YEL, .05, y=860, size=150)
    def moons(s, u, d): moonsrun(s, u, d, .30 + .20 * u / d); s.post = None; big(s, 'FLYING MOONS', None, WHT, .05, y=860, size=150)
    def sea(s, u, d): tsunami(s, u, 1250, 330); big(s, 'THE SEA', None, CYA, .05, y=860, size=150)
    def fire(s, u, d): skyfire(s, u + .5); big(s, 'THE SKY ON FIRE', None, ORA, .05, y=860, size=150)
    def which(s, u, d): s.sun = nrm([-.7, .3, .6]); jup(s, [-9.5, -1.0, -20 + .6 * u], .15, 2.2 + .02 * u); s.cam([0, 0, 8], [0, 0, 0], 60); s.post = board({}, x=1360, y=270, size=78, steps=[.08 * i for i in range(5)], gap=128)
    cuts(s, u, d, [(0, intro), (P('Radiation'), rad), (P('Gravity'), grav), (P('Flying'), moons), (P('The sea'), sea), (P('Or the'), fire), (P('Which one'), which)])
def tsunami(s, u, z0, h, sp=230, cam=165):
    s.sun = nrm([.65, .32, -.35]); s.set(ground=1, seaAmp=3.0, cityH=420, cloudCov=.52, tsuZ=z0 - sp * u, tsuH=h, tsuW=h * 1.1, hazeKm=16); sh = shake(u, 2.2); s.cam(v3(0, cam, -60) + sh, v3(20, cam + 25 + u * 6, 700) + sh, 66, roll=2); sky(s, 12, 14, 27); s.exp = 1.05
def skyfire(s, u, t=1.):
    s.sun = nrm([.1, .8, .5]); s.set(ground=1, cityH=440, cloudCov=.5, frontZ=2900 - 330 * u, frontH=2100, frontT=1.5, hazeKm=12, red=.35, sunDisc=0); s.light([0, 900, 1500], [4.2 * t, 1.8 * t, .6 * t]); sh = shake(u, 1.5 + u); s.cam(v3(0, 310, 0) + sh, v3(20, 430, 700) + sh, 66); s.flash = .8 * math.exp(-u * 3)
def title(s, u, d):
    s.sun = nrm([-.75, .30, .55]); k = u / d; jup(s, [2.0, .8, -120 + 78 * k ** 1.5], .15, 1.8 + .03 * u); earth(s, [-1.5, -.65, 0], lon=-95 + 3 * u); s.body([-3.6 , .55, -3.0], .27, 1); s.cam([0, .1, 5.6], [0, .1, 0], 50, roll=-3 + 3 * k); big(s, 'WHAT KILLS YOU FIRST?', None, ORA, say('title', 'and don'), y=230, size=118)
def size(s, u, d):
    def a(s, u, d): s.sun = nrm([-.55, .3, .8]); jup(s, [-4.5, 0, 0], .06, 2.0 + .04 * u); earth(s, [10.2, 0, 2.0]); s.cam([1.5, .5, 33 - .6 * u], [1.5, 0, 0], 50); big(s, '11× WIDER', None, JC, .5, x=1450, y=260, size=110); X = s.proj(np.array([[10.2, 0, 2.]]), W, H); s.post = lambda im, uu, dd: (put(im, textimg(('Earth',), 48, WHT), X[0][0], X[1][0] + 86), im)[1]
    def b(s, u, d):
        s.sun = nrm([-.55, .3, .8]); jup(s, [-23.5, 0, 0], .06, 2.2 + .04 * u); s.cam([1.0, .5, 78 - 1.0 * u], [1.0, 0, 0], 50)
        for x, y, r, t, R in ((13.0, 2.0, 9.14, 6, rotX(.22) @ rotZ(-.10)), (-4.5, -11.6, 3.98, 9, rotZ(1.4)), (6.5, -11.8, 3.86, 2, rotY(1)), (21.0, -11.8, .95, 10, rotY(1)), (24.6, -11.8, .532, 7, rotY(1)), (27.4, -11.8, .383, 8, rotY(1)), (16.0, -11.8, 1, 0, facing(-80, 15, [0, 0, 1]))): s.body([x, y, 0], r, t, R)
        big(s, '2.5× HEAVIER', 'than all of these combined', YEL, .25, x=1290, y=130, size=92)
    cuts(s, u, d, [(0, a), (say('size', 'weighs more'), b)])
def path(s, u, d):
    """top-down map: Jupiter's ellipse drawn to scale (perihelion 1 AU, aphelion 5.2 AU, equal areas in equal times)"""
    t0 = say('path', 'and it starts'); t1 = say('path', 'it reaches'); s.sun = nrm([0, 0, 1]); s.cam([0, 0, 10], [0, 0, 0], 50); s.set(starI=.8, sunDisc=0); q = ss(t0, t1 + .3, u) if u < t0 else clamp((u - t0) / (t1 + .3 - t0)); au = 84.; cx, cy = 960, 470
    def f(img, uu, dd):
        S = 2; im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); C = lambda x, y, r, **k: dr.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], **k); C(cx, cy, au, outline=(127, 224, 255, 200), width=5); C(cx, cy, 5.203 * au, outline=(255, 201, 138, 130), width=5)
        a, e = 3.1015, .6776; m = math.pi * (1 + q); E = m
        for _ in range(30): E = E - (E - e * math.sin(E) - m) / (1 - e * math.cos(E))
        pt = lambda E: (cx - a * (math.cos(E) - e) * au, cy + a * math.sqrt(1 - e * e) * math.sin(E) * au); n = 160; pts = [pt(math.pi + (E - math.pi) * i / n) for i in range(n + 1)]
        if q > 0: dr.line([(x * S, y * S) for x, y in pts], fill=(255, 138, 60, 255), width=12)
        J = pts[-1]; ea = math.pi - 2 * math.pi * 2.73 * (1 - q) * -1; EE = (cx + math.cos(ea) * au, cy + math.sin(ea) * au)
        for r, al in ((60, 26), (42, 50), (28, 110)): C(cx, cy, r, fill=(255, 190, 90, al))
        C(cx, cy, 19, fill=(255, 240, 205, 255)); C(*EE, 10, fill=(127, 200, 255, 255)); C(*J, 25, fill=(255, 201, 138, 255)); o = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32); al = o[..., 3:4] / 255 * min(1, uu * 2.5); img = np.clip(img * (1 - al) + o[..., :3] * al, 0, 255).astype(np.uint8)
        put(img, textimg(('Jupiter',), 46, JC), J[0] + (0 if q < .9 else -120), J[1] - 60); put(img, textimg(('Earth',), 40, CYA), cx + math.cos(ea) * (au + 62), cy + math.sin(ea) * (au + 44) + (26 if q > .9 else 0)); put(img, lab('2 YEARS, 9 MONTHS' if q >= 1 else f"{int(q * 32.8) // 12} YEAR{'S' * (int(q * 32.8) // 12 != 1)}, {int(q * 32.8) % 12} MONTH{'S' * (int(q * 32.8) % 12 != 1)}", 50, YEL), 1610, 130, 1, float(uu > t0)); return img
    s.post = f
def sixteen(s, u, d):
    def a(s, u, d): s.sun = nrm([-.92, .13, -.10]); s.set(ground=1, cityH=430, cityLit=.10, cloudCov=.12, hazeKm=70, skyGain=.6, starI=.4); s.exp = 1.4; s.cam([40, 300, 0], [70, 347, 900], 11 - .3 * u); az = math.degrees(math.atan2(30, 900)); sky(s, .54 + .01 * u, az - 1.3, 5.3, rot=2.0); sky(s, .52, az + 1.5, 4.9, type=1); q = clamp((u - 2.4) * 3); X = [s.proj((v3(math.sin(math.radians(b)) * math.cos(math.radians(c)), math.sin(math.radians(c)), math.cos(math.radians(b)) * math.cos(math.radians(c))) * 1000 + s.C[0] * 0)[None], W, H) for b, c in ((az - 1.3, 5.3), (az + 1.5, 4.9))]; s.post = lambda im, uu, dd: (put(im, textimg(('Jupiter',), 48, JC), X[0][0][0], X[0][1][0] - 90, 1, q), put(im, textimg(('the Moon',), 48, WHT), X[1][0][0], X[1][1][0] - 90, 1, q), im)[2]
    def b(s, u, d): s.sun = nrm([-.75, .2, .42]); jup(s, [0, 0, 0], .12, 2.2 + .05 * u); s.cam([-1.5, 0, 42 - 1.5 * u], [-1.5, 0, 0], 44)
    cuts(s, u, d, [(0, a), (say('sixteen', 'You can see'), b)])
def eleven(s, u, d):
    def a(s, u, d): s.sun = nrm([-.7, .3, .5]); earth(s, [.7, -.15, 0], lon=-50 + 3 * u); s.body([-1.65, .9, -1.2], .27, 1, facing(0, 0, [0, 0, 1])); jup(s, [80, 38, -185], .15, 2.0, r=6.8); s.cam([0, 0, 5.2 - .08 * u], [0, .1, 0], 52, roll=3)
    def b(s, u, d): flood(s, u, 10 + 2.2 * u, cam=74, look=70, deg=1.0, az=9, el=15, fov=74, sun=(-.7, .25, .3), amp=.9, city=300)
    cuts(s, u, d, [(0, a), (say('eleven', 'High tides'), b)])
def tenth(s, u, d):
    def a(s, u, d): s.sun = nrm([-.75, .26, .3]); s.set(ground=1, seaAmp=5.5, cloudCov=.55, hazeKm=18); q = shake(u * .4, 3); s.cam(v3(0, 24, 0) + q, v3(0, 34, 150) + q, 58, roll=2 * math.sin(u)); sky(s, 2.4, 10, 15); big(s, '10×', "the Moon's pull", CYA, 2.0, x=1500, y=250, size=170)
    def b(s, u, d):
        t1 = say('tenth', 'the pull on') - say('tenth', 'And it'); t0 = say('tenth', 'because') - say('tenth', 'And it'); s.sun = nrm([-.7, .3, .55]); k = ss(t0, t1, u); earth(s, [-1.7, -.15, 0], lon=-30 + 3 * u); z = lerp(1, .5, k); jup(s, [58 * z, 24 * z, -150 * z], .15, 2.0 + .02 * u); s.cam([0, 0, 6.2], [0, 0, 0], 56); s.text([('½ THE DISTANCE', 1, WHT)], 760, 84, WHT, t0 + .3, x=1380); s.text([('8× THE PULL', 1, CYA)], 870, 110, CYA, t1, x=1380)
    cuts(s, u, d, [(0, a), (say('tenth', 'And it'), b)])
def moonlost(s, u, d):
    P = lambda x: say('moonlost', x)
    def a(s, u, d): s.sun = nrm([-.7, .3, .6]); jup(s, [16, 5, -42 + u], .15, 2.0 + .02 * u); earth(s, [-1.9, -.7, 0], lon=-60 + 3 * u); s.body([-.2 + .18 * u, .55 + .05 * u, .4 - .1 * u], .36, 1, facing(10 * u, 0, [0, 0, 1])); s.cam([0, 0, 5.6], [0, 0, 0], 54, roll=2)
    def sim(s, u, d):
        s.cam([0, 0, 10], [0, 0, 0], 50); s.set(starI=.7, sunDisc=0); n = int(clamp(u / (d * .8)) * 72); ok = [(i * 19) % 72 < 19 for i in range(72)]
        def f(img, uu, dd):
            for i in range(n): x, y = 480 + (i % 12) * 87, 270 + (i // 12) * 87; cv2.circle(img, (x, y), 27, (255, 138, 60) if ok[i] else (127, 224, 255), -1, cv2.LINE_AA)
            put(img, textimg(((f'{sum(not o for o in ok[:n])} thrown away'),), 60, CYA), 660, 850); put(img, textimg(((f'{sum(ok[:n])} hit Jupiter'),), 60, ORA), 1290, 850); return img
        s.post = f
    def fling(s, u, d): k = u / d; s.sun = nrm([-.7, .3, .6]); jup(s, [-9, 4.5, -34], .15, 2.4); earth(s, [-4.4, -1.9, -5], lon=-20); s.body([-1.5 + 1.0 * u, -.2 + .15 * u, 1.0 + 1.0 * u], .55, 1, facing(25 * u, 0, [0, 0, 1])); s.cam([0, 0, 6.5], [0, 0, 0], 54, roll=-4); big(s, '3 OUT OF 4', 'gone forever', CYA, .1, x=1480, y=250, size=110)
    def eaten(s, u, d):
        s.sun = nrm([-.5, .4, .75]); c = v3(-3, -9.5, -4); n = nrm([.26, .92, .28]); jup(s, c, .2, 2.5); hp = c + n * RJ; t = max(0, u - .35) * .5; s.body(hp + n * (.95 - 1.2 * min(u, .8)), .273, 1, facing(0, 0, [0, 0, 1]), burn=.3 * min(1, u))
        if u > .32: boomline(s, hp, n, t + .1, .9, dens=6); s.light(hp + n + v3(0, 0, 1), [6, 2.8, 1.1])
        else: s.heat(hp, .1, .1, ring=.1, ringw=.05, temp=.2)
        ejecta(s, t + .05, 1500, 5, hp, n, .3, v=(.4, 2.4), ang=(.1, 1.0), size=.012 * (u > .35), heat=1.8, grav=.3); s.cam([0, 1.6, 8.5], [0, 1.4, 0], 50, roll=3)
    cuts(s, u, d, [(0, a), (P('We sim'), sim), (P('Three'), fling), (P('The rest'), eaten)])
def wave(s, u, d):
    P = lambda x: say('wave', x)
    def a(s, u, d): s.sun = nrm([-.6, .35, .7]); earth(s, [-.6, -.1, 0], lon=-155 + 4 * u, lat=5); jup(s, [26, 10, -58], .15, 2.0); s.cam([0, 0, 4.2 - .1 * u], [0, .05, 0], 50, roll=-4); big(s, '100×', "the Moon's pull", CYA, P('The pull') + .6, x=1480, y=720, size=170)
    def b(s, u, d): tsunami(s, u, 1900, 110, sp=170, cam=210)
    def c(s, u, d): flood(s, u, 10 + 11 * u, cam=150, look=190, deg=3.4, az=12, el=20)
    cuts(s, u, d, [(0, a), (P('This isn'), b), (P('The sea just'), c)])
def coast(s, u, d):
    def a(s, u, d): s.sun = nrm([-.45, .35, .8]); s.body([0, 0, 0], 1, 0, facing(-78 + 2 * u, 28, [0, .1, 1]), night=0); s.cam([.25, .15, 2.35 - .05 * u], [.25, .1, 0], 48, roll=-3); big(s, '1 IN 10 PEOPLE', 'live below 10 meters', YEL, .5, y=240, size=110)
    def b(s, u, d): flood(s, u, 62 + 5 * u, cam=330, look=300, deg=3.6, az=-12, el=17, fov=66, amp=4, sh=1)
    cuts(s, u, d, [(0, a), (say('coast', 'This tide'), b)])
def verdict(s, u, d): flood(s, u, 95, cam=230, look=262 + 3 * u, deg=4.0, az=-14, el=14, fov=58, sun=(-.55, .10, .75), amp=2.4); at = say('verdict', 'you were'); s.post = board({3: 'yes'}, x=1500, y=170, size=52, at=at, gap=84); verdict_(s, True, at, y=860, size=130)
def inland(s, u, d): s.sun = nrm([-.85, .28, .10]); s.set(ground=1, terrAmp=2500, cloudCov=.2, hazeKm=28); s.exp = 1.2; s.cam([60 * u, 840, 40 * u], [60 * u, 1080, 2400], 62); sky(s, 6.6, 11, 24)
def bulge(s, u, d):
    P = lambda x: say('bulge', x)
    def a(s, u, d): s.sun = nrm([-.8, .30, .15]); s.set(ground=1, terrAmp=1900, cloudCov=.15, hazeKm=30); s.exp = 1.2; s.cam([0, 640, 0], [0, 800, 2400], 56); sky(s, .6, 8, 17, type=1); big(s, '30 CM', 'up and down, twice a day', WHT, 2.4, y=270, size=150); s.post = crowd([(520, 960, 250, 0)], [(0, 975), (520, 955), (1100, 985), (1920, 1010)])
    def b(s, u, d): k = u / d; s.sun = nrm([-.6, .35, .7]); jup(s, [9, 3.6, -20 + u], .15, 2.0); s.body([-1.0, -.2, 0], 1 , 0, facing(-100 + 3 * u, 20, [0, .1, 1]), crack=.25 + .5 * k, melt=.02 + .05 * k, seed=6); s.cam(v3(0, 0, 4.6 - .1 * u) + shake(u, .012), [0, .05, 0], 50, roll=4); big(s, '× 1,000', None, ORA, P('multiply') - P('Now') + .3, x=1440, y=760, size=170)
    cuts(s, u, d, [(0, a), (P('Now'), b)])
def quakes(s, u, d):
    P = lambda x: say('quakes', x)
    def a(s, u, d): s.sun = nrm([-.8, .24, .2]); s.set(ground=1, terrAmp=2700, cloudCov=.5, hazeKm=16, red=.05); q = shake(u, 9); s.cam(v3(0, 900, 0) + q, v3(0, 1130 + 30 * math.sin(u * 1.5), 2400) + q, 64, roll=2 * math.sin(u * 1.3)); sky(s, 8, -10, 27); ejecta(s, .4 + u * .5, 900, 4, v3(-300, 420, 2100), [0, 1, 0], 500, v=(100, 480), ang=(.4, 1.3), size=9, heat=0., grav=230); big(s, 'HUNDREDS OF METERS', None, ORA, P('hundreds') + .1, y=250, size=110)
    def b(s, u, d):
        k = u / d; s.sun = nrm([-.8, .3, .25]); s.body([0, 0, 0], 1, 0, facing(140 - 5 * u, 5, [0, .1, 1]), crack=.8, melt=.05, burn=.12, seed=3); s.cam([-.25, .1, 2.7 - .08 * u], [-.12, .05, 0], 50, roll=-6); M = facing(140 - 5 * u, 5, [0, .1, 1])
        for i, (lo, la) in enumerate(((139, 36), (124, 11), (106, -7), (160, 55), (150, -6), (86, 28), (96, 3), (175, -40))):
            q = clamp((u - .30 * i) * 1.6); lo, la = math.radians(lo), math.radians(la); s.heat(M.T @ v3(math.cos(la)*math.sin(lo), math.sin(la), math.cos(la)*math.cos(lo)), .035 * q + .001, .05, ring=.04 + .055 * max(0, u - .3 * i), ringw=.010, temp=1.35 * q)
    def c(s, u, d):
        s.sun = nrm([-.7, .16, .5]); s.set(ground=1, terrAmp=2200, cloudCov=.6, hazeKm=12, red=.22); q = shake(u, 5); s.cam(v3(0, 700, 0) + q, v3(0, 960, 2400) + q, 62); C0 = s.C; pk = v3(120, 830, 2600)
        def sk(z): z.C = C0; z.set(starI=0, sunDisc=0); z.sun = nrm([-.7, .3, .4]); z.vol(pk, [0, 1, 0], 0, r0=60, len=1500 + 260 * u, ang=.20, thick=170, dens=.0065, temp=1.12, t=u + 1); z.vol(pk + v3(0, 1300, 0), [0, 1, 0], 1, len=620 + 90 * u, dens=.0032, temp=.62, t=u)
        s.over = behind(sk, .8); s.light(pk + v3(0, 500, -500), [.7, .22, .05]); s.exp = .9; ejecta(s, .3 + u * .6, 1700, 7, pk, [0, 1, 0], 30, v=(380, 1050), ang=(.95, 1.5), size=7, heat=1.9, cool=.35, grav=260)
    def e(s, u, d): s.sun = nrm([-.6, .26, .3]); s.set(ground=1, cityH=430, cloudCov=.6, frontZ=2300 - 330 * u, frontH=900, frontT=.55, hazeKm=9, red=.18); q = shake(u, 8); s.cam(v3(0, 300, 0) + q, v3(-20, 330, 700) + q, 64, roll=1.5 * math.sin(u * 2)); sky(s, 9, 12, 26)
    cuts(s, u, d, [(0, a), (P('Fault'), b), (P('Volc'), c), (P('Cities'), e)])
def belts(s, u, d):
    P = lambda x: say('belts', x)
    def z(s, u, d): s.sun = nrm([-.7, .3, .6]); jup(s, [-9.5, -1.0, -16], .15, 2.2 + .02 * u); s.cam([0, 0, 8], [0, 0, 0], 60); s.post = board({3: 'yes'}, x=1360, y=270, size=78, gap=128)
    def a(s, u, d): belts_(s, u); big(s, 'RADIATION', None, '#c9b8ff', .1, y=860, size=130, out=d - .3)
    def c(s, u, d): s.sun = nrm([-.85, .25, .1]); s.set(ground=1, cityH=410, cloudCov=.35, hazeKm=20); s.exp = 1.25; s.cam([0, 250, 0], [0, 395 + 6 * u, 800], 62); sky(s, 19, -13, 28, rot=2.3); at = P('Not guilty') - P('But the'); big(s, 'AIR = 10 M OF WATER', None, CYA, 1.6, y=880, size=84, out=at - .05); verdict_(s, False, at); s.post = board({3: 'yes', 0: 'no'}, x=1560, y=130, size=46, at=at, gap=74)
    cuts(s, u, d, [(0, z), (P('Radiation'), a), (P('But the'), c)])
def moons(s, u, d): at = say('moons', 'Not guilty'); moonsrun(s, u, d, u / d); inner = s.post; b = board({3: 'yes', 0: 'no', 2: 'no'}, x=1560, y=130, size=46, at=at, gap=74); s.post = lambda im, uu, dd: b(inner(im, uu, dd), uu, dd); s.text([('2% CHANCE', 1, YEL)], 880, 110, YEL, say('moons', 'of hitting') + .4, at - .05); verdict_(s, False, at)
def float_(s, u, d):
    P = lambda x: say('float', x)
    def a(s, u, d): dusk(s, u, 38 + u, el=30, az=-6)
    def b(s, u, d): k = u / d; s.sun = nrm([-.6, .35, .7]); jup(s, [15.5, 4.0, -24 + 4 * k], .15, 2.0 + .02 * u); earth(s, [-1.5, -.45, 0], lon=-80 + 3 * u); s.cam([0, 0, 5.4], [0, 0, 0], 54, roll=-3); big(s, 'FALLING TOGETHER', None, CYA, .6, y=860, size=100)
    def c(s, u, d): at = P('Not guilty') - P('Even at'); overhead(s, u, 100, 50); big(s, '60%', 'of your weight is left', YEL, P('60' if 0 else 'sixty') - P('Even at') + .3, x=700, y=430, size=230, out=at - .05); s.post = board({3: 'yes', 0: 'no', 2: 'no', 1: 'no'}, x=1560, y=130, size=46, at=at, gap=74); verdict_(s, False, at)
    cuts(s, u, d, [(0, a), (P('The whole'), b), (P('Even at'), c)])
def overhead(s, u, deg, el, sh=0., red=0., heat=0.):
    """Jupiter's cloud deck filling the sky over a city: dense texture, lit from the side"""
    s.sun = nrm([-.70, .16, -.72]); s.set(ground=1, cityH=440, cityLit=.10, cloudCov=0, hazeKm=40, starI=0, skyGain=.12, red=red, sunI=3.4); q = shake(u, sh); s.cam(v3(0, 240, 0) + q, v3(0, 460, 800) + q, 72, roll=1.2 * math.sin(u * .7)); s.exp = 1.25; C0 = s.C; e = math.radians(el)
    def jv(z): z.C = (v3(0, 0, 0),) + C0[1:]; z.set(starI=0, sunDisc=0, sunI=2.2); dr = v3(.10, math.sin(e), math.cos(e)); z.sun = nrm([-.85, .10, -.45]); z.body(nrm(dr) * RJ / math.sin(math.radians(deg / 2)), RJ, 5, facing(120 + 1.2 * u, -6, -nrm(dr)) @ rotZ(.0))
    s.over = behind(jv, 1.75, (1.08, 1, .9))
def poles(s, u, d):
    P = lambda x: say('poles', x)
    def a(s, u, d): s.sun = nrm([-.9, .13, .2]); s.set(ground=1, terrAmp=1500, ice=1., cloudCov=.08, hazeKm=50); s.exp = .95; s.cam([0, 620, 0], [0, 850 + 5 * u, 2400], 60); sky(s, 26, 11, 9, rot=2.1 + .02 * u)
    def b(s, u, d):
        s.sun = nrm([-.35, .4, .85]); jup(s, [16.8, 0, -8], .05, 2.0); earth(s, [-1.4, 0, 0], lon=-40 + 2 * u, lat=8); s.cam([0, .0, 7.0], [0, 0, 0], 54); X, Y, _, pr = s.proj(np.array([[-1.4, 0, 0.]]), W, H); R = pr[0]; k = ss(.2, 1.6, u)
        def f(img, uu, dd):
            m = np.zeros((H, W), np.float32); cv2.ellipse(m, (int(X[0]), int(Y[0])), (int(R * (1.04 + .40 * k)), int(R * (1.04 - .02 * k))), 0, 0, 360, 1., -1, cv2.LINE_AA); q = np.zeros_like(m); cv2.circle(q, (int(X[0]), int(Y[0])), int(R * 1.02), 1., -1, cv2.LINE_AA); a = np.clip(m - q, 0, 1)[..., None] * .62; return (img * (1 - a) + np.float32([60, 165, 235]) * a).astype(np.uint8)
        s.post = f
    def c(s, u, d): s.sun = nrm([-.8, .14, .35]); s.set(ground=1, seaAmp=1.0, terrAmp=0, cloudCov=.12, hazeKm=40); s.exp = 1.1; s.cam([0, 26 + 2.5 * u, 0], [0, 31 + 2.5 * u, 150], 60); sky(s, 30, -9, 8, rot=2.4); g = np.random.default_rng(8); n = 90; s.rocks.append((np.stack([g.uniform(-500, 500, n), g.uniform(-3, 1, n), g.uniform(110, 900, n)], 1), g.uniform(4, 17, n), 0., 3.6)); big(s, 'THE SEA GOES DOWN', None, CYA, .5, y=880, size=90)
    cuts(s, u, d, [(0, a), (P('Jupiter pulls'), b), (P('At the poles'), c)])
def stretched(s, u, c, ax_deg, k, lon=-70, **kw):
    """over hook: Earth drawn on its own layer and pulled out along the line to Jupiter"""
    C0 = s.C; sn = s.sun; x, y, _, pr = s.proj(np.asarray(c, float)[None], W, H); t = math.radians(ax_deg)
    def f(img, dep, fr, uu, pool):
        z = Shot(); z.C = C0; z.sun = sn; z.set(starI=0, sunDisc=0); z.body(c, 1, 0, facing(lon + 2 * uu, 15, [0, .05, 1]), **kw); h, w = img.shape[:2]; g = w / W; a, dp = trace(z, z, fr, 3, uu, w, h, pool); gl = np.linalg.norm(np.mgrid[0:h, 0:w].astype(np.float32) - np.float32([y[0] * g, x[0] * g])[:, None, None], axis=0) / (pr[0] * g); m = np.clip((1.045 - gl) / .012, 0, 1).astype(np.float32); s1, s2 = 1 + k, 1 - k * .45; R = np.float32([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]); A = R @ np.diag([s1, s2]).astype(np.float32) @ R.T; o = np.float32([x[0] * g, y[0] * g]); M = np.float32(np.column_stack([A, o - A @ o])); a = cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR); m = cv2.warpAffine(m, M, (w, h))[..., None]; return img * (1 - m) + a * m
    return f
def roche(s, u, d):
    P = lambda x: say('roche', x)
    def setup(s, u, zz=0.): s.sun = nrm([-.62, .35, .70]); jup(s, [12.2 - .10 * u, 3.4, -5.5], .15, 2.0 + .02 * u); s.cam([.1, 0, 6.0 - .05 * u], [.1, 0, 0], 56, roll=-3)
    def a(s, u, d): setup(s, u); s.over = stretched(s, u, [-1.8, -.4, 0], -18, .03 + .012 * u, crack=.3, melt=.05, seed=6)
    def b(s, u, d):
        s.sun = nrm([-.65, .35, .7]); n = nrm([.28, .92, .30]); jup(s, [0, 0, 0], .30, 1.6 + .03 * u); g = np.random.default_rng(4); m = 7000; r = 14.6 + 4.5 * g.random(m); an = g.uniform(0, 6.283, m) + 14 / r ** 1.5 * u * 2; e1 = nrm(np.cross(n, [0, 0, 1])); e2 = np.cross(n, e1); Q = (np.cos(an) * r)[:, None] * e1 + (np.sin(an) * r)[:, None] * e2 + n * g.normal(0, .10, m)[:, None]; s.rocks.append((Q, .055 * np.minimum(8, .4 + .5 * g.pareto(1.9, m)), g.uniform(0, 1.0, m), 1.2)); s.vol([0, 0, 0], n, 2, r0=14.2, len=19.5, thick=.012, dens=.35, temp=.8, t=u); s.cam([0, 5, 44 - u], [0, 0, 0], 48, roll=-6); big(s, 'IF WE STAYED', None, WHT, .1, y=200, size=90)
    def c(s, u, d): setup(s, u + 6); k = u / d; q = shake(u, .02 + .03 * k); s.cam(v3(-.2, .1, 6.0 - .16 * u) + q, v3(-.2, 0, 0) + q, 56, roll=-6); s.over = stretched(s, u, [-1.55, -.05, 0], -18, .08 + .11 * k, burn=.15 + .25 * k, crack=.7, melt=.08 + .06 * k, seed=6); big(s, '50 KM PER SECOND', None, YEL, .7, y=880, size=100, out=P('Only to') - P('But we') + 0)
    cuts(s, u, d, [(0, a), (P('If we'), b), (P('But we'), c)])
    if u < P('If we'): n = max(0, 9.6 * 60 - u * 3); s.text([(f'{int(n) // 60}:{int(n) % 60:02d}', 1, YEL), ('to impact', .34, WHT)], 180, 150, YEL, 0, x=300)
def sky_(s, u, d): overhead(s, u, 104 + 26 * u / d, 46, sh=1.5 + 1.2 * u); n = 60 - u * 5; s.text([(f'0:{int(n):02d}', 1, YEL)], 170, 150, YEL, 0, x=300); s.post = crowd([(960, 1010, 260, 2)], [(0, 1000), (1920, 1000)])
def contact(s, u, d):
    P = lambda x: say('contact', x)
    def a(s, u, d): s.sun = nrm([-.45, .5, .75]); c = v3(1.5, -12.2, -1.5); n = nrm([-.06, 1, .10]); t = .05 + .13 * u; crash(s, u, t, n, c, .02 + .055 * u, R=.95, e_burn=.15 + .06 * u); jup(s, c, .3, 2.4 + .01 * u); q = shake(u, .05 * math.exp(-u * .5)); s.cam(v3(.2, .5, 6.6 - .12 * u) + q, v3(0, -.35, 0) + q, 56, roll=-3); s.flash = 1.4 * math.exp(-u * 4); s.exp = .85; big(s, '58 KM PER SECOND', None, YEL, P('at fifty') + .3, y=170, size=100)
    def b(s, u, d): overhead(s, u, 134, 46, sh=3); k = ss(0, d, u); s.set(red=.5 * k, sunI=3.4 + 16 * k); s.light([0, 1500, 1200], [16 * k, 11 * k, 6 * k]); s.exp = 1.4 + .9 * k; s.over = chain(s.over, tint((1 + 2.0 * k, 1 + 1.2 * k, 1 + .4 * k)))
    def c(s, u, d): skyfire(s, u, 1.3); at = P('The sky') - P("That's"); s.post = board({3: 'yes', 0: 'no', 2: 'no', 1: 'no', 4: 'yes'}, x=1500, y=170, size=52, at=at, gap=84)
    cuts(s, u, d, [(0, a), (P('The air'), b), (P("That's"), c)])
def far(s, u, d):
    P = lambda x: say('far', x)
    def a(s, u, d):
        s.sun = nrm([.1, .30, -1]); s.set(ground=1, seaAmp=1.0, cloudCov=.18, hazeKm=60, sunI=.03, sunDisc=0, starI=3.0, skyGain=.5); s.cam([0, 11, 0], [0, 24 + .4 * u, 90], 62); k = ss(1.5, d, u); s.light([0, 300, 5000], [.022 * k, .009 * k, .003 * k]); s.exp = 2.0; C0 = s.C
        def nite(z): z.C = (v3(0, 0, 0),) + C0[1:]; z.set(starI=2.2, sunDisc=0); z.sun = nrm([0, 0, -1])
        s.over = chain(behind(nite, 1.0), lambda im, dep, fr, uu, pool: im + (dep > 5e8)[..., None] * np.exp(-np.maximum(0, (.545 * im.shape[0] + 40 - np.arange(im.shape[0]))) / (im.shape[0] * (.06 + .10 * k)))[:, None, None].astype(np.float32) * np.float32([.10, .042, .016]) * (.25 + k)); s.post = crowd([(880, 950, 230, 0), (985, 953, 215, 0)], [(0, 985), (700, 948), (1200, 955), (1920, 990)])
    def b(s, u, d): k = u / d; s.sun = nrm([-.4, .55, .7]); c = v3(0, -11.6, -1); n = nrm([.05, 1, .08]); crash(s, u, .75 + .13 * u, n, c, .5 + 1.15 * k, R=1.25, e_burn=.55 + .3 * k); jup(s, c, .3, 2.5 + .01 * u); q = shake(u, .03); s.cam(v3(.3, 1.2, 8.2 - .1 * u) + q, v3(0, .1, 0) + q, 56, roll=4 - u * .5); s.exp = .85
    cuts(s, u, d, [(0, a), (P("That's"), b)])
    t0 = P('For three'); n = max(0, 220 - max(0, u - t0) * 220 / (d - t0)); s.text([(f'{int(n) // 60}:{int(n) % 60:02d}', 1, YEL)], 170, 160, YEL, t0, x=300)
def sink(s, u, d):
    P = lambda x: say('sink', x)
    def a(s, u, d): s.sun = nrm([-.65, .62, .30]); h = 1.15 - .85 * u / d; jup(s, [0, 0, 0], .2, .3 + .05 * u); o = nrm([0, .55, 1]) * (RJ + h); f = nrm(v3(.10, .88, -.48) - v3(0, .48, .88) * (.40 + .03 * u)); q = shake(u, .012); s.cam(o + q, o + f + q * .5, 84, roll=8 - 2 * u, up=nrm([0, .55, 1])); s.set(sunI=3.4); g = np.random.default_rng(5); n = 1300; Q = o + f * 1.4 + g.uniform(-1.8, 1.8, (n, 3)) + np.outer(((g.random(n) + u * .6) % 1) * 2.4 - 1.2, f); s.rocks.append((Q, .004 * np.minimum(2, .3 + .5 * g.pareto(1.8, n)) * (np.linalg.norm(Q - o, axis=1) > .5), g.uniform(.6, 1.6, n), 1.)); s.exp = 1.15
    def b(s, u, d):
        k = u / d; b_ = nrm([-.55, .70, .25]); c = v3(.9, -.55, 0); s.sun = nrm([-.5, .8, .4]); s.set(starI=0, sunDisc=0); s.body(c, 1, 0, facing(-60, 15, [0, .1, 1]), burn=.6 + .3 * k, cloud=0, night=0, melt=.35 + .4 * k, seed=6); s.heat(c - b_, 1.1, .6, temp=1.8); s.vol(c + b_ * .1, b_, 0, r0=.95, len=5.0, ang=1.38, thick=.20, dens=2.2, temp=1.35, t=u * 3); s.vol(c + b_ * .1, b_, 0, r0=.8, len=4.0, ang=1.30, thick=.22, dens=1.5, temp=1.1, t=u * 2.4, seed=5); g = np.random.default_rng(3); n = 2600; e = g.normal(0, 1, (n, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; t = (g.random(n) + u * .55) % 1; s.rocks.append((c + e * 1.02 + np.outer(t * 5, b_), .015 * np.minimum(7, .4 + .5 * g.pareto(1.9, n)), 1.9 * (1 - t * .7), 1.)); q = shake(u, .03); s.cam(v3(0, .1, 7.4 - .15 * u) + q, v3(-.1, .15, 0) + q, 56, roll=-5); s.exp = .75
        fog(s, (.20, .105, .045)); s.text([('40×', 1, YEL), ('what it takes to destroy Earth', .26, WHT)], 270, 170, YEL, P('forty') - P('Our planet') + .1, x=1500)
    def c(s, u, d):
        k = u / d; c = v3(0, -.1, 0); s.set(sdf=1, smk=.2, disp=.14 + .25 * k, sunDisc=0, starI=0); s.sun = nrm([-.3, .8, .3]); s.body(c, .95 - .75 * k ** .8, 0, facing(10, 10, [0, 0, 1]), burn=1, cloud=0, night=0, melt=1.0 + .5 * k, seed=2); s.heat(c, 1.6, .3, temp=1.5); a = nrm([-.6, .72, .25]); s.vol(c, [0, 1, 0], 1, len=1.2 + 1.6 * k, dens=1.7 / (1 + 2 * k), temp=1.6 - .5 * k, t=u); s.vol(c, a, 0, r0=.9 + .5 * k, len=5, ang=1.3, thick=.35, dens=1.6 - .8 * k, temp=1.3 - .4 * k, t=u * 2); ejecta(s, .3 + u * .22, 3200, 6, c, a, .8, v=(.3, 2.4), ang=(-1.5, 1.5), size=.018, heat=1.9, cool=.35); s.cam([0, .3, 6.4 - .1 * u], [0, .15, 0], 52, roll=-5 + u); s.exp = .85 * (1 - .75 * ss(d - 1.8, d, u)); fog(s, (.17, .085, .035))
    cuts(s, u, d, [(0, a), (P('Our planet'), b), (P('The oceans'), c)])
def fog(s, col):
    """over hook: inside Jupiter there are no stars, only glowing murk with slow bands"""
    def f(img, dep, fr, u, pool):
        h, w = img.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); y, x = y / h, x / w; n = np.zeros((h, w), np.float32)
        for i, (fx, fy, v) in enumerate(((2.1, 5.3, .25), (4.7, 11., -.4), (9., 23., .7))): n += np.sin(x * fx * 2 + y * fy + v * u + 1.3 * np.sin(y * fy * .7 + x * fx * 1.7 + i * 2 + u * .2)) / (i + 1)
        m = cv2.GaussianBlur((dep > 5e8).astype(np.float32), (0, 0), 1.2); return img + (np.float32(col) * (1 + .28 * n + .5 * (1 - y))[..., None]) * (.25 + .75 * m)[..., None]
    s.over = f
def scar(s, u, d):
    P = lambda x: say('scar', x); s.sun = nrm([-.62, .32, .72]); k = ss(P('Then the') - .5, P('Then the') + 3.0, u); g = 1 - k; hp = nrm([.36, -.10, .92]) * RJ; jup(s, [0, 0, 0], .15, 1.7 + .035 * u, burn=.0); q = 1 - .35 * clamp(u / P('Then the'))
    s.heat(hp, 2.0 * g + .001, 1.6 * g + .05, ring=(3.4 + .28 * u) * (g > .02) + .01, ringw=.55 * g + .02, temp=1.65 * q * g); s.light(hp * 1.15, [9 * g * q, 4 * g * q, 1.4 * g * q]); s.vol(hp, nrm(hp), 1, len=1.9 + .08 * u, dens=1.4 * g + .001, temp=1.5 * q, t=u * .5, seed=3); s.cam([-1.2, .6, 31 - .35 * u], [-.6, 0, 0], 50, roll=-5); big(s, '200 EARTHS', 'to break Jupiter apart', YEL, P('It would') + .8, x=1560, y=230, size=84, out=P('For a'))
def count(s, u, d):
    s.sun = nrm([-.75, .28, .5]); jup(s, [-6.0, 0, 0], .15, 2.3 + .03 * u); s.cam([0, .3, 32 - .3 * u], [0, 0, 0], 50); a = say('count', 'hundred and eighteen'); b = say('count', 'Now') + 1.3; s.text([('318', 1, WHT), ('Earths', .3, WHT)], 520, 250, WHT, a, b, x=1430); s.text([('319', 1, ORA), ('Earths', .3, WHT)], 520, 250, ORA, b, x=1430)
def last(s, u, d): s.sun = nrm([-.85, .28, .22]); jup(s, [-9.5, -1.0, -18 - .9 * u], .15, 2.6 + .02 * u); s.cam([0, 0, 8], [0, 0, 0], 60); s.post = board({3: 'yes', 0: 'no', 2: 'no', 1: 'no', 4: 'yes'}, x=1360, y=270, size=78, gap=128); s.fade = ss(d - 1.2, d, u)
FN = {n: globals()[n + '_' if n in ('float', 'sky') and False else {'float': 'float_', 'sky': 'sky_'}.get(n, n)] for n in SC}
def wrap(n, a, dd):
    def fn(s, u, d):
        FN[n](s, u, d); inner = s.post; loc = []
        def post(img, uu, _):
            if inner: img = inner(img, s.lu if hasattr(s, 'lu') else uu, d)
            img = np.ascontiguousarray(img); img = img if img.flags.writeable else img.copy()
            if n in CLOCK: hud(img, n, uu, d)
            subtitle(img, a + uu); return img
        s.post = post
    return fn
# captions and hooks inside a cut use the cut's own clock
_cuts = cuts
def cuts(s, u, d, L):
    f = math.floor(u * 30 + .02) / 30 + .001; i = max(j for j, (t, _) in enumerate(L) if j == 0 or f >= t); a = L[i][0]; s.lu = u - a; n0 = len(s.txt); _cuts(s, u, d, L); s.txt[n0:] = [x[:4] + (x[4] + a if (a or x[4]) else x[4], x[5] + a if x[5] < 90 else 99) + x[6:] for x in s.txt[n0:]]
E_ = lambda sc, x, f, g=1., *l: (say(sc, x), f, g, *l)
X = dict(hook=[(0, 'boom', 1.4), (0, 'debris', .6, 4), E_('hook', 'And long', 'whoosh', .6)], pick=[E_('pick', 'Radiation', 'hit', .5), E_('pick', 'Gravity', 'hit', .5), E_('pick', 'Flying', 'hit', .5), E_('pick', 'The sea', 'hit', .5), E_('pick', 'Or the', 'boom', .7), E_('pick', 'Which', 'whoosh', .5)], title=[(0, 'whoosh', .4), (SC['title'][1], 'riser', .8, 3)], size=[(0, 'boom', .9), E_('size', 'weighs more', 'whoosh', .5)], path=[(0, 'whoosh', .4), E_('path', 'and it starts', 'suck', .4, 1), E_('path', 'it reaches', 'hit', .6)],
  sixteen=[(0, 'wind', .4, 5), E_('sixteen', 'You can', 'whoosh', .4)], eleven=[(0, 'hit', .5), E_('eleven', 'High', 'roar', .35, 4)], tenth=[(0, 'hit', .6), (0, 'roar', .4, 6), E_('tenth', 'the pull on', 'hit', .6)], moonlost=[(0, 'boom', .7), E_('moonlost', 'Three', 'whoosh', .8), (say('moonlost', 'The rest') + .35, 'boom', 1.2)], wave=[(0, 'hit', .6), E_('wave', 'This isn', 'roar', .7, 5), E_('wave', 'The sea just', 'roar', .7, 5)], coast=[(0, 'whoosh', .4), E_('coast', 'This tide', 'roar', .6, 5)], verdict=[(0, 'wind', .4, 6), E_('verdict', 'you were', 'boom', .9)],
  inland=[(0, 'wind', .6, 5)], bulge=[(0, 'whoosh', .3), E_('bulge', 'Now', 'rumble', .6, 6), E_('bulge', 'multiply', 'hit', .8)], quakes=[(0, 'rumble', .9, 6), E_('quakes', 'Fault', 'boom', .8), E_('quakes', 'Volc', 'boom', 1.1), E_('quakes', 'Cities', 'debris', .9, 5)], belts=[(0, 'whoosh', .5), E_('belts', 'Radiation', 'wind', .5, 6), E_('belts', 'Not guilty', 'hit', .8)], moons=[(0, 'whoosh', .6), (2.8, 'whoosh', .5), (5.4, 'whoosh', .5), (7.6, 'whoosh', .5), E_('moons', 'Not guilty', 'hit', .8)], float=[(0, 'whoosh', .4), E_('float', 'The whole', 'wind', .4, 5), E_('float', 'Even at', 'rumble', .4, 4), E_('float', 'Not guilty', 'hit', .8)],
  poles=[(0, 'wind', .7, 6), E_('poles', 'Jupiter pulls', 'whoosh', .4)], roche=[(0, 'boom', .8), (0, 'heart', .6, 8), E_('roche', 'If we', 'whoosh', .5), E_('roche', 'But we', 'rumble', .8, 7)], sky=[(0, 'heart', .9, 7), (0, 'rumble', .8, 8), (SC['sky'][1], 'riser', 1.1, 4)], contact=[(0, 'boom', 1.7), (0, 'debris', .8, 5), E_('contact', 'The air', 'roar', .8, 6), E_('contact', "That's", 'rumble', .7, 6), E_('contact', 'The sky', 'boom', 1.2)], far=[(0, 'wind', .3, 8), E_('far', "That's", 'boom', 1.0)], sink=[(0, 'wind', .7, 8), E_('sink', 'Our planet', 'boom', 1.2), E_('sink', 'Our planet', 'roar', .8, 7), E_('sink', 'The oceans', 'rumble', .7, 7)], scar=[(0, 'whoosh', .4)], count=[(say('count', 'Now') + 1.3, 'boom', .9)], last=[(0, 'whoosh', .5)])
SHOTS = [(n, d, wrap(n, a, d), [list(c) for c in X.get(n, [])]) for n, a, d in TL['scenes']]
SPP = 2; RES = {}
def AUDIO(cues, out):
    a, d = SC['sky']; f = SC['far'][0]; narrated.mix(D_, TL, cues, out, dict(cold=(31, 92, 1, 1.), coming=(33, 76, 1, .85), sea=(29, 88, 1, 1.), ground=(28, 92, 1, 1.), suspects=(33, 80, 1, .85), last=(26, 84, 1, 1.), touch=(28, 72, 0, 1.), after=(31, 76, 1, .85)), quiet=[(a + d - .5, a + d + .1), (f + .1, f + 3.5)])
if __name__ == '__main__': [print(f'{n:9s} {a:7.2f} {d:6.2f}') for n, a, d in TL['scenes']]
