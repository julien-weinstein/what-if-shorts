"""What if the Sun exploded? (as a supernova; the real Sun is ~8x too light to do it)
  Light delay 499 s = 8 min 20 s. Core-collapse supernova: ~1e46 J in neutrinos, ~1e44 J kinetic, peak light ~5e8 Suns.
  Neutrino dose at 1 AU ~20 Sv (Karam 2002 gives the lethal range as ~2.3 AU), and neutrinos escape before the light does.
  500 million x sunlight -> blackbody ~278 K * (5e8)^.25 = ~41,000 K, ~7x the Sun's surface (5,772 K).
  Full Moon is ~400,000x dimmer than the Sun -> ~1,250x brighter than today's Sun.
  Ejecta ~10,000 km/s -> 1.5e8 km in ~4 h. Earth intercepts R^2/4d^2 = 4.5e-10 of 1e44 J = 4.5e34 J = ~200x Earth's binding energy (2.2e32 J)."""
from kit3d import *
def star(s, u, k, c=(0, 0, 0)):
    """k: 0 quiet .. grows after the blast"""
    s.body(c, 1.0, 4, atmo=0); s.vol(c, [0, 1, 0], 1, len=1.2 + 1.9 * k, dens=1.5 / (1 + 1.2 * k), temp=1.65 - .22 * k, t=u * .8, seed=2)
    for j, (a, L) in enumerate((([.3, .9, .2], 1.0), ([-.8, .35, .3], .85), ([.5, -.2, .8], .95))): s.vol(c, a, 0, r0=.9 + .3 * k, len=.4 + 1.7 * k * L, ang=.05, thick=.09 + .08 * k, dens=3.0 * math.exp(-k * .5), temp=1.6 - .2 * k, t=u, seed=j * 5 + 1)
    ejecta(s, .35 + k * .95, 3400, 4, c, [0, 1, 0], .9, v=(.6, 1.9), ang=(-1.5, 1.5), size=.012, heat=1.9, cool=.3)
def v_hook(s, u, d):
    k = .30 + .42 * u; sh = shake(u, .06 * math.exp(-u)); star(s, u, k); s.cam(v3(.3 * u, .4, 8.6 - .35 * u) + sh, v3(0, 1.0, 0) + sh, 44, roll=-5 + u); s.exp = .72; c = v3(-.62 + .10 * u, -1.35, 5.0); s.body(c, .42, 0, facing(-20, 10, [.2, .3, 1]), night=2.2); s.sun = nrm(-c); s.set(sunDisc=0, sunI=6); s.flash = .5 * math.exp(-u * 4); hook(s, None, 'THE SUN', 'exploded?', YEL, y=350, size=200)
def v_calm(s, u, d):
    s.sun = nrm([.10, .36, 1]); s.set(ground=1, seaAmp=1.3, cloudCov=.42, hazeKm=24); s.set(sunDisc=.5, sunI=1.5); s.exp = 1.0; s.cam([0, 9, 0], [4, 13.5, 40], 58); s.post = crowd([(330, 1640, 245, 0), (440, 1642, 255, 0), (530, 1645, 150, 0)], [(0, 1690), (400, 1645), (700, 1660), (1080, 1720)]); T = max(0, 500 - int(u * 500 / d)); s.text([("the light hasn't reached us", .33, WHT), (f'{T // 60}:{T % 60:02d}', 1, CYA), ('until we find out', .33, WHT)], 330, 210, CYA, .12)
def v_neutrino(s, u, d):
    b = nrm([-.7, .25, .35]); s.sun = b; s.body([0, -.1, 0], 1, 0, facing(80 + 6 * u, 15, [0, 0, 1]), night=1.6); s.cam([.5, .3, 3.7 - .12 * u], [0, .28, 0], 46, roll=4); g = np.random.default_rng(2); n = 2600; P = g.uniform(-2.4, 2.4, (n, 3)); P[:, 2] = g.uniform(1.02, 2.6, n); v = -b; sp = 9.0; L = 5.0; q = ((P @ v + sp * u * g.uniform(.8, 1.2, n)) % L) - L / 2; P = P - np.outer(P @ v, v) + np.outer(q, v)
    s.rocks.append((P, np.full(n, .0034), np.full(n, .0), 5.0)); s.exp = 1.0; cap2(s, 'first: ghost particles', 'LETHAL DOSE', CYA, y=330, size=124)
    s.text([('straight through the planet', .42, WHT)], 1480, 124, WHT, .5)
