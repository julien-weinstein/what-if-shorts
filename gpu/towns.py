"""Places for landing.py, made of real parts: every piece = centre, size, starting turn (rotation vector), building number, piece below (-1 ground), kg per m2, kind (0 lump, 1 wall, 2 floor/concrete, 3 roof gear, 4 house wall, 5 roof, 6 seats), wind pressure it stands (Pa)"""
import numpy as np, math
class Kit:
    def __init__(S): S.P = []; S.n = 0
    def put(S, c, z, on, ma, kind, st, a=(0, 0, 0)): S.P.append((*c, *z, *a, S.n, on, ma, kind, st)); return len(S.P) - 1
    def out(S): A = np.array(S.P, float); return dict(X=A[:, :3], Z=A[:, 3:6], A0=A[:, 6:9], B=A[:, 9].astype('i4'), U=A[:, 10].astype('i4'), MA=A[:, 11], KD=A[:, 12].astype('i4'), ST=A[:, 13])
def house(K, x, y, r, w=11., d=9., n=2, cut=1.35):      # timber house: wall panels, floors, two roof slopes in strips
    st = 2500 * math.exp(r.uniform(0, .9)); prev = {}; h = 2.8; t = .16
    for s in range(n):
        new = {}
        for a in (0, 1):
            L = d if a == 0 else w; m = max(3, int(round(L / cut)))
            for g in (-1, 1):
                for i in range(m): e = (i + .5) / m - .5; c = (x + g * w / 2, y + e * L, (s + .5) * h) if a == 0 else (x + e * L, y + g * d / 2, (s + .5) * h); new[a, g, i] = K.put(c, (t, L / m, h) if a == 0 else (L / m, t, h), prev.get((a, g, i), -1), 45., 4, st)
        m = max(3, int(round(w / 2.))); q = max(2, int(round(d / 2.4)))
        for i in range(m):
            for j in range(q): K.put((x + ((i + .5) / m - .5) * (w - .4), y + ((j + .5) / q - .5) * (d - .4), (s + 1) * h - .12), (w / m - .05, d / q - .05, .2), new[1, -1 if j < q / 2 else 1, min(i, int(round(w / cut)) - 1)], 60., 5 if False else 2, st)
        prev = new
    p = .62; l = (d / 2 + .5) / math.cos(p); m = max(4, int(round(w / 1.6)))      # roof
    for g in (-1, 1):
        for i in range(m):
            for j in range(2): u = (j + .5) / 2 * l; K.put((x + ((i + .5) / m - .5) * (w + .8), y + g * (d / 2 + .5 - u * math.cos(p)), n * h + u * math.sin(p)), ((w + .8) / m, l / 2, .14), prev[1, g, min(i, int(round(w / cut)) - 1)], 35., 5, st * .7, (-g * p, 0, 0))
    for g in (-1, 1):      # gable walls: two right-angled triangles at each end of the attic
        for q in (-1, 1): H = d / 2 * math.tan(p); K.put((x + g * w / 2, y + q * d / 4, n * h + H / 2), (t, d / 2, H), prev[0, g, max(3, int(round(d / cut))) // 2], 45., 7 if q < 0 else 8, st)
    K.put((x + w * .28, y, n * h + 2.6), (.9, .9, 3.6), prev[0, 1, 0], 700., 3, 4e4); K.n += 1
def suburb(R=260., seed=3, keep=lambda x, y: True, lot=(17., 46.)):      # rows of houses along streets that run in y; the middle street is x = 0
    K = Kit(); r = np.random.default_rng(seed)
    for i in range(-int(R / lot[1]) - 1, int(R / lot[1]) + 1):
        for j in range(-int(R / lot[0]), int(R / lot[0]) + 1):
            x, y = (i + .5) * lot[1], (j + .5) * lot[0]
            for q in (-9., 9.) if lot[1] > 40 else (0.,):
                if math.hypot(x, y) < R and r.random() > .04 and keep(x, y): house(K, x + q + r.uniform(-1, 1), y + r.uniform(-1, 1), r, r.uniform(8.5, 11), r.uniform(8, 11), r.integers(1, 3), 1.35 if abs(x) < 30 else 2.4)
    return K.out()
def blocks(K, R, r, keep, core=1100., big=120., P=130., top=None):      # flats and towers: concrete floors, window walls, roof gear (as in landing.pieces)
    for i in range(-int(R / P) - 1, int(R / P) + 2):
        for j in range(-int(R / P) - 1, int(R / P) + 2):
            cx, cy = i * P, j * P; dd = math.hypot(cx, cy)
            if dd > R or r.random() < .05: continue
            for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                x, y = cx + a * 27, cy + b * 27; w = r.uniform(26, 44, 2)
                if not keep(x, y): continue
                H = min(top or 420., r.lognormal(math.log(16 + big * math.exp(-(dd / core) ** 2)), .45) * (1 + 1.2 * (r.random() < .1) * (dd < core))); tower(K, x, y, w, H, r)
def tower(K, x, y, w, H, r, g=13.):
    st = 5e3 * math.exp(r.uniform(0, 1.6)); m = max(1, int(round(H / g))); h = H / m; prev = [-1] * 8
    for s in range(m):
        new = []
        for i in range(8): a = i // 4; q = (i // 2) % 2 * 2 - 1; e = (i % 2 - .5) / 2; L = w[1 - a]; new.append(K.put((x + (q * w[0] / 2 if a == 0 else e * w[0]), y + (e * w[1] if a == 0 else q * w[1] / 2), (s + .5) * h), (.5, w[1] / 2, h) if a == 0 else (w[0] / 2, .5, h), prev[i], 420., 1, st))
        for f in (.5, 1.):
            for i in (-.25, .25): K.put((x + i * w[0], y, (s + f) * h - .4), (w[0] / 2 - .3, w[1] - .6, .6), new[int(i > 0)], 1300., 2, st)
        prev = new
    for _ in range(r.integers(1, 4)): q = r.uniform(3, 8, 3); K.put((x + r.uniform(-.28, .28) * w[0], y + r.uniform(-.28, .28) * w[1], H + q[2] / 2), q, prev[0], 500., 3, st)
    K.n += 1
def stadium(R=1100., seed=5):      # 260 x 210 m bowl of raked concrete steps, outer wall, roof ring; flats around it
    K = Kit(); r = np.random.default_rng(seed); N = 120; ax, ay = 78., 62.; below = {}
    for i in range(N):
        t0 = 2 * math.pi * i / N; ph = math.atan2(math.sin(t0) * ax, math.cos(t0) * ay); nx, ny = math.cos(ph), math.sin(ph)
        for k in range(9): o = 6 + k * 5.4; z = 1.5 + 3.5 * k + .12 * k * k; W = 2 * math.pi * (math.hypot(ax * math.sin(t0), ay * math.cos(t0)) + o) / N; c = (ax * math.cos(t0) + nx * o, ay * math.sin(t0) + ny * o, z); q = K.put((c[0], c[1], z), (5.4, W * .985, 1.0), below.get((i, k - 1), -1), 2000., 6, 2e4, (0, 0, ph)); below[i, k] = q; K.put((c[0], c[1], z / 2 - .5), (1.2, 1.2, max(1., z - 1.)), -1, 1500., 2, 5e4, (0, 0, ph)) if k % 2 else None
        o = 58.; W = 2 * math.pi * (ax * .5 + ay * .5 + o) / N * 1.12
        for s in range(4): below[i, 'w'] = K.put((ax * math.cos(t0) + nx * o, ay * math.sin(t0) + ny * o, 5 + 10 * s), (.6, W * .97, 10.), below[i, 'w'] if s else -1, 500., 1, 1.2e4, (0, 0, ph))
        K.put((ax * math.cos(t0) + nx * 44, ay * math.sin(t0) + ny * 44, 41.), (30., W * .93, .5), below[i, 'w'], 90., 5, 6e3, (0, 0, ph))
    K.n += 1; blocks(K, R, r, lambda x, y: math.hypot(x / 1.1, y) > 205, core=600., big=25.); return K.out()
def downtown(R=2600., seed=4): K = Kit(); r = np.random.default_rng(seed); blocks(K, R, r, lambda x, y: True, 900., 130.); return K.out()
def flats(R=700., seed=11): K = Kit(); r = np.random.default_rng(seed); blocks(K, R, r, lambda x, y: True, 5000., 14., 118., 58.); return K.out()
def cooling(K, x, y, H=118., Rb=46., g=8.):      # concrete shell of a cooling tower: narrow waist, ring of slanting legs, thin wall in panels
    m = int((H - 8) / g); prev = {}; n = 56; rad = lambda z: 26. * math.sqrt(1 + ((z - .78 * H) / (.515 * H)) ** 2) * (Rb / 47.)
    for i in range(n): a = 2 * math.pi * (i + .5) / n; prev[i] = K.put((x + rad(4) * math.cos(a), y + rad(4) * math.sin(a), 4.), (1., 1., 8.), -1, 2400., 2, 6e4, (0, 0, a))
    for s in range(m):
        z = 8 + (s + .5) * g; r0 = rad(z); sl = math.atan((rad(z + 1) - rad(z - 1)) / 2)
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n; from_ = np.array([math.cos(a), math.sin(a), 0]); 
            from scipy.spatial.transform import Rotation as Ro
            prev[i] = K.put((x + r0 * math.cos(a), y + r0 * math.sin(a), z), (.45, 2 * math.pi * r0 / n * 1.01, g / math.cos(sl) * 1.01), prev[i], 700., 2, 9e3, (Ro.from_euler('z', a) * Ro.from_euler('y', sl)).as_rotvec())
    K.n += 1
def power(R=1500., seed=7):
    K = Kit(); r = np.random.default_rng(seed); [cooling(K, x, y) for x, y in ((-75, -160), (70, -60), (-70, 110), (78, 220), (-68, 380), (80, 500))]
    for x, y, w, d, h in ((190, -40, 60, 150, 48), (190, 160, 60, 150, 48), (190, 350, 60, 130, 60), (-200, 40, 50, 90, 30), (-200, 260, 60, 140, 36)): tower(K, x, y, np.array([w, d], float), h, r, 12.)
    for i in range(9): house(K, 250 + r.uniform(0, 60), -100 + 70 * i, r, 14, 11, 2, 3.)
    blocks(K, R, r, lambda x, y: abs(x) > 330, 5000., 4., 150.); return K.out()
def mega(R=4300., seed=14):      # a whole city for the 1 km truck: buildings in storeys-high pieces, floors and walls near the path only
    from landing import city, pieces; X, Z, B, U = city(R, seed); X, Z, B, U, MA, KD = pieces(X, Z, B, U, 420.); r = np.random.default_rng(2); return dict(X=X, Z=Z, A0=X * 0, B=B, U=U, MA=MA, KD=KD, ST=(5e3 * np.exp(r.uniform(0, 1.6, B.max() + 1)))[B])
TOWN = dict(flats=flats, power=power, mega=mega, suburb=lambda: suburb(230.), hood=lambda: suburb(520.), stadium=stadium, downtown=downtown)
if __name__ == '__main__': [print(n, len(q['X']), 'pieces', q['B'].max() + 1, 'buildings') for n, q in ((n, f()) for n, f in TOWN.items())]
