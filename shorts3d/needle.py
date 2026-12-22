"""What if a needle hit Earth at (almost) light speed?  One sewing needle, 1 gram: mc^2 = 8.99e13 J = 21.5 kt.  KE = (gamma-1) mc^2, gamma = 1/sqrt(1-b^2).
  99%        gamma 7.09   5.5e14 J = 131 kt = ~9 Hiroshimas (15 kt).
  99.9999%   gamma 707    6.4e16 J = 15 megatons = Castle Bravo, the largest US test.
  20 nines   gamma 7.1e9  6.4e23 J = ~1.5x Chicxulub (~4.2e23 J).
  30 nines   gamma 7.1e14 6.4e28 J = ~17x what it takes to heat and boil away the oceans (1.4e21 kg * 2.6 MJ/kg = 3.6e27 J).
  38 nines   gamma 7.1e18 6.4e32 J = 2.8x Earth's gravitational binding energy (2.24e32 J).
  Moon to Earth: 1.28 s at light speed. At 99% the needle arrives 0.013 s behind its own light.
  It never reaches the ground: the energy goes into the air as a particle shower (an air burst). 100% would need infinite energy for anything with mass.
  Pinned comment: the "Oh-My-God" proton (1991, 3.2e20 eV) had gamma 3.4e11 = about 23 nines, energy ~51 J."""
from kit3d import *
STEEL = '#cfe6ff'
def nines(n, per=11):
    t = '99' + ('.' + '9' * (n - 2) if n > 2 else '') + '%'; return [t[i:i + per] for i in range(0, len(t), per)]
def num(s, n, size, y, per=11, col=CYA, at=.1): s.text([(x, 1, col) for x in nines(n, per)] + [('of light speed', 54 / size, WHT)], y, size, col, at)
def res(s, big, small, col=YEL, at=.7, y=1440, size=104): s.text([(big, 1, col), (small, 50 / size, WHT)], y, size, col, at)
def blast(s, u, k, c=(0, -.1, 0)):
    a = nrm([.62, .52, .58]); hp = np.asarray(c, float) + a; s.sun = nrm([-.7, .35, .6]); t = .3 + k
    s.set(sdf=1, smk=.1, disp=.07 + .05 * k); s.body(c, 1 - .05 * k, 0, facing(-40, 20, [0, 0, 1]), burn=.3 + .5 * min(1, k), cloud=.9 - .5 * min(1, k), melt=.30 * k, seed=4); s.heat(hp, .45 + .8 * t, .35, ring=.8 + 1.1 * t, ringw=.08, temp=1.7); s.vol(hp, a, 0, r0=.35 + .4 * t, len=.9 + 1.5 * t, ang=.7, thick=.13, dens=6, temp=1.75, t=t * 2); s.vol(hp, a, 1, len=.7 + .9 * t, dens=4, temp=1.9, t=t); s.light(hp + a * .6, [4, 2.4, 1.2])
    b = np.asarray(c, float) - a; s.heat(b, .15 + .5 * t, .2, temp=1.5); s.vol(b, -a, 0, r0=.2 + .3 * t, len=.5 + 1.2 * t, ang=.95, thick=.10, dens=5, temp=1.6, t=t * 2, seed=5); ejecta(s, t, 3000, 6, hp, a, .5, v=(.5, 2.8), ang=(.1, 1.4), size=.014, heat=1.9); ejecta(s, t, 1400, 7, b, -a, .3, v=(.4, 2.0), ang=(.4, 1.4), size=.012, heat=1.7); return hp, a
def v_hook(s, u, d):
    k = u * .42; hp, a = blast(s, u, k); sh = shake(u, .05 * math.exp(-u)); s.cam(v3(0, .3, 6.2 - .3 * u) + sh, v3(.05, .55, 0) + sh, 44, roll=-4 + u); q = s.proj(np.stack([hp, hp + a * 4.0]), W, H); s.over = beam((q[0][1], q[1][1]), (q[0][0], q[1][0]), 9 * math.exp(-u * .5), head=60); s.flash = .5 * math.exp(-u * 5); s.exp = .72; hook(s, 'a', 'NEEDLE', 'hit Earth at light speed?', CYA, y=320, size=170)