def v_flash(s, u, d):
    k = ss(.15, 1.6, u); s.sun = nrm([.16, .50, 1]); s.set(ground=1, cityH=430, cloudCov=.3 * (1 - k), hazeKm=14, sunI=3 + 8 * k, red=.55 * k, frontZ=2600 - 560 * u, frontH=1000, frontT=1.7 * k + .2, sunDisc=1.5); s.light([0, 900, 2000], [3 * k, 1.7 * k, .8 * k]); sh = shake(u, 2 * k); s.cam(v3(0, 300, 0) + sh, v3(-20, 380, 800) + sh, 62); s.flash = 1.2 * math.exp(-abs(u - .35) * 5); cap(s, '500 MILLION×', 'brighter than sunlight', YEL, at=.3, y=350, size=130)
def v_moon(s, u, d):
    k = ss(.2, 1.3, u); dr = nrm([.06, .42, 1]); s.sun = dr; s.set(ground=1, terrAmp=2700, cloudCov=.25, hazeKm=26, sunI=.03 + 1.5 * k, sunDisc=0, starI=.5 * (1 - k)); s.cam([0, 800, 0], [0, 1300 + 18 * u, 2600], 58); C0 = s.C
    def sky(z): z.C = C0; z.sun = nrm([-.3, .1, -1]); z.set(starI=0, sunDisc=0); z.body(C0[0] + dr * 1000, 55, 1, facing(0, 0, -dr))
    s.over = behind(sky, .25 + 45 * k * k, (1, .97, .92)); s.exp = 1.15; s.flash = .5 * math.exp(-abs(u - .75) * 4); s.post = crowd([(560, 1650, 245, 2), (680, 1655, 235, 0)], [(0, 1700), (300, 1664), (560, 1650), (820, 1662), (1080, 1712)])
    s.text([('on the night side', .42, WHT), ('EVEN THE MOON', 1, WHT), ('1,000× brighter than today\'s Sun', .42, WHT)], 320, 116, WHT, .12)
