"""What if TON 618 appeared next door (1 light-year away)?
TON 618: quasar, ~40 billion solar masses (Ge et al. 2019; older estimate 66 billion, Shemmer 2004). Luminosity ~1.4e14 Suns.
  Schwarzschild radius = 40e9 * 2.95 km = ~790 AU -> horizon ~1,580 AU wide; shadow 5.2 rs = ~4,100 AU. Neptune's orbit is 60 AU wide (~1.5% of the shadow).
  1 ly = 63,241 AU: shadow = 3.7 deg = ~7 Moons wide. Flux = 1.4e14 / 63,241^2 = ~35,000x sunlight ("~30,000x") -> ~3,700 K blackbody = ~3,400 C.
  Free fall from rest at 1 ly: (pi/2) sqrt(r^3/2GM) = 4.4e8 s = ~14 years.
  Tides at the horizon scale as 1/M^2: gentle. Horizon to centre (fall from rest far away): 2/3 rs/c = ~3 days.
Black hole frames are traced along Schwarzschild null geodesics. The fall uses a free-falling camera: at the horizon the hole is 84 deg wide, and near the centre
  the sky is squeezed into a ring around you. (v1 wrongly showed the hovering view, where the sky shrinks to a dot.)"""
from kit3d import *
def bh(s, r, el, az=0, look=(0, 0, 0), fov=60, roll=-12, **k): s.set(ground=2, starI=.5, **{**dict(bhOut=15, bhBright=.8, bhSpin=1.6), **k}); s.cam([r * math.sin(az) * math.cos(el), r * math.sin(el), -r * math.cos(az) * math.cos(el)], look, fov, roll)
def v_hook(s, u, d): bh(s, 21 - 2.0 * u, .11 + .008 * u, .05 * u, (0, 2.6, 0), 50, -17 + u); s.exp = .85; hook(s, None, 'TON 618', 'moved in next door?', ORA, y=350, size=190)
def v_scale(s, u, d):
    bh(s, 33 - 1.2 * u, .30, .5, (0, 2.0, 0), 50, 8); s.exp = .7; cap(s, '40 BILLION', 'Suns. One black hole.', YEL, y=330); x, y, _, _ = s.proj(np.zeros((1, 3)), W, H); s.post = dot_label([(x[0], y[0], 5, 'our whole solar system', 600, 1420, 62)], .9)
def v_sky(s, u, d):
    dr = nrm([.02, .40, 1]); s.sun = dr; s.set(ground=1, terrAmp=2800, cloudCov=0, hazeKm=28, sunDisc=0, sunI=1.1, starI=.3, skyGain=.5); s.exp = 1.7; s.cam([0, 850, 0], [0, 1500 + 14 * u, 2700], 62); f = nrm(np.array([0, 650 + 14 * u, 2700.]))
    def sky(z): bh(z, 52, .16, .3, fov=62, roll=-14); o = z.C[0]; c = nrm(-o); rt = nrm(np.cross(c, [0, 1, 0])); up = np.cross(rt, c); off = math.asin(dr[1]) - math.asin(f[1]); z.cam(o, o + c * math.cos(off) - up * math.sin(off), 62, roll=-14)
    s.over = behind(sky, 1.6); s.post = crowd([(430, 1650, 240, 0), (560, 1655, 250, 1)], [(0, 1700), (300, 1662), (560, 1650), (820, 1664), (1080, 1715)]); s.text([('from 1 light-year away', .42, WHT), ('7 MOONS WIDE', 1, ORA)], 330, 124, ORA, .12)
def v_burn(s, u, d):
    k = ss(.2, 2.2, u); s.sun = nrm([.12, .62, 1]); s.set(ground=1, cityH=440, cloudCov=.35 * (1 - k), hazeKm=14, sunI=3 + 9 * k, red=.75 * k, frontZ=3600 - 700 * u, frontH=900, frontT=1.0 * k + .3, sunDisc=.6); s.light([0, 900, 2500], [2.5 * k, 1.2 * k, .5 * k]); sh = shake(u, 1.6 * k); s.cam(v3(0, 270, 0) + sh, v3(-30, 330 + 9 * u, 800) + sh, 60); s.exp = 1.0; s.flash = .5 * math.exp(-u * 3); cap(s, '30,000×', 'the light of our Sun', YEL, y=350, size=170)
