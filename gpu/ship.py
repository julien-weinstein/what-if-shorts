"""Short #198: a 400 m container ship that does not stop, ten times faster each time.   python ship.py SCENE OUT [frames]
   Ship, quay, cranes, bridge and buildings: parts and joints of build.py. Sea: foam.py (particles + grid). The hull pushes the water as a moving body, falling pieces push it ball by ball, and the water pushes loose pieces back.
   Ship 400 x 60 m, 200,000 t, draught 16 m (big container ships: 400 x 61 m, 14-16 m, about 200,000-240,000 t loaded). Every scene: x = ahead, z = 0 at the keel."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, build as B, foam as FM
L_, W_, H_, MS = 400., 60., 30., 2.0e8
CM = ('board', 'roof', 'soft', 'body', 'plaster')      # container colours (looks only; masses are set below)
def ship(K, x0, seg=10.):      # stern at x0, bow at x0 + 400. Hull of plates on frames, bulkheads, ore in the holds, 24 bays of containers, bridge tower
    P = dict(hull=[], cargo=[], cont=[], tower=[]); hw = lambda x: W_ / 2 * min(1., (max(0., L_ - x) / 62.) ** .62 + .02) * min(1., .82 + x / 120.); up = np.array([0, 0, 1.]); n = int(L_ / seg); G = {}
    def quad(a, b, z0, z1, t, mat, key):      # upright plate from plan point a to b
        a, b = np.array([*a, 0.]), np.array([*b, 0.]); d = b - a; l = np.linalg.norm(d)
        if l < .5: return
        i = K.part([(0, z0), (l, z0), (l, z1), (0, z1)], t, a, d / l, up, 'sheet'); P['hull'].append(i); G[key] = i
    zs = [0, 9, 20, H_]
    for i in range(n):
        xa, xb = x0 + i * seg, x0 + (i + 1) * seg; ya, yb = hw(i * seg), hw((i + 1) * seg)
        for j in range(3):
            fl = (.62, .86, 1.)[j] if i > n - 7 else 1.      # the bow is finer at the waterline
            for s in (-1, 1): quad((xa, s * ya * fl), (xb, s * yb * fl), zs[j], zs[j + 1], .8, 'sheet', ('side', i, s, j))
        for q, z, m in (('bot', .4, 'sheet'), ('deck', H_ - .4, 'floor')):
            for s in (-1, 1): 
                y0 = min(ya, yb)
                if y0 > 1.: k = K.part([(0, 0), (seg, 0), (seg, max(.6, yb)), (0, max(.6, ya))] if s > 0 else [(0, -max(.6, ya)), (seg, -max(.6, yb)), (seg, 0), (0, 0)], .8, [xa, 0, z], (1, 0, 0), (0, 1, 0), m); P['hull'].append(k); G[q, i, s] = k
        if i % 3 == 0 and hw(i * seg) > 6:
            for s in (-1, 1): quad((xa + .5, 0), (xa + .5, s * hw(i * seg) * .97), 1., H_ - 1, .8, 'sheet', ('wall', i, s))
    F = lambda a, b, f, t=8., be=.9: a in G and b in G and K.J.append((G[a], G[b], None, f, f * t, be))
    Y = 3.5e7      # N per 10 m seam: about 25 mm of 355 MPa steel would take 9e7; seams, corners and buckling take it down
    for i in range(n):
        for s in (-1, 1):
            for j in range(3): F(('side', i, s, j), ('side', i + 1, s, j), Y); F(('side', i, s, j), ('side', i, s, j + 1), Y)
            F(('bot', i, s), ('side', i, s, 0), Y); F(('deck', i, s), ('side', i, s, 2), Y)
            for q in ('bot', 'deck'): F((q, i, s), (q, i + 1, s), Y)
            for q, o in (('bot', 0), ('deck', 0)): F(('wall', i, s), (q, i, s), Y)
            F(('wall', i, s), ('side', i, s, 1), Y)
        for q in ('bot', 'deck'): F((q, i, -1), (q, i, 1), Y)
    for i in range(1, n - 6):      # ore in the holds: most of the weight
        for s in (-1, 1): k = K.box((x0 + (i + .5) * seg, s * W_ * .24, 9.), (seg * .9, W_ * .40, 15.), 'steel'); P['cargo'].append(k); ('bot', i, s) in G and K.J.append((k, G['bot', i, s], None, Y, Y * 8, .5))
    zt = H_ + .1; r = K.r; q0 = {}
    for b in range(25):
        xc = x0 + 34 + b * 13.2
        if 3 <= b <= 4: continue      # the tower stands here
        w = hw(xc - x0 + 6.5) - 1.5; m = int(2 * w / 2.62); top = 6 if b < 20 else 5 if b < 23 else 3
        for j in range(m):
            for k in range(top - int(r.random() < .3)):
                i = K.box((xc, (j - (m - 1) / 2) * 2.62, zt + (k + .5) * 2.75), (12.2, 2.44, 2.6), CM[int(r.choice(5, p=[.3, .22, .2, .18, .1]))]); P['cont'].append(i); q0[b, j, k] = i
                if k: K.J.append((q0[b, j, k - 1], i, None, 9e5, 1.5e6, .1))      # twist locks at the corners
                else: d = G.get(('deck', min(n - 1, int((xc - x0) / seg)), 1 if j >= m / 2 else -1)); d is not None and K.J.append((d, i, None, 9e5, 1.5e6, .1))
    x = x0 + 34 + 3.5 * 13.2; last = None
    for k in range(8):
        for s in (-1, 1): i = K.box((x, s * 11., zt + (k + .5) * 4.4), (15., 21.6, 4.3), 'white'); P['tower'].append(i); K.J.append((last[(s + 1) // 2] if last else G['deck', int((x - x0) / seg), s], i, None, 8e6, 6e7, .3)); G['t', k, s] = i
        last = (G['t', k, -1], G['t', k, 1]); K.J.append((*last, None, 8e6, 6e7, .3))
    for s in (-1, 1): K.J.append((last[(s + 1) // 2], K.box((x + 2, s * 20., zt + 31.), (8., 17., 3.), 'white'), None, 5e6, 3e7, .3)); P['tower'].append(len(K.poly) - 1)      # bridge wings
    P['tower'].append(K.box((x - 24, 0, zt + 13.), (10., 9., 26.), 'body')); K.J.append((P['tower'][-1], G['deck', int((x - 24 - x0) / seg), 1], None, 8e6, 6e7, .3)); return P
def blocks(K, xs, ys, z0, z1, s, mat='slab', F=2e6):      # massive wall of concrete blocks, joined
    nx, ny, nz = (max(1, int(round((b - a) / q))) for (a, b), q in zip((xs, ys, (z0, z1)), s)); I = {}; d = np.array([(xs[1] - xs[0]) / nx, (ys[1] - ys[0]) / ny, (z1 - z0) / nz])
    for i in range(nx):
        for j in range(ny):
            for k in range(nz): I[i, j, k] = K.box((xs[0] + (i + .5) * d[0], ys[0] + (j + .5) * d[1], z0 + (k + .5) * d[2]), d * .985, mat)
    for (i, j, k), p in I.items():
        for q, ar, l in (((i + 1, j, k), d[1] * d[2], d[1]), ((i, j + 1, k), d[0] * d[2], d[0]), ((i, j, k + 1), d[0] * d[1], d[0])):
            if q in I: up = q[2] > k; K.J.append((p, I[q], None, F * ar * (8. if up else 3.), F * ar * l * (.6 if up else .4), .05))      # concrete carries far more pressed than pulled; upright joints mostly carry weight
    return I
def beam(K, a, b, w, n=1, F=6e7, mat='steel'):      # steel box girder in n lengths; returns first and last piece
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / n; l = np.linalg.norm(d); ex = d / l; ey = np.cross([0, 0, 1.] if abs(ex[2]) < .9 else [0, 1., 0], ex); ey /= np.linalg.norm(ey); I = [K.part([(0, -w / 2), (l * .99, -w / 2), (l * .99, w / 2), (0, w / 2)], w, a + d * i, ex, ey, mat) for i in range(n)]
    for p, q, i in zip(I, I[1:], range(n)): K.J.append((p, q, a + d * (i + 1), F, F * w * .45, .6))
    return I
def tie(K, i, j, p, F=5e7, w=2.): K.J.append((i, j, np.array(p, float), F, F * w * .4, .5))
def crane(K, x, y, z):      # ship-to-shore gantry crane: 60 m to the boom, boom 65 m out over the water (-x)
    w = 2.2; T = {}
    for a, dx in enumerate((0., 28.)):
        for b, dy in enumerate((-13., 13.)): T[a, b] = beam(K, (x + dx, y + dy, z), (x + dx, y + dy, z + 58), w, 4)
    for a, dx in enumerate((0., 28.)): m = beam(K, (x + dx, y - 11.8, z + 20), (x + dx, y + 11.8, z + 20), w, 1); [tie(K, m[0], T[a, b][1], (x + dx, y + e * 12.4, z + 20)) for b, e in enumerate((-1, 1))]; m = beam(K, (x + dx, y - 14, z + 59.2), (x + dx, y + 14, z + 59.2), w, 1); [tie(K, m[0], T[a, b][3], (x + dx, y + e * 13, z + 58)) for b, e in enumerate((-1, 1))]; T['c', a] = m
    for e in (-6, 6): m = beam(K, (x - 65, y + e, z + 61.5), (x + 45, y + e, z + 61.5), 2.2, 8, 9e7); tie(K, m[4], T['c', 0][0], (x, y + e, z + 60.4), 9e7); tie(K, m[6], T['c', 1][0], (x + 28, y + e, z + 60.4), 9e7); T['b', e] = m
    a = beam(K, (x + 4, y - 6, z + 62.8), (x + 4, y - 6, z + 84), 1.8, 1) + beam(K, (x + 4, y + 6, z + 62.8), (x + 4, y + 6, z + 84), 1.8, 1); [tie(K, q, T['b', e][5], (x + 4, y + e, z + 62.7), 9e7) for q, e in zip(a, (-6, 6))]
    for e, q in zip((-6, 6), a): s = beam(K, (x + 4, y + e, z + 84), (x - 50, y + e, z + 62.8), .9, 2, 1.5e7); tie(K, s[0], q, (x + 4, y + e, z + 84)); tie(K, s[-1], T['b', e][1], (x - 50, y + e, z + 62.7))
    c = K.box((x + 20, y, z + 65.5), (14., 13.5, 5.), 'white'); [tie(K, c, T['b', e][6], (x + 20, y + e, z + 62.8)) for e in (-6, 6)]; return [T[a, b][0] for a in (0, 1) for b in (0, 1)]
def building(K, x, y, W, D, H, mat, lev=6.):      # every level (two storeys): floor slab in two halves, four corner columns' worth of core, wall panels all round
    n = max(2, int(round(H / lev))); h = H / n; r = K.r; last = {}; t = .7; J = K.J; J0 = len(J)
    for k in range(n):
        z = k * h; w, d = W * (1 - .16 * (k > n * .7)), D * (1 - .16 * (k > n * .7)); fl = [K.box((x + s * w / 4, y, z + h - t / 2), (w / 2 * .985, d * .98, t), 'stud') for s in (-1, 1)]; J.append((*fl, None, 4e7, 3e8, .15)); co = K.box((x, y, z + (h - t) / 2), (w * .24, d * .24, h - t - .05), 'slab'); first = co if k == 0 else first
        [J.append((co, f, (x, y, z + h - t), 9e7, 8e8, .06)) for f in fl]; 'co' in last and J.append((co, last['co'], (x, y, z), 2.2e9 * W * D / 1300, 1.6e10 * (W * D / 1300) ** 1.5, .06)); P = []
        for s in (-1, 1):      # walls: upright panels, two or three to a side
            for u, (L, q) in enumerate(((w, d), (d, w))):
                m = max(1, int(round(L / 15.)))
                for i in range(m):
                    a = -L / 2 + i * L / m; o = np.array([x + a, y + s * q / 2, z]) if u == 0 else np.array([x + s * q / 2, y + a, z]); ex = np.array([1., 0, 0]) if u == 0 else np.array([0, 1., 0]); p = K.part([(0, 0), (L / m * .985, 0), (L / m * .985, h - .06), (0, h - .06)], .5, o, ex, (0, 0, 1.), mat); P.append(p); c = o + ex * L / m / 2
                    f = fl[0 if c[0] < x else 1]; J.append((p, f, tuple(c + [0, 0, h - .3]), 5e7, 4e8, .15)); g = last.get('fl'); g and J.append((p, g[0 if c[0] < x else 1], tuple(c), 5e7, 4e8, .15))
        last = dict(fl=fl, co=co)
    if lev > 10: b0 = K.box((x, y, -2.2), (W * .24, D * .24, 4.2), 'slab'); J.append((b0, first, (x, y, 0.), 2.2e9 * W * D / 1300, 1.6e10 * (W * D / 1300) ** 1.5, .06))      # foundation
    q = max(1., h / 6.2); wk = .6 if lev > 10 else 1.; J[J0:] = [(a, b, p, F * q * (1. if F < 6e7 else q) * wk, T * q * q * (1. if F < 6e7 else q) * wk, e) for a, b, p, F, T, e in J[J0:]]
WD = {}
def pier(K):      # 40 km/h, cruising speed, into the container terminal: a quay of concrete blocks with cranes on it
    P = ship(K, -408.); r = K.r; blocks(K, (44, 96), (-120, 120), 0., 21., (13, 20, 21), F=8e6)
    for x in np.arange(4., 44, 8):      # open wharf, as container quays are built: a deck 1.8 m thick on concrete piles
        for y in np.arange(-115., 116, 10): d = K.box((x, y, 20.1), (7.9, 9.9, 1.75), 'slab'); a = K.box((x, y, .75), (1.5, 1.5, 1.4), 'slab'); b = K.box((x, y, 10.3), (1.5, 1.5, 17.6), 'slab'); K.J.append((a, b, (x, y, 1.5), 5e7, 9e7, .05)); K.J.append((b, d, (x, y, 19.15), 5e7, 9e7, .05)); WD[round(x), round(y)] = d
    for (x, y), d in WD.items(): [K.J.append((d, WD[k], None, 2.5e7, 6e7, .06)) for k in ((x + 8, y), (x, y + 10)) if k in WD]
    for y in (-62., 8., 74.): crane(K, 3.4, y, 21.05)
    for i in range(4):
        for j in range(26):
            for k in range(int(r.integers(2, 6))): K.box((44 + i * 12.6 + 6.3, (j - 12.5) * 2.9 * 1.5 + 3, 21.1 + (k + .5) * 2.62), (12.2, 2.44, 2.6), CM[int(r.choice(5, p=[.3, .22, .2, .18, .1]))])
    return dict(P=P, v=40 / 3.6, sea=16., dom=((-330, -132, 0), (47, 132, 48)), h=1.6, dt=8e-4, fixx=lambda X: ((X[:, 0] > 44) & (X[:, 2] < 21)) | (X[:, 2] < 1.4) & (X[:, 0] > 0), frames=270)
def bridge(K):      # 100 km/h into a cable-stayed road bridge, deck 54 m above the seabed, pylon 175 m
    P = ship(K, -432.); r = K.r; xb = 20.; I = []
    for s in (-1, 1): I.append(blocks(K, (xb + s * 16 - 4, xb + s * 16 + 4), (-5, 5), 0., 176., (8, 10, 11), F=6e6))
    top = {}
    for z in (46., 172.): m = K.box((xb, 0, z), (23.6, 7., 5.), 'slab'); [K.J.append((m, I[a][0, 0, int(z // 11)], (xb + s_ * 12, 0, z), 9e8, 6e9, .05)) for a, s_ in ((0, -1), (1, 1))]
    D = {}
    for j in range(-26, 26): D[j] = K.box((xb, (j + .5) * 10., 54.), (23., 9.9, 1.8), 'stud')
    for j in range(-26, 25): K.J.append((D[j], D[j + 1], (xb, (j + 1) * 10., 54.), 2e8, 6e8, .15))
    m = K.box((xb, 0, 50.7), (23.6, 7., 3.), 'slab'); [K.J.append((m, I[a][0, 0, 4], (xb + s_ * 12, 0, 50.7), 6e8, 3e9, .05)) for a, s_ in ((0, -1), (1, 1))]; [K.J.append((m, D[j], (xb, (j + .5) * 5, 52.6), 8e7, 3e8, .1)) for j in (-1, 0)]
    for s in (-1, 1):
        for a, dx in enumerate((-16, 16)):
            for n in range(1, 13):      # stay cables: rods that carry pull until they snap
                j = s * n * 2 + (0 if s > 0 else -1); y = (j + .5) * 10.; zt = 110. + n * 4.6; e0, e1 = (xb + dx * .97, s * 4.6, zt), (xb + dx * .66, y, 55.); c = beam(K, e0, e1, .55, max(2, int(n / 2) + 1), 1.4e7); [K.J.__setitem__(-1 - u, (*K.J[-1 - u][:3], 1.4e7, 2e6, .8)) for u in range(max(1, int(n / 2)))]; tie(K, c[0], I[a][0, 0, min(15, int(zt // 11))], e0, 1.4e7); tie(K, c[-1], D[j], e1, 1.4e7)
    for s in (-1, 1): e = blocks(K, (xb - 7, xb + 7), (s * 255 - 5, s * 255 + 5), 0., 52.9, (14, 10, 13)); K.J.append((e[0, 0, 3], D[25 if s > 0 else -26], None, 3e7, 1e8, .1))
    for j in range(-22, 22):      # traffic
        if r.random() < .8: K.box((xb + r.choice([-7, -3, 3, 7]), (j + r.uniform(.2, .8)) * 10., 55.8), (2.2, r.choice([4.8, 4.8, 12.]), 1.7), CM[int(r.integers(0, 5))])
    return dict(P=P, v=100 / 3.6, sea=16., dom=((-250, -110, 0), (250, 110, 60)), h=1.7, dt=6e-4, fixx=lambda X: (np.abs(X[:, 1]) > 249), frames=270)
def city(K):      # 1,000 km/h: it planes, leaves the sea and goes through the waterfront. Streets at z = 0, sea 2 m higher behind a sea wall
    P = ship(K, -640.); r = K.r; blocks(K, (0, 8), (-300, 300), 0., 5., (8, 12, 5))
    for i in range(17):
        for j in range(-5, 6):
            x, y = 60 + i * 56 + r.uniform(-4, 4), j * 54. + r.uniform(-4, 4); H = float(np.clip(r.lognormal(math.log(24 + 62 * math.exp(-((x - 480) / 330.) ** 2 - (y / 200.) ** 2)), .4), 12, 170)); building(K, x, y, r.uniform(28, 40), r.uniform(28, 40), H, ('white', 'glass', 'brick')[int(r.choice(3, p=[.4, .35, .25]))])
    return dict(P=P, r=.95, v=1000 / 3.6, sea=2., dom=((-420, -210, -14), (600, 210, 88)), h=3., dt=3e-4, fixx=lambda X: np.zeros(len(X), bool), frames=210, bed=lambda c: np.where(c[..., 0] < 0, c[..., 2] + 14, np.where(c[..., 2] > 0, np.minimum(c[..., 2], 1e3), np.maximum(-c[..., 0], c[..., 2]))), pour=((-420, -210, -14), (-2, 210, 2.)))
def harbour(K):      # 10,000 km/h into the harbour basin, 30 m deep. Street level 0, sea 3 m below. Nothing holds the ship together but its own steel: the water drags on every plate
    P = ship(K, -1010.); r = K.r
    for i in list(range(len(K.X))): K.X[i] = K.X[i] + np.array([0, 0, -19.])
    n0 = len(K.X); blocks(K, (300, 316), (-400, 400), -8., 0., (16, 16, 8), F=8e6); [crane(K, 306., y, .05) for y in (-300., -190., 170., 290.)]
    for i in range(7):
        for j in range(-6, 7):
            x, y = 390 + i * 58 + r.uniform(-4, 4), j * 60. + r.uniform(-4, 4); building(K, x, y, r.uniform(30, 42), r.uniform(30, 42), float(np.clip(r.lognormal(math.log(34 + 80 * math.exp(-(y / 170.) ** 2) * min(1, i / 2.5)), .4), 14, 190)), ('white', 'glass', 'brick')[int(r.choice(3, p=[.4, .35, .25]))], 7.)
    bed = lambda c: np.where(c[..., 0] < 300, c[..., 2] + 33, np.where(c[..., 2] > 0, c[..., 2], np.maximum(300 - c[..., 0], c[..., 2])))
    return dict(P=P, r=1.05, v=10000 / 3.6, sea=-3., dom=((-640, -430, -33), (840, 430, 420)), h=4.5, dt=2.5e-4, fixx=lambda X: X[:, 2] < 0, frames=210, bed=bed, pour=((-640, -430, -33), (299, 430, -3.)), wetship=1, floor=0.)
Rc, Dc = 1722., 574.      # cavity blown into the sea by 7.7e16 J (Ward and Asphaug 2000 shape; numbers from big_calc.py)
def mega(K):      # 100,000 km/h = 18 Mt of TNT, 3.3 km offshore in 500 m of water. The run starts when the cavity is open: its rim stands Dc high at 1.41 Rc and is still running outwards at sqrt(g Dc)
    r = K.r
    for i in range(12):
        for j in range(-9, 10):
            x, y = 40 + i * 74 + r.uniform(-6, 6), j * 72. + r.uniform(-6, 6); H = float(np.clip(r.lognormal(math.log(46 + 210 * math.exp(-((x - 330) / 300.) ** 2 - (y / 270.) ** 2)), .35), 24, 400)); building(K, x, y, r.uniform(38, 50), r.uniform(38, 50), H, ('white', 'glass', 'brick')[int(r.choice(3, p=[.35, .45, .2]))], 13.)
    floor = lambda x: np.interp(x, [-900, -60, -20], [-500, -30, 0]); cx = -900 - math.sqrt(2) * Rc
    def top(x, y): q = np.hypot(x - cx, y); return np.where(q < math.sqrt(2) * Rc, -Dc * (1 - (q / Rc) ** 2), Dc * np.exp(-((q - math.sqrt(2) * Rc) / 130.) ** 2))
    def vel(X): q = np.hypot(X[:, 0] - cx, X[:, 1]); k = math.sqrt(9.81 * Dc) * np.clip((q - 1100) / 1100, 0, 1) * np.where(q < math.sqrt(2) * Rc, 1, np.exp(-((q - math.sqrt(2) * Rc) / 160.) ** 2)); return np.stack([(X[:, 0] - cx) / q * k, X[:, 1] / q * k, 0 * q], 1)
    return dict(P=None, r=1.7, v=0., sea=-3., dom=((-1700, -720, -500), (980, 720, 700)), h=8.5, dt=1.2e-3, fixx=lambda X: X[:, 2] < -1, frames=400, bed=lambda c: c[..., 2] - floor(c[..., 0]), sheet=(floor, top, vel), floor=0.)
SC = dict(pier=pier, bridge=bridge, city=city, harbour=harbour, mega=mega)
V1 = wp.array(dtype=wp.vec3)
@wp.kernel
def soak(x: V1, v: V1, m: wp.array(dtype=wp.float32), vol: wp.array(dtype=wp.float32), ar: wp.array(dtype=wp.float32), q: wp.array(dtype=wp.quat), dry: wp.array(dtype=wp.int32), u0: FM.F3, u1: FM.F3, u2: FM.F3, n: FM.F3, lo: wp.vec3, h: wp.float32, rest: wp.float32, dt: wp.float32, F: V1, att: wp.array(dtype=wp.int32), face: wp.int32):      # water on loose pieces: lift and drag, by how wet the place is
    i = wp.tid(); F[i] = wp.vec3(0.0); p = (x[i] - lo) / h
    if dry[i] == 1 or p[0] < 1.0 or p[1] < 1.0 or p[2] < 0.0 or p[0] > float(n.shape[0]) - 2.0 or p[1] > float(n.shape[1]) - 2.0 or p[2] > float(n.shape[2]) - 2.0: return
    f = wp.min(1.0, FM.tri(n, p[0] - .5, p[1] - .5, p[2] - .5) / rest); D = wp.vec3(0.0)
    if f >= .03: a = FM.gat(u0, 0, x[i], lo, h); b = FM.gat(u1, 1, x[i], lo, h); c = FM.gat(u2, 2, x[i], lo, h); r = wp.vec3(a[0], b[0], c[0]) - v[i]; D = r * (550.0 * ar[i] * wp.length(r) * f)
    if face == 1:      # water standing against the piece from outside: what bears down on it from each side and from above
        for k in range(5):
            o = wp.vec3(0.0, 0.0, 1.0)
            if k < 4: o = wp.vec3(wp.cos(1.5707963 * float(k)), wp.sin(1.5707963 * float(k)), 0.0)
            y = x[i] + o * (2.4 * h); t = (y - lo) / h
            if t[0] < 1.0 or t[1] < 1.0 or t[2] < 0.0 or t[0] > float(n.shape[0]) - 2.0 or t[1] > float(n.shape[1]) - 2.0 or t[2] > float(n.shape[2]) - 2.0: continue
            g = wp.min(1.0, FM.tri(n, t[0] - .5, t[1] - .5, t[2] - .5) / rest)
            if g < .1: continue
            a = FM.gat(u0, 0, y, lo, h); b = FM.gat(u1, 1, y, lo, h); c = FM.gat(u2, 2, y, lo, h); w = wp.dot(wp.vec3(a[0], b[0], c[0]) - v[i], o)
            if w < 0.0: D = D - o * (550.0 * ar[i] * w * w * g)
    l = wp.length(wp.vec3(D)); sp = wp.sqrt(l / (550.0 * ar[i] + 1.0)); lm = wp.where(att[i] > 0, 9.0, .9) * m[i] / dt * sp      # a piece still held by its building takes the full pressure
    if l > lm: D = D * (lm / l)
    F[i] = D + wp.vec3(0.0, 0.0, 9810.0 * wp.min(vol[i], m[i] / 550.0) * f)
@wp.kernel
def churn(x: V1, v: V1, on: wp.array(dtype=wp.int32), foam: wp.array(dtype=wp.float32), n: FM.F3, lo: wp.vec3, h: wp.float32, rest: wp.float32, dt: wp.float32):      # fast water that is torn open takes in air and turns white
    i = wp.tid()
    if on[i] == 0: return
    p = (x[i] - lo) / h; f = FM.tri(n, p[0] - .5, p[1] - .5, p[2] - .5) / rest; g = FM.tri(n, p[0] - .5, p[1] - .5, p[2] + 1.0) / rest; w = wp.clamp((wp.length(v[i]) - 25.0) / 40.0, 0.0, 1.0) * wp.clamp((1.0 - wp.min(f, g)) / .6, 0.0, 1.0); foam[i] = wp.max(foam[i], wp.min(.34, foam[i] + w * dt * .35))
@wp.kernel
def shove(x: V1, v: V1, on: wp.array(dtype=wp.int32), foam: wp.array(dtype=wp.float32), g: wp.uint64, y: V1, so: wp.array(dtype=wp.int32), bx: V1, bv: V1, bw: V1, dry: wp.array(dtype=wp.int32), R: wp.float32):      # pieces falling in or sliding through push the water out of their way
    i = wp.tid()
    if on[i] == 0: return
    Q = wp.hash_grid_query(g, x[i], R); j = wp.int32(0); s = wp.vec3(0.0); c = float(0.0)
    while wp.hash_grid_query_next(Q, j):
        d = x[i] - y[j]; l = wp.length(d); b = so[j]
        if l < R and dry[b] == 0: e = d / (l + 1.0e-4); u = bv[b] + wp.cross(bw[b], y[j] - bx[b]); k = 1.0 - l / R; w = v[i] - u; n = wp.dot(w, e); s = s + (e * wp.max(0.0, -n)) * k; c = c + k
    if c > 0.0: v[i] = v[i] + s / c; foam[i] = wp.min(1.0, foam[i] + .02 * wp.length(s / c))
def main(name, out, N=None):
    os.makedirs(out, exist_ok=True); t0 = time.time(); K = B.Kit(7); c = SC[name](K); P = c['P']; A = K.arrays(r=c.get('r', 1.05), reach=-9.); n = len(A['X']); M = A['M']; P = P or dict(hull=[], cargo=[], tower=[], cont=[]); sh = np.concatenate([np.array(P[k], int) for k in ('hull', 'cargo', 'tower', 'cont')]).astype(int); tag = np.zeros(n, 'i4')
    for t, k in enumerate(('hull', 'cargo', 'tower', 'cont')): tag[P[k]] = t + 1
    rho = np.array([B.MAT[B.NAMES[k]][0] for k in A['mat']]); new = np.where(tag == 0, np.where(rho == 7850, 330., np.minimum(rho, 2400.)), 0); isc = (tag == 4) | ((tag == 0) & (np.abs(A['T'] - 2.6) < .01)); V = A['A'] * A['T']; tm = np.where(tag == 0, new * V, 0.); tm[isc] = 1.4e4; tm[tag == 3] = V[tag == 3] * 190.; tm[tag == 1] = V[tag == 1] * 1900.      # hull plates drawn 0.8 m thick stand for 25 mm of steel with its frames
    if name in ('city', 'harbour', 'mega'): k = (tag == 0) & (A['mat'] != B.NAMES.index('steel')) & ~isc; tm[k] = V[k] * np.where(A['mat'][k] == B.NAMES.index('stud'), 900., np.where(A['mat'][k] == B.NAMES.index('slab'), 500., 700.))      # slabs, a hollow core, walls drawn 0.5 m thick
    if len(sh): tm[tag == 2] = (MS - tm[(tag > 0) & (tag != 2)].sum()) / (tag == 2).sum()
    f = tm / M; A['M'] = tm; A['I'] = A['I'] * f[:, None]; A['I'] = np.maximum(A['I'], .35 * A['I'].max(1, keepdims=True));      # (long thin parts: joints take their stiffness from the smallest inertia, which made cables act like rubber)
    A['fix'] = c['fixx'](A['X']) & (tag == 0)
    name != 'bridge' and A.update(flex=(.04, .01)); W = B.World(A, dt=c['dt'], mu=.4, floor=c.get('floor', 0.)); W.gmu = dict(city=.12, harbour=.5, mega=.5).get(name, 0.); W.settle(.5); v = W.v.numpy(); v[sh] = [c['v'], 0, 0]; W.v.assign(v); print(name, 'parts', n, 'balls', len(A['s']), 'joints', len(A['ja']), 'ship %.0f t' % (tm[sh].sum() / 1e3), 'set', round(time.time() - t0), 's', flush=True)
    lo, hi = c['dom']; h = c['h']; F = FM.Foam(lo, hi, h, int(1.35 * np.prod([(b - a) / h for a, b in zip(lo[:2], hi[:2])]) * ((c['sea'] - lo[2]) / h) * 8 * (1.25 if 'sheet' in c else 1)), bodies=4, foamlife=45. if name == 'mega' else 6.); C = F.centres(); sd = c['bed'](C) if 'bed' in c else C[..., 2] - lo[2]; sd = np.minimum.reduce([sd] + [q for a in (0, 1) for q in (C[..., a] - lo[a] - 2 * h, hi[a] - 2 * h - C[..., a]) if not ('bed' in c and a == 0 and q[-1, 0, 0] < q[0, 0, 0])]); F.sd = wp.array(sd.astype('f4'), dtype=wp.float32, device=F.d); a, b = c.get('pour', ((lo[0] + h, lo[1] + h, lo[2]), (hi[0] - h, hi[1] - h, c['sea']))); a = np.maximum(a, np.array(lo) + [h * 2.1, h * 2.1, 0]); b = np.minimum(b, np.array(hi) - [h * 2.1, h * 2.1, 0]); 
    if 'sheet' in c:      # a sea whose top is not flat
        fl, tp, ve = c['sheet']; g = h / 2; xs, ys, zs = [np.arange(p + 2.1 * h + g / 2, q - 2.1 * h, g) for p, q in zip(lo, hi)]; zs = np.arange(lo[2] + g / 2, hi[2], g); XX, YY = np.meshgrid(xs, ys, indexing='ij'); T_, B_ = tp(XX, YY), fl(XX)
        for z in zs: k = (z < np.where(XX < -20, T_, -1e9)) & (z > B_); q = np.stack([XX[k], YY[k], np.full(k.sum(), z)], 1); fm = np.clip(1 - (T_[k] - z) / 30., 0, 1) * np.clip((T_[k] - 60) / 200., 0, 1) * .3; len(q) and F.add(q + F.rng.uniform(-.2, .2, q.shape) * g, ve(q), foam=fm)
    else: FM.fill(F, a, b)
    x = F.x.numpy()[:F.N]; X0 = A['X'][sh].min(0)[0] if len(sh) else 1e9; on = F.on.numpy(); on[:F.N][(x[:, 0] > X0) & (x[:, 0] < X0 + L_) & (np.abs(x[:, 1]) < 30 * np.minimum(1, (np.maximum(0, X0 + L_ - x[:, 0]) / 62) ** .62))] = 0; F.on.assign(on); print('water', F.N, 'cells', np.prod(F.n), flush=True)
    dry = wp.array(((tag == 1) | (tag == 2)).astype('i4') * (0 if c.get('wetship') else 1), dtype=wp.int32, device=W.d); vol = wp.array(V.astype('f4'), dtype=wp.float32, device=W.d); ar = wp.array((np.stack([A['A'], np.sqrt(A['A']) * A['T']], 1).mean(1)).astype('f4'), dtype=wp.float32, device=W.d); wm = wp.array(tm.astype('f4'), dtype=wp.float32, device=W.d)
    np.savez(out + '/geo.npz', f0=0, b=-1, U=c['v'], tag=tag, isc=isc, sea=c['sea'], lo=lo, hi=hi, h=h, **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')}); N = N or c['frames']; keel = np.array(P['cargo']); hash_ = wp.HashGrid(128, 128, 32, W.d)
    froth = name == 'mega'; ja_, jb_ = A['ja'], A['jb']; held = lambda: (lambda on: wp.array((np.bincount(ja_[on], minlength=n) + np.bincount(jb_[on], minlength=n)).astype('i4'), dtype=wp.int32, device=W.d))(W.on.numpy() > 0)
    def body():
        if not len(keel): return np.zeros(3), np.zeros(3)
        x, v = W.x.numpy()[keel], W.v.numpy()[keel]; p = np.median(x, 0) + [15., 0, 0]; u = np.median(v, 0); p[0] += 0.; q = np.sin(math.pi / 8), np.cos(math.pi / 8); zc = (W.floor + 15.) if name != 'harbour' else -4.
        if name == 'harbour' and np.linalg.norm(u) < 250: F.body([]); return p, u      # by now it is loose scrap
        F.body([dict(kind=1, p=(p[0] - 14, p[1], zc), v=u, b=(172., 29.5, 15.)), dict(kind=1, p=(p[0] + 158, p[1], zc), q=(0, 0, q[0], q[1]), v=u, b=(21., 21., 15.))]); return p, u
    for f in range(N):
        body(); vm = max(8., float(np.quantile(np.linalg.norm(F.v.numpy()[:F.N][::97], axis=1), .999)), c['v'] * .7 if name != 'harbour' else float(np.linalg.norm(body()[1]))); ns = max(1, int(math.ceil(vm / 30 / (1.6 * h)))); T = 1 / 30 / ns
        for s in range(ns):
            if name == 'harbour': body()
            F.step(T, its=36); wp.launch(soak, n, [W.x, W.v, wm, vol, ar, W.q, dry, *F.u, F.cnt, wp.vec3(*F.lo), h, float(F.ppc), T, W.ext, held(), int(name == 'mega')], device=W.d); froth and wp.launch(churn, max(1, F.N), [F.x, F.v, F.on, F.foam, F.cnt, wp.vec3(*F.lo), h, float(F.ppc), T], device=W.d); W.run(T); wp.launch(B.place, len(A['s']), [W.s, W.so, W.x, W.q, W.y], device=W.d); hash_.build(W.y, h * 1.3); wp.launch(shove, max(1, F.N), [F.x, F.v, F.on, F.foam, hash_.id, W.y, W.so, W.x, W.v, W.w, dry, h * 1.3], device=W.d)
        save(f'{out}/{f:04d}.npz', W, F, f)
        if f % 30 == 0 or f == N - 1: p, u = body(); x = W.x.numpy(); print(f, round(time.time() - t0), 's bow', round(float(p[0] + 187), 1), 'speed', round(float(u[0]) * 3.6, 1), 'joints broken', round(1 - W.on.numpy().mean(), 3), 'moved >2 m', round(float((np.linalg.norm(x - A['X'], axis=1)[tag == 0] > 2).mean()), 3), 'steps', ns, 'water', int(F.on.numpy()[:F.N].sum()), 'top drop %.0f m' % F.x.numpy()[:F.N][F.on.numpy()[:F.N] > 0][:, 2].max(), flush=True)
def save(p, W, F, f, nd=260000):      # pieces, the filled share of each water cell, foam per cell, and lone drops
    d = {}
    if W is not None: x, q, on = W.state(); d = dict(x=x.astype('f4'), q=(q * 32767).astype('i2'), on=np.packbits(on.astype(bool)), v=np.clip(W.v.numpy(), -3e4, 3e4).astype('f2'))
    x, v, fo, _ = F.get(); c = F.cnt.numpy() / F.ppc; g = np.clip(((x - F.lo) / F.h).astype(int), 0, np.array(F.n) - 1); k = c[g[:, 0], g[:, 1], g[:, 2]] < .35; i = np.flatnonzero(k); i = i[np.argsort(i * 7919 % 1000003)][:nd]; top = 1 + int(np.flatnonzero((c > .1).any((0, 1))).max()) if (c > .1).any() else 1
    ff = np.zeros(F.n, 'f4'); np.add.at(ff, (g[:, 0], g[:, 1], g[:, 2]), fo); ff /= np.maximum(1, c * F.ppc); np.savez_compressed(p, c=np.clip(c[:, :, :top] * 120, 0, 255).astype('u1'), fo=np.clip(ff[:, :, :top] * 255, 0, 255).astype('u1'), d=x[i].astype('f4'), dv=v[i].astype('f2'), **d)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
