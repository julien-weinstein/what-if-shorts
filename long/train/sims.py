# Each thing on the track.   python3 long/train/sims.py car|jam|house|beds|jelly|jet|ship|... -> out/tn/NAME.npz
from core import *; import softcar as SC
G = np.random.default_rng(7)
def car_lattice(W, at, yaw=0., k=0, F=1.):      # the soft-body car's own points and metal, 1,350 kg
    c = SC.build(); n = c['n']; P = c['P'][:n]; I = np.array(c['I']); typ = np.array(c['typ']); q = (typ == 0) & (I < n).all(1); wh = c['P'][n:n + 4]; m = np.array(c['M'][:n]) * 1.12
    a, b = math.cos(yaw), math.sin(yaw); X = P @ np.array([[a, b, 0], [-b, a, 0], [0, 0, 1]]) + at; i = W.add(X, m, .11, E=I[q].astype(int), F=np.array(c['F'])[q, 0] * F, lo=.12, hi=1.5, awake=True); W.meta.setdefault('cars', []).append((i.start, i.stop, k)); return i
def car():
    W = World(); car_lattice(W, (0, 0, 0), math.pi / 2); return W.go('car', 5., -14., dt=1 / 4800, it=2)
def jam():      # 40 cars nose to tail on the track
    W = World(); g = np.random.default_rng(8)
    for i in range(40): car_lattice(W, (i * 5.1 + g.uniform(-.2, .2), g.uniform(-.25, .25), 0), g.uniform(-.04, .04) + (math.pi if g.random() < .12 else 0), i)
    return W.go('jam', 12., -26., dt=1 / 3000, cell=.5, fps=30)
def train2():      # an ordinary train like ours, parked: 4 engines of 180 t and 96 loaded wagons of ~97 t, couplers that snap; steel boxes that crush and leave the rails
    W = World(); g = np.random.default_rng(9); x = 0.; ends = []
    for i in range(100):
        loco = i < 4; l = 19. if loco else 13.6; m = 180e3 if loco else 96.7e3; h = 4.0 if loco else 3.0; n = (11, 3, 3) if loco else (8, 3, 3); q = W.lattice((x + l / 2, g.uniform(-.03, .03), .75 + h / 2), (l, 2.9, h), n, m, 5e6, 'cars', awake=True, r=.72, lo=.25, hi=1.6, yaw=0.); I = np.arange(q.start, q.stop).reshape(n); ends.append((I[0], I[-1])); x += l + 1.1
    E = np.array([(a[1][j, 0], b[0][j, 0]) for a, b in zip(ends[:-1], ends[1:]) for j in (0, 1, 2)]); X = np.concatenate(W.K['X']); W.K['E'].append(E); W.K['L'].append(np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1))
    for k, v in (('F', 1.5e6), ('lo', .5), ('hi', 1.7), ('al', 0.)): W.K[k].append(np.zeros(len(E)) + v)
    rr = W.ready
    def ready(): rr(); W.rest[:] = np.where(W.X0[:, 2] < 1., .75 * 1., np.maximum(.3, W.rest)); W.rest[:] = np.where(W.X0[:, 2] < 1., .75, .3); return W
    W.ready = ready
    def af(s, t, tr): off = abs(s.X[:, 1]) > 2.6; s.rest[off] = .35      # off the rails it sinks to the ground
    return W.go('train2', 40., -40., dt=1 / 1500, fps=30, mu=.2, bo=.06, after=af)
def house():      # the two-storey timber house of the water-balloon short, with things inside
    import balloon_sim as B; W = World(wake=.12); W.sheets(B.house(np.random.default_rng(6), .36), .10, 'house')
    for k, (c, z, m) in enumerate([((-3.4, -2.6, .5), (2.1, .95, .8), 60), ((3., 2.4, .5), (.75, 1.7, .6), 130), ((.4, -3.6, .9), (.7, .7, 1.8), 80), ((2.2, -2.2, 3.1), (1.6, 2., .5), 55), ((-3.6, 2.6, 3.1), (1.4, 2., .5), 45), ((3.4, 2.6, 3.2), (.6, 1.3, 1.6), 70), ((-.4, 1.8, .9), (.65, .65, 1.8), 75)]): W.lattice(c, z, (4, 3, 3), m, 2e4, 'stuff', awake=False)
    return W.go('house', 7., -26., dt=1 / 3000)