def v_melt(s, u, d):
    b = nrm([.62, .30, -.72]); s.sun = b; s.set(sunDisc=0, sunI=4.5, starI=0); k = .25 + .5 * ss(0, d, u); s.body([0, -.25, 0], 1, 0, facing(40 + 5 * u, 10, [.4, 0, .9]), burn=.95, cloud=.25 * (1 - k), night=0, seed=3); s.heat(v3(0, -.25, 0) + b * 1.0, 1.05 + .22 * u, .55, temp=1.05)
    for j in range(3): s.vol(v3(0, -.25, 0) - b * .1, -b, 0, r0=.86 + .06 * j, len=1.5 + .3 * u, ang=1.25 - .1 * j, thick=.09, dens=1.5, temp=.62, t=u * 2 + j, seed=j * 3)
    g = np.random.default_rng(3); n = 1600; e = g.normal(0, 1, (n, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; e = e + b * .25; t = (g.random(n) + u * .35) % 1; s.rocks.append((e * 1.0 + v3(0, -.25, 0) - np.outer(t * 2.6, b), .005 * np.minimum(6, .4 + .5 * g.pareto(2, n)), 1.1 * (1 - t), 1.)); s.cam([-.6 + .1 * u, .55, 4.1 - .16 * u], [.12, .12, 0], 46, roll=-4)
    def sky(z): bh(z, 34, .14, -.6, (0, -7.0, 0), 46, 12); r = z.C; z.C = (r[0], r[1], r[2], nrm(r[3] - r[1] * .16), r[4])
    s.over = behind(sky, .85); s.exp = .95; cap(s, '3,400 °C', 'hotter than any lava', ORA, y=330)
def drop(s, r, look, side, fov, roll, el=.14, az=0, **k):
    """free-falling camera (same view as long/ton-618): look = degrees from straight up, side = 0 above the disc"""
    q = ss(1/4, 1/1.6, 1/r); s.set(ground=2, starI=1.4 + .8*q, **{**dict(bhOut=15, bhBright=.13 + .3*ss(4, 14, r), bhSpin=1.4, bhRain=1, bhGlow=.026*q), **k}); er = v3(math.sin(az)*math.cos(el), math.sin(el), -math.cos(az)*math.cos(el)); t1 = nrm(v3(0, 1, 0) - er * er[1]); t2 = np.cross(er, t1); a, b = math.radians(look), math.radians(side); d = er*math.cos(a) + (t1*math.cos(b) + t2*math.sin(b))*math.sin(a); s.cam(er*r, er*r + d, fov, roll, up=t1 if abs(math.cos(a)) > .75 else er); s.bloom = .6 - .25*q
def v_fall(s, u, d): k = u / d; drop(s, 13 * (6.5/13)**k, 178, 0, 56, -22 + 3*u, .12, .9 + .05*u); s.exp = .85; cap(s, '14 YEARS', 'to fall all the way in', CYA, y=330)
def v_edge(s, u, d): k = u / d; drop(s, 2.6 * (.97/2.6)**k, 176, 0, 84, 10 + 5*u, .16, 1.4 + .1*u); s.exp = .85; cap(s, 'NO SPAGHETTI', "it's so big, you cross in one piece", WHT, y=330, size=116)
def v_inside(s, u, d): k = u / d; drop(s, .8 * (.02/.8)**k, 128 - 34*ss(0, .75, k), 250 - 70*k, 92, 8 - 8*k, .16, 1.4); s.exp = 1.05; cap(s, '3 DAYS LEFT', 'the universe becomes a ring of light', ORA, y=330, size=124); s.fade = ss(d - .3, d, u)
SHOTS = [('hook', 3.0, v_hook, [(0, 'boom', 1.2), (0, 'rumble', .7, 3)]), ('scale', 3.6, v_scale, [(0, 'hit', .7), (.9, 'whoosh', .35)]), ('sky', 3.3, v_sky, [(0, 'whoosh', .6), (.1, 'wind', .6, 3.2)]), ('burn', 3.0, v_burn, [(0, 'boom', 1.2), (0, 'roar', 1., 3.2)]), ('melt', 3.4, v_melt, [(0, 'hit', .8), (0, 'rumble', .9, 3.4), (.2, 'debris', .4, 3)]),
  ('fall', 3.4, v_fall, [(0, 'whoosh', .7), (0, 'heart', .7, 3.4)]), ('edge', 3.4, v_edge, [(0, 'hit', .6), (3.4, 'riser', 1., 3.0)]), ('inside', 3.6, v_inside, [(0, 'boom', 1.3), (0, 'heart', .9, 3.4)])]
MUSIC = dict(root=31, bpm=92, silence=[(25.95, 26.4)])
