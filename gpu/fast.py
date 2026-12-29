"""The indestructible car drives through things made of real parts (build.py). Its speed never drops; the world around it breaks.
   python gpu/fast.py SCENE KMH OUT FRAMES [SLOW]      saves geo.npz and NNNN.npz (x, q, on, car) 30 a second, SLOW times slower than real time"""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, build as B, warp as wp
def shell(step=.13):      # balls on the outside of the car: x forward, z up
    import importlib.util as U; src = open(os.path.dirname(os.path.abspath(__file__)) + '/herocar.py').read(); g = dict(np=np, math=math)
    for l in src.split('\n'):
        if l.startswith(('def ip', 'def smooth', 'BELT', 'BOT', 'WID', 'ROOF')): exec(l, g)
    sm = g['smooth']; P = []
    for x in np.arange(-2.15, 2.16, step):
        b, t, w = sm(x, g['BOT']), sm(x, g['BELT']), sm(x, g['WID']); r = sm(x, g['ROOF']) if -2.0 < x < 1.1 else t
        for z in np.arange(b + .04, t, step): P += [(x, s * w, z) for s in (-1, 1)]
        for z in np.arange(t, r, step): P += [(x, s * (w * .915 - .235 * (z - t) / .5), z) for s in (-1, 1)]
        e = w * .915 - .235 * max(0, r - t) / .5; P += [(x, y, r) for y in np.arange(-e, e + .01, step)] + [(x, y, b + .03) for y in np.arange(-w * .8, w * .8, step * 1.5)]
        if abs(x) > 2.05: P += [(x, y, z) for y in np.arange(-w, w, step) for z in np.arange(b, t, step)]
    return np.array(P)
BALL = float(os.environ.get('BALL', 0))      # radius in metres: a solid steel ball rolls instead of the car driving
if BALL:
    def shell(step=None):
        n = int(4 * math.pi * BALL ** 2 / .40 ** 2); k = np.arange(n) + .5; z = 1 - 2 * k / n; a = k * math.pi * (1 + 5 ** .5); e = np.sqrt(1 - z * z); return np.stack([e * np.cos(a), e * np.sin(a), z], 1) * (BALL - .3)
def bunker(K):      # bunker 26 x 22 m, 11 m high: front and back 3.2 m of reinforced concrete, sides and roof 1.6 m
    r = K.r; T = .8
    from shapely.geometry import Polygon, box as rect
    def slab(o, u, v, n, W, H, layers, near, slits=()):
        for k in range(layers):
            for p in vor(r, 0., W, 0., H, 500, near, 1.6):
                p = p[np.argsort(np.arctan2(*(p - p.mean(0)).T[::-1]))]; g = Polygon(p)
                for a in slits: g = g.difference(rect(*a))      # firing slits and the door are real holes
                for g in getattr(g, 'geoms', [g]):
                    if g.area < .06: continue
                    p = np.array(g.exterior.coords)[:-1]; c = p.mean(0); K.part((p - c) * .999, T, np.array(o) + np.array(u) * c[0] + np.array(v) * c[1] + np.array(n) * (T * (k + .5)), u, v, 'slab')
            if k < layers - 1:
                for y in np.arange(.7, W, 1.4): a = np.array(o) + np.array(u) * y + np.array(n) * T * (k + 1); K.plank(a + np.array(v) * .15, a + np.array(v) * (H - .15), .035, .035, n, 'steel', 2.2)
    slab((0, -13, 0), (0, 1., 0), (0, 0, 1.), (1., 0, 0), 26., 9.4, 4, (13, 4), [(2.5, 5.2, 7., 6.1), (19., 5.2, 23.5, 6.1)]); slab((18.8, -13, 0), (0, 1., 0), (0, 0, 1.), (1., 0, 0), 26., 9.4, 4, (13, 4))
    for s in (-1, 1): slab((3.2, s * 12.2 - .8, 0), (1., 0, 0), (0, 0, 1.), (0, 1., 0), 15.6, 9.4, 2, (0, 4), [(1.5, 5.2, 5., 6.1), (6.6, 5.2, 10.1, 6.1), (12., -1., 14., 2.6)])
    slab((0, -13, 9.4), (1., 0, 0), (0, 1., 0), (0, 0, 1.), 22., 26., 2, (0, 13))
    return dict(fix=lambda X: X[:, 2] < .35, x0=-26., rho=600., cut=8., r=.16, reach=.10, jf=lambda a, b: (6e5, 1.2e5, .02) if {a, b} == {'slab'} else (6e4, 1e4, .5), path=[(0., 3.2, 2400.), (18.8, 22., 2400.)], plan=[(70, 8.), (300, 2.)], dt2=1.5e-4)