def earthburn(s, u, m, tail, c=(0, 0, 0), b=(-.75, .3, .5)):
    b = nrm(b); s.sun = b; s.body(c, 1, 0, facing(20 + 5 * u, 12, [0, 0, 1]), burn=.97, cloud=.15, night=0, melt=m * .5, seed=2); s.heat(np.asarray(c, float) + b, 1.0 + m * .5, .55, temp=1.15 + .25 * m)
    for j in range(3): s.vol(np.asarray(c, float) - b * .15, -b, 0, r0=.84 + .07 * j, len=tail * (1 + .2 * j), ang=1.32 - .13 * j, thick=.09, dens=2.4, temp=.95 + .3 * m, t=u * 2.6 + j, seed=j * 3)
    g = np.random.default_rng(3); n = 2600; e = g.normal(0, 1, (n, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; t = (g.random(n) + u * .55) % 1; s.rocks.append((e * (1 + .35 * t)[:, None] + np.asarray(c, float) - np.outer(t * tail * 1.9, b), .007 * np.minimum(8, .4 + .5 * g.pareto(1.9, n)), 1.5 * (1 - .8 * t), 1.))
def v_boil(s, u, d): earthburn(s, u, .1 + .25 * u / d, 1.5 + .4 * u); s.set(sunI=7, sunDisc=0); s.exp = .62; s.cam([.9, .5, 4.6 - .2 * u], [.32, .18, 0], 46, roll=-6); cap(s, '41,000 °C', "7× hotter than the Sun's surface", ORA, y=330)
def v_shell(s, u, d):
    c = v3(0, .1, -9.5); k = 1.2 + 1.35 * u; s.vol(c, [0, 1, 0], 1, len=3.2 + 1.35 * u * 1.6, dens=1.1, temp=1.45, t=u, seed=4)
    for j, a in enumerate(([.3, .9, .3], [-.8, .4, .35], [.75, .5, -.2])): s.vol(c, a, 0, r0=2.6 + 1.2 * u, len=1.8 + 1.5 * u, ang=.04, thick=.35, dens=1.0, temp=1.35, t=u, seed=j)
    e = v3(.42 - .04 * u, -.62, 1.1); s.sun = nrm(c - e); s.set(sunDisc=0, sunI=7); s.body(e, .52, 0, facing(30, 10, [0, 0, 1]), burn=.9, cloud=.1, night=0, melt=.12); s.heat(e + s.sun * .52, .5, .25, temp=1.2); ejecta(s, .9 + u * .55, 2600, 9, c, [0, 1, 0], 2, v=(2., 9.5), ang=(-1.5, 1.5), size=.022, heat=1.7, cool=.12); sh = shake(u, .015 * u); s.cam(v3(0, .15, 5.2 - .15 * u) + sh, v3(0, .55, 0) + sh, 58); s.exp = .8; cap2(s, '4 hours later', '10,000 KM/S', YEL, y=330, size=132)
def v_shred(s, u, d):
    k = u / d; b = nrm([-.6, .35, -.72]); s.sun = b; c = v3(.05, -.15, 0); s.set(sdf=1, smk=.2, disp=.10 + .16 * k, sunDisc=0, sunI=5); s.body(c, 1.0 - .55 * k ** 1.4, 0, facing(20 + 8 * u, 12, [0, 0, 1]), burn=1, cloud=0, night=0, melt=.75 + .3 * k, seed=2); s.heat(c, 1.6, .3, temp=1.0)
    for j in range(4): s.vol(c - b * .1, -b, 0, r0=(.80 + .08 * j) * (1 - .5 * k), len=2.2 + .7 * u, ang=1.20 - .17 * j, thick=.13, dens=3.4, temp=1.45, t=u * 3 + j, seed=j * 3)
    ejecta(s, .25 + u * .6, 3800, 6, c, -b, .85, v=(.3, 2.4), ang=(-.5, 1.5), size=.020, heat=1.7, cool=.25); sh = shake(u, .03); s.cam(v3(-.5, .5, 4.9 + .12 * u) + sh, v3(0, .25, 0) + sh, 48, roll=6); s.exp = .8; s.flash = .7 * math.exp(-u * 4); cap(s, 'EARTH IS GONE', '200× the energy needed to destroy it', ORA, y=330, size=112)
def v_end(s, u, d):
    c = v3(0, 0, 0); s.vol(c, [0, 1, 0], 1, len=4.6 + .2 * u, dens=.16, temp=.98, t=u * .15, seed=8)
    for j, a in enumerate(([.3, .9, .3], [-.8, .4, .35], [.75, .5, -.2], [.2, -.3, .9])): s.vol(c, a, 0, r0=1.7 + .1 * u, len=2.7, ang=.03, thick=.42, dens=.42, temp=.92, t=u * .2, seed=j + 3)
    s.set(starI=.8, sunDisc=0); s.cam([0, 1.2, 11.5 - .55 * u], [0, .9, 0], 46, roll=3 * u); s.exp = 1.0; s.body(c, .035, 4, atmo=0); cap(s, 'NO SUN. NO EARTH.', 'just a cloud, glowing in the dark', WHT, y=330, size=104, out=d * .56); cap(s, 'RELAX', 'our Sun is far too small to explode', CYA, y=330, size=136, at=d * .58)
SHOTS = [('hook', 2.9, v_hook, [(0, 'boom', 1.5), (0, 'debris', .5, 2.8)]), ('calm', 2.9, v_calm, [(0, 'whoosh', .4), (.0, 'wind', .55, 2.9)]), ('neutrino', 2.8, v_neutrino, [(0, 'whoosh', .7), (0, 'heart', .8, 2.7), (2.9, 'riser', .9, 2.4)]), ('flash', 3.1, v_flash, [(.3, 'boom', 1.5), (.4, 'roar', 1., 2.9)]), ('moon', 3.2, v_moon, [(0, 'wind', .5, 1.4), (.72, 'hit', .9), (.8, 'rumble', .7, 2.6)]),
  ('boil', 3.0, v_boil, [(0, 'hit', .8), (0, 'roar', 1., 3.2)]), ('shell', 3.0, v_shell, [(0, 'rumble', 1., 3), (3.0, 'riser', 1., 2.8)]), ('shred', 3.2, v_shred, [(0, 'boom', 1.6), (0, 'debris', .9, 3.2)]), ('end', 4.2, v_end, [(0, 'whoosh', .4), (4.2, 'riser', .7, 1.8)])]
MUSIC = dict(root=35, bpm=100, silence=[(8.45, 8.85)])
