# Long-form #9 "What If a Bullet Kept Getting 10 Times Bigger?": shots, cameras, narration cues. 1920x1080, 30 fps. Each simulation plays at ONE speed throughout.
# python3 gpu/bfilm.py  lists shots and events      python gpu/bfilm.py SIMROOT OUT f0,f1|K/N|a-b PCT SPP   renders frames of the film
import sys, os, math, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../blender']
FPS = 30; V = lambda *a: np.array(a, float); sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1., max(0., x)))
def mv(e, g, fov, e2=None, g2=None, fov2=None, hit=None, amp=0., follow=0.): return dict(e=V(*e), g=V(*g), fov=fov, e2=V(*(e2 or e)), g2=V(*(g2 or g)), fov2=fov2 or fov, hit=hit, amp=amp, follow=follow)
# name, simulation, first simulation frame (below 0 = waiting for the bullet), seconds, camera, narration line(s) [(id, seconds into the shot)]
S = [
 ('cold', 'city', 48, 3.6, mv((-330, -420, 250), (330, 0, 60), 58, (-180, -400, 240), (520, 0, 70)), [('cold', .3)]),
 ('title', 'brick', -134, 4.3, mv((-.34, -.40, .19), (.05, 0, .035), 38, (-.25, -.33, .15), (.05, 0, .035)), [('title', .25)]),
 ('brick', 'brick', -5, 4.6, mv((-.25, -.33, .15), (.05, 0, .035), 38, (-.22, -.33, .17), (.06, 0, .05), hit=1, amp=.004), [('brick', .7)]),
 ('bricks', 'bricks', -20, 5.4, mv((-.35, -.75, .40), (.42, 0, .03), 46, (-.05, -.70, .36), (.50, 0, .05), hit=1, amp=.006), [('bricks', .15)]),
 ('bunker', 'bunker', -84, 5.4, mv((-3.0, -3.5, 1.9), (.3, 0, .95), 48, (-2.2, -3.1, 1.7), (.3, 0, .98), hit=2, amp=.05), [('ten1', .15)]),
 ('bunker2', 'bunker', 2, 4.0, mv((4.6, -2.7, 1.9), (.8, 0, .95), 50, (4.1, -2.9, 1.7), (.9, 0, .9)), [('metre', 1.0)]),
 ('house', 'housea', -70, 6.2, mv((-12.5, -17, 4.2), (4, 0, 3.3), 54, (-11, -15, 3.6), (4, 0, 3.6), hit=1, amp=.16), [('ten2', .2)]),
 ('house2', 'housea', 45, 6.6, mv((23, -18, 6.6), (4, 0, 3.0), 48, (24, -22, 10.5), (4, 0, 2.0)), [('house', .4)]),
 ('temple', 'temple', -30, 6.2, mv((-15, -22, 4.6), (12, 4, 5.4), 54, (-13, -20, 4.2), (13, 4, 5.4), hit=1, amp=.2), [('temple', 2.2)]),
 ('temple2', 'temple', 60, 5.8, mv((44, -34, 15), (14, 5, 4.5), 50, (40, -39, 21), (14, 5, 2.5)), []),
 ('street', 'street', -18, 6.0, mv((-15, -25, 8.2), (24, 2, 2.4), 56, (-10, -24, 8.4), (27, 2, 2.6), hit=1, amp=.2), [('street', .1)]),
 ('street2', 'street', 120, 6.8, mv((80, -30, 15), (26, 0, 2.5), 48, (74, -32, 17), (26, 0, 1.6)), []),
 ('tower', 'towera', -60, 5.8, mv((-125, -165, 96), (18, 0, 118), 50, (-105, -150, 92), (18, 0, 120), hit=3, amp=1.4), [('ten3', .2)]),
 ('tower2', 'towera', 118, 11.8, mv((-250, -330, 215), (30, 0, 118), 50, (-215, -300, 225), (34, 0, 80)), [('tower', .5)]),
 ('towers', 'towers', -12, 6.4, mv((-190, -260, 175), (190, 0, 96), 58, (-150, -250, 180), (205, 0, 92), hit=3, amp=1.4), [('six', .05)]),
 ('towers2', 'towers', 180, 6.6, mv((700, -260, 190), (220, 0, 70), 54, (660, -290, 205), (220, 0, 50)), [('ninety', .4)]),
 ('pyr', 'pyramid', -105, 7.0, mv((-285, -365, 70), (5, 0, 66), 48, (-265, -345, 64), (15, 0, 72), hit=5, amp=1.6), [('stop', .2)]),
 ('pyr2', 'pyramid', 110, 7.6, mv((370, -330, 125), (25, 0, 68), 48, (330, -350, 150), (10, 0, 62)), [('stands', 1.0)]),
 ('city', 'city', 0, 9.4, mv((-470, -620, 330), (330, 0, 30), 60, (-330, -600, 390), (560, 20, 20), hit=62, amp=7.), [('ten4', .3)]),
 ('city2', 'city', 50, 6.0, mv((1330, -430, 150), (560, 0, 90), 56, (1350, -400, 140), (900, 0, 70), hit=80, amp=2.), [('energy', .3)]),
 ('city3', 'city', 130, 5.8, mv((1900, -900, 620), (640, 0, 20), 54, (1800, -960, 700), (640, 0, 20)), []),
 ('again', 'pyramid2', -45, 5.4, mv((-330, -420, 70), (0, 0, 60), 54, (-300, -390, 66), (60, 0, 95), hit=12, amp=5.), [('remember', .3)]),
 ('again2', 'pyramid2', 60, 7.4, mv((980, -860, 330), (170, 0, 110), 52, (900, -980, 470), (170, 0, 60)), []),
 ('ever', 'everesta', -36, 6.0, mv((-3700, -7000, 7500), (400, 0, 7950), 50, (-3300, -6700, 7450), (500, 0, 8000)), [('ten5', .2)]),
 ('ever2', 'everesta', 118, 7.4, mv((-2800, -5200, 8000), (300, 0, 8000), 56, (-2500, -5100, 8100), (500, 0, 8100), hit=128, amp=26.), [('bomb', 1.4)]),
 ('ever3', 'everesta', 175, 5.8, mv((7600, -6200, 9300), (600, 0, 8100), 48, (7300, -6500, 9500), (600, 0, 8200)), [('ever', .3)]),
 ('end', 'giant', 95, 5.6, mv((-2500, -8200, 7300), (4060, -3620, 8700), 62), [('end', .6)]),
]
SP = dict(brick=300, bricks=160, bunker=60, housea=5, street=5, temple=6, towera=2.5, towers=2, pyramid=3, city=3, pyramid2=2, everesta=1 / 1.5, giant=.5)      # times slower than life
T0 = {}; t = 0.
for s in S: T0[s[0]] = t; t += round(s[3] * FPS) / FPS
TOTAL = t; FR = [(i, k) for i, s in enumerate(S) for k in range(round(s[3] * FPS))]; N = len(FR)
HITS = [('cold', 0, 'whole blocks go'), ('brick', 0, 'one brick'), ('bricks', 0, 'three bricks'), ('bunker', 0, 'a metre of concrete'), ('house', 0, 'a house comes down'), ('temple', 0, 'a temple'), ('street', 0, 'four houses'), ('tower', 0, 'a skyscraper is cut and falls'), ('towers', 0, 'six skyscrapers'), ('pyr', 2, 'the pyramid holds'), ('city', 22, 'downtown'), ('city2', 60, 'the same from the street'), ('again', 20, 'the pyramid is gone'), ('ever2', 128, 'Everest')]
def when(shot, simf): i = [s[0] for s in S].index(shot); return T0[shot] + max(0, simf - S[i][2]) / FPS
def cam(n):
    i, k = FR[n]; s = S[i]; c = s[4]; u = sm(k / (s[3] * FPS)); e = c['e'] * (1 - u) + c['e2'] * u; g = c['g'] * (1 - u) + c['g2'] * u; d = s[2] + k - (c['hit'] if c['hit'] is not None else 1e9)
    if d >= 0: a = c['amp'] * math.exp(-d / 11.); w = V(math.sin(d * 1.9), math.sin(d * 2.3 + 1), math.sin(d * 2.9 + 2)) * a; e = e + w * .5; g = g + w
    return dict(eye=e, tgt=g, fov=c['fov'] * (1 - u) + c['fov2'] * u)
