"""What if another Earth hit Earth?
Two equal masses falling together from rest at the Moon's distance (384,400 km), mu = 2GM = 7.97e14:
  contact speed ~ sqrt(2*2GM/2R) = 11.2 km/s. Energy = 1/2 (M/2) v^2 = 1.87e32 J = ~450 million x Chicxulub (~4.2e23 J).
  ~5 h before contact: 100,000 km away, 7.3 deg wide = 14x the Moon's width; tidal pull 81.3 * 3.844^3 = ~4,600x the Moon's.
  ~20 min before contact: ~24,000 km between centres, over 40 deg of sky.
  Unbinding two Earths takes ~4.5e32 J, so they merge: 2x mass, radius ~1.2x (mass-radius ~M^0.27), surface gravity ~1.35-1.4 g.
  Giant impact models: global magma ocean, debris disc that could form a moon (Canup)."""
from kit3d import *
SUN = nrm([-.75, .35, .65]); TX = facing(15, 12, [0, 0, 1]); TY = facing(-95, 25, [0, 0, 1])
def pair(s, gap, tilt=.62, k=0.):
    """two Earths with surface gap `gap` along a tilted axis; returns axis"""
    a = nrm([math.cos(tilt), math.sin(tilt), 0]); s.body(-a * (1 + gap / 2), 1, 0, TX @ rotY(-.3 - k), spin=.02); s.body(a * (1 + gap / 2), 1, 0, TY @ rotY(.3 + k), seed=7, spin=.31); return a
def v_hook(s, u, d):
    s.sun = SUN; t = u * .55 + .10; g = -.10 - .20 * t; a = pair(s, g); sh = shake(u, .035 * math.exp(-u * 1.1)); s.cam(v3(.9 - u * .12, .75, 5.5 - .30 * u) + sh, v3(0, .42, 0) + sh * .6, 41, roll=-6 + u)
    r = .32 + .42 * t; s.set(sdf=1, smk=.16, disp=.05); s.heat([0, 0, 0], r + .12, .30, ring=r + .35 + .55 * t, ringw=.05, temp=1.55)
    s.vol([0, 0, 0], a, 0, r0=r * .75, len=.65 + 1.3 * t, ang=-.10, thick=.055 + .05 * t, dens=8 * math.exp(-t * .7), temp=1.5, t=t * 1.5); s.vol([0, 0, 0], a, 1, len=r * 1.35, dens=3, temp=1.6, t=t); s.light([0, 0, .6], [2.4, 1.1, .4])
    ejecta(s, t + .25, 2600, 3, [0, 0, 0], a, r * .8, v=(.25, 1.7), ang=(-.35, .35), size=.011, heat=1.7); s.flash = .5 * math.exp(-u * 5); hook(s, 'another', 'EARTH', 'hit Earth?', CYA)
def v_five(s, u, d):
    s.sun = nrm([-.85, .16, -.10]); s.set(ground=1, skyGain=.55, cityH=430, cityLit=.05, cloudCov=.30, hazeKm=20, starI=.4); s.exp = 1.6; s.cam([40, 270, 0], [70 + u * 6, 372, 900], 21 - u * .7); dr = nrm([.055, .175 + .003 * u, 1]); s.body(dr * 1000, 1000 * math.sin(math.radians(3.65)), 0, facing(-90, 20, -dr)); s.text([('5 hours left', .42, WHT), ('14× WIDER', 1, CYA), ('than our Moon', .42, WHT)], 330, 128, CYA, .12)
def v_tide(s, u, d):
    s.sun = nrm([.65, .32, -.35]); s.set(ground=1, seaAmp=3.0, cityH=420, cloudCov=.52, tsuZ=1250 - 230 * u, tsuH=330, tsuW=330, hazeKm=16); sh = shake(u, 2.2); s.cam(v3(0, 165, -60) + sh, v3(20, 180 + u * 14, 700) + sh, 62, roll=2); dr = nrm([.22, .40, 1]); s.body(dr * 1000, 130, 0, facing(20, 10, -dr)); s.exp = 1.05; cap(s, 'TIDES ×4,600', 'the oceans leave their beds', CYA)