def brick(K):      # two-storey brick house 10 m wide and 8 m deep, tiled roof, timber floors, rooms with things in them; front towards the ball
    r = K.r; up = np.array([0, 0, 1.]); Wy, Dx, H, T = 5., 4., 5.5, .22; rise = 3.; wins = [(a, b, z0, z1) for a, b in ((-3.9, -2.4), (2.4, 3.9)) for z0, z1 in ((.9, 2.25), (3.65, 5.))] + [(-.55, .55, 0., 2.25), (-.75, .75, 3.65, 5.)]
    for s in (-1, 1):      # front and back
        inn = lambda u, z: any(a - .1 < u - Wy < b + .1 and c - .05 < z < d + .05 for a, b, c, d in wins)
        K.tiles((s * (Dx - T / 2), -Wy, 0), (0, 1., 0), up, 2 * Wy, H, .5, .25, T * .98, 'brick', lambda u, z: not inn(u, z))
        for a, b, c, d in wins:
            n = (s, 0, 0); x = s * (Dx - T / 2); K.plank((x, a - .3, d + .12), (x, b + .3, d + .12), .24, T * .9, n, 'slab', 1.4)
            for y in (a, b): K.plank((x, y, c + .02), (x, y, d - .02), .10, .10, n, 'white', 1.2)
            K.plank((x, a, c + .04), (x, b, c + .04), .10, .10, n, 'white', 1.2)
            if c > 0: m = (a + b) / 2; K.plank((x, m, c), (x, m, d), .06, .06, n, 'white', 1.2); [K.pane((x, q + .05, c + .08), (0, 1., 0), up, (b - a) / 2 - .1, d - c - .16, .006) for q in (a, m)]
            else: K.plank((x, (a + b) / 2, .05), (x, (a + b) / 2, d - .05), b - a - .12, .05, n, 'soft', 1.1, .3)
    for s in (-1, 1):      # sides with gables
        K.tiles((-Dx + T, s * (Wy - T / 2), 0), (1., 0, 0), up, 2 * Dx - 2 * T, H, .5, .25, T * .98, 'brick', lambda u, z: not (2.9 < u < 4.7 and (.9 < z < 2.25 or 3.65 < z < 5.)))
        K.tiles((-Dx, s * (Wy - T / 2), H), (1., 0, 0), up, 2 * Dx, rise, .5, .25, T * .98, 'brick', lambda u, z: z < rise * (1 - abs(u - Dx) / Dx) - .16)
        for z0 in (.9, 3.65): [K.pane((-.95 + q, s * (Wy - T / 2), z0 + .05), (1., 0, 0), up, .8, 1.25, .006) for q in (0, .85)]
    for z in (.12, 2.95, 5.55):
        for y in np.arange(-Wy + .4, Wy - .3, .6): K.plank((-Dx + .24, y, z - .13), (Dx - .24, y, z - .13), .20, .06, (0, 1, 0), 'stud', 1.6)
        for x in np.arange(-Dx + .36, Dx - .3, .3): K.plank((x, -Wy + .24, z), (x, Wy - .24, z), .295, .03, up, 'floor' if z < 5 else 'plaster', 1.3)
    for z0 in (.15, 2.98):      # inner walls
        for x, y0, y1 in ((0., -4.7, -1.), (0., .4, 4.7)):
            for y in np.arange(y0, y1, 1.2): K.part([(0, 0), (min(1.18, y1 - y), 0), (min(1.18, y1 - y), 2.45), (0, 2.45)], .10, (x, y, z0), (0, 1., 0), up, 'plaster')
    a = math.atan2(rise, Dx); ca, sa = math.cos(a), math.sin(a); L = (Dx + .45) / ca; o = np.array([0, 0, H + rise + .02])
    for s in (-1, 1):
        dn = np.array([s * ca, 0, -sa]); nn = np.array([s * sa, 0, ca])
        for y in np.linspace(-Wy + .3, Wy - .3, 15): K.plank(o + [0, y, 0] + dn * .05, o + [0, y, 0] + dn * L, .07, .16, nn, 'stud', 1.3)
        for q in np.arange(.12, L, .42): K.plank(o + [0, -Wy - .3, 0] + dn * q + nn * .10, o + [0, Wy + .3, 0] + dn * q + nn * .10, .10, .035, nn, 'board', 1.4)
        K.tiles(o + [0, -Wy - .3, 0] + dn * L + nn * .135, (0, 1., 0), -dn, 2 * Wy + .6, L, .42, .42, .02, 'roof')
    for z in np.arange(H + 1.2, H + rise + 1.3, .25): [K.box((dx, 3.4 + dy, z), sz, 'brick') for dx, dy, sz in ((-.25, .12, (.24, .5, .24)), (.25, -.12, (.24, .5, .24)), (.12, .25, (.5, .24, .24)), (-.12, -.25, (.5, .24, .24)))]
    for z in (.15, 2.98):
        for x, y, h, sz, m in ((-2.4, -3., .3, (.95, 2.2, .5), 'soft'), (2.2, 3., .3, (2.0, 1.6, .45), 'white'), (2.6, -3.2, .95, (.7, .7, 1.8), 'white'), (-2., 2.6, .74, (1., 1.7, .05), 'floor'), (-3., 3.9, .6, (.5, 1.2, 1.1), 'floor'), (2.4, -1.2, .45, (.65, .65, .85), 'white')): K.box((x, y, z + h), sz, m)
    return dict(fix=lambda X: X[:, 2] < .1, x0=-22., r=.08, reach=.05)
