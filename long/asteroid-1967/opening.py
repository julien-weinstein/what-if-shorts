"""Long-form #7, first 30 seconds (preview without narration).   WH=1920x1080 python3 cine/cine.py long/asteroid-1967/opening.py stills|render
Earth radius = 1 (6,371 km). Impact point: 32 N, 58 W, east of Bermuda. Fireball and splash curtain ~100-300 km high; the heat ring is the shock in the air."""
from kit3d import *
LON, LAT = -58, 32; UPW = nrm([0, .62, .78])   # where the impact point sits, seen from the centre of the Earth
SUNV = nrm([-.75, .55, .30])
def earth(s, spin=0.): s.body([0, 0, 0], 1, 0, facing(LON + spin, LAT, UPW), cloud=.8)
def blast(s, t):   # t = seconds of film after the hit (sped up)
    k = 1 - math.exp(-t * .55); r = .010 + .022 * k; s.heat(UPW, r, .012, ring=r + .035 + .055 * t, ringw=.010, temp=1.7 - .25 * k)
    s.vol(UPW * 1.0, UPW, 0, r0=r, len=.02 + .11 * k, ang=.95, thick=.008 + .012 * k, dens=26 * math.exp(-t * .10), temp=1.35 - .35 * k, t=t); s.vol(UPW, UPW, 1, len=.018 + .05 * k, dens=9 * math.exp(-t * .35), temp=1.7, t=t)
    s.light(UPW * 1.10, [.05, .024, .009]); ejecta(s, t * .5 + .02, 6000, 5, UPW, UPW, r, v=(.02, .17), ang=(.5, 1.25), size=.00022, heat=1.6, grav=.03)
def rock(s, p, r, n=0): s.rocks.append((np.array([p], float), r, .05, 1.))
def date(s, a, b=None, at=0., out=99): s.text([(a, 1, WHT)] + ([(b, .42, YEL)] if b else []), 150, 84, WHT, at, out)
def say(s, a, b, x): s.text([(x, 1, WHT)], 985, 50, WHT, max(a, .001), b)
def cam_o(s, u, a=0.): e = nrm(np.cross([0, 1, 0], UPW)); n = np.cross(UPW, e); s.cam(UPW * 1.17 - n * (.42 - .012 * u) + e * (.10 + .01 * u), UPW * 1.045 + n * .02, 46, roll=-6 + a, up=UPW)
def v_hit(s, u, d):
    s.sun = SUNV; earth(s); blast(s, .55 + u * .9); cam_o(s, u); s.flash = .5 * math.exp(-u * 4); s.exp = 1.05; s.text([('What if an asteroid was coming...', .6, WHT), ('AND ALL WE HAD WAS 1967?', 1, YEL)], 190, 104, YEL, 0, 4.6); say(s, .3, 3.0, 'The ocean east of Bermuda is gone.'); say(s, 3.0, 99, 'For a few seconds, you can see the bottom.')
def v_wave(s, u, d):
    s.sun = nrm([.65, .30, -.35]); s.set(ground=1, seaAmp=5, cloudCov=.55, tsuZ=1500 - 150 * u, tsuH=430, tsuW=380, hazeKm=16); sh = shake(u, 3); s.cam(v3(0, 60, -60) + sh, v3(20, 175 + u * 9, 700) + sh, 60, roll=2); s.exp = 1.05
    s.text([('500,000 MEGATONS', 1, YEL)], 170, 130, YEL, .4); say(s, .2, 2.4, 'Half a million megatons.'); say(s, 2.4, 99, 'Ten thousand times the biggest bomb ever set off.')
def v_rewind(s, u, d):
    T = 3.2; q = 2.9 * (1 - ss(0, 1, u / T)) if u < T else 0; s.sun = SUNV; earth(s); cam_o(s, 4.5 - u, 0); s.exp = 1.05
    if u < T: blast(s, q + .02)
    else: rock(s, UPW * (1 + (u - T) ** 1.6 * .10) + nrm([.35, .2, .3]) * .02 * (u - T), .0032)
    date(s, 'JUNE 19, 1968', None, .5); say(s, .3, 3.4, 'This is what happens on June 19, 1968...'); say(s, 3.4, 99, '...if you get your homework wrong.')
def still(name): # frames made by sets.py
    import cv2 as c; R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/out/a67/' + name
    def f(img, u, d): im = c.imread(f'{R}/{min(int(round(u * 30)), len(os.listdir(R)) - 1):04d}.jpg')[..., ::-1]; im = c.resize(im, (img.shape[1], img.shape[0]), interpolation=c.INTER_LANCZOS4); return np.ascontiguousarray(im)
    return f
def v_class(s, u, d):
    s.cam([0, 0, 5], [0, 0, 0]); s.set(starI=0); s.post = still('class'); s.text([('1967', 1, WHT)], 90, 78, WHT, .2, 2.4)
    for a, b, x in ((.2, 2.5, "It's 1967. You're a student at MIT."), (2.5, 4.0, "It's over a kilometer wide."), (4.0, 6.2, 'It weighs more than four billion tons.'), (6.2, 99, "And he tells you it's going to hit the Earth.")): say(s, a, b, x)
def v_rock(s, u, d): s.cam([0, 0, 5], [0, 0, 0]); s.set(starI=0); s.post = still('rock'); say(s, .2, 2.6, 'The class was real. The asteroid is real.'); say(s, 2.6, 99, 'Its name is Icarus.')
SHOTS = [('hit', 5.0, v_hit, [(0, 'boom', 1.5), (.2, 'debris', .7, 4)]), ('wave', 5.6, v_wave, [(0, 'hit', .8), (0, 'roar', 1.2, 5.6)]), ('rewind', 6.4, v_rewind, [(3.3, 'suck', 1., 3), (3.4, 'whoosh', .7)]), ('class', 10.6, v_class, [(8.6, 'hit', .5)]), ('rock', 5.0, v_rock, [(0, 'boom', .7), (0, 'rumble', .7, 5)])]
MUSIC = dict(root=31, bpm=92, silence=[(16.7, 17.3)])
