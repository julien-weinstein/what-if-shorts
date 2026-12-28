# Short #197 "How tall can a roller coaster get?": shots and cameras. 1080x1920, 30 fps.   python3 gpu/rfilm.py lists the shots      python gpu/rfilm.py ROOT OUT f0,f1|a-b PCT SPP
import sys, os, math, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../blender']
FPS = 30; V = lambda *a: np.array(a, float); sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1., max(0., x)))
def st(e, g, fov, e2=None, g2=None, fol=0.): return dict(k='st', e=V(*e), g=V(*g), fov=fov, e2=V(*(e2 or e)), g2=V(*(g2 or g)), fol=fol)
def seat(b, h, a, d, fov): return dict(k='seat', b=b, h=h, a=a, d=d, fov=fov)      # b metres behind the front car, h above it, looking a metres ahead and d down
def by(o, g, fov, o2=None): return dict(k='by', o=V(*o), g=V(*g), fov=fov, o2=V(*(o2 or o)))
S = [      # name, place, first simulation frame (or start m past the top, speed m/s, acceleration m/s2), seconds, camera
 ('cold', 'tall', (6., 11., 8.6), 1.7, seat(11.5, 3.6, 22, .5, 74)),
 ('a1', 'r80', 34, 2.4, st((-15, -25, 2.4), (11, 0, 15), 60, (-13, -24, 2.4), (12, 0, 16), fol=.12)),
 ('a2', 'r80', 142, 1.6, st((33, -17, 4), (17, -1.5, 15), 62, (32, -17, 4), (14, -2, 10), fol=.2)),
 ('b1', 'r158', 7, 2.4, st((-20, -30, 3), (9, 0, 16), 55, (-17, -30, 3), (10, 0, 16.5), fol=.05)),
 ('c0', 'h400', (195., 61., 9.4), 1.3, seat(11.5, 3.4, 30, 1., 74)),
 ('c1', 'r305', 14, 2.3, st((-13, -27, 2.4), (11, 0, 16.5), 61, (-11, -26, 2.4), (11, 0, 18))),
 ('d0', 'tall', (0., 9., 7.), 1.7, by((24, -31, 9), (4, 0, -3), 60, (30, -27, 4))),
 ('d1', 'r845', 6, 2.4, st((-20, -23, 2.6), (6, 0, 9.5), 62, (-19, -24, 2.6), (11, 0, 11.5))),
 ('e0', 'space', (2., 9., 7.), 2.4, by((22, -30, 13), (3, 0, -4), 62, (30, -22, 3))),
 ('f0', 'loop', 'in', 1.8, st((-790, -470, 3), (330, 0, 900), 80, (-778, -462, 3), (330, 0, 905))),
 ('f1', 'loop', 'top', 2.3, by((-19, -9, -6), (3, 0, 0), 62, (-8, -9.6, -4.5))),
 ('g0', 'r529p', 0, 1.1, None),
 ('g1', 'r529', 6, 1.4, st((-10.5, -7.6, 1.5), (-2.4, .2, 2.5), 62, (-10, -8, 1.5), (-1.6, .1, 2.5))),
 ('g2', 'r529', 22, 3.1, st((16.5, -9.5, 1.5), (4.5, -.2, 2.7), 64, (17.5, -9, 1.6), (4.5, 0, 2.5))),
]
T0 = {}; t = 0.
for s in S: T0[s[0]] = t; t += round(s[3] * FPS) / FPS
TOTAL = t; FR = [(i, k) for i, s in enumerate(S) for k in range(round(s[3] * FPS))]; N = len(FR)
if __name__ == '__main__' and len(sys.argv) < 3:
    print(N, 'frames', round(TOTAL, 1), 's'); [print(f'{T0[s[0]]:6.1f}  {round(T0[s[0]] * FPS):5d}  {s[0]:5s} {s[1]:7s}') for s in S]