def sky1(K):      # one of the towers in the ball's way
    import wsim; n = int(os.environ.get('FLOORS', 40)); wsim.tower(K, (17., 0.), 30., 30., n, 3.6, 4, 1, int(os.environ.get('SEED', 2))); return dict(fix=lambda X: X[:, 2] < 2.2, x0=-34., rho=75., core=20., share=.25, buckle=3.6, hollow=.3, r=.4, reach=.9, jf=wsim.jt, flex=(.05, .02), path=[(2., 32., 300.)], plan=[(60, 25.), (400, 1.)], dt2=2e-4)
def block(K): return dict(sky1(K), plan=[(70, 80.)], dt2=0)      # nine storeys at 40,000 km/h (FLOORS=9 SEED=5)
def house(K): B.house(K, 8.4, 7.0, 2.7); return dict(fix=lambda X: X[:, 2] < .2, x0=-9., yaw=90.)
def market(K):      # supermarket 48 x 24 m: steel frame, sheet roof and walls, glass front, eight aisles of shelves with boxes
    r = K.r; X0, X1, Y, H = 0., 48., 12., 5.2; up = (0, 0, 1.)
    for x in np.arange(X0, X1 + .1, 8.):
        for y in (-Y, -4., 4., Y): K.plank((x, y, 0), (x, y, H), .22, .22, (1., 0, 0), 'steel', 3.)
        for a, b in ((-Y, -4.), (-4., 4.), (4., Y)): K.plank((x, a, H + .14), (x, b, H + .14), .26, .26, up, 'steel', 9.)
    for x in np.arange(X0, X1, 8.):
        for y in np.arange(-Y, Y + .1, 4.): K.plank((x, y, H + .34), (x + 8., y, H + .34), .14, .12, up, 'steel', 9.)
        for y in np.arange(-Y, Y, 2.): K.plank((x, y + 1., H + .44), (x + 8., y + 1., H + .44), 1.96, .05, up, 'sheet', 4.)
        for s in (-1, 1):
            for z in np.arange(.65, H, 1.3): K.plank((x, s * (Y + .16), z), (x + 8., s * (Y + .16), z), 1.27, .05, (0, s, 0), 'sheet', 4.)
    for y in np.arange(-Y, Y, 2.):      # front and back
        K.plank((X1 + .16, y, 2.6), (X1 + .16, y + 2., 2.6), 5.1, .06, (1., 0, 0), 'sheet', 2.)
        K.plank((X0 - .14, y, 4.35), (X0 - .14, y + 2., 4.35), 1.6, .05, (1., 0, 0), 'sheet', 2.)
        c = (X0 - .14, y + 1., 1.75); K.pane((X0 - .14, y + .05, .05), (0, 1., 0), up, 1.9, 3.45, .012)
        K.plank((X0 - .14, y, 0), (X0 - .14, y, 3.6), .08, .08, (1., 0, 0), 'steel', 4.)
    for x in np.arange(5.6, 44., 4.1):      # shelves stand across the car's way, a full one every 4 m
        for y in np.arange(-8.4, 8.3, 2.4):
            for e in (0, 2.3): K.plank((x - .45, y + e, 0), (x - .45, y + e, 2.1), .06, .05, (0, 1., 0), 'steel', 3.); K.plank((x + .45, y + e, 0), (x + .45, y + e, 2.1), .06, .05, (0, 1., 0), 'steel', 3.)
            for z in (.25, .85, 1.45, 2.05):
                K.plank((x, y - .02, z), (x, y + 2.34, z), .96, .03, up, 'sheet', 3.); big = abs(y + 1.2) > 5
                for u in (np.arange(y + .4, y + 2.2, .78) if big else np.arange(y + .22, y + 2.25, .38)): h = r.uniform(.24, .46); K.box((x + r.uniform(-.06, .06), u, z + .02 + h / 2), (.66, .66 if big else .31, h), ('light', 'soft', 'white', 'floor')[r.choice(4, p=(.35, .3, .2, .15))])
    return dict(fix=lambda X: np.zeros(len(X), bool), foot=.3, x0=-16., r=.085, reach=.05, hollow=.12, thin=.05)
