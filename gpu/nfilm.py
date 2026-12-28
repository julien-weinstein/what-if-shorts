# Long-form #11 "What If a Tornado Caught Fire... and Kept Growing?": shots, cameras, narration cues. 1920x1080, 30 fps. Real time, except downtown (1.5 times faster) and the whole city (4 times), as nado.SLOW says.
# python3 gpu/nfilm.py  lists shots      python gpu/nfilm.py ROOT OUT f0,f1|a-b|thirds PCT SPP   renders
import sys, os, math, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../blender']
FPS = 30; V = lambda *a: np.array(a, float); sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1., max(0., x)))
def mv(e, g, fov, e2=None, g2=None, fov2=None, shake=0.): return dict(e=V(*e), g=V(*g), fov=fov, e2=V(*(e2 or e)), g2=V(*(g2 or g)), fov2=fov2 or fov, shake=shake)
S = [  # name, simulation, first frame, seconds, camera, narration, F on screen
 ('cold', 'metro', 430, 3.5, mv((-3000, -9500, 3000), (0, 0, 1700), 58, (-2600, -8800, 2700), (100, 0, 1700), shake=8.), [('cold', .7)], None),
 ('title', 'refinery', 250, 5.1, mv((-700, -2900, 40), (60, 300, 760), 58, (-560, -2650, 36), (110, 300, 730), shake=1.), [('title', .2)], None),
 ('f1', 'farm', 78, 3.3, mv((17, -25, 2.0), (-6, 4, 9), 66, (16, -23, 1.8), (-4, 4, 8), shake=.05), [('f1', .1)], 1),
 ('f1b', 'farm', 150, 4.0, mv((-30, -48, 5), (0, 8, 17), 62, (-27, -46, 4), (2, 8, 20), shake=.1), [], 1),
 ('f3', 'farm', 232, 3.2, mv((44, -76, 22), (-4, 14, 26), 58, (40, -72, 18), (6, 14, 28), shake=.15), [('f3', .1)], 3),
 ('gas', 'gas', 14, 2.6, mv((34, -40, 2.2), (-26, 20, 20), 68, (32, -38, 2.0), (-20, 20, 18), shake=.1), [('gas', .35)], 4),
 ('lit', 'gas', 74, 3.2, mv((30, -105, 5), (-10, 15, 34), 60, (26, -98, 4), (-4, 15, 36), shake=.3), [('lit', .1)], 4),
 ('f5', 'gas', 160, 2.4, mv((130, -170, 70), (-10, 50, 62), 56, (122, -162, 62), (0, 50, 66), shake=.3), [('f5', .1)], 5),
 ('f5b', 'gas', 225, 2.2, mv((-90, -125, 5), (10, 60, 70), 66, (-86, -120, 5), (24, 60, 74), shake=.4), [], 5),
 ('f6', 'suburb', 0, 3.3, mv((36, -66, 2.4), (-70, 80, 40), 68, (32, -63, 2.2), (-64, 80, 38), shake=.25), [('f6', .1)], 6),
 ('f6b', 'suburb', 60, 3.6, mv((90, -250, 95), (-30, 70, 50), 58, (75, -235, 85), (-20, 70, 60), shake=.4), [], 6),
 ('f6c', 'suburb', 165, 3.2, mv((-300, -1000, 12), (60, 60, 330), 62, (-250, -880, 10), (60, 60, 310), shake=.8), [], 6),
 ('f7', 'rail', 0, 3.4, mv((105, -52, 3), (-60, 60, 48), 66, (98, -48, 2.6), (-50, 60, 45), shake=.3), [('rail', .1)], 7),
 ('f7b', 'rail', 70, 3.7, mv((80, -350, 14), (0, 40, 125), 58, (70, -335, 12), (10, 40, 130), shake=.5), [('rail2', 2.2)], 7),
 ('f7c', 'rail', 160, 3.9, mv((900, -1300, 300), (100, 60, 330), 58, (780, -1130, 250), (100, 60, 320), shake=.8), [], 7),
 ('f8', 'refinery', 6, 3.2, mv((60, -760, 50), (0, 200, 240), 60, (50, -730, 46), (10, 200, 240), shake=.8), [('f8', .1)], 8),
 ('f8b', 'refinery', 44, 4.0, mv((210, -350, 14), (0, 120, 130), 64, (195, -335, 12), (10, 120, 140), shake=.9), [('f8b', .15)], 8),
 ('f9', 'refinery', 215, 3.2, mv((-1300, -1500, 1500), (150, 200, 250), 60, (-1150, -1330, 1300), (150, 200, 260), shake=1.), [], 9),
 ('f10', 'downtown', 0, 4.4, mv((-250, -1450, 90), (-60, 100, 420), 60, (-220, -1380, 80), (-40, 100, 400), shake=1.2), [('f10', .1)], 10),
 ('f10b', 'downtown', 72, 3.6, mv((420, -560, 20), (0, 80, 190), 66, (400, -540, 18), (10, 80, 185), shake=1.5), [('f10b', .1)], 10),
 ('f11', 'downtown', 150, 3.6, mv((-330, -800, 60), (40, 100, 260), 64, (-300, -760, 50), (60, 100, 280), shake=2.), [], 11),
 ('f11b', 'downtown', 262, 3.0, mv((1100, -2100, 900), (-100, 500, 500), 58, (1040, -2000, 840), (-60, 500, 540), shake=2.), [], 11),
 ('f12', 'metro', 0, 5.2, mv((-1500, -9800, 4300), (-600, 0, 1500), 58, (-1400, -9300, 4000), (-500, 0, 1500), shake=6.), [('f12', .1)], 12),
 ('f12b', 'metro', 140, 4.4, mv((2100, -4600, 420), (-500, 200, 1200), 62, (2000, -4400, 380), (-400, 200, 1250), shake=7.), [('city', .55)], 12),
 ('f12c', 'metro', 262, 4.0, mv((3300, -3700, 1400), (0, 200, 1300), 64, (3150, -3600, 1300), (100, 200, 1350), shake=8.), [], 12),
 ('f12d', 'metro', 385, 4.4, mv((-2900, -4500, 260), (100, 300, 1500), 68, (-2750, -4300, 230), (200, 300, 1600), shake=4.), [], 12),
 ('f12e', 'metro', 505, 5.0, mv((800, -11500, 2300), (500, 0, 2700), 62, (850, -12800, 2700), (500, 0, 3000), shake=6.), [], 12),
 ('space', 'space', 0, 7.6, None, [('space', .7), ('end', 3.5)], None),
]
SIMN = dict(farm=330, gas=330, suburb=360, rail=360, refinery=420, downtown=420, metro=660)
T0 = {}; t = 0.
for s in S: T0[s[0]] = t; t += round(s[3] * FPS) / FPS
TOTAL = t; FR = [(i, k) for i, s in enumerate(S) for k in range(round(s[3] * FPS))]; N = len(FR); ST = {s[0]: round(T0[s[0]] * FPS) for s in S}
def cam(n):
    i, k = FR[n]; s = S[i]; c = s[4]; u = k / (s[3] * FPS); u = .5 * u + .5 * sm(u); a = c['shake']; w = V(math.sin(k * .43) + .5 * math.sin(k * .97), 0, math.sin(k * .37 + 1) + .5 * math.sin(k * 1.1)) * a * .5
    return c['e'] * (1 - u) + c['e2'] * u, c['g'] * (1 - u) + c['g2'] * u + w, c['fov'] * (1 - u) + c['fov2'] * u