elif __name__ == '__main__':
    import time, rsets as X; from rview import *; ROOT, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); L = [int(x) for x in fr.split(',')] if ',' in fr or fr.isdigit() else list(range(*[int(x) for x in fr.split('-')])); cur = None
    HILL = dict(r80=25., r158=100., r305=400., r845=0, r529=0)
    def build(k):
        global W, P, S0
        P = None
        if k in HILL: W = Ride(f'{ROOT}/{k}', HILL[k] or None); return
        if k == 'r529p': W = Ride(f'{ROOT}/r529', None); P = np.array([[-130., 0, C.Z0], [-1., 0, C.Z0]]); S0 = 0; return
        if k == 'h400': W = Ride(f'{ROOT}/r305', 400.); P = np.concatenate([hill(400.)[::-1], [[60., -C.SH / 2, C.Z0]]]); top = P[np.argmax(P[:, 2])]
        else:
            W = Ride(f'{ROOT}/r305', None, decor=False)
            for o in bpy.data.objects:
                if o.type == 'MESH': o.hide_render = True
            P = X.loop2() if k == 'loop' else getattr(X, k)()[0]
            for o in (W.B.o, W.W.o): o.hide_render = False
        S0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))][int(np.argmax(P[:, 2]))]
    for n in L:
        p = f'{out}/{n:04d}.jpg'
        if os.path.exists(p): continue
        i, k = FR[n]; s = S[i]; c = s[4]; t0 = time.time()
        if s[1] != cur: cur = s[1]; sc, co = start(pct, spp); build(cur); print('built', cur, round(time.time() - t0, 1), flush=True)
        cams = []
        for q in (k, k + 1):
            u = sm(q / (s[3] * FPS)); tt = q / FPS
            if s[2] == 'in': d = lambda a: 700. + 300. * a
            elif s[2] == 'top': d = lambda a: S0 - 100. + 90. * a      # 324 km/h over the top
            elif s[1] == 'r529p': d = lambda a: 14. + 147. / 3 * a * 1.55      # the shop shots run three times slower than life
            elif P is not None: d = lambda a: S0 + s[2][0] + s[2][1] * a + .5 * s[2][2] * a * a
            else: d = None
            if d: a = (d(tt), d(tt + 1 / FPS)); pt, T, U = W.onpath(P, a) if q == k else pose
            if d and q == k:      # where the front car will be a frame later, for the camera's own movement
                at = lambda m: np.array([np.interp(m, W.ps, P[:, j]) for j in range(3)]); m = a[1]; T2 = at(m + 1) - at(m - 1); T2 /= np.linalg.norm(T2); pose = (at(m), T2, np.cross(T2, W.side(None, T2)))
            if s[0] == 'g0': c = seat(9.5, 2.9, 26, 1.4, 58)
            if c['k'] == 'seat': cams.append(dict(eye=pt - T * c['b'] + U * c['h'], tgt=pt + T * c['a'] - U * c['d'], fov=c['fov']))
            elif c['k'] == 'by': o = c['o'] * (1 - u) + c['o2'] * u; cams.append(dict(eye=pt + o, tgt=pt + c['g'], fov=c['fov']))
            else:
                g = c['g'] * (1 - u) + c['g2'] * u
                if c['fol'] and not d: g = g + (W.load(s[2] + q)['x'][W.nt:W.nT].mean(0) - g) * c['fol']
                cams.append(dict(eye=c['e'] * (1 - u) + c['e2'] * u, tgt=g, fov=c['fov']))
        if P is None: W.frame(s[2] + k)
        aim(co, cams[0], 1); aim(co, cams[1] if n + 1 < N and FR[n + 1][0] == i else cams[0], 2)
        if s[1] in ('space', 'tall', 'loop'): co.data.clip_start = .3; co.data.clip_end = 3e7
        sc.frame_set(1); sc.render.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', n, s[0], round(time.time() - t0, 1), flush=True)
