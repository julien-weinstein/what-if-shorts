"""Places the tornado of long-form #11 goes through, built from parts that bend and break (build.py). Each returns what nado.py needs.
   prop(..) = a solid thing that stays whole in the simulation (tank car, car, bale) and is drawn with a detailed shape; fuel props burst when hit hard: fireball size from the measured rule for tank bursts,
   D = 5.8 m^(1/3) metres, lasting .45 m^(1/3) seconds (m = kg of fuel); push on things around it = 200 W^(2/3) / r Pa s (Sadovsky, W = kg of TNT; a burst rail tank is worth about 300)."""
import math, numpy as np, build as B
KIND = ['bale', 'car', 'tanker', 'tankcar', 'column', 'sphere', 'pump', 'boxcar']
def prop(K, kind, c, L, W, H, mass, yaw=0., fuel=0., tnt=0.):
    i = K.box(c, (L, W, H), 'body', yaw); K.props.append((i, KIND.index(kind), L, W, H, mass, fuel, tnt)); return i
def shed(K, at, W, D, H, up, skin='board', bay=3., rise=3., roof='board', cw=.2):      # big gabled building: frames every few metres, skin and roof of long boards or sheets
    x0, y0 = at; n = max(2, int(round(D / bay))); st = 'steel' if skin == 'sheet' else 'stud'; ys = np.linspace(-D / 2, D / 2, n + 1) + y0; w = .28 if skin == 'board' else 1.0; t = .025 if skin == 'board' else .0012; seg = 2.2 if skin == 'board' else 3.; sl = math.hypot(W / 2, rise)
    for y in ys:
        for s in (-1, 1): K.plank((x0 + s * W / 2, y, 0), (x0 + s * W / 2, y, H), cw, cw * (.6 if st == 'steel' else 1) * (.12 if st == 'steel' else 1), (1, 0, 0), st, 2.); K.plank((x0 + s * W / 2, y, H + .06), (x0 + s * .1, y, H + rise + .06), cw, cw * (.1 if st == 'steel' else .5), (0, 1, 0), st, 2.)
        K.plank((x0 - W / 2, y, H - .1), (x0 + W / 2, y, H - .1), cw, cw * (.1 if st == 'steel' else .4), (0, 1, 0), st, 2.4)
    for s in (-1, 1):
        for z in np.linspace(.4, H - .3, 3): K.plank((x0 + s * (W / 2 + .12), y0 - D / 2, z), (x0 + s * (W / 2 + .12), y0 + D / 2, z), .12, .05 if st == 'stud' else .012, (1, 0, 0), st, bay)
        for y in np.arange(-D / 2 + w / 2, D / 2, w * 1.02): K.plank((x0 + s * (W / 2 + .17), y0 + y, .05), (x0 + s * (W / 2 + .17), y0 + y, H), w, t, (1, 0, 0), skin, seg)
        nrm = np.array([s * rise, 0, W / 2]) / sl
        for u in np.linspace(.08, .95, 4): p = np.array([x0 + s * W / 2 * (1 - u), 0, H + rise * u + .06]) + nrm * (cw * .5 + .04); K.plank(p + [0, y0 - D / 2 - .3, 0], p + [0, y0 + D / 2 + .3, 0], .12, .05 if st == 'stud' else .012, nrm, st, bay)
        for y in np.arange(-D / 2 - .3 + w / 2, D / 2 + .3, w * 1.02): q = nrm * (cw * .5 + .09); K.plank(np.array([x0 + s * (W / 2 + .5), y0 + y, H + .06 - .5 * rise / (W / 2)]) + q, np.array([x0 + s * .03, y0 + y, H + rise + .06]) + q, w, t, nrm, roof, seg)
    for e in (-1, 1):
        for x in np.arange(-W / 2 + w / 2, W / 2, w * 1.02):
            if e < 0 and abs(x) < W * .2: a = H * .75
            else: a = .05
            K.plank((x0 + x, y0 + e * (D / 2 + cw * .5 + .03), a), (x0 + x, y0 + e * (D / 2 + cw * .5 + .03), H + rise * (1 - abs(x) / (W / 2)) - .05), w, t, (0, 1, 0), skin, seg)