def tower(K):
    import wsim; wsim.tower(K, (17., 0.), 30., 30., 40, 3.6, 4, 1, 2); return dict(fix=lambda X: X[:, 2] < 2.2, x0=-14., rho=75., core=13., hollow=.3, r=.4, reach=.9, jf=wsim.jt, flex=(.05, .02), z=1.0, plan=[(150, 220.), (210, 1.)], dt2=2e-4)
def train(K):      # goods yard: five tracks of box wagons standing across the car's way
    r = K.r; up = (0, 0, 1.)
    for k in range(5):
        x = 4. + k * 5.2; off = r.uniform(-4, 4)
        for w in (-1, 0, 1):
            y0 = off + w * 15.2 - 7.; W, L, Z, H = 2.9, 14., 1.1, 4.1
            for s in (-1, 1): K.plank((x + s * .9, y0, Z), (x + s * .9, y0 + L, Z), .30, .22, up, 'steel', 3.5)
            for u in np.arange(0, L + .1, 2.): K.plank((x - 1.35, y0 + u, Z + .2), (x + 1.35, y0 + u, Z + .2), .18, .12, up, 'steel', 9.); [K.plank((x + s * 1.38, y0 + u, Z + .1), (x + s * 1.38, y0 + u, H), .12, .10, (s, 0, 0), 'steel', 9.) for s in (-1, 1)]; K.plank((x - 1.4, y0 + u, H), (x + 1.4, y0 + u, H), .12, .10, up, 'steel', 9.)
            for u in np.arange(0, L, 2.):
                K.box((x, y0 + u + 1., Z + .30), (2.7, 1.95, .06), 'floor'); K.box((x, y0 + u + 1., H + .09), (2.95, 1.98, .05), 'sheet')
                for s in (-1, 1):
                    for z in (1.98, 3.42): K.plank((x + s * 1.47, y0 + u + .01, z), (x + s * 1.47, y0 + u + 1.99, z), 1.42, .05, (s, 0, 0), 'sheet', 9.)
            for e in (0, L):
                for z in (1.98, 3.42): K.plank((x - 1.4, y0 + e, z), (x + 1.4, y0 + e, z), 1.42, .05, (0, 1., 0), 'sheet', 9.)
            for b in (2.2, L - 2.2):      # bogies with four wheels
                K.box((x, y0 + b, .74), (1.9, 2.4, .36), 'steel')
                for a in (-.9, .9):
                    for s in (-1, 1): t = np.linspace(0, 2 * np.pi, 13)[:-1]; K.part(np.c_[.46 * np.cos(t), .46 * np.sin(t)], .13, (x + s * .75, y0 + b + a, .46), (0, 1., 0), up, 'steel')
            for u in np.arange(.75, L - .5, 1.25):
                for q in (-.65, .65):
                    for z in range(int(r.integers(1, 3))): K.box((x + q, y0 + u, Z + .36 + z * 1.02 + .5), (1.15, 1.12, .98), 'light' if r.random() < .5 else 'stud')
    def tune(A): c = np.isin(A['mat'], [B.NAMES.index('stud')]); A['M'][c] *= .5; A['I'][c] *= .5
    return dict(fix=lambda X: np.zeros(len(X), bool), x0=-14., r=.085, reach=.05, hollow=.25, thin=.07, tune=tune)
