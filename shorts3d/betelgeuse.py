"""What if Betelgeuse replaced the Sun?
  Radius 764 (+116/-62) solar radii (Joyce et al. 2020) = 3.55 AU, so Mercury (0.39), Venus (0.72), Earth (1) and Mars (1.52 AU) are all INSIDE it. Jupiter (5.2 AU) is outside.
  Mass ~17 Suns, luminosity ~100,000 Suns, surface ~3,500 K. It will explode as a supernova, probably within ~100,000 years.
  Mean density 3.4e31 kg / (4/3 pi (5.31e11 m)^3) = 5e-5 kg/m^3 = ~20,000x thinner than sea-level air.
  Temperature at Earth's distance from the centre: hydrostatic estimate G M m / (2.5 k r) = a few 1e5 K -> "over 100,000 C". Blackbody bath at 1e5 K delivers Earth's binding energy in ~1 day; vapour shields it, so "days".
  Orbit: with ~17x the Sun's pull, Earth would need ~120 km/s to stay up, it has 30: it falls toward the core (~2 weeks for a point mass, longer inside the envelope) -> "weeks".
  From Jupiter: width 2*asin(3.55/5.2) = 86 deg. Temperature 278.6 K * (1e5/5.2^2)^.25 = ~2,170 K = ~1,900 C. Saturn 9.58 AU: ~1,600 K, its ice rings vaporise. Pluto 39.5 AU: 64x sunlight, ~790 K = ~500 C."""
from kit3d import *
BET = '#ff7a4a'
def bet(s, c, r, u=0., seed=0., halo=1.):
    s.body(c, r, 11, rotY(.02 * u), atmo=0, seed=seed)
    if halo: s.vol(c, [0, 1, 0], 1, len=r * 1.30, dens=.55 * halo / r, temp=.66, t=u * .25, seed=3)
def v_hook(s, u, d):
    c = v3(-1.5, -5.4, -9.5); bet(s, c, 9.6, u, 2.); s.set(sunDisc=0, sunI=5); e = v3(.72 - .10 * u, .62 - .22 * u, 1.8); s.sun = nrm([-.75, -.35, .45]); s.body(e, .58, 0, facing(-60 + 4 * u, 15, [0, .1, 1]), burn=.04 + .10 * u, night=1.0, seed=3); s.heat(e + nrm([-.6, -.75, .1]) * .58, .16 + .10 * u, .16, temp=1.1); a = nrm(v3(.35, 1, -.30))
    s.vol(c + a * 9.2, a, 0, r0=.5 + .1 * u, len=2.6 + .5 * u, ang=1.2, thick=.26, dens=1.1, temp=.85, t=u * .8, seed=2); ejecta(s, .8 + u * .3, 1500, 3, c + a * 9.5, a, 1.4, v=(.4, 1.8), ang=(.4, 1.4), size=.010, heat=1.2); sh = shake(u, .02); s.cam(v3(0, .45, 6.4 - .25 * u) + sh, v3(0, .55, 0) + sh, 48, roll=-8 + u); s.exp = 1.0; s.flash = .3 * math.exp(-u * 5); hook(s, None, 'BETELGEUSE', 'replaced the Sun?', BET, y=320, size=150)