def v_macro(s, u, d):
    s.sun = nrm([-.8, .35, .2]); s.body([1.5, -3.2, -4.5], 3.0, 0, facing(-60 + 2 * u, 25, [0, .3, 1]), night=1.5); s.cam([0, 0, 4], [0, -.2, 0], 50, roll=-3); j = 26 * u; s.over = needle((150 - j, 560 - j * 1.4), (910 + j * 1.5, 1330 + j * 2.0), 62, bright=1.25); cap(s, '1 GRAM', 'one ordinary sewing needle', STEEL, y=330)
def v_moon(s, u, d):
    s.sun = nrm([-.7, .4, .5]); s.body([-.55, -.35, 0], 1, 1, facing(10 + 3 * u, 5, [.2, 0, 1])); s.body([3.2, 4.2, -34], 2.3, 0, facing(-90, 15, [0, 0, 1])); s.cam([.3, .15 + .05 * u, 3.6], [.12, .22, 0], 52, roll=5); s.exp = 1.05
    q = s.proj(np.array([[1.9, -.6, 2.6], [3.2, 4.2, -34]]), W, H); A = np.array([q[0][0], q[1][0]]); B = np.array([q[0][1], q[1][1]]); k = clamp((u - .25) / 1.45); s.over = beam(A + (B - A) * max(0, k - .45), A + (B - A) * max(.02, k), 5 - 3.5 * k, head=30 - 20 * k) if u > .22 else None; cap(s, 'NO WARNING', 'Moon to Earth in 1.3 seconds', WHT, y=330, size=116)
def air(s, u, gain, size, el, col=(1, .97, .92), t0=.25):
    k = max(0., u - t0); g = size * (1 - math.exp(-k * 2.2)) * .9 + .001
    def sky(z): z.cam([0, 0, 0], [0, 0, 10], 60); z.C = (v3(0, 0, 0),) + s.C[1:]; c = nrm(el) * 10; z.set(starI=0, sunDisc=0); z.sun = nrm(-c); z.vol(c, [0, 1, 0], 1, len=g * 1.5, dens=2.6 / g, temp=1.9 * math.exp(-k * .22), t=k * 1.4, seed=3); z.vol(c - v3(0, g * .1, 0), [0, 1, 0], 0, r0=g * .8, len=g * 1.7, ang=.04, thick=g * .10, dens=1.6 / g, temp=1.5, t=k)
    return behind(sky, gain, col) if k > 0 else None
def v_city(s, u, d):
    k = max(0., u - .25); f = math.exp(-k * .8) if k > 0 else 0; s.sun = nrm([-.6, .30, .5]); el = v3(.03, .42, 1); s.set(ground=1, cityH=430, cloudCov=.40 if u < .25 else .25, hazeKm=15, sunI=3, red=.25 * (1 - math.exp(-k * 2))); s.light(el * 2000, [6 * f, 4.2 * f, 2.4 * f]); sh = shake(u, 3.0 * math.exp(-k) * (k > 0)); s.cam(v3(0, 260, 0) + sh, v3(0, 440, 800) + sh, 64); s.over = air(s, u, 1.5, 2.1, el); s.flash = 2.2 * math.exp(-k * 5) * (k > 0); num(s, 2 + 0, 190, 310, at=0.05); res(s, '9 HIROSHIMAS', 'one needle, still in the air', ORA, at=.75, size=118)
