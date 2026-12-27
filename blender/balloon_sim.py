# The five water balloons.   python3 blender/balloon_sim.py head|car|house|bowl|city [cells across the balloon]  -> out/wb/NAME/NNNN.npz, one state per film frame
# Balloon: real party rubber at 10 cm (tension ~60 N/m); the bigger skins are made-up rubber, just strong enough to hold their water. The water is ordinary water (incompressible, 1,000 kg/m3).
import sys, os, time; os.chdir('/home/user/what-if-shorts'); sys.path.insert(0, 'blender'); from water import *
FPS = 30
#        balloon width, hit speed m/s, first height of its bottom above the target, playback speed, frames, domain (half x, half y, z0, z1), target top
SC = dict(head=dict(D=.10, V=5.4, gap=.012, sp=1 / 12, n=105, box=(.22, .22, 1.22, 1.96), top=1.754, lim=4.6),
          car=dict(D=1., V=24., gap=.12, at=(-.55, .1), sp=1 / 4., n=140, box=(2.7, 2.7, 0, 3.0), top=1.50, lim=4.6),
          house=dict(D=10., V=17., gap=.6, sp=1., n=135, box=(27, 27, 0, 24), top=7.86, lim=4.6),
          bowl=dict(D=100., V=40., gap=4., sp=2., n=170, box=(270, 270, 0, 200), top=0., lim=4.6),
          city=dict(D=1000., V=0., gap=40., sp=4., n=260, box=(3000, 3000, 0, 1500), top=330., lim=4.6))
def capsule(x, y, z, p, q, r0, r1): d = np.subtract(q, p); L = d @ d; t = np.clip(((x - p[0]) * d[0] + (y - p[1]) * d[1] + (z - p[2]) * d[2]) / L, 0, 1); return (x - p[0] - t * d[0]) ** 2 + (y - p[1] - t * d[1]) ** 2 + (z - p[2] - t * d[2]) ** 2 < (r0 + t * (r1 - r0)) ** 2
def body(x, y, z, arm=(8, 8), k=1.75 / 1.775):      # bkit.person(), as a solid
    x, y, z = x / k, y / k, z / k; o = capsule(x, y, z, (0, 0, 1.0), (0, 0, 1.36), .135, .165) | capsule(x, y, z, (0, 0, 1.63), (0, 0, 1.67), .10, .105) | capsule(x, y, z, (0, 0, 1.45), (0, 0, 1.55), .055, .055)
    for a, sd_ in zip(arm, (-1, 1)): s, c = math.sin(math.radians(a)), math.cos(math.radians(a)); e = (sd_ * (.2 + .29 * s), 0, 1.42 - .29 * c); o = o | capsule(x, y, z, (sd_ * .2, 0, 1.42), e, .058, .05) | capsule(x, y, z, e, (e[0] + sd_ * .27 * s, .05, e[2] - .27 * c), .048, .042)
    return o
import softcar as SC_
CAR = SC_.build(); CN = CAR['n']
def carboxes():      # the car as hexahedra between its simulated points -> 8 point numbers each
    G = {tuple(g): i for i, g in enumerate(CAR['G'])}; o = []
    for i in range(SC_.NX - 1):
        for j in range(SC_.NY - 1):
            for k in range(5):
                q = [G.get((i + a, j + b, k + d)) for a in (0, 1) for b in (0, 1) for d in (0, 1)]
                if None not in q: o.append(q)
    return np.array(o)
CB = carboxes()
def voxcar(s, X):      # which water cells the (possibly crushed) car fills; X = its points, already in the scene's axes
    u = (np.arange(6) + .5) / 6; a, b, c = [q.ravel()[:, None] for q in np.meshgrid(u, u, u, indexing='ij')]; w = np.concatenate([(a if i else 1 - a) * (b if j else 1 - b) * (c if k else 1 - c) for i in (0, 1) for j in (0, 1) for k in (0, 1)], 1); P = np.einsum('qe,bec->bqc', w, X[CB]).reshape(-1, 3); m = np.zeros(s.n, bool); i = np.floor((P - s.lo) / s.h).astype(int); i = i[((i >= 0) & (i < np.array(s.n))).all(1)]; m[i[:, 0], i[:, 1], i[:, 2]] = True; return nd.binary_closing(m, iterations=1) | m