def v_scale(s, u, d):
    R = 3.55; bet(s, [0, 0, 0], R, u, 5.); s.set(sunDisc=0); s.cam([0, 10.4, 11.6 - .45 * u], [0, .30, 0], 29 - .5 * u, roll=-6); s.exp = .42; C = s.C
    def post(img, u, d):
        im = Image.fromarray(img).convert('RGB'); o = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0)); dr = ImageDraw.Draw(o)
        for j, (n, r, l, col) in enumerate((('Mercury', .39, 215, WHT), ('Venus', .72, 335, WHT), ('Earth', 1., 95, CYA), ('Mars', 1.52, 250, WHT))):
            k = clamp((u - .25 - .32 * j) * 4)
            if k <= 0: continue
            a = np.linspace(0, 6.2832, 181); P = np.stack([r * np.cos(a), 0 * a, r * np.sin(a)], 1); x, y, _, _ = s.proj(P, W, H); c = (127, 224, 255) if n == 'Earth' else (255, 255, 255); dr.line([(p * 2, q * 2) for p, q in zip(x, y)], fill=c + (int(230 * k),), width=9 if n == 'Earth' else 6)
            la = math.radians(l + (4 if n != 'Jupiter' else 0) * u); Q = np.array([[r * math.cos(la), 0, r * math.sin(la)]]); x, y, _, _ = s.proj(Q, W, H); x, y = x[0] * 2, y[0] * 2; w = 26 if n != 'Jupiter' else 34; dr.ellipse([x - w, y - w, x + w, y + w], fill=c + (int(255 * k),))
            f = font(84, 'ExtraBold'); tw = f.getlength(n); tx = x - tw - 44 if n == 'Mercury' else x + 44 if n == 'Venus' else x - tw / 2; ty = y - 52 if n in ('Mercury', 'Venus') else y + 34 if n == 'Earth' else y - 140; dr.text((tx, ty), n, font=f, fill=c + (int(255 * k),), stroke_width=9, stroke_fill=(40, 8, 0, int(220 * k)))
        o = o.resize((W, H), Image.LANCZOS); im.paste(o, (0, 0), o); return np.asarray(im).copy()
    s.post = post; cap(s, '4 PLANETS', 'are now inside the star', BET, y=300, size=140)
def fog(s, u, dens=.5, temp=.95, n=3):
    for j in range(n): s.vol([0, 0, 0], [0, 1, 0], 1, len=9 - 1.5 * j, dens=dens * (.6 + .3 * j), temp=temp, t=u * .6 + j, seed=j * 7 + 1)
def v_inside(s, u, d):
    s.sun = nrm([-.4, .5, .7]); s.set(sunDisc=0, sunI=4, starI=0); k = u / d; s.body([0, -.15, 0], 1, 0, facing(-70 + 5 * u, 20, [0, 0, 1]), burn=.75 + .25 * k, cloud=.5 - .4 * k, night=0, melt=.12 + .22 * k, seed=3); s.heat([-.4, .4, .75], .55 + .5 * k, .5, temp=1.2); fog(s, u, .038, .80); s.light([0, 1.6, 1.8], [2.2, .8, .25]); g = np.random.default_rng(5); n = 2400; P = g.uniform(-3, 3, (n, 3)); P[:, 0] = (P[:, 0] + 3 + u * 2.4 * g.uniform(.6, 1.4, n)) % 6 - 3; r = np.linalg.norm(P + v3(0, .15, 0), axis=1); s.rocks.append((P, np.where(r > 1.1, .006, 0), g.uniform(.6, 1.5, n), 1.)); s.cam([.4 - .1 * u, .3, 4.7 - .25 * u], [0, .22, 0], 46, roll=5); s.exp = .8; cap(s, '100,000+ °C', 'Earth is inside a star', YEL, y=330, size=124)
def v_city(s, u, d):
    s.sun = nrm([.1, .5, 1]); s.set(ground=1, cityH=440, cloudCov=.0, hazeKm=5.5, red=1.0, sunI=2.5, sunDisc=0, frontZ=2900 - 520 * u, frontH=1500, frontT=1.5); s.light([0, 900, 900], [3.6, 1.3, .38]); sh = shake(u, 1.5); s.cam(v3(0, 280, 0) + sh, v3(20, 380 + 10 * u, 750) + sh, 62); s.exp = 1.0; cap(s, 'NO MORE SKY', 'only star, in every direction', ORA, y=330, size=118)