def v_twenty(s, u, d):
    s.sun = nrm([-.95, .22, .10]); s.set(ground=1, terrAmp=2900, cloudCov=.0, hazeKm=26, starI=.5); s.exp = 1.25; s.cam([0, 900, 0], [0, 1500 + 20 * u, 2400], 66); dr = nrm([.05, .74, 1]); s.body(dr * 1000, 1000 * math.sin(math.radians(24 + 1.3 * u)), 0, facing(-85 - u * 2, 25, -dr), night=1.3)
    s.post = crowd([(415, 1640, 235, 1), (520, 1645, 250, 0), (610, 1650, 150, 0)], [(0, 1690), (250, 1655), (520, 1640), (800, 1652), (1080, 1700)]); cap2(s, '20 minutes left', 'IT FILLS THE SKY', WHT, size=112, y=330)
def v_jaws(s, u, d):
    s.sun = nrm([-.8, .10, -.55]); g = .62 * (1 - (u / d)) ** 1.0 + .035; s.set(starI=.5); s.exp = 1.15; s.body([0, 1 + g / 2, 0], 1, 0, facing(-75, 38, [0, -.55, -.8]), night=1.6, seed=7); s.body([0, -1 - g / 2, 0], 1, 0, facing(105, 28, [0, .55, -.8]), night=1.6); s.cam([.10 * u, 0, -1.95 + .22 * u], [0, 0, 0], 74, roll=-7 + 2 * u); cap(s, '11 KM/S', 'and closing', ORA, y=360)
def v_hit(s, u, d):
    s.sun = nrm([-.75, .3, -.55]); t = u * .34 + .01; g = -.25 * t; s.body([0, 1 + g / 2, 0], 1, 0, facing(-75, 38, [0, -.55, -.8]), night=1.4, seed=7); s.body([0, -1 - g / 2, 0], 1, 0, facing(105, 28, [0, .55, -.8]), night=1.4); sh = shake(u, .022 * math.exp(-u * .7)); s.cam(v3(.30, .62 + .1 * u, -2.45 - .16 * u) + sh, v3(0, .12, 0) + sh, 62, roll=-3)
    r = .10 + .75 * t; s.set(sdf=1, smk=.10, disp=.045); s.heat([0, 0, 0], r + .08, .20, ring=r + .20 + .6 * t, ringw=.03, temp=1.7); s.vol([0, 0, 0], [0, 1, 0], 0, r0=r * .8, len=.25 + 1.15 * t, ang=-.05, thick=.035 + .03 * t, dens=12 * math.exp(-t * 1.6), temp=1.75, t=t * 2); s.light([0, 0, -.5], [3.2, 1.6, .7]); ejecta(s, t + .06, 3000, 8, [0, 0, 0], [0, 1, 0], r * .8, v=(.3, 2.6), ang=(-.3, .3), size=.007, heat=2.0); s.flash = 1.6 * math.exp(-u * 4.5); cap(s, '450 MILLION×', 'the dinosaur-killing impact', YEL, at=.5, y=360, size=122)
def v_wall(s, u, d):
    s.sun = nrm([.7, .22, .35]); s.set(ground=1, cityH=440, cloudCov=.55, frontZ=2500 - 620 * u, frontH=1900, frontT=1.35, hazeKm=15, red=.18); s.light([0, 600, 1500], [2.2, .85, .28]); sh = shake(u, 1.5 + u * 1.8); s.cam(v3(0, 300, 0) + sh, v3(30, 420, 700) + sh, 62); s.post = crowd([(300, 1700, 300, 2), (700, 1700, 310, 0), (800, 1700, 200, 0)], [(0, 1690), (1080, 1690)]); cap(s, 'NOWHERE TO RUN', 'the blast circles both planets', ORA, size=112, y=330)
