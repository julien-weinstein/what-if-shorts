# Short #198 "How fast must a cargo ship go to cause a tsunami?": shots and cameras. 1080x1920, 30 fps.   python3 gpu/spfilm.py lists the shots      python gpu/spfilm.py ROOT OUT f0,f1|a-b|everyK PCT SPP
import sys, os, math, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../blender']
FPS = 30; V = lambda *a: np.array(a, float); sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1., max(0., x)))
def st(e, g, fov, e2=None, g2=None, sh=0.): return dict(e=V(*e), g=V(*g), fov=fov, e2=V(*(e2 or e)), g2=V(*(g2 or g)), sh=sh)
S = [      # name, place, first simulation frame, simulation frames per film frame, seconds, camera
 ('cold', 'mega', 40, 1, 1.9, st((1500, -760, 700), (200, 0, 190), 58, (1440, -730, 670), (190, 0, 200), sh=2.)),
 ('a1', 'pier', 22, 1, 2.6, st((-165, -245, 66), (-38, 0, 40), 52, (-140, -215, 58), (-18, 0, 42))),
 ('a2', 'pier', 100, 1, 2.4, st((95, -150, 52), (4, -2, 44), 54, (90, -140, 50), (8, 0, 42), sh=.3)),
 ('b1', 'bridge', 12, 1, 2.1, st((-190, -235, 34), (0, 0, 80), 62, (-165, -215, 34), (6, 0, 80), sh=.4)),
 ('b2', 'bridge', 66, 1, 1.9, st((130, -170, 44), (6, 0, 60), 62, (135, -160, 44), (20, 0, 52), sh=.6)),
 ('c1', 'city', 16, 1, 2.6, st((190, -350, 150), (0, 0, 20), 58, (430, -350, 150), (290, 0, 25), sh=1.)),
 ('c2', 'city', 84, 1, 2.6, st((740, -300, 180), (390, 0, 40), 52, (820, -290, 170), (560, 0, 45), sh=1.4)),
 ('h1', 'harbour', 0, 1, 2.6, st((720, -420, 230), (340, 0, 60), 58, (740, -430, 235), (370, 0, 75), sh=1.8)),
 ('h2', 'harbour', 78, 1, 1.8, st((-60, -520, 150), (330, 0, 60), 60, (-40, -500, 150), (400, 0, 60), sh=1.)),
 ('m1', 'mega', 2, 1, 2.4, st((560, -330, 190), (-60, 0, 240), 70, (572, -338, 190), (-50, 0, 255), sh=1.)),
 ('m2', 'mega', 92, 1, 2.6, st((1440, -730, 660), (190, 0, 190), 58, (1330, -680, 600), (190, 0, 190), sh=1.6)),
 ('m3', 'mega', 196, 1, 3.6, st((900, -600, 330), (-150, 0, 170), 62, (830, -550, 300), (-60, 0, 130), sh=1.8)),
]
T0 = {}; t = 0.
for s in S: T0[s[0]] = t; t += round(s[4] * FPS) / FPS
TOTAL = t; FR = [(i, k) for i, s in enumerate(S) for k in range(round(s[4] * FPS))]; N = len(FR); sf = lambda n: S[FR[n][0]][2] + S[FR[n][0]][3] * FR[n][1]
def frames(a):
    if a.startswith('every'): return list(range(0, N, int(a[5:])))
    if a == 'ends': return [round(T0[s[0]] * FPS) + int(k * (round(s[4] * FPS) - 1)) for s in S for k in (0, .5, 1)]
    return [int(x) for x in a.split(',')] if ',' in a or a.isdigit() else list(range(*[int(x) for x in a.split('-')]))
def cam(n):
    i, k = FR[n]; c = S[i][5]; u = k / max(1, round(S[i][4] * FPS) - 1); t = k / FPS; w = V(math.sin(9 * t) + .6 * math.sin(17.3 * t + 1), .5 * math.sin(11 * t + 2), math.sin(13 * t + .5) + .5 * math.sin(23 * t)) * c['sh'] * .35
    return dict(eye=tuple(c['e'] + (c['e2'] - c['e']) * u + w), tgt=tuple(c['g'] + (c['g2'] - c['g']) * u + w * .4), fov=c['fov'])
if __name__ == '__main__' and len(sys.argv) < 3: print(N, 'frames', round(TOTAL, 1), 's'); [print(f'{T0[s[0]]:6.1f} {round(T0[s[0]] * FPS):5d}  {s[0]:5s} {s[1]:8s} {s[2]}..{s[2] + s[3] * round(s[4] * FPS) - 1}') for s in S]
elif __name__ == '__main__':
    import time, bpy; from sview import *; ROOT, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); cur = None
    for n in sorted(frames(fr), key=lambda n: ([s[1] for s in S].index(S[FR[n][0]][1]), n)):
        p = f'{out}/{n:05d}.jpg'; k = S[FR[n][0]][1]
        if os.path.exists(p): continue
        if k != cur: bpy.ops.wm.read_factory_settings(use_empty=True); sc, co = start(pct, spp); C = Scene(ROOT, k); cur = k
        t0 = time.time(); c, d = cam(n), cam(min(n + 1, N - 1) if FR[min(n + 1, N - 1)][0] == FR[n][0] else n); C.eye = np.array(c['eye']); C.frame(min(sf(n), len([1 for q in os.listdir(C.d) if q[:4].isdigit()]) - 2)); t1 = time.time(); aim(co, c, 1); aim(co, d, 2); sc.frame_set(1); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', n, 'set', round(t1 - t0, 1), 'draw', round(time.time() - t1, 1), flush=True)