def carX(X): return np.stack([X[..., 0], X[..., 1], X[..., 2]], -1)[..., :CN, :]
from breaksheet import *
def house(g, h=.33):      # 12 x 10 m, two storeys, gable roof to 7.75 m; kinds: 0 long walls (y), 1 end walls (x), 2 gables, 3 roof, 4 floors, 5 inside walls
    A = []; ad = lambda k, *a: A.append((*panel(*a, h, g), k))
    for s_ in (-1, 1): ad(0, (-6, 5 * s_, 0), (12, 0, 0), (0, 0, 5)); ad(1, (6 * s_, -5, 0), (0, 10, 0), (0, 0, 5)); ad(3, (-6.4, 5.4 * s_, 4.78), (12.8, 0, 0), (0, -5.4 * s_, 3.0))
    for s_ in (-1, 1): p, t = panel((6 * s_, -5, 5), (0, 10, 0), (0, 0, 2.7), h, g); p[:, 1] *= 1 - (p[:, 2] - 5) / 2.75; A.append((p, t, 2))
    for z in (2.6, 5.0): ad(4, (-6, -5, z), (12, 0, 0), (0, 10, 0))
    ad(5, (-1.5, -5, 0), (0, 10, 0), (0, 0, 5)); ad(5, (-6, .5, 0), (12, 0, 0), (0, 0, 5)); P, T, K = assemble(A, .02); P, T, K = P, T, K; kn = {0: 45., 1: 45., 2: 45., 3: 60., 4: 45., 5: 25.}; return Sheets(P, T, K, kn, {k: 25e3 / v for k, v in kn.items()}, {0: .05, 1: .05, 2: .05, 3: .08, 4: .10, 5: .05}, 6.)
def bowl(g, h=3.):      # softjump's stadium: 40 m high; kinds 0 seats, 1 outside wall, 2 front wall
    n = int(2 * np.pi * 95 / h); th = np.arange(n) * 2 * np.pi / n; A = []
    def strip(dz, k):
        m = len(dz); V = np.array([[((52 + 37 * d) * np.sin(a), (65 + 34 * d) * np.cos(a), z) for d, z in dz] for a in th + 0.]); I = np.arange(n * m).reshape(n, m); J = np.roll(I, -1, 0); q = (np.add.outer(np.arange(n), np.arange(m - 1)) % 2 == 0).ravel(); a, b, c, d = I[:, :-1].ravel(), J[:, :-1].ravel(), J[:, 1:].ravel(), I[:, 1:].ravel(); A.append((V.reshape(-1, 3), np.concatenate([np.stack([a, b, c], 1)[q], np.stack([a, c, d], 1)[q], np.stack([a, b, d], 1)[~q], np.stack([b, c, d], 1)[~q]]), k))
    u = np.linspace(0, 1, 18); strip([(0, 0), (0, 3.)], 2); strip([(x, 3 + 36 * x) for x in u], 0); strip([(1., z) for z in np.linspace(0, 39, 14)], 1); P, T, K = assemble(A, .05); P[:, :2] += 0; return Sheets(P, T, K, {0: 2200., 1: 1600., 2: 1600.}, {0: 1400., 1: 1800., 2: 1800.}, .05, 5.)
def blocks(g, R=2850.):      # city blocks on a 62 m grid, tallest in the middle -> (x, y, wx, wy, height, style)
    B = []
    for i in range(-47, 48):
        for j in range(-47, 48):
            x, y = 62. * i, 62. * j; r = math.hypot(x, y)
            if r > R or g.random() < .10: continue
            hgt = g.uniform(14, 34) + 210 * math.exp(-(r / 620) ** 2) * g.uniform(.3, 1.25) + (g.uniform(40, 90) if g.random() < .06 else 0); w = g.uniform(30, 44, 2); k = int(g.integers(5)); hgt = min(hgt, 27.) if abs(x) < 200 and -1300 < y < -850 else hgt      # keeps the view from the rooftop open
            if (i, j) != (0, -21): B.append((x, y, *w, hgt, k))      # that one is the rooftop in the picture (balloon.py)
    return np.array(B)