def v_merge(s, u, d):
    s.sun = SUN; t = u / d; x = lerp(.72, .16, ss(0, 1, t)); a = nrm([math.cos(.3 + .5 * t), math.sin(.3 + .5 * t), 0]); s.set(sdf=1, smk=.45 + .5 * t, disp=.11); s.body(-a * x, 1.02, 0, TX, burn=.55 + .45 * t, cloud=1 - t, night=0, melt=.15 + .55 * t); s.body(a * x, 1.02, 0, TY, burn=.55 + .45 * t, cloud=1 - t, night=0, melt=.15 + .55 * t, seed=7)
    s.heat([0, 0, 0], .9 + .3 * t, .5, temp=1.2 - .35 * t); s.vol([0, 0, 0], a, 0, r0=.7, len=1.9 + .6 * t, ang=-.05, thick=.17, dens=3.2, temp=1.15, t=2 + u * .6); s.light([0, 1.4, 1.5], [1.6, .6, .2]); ejecta(s, 1.1 + u * .35, 3000, 5, [0, 0, 0], a, .7, v=(.2, 1.7), ang=(-.45, .45), size=.013, heat=1.3, cool=.25); s.cam([1.0 - .3 * u, 1.3, 5.7 - .25 * u], [0, .3, 0], 42, roll=5); cap(s, 'THEY MERGE', 'both crusts turn to magma', ORA, y=360)
def v_new(s, u, d):
    s.sun = SUN; n = nrm([.28, .93, .24]); s.body([0, 0, 0], 1.22, 4 if 0 else 0, TX @ rotY(-u * .12), burn=1, cloud=0, night=0, melt=.74 - .03 * u, atmo=.9); s.vol([0, 0, 0], n, 2, r0=1.55, len=4.4, thick=.018, dens=2.6, temp=.85, t=u); g = np.random.default_rng(4); m = 5000; r = 1.6 + 2.7 * g.random(m) ** .8; w = .5 / r ** 1.5; an = g.uniform(0, 6.283, m) + w * u * 1.6; e1 = nrm(np.cross(n, [0, 0, 1])); e2 = np.cross(n, e1)
    P = (np.cos(an) * r)[:, None] * e1 + (np.sin(an) * r)[:, None] * e2 + n * g.normal(0, .03, m)[:, None]; s.rocks.append((P, .006 * np.minimum(9, .4 + .5 * g.pareto(1.8, m)), g.uniform(0, .75, m), 1.)); s.cam([0, .9 + .06 * u, 8.9 - .55 * u], [0, -.05, 0], 42, roll=-8); s.fade = 0
    cap(s, 'ONE PLANET', '2× the mass, ~1.4× the gravity', YEL, y=330, out=d * .54); cap(s, 'ZERO SURVIVORS', 'and maybe a brand-new Moon', WHT, at=d * .56, y=330, size=112)
SHOTS = [('hook', 2.9, v_hook, [(0, 'boom', 1.2), (0.1, 'debris', .5, 2.8)]), ('five', 3.0, v_five, [(0, 'whoosh', .5), (.3, 'wind', .6, 3)]), ('tide', 3.1, v_tide, [(0, 'hit', .7), (0, 'roar', 1.1, 3.4)]), ('twenty', 3.1, v_twenty, [(0, 'whoosh', .5), (0.1, 'heart', .9, 3)]),
  ('jaws', 2.8, v_jaws, [(0, 'rumble', .7, 3), (2.8, 'riser', .9, 2.7)]), ('hit', 3.4, v_hit, [(0, 'boom', 1.5), (.15, 'debris', .7, 3.4)]), ('wall', 3.0, v_wall, [(0, 'hit', .7), (0, 'roar', 1.2, 3.2), (0, 'rumble', .8, 3.2)]), ('merge', 3.2, v_merge, [(0, 'hit', .9), (0, 'rumble', 1., 3.6), (.2, 'debris', .6, 3)]), ('new', 4.0, v_new, [(0, 'whoosh', .6), (4.0, 'riser', .8, 2.2)])]
MUSIC = dict(root=33, bpm=104, silence=[(14.55, 14.9)])