def vor(r, y0, y1, z0, z1, n, near, big=1.):      # irregular stones filling a rectangle, smaller where the car hits
    from scipy.spatial import Voronoi; P = []
    while len(P) < n:
        p = np.array([r.uniform(y0, y1), r.uniform(z0, z1)]); d = np.hypot(p[0] - near[0], p[1] - near[1]); m = (.42 + .16 * d) * big
        if all(np.hypot(*(p - q)) > min(m, 1.9 * big) * .8 for q in P): P.append(p); miss = 0
        else:
            miss = locals().get('miss', 0) + 1
            if miss > 1500: break
    P = np.array(P); A = np.concatenate([P, [2 * y0, 0] + P * [-1, 1], [2 * y1, 0] + P * [-1, 1], [0, 2 * z0] + P * [1, -1], [0, 2 * z1] + P * [1, -1]]); V = Voronoi(A); return [V.vertices[V.regions[V.point_region[i]]] for i in range(len(P))]
def wall(K):      # concrete wall 4 m thick, 26 m long, 9 m high, in five layers that crack along different lines, with steel bars between them
    for k in range(5):
        for p in vor(K.r, -13., 13., 0., 9., 420, (0, .8)):
            a = np.arctan2(*(p - p.mean(0)).T[::-1]); p = p[np.argsort(a)]; c = p.mean(0); K.part((p - c) * .999, .8, (.4 + .8 * k, c[0], c[1]), (0, 1., 0), (0, 0, 1.), 'slab')
        if k < 4:
            for y in np.arange(-12.6, 12.7, 1.4): K.plank((.8 + .8 * k, y, .1), (.8 + .8 * k, y, 8.9), .03, .03, (1., 0, 0), 'steel', 2.2)
    return dict(fix=lambda X: X[:, 2] < .35, x0=-26., rho=600., cut=6., r=.16, reach=.10, jf=lambda a, b: (3e5, 6e4, .02) if {a, b} == {'slab'} else (6e4, 1e4, .5), plan=[(55, 30.), (150, 1.5)], dt2=1.5e-4)
def street(K):      # shopping street 12 m wide; the car touches nothing, the air does it
    r = K.r; up = (0, 0, 1.)
    for s in (-1, 1):
        for i in range(9):
            x0, w = i * 9., 8.9; Y = s * (6.2 + r.uniform(0, .25)); nf = int(r.integers(2, 4)); K.nm += 1
            for f in range(nf):
                z0 = f * 3.4; g = f == 0; hw = 2.7 if g else 1.7; sill = .35 if g else .95; n = 2 if g else 3; pw = w / n; ow = pw - (.5 if g else 1.3)
                for u in range(n):
                    a = x0 + u * pw; m = (pw - ow) / 2
                    for xa, xb, za, zb in ((a, a + m, 0, 3.4), (a + pw - m, a + pw, 0, 3.4), (a + m, a + pw - m, 0, sill), (a + m, a + pw - m, sill + hw, 3.4)): K.part([(-(xb - xa) / 2, -(zb - za) / 2), ((xb - xa) / 2, -(zb - za) / 2), ((xb - xa) / 2, (zb - za) / 2), (-(xb - xa) / 2, (zb - za) / 2)], .3, ((xa + xb) / 2, Y + s * .15, z0 + (za + zb) / 2), (1., 0, 0), up, 'brick' if i % 2 else 'plaster')
                    K.pane((a + m + .02, Y + s * .12, z0 + sill + .02), (1., 0, 0), up, ow - .04, hw - .04, .006, 14 if g else 10)
            if r.random() < .8: K.plank((x0 + .4, Y - s * .8, 2.95), (x0 + w - .4, Y - s * .8, 2.95), 1.5, .03, (0, -s * .35, 1.), 'soft', 9.)
    br = [B.NAMES.index('brick'), B.NAMES.index('plaster')]
    return dict(solid=br, boom=96., x0=-30., r=.05, reach=.06, plan=[(95, 12.), (90, 1.5)], dt2=1e-4)
def towers(K): return dict(tower(K), hollow=.3, core=20., share=.25, buckle=3.6, plan=[(110, 500.), (330, 1.)])
def eiffel(K):      # the real frame; the car goes through the two feet on one side (y = -50)
    import wsim; o = wsim.eiffel(K); X = np.array(K.X); print('feet', [np.round(X[(X[:, 2] < 12) & (X[:, 0] * a > 0) & (X[:, 1] * b > 0)].mean(0), 1).tolist() for a in (-1, 1) for b in (-1, 1)])
    return dict(fix=lambda X: X[:, 2] < 1.6, x0=-90., yc=float(os.environ.get('YC', -50)), r=.5, reach=.45, jf=o['jf'], flex=(.05, .02), plan=[(80, 60.), (300, 1.)], dt2=3e-4, cut=30.)