def beds():      # a neat wall of mattresses, 2.0 x 1.4 x .25 m, 25 kg each
    W = World(); g = np.random.default_rng(3); n = 0
    for i in range(22):
        for j in range(4):
            for k in range(int(30 - 1.0 * abs(i - 9) - 2.2 * abs(j - 1.5))): W.lattice((i * 1.43 + g.uniform(-.04, .04), (j - 1.5) * 2.03 + g.uniform(-.05, .05), .14 + k * .252), (1.38, 1.98, .19), (3, 3, 2), 25., 500., 'bed', r=.125, lo=.35, hi=3., yaw=g.uniform(-.03, .03), awake=False); n += 1
    print(n, 'mattresses', n * 25 / 1e3, 't'); return W.go('beds', 7., -24., dt=1 / 1800, rel=.9, mu=.05)
def jelly():      # 50 x 10 x 5 m, 2,500 t: an Olympic pool of jelly. Gelatine: Young's modulus here 500 kPa (gummy-bear firm: softer jelly this deep squashes flat under its own weight), tears at ~60 % strain
    W = World(); h = .625; n = (81, 17, 9); mass = 2.5e6; L = np.array([50., 10., 5.]); al = 1 / (5e5 * h * .35); W.lattice((25., 0, 2.5 + .02), tuple(L), n, mass, 0., 'jelly', r=h * .5, lo=.88, hi=1.6, al=al); return W.go('jelly', 7., -28., dt=1 / 12000, it=1, mu=.02, bo=.05)
def tube_(y, r, z, n, h, g, cy=None):      # skin of a body of revolution along y
    m = len(y); a = np.arange(n) / n * 2 * np.pi; P = np.stack([np.stack([r_ * np.sin(a), np.full(n, y_), z_ + r_ * np.cos(a)], 1) for y_, r_, z_ in zip(y, r, z)]); P[1:-1] += g.normal(0, .10 * h, P[1:-1].shape) * [1, 1, 1]; I = np.arange(m * n).reshape(m, n); J = np.roll(I, -1, 1); a, b, c, d = I[:-1].ravel(), J[:-1].ravel(), J[1:].ravel(), I[1:].ravel(); q = (np.add.outer(np.arange(m - 1), np.arange(n)) % 2 == 0).ravel(); return P.reshape(-1, 3), np.concatenate([np.stack([a, b, c], 1)[q], np.stack([a, c, d], 1)[q], np.stack([a, b, d], 1)[~q], np.stack([b, c, d], 1)[~q]])