if __name__ == '__main__' and len(sys.argv) < 3:
    print(N, 'frames', round(TOTAL, 1), 's'); [print(f'{T0[s[0]]:6.1f}  {round(T0[s[0]] * FPS):5d}  {s[0]:8s} {s[1]:9s} sim {s[2]}..{s[2] + round(s[3] * FPS)}') for s in S]; p = 0
    for a, f, w in HITS: x = when(a, f); print(f'  event {x:6.1f} s  (+{x - p:.1f})  {w}'); p = x
elif __name__ == '__main__':
    import bpy, time; from bkit import *; from bview import *; ROOT, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); L = [int(x) for x in fr.split(',')] if ',' in fr or fr.isdigit() else list(range(*[int(x) for x in fr.split('-')])) if '-' in fr else [n for n in range(N) if n % int(fr.split('/')[1]) == int(fr.split('/')[0])]; cur = None
    for n in L:
        p = f'{out}/{n:05d}.jpg'
        if os.path.exists(p): continue
        i, k = FR[n]; s = S[i]; t0 = time.time()
        if s[1] != cur:
            cur = s[1]; sc, co = start(pct, spp); K = SETS[cur](); P = Piece(f'{ROOT}/{cur}', K['sc'], K['dust'], K.get('vx', 1.)) if cur != 'giant' else Giant(); K.get('haze') and haze(K['haze']); K.get('dem') and hasattr(P, 'slope') and P.slope(K['dem']); last = None
        f = s[2] + k
        if f != last: P.frame(f); last = f
        for j in (0, 1): m = min(n + j, N - 1); m = n if FR[m][0] != i else m; aim(co, cam(m), 1 + j)
        sc.frame_set(1); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', n, s[0], f, round(time.time() - t0, 1), flush=True)