def giza(K):      # 6 million tonnes of loose blocks; 2,400 kg per m3 of stone in the car's way
    import wsim; wsim.pyramid(K); return dict(fix=lambda X: X[:, 2] < -9., x0=-150., rho=2400., core=60., share=.25, dens=2400., r=1.45, reach=-9., jf=wsim.jt, plan=[(66, 100.), (330, 1.)], dt2=8e-4)
SC = dict(block=block, brick=brick, bunker=bunker, sky1=sky1, eiffel=eiffel, giza=giza, towers=towers, house=house, market=market, tower=tower, train=train, wall=wall, street=street)
@wp.kernel
def blast(x: B.V3, v: B.V3, m: B.F1, A: B.F1, fix: B.I1, hit: B.I1, t: wp.float32, x0: wp.float32, z: wp.float32, vc: wp.float32, E: wp.float32, c: wp.int32, cut: wp.float32, boom: wp.float32, core: wp.float32, share: wp.float32, dens: wp.float32, yc: wp.float32):      # push of the air the car shoves aside (plan.md)
    i = wp.tid()
    if hit[i] == 1 or fix[i] == 1 or i == c: return
    d = wp.vec3(0.0, x[i][1] - yc, x[i][2] - z); R = wp.max(1.0, wp.length(d)); k = wp.sqrt(E / 1.2); Rs = k / 680.0; ta = wp.where(R < Rs, R * R / k, Rs * Rs / k + (R - Rs) / 340.0)
    if t - (x[i][0] - x0) / vc < ta: return
    hit[i] = 1; J = .25 * wp.sqrt(E * 1.2) * wp.min(1.0, wp.pow(wp.min(Rs, cut) / R, .75)); J = wp.max(J, boom * wp.pow(6.0 / R, .75)); 
    if core > 0.0 and A[i] / m[i] < .004:      # inside a building the floors soak it up: `share` of the energy (a tenth; a quarter for a big charge shut in by concrete) becomes motion of the storeys within `core` metres (300 kg per m3), momentum fading as a bell curve; only the glass skin feels the open-air wave
        v[i] = v[i] + d / R * (wp.sqrt(2.0 * share * E / (dens * 1.5708 * core * core)) * wp.exp(-R * R / (core * core))); return
    v[i] = v[i] + d / R * (J * A[i] * .6 / m[i])
def shift(W, A, dt, v):      # same state, other time step
    if abs(dt - W.dt) < 1e-9: return W
    N = B.World(A, dt=dt); N.tame(min(5., .15 * v)); N.vm = W.vm; N.every = 1; N.t = W.t; [getattr(N, k).assign(getattr(W, k)) for k in ('x', 'q', 'v', 'w', 'bent', 'used', 'on')]; return N