def jet():      # 747: 70.6 m long, 64 m span, ~180 t empty, belly on the track, nose towards +y
    g = np.random.default_rng(4); h = .8; zc = 3.45; y = np.arange(-38, 32.6, h); r = np.where(y > 20, 3.25 * np.sqrt(np.clip(1 - ((y - 20) / 12.8) ** 2.2, 0, 1)), np.where(y < -8, 3.25 * np.clip(1 - ((-8 - y) / 32) ** 1.7, .06, 1), 3.25)); z = zc + np.where(y < -8, (3.25 - r) * .75, 0); A = [(*tube_(y, r, z, 26, h, g), 0)]
    p, t = panel((-3.1, -26, zc - .3), (6.2, 0, 0), (0, 50, 0), .9, g); A.append((p, t, 1))
    for s_ in (-1, 1):
        for up in (0, 1):
            p, t = panel((0, 0, 0), (1, 0, 0), (0, 1, 0), .03, g) if 0 else panel((0, 0, 0), (32, 0, 0), (0, 14, 0), 1.0, g); u, v = p[:, 0] / 32, p[:, 1] / 14; ch = 14.5 * (1 - u) + 4. * u; ye = 7 - 24 * u; q = np.stack([s_ * (2.6 + 29.5 * u), ye - ch * v, zc - 1.7 + 2.6 * u + (up - .5) * 2 * (.95 * (1 - u) + .18 * u) * np.sqrt(np.clip(np.sin(np.pi * np.clip(v, .0, 1) ** .7), 0, 1))], 1); A.append((q, t if (up == 1) == (s_ == 1) else t[:, ::-1], 2 + up))
        p, t = panel((0, 0, 0), (10, 0, 0), (0, 6, 0), .9, g); u, v = p[:, 0] / 10, p[:, 1] / 6; A.append((np.stack([s_ * (.6 + 10 * u), -29 - 6 * u - (7. * (1 - u) + 2.4 * u) * v, zc + 1.6 + 1. * u], 1), t, 4))
    p, t = panel((0, 0, 0), (10, 0, 0), (0, 9, 0), .9, g); u, v = p[:, 0] / 10, p[:, 1] / 9; A.append((np.stack([np.zeros(len(u)), -25 - 9 * u - (10. * (1 - u) + 4 * u) * v, zc + 2.4 + 10.5 * u], 1), t, 4)); P, T, K = assemble(A, .22); ma = {0: 48., 1: 95., 2: 55., 3: 55., 4: 30.}; S = Sheets(P, T, K, ma, {0: 1.3e6 / 48, 1: 1.2e6 / 95, 2: 3e6 / 55, 3: 3e6 / 55, 4: 8e5 / 30}, .10, 7.); W = World(wake=.3); W.sheets(S, .24, 'jet', fold=.3)
    for s_ in (-1, 1):
        for x, yy in ((11.7, 2.0), (21.2, -6.)): W.lattice((s_ * x, yy + 2., 1.65), (2.2, 5.2, 2.2), (4, 7, 4), 6000., 1.5e6, 'engine', awake=False)
    print('jet t', sum(m.sum() for m in W.K['m']) / 1e3); return W.go('jet', 8., -58., dt=1 / 2400, rel=2.2)