def slab(K, a, b, z, t=.2): K.box(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z), (b[0] - a[0], b[1] - a[1], t), 'floor')
def farm(K):      # timber barn 12 x 18 m, bales, a pickup, a fence
    shed(K, (0, 0), 12., 18., 4.2, 0, bay=3.); r = K.r
    for i in range(16): prop(K, 'bale', (-22 + 3.4 * (i % 4) + r.uniform(-.4, .4), -16 + 3.2 * (i // 4), .78), 1.5, 1.4, 1.5, 260., r.uniform(0, 90))
    prop(K, 'car', (13, -7, .78), 4.6, 1.8, 1.5, 1500., 75)
    for x in np.arange(-34, 30, 2.4):
        K.plank((x, -21, 0), (x, -21, 1.3), .1, .1, (0, 1, 0), 'stud', 1.4)
        for z in (.5, 1.05): K.plank((x + .02, -21.07, z), (x + 2.38, -21.07, z), .14, .025, (0, 1, 0), 'board', 1.3)
    return dict(fix=lambda X: (X[:, 2] < .45) & (np.abs(X[:, 1] + 21) < .04), r=.07, reach=.05, dt=1.5e-4, anchor=(.6, 14e3))
def gas(K):      # petrol station: steel canopy, shop, pumps, cars, a road tanker
    for x in (-8, 0, 8):
        for y in (-3.2, 3.2): K.plank((x, y, 0), (x, y, 5.), .35, .05, (0, 1, 0), 'steel', 2.5)
    for y in (-3.2, 3.2): K.plank((-11, y, 5.12), (11, y, 5.12), .3, .05, (0, 0, 1), 'steel', 3.)
    for x in np.arange(-11, 11.1, 2.2): K.plank((x, -5.5, 5.3), (x, 5.5, 5.3), .2, .03, (0, 0, 1), 'steel', 2.8)
    for x in np.arange(-11.2, 11.2, 1.02):
        for z in (5.42, 5.05): K.plank((x + .5, -5.6, z), (x + .5, 5.6, z), 1., .0012, (0, 0, 1), 'sheet', 2.8) if z > 5.2 else None
    for s in (-1, 1): K.plank((-11.3, s * 5.68, 5.25), (11.3, s * 5.68, 5.25), .9, .0015, (0, 1, 0), 'sheet', 2.3); K.plank((s * 11.3, -5.6, 5.25), (s * 11.3, 5.6, 5.25), .9, .0015, (1, 0, 0), 'sheet', 2.3)
    for x in (-8, 0, 8):
        for d in (-1.2, 1.2): prop(K, 'pump', (x + d, 0, .92), .7, .5, 1.7, 180., 0, 25., .5)
    shed(K, (0, 17), 16., 8., 3.4, 0, skin='sheet', roof='sheet', bay=2.7, rise=.8, cw=.18)
    for i, (x, y, a) in enumerate(((-9, -2, 4), (1.8, 2.4, 180), (9, -2.3, 0), (-14, 9, 80), (13, 9, 95), (16, -9, 10), (-17, -9, 175))): prop(K, 'car', (x, y * 1.0 if abs(y) > 3 else y, .76), 4.4, 1.8, 1.45, 1450., a, 40., 1.)
    prop(K, 'tanker', (-3, -10.5, 1.85), 15., 2.5, 3.5, 17000., 0, 6000., 90.)      # a quarter full
    return dict(fix=lambda X: np.zeros(len(X), bool), r=.075, reach=.06, dt=1.5e-4, anchor=(1.3, 3e5))
def rail(K):      # freight yard: tank cars and box cars standing on rails with the brakes on, a steel warehouse
    r = K.r
    for j in range(5):
        for i in range(7):
            y = (j - 2) * 6.; x = (i - 3) * 17.6 + (j % 2) * 5
            if (i * 3 + j) % 4: prop(K, 'tankcar', (x, y, 2.45), 16., 3., 4.3, 38000., 0, 8000., 300.)      # nearly empty: 30 t of car, 8 t of fuel and vapour
            else: prop(K, 'boxcar', (x, y, 2.5), 16., 3., 4.4, 27000.)
    shed(K, (0, 34), 60., 22., 8., 0, skin='sheet', roof='sheet', bay=5., rise=3., cw=.35)
    return dict(fix=lambda X: np.zeros(len(X), bool), r=.16, reach=.12, dt=3e-4, anchor=(1.5, 4e5))
def refinery(K):      # storage tanks of welded steel plate, a spray of columns, pipe racks, gas spheres
    def ring(x0, y0, R, H, n=28, m=5, full=.7):
        w = 2 * math.pi * R / n; h = H / m; t = .02; I = {}; K.nm += 1; me = K.nm - 1
        for k in range(m):
            for i in range(n): a = 2 * math.pi * i / n; o = np.array([x0 + R * math.cos(a), y0 + R * math.sin(a), (k + .5) * h]); I[i, k] = K.part([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], t, o, (-math.sin(a), math.cos(a), 0), (0, 0, 1.), 'steel', me)
        F = lambda l: 2.5e8 * .4 * l * t; T = 2.5e8 * t * t * w / 6 * 30
        for (i, k), p in I.items():
            K.J.append((p, I[(i + 1) % n, k], None, F(h), T, .5))
            if k + 1 < m: K.J.append((p, I[i, k + 1], None, F(w), T, .5))
        for i in range(n):      # roof wedges
            a, b = 2 * math.pi * (i - .5) / n, 2 * math.pi * (i + .5) / n; q = K.part([(R * math.cos(a), R * math.sin(a)), (R * math.cos(b), R * math.sin(b)), (R * .12 * math.cos(b), R * .12 * math.sin(b)), (R * .12 * math.cos(a), R * .12 * math.sin(a))], .006, (x0, y0, H + .05), (1, 0, 0), (0, 1, 0), 'sheet', me); I[i, 'r'] = q; K.J.append((q, I[i, m - 1], None, F(w) * .12, T * .2, .4))
        for i in range(n): K.J.append((I[i, 'r'], I[(i + 1) % n, 'r'], None, F(R) * .1, T * .2, .4))
        K.big.append((x0, y0, R, H, 800. * math.pi * R * R * H * full))
    for i in range(4):
        for j in range(3): ring((i - 1.5) * 46., (j - 1) * 46. + 70, 16., 13.)
    for i, (x, y) in enumerate(((-60, -30), (-46, -22), (-32, -34), (-18, -24), (-4, -34), (12, -26), (28, -34))): h = [38, 52, 30, 62, 44, 34, 48][i]; prop(K, 'column', (x, y, h / 2), 4.4, 4.4, h, 2600. * h, 0, 0., 0.)
    for x in (52, 72, 92): prop(K, 'sphere', (x, -28, 8.), 13., 13., 13., 6e5, 0, 4.5e5, 1200.)
    for y in (-8., 6.):
        for x in np.arange(-80, 81, 8.):
            for d in (0, 5.): K.plank((x, y + d, 0), (x, y + d, 8.), .4, .05, (0, 1, 0), 'steel', 4.)
            for z in (5., 8.): K.plank((x, y - .3, z), (x, y + 5.3, z), .35, .05, (1, 0, 0), 'steel', 5.)
        for z in (5.3, 8.3):
            for d in np.linspace(.4, 4.6, 6): K.plank((-80, y + d, z), (80, y + d, z), .5, .06, (0, 0, 1), 'steel', 9.)
    return dict(fix=lambda X: np.zeros(len(X), bool), r=.32, reach=.22, dt=4e-4, anchor=(2.2, 6e5))
def suburb(K):      # three streets of timber houses, each house framing, boards and shingles
    r = K.r
    for j, y in enumerate((-16., 2., 48., 66.)):
        for i in range(8): x = (i - 3.5) * 19. + r.uniform(-1.5, 1.5); shed(K, (x, y + r.uniform(-1, 1)), r.uniform(8.5, 11), r.uniform(9, 11), r.choice([2.9, 5.4]), 0, skin='board' if (i * 5 + j * 3) % 7 < 4 else 'white', roof='roof', bay=5., rise=r.uniform(2.2, 3.2), cw=.2)
    for i in range(18): prop(K, 'car', (r.uniform(-75, 75), r.choice([-38.6, -41.4, 22.6, 25.4]), .78), 4.4, 1.8, 1.45, 1450., r.choice([0, 180]) + r.uniform(-3, 3), 40., 1.)
    return dict(fix=lambda X: np.zeros(len(X), bool), r=.13, reach=.10, dt=2e-4, anchor=(.9, 2e4))
def tower(K, x, y, W, D, H, mat, seg, split=2):      # tower as blocks of a few floors, each cut into split x split pieces, joined as strongly as real concrete and steel frames 
    n = max(1, int(round(H / seg))); h = H / n; w, d = W / split, D / split; I = {}
    for k in range(n):
        s = 1 - .10 * (k > n * .55) - .18 * (k > n * .82)
        for a in range(split):
            for b in range(split): I[a, b, k] = K.box((x + (a + .5 - split / 2) * w * s, y + (b + .5 - split / 2) * d * s, (k + .5) * h), (w * s * .985, d * s * .985, h * .985), mat)
    F = 1.3e6      # Pa over the plan, pull or bend
    for (a, b, k), p in I.items():
        for q, ar, l in (((a, b, k + 1), w * d, w), ((a + 1, b, k), d * h * .5, d), ((a, b + 1, k), w * h * .5, w)):
            if q in I: up = q[2] > k; K.J.append((p, I[q], None, F * ar * (3. if up else .5), F * ar * l * (.17 if up else .08), .03))
def downtown(K):
    r = K.r
    for i in range(9):
        for j in range(6):
            x, y = (i - 4) * 74. + r.uniform(-6, 6), (j - 1.5) * 74. + r.uniform(-6, 6); c = math.hypot(i - 4, j - 2.2); H = float(np.clip(r.lognormal(math.log(230 * math.exp(-c / 4.)), .35), 40, 380)); tower(K, x, y, r.uniform(34, 50), r.uniform(34, 50), H, ('slab', 'steel', 'brick')[int(r.integers(0, 3)) if H < 160 else int(r.integers(0, 2))], 5., 3)
    return dict(fix=lambda X: np.zeros(len(X), bool), r=1.2, reach=-9., dt=6e-4, anchor=(7., 1.), rho=160., let=170.)
def metro(K):      # a whole city, 9 km across: every building a few big pieces
    r = K.r; n = 0
    for x in np.arange(-4500, 4501, 150.):
        for y in np.arange(-4500, 4501, 150.):
            d = math.hypot(x, y)
            if d > 4500 or abs(y - 1500 - 300 * math.sin(x / 1300)) < 190 or r.random() < .06: continue
            H = float(np.clip(r.lognormal(math.log(26 + 330 * math.exp(-(d / 1000.) ** 1.3)), .45), 14, 520)); W = r.uniform(48, 95) if H < 100 else r.uniform(52, 78); tower(K, x + r.uniform(-22, 22), y + r.uniform(-22, 22), W, r.uniform(48, 95) if H < 100 else W, H, ('slab', 'steel', 'brick')[int(r.integers(0, 3))], 14., 1 if H < 50 else 2 if H < 130 else 3); n += 1
    print('buildings', n); return dict(fix=lambda X: np.zeros(len(X), bool), r=5., reach=-99., dt=2e-3, anchor=(24., 1.), rho=160., let=185.)
SETS = dict(suburb=suburb, downtown=downtown, metro=metro, farm=farm, gas=gas, rail=rail, refinery=refinery)
def make(name, seed=5):
    K = B.Kit(seed); K.props = []; K.big = []; c = SETS[name](K); P = K.props; ids = {p[0] for p in P}; z, F0 = c['anchor']
    def jf(a, b): s = {a, b}; k = (B.joint(a, b) if 'steel' not in s and 'sheet' not in s else (6e4, 4e3, .6) if s == {'steel'} else (5e3, 150., .8)); return k
    A = K.arrays(fix=c['fix'], r=c['r'], reach=c['reach'], jf=jf); ok = ~(np.isin(A['ja'], list(ids)) | np.isin(A['jb'], list(ids))); [A.__setitem__(k, A[k][ok]) for k in ('ja', 'jb', 'jp', 'js')]
    if 'rho' in c: q = c['rho'] / 2400.; k = np.array([B.NAMES[m] in ('slab', 'steel', 'brick') for m in A['mat']]); f = np.array([c['rho'] / B.MAT[B.NAMES[m]][0] for m in A['mat']]); A['M'] *= f; A['I'] *= f[:, None]      # buildings are mostly air: about 160 kg per cubic metre for a steel tower
    for i, kd, L, W, H, m, fu, tn in P: A['M'][i] = m; A['I'][i] = m / 12 * np.array([W * W + H * H, L * L + H * H, L * L + W * W])
    return K, A, c
def feet(A, K, z):      # parts standing on the ground (walls, posts), anchored until the wind beats the anchor: index and strength of each foot
    ids = {p[0] for p in K.props}; lo = np.full(len(A['X']), 1e9); np.minimum.at(lo, A['so'], A['w'][:, 2]); return np.array([i for i in np.where((lo < z * .25) & (A['X'][:, 2] < z * 1.6))[0] if i not in ids and not A['fix'][i]], int)
if __name__ == '__main__':
    import time
    for n in SETS: t = time.time(); K, A, c = make(n); print(n, 'parts', len(A['X']), 'joints', len(A['ja']), 'balls', len(A['s']), 'props', len(K.props), 'feet', len(feet(A, K, c['anchor'][0])), 'mass t', round(A['M'].sum() / 1e3), f'{time.time() - t:.0f}s', flush=True)