def v_core(s, u, d):
    c = v3(.6, 1.7, -14); s.set(sunDisc=0, sunI=6, starI=0); e = v3(-.25 + .14 * u, -.95 + .22 * u, 1.0 - .9 * u); b = nrm(c - e); s.sun = b; k = u / d; s.body(e, .62, 0, facing(40, 10, [0, 0, 1]), burn=1, cloud=0, night=0, melt=.42 + .35 * k, seed=6); s.heat(e + b * .6, .6, .3, temp=1.6)
    for j in range(3): s.vol(e - b * .1, -b, 0, r0=.50 + .05 * j, len=2.0 + .4 * u, ang=1.30 - .13 * j, thick=.08, dens=4, temp=1.25, t=u * 3 + j, seed=j * 3)
    s.vol(c, [0, 1, 0], 1, len=4.2, dens=1.0, temp=1.9, t=u, seed=2); s.vol(c, [.2, 1, 0], 1, len=9.5, dens=.10, temp=1.05, t=u * .7, seed=5); g = np.random.default_rng(3); n = 1800; q = g.random(n); P = e + g.normal(0, .45, (n, 3)) * (1 + q)[:, None] - np.outer(((q + u * .6) % 1) * 4, b); s.rocks.append((P, .010 * np.minimum(6, .4 + .5 * g.pareto(2, n)), g.uniform(.6, 1.6, n), 1.)); sh = shake(u, .015); s.cam(v3(-.5, .1, 5.0) + sh, v3(.05, .3, 0) + sh, 50, roll=7); s.exp = .95; cap(s, '17× THE PULL', 'Earth spirals into the core', YEL, y=330, size=122)
def v_jup(s, u, d):
    s.sun = nrm([.05, .62, 1]); s.set(ground=1, terrAmp=1500, ice=1., cloudCov=0, hazeKm=900, skyGain=.0, starI=.6, sunDisc=0, sunI=.8); s.light([100, 1400, 2400], [1.7, .55, .15]); s.cam([0, 620, 0], [0, 1330 + 30 * u, 2400], 78); dr = nrm([.04, .60, 1]); s.body(dr * 1000, 1000 * math.sin(math.radians(43)), 11, rotY(.01 * u), atmo=0, seed=4.); s.exp = 1.0
    g = np.random.default_rng(4); n = 900; z = g.uniform(700, 7000, n); P = np.stack([g.uniform(-.7, .7, n) * z, g.uniform(-100, 1500, n) + ((g.random(n) + u * .25) % 1) * 900, z], 1); s.rocks.append((P, 5.5, 0.0, 1.6)); s.text([("from Jupiter's moons", .42, WHT), ('HALF THE SKY', 1, WHT), ('and 1,900 °C', .42, WHT)], 300, 124, WHT, .1)
def v_sat(s, u, d):
    b = nrm([-.72, .28, .42]); s.sun = b; s.set(sunDisc=0, sunI=5); k = u / d; R = rotX(.42) @ rotZ(-.30); s.body([.2, -.1, 0], 1, 6, R, burn=.10 + .55 * k, seed=2); ax = R[1]; e1 = nrm(np.cross(ax, [0, 0, 1])); e2 = np.cross(ax, e1); g = np.random.default_rng(6); n = 6500; r = 1.25 + 1.0 * g.random(n); a = g.uniform(0, 6.283, n) + .3 * u; q = (g.random(n) + u * .33) % 1; P = v3(.2, -.1, 0) + (np.cos(a) * r)[:, None] * e1 + (np.sin(a) * r)[:, None] * e2 - np.outer(q * (1.5 + 2.6 * k), b) + g.normal(0, .035, (n, 3)) * (1 + 3 * q)[:, None]
    s.rocks.append((P, .0060 * np.minimum(5, .4 + .5 * g.pareto(2.2, n)), .35 * (1 - q), 1.6 * (1 - q))); s.vol([.2, -.1, 0], ax, 2, r0=1.3, len=2.7 + .5 * k, thick=.035, dens=.9 * k, temp=.55, t=u); s.cam([-.4, .55, 6.7 - .3 * u], [.12, .28, 0], 48, roll=-6); s.exp = .95; cap(s, 'BYE, RINGS', "Saturn's ice boils into space", '#ffe2a8', y=330, size=130)