def warp(p, L, a=9.): u = p / L * np.arcsinh(L / a); return a * np.sinh(u)      # fine plates near the track, long ones far from it
def ship():      # Titanic, 269 x 28 m, keel on the ground at right angles to the track. Plates 20-25 mm with frames; 5 boilers abreast (91 t each) in each boiler room
    g = np.random.default_rng(5); L = 134.5; hw = lambda y: 14.1 * np.clip(1 - np.abs(y / L) ** np.where(y > 0, 2.6, 3.4), 0, 1) ** np.where(y > 0, .75, .6); A = []; nu = 2 * L * .36; h = 1.35
    def sheet(k, f, w):      # w = the other side's length; f(y, v) -> points
        p, t = panel((-nu / 2, 0, 0), (nu, 0, 0), (0, w, 0), h, g); y = warp(p[:, 0], nu / 2, 9.) * L / warp(nu / 2, nu / 2, 9.); A.append((f(y, p[:, 1] / w), t, k))
    for s_ in (-1, 1): sheet(0, lambda y, v: np.stack([s_ * hw(y) * np.clip((v * 21 + .4) / 2.6, 0, 1) ** .35, y, v * 21.], 1), 21.); sheet(5, lambda y, v: np.stack([s_ * hw(y) * np.where(np.abs(y) < 85, 1, 1), y, 21 + 4 * v], 1), 4.)
    sheet(1, lambda y, v: np.stack([(2 * v - 1) * hw(y) * .62, y, 0 * v + .05], 1), 18.); sheet(1, lambda y, v: np.stack([(2 * v - 1) * hw(y) * .97, y, 0 * v + 1.75], 1), 27.)
    for z in (9., 12., 15., 18., 21.): sheet(2, lambda y, v: np.stack([(2 * v - 1) * hw(y), y, 0 * v + z], 1), 28.)
    for y in (-46, -29.5, -10, 7.5, 22, 38.5): p, t = panel((-1, 0, 1.8), (2, 0, 0), (0, 0, 13.), .11 if 0 else 1.4, g) if 0 else panel((-13.5, y, 1.8), (27, 0, 0), (0, 0, 13.), 1.5, g); A.append((p, t, 3))
    def sup(z, H, y0, y1, w):
        for s_ in (-1, 1): p, t = panel((s_ * w, y0, z), (0, y1 - y0, 0), (0, 0, H), 2.6, g); A.append((p, t, 4))
        for y in (y0, y1): p, t = panel((-w, y, z), (2 * w, 0, 0), (0, 0, H), 2.6, g); A.append((p, t, 4))
        p, t = panel((-w, y0, z + H), (2 * w, 0, 0), (0, y1 - y0, 0), 2.6, g); A.append((p, t, 2))
    sup(25., 3.2, -80, 80, 13.6); sup(28.2, 3., -72, 76, 12.6); sheet(2, lambda y, v: np.stack([(2 * v - 1) * hw(y), y, 0 * v + 25.], 1), 28.)
    for y in (-42., -14., 14., 42.):
        n = 14; a = np.arange(n) / n * 2 * np.pi; zz = np.linspace(31.2, 50, 9); P = np.stack([np.stack([2.9 * np.cos(a), y + 3.7 * np.sin(a) - (z - 31) * .13, np.full(n, z)], 1) for z in zz]); I = np.arange(9 * n).reshape(9, n); J = np.roll(I, -1, 1); a_, b, c, d = I[:-1].ravel(), J[:-1].ravel(), J[1:].ravel(), I[1:].ravel(); A.append((P.reshape(-1, 3), np.concatenate([np.stack([a_, b, c], 1), np.stack([a_, c, d], 1)]), 6))
    P, T, K = assemble(A, .30); ma = {0: 330., 1: 300., 2: 170., 3: 160., 4: 90., 5: 200., 6: 90.}; fo = {0: 9e6, 1: 8e6, 2: 4e6, 3: 4e6, 4: 2e6, 5: 6e6, 6: 2e6}; S = Sheets(P, T, K, ma, {k: fo[k] / ma[k] for k in ma}, .35, 5.); S.co[:] = 0; W = World(wake=.5); W.sheets(S, .5, 'ship', fold=.35)
    for y in (-37.5, -21, 0., 13.5, 30):
        for x in (-10.4, -5.2, 0, 5.2, 10.4): W.lattice((x, y, 4.6), (3.6, 5.4, 3.6), (4, 5, 4), 91e3, 6e6, 'boiler', awake=False, r=.75)
    print('ship t', sum(m.sum() for m in W.K['m']) / 1e3, 'points', W.n, flush=True); return W.go('ship', 14., -42., dt=1 / 1500, rel=99., mu=.15, fps=30)
def net(T=30.):      # a rope net 90 m wide between two towers: springs, stretching up to ~2.5 times
    W = World(); ny, nz = 61, 21; Y, Z = np.meshgrid(np.linspace(-45, 45, ny), np.linspace(.5, 30.5, nz), indexing='ij'); X = np.stack([0 * Y, Y, Z], -1).reshape(-1, 3); I = np.arange(ny * nz).reshape(ny, nz); E = np.concatenate([np.stack([I[:-1].ravel(), I[1:].ravel()], 1), np.stack([I[:, :-1].ravel(), I[:, 1:].ravel()], 1)]); hor = np.arange(len(E)) < (ny - 1) * nz; K = np.where(hor, 5.2e5 * 1.5, 1.2e5); G.shuffle(o := np.arange(len(E))); W.add(X, 160., .2, awake=True, E=E[o], lo=0., al=1 / K[o], hi=9.)
    s = W; pin = np.isin(np.arange(len(X)), I[[0, -1]]); go = W.go; r0 = W.ready
    def ready(): r0(); s.m[pin] = 1e15; s.grp[:] = 0; return s
    W.ready = ready; W.meta['net'] = dict(I=I, pin=pin)
    def af(s, t, tr): s.V[pin] = 0; s.X[pin] = s.X0[pin]; s.V[:, 0] *= .9985; s.V[:, 1:] *= .985
    return go('net', T, -32., dt=1 / 2400, it=4, after=af, bo=0., tmu=1.5, fps=30, deep=400.)
if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
