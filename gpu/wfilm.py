# Long-form #10 "What If the Wind Kept Doubling?": shots, cameras, narration cues. 1920x1080, 30 fps, everything in real time (seen from space: 900 and 600 times faster).
# python3 gpu/wfilm.py  lists shots      python gpu/wfilm.py ROOT OUT f0,f1|a-b|thirds PCT SPP   renders
import sys, os, math, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../blender']
FPS = 30; V = lambda *a: np.array(a, float); sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1., max(0., x)))
def mv(e, g, fov, e2=None, g2=None, fov2=None, shake=0.): return dict(e=V(*e), g=V(*g), fov=fov, e2=V(*(e2 or e)), g2=V(*(g2 or g)), fov2=fov2 or fov, shake=shake)
HS = ((-13, -20, 3.4), (1, -1, 2.6), 60)
S = [  # name, simulation, first frame, seconds, camera, narration
 ('cold', 'city6400', 15, 4.4, mv((-620, -330, 90), (100, 0, 85), 56, (-560, -300, 70), (120, 10, 95), shake=1.), [('cold', .3)]),
 ('title', 'yard50', 0, 4.2, mv((-15, -23, 4.2), (1, -1, 2.6), 58, HS[0], HS[1]), [('title', .85)]),
 ('w50', 'yard50', 100, 4.2, mv((-7.6, -8.7, 1.25), (-1, -6.1, .75), 60, (-6.8, -8.7, 1.15), (0, -6.2, .7)), [('w50', .2)]),
 ('w100', 'yard100', -22, 5.0, mv(*HS, (-11, -18, 3.0), (1, -1, 2.4), shake=.01), [('w100', .1)]),
 ('w200', 'yard200', -20, 4.3, mv((-12, -19, 3.0), (1, -1, 2.5), 60, (-10, -17.5, 2.6), (1.5, -1, 2.4), shake=.03), [('w200', .1)]),
 ('w200b', 'yard200', 60, 4.6, mv((-40, -52, 20), (6, -6, 0), 50, (-34, -47, 17), (6, -6, 0), shake=.08), []),
 ('w400', 'yard400', -30, 4.3, mv((-14, -21, 3.4), (1, -1, 3.2), 62, (-15, -22, 3.6), (2, -1, 3.6), shake=.07), [('w400', .1)]),
 ('street', 'yard400', 0, 4.27, mv((-44, -58, 26), (6, -4, 0), 55, (-40, -56, 30), (12, 0, 0), shake=.25), [('street', 2.1)]),
 ('w800', 'tower800', -20, 4.5, mv((-430, -380, 45), (60, 0, 75), 50, (-390, -350, 40), (60, 0, 78), shake=.5), [('w800', .3)]),
 ('glass', 'tower800', 50, 6.3, mv((-250, -190, 24), (10, 10, 70), 58, (-290, -220, 30), (30, 10, 48), shake=.5), [('glass', .4)]),
 ('w1600', 'city1600', -15, 4.1, mv((-640, -520, 220), (120, 0, 60), 50, (-600, -490, 200), (120, 0, 60), shake=1.), [('w1600', .1)]),
 ('w1600b', 'city1600', 30, 3.9, mv((-430, -120, 30), (120, 20, 95), 62, (-450, -130, 34), (130, 20, 90), shake=1.), []),
 ('w3200', 'eiffel3200', -58, 5.2, mv((-190, -430, 40), (50, 0, 140), 62, (-150, -420, 36), (170, 0, 130), shake=.4), [('w3200', .2)]),
 ('w3200b', 'eiffel3200', -30, 3.8, mv((-100, -150, 6), (0, 0, 130), 82, (-105, -155, 6), (90, 0, 115), shake=.6), [('iron', 1.35)]),
 ('w3200c', 'eiffel3200', -16, 3.1, mv((330, -260, 150), (20, 0, 150), 62, (350, -300, 150), (210, 0, 140), shake=.6), []),
 ('w6400', 'city6400', 0, 4.9, mv((-640, -520, 260), (120, 0, 60), 52, (-600, -500, 240), (140, 0, 70), shake=1.2), [('w6400', .1)]),
 ('w6400b', 'city6400', 6, 4.6, mv((-470, 330, 40), (90, 40, 100), 62, (-500, 350, 50), (120, 40, 100), shake=1.2), []),
 ('pyr', 'pyramid6400', -30, 7.0, mv((-330, -430, 60), (20, 0, 60), 52, (-300, -400, 50), (20, 0, 62), shake=.5), [('pyr', .3)]),
 ('tip', 'pyramid6400', 180, 4.8, mv((-120, -300, 120), (15, 0, 112), 44, (-90, -290, 125), (25, 0, 112), shake=.5), [('tip', .5)]),
 ('w12800', 'pyramid12800', -8, 5.0, mv((-340, -430, 60), (20, 0, 62), 54, (-330, -420, 50), (20, 0, 66), shake=1.), [('w12800', .4)]),
 ('peel', 'pyramid12800', 170, 5.0, mv((250, -330, 90), (30, 0, 60), 52, (230, -350, 95), (30, 0, 56), shake=1.), [('peel', .5)]),
 ('peel2', 'pyramid12800', 480, 3.9, mv((-300, -400, 90), (30, 0, 40), 48, (-290, -390, 95), (30, 0, 40), shake=1.), []),
 ('w25600', 'pyramid25600', -4, 6.4, mv((-360, -470, 70), (20, 0, 60), 56, (-340, -450, 90), (40, 0, 50), shake=1.6), [('w25600', .2)]),
 ('orbit', 'orbit:near', 0, 5.2, None, [('orbit', .6)]),
 ('w51200', 'orbit:leave', 0, 7.4, None, [('w51200', .3)]),
 ('leave', 'orbit:leave', 222, 5.0, None, [('leave', .2)]),
 ('end', 'orbit:bare', 0, 5.0, None, [('end', .9)]),
]
SIMN = dict(yard50=230, yard100=130, yard200=200, yard400=130, tower800=270, city1600=150, eiffel3200=120, city6400=150, pyramid6400=420, pyramid12800=600, pyramid25600=300)
T0 = {}; t = 0.
for s in S: T0[s[0]] = t; t += round(s[3] * FPS) / FPS
TOTAL = t; FR = [(i, k) for i, s in enumerate(S) for k in range(round(s[3] * FPS))]; N = len(FR); ST = {s[0]: round(T0[s[0]] * FPS) for s in S}
def cam(n):
    i, k = FR[n]; s = S[i]; c = s[4]; u = k / (s[3] * FPS); u = .5 * u + .5 * sm(u); a = c['shake'] * min(1., max(0., (s[2] + k) / 15.)); w = V(math.sin(k * .83) + .5 * math.sin(k * 1.9), 0, math.sin(k * .71 + 1) + .5 * math.sin(k * 2.2)) * a * .5
    return dict(eye=c['e'] * (1 - u) + c['e2'] * u, tgt=c['g'] * (1 - u) + c['g2'] * u + w, fov=c['fov'] * (1 - u) + c['fov2'] * u)
