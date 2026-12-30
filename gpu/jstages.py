"""The stages of long-form #14: size, town, terrain, length of the simulation. The plane flies along +y and touches down at y = 0."""
import os, math, numpy as np; from towns import Kit, house, tower
ROOT = os.path.dirname(os.path.abspath(__file__)) + '/../out/jj'
def shed(K, x, y, w, d, H, r, s=6.):      # cargo shed: steel sheets on a frame, roof in panels
    st = 9e3; P = {}
    for a in (0, 1):
        L = d if a == 0 else w; m = max(2, int(round(L / s)))
        for g in (-1, 1):
            for i in range(m): e = (i + .5) / m - .5; c = (x + g * w / 2, y + e * L) if a == 0 else (x + e * L, y + g * d / 2); q = K.put((*c, H / 4), (.25, L / m, H / 2) if a == 0 else (L / m, .25, H / 2), -1, 60., 4, st); P[a, g, i] = K.put((*c, H * .75), (.25, L / m, H / 2) if a == 0 else (L / m, .25, H / 2), q, 60., 4, st)
    m, n = max(2, int(round(w / s))), max(2, int(round(d / s)))
    for i in range(m):
        for j in range(n): K.put((x + ((i + .5) / m - .5) * w, y + ((j + .5) / n - .5) * d, H + .1), (w / m, d / n, .25), P[1, -1 if j < n / 2 else 1, min(i, m - 1)], 50., 5, st * .6)
    K.n += 1