def v_pluto(s, u, d):
    c = v3(4.6, 4.6, -24); bet(s, c, 2.4, u, 1.); e = v3(-.15, -.55, 0); b = nrm(c - e); s.sun = nrm(b * .75 + v3(-.45, .15, .75)); s.set(sunDisc=0, sunI=4); s.body(e, 1, 8, facing(30 + 4 * u, 20, [0, 0, 1])); s.light(e + b * 1.9, [1.7, .7, .25]); 
    for j in range(2): s.vol(e, -b, 0, r0=.86 + .06 * j, len=2.0 + .3 * u, ang=1.15 - .14 * j, thick=.10, dens=1.1, temp=.42, t=u * 1.4 + j, seed=j * 3)
    g = np.random.default_rng(8); n = 2600; v = g.normal(0, 1, (n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; q = (g.random(n) + u * .4) % 1; s.rocks.append((e + v * (1.01 + .5 * q)[:, None] - np.outer(q * 1.6, b), .005 * np.minimum(5, .4 + .5 * g.pareto(2.2, n)), .1, 1.3 * (1 - q))); s.cam([-.2, .2, 5.0 - .15 * u], [0, .30, 0], 48, roll=4); cap(s, 'EVEN PLUTO', 'hits 500 °C', WHT, y=330, size=136)
def v_nova(s, u, d):
    c = v3(0, 0, 0); k = .15 + .75 * u; s.body(c, 1.0 + .02 * u, 11, atmo=0, seed=2) if u < .5 else None; s.set(sunDisc=0); s.vol(c, [0, 1, 0], 1, len=1.2 + 1.7 * k, dens=1.3 / (1 + 2.2 * k), temp=1.85 - .30 * k, t=u * .8, seed=2)
    for j, (a, L) in enumerate((([.3, .9, .2], 1.0), ([-.8, .35, .3], .85), ([.5, -.2, .8], .95))): s.vol(c, a, 0, r0=.9 + .4 * k, len=.4 + 1.5 * k * L, ang=.05, thick=.10 + .08 * k, dens=2.0 * math.exp(-k * .6), temp=1.6 - .22 * k, t=u, seed=j * 5 + 1)
    ejecta(s, .1 + k * .95, 4200, 4, c, [0, 1, 0], .9, v=(.6, 2.2), ang=(-1.5, 1.5), size=.014, heat=1.9, cool=.25); s.body([-1.35, -2.0, 4.0], .30, 5, facing(20, 0, [0, 0, 1])); s.sun = nrm([1.35, 2.0, -4.0]); s.set(sunI=8); sh = shake(u, .07 * math.exp(-u * .8)); s.cam(v3(0, .4, 9.4 - .5 * u) + sh, v3(0, .7, 0) + sh, 46, roll=-3 + u); s.exp = .62; s.flash = 2.2 * math.exp(-u * 3.5); cap(s, 'AND IT EXPLODES', 'some time in the next 100,000 years', YEL, y=330, size=108, at=.35)
SHOTS = [('hook', 2.9, v_hook, [(0, 'boom', 1.3), (0, 'roar', .7, 3)]), ('scale', 3.8, v_scale, [(0, 'hit', .7), (0, 'rumble', .6, 3.6), (.25, 'whoosh', .4)]), ('inside', 3.1, v_inside, [(0, 'hit', .9), (0, 'roar', 1., 3.2)]), ('city', 2.7, v_city, [(0, 'roar', 1.2, 2.9), (0, 'rumble', .8, 2.8)]), ('core', 3.2, v_core, [(0, 'whoosh', .8), (0, 'debris', .7, 3), (0, 'heart', .6, 3)]),
  ('jup', 3.3, v_jup, [(0, 'hit', .8), (0, 'wind', .5, 3.3)]), ('sat', 3.2, v_sat, [(0, 'whoosh', .7), (0, 'debris', .5, 3)]), ('pluto', 2.8, v_pluto, [(0, 'wind', .5, 2.8), (2.8, 'riser', 1.1, 2.7)]), ('nova', 4.0, v_nova, [(0, 'boom', 1.7), (.1, 'debris', .8, 3.8)])]
MUSIC = dict(root=30, bpm=94, silence=[(24.7, 25.05)])
RES = dict(core=.75, inside=.75, nova=.8)   # soft fire shots: render smaller, upscale