if __name__ == '__main__' and len(sys.argv) < 3:
    print(N, 'frames', round(TOTAL, 1), 's')
    for s in S: e = s[2] + round(s[3] * FPS); print(f'{T0[s[0]]:6.1f} {ST[s[0]]:5d} {s[0]:8s} {s[1]:14s} {s[2]}..{e}', 'TOO LONG' if s[1] in SIMN and e > SIMN[s[1]] - 1 else '')
elif __name__ == '__main__':
    import bpy, time; from bkit import *; from bview import start; import wview, worb; ROOT, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); cur = None
    L = [ST[s[0]] + int(x * (round(s[3] * FPS) - 1)) for s in S for x in (.12, .5, .97)] if fr.startswith('thirds') else [int(x) for x in fr.split(',')] if ',' in fr or fr.isdigit() else list(range(*map(int, fr.split('-'))))
    if ':' in fr: a, b = map(int, fr.split(':')[1].split('/')); L = L[a * len(L) // b:(a + 1) * len(L) // b]
    for n in L:
        p = f'{out}/{n:05d}.jpg'
        if os.path.exists(p): continue
        i, k = FR[n]; s = S[i]; t0 = time.time()
        if s[1] != cur:
            cur = s[1]; sc, co = start(pct, spp); orb = cur.startswith('orbit'); m = next(j for j, ch in enumerate(cur) if ch.isdigit()) if not orb else 0
            if orb: sc.view_settings.look = 'AgX - Medium High Contrast'; sc.cycles.volume_step_rate = .15; X = worb.Orbit(cur[6:])
            else: X = wview.Scene(ROOT, cur[:m], int(cur[m:]))
        f = s[2] + k; X.frame(max(0, f))
        for j in (0, 1): aim(co, worb.CAM[cur[6:]]((f + j) / 30) if orb else cam(min(n + j, N - 1) if FR[min(n + j, N - 1)][0] == i else n), 1 + j)
        sc.frame_set(1); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', n, s[0], f, round(time.time() - t0, 1), flush=True)