def town(g, h=19.):
    A = []; B = blocks(g); ID = []
    for x, y, a, b, z, k in B:
        c = [];
        for o, u in (((x - a / 2, y - b / 2, 0), (a, 0, 0)), ((x + a / 2, y - b / 2, 0), (0, b, 0)), ((x + a / 2, y + b / 2, 0), (-a, 0, 0)), ((x - a / 2, y + b / 2, 0), (0, -b, 0))): c.append((*panel(o, u, (0, 0, z), h, g), int(k)))
        c.append((*panel((x - a / 2, y - b / 2, z), (a, 0, 0), (0, b, 0), h, g), 5)); p, t, kk = assemble(c, .5); A.append((p, t, kk))
    n = np.cumsum([0] + [len(p) for p, _, _ in A]); print('buildings', len(B), flush=True); return Sheets(np.concatenate([a[0] for a in A]), np.concatenate([a[1] + k for a, k in zip(A, n)]), np.concatenate([a[2] for a in A]), 1300., 3000., .05, 3.)
def make(name, nc):
    c = SC[name]; R = c['D'] / 2; h = c['D'] / nc; X, Y, z0, z1 = c['box']; tau = math.sqrt(R / 9.81) if name != 'head' else R / c['V']
    s = Sim((-X, -Y, z0), (X, Y, z1), h, body if name == 'head' else None, T=3 * tau, open_=name == 'head', drag={'head': .0, 'car': .02, 'house': .01, 'bowl': .002, 'city': .0002}[name]); cz = c['top'] + c['gap'] + R; We = 25; V = c['V'] or 90.; T0 = 1000 * V * V * R / We
    if name == 'car': s.setsolid(voxcar(s, carX(CAR['P'])))
    x0, y0 = c.get('at', (0, 0)); s.ball((x0, y0, cz), R, (0, 0, -c['V'])); s.rubber((x0, y0, cz), R, (0, 0, -c['V']), T0, 3 * R, c['lim'], sub=6 if nc > 48 else 5); s.sh = {'house': house, 'bowl': bowl, 'city': town}[name](np.random.default_rng(6)) if name in ('house', 'bowl', 'city') else None; s.sh and (setattr(s.sh, 'rel', {'house': .45, 'bowl': 1.2, 'city': .8}[name]), print('sheet points', len(s.sh.X), 'triangles', len(s.sh.T))); return s, c
SKN = SC_.skin(CAR)
def panels(s, X): p = X[SKN]; c = p.mean(1); n_ = np.cross(p[:, 2] - p[:, 0], p[:, 3] - p[:, 1]); n_ /= np.linalg.norm(n_, axis=1)[:, None] + 1e-9; return np.maximum(0, np.maximum(s.pressure(c + n_ * s.h * .8), s.pressure(c + n_ * s.h * 1.8)))
def crush(P, dt, T):      # the car under the recorded water pressure
    c = CAR; ev = 40; d = 2.5e-5; X, A, E, W = SC_.run(c['P'], c['M'], c['I'], c['F'], c['L'], c['typ'], c['W'], c['n'], 0., 0., 1e9, 0., T, d, ev, 0., 0., SC_.NOBX, SC_.NOSK, -1e9, np.zeros((0, 3)), SKN.astype('i8'), P.astype(float), dt, SC['car']['V']); k = X[-1][:, 2]; roof = c['G'][:, 2] == 5; print('roof', X[0][:c['n']][roof][:, 2].mean().round(2), '->', X[-1][:c['n']][roof][:, 2].mean().round(2), 'lowest', X[:, :c['n']][:, roof, 2].min().round(2), 'span', np.ptp(X[-1][:c['n']], axis=0).round(2), 'snapped', int(E[0, 2] - E[-1, 2]), 'work kJ', round((E[:, 0] + E[:, 1]).max() / 1e3 - (E[0, 0] + E[0, 1]) / 1e3, 1), flush=True); return X, A, W, ev * d