if __name__ == '__main__' and len(sys.argv) < 3:
    import json; print(N, 'frames', round(TOTAL, 1), 's'); D = {}; end = -1
    try: D = {q['scene']: q['end'] - q['start'] for q in json.load(open(HERE + '/../long/firenado/timing.json'))[0]['scenes']}
    except OSError: pass
    for s in S:
        e = s[2] + round(s[3] * FPS); print(f'{T0[s[0]]:6.1f} {ST[s[0]]:5d} {s[0]:6s} {s[1]:9s} {s[2]}..{e}', 'TOO LONG' if s[1] in SIMN and e > SIMN[s[1]] - 1 else '', end=' ')
        for i, o in s[5]: a = T0[s[0]] + o; print(f'| {i} {a:.1f}-{a + D.get(i, 0):.1f}', 'OVERLAPS' if a < end + .15 else '', end=''); end = a + D.get(i, 0)
        print()
elif __name__ == '__main__':
    import bpy, time; from bkit import *; from bview import start; import nview, nspace; ROOT, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); cur = None; vn = int(os.environ.get('VN', 300))
    L = [ST[s[0]] + int(x * (round(s[3] * FPS) - 1)) for s in S for x in (.1, .9)] if fr.startswith('ends') else list(range(0, N, int(fr[5:]))) if fr.startswith('every') else [int(x) for x in fr.split(',')] if ',' in fr or fr.isdigit() else list(range(*map(int, fr.split('-'))))
    if os.environ.get('PART'): a, b = map(int, os.environ['PART'].split('/')); L = L[a * len(L) // b:(a + 1) * len(L) // b]
    for n in L:
        p = f'{out}/{n:05d}.jpg'
        if os.path.exists(p): continue
        i, k = FR[n]; s = S[i]; t0 = time.time(); f = s[2] + k
        if s[1] != cur: cur = s[1]; sc, co = start(pct, spp); sc.cycles.volume_biased = True; X = nspace.Space() if cur == 'space' else nview.Scene(ROOT, cur)
        if cur == 'space': X.frame(f)
        else: X.eye = cam(n)[0]; X.frame(f, vn)
        t1 = time.time()
        for j in (0, 1): aim(co, nspace.CAM((f + j) / 30) if cur == 'space' else X.cam(*cam(min(n + j, N - 1) if FR[min(n + j, N - 1)][0] == i else n)), 1 + j)
        sc.frame_set(1); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', n, s[0], f, round(t1 - t0, 1), round(time.time() - t1, 1), flush=True)