def lorry(K, x, y, r, a=0.): s = (2.5, 9., 2.8) if a == 0 else (9., 2.5, 2.8); K.put((x, y, 2.5), s, -1, 900., 9, 3e4); K.put((x + (0 if a == 0 else 6.), y + (6. if a == 0 else 0), 1.7), (2.4, 2.4, 2.8), -1, 900., 9, 3e4); K.n += 1
def airport1():
    K = Kit(); r = np.random.default_rng(3)
    for i in range(-24, 25): K.put((i * 5., 405., 1.3), (4.9, .12, 2.6), -1, 12., 10, 4e3); K.n += 1
    for x, y in ((-44, 492), (0, 486), (44, 492), (-44, 560), (0, 552), (44, 560), (-94, 520), (94, 520), (-94, 590), (94, 590)): shed(K, x, y, 38., 48., 9.2, r, 2.8)
    for i in range(26): lorry(K, -90 + 15 * (i % 13) + r.uniform(-1, 1), 436. + 16 * (i // 13), r)
    return K.out()
def airport3():
    K = Kit(); r = np.random.default_rng(5)
    for i in range(-9, 10): tower(K, i * 34., 640. + 10 * abs(i), np.array([33.6, 26.]), 16., r, 8.)      # terminal, a third of a kilometre of glass and concrete
    for x in (-190., 190.): tower(K, x, 560., np.array([14., 14.]), 58., r, 8.); tower(K, x, 560., np.array([22., 22.]), 9., r, 9.)
    for x, y in [(i * 62., 760. + 78 * j) for i in range(-4, 5) for j in range(4)]: shed(K, x, y, 52., 60., 14., r, 8.)
    for i in range(60): lorry(K, -300 + 20 * (i % 30) + r.uniform(-3, 3), 590. - 480 * 0 + 14 * (i // 30), r)
    return K.out()
flat = None
ROAD = [(.3, (.05, .048, .045)), (.55, (.10, .095, .09)), (.75, (.20, .19, .175))]
STAGE = dict(
    k1=dict(sink=5.2, reach=2.3, grind=1.6e-2, scar=ROAD, box=([-150, -60, 0], [150, 840, 66]), cell=3., soil=lambda x, y: ((np.abs(x) > 31) | (y > 361)) * ((y < 412) | (np.abs(x) > 170)) * 1., scourq=8e-6, k=1., h=.40, T=11., FT=1 / 30, town=airport1, ground=(-60, 60, -160, 780), mu=.42, bear=(6e6, 0.), y0=60., lead=1.6),
    k3=dict(sink=4.5, reach=4.2, grind=1.4e-2, scar=ROAD, box=([-360, -80, 0], [360, 1500, 150]), cell=6., soil=lambda x, y: ((np.abs(x) > 420) | (y < 200)) * .7, scourq=8e-6, k=3., h=.36, T=13., FT=1 / 30, town=airport3, ground=(-160, 160, -300, 1500), mu=.42, bear=(5e6, 0.), y0=150., lead=1.6, parked=[(-95, 540, 1.6), (-20, 535, 1.5), (60, 540, 1.65), (130, 545, 1.5)]))
def lite(K, x, y, r, w, d, n=2):      # a house in seven pieces, for where the camera is far off
    st = 2500 * math.exp(r.uniform(0, .9)); H = 2.8 * n; q = [K.put((x + a * w / 2, y + b * d / 2, H / 2), (.2, d, H) if a else (w, .2, H), -1, 60., 4, st) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1))]; p = .62; l = (d / 2 + .5) / math.cos(p)
    for g in (-1, 1): K.put((x, y + g * (d / 2 + .5 - l / 2 * math.cos(p)), H + l / 2 * math.sin(p)), (w + .8, l, .2), q[2 + (g > 0)], 35., 5, st * .7, (-g * p, 0, 0))
    K.put((x, y, H - .2), (w - .5, d - .5, .25), q[0], 60., 2, st); K.n += 1
CLOSE10 = [(-60, 900, 260), (250, 1450, 230)]      # full houses here: x, y, radius
def town10():
    K = Kit(); r = np.random.default_rng(12)
    for i in range(-15, 15):
        for j in range(-12, 205):
            x, y = (i + .5) * 46., (j + .5) * 17.
            if abs(x) < 95 and 1560 < y < 1700: continue
            if 1750 < y < 2350 and abs(x) < 420: continue
            for q in (-9., 9.):
                if r.random() < .05: continue
                X, Y_ = x + q + r.uniform(-1, 1), y + r.uniform(-1, 1); w, d, n = r.uniform(8.5, 11), r.uniform(8, 11), int(r.integers(1, 3))
                if any(math.hypot(X - a, Y_ - b) < c for a, b, c in CLOSE10) and abs(X) < 330: house(K, X, Y_, r, w, d, n, 2.4)
                else: lite(K, X, Y_, r, w, d, n)
    for i in range(-3, 4):
        for j in range(5): (abs(i) + abs(j) > 0) and tower(K, i * 118. + r.uniform(-8, 8), 1800. + 118 * j, r.uniform(22, 40, 2), r.uniform(18, 62), r, 9.)
    tower(K, 0, 1625., np.array([70., 40.]), 16., r, 8.); return K.out()
def city30(X1=2050., Y0=-900., Y1=8600., yc=1900., seed=4, near=520.):
    K = Kit(); r = np.random.default_rng(seed); P = 130.
    for i in range(int(-X1 / P), int(X1 / P) + 1):
        for j in range(int(Y0 / P), int(Y1 / P) + 1):
            cx, cy = i * P, j * P
            if r.random() < .05: continue
            core = math.exp(-((cx / 1500.) ** 2 + ((cy - yc) / 1500.) ** 2))
            for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                x, y = cx + a * 27, cy + b * 27; w = r.uniform(26, 46, 2); H = min(430., r.lognormal(math.log(14 + 120 * core), .45) * (1 + 1.2 * (r.random() < .1) * core))
                if abs(x) < near and abs(y - yc) < 1500: tower(K, x, y, w, H, r, 20.)
                else:
                    st = 5e3 * math.exp(r.uniform(0, 1.6)); m = max(1, int(round(H / 45))); h = H / m; q = -1
                    for s in range(m): q = K.put((x, y, (s + .5) * h), (*w, h), q, 200. * min(w), 0, st)
                    K.n += 1
    return K.out()
def city100(X1=7600., Y0=-4000., Y1=26000., yc=9000., seed=9):      # a whole city; every building one to four lumps
    r = np.random.default_rng(seed); P = 130.; g = np.stack(np.meshgrid(np.arange(-X1, X1, P), np.arange(Y0, Y1, P), indexing='ij'), -1).reshape(-1, 2); g = g[r.random(len(g)) > .06]; c = np.concatenate([g + [a * 27, b * 27] for a in (-1, 1) for b in (-1, 1)]); n = len(c); core = np.exp(-((c[:, 0] / 2300) ** 2 + ((c[:, 1] - yc) / 3000) ** 2)) + .7 * np.exp(-(((c[:, 0] + 3800) / 1200) ** 2 + ((c[:, 1] - 17000) / 1500) ** 2)); w = r.uniform(28, 48, (n, 2)); H = np.minimum(r.lognormal(np.log(13 + 130 * core), .45) * (1 + 1.2 * (r.random(n) < .1) * core), 480.); m = np.clip(np.round(H / 80), 1, 5).astype(int); b = np.repeat(np.arange(n), m); s = np.arange(len(b)) - np.repeat(np.cumsum(m) - m, m); h = (H / m)[b]; X = np.c_[c[b], (s + .5) * h]; Z = np.c_[w[b], h]; U = np.where(s > 0, np.arange(len(b)) - 1, -1); st = (5e3 * np.exp(r.uniform(0, 1.6, n)))[b]; return dict(X=X, Z=Z, A0=X * 0, B=b, U=U, MA=200. * Z[:, :2].min(1), KD=np.zeros(len(b), int), ST=st)
def ridge(X, Y, seed=12):      # three mountain ranges across the way, up to about 4 km: ridged noise
    from scipy.ndimage import map_coordinates as mc; r = np.random.default_rng(seed); H = X * 0; a = 1.
    for o in range(9):
        q = 11000. / 2 ** o; g = r.normal(0, 1, (int(90000 / q) + 6, int(130000 / q) + 6)); n = mc(g, [(X + 45000) / q + 1, (Y + 30000) / q + 1], order=3, mode='wrap'); H += a * (1 - np.minimum(1, np.abs(n))) ** 1.7; a *= .52
    s = np.clip((Y - 17000) / 9000, 0, 1); s = s * s * (3 - 2 * s) * (1 - .55 * np.exp(-((Y - 38000) / 3500) ** 2)); s = s + .75 * np.clip((np.abs(X) - 13500) / 6000, 0, 1) * np.clip((20000 - Y) / 8000, 0, 1); return (4600 * (H / 2.05) ** 1.35) * np.minimum(s, 1.) + 25 * H
STAGE.update(
    k10=dict(reach=8.5, k=10., h=.42, T=17., FT=1 / 30, town=town10, ground=(-520, 520, -900, 3900), mu=.45, bear=(1e6, 1.5e5), y0=0., lead=2.4, sink=4., box=([-800, -520, 0], [800, 3500, 330]), cell=14., U=.02, haze=130., dk=1.0, scourq=1.2e-5),
    k30=dict(grind=2e-3, scourq=8e-6, rockdust=.01, k=30., h=.42, T=26., FT=1 / 15, town=city30, ground=(-1500, 1500, -2600, 9600), mu=.45, bear=(1.5e6, 1e5), y0=0., lead=4.5, sink=4., box=([-2100, -1500, 0], [2100, 8700, 1000]), cell=40., U=.02, haze=700., dk=1.3, reach=34.),
    k100=dict(grind=6e-4, scourq=3e-6, rockdust=.004, k=100., h=.42, T=48., FT=1 / 10, town=city100, ground=(-4600, 4600, -8000, 29000), mu=.45, bear=(3e6, 1e5), y0=0., lead=7., sink=4., box=([-7800, -4200, 0], [7800, 26400, 3200]), cell=130., U=.004, haze=2600. * .2, dk=1.6, reach=90.),
    k300=dict(grind=5e-5, scourq=4e-7, rockdust=.0008, k=300., h=.42, T=75., FT=1 / 6, terrain=ridge, ground=(-24000, 24000, -26000, 84000), gc=1.9, mu=.45, bear=(2.5e7, 2.2e4), y0=-9000., lead=10., sink=4., box=([-24000, -14000, 0], [24000, 72000, 11000]), cell=560., U=.002, haze=900., dk=1.6))
def lowland(X, Y, seed=5):      # rolling country, up to 300 m; the 70 km plane never notices it
    from scipy.ndimage import map_coordinates as mc; r = np.random.default_rng(seed); H = X * 0
    for q, a in ((40000., 90.), (17000., 45.), (7000., 22.), (3000., 9.)): g = r.normal(0, 1, (64, 64)); H += a * mc(g, [X / q + 20, Y / q + 20], order=3, mode='wrap')
    return H * np.clip((61000 - np.abs(X)) / 12000, 0, 1) * np.clip((Y + 89000) / 12000, 0, 1) * np.clip((289000 - Y) / 12000, 0, 1)
STAGE['k1000'] = dict(k=1000., h=.42, T=140., FT=.32, terrain=lowland, ground=(-62000, 62000, -90000, 290000), gc=1.9, mu=.45, bear=(5e7, 2.7e4), y0=0., lead=12., sink=4., box=([-70000, -50000, 0], [70000, 260000, 34000]), cell=2000., U=.0006, haze=1500., dk=.0006, grind=1.5e-5, scourq=1e-7, rockdust=.0003, set='k1000')
STAGE['k300']['dk'] = .0012; STAGE['k100']['dk'] = .05; STAGE['k30']['dk'] = .45; STAGE['k10']['dk'] = .6

def merge(*L):      # several towns into one
    o = {q: [] for q in L[0]}; n = b = 0
    for K in L:
        for q in K: v = K[q]; o[q].append(np.where(v >= 0, v + n, -1) if q == 'U' else v + b if q == 'B' else v)
        n += len(K['X']); b += int(K['B'].max()) + 1
    return {q: np.concatenate(v) for q, v in o.items()}
ARENA = 800.
def highway5():      # ten lanes, three bridges over them, lorries and cars, warehouses along both sides, a full-size stadium at the end
    from towns import stadium; A = stadium(330., 5); A['X'] = A['X'] + [0, ARENA, 0]; K = Kit(); r = np.random.default_rng(21)
    for y in (170., 350., 520.):
        for x in np.arange(-66, 67, 12.): K.put((x, y, 7.2), (11.9, 13., 1.3), -1 if abs(x) > 60 else -1, 1800., 6, 2.5e4)
        for x in (-28., -.5, 28.):
            for g in (-4., 4.): K.put((x, y + g, 3.2), (1.3, 1.3, 6.4), -1, 2400., 2, 4e4)
        K.n += 1
    for i in range(230):
        x = r.choice([-20.5, -16.5, -12.5, -8.5, -4.5, 4.5, 8.5, 12.5, 16.5, 20.5]); y = r.uniform(-40, 640)
        if r.random() < .3: lorry(K, x, y, r)
        else: K.put((x, y, .75), (1.9, 4.5, 1.4), -1, 500., 9, 2e4); K.n += 1
    for i in range(-3, 23):
        for g in (-1, 1): K.put((g * 25., i * 28., 6.), (.35, .35, 12.), -1, 900., 10, 1.5e4); K.n += 1
    for i in range(-3, 4):
        if abs(i) < 1: continue
        for j in range(9):
            if r.random() < .1: continue
            x, y = i * 66. + math.copysign(12., i), -30 + j * 70.; shed(K, x, y, 46. + r.uniform(-6, 6), 58. + r.uniform(-8, 8), r.uniform(8, 15), r, 6.)
    for i in range(70): lorry(K, r.choice([-1, 1]) * r.uniform(33, 44), r.uniform(-60, 600), r)
    return merge(K.out(), A)
STAGE['k5'] = dict(k=5., h=.42, T=14., FT=1 / 30, town=highway5, ground=(-260, 260, -500, 2000), mu=.42, bear=(5e6, 5e5), y0=0., lead=1.8, sink=4.4, reach=5.2, box=([-420, -160, 0], [420, 1680, 200]), cell=8., U=.05, haze=160., dk=.14, grind=1.2e-2, scourq=1e-5, scar=ROAD, soil=lambda x, y: (np.abs(x) > 30) * .7)

STAGE['k30']['dk'] = .012; STAGE['k10']['dk'] = .022; STAGE['k100']['dk'] = .005; STAGE['k1']['dk'] = .2; STAGE['k3']['dk'] = .25
# ---- Short #201: a skyscraper falls along +y across a city; k = height / 70, so its top is at 70 in camera units
def clear(K, r, B=None):      # nothing stands where the tower stands
    b = K['B']; c = np.zeros((b.max() + 1, 3)); n = np.bincount(b, minlength=len(c)); [np.add.at(c[:, i], b, K['X'][:, i]) for i in (0, 1)]; c /= np.maximum(n, 1)[:, None]; bad = (np.abs(c[:, 0]) < r) & (np.abs(c[:, 1]) < r); K['X'][bad[b]] = K['X'][bad[b]] * [1, 1, 0] + [0, 0, -4000.]; return K
def town200():
    K = Kit(); r = np.random.default_rng(31)
    for i in range(-5, 6):
        for j in range(-3, 10):
            for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                x, y = i * 78. + a * 17, 22 + j * 78. + b * 17; w = r.uniform(23, 30, 2); H = float(np.clip(r.lognormal(math.log(36), .5), 14, 120))
                if abs(x) < 34 and abs(y) < 48: continue
                if abs(x) < 70 and -30 < y < 330: tower(K, x, y, w, min(H, 85.), r, 7.5)
                else: tower(K, x, y, w, H, r, 15.)
    return K.out()
def town828(): return clear(city30(620., -420., 1500., 500., 41, 175.), 110.)
def town3k(): return clear(city30(1700., -1000., 4700., 1500., 42, 60.), 330.)
def town10k(): return clear(city100(4600., -3000., 14500., 6000., 43), 1000.)
_T = dict(skin=1, nolift=1, set='tower', mu=.5, soil=None)
for n_, S_, tw, b_, c_, dk_ in (('t200', 200., town200, ([-300, -150, 0], [300, 560, 260]), 6., .35), ('t828', 828., town828, ([-620, -420, 0], [620, 1500, 1000]), 21., .25), ('t3k', 3000., town3k, ([-1700, -1000, 0], [1700, 4700, 3500]), 70., .12), ('t10k', 10000., town10k, ([-4600, -3000, 0], [4600, 14500, 11500]), 230., .05)):
    STAGE[n_] = dict(k=S_ / 70., town=tw, box=b_, cell=c_, dk=dk_, reach=1.25 * S_ / 65., U=.05 if S_ < 300 else .02 if S_ < 3000 else .004, haze=(160. if S_ < 300 else 500. if S_ < 1000 else 700. if S_ < 3500 else 520.), skin=1, nolift=1, set='tower', grind=3e-4, scourq=0., T=1., FT=dict(t200=1 / 30, t828=1 / 15, t3k=1 / 8, t10k=1 / 5)[n_], ground=(0, 0, 0, 0))