def car(nc=48, out='out/wb/car'):
    c = SC['car']; dt = c['sp'] / FPS; T = c['n'] * dt; XC = None
    for it in (0, 2):      # water on a stiff car -> the car gives way -> water on the giving car -> ...
        n_ = nc if it == 2 else 32; s, _ = make('car', n_); P = []; t0 = time.time()
        if it == 2: os.makedirs(out, exist_ok=True); ck = back(out + '.ck'); f1 = 0
        else: ck = back(out + '.ck'); f1 = 0; f1 = 999 if ck else 0
        if ck: s, f1_, P, XC = ck; f1 = f1_ + 1 if it == 2 else 999; print('resumed at', f1, flush=True)
        for f in range(c['n'] if it == 2 else 70):
            if f < f1: continue
            if XC is not None: s.setsolid(voxcar(s, carX(XC[0][min(int(s.t / XC[3]), len(XC[0]) - 1)])))
            e = s.t + dt; q = 0
            while f and s.t < e - 1e-9: s.advance(min(dt / 4, e - s.t)); q = q + panels(s, (XC[0][min(int(s.t / XC[3]), len(XC[0]) - 1)] if XC is not None else CAR['P'])) / 4
            P.append(np.zeros(len(SKN)) if f == 0 else q)
            if it == 2: save(s, out, f); f % 10 or print(f, 'tot', round(time.time() - t0), 's', 'it', getattr(s, 'it', 0), 'err', round(float(getattr(s, 'err', 0)), 4), flush=True); f % 10 == 5 and keep(out + '.ck', (s, f, P, XC))
        if it == 0 and ck: continue
        P = np.array(P); A = .5 * np.linalg.norm(np.cross(CAR['P'][SKN][:, 2] - CAR['P'][SKN][:, 0], CAR['P'][SKN][:, 3] - CAR['P'][SKN][:, 1]), axis=1); up = np.cross(CAR['P'][SKN][:, 2] - CAR['P'][SKN][:, 0], CAR['P'][SKN][:, 3] - CAR['P'][SKN][:, 1])[:, 2] / 2; F = (P * up).sum(1); print('pass', it, 'peak kPa', (P.max() / 1e3).round(), 'peak push kN', (F.max() / 1e3).round(1), 'momentum given', round(F.sum() * dt), 'of', round(524 * c['V']), round(time.time() - t0), 's', flush=True)
        if it < 2: XC = crush(P, dt, T)
    np.savez(out + '_car.npz', X=XC[0], A=XC[1], AW=XC[2], dt=XC[3])
def keep(p, x):      # checkpoint, so a restarted machine does not cost the whole run
    import pickle; pickle.dump(x, open(p + '.tmp', 'wb'), 4); os.replace(p + '.tmp', p)
def back(p):
    import pickle; return pickle.load(open(p, 'rb')) if os.path.exists(p) else None
def save(s, out, f):
    s.wet = getattr(s, 'wet', False) | (s.cnt[:, :, :2] > 0).any(2); q = surface(s); np.savez(f'{out}/{f:04d}.npz', **{k: v.astype('f4') if v.dtype == 'f8' else v for k, v in q.items()}, B=s.B.astype('f4'), BV=s.BV.astype('f4'), ok=s.bok, wet=np.packbits(s.wet), wetn=np.array(s.wet.shape), **(dict(SX=s.sh.X.astype('f4'), SV=s.sh.V.astype('f4'), sok=s.sh.ok) if s.sh else {}))
    if f == 0 and s.sh: np.savez(out + '_sheet.npz', X0=s.sh.X0, T=s.sh.T, K=s.sh.K)
    if f == 0: np.save(f'{out}/skin.npy', s.F)
    return q
def main(name, nc=48, out=None):
    if name == 'car': return car(nc, out or 'out/wb/car')
    out = out or f'out/wb/{name}'; os.makedirs(out, exist_ok=True); s, c = make(name, nc); t0 = time.time(); ck = back(out + '.ck'); f1 = 0
    if ck: s, f1 = ck; f1 += 1; print('resumed at', f1, flush=True)
    print(name, 'grid', s.n, 'particles', len(s.X), flush=True)
    for f in range(f1, c['n']):
        n = s.advance(c['sp'] / FPS) if f else 0
        if f == 0: s.U[:] = 0; s.M[:] = 0
        q = save(s, out, f); on = s.eo.mean(); f % 20 == 15 and keep(out + '.ck', (s, f))
        if f % 6 == 0 or f < 3: print(f, 't', round(s.t, 4), 'steps', n, 'it', s.it if f else 0, 'cells', len(s.L) if f else 0, 'skin %', round(on * 100), 'v', np.percentile(np.linalg.norm(s.V, axis=1), [50, 99]).round(1), 'tris', len(q['F']), 'drops', len(q['D']), *(('sheet left %', round(s.sh.jo.mean() * 100), 'v', np.abs(s.sh.V).max().round(1)) if s.sh else ()), 'left %', round(100 * len(s.X) / (np.pi / 6 * nc ** 3 * 8)), round(time.time() - t0), 's', flush=True)
if __name__ == '__main__': main(sys.argv[1], *map(int, sys.argv[2:3]), *sys.argv[3:4])
