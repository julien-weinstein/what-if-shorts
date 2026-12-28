# Short #196 "How big can a Coke + Mentos rocket get?": shots and cameras. 1080x1920, 30 fps, everything in real time.
# python3 gpu/cfilm.py  lists the shots      python gpu/cfilm.py ROOT OUT f0,f1|K/N|a-b PCT SPP   renders frames of the film
import sys, os, math, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../blender']
FPS = 30; V = lambda *a: np.array(a, float); sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1., max(0., x)))
def st(e, g, fov, e2=None, g2=None, fol=0., cap=1e9, hit=None, amp=0.): return dict(k='st', e=V(*e), g=V(*g), fov=fov, e2=V(*(e2 or e)), g2=V(*(g2 or g)), fol=fol, cap=cap, hit=hit, amp=amp)      # stands (or drifts), may look after the bottle
def tr(o, fov, o2=None, dz=0.): return dict(k='tr', o=V(*o), o2=V(*(o2 or o)), fov=fov, dz=dz)      # flies along with it
S = [      # name, scene, first simulation frame, seconds, camera
 ('s1', 'small', 13, .6, st((-.8, -1.3, .26), (0, 0, .47), 52, (-.85, -1.4, .26), fol=1., cap=14.)),
 ('s2', 'small', 33, 2.2, dict(k='top', e=V(-5.35, 2.45, 28.95), fov=52)),
 ('p1', 'person', 6, 1.3, st((-3.4, -5.6, .9), (0, 0, 1.7), 54, (-3.5, -5.8, .9), fol=.75, cap=14.)),
 ('p2', 'person', 38, 3.2, tr((-3.4, -4.6, 3.0), 58, (-2.2, -4.8, 3.6))),
 ('b1', 'big', 8, 3.0, st((-4.6, -9.5, 1.2), (.6, 0, 2.6), 60, (-3.2, -10, 1.3), (.6, 0, 2.6), fol=.85)),
 ('b2', 'big', 98, 2.3, st((15.5, -9.5, 1.8), (23.4, -1, 2.1), 56, (16.5, -9., 1.7), (24, -1, 1.5), hit=118, amp=.12)),
 ('t1', 'stadium', 0, 2.7, st((-70, -640, 235), (0, 0, 150), 52, (-60, -600, 220), (0, 0, 150))),
 ('t2', 'stadium', 12, 1.5, st((-20, -118, 60), (0, 0, 42), 80, (-18, -118, 64), (0, 0, 40))),
 ('t3', 'stadium', 185, 2.1, st((250, -500, 240), (0, 0, 135), 56, (240, -480, 232), (0, 0, 137))),
 ('h0', 'house', -32, 1.5, st((-11.5, -10.5, .55), (-2, 0, 2.2), 62, (-10.6, -11., .5), (-2, 0, 2.2))),
 ('h1', 'house', 12, 1.7, st((-15, -21, 1.7), (0, 0, 5), 66, fol=.55, hit=16, amp=.05)),
 ('h2', 'house', 56, 1.9, tr((-15, -19, 9), 62, (-11, -22, 11))),
 ('h3', 'house', 104, 3.8, st((-13.5, -18, 3.2), (0, 0, 4.4), 64, (-11.5, -16, 3.4), (0, 0, 2.6), fol=.0, hit=129, amp=.3)),
]
T0 = {}; t = 0.
for s in S: T0[s[0]] = t; t += round(s[3] * FPS) / FPS
TOTAL = t; FR = [(i, k) for i, s in enumerate(S) for k in range(round(s[3] * FPS))]; N = len(FR)
def cam(n, P):
    i, k = FR[n]; s = S[i]; c = s[4]; u = sm(k / (s[3] * FPS)); f = s[2] + k; p = P[min(max(0, f), len(P) - 1)][:3]
    if c['k'] == 'tr': return dict(eye=p + c['o'] * (1 - u) + c['o2'] * u, tgt=p + V(0, 0, c['dz']), fov=c['fov'])
    if c['k'] == 'top': return dict(eye=c['e'], tgt=p, fov=c['fov'])
    e = c['e'] * (1 - u) + c['e2'] * u; g = c['g'] * (1 - u) + c['g2'] * u
    if c['fol']: q = p.copy(); q[2] = min(q[2], c['cap']); g = g + (q - P[0][:3]) * c['fol']
    if c['hit'] is not None and f >= c['hit']: d = f - c['hit']; a = c['amp'] * math.exp(-d / 9.); w = V(math.sin(d * 1.9), math.sin(d * 2.3 + 1), math.sin(d * 2.9 + 2)) * a; e = e + w * .5; g = g + w
    return dict(eye=e, tgt=g, fov=c['fov'])
if __name__ == '__main__' and len(sys.argv) < 3:
    print(N, 'frames', round(TOTAL, 1), 's'); [print(f'{T0[s[0]]:6.1f}  {round(T0[s[0]] * FPS):5d}  {s[0]:4s} {s[1]:8s} sim {s[2]}..{s[2] + round(s[3] * FPS)}') for s in S]
elif __name__ == '__main__':
    import bpy, time; from bkit import *; from cview import Show, start; ROOT, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); L = [int(x) for x in fr.split(',')] if ',' in fr or fr.isdigit() else list(range(*[int(x) for x in fr.split('-')])) if '-' in fr else [n for n in range(N) if n % int(fr.split('/')[1]) == int(fr.split('/')[0])]; cur = None
    for n in L:
        p = f'{out}/{n:04d}.jpg'
        if os.path.exists(p): continue
        i, k = FR[n]; s = S[i]; t0 = time.time()
        if s[1] != cur: cur = s[1]; sc, co = start(pct, spp); W = Show(ROOT, cur)
        W.foam.cam = cam(n, W.P)['eye']; W.frame(max(0, s[2] + k)); m = n + 1 if n + 1 < N and FR[n + 1][0] == i else n
        aim(co, cam(n, W.P), 1); aim(co, cam(m, W.P), 2); sc.frame_set(1); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', n, s[0], round(time.time() - t0, 1), flush=True)