def v_sea(s, u, d):
    k = max(0., u - .2); f = math.exp(-k * .5) if k > 0 else 0; s.sun = nrm([-.9, .16, .35]); el = v3(0, .34, 1); s.set(ground=1, seaAmp=2.2, cloudCov=.42, hazeKm=30, red=.15 * (1 - math.exp(-k * 2))); s.light(el * 3000, [7 * f, 4.5 * f, 2.3 * f]); sh = shake(u, 1.6 * math.exp(-k) * (k > 0)); s.cam(v3(0, 60, 0) + sh, v3(0, 210, 800) + sh, 66); s.over = air(s, u, 1.6, 2.9, el, t0=.2); s.flash = 2.4 * math.exp(-k * 5) * (k > 0); num(s, 6, 170, 310, at=.05); res(s, '15 MEGATONS', 'the biggest US bomb ever tested', ORA, at=.75, size=118)
def v_dino(s, u, d):
    s.sun = nrm([-.65, .4, .65]); a = nrm([.12, .45, .88]); c = v3(0, -.55, 0); hp = c + a * 1.0; t = .05 + u * .32; s.body(c, 1, 0, facing(-88, 5, [0, .35, 1]), cloud=.85, burn=.12 * t, seed=3); s.set(sunDisc=0); s.heat(hp, .05 + .13 * t, .05, ring=.12 + .55 * t, ringw=.035, temp=1.6); s.vol(hp, a, 0, r0=.05 + .10 * t, len=.12 + .62 * t, ang=.75, thick=.035, dens=26 * math.exp(-t * .8), temp=1.7, t=t * 2); s.vol(hp, a, 1, len=.09 + .16 * t, dens=16, temp=1.75, t=t); s.light(hp + a * .3, [1.2, .6, .25]); ejecta(s, t + .05, 2200, 5, hp, a, .07, v=(.15, 1.1), ang=(.5, 1.3), size=.0045, heat=1.8, grav=.25)
    sh = shake(u, .012 * math.exp(-u)); s.cam(v3(-.35 + .08 * u, .85, 3.0 - .14 * u) + sh, v3(.0, .12, 0) + sh, 50, roll=-7); s.flash = 1.6 * math.exp(-u * 5); num(s, 20, 118, 330, per=11, at=.05); res(s, '1.5× CHICXULUB', 'more than the dinosaur killer', YEL, at=.7, size=104)
def v_wall(s, u, d):
    s.sun = nrm([.6, .25, .4]); s.set(ground=1, cityH=440, cloudCov=.5, frontZ=2300 - 620 * u, frontH=1700, frontT=1.45, hazeKm=15, red=.25); s.light([0, 600, 1500], [2.4, .95, .3]); sh = shake(u, 1.6 + u * 1.8); s.cam(v3(0, 330, 0) + sh, v3(-20, 420, 700) + sh, 62, roll=2); s.post = crowd([(420, 1800, 330, 0), (570, 1805, 340, 2)], [(0, 1800), (1080, 1800)]); cap(s, 'STILL 1 GRAM', 'speed is doing all of this', STEEL, size=112, y=330)
def v_boil(s, u, d):
    b = nrm([.45, .55, .55]); s.sun = nrm([-.7, .3, .55]); k = u / d; c = v3(0, -.15, 0); s.body(c, 1, 0, facing(-20 + 5 * u, 5, [0, .1, 1]), burn=.55 + .4 * k, cloud=1, night=0, melt=.06 + .16 * k, seed=5); s.heat(c + b, .35 + .35 * k, .4, ring=.9 + 1.2 * k, ringw=.12, temp=1.5)
    for j, a in enumerate(([.1, .3, 1], [-.7, .6, .4], [.8, -.3, .4])): s.vol(c, a, 1, len=1.22 + .20 * k + .04 * j, dens=.8, temp=.5, t=u + j, seed=j * 3)
    ejecta(s, .7 + u * .4, 2400, 5, c + b, b, .5, v=(.3, 1.6), ang=(.3, 1.3), size=.011, heat=1.5); s.cam([.3, .3, 4.9 - .2 * u], [0, .10, 0], 46, roll=5); s.exp = .9; num(s, 30, 112, 350, per=11, at=.05); res(s, 'THE OCEANS BOIL', 'enough energy to do it 17 times', ORA, at=.7, size=96)