def main(sc, kmh, out, n, slow=1.):
    t0 = time.time(); K = B.Kit(3); o = SC[sc](K); nb = len(K.X)
    if o.get('yaw'): a = math.radians(o['yaw']); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); K.X = [R @ q for q in K.X]; K.Q = [R @ q for q in K.Q]; K.J = [(j[0], j[1], None if j[2] is None else R @ j[2], *j[3:]) for j in K.J]
    c = K.box((-200., 0, 50.), (4.4, 1.7, 1.2) if not BALL else (2 * BALL,) * 3, 'steel'); A = K.arrays(**{k: o[k] for k in ('r', 'reach', 'jf') if k in o}); ok = (A['ja'] != c) & (A['jb'] != c); [A.__setitem__(k, A[k][ok]) for k in ('ja', 'jb', 'jp', 'js')]; A['fix'] = np.isin(A['mat'], o['solid']) if 'solid' in o else o['fix'](A['X']); A['fix'][c] = False; lowz = np.array([(A['X'][i] + A['poly'][a:b] @ A['R'][i][:, :2].T)[:, 2].min() for i, (a, b) in enumerate(zip(A['po'], A['po'][1:]))]); o.get('foot') and A['fix'].__ior__((lowz < .02) & (A['mat'] == B.NAMES.index('steel')) & (np.arange(len(lowz)) != c) & ((np.abs(A['X'][:, 1]) > 2.) | True))
    k = A['so'] != c; S = shell(); [A.__setitem__(u, A[u][k]) for u in ('s', 'so', 'w')]; A['s'] = np.r_[A['s'], S]; A['so'] = np.r_[A['so'], np.full(len(S), c)]; A['w'] = np.r_[A['w'], S + A['X'][c]]; A['rad'] = np.r_[np.full(k.sum(), A['r']), np.full(len(S), .3 if BALL else .085)]; A['M'][c] = 7850 * 4.18879 * BALL ** 3 if BALL else 1.5e5; o.setdefault('z', BALL + .2) if BALL else 0; A['I'][c] = 1e9; A['flex'] = o.get('flex', (.012, .03)); st = A['mat'] == B.NAMES.index('steel'); hol = o.get('hollow', 1.); A['M'][st] *= hol; A['I'][st] *= hol; sh = A['mat'] == B.NAMES.index('sheet'); A['M'][sh] *= o.get('thin', 1.); A['I'][sh] *= o.get('thin', 1.); lg = np.isin(A['mat'], [B.NAMES.index(q) for q in ('white', 'floor')]) if sc == 'market' else np.zeros(len(A['M']), bool); A['M'][lg] *= .25; A['I'][lg] *= .25; o.get('tune') and o['tune'](A)
    v = kmh / 3.6; AREA = math.pi * BALL ** 2 if BALL else 2.2; pt = [0.]; px = [float(o['x0'])]; pv = [v]      # where the ball is: it gives up momentum to what stands in its way (kg per m3 x its cross-section)
    while BALL and px[-1] < 300: q = sum(d for a, b, d in o.get('path', []) if a < px[-1] < b); h_ = .05; pt.append(pt[-1] + h_ / pv[-1]); px.append(px[-1] + h_); pv.append(pv[-1] * math.exp(-q * AREA * h_ / A['M'][c]))
    if BALL: print('speed after it', round(pv[-1] * 3.6), 'km/h of', kmh)
    way = lambda t: (float(np.interp(t, pt, px) + max(0., t - pt[-1]) * pv[-1]), float(np.interp(t, pt, pv))) if BALL else (float(o['x0'] + v * t), float(v))
    dt = min(1e-4, max(.012, .2 * o.get('r', .045)) / v); dtf = dt; dt = 1e-4 if dt < 6e-5 else dt; W = B.World(A, dt=dt); import collections; print(sc, 'parts', W.n, 'joints', len(A['ja']), 'balls', len(A['s']), 'mass t', round(A['M'][:c].sum() / 1000, 1), f'dt {dt:.1e} {time.time() - t0:.0f}s', flush=True); W.tame(min(5., .15 * v)); W.vm = max(12., 1.15 * v); W.settle(.15); W.run(.15); print('standing by itself: broken', round(float((W.on.numpy() == 0).mean()), 4), 'speed', round(float(np.percentile(np.linalg.norm(W.v.numpy(), axis=1), 99)), 2), 'moved', round(float(np.percentile(np.linalg.norm(W.x.numpy() - A['X'], axis=1), 99)), 3), flush=True); W.t = 0.; W = shift(W, A, dtf, v); dt = dtf; X = W.x.numpy(); X[c] = (o['x0'], 0, o.get('z', 0.)); W.x.assign(X); q0 = W.q.numpy(); q0[c] = (0, 0, 0, 1); W.q.assign(q0); V = W.v.numpy(); V[c] = (v, 0, 0); W.v.assign(V); zero = np.zeros((W.n, 3), 'f4'); W.every = 1
    g = wp.zeros(1, dtype=wp.int32, device=W.d); os.makedirs(out, exist_ok=True)
    E = .5 * o.get('rho', 1.2) * AREA * v * v; W.gn = max(1, min(10, int(.3 * A['r'] / (v * dt)))); hit = wp.zeros(W.n, dtype=wp.int32, device=W.d); area = wp.array(A['A'].astype('f4'), dtype=wp.float32, device=W.d); pl = o.get('plan') or [(int(1e9), slow)]; ph = np.concatenate([np.full(min(a, n), b) for a, b in pl])[:n]; ph = np.r_[ph, np.full(n - len(ph), ph[-1])]
    np.savez(out + '/geo.npz', car=c, slow=slow, plan=ph, kmh=kmh, **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')})
    class Buckle:      # steel columns are rigid bars here, so one that lands on its end would carry the whole tower. In truth a falling building folds them: the lowest upright piece of each column that is being stopped while the storeys above still come down faster than 1.2 m/s goes over sideways (energy of the fall is far above what a buckling column takes)
        def __init__(Z, H):
            X = A['X']; i = np.flatnonzero(((A['mat'] == B.NAMES.index('steel')) | (A['mat'] == B.NAMES.index('slab')) & (np.abs(A['R'][:, 2, 2]) < .3)) & (np.arange(len(X)) != c))      # columns, and the walls of the core, which are crushed the same way
            key = np.round(X[i][:, :2] * 2).astype(int); Z.L = [i[(key == u).all(1)] for u in np.unique(key, axis=0)]; Z.L = [l[np.argsort(X[l, 2])] for l in Z.L]; Z.gone = np.zeros(len(X), bool); Z.r = np.random.default_rng(9); Z.H = H; Z.n = 0; Z.last = -1.
        def __call__(Z, S, t):
            if t - Z.last < 1 / 240: return
            Z.last = t; v, w, q = S.v.numpy(), S.w.numpy(), S.q.numpy(); q0 = Z.q0 = getattr(Z, 'q0', q.copy()); ch = False
            for l in Z.L:
                m = l[~Z.gone[l]]; m = m[np.abs((q[m] * q0[m]).sum(1)) > .97]
                if len(m) < 5: continue
                g = v[m[1:5], 2].mean()
                if g < -1.2 and v[m[0], 2] > .5 * g: a = Z.r.uniform(0, 2 * np.pi); d = np.array([np.cos(a), np.sin(a), 0.]); w[m[0]] += np.cross([0, 0, 1.], d) * 5.; v[m[0]] += d * 2.5 * Z.H / 2; Z.gone[m[0]] = 1; Z.n += 1; ch = True
            if ch:      # a crushed column carries nothing any more: its joints are gone and nothing rests on it
                S.v.assign(v); S.w.assign(w); on = S.on.numpy(); on[Z.gone[A['ja']] | Z.gone[A['jb']]] = 0; S.on.assign(on); rd = S.rad.numpy(); rd[Z.gone[A['so']]] = -A['r']; S.rad.assign(rd)
    bk = Buckle(o['buckle']) if 'buckle' in o else None
    def hold(S, t):
        if bk and hold.free: bk(S, t)
        if v > 330: wp.launch(blast, S.n, [S.x, S.v, S.m, area, S.fix, hit, t, float(o['x0']), float(o.get('z', 0.)) + (0. if BALL else .7), float(v), float(E), c, float(o.get('cut', 1e9)), float(o.get('boom', 0.)), float(o.get('core', 0.)), float(o.get('share', .1)), float(o.get('dens', 300.)), float(o.get('yc', 0.))], device=S.d)
        wp.launch(keep, 1, [S.x, S.q, S.v, S.w, c, wp.vec3(way(t)[0], float(o.get('yc', 0.)), o.get('z', 0.)), wp.vec3(way(t)[1], 0., 0.)], device=S.d)
    hold.free = False
    L = np.array([np.ptp(A['poly'][i:j], axis=0).max() for i, j in zip(A['po'], A['po'][1:])]); top = 0
    for f in range(n):
        hold(W, W.t); x, q, on = W.state(); np.savez(f'{out}/{f:04d}.npz', x=x, q=q, on=np.packbits(on.astype(bool)), car=x[c]); u = np.linalg.norm(W.v.numpy(), axis=1); u[c] = 0; w = np.linalg.norm(W.w.numpy(), axis=1); w[c] = 0
        if f % 10 == 0: m = W.on.numpy() == 0; fr = np.zeros(W.n, bool); fr[np.r_[A['ja'][m], A['jb'][m]]] = 1; print(f, f'{time.time() - t0:.0f}s car {x[c][0]:.1f} broken {m.mean():.3f} fastest {np.percentile(u, 99.5):.0f}/{u.max():.0f} m/s, turns/s of moving parts 95% {np.percentile(w[u > 1], 95) / 6.283 if (u > 1).any() else 0:.1f}' + (f', columns folded {bk.n}' if bk else ''), flush=True)
        if o.get('dt2') and ph[f] <= 2 and W.dt < o['dt2']:      # car gone, everything slow now: bigger time steps, same state
            W = shift(W, A, o['dt2'], v); W.gn = 10; hold.free = True; print('time step now', W.dt, flush=True)
        W.run(1 / 30 / ph[f], act=hold)
@wp.kernel
def keep(x: B.V3, q: B.Q4, v: B.V3, w: B.V3, c: wp.int32, p: wp.vec3, u: wp.vec3): x[c] = p; v[c] = u; w[c] = wp.vec3(0.0); q[c] = wp.quat(0.0, 0.0, 0.0, 1.0)
if __name__ == '__main__': a = sys.argv; main(a[1], float(a[2]), a[3], int(a[4]), float(a[5]) if len(a) > 5 else 1.)