def v_end(s, u, d):
    k = u / d; c = v3(0, -.1, 0); s.sun = nrm([-.7, .35, .6]); s.set(sdf=1, smk=.2, disp=.16 + .25 * k, sunDisc=0); s.body(c, .92 - .62 * k ** .8, 0, facing(10, 10, [0, 0, 1]), burn=1, cloud=0, night=0, melt=.9 + .5 * k, seed=2); s.heat(c, 1.6, .3, temp=1.3); s.vol(c, [0, 1, 0], 1, len=1.0 + 1.9 * k, dens=2.6 / (1 + 2 * k), temp=1.85 - .4 * k, t=u)
    for j, a in enumerate(([.3, .9, .3], [-.8, .4, .35], [.75, .5, -.2])): s.vol(c, a, 0, r0=.7 + 1.0 * k, len=.8 + 2.2 * k, ang=.05, thick=.14, dens=2.8, temp=1.6 - .4 * k, t=u, seed=j * 4)
    ejecta(s, .25 + u * .55, 4200, 6, c, [0, 1, 0], .7, v=(.4, 2.6), ang=(-1.5, 1.5), size=.024, heat=1.9, cool=.35); sh = shake(u, .06 * math.exp(-u * .7)); s.cam(v3(.3, .4, 6.6) + sh, v3(0, .35, 0) + sh, 46, roll=-5 + u); s.exp = .85; s.flash = 1.8 * math.exp(-u * 4); num(s, 38, 104, 360, per=11, at=.05); res(s, 'EARTH IS GONE', '2.8× the energy that holds it together', YEL, at=.8, size=108)
def v_inf(s, u, d):
    c = v3(0, 0, 0); s.sun = nrm([-.7, .35, .6]); s.vol(c, [0, 1, 0], 1, len=4.0 + .3 * u, dens=.10, temp=.85, t=u * .2, seed=8); ejecta(s, 2.0 + u * .16, 4600, 6, c, [0, 1, 0], .7, v=(.4, 2.6), ang=(-1.5, 1.5), size=.030, heat=1.3, cool=.42); s.cam([.3, .4, 8.4 - .5 * u], [0, .35, 0], 46, roll=2 * u); s.set(sunDisc=0); s.exp = 1.1
    j = u * 30; s.over = needle((330 - j, 1010 - j), (760 + j * .3, 1440 + j * .3), 34, bright=1.1 * ss(d - 2.3, d - 1.2, u)) if u > d - 2.3 else None; cap(s, '100%?', 'that would take infinite energy', CYA, y=330, size=190)
SHOTS = [('hook', 2.9, v_hook, [(0, 'boom', 1.5), (0, 'debris', .5, 2.8)]), ('macro', 2.4, v_macro, [(0, 'whoosh', .5), (0, 'wind', .4, 2.4)]), ('moon', 2.3, v_moon, [(.2, 'whoosh', 1.0, 1.4), (2.5, 'suck', .7, 1.2)]), ('city', 3.1, v_city, [(.25, 'boom', 1.4), (.4, 'roar', .9, 2.8)]), ('sea', 3.0, v_sea, [(.2, 'boom', 1.5), (.3, 'roar', 1., 2.9)]),
  ('dino', 3.2, v_dino, [(0, 'boom', 1.5), (.2, 'debris', .7, 3)]), ('wall', 2.6, v_wall, [(0, 'roar', 1.2, 2.8), (0, 'rumble', .8, 2.8)]), ('boil', 3.0, v_boil, [(0, 'hit', .9), (0, 'rumble', .9, 3), (3.0, 'riser', 1.1, 2.8)]), ('end', 3.6, v_end, [(0, 'boom', 1.7), (0, 'debris', .9, 3.6)]), ('inf', 3.4, v_inf, [(0, 'whoosh', .4), (3.4, 'riser', .7, 1.8)])]
MUSIC = dict(root=33, bpm=112, silence=[(22.1, 22.5)])
