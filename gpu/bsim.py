# Long-form #9, "What if a bullet kept getting 10 times bigger?": what the bullet hits.   python bsim.py NAME OUT [frames]   -> OUT/geo.npz + OUT/ffff.npz (one per video frame)
# The bullet flies along +x at 850 m/s. Every scene: solids cut into glued pieces (smash.py), dust and air (dust.py), and the bullet's own shock wave.
import sys, os, time, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BRICK, CONC, GLASS, WOOD, TILE, PLASTER, CLOTH, ROCK, SNOW, FRAME, RED, BA, BB_, BC, BD, MARBLE, LIME = range(17); RHO = {BRICK: 1900, CONC: 2400, GLASS: 2500, WOOD: 600, TILE: 1900, PLASTER: 900, CLOTH: 200, ROCK: 2700, SNOW: 400, FRAME: 700, RED: 1900, BA: 320, BB_: 320, BC: 320, BD: 320, MARBLE: 2700, LIME: 2300}; RT = [RHO[i] for i in range(17)]
MORTAR = float(os.environ.get('MORTAR', .00022))      # masonry pulls apart at about 1 MPa (strain x 9 GPa)
def slug(k): L = .03 * 10 ** k; return dict(R=.13 * L, L=L, mass=.0095 * 1000 ** k)
def holes(H, ax):      # H = windows (a0, a1, z0, z1) along the wall; ax = which way the wall runs
    def keep(c):
        ok = np.ones(c.shape[:3], bool)
        for a0, a1, z0, z1 in H: ok &= ~((c[..., ax] > a0) & (c[..., ax] < a1) & (c[..., 2] > z0) & (c[..., 2] < z1))
        return ok
    return keep
def house(R, at=(0, 0), D=8., W=10., h=.11, fl=2, wall=BRICK, sd=0, inside=True):      # D deep along x, W wide along y, gable roof with the ridge along y
    x0, y0 = at; H = 2.8 * fl; t = 2 * h; r = np.random.default_rng(sd); B = lambda lo, hi, h_, p, **k: R.block(np.array(lo, float) + [x0, y0, 0], np.array(hi, float) + [x0, y0, 0], h_, RHO[p], part=p, seed=sd, **k)
    win = lambda c, off, flo: [(off + a - .65, off + a + .65, z + .95, z + 2.25) for z in np.arange(flo) * 2.8 for a in c]; door = [(y0 + W / 2 - .55, y0 + W / 2 + .55, 0, 2.2)]
    f = win([1.9, W - 1.9], y0, fl) + [(y0 + W / 2 - .65, y0 + W / 2 + .65, 3.75, 5.05)] * (fl > 1); s = win([D * .28, D * .72], x0, fl); k = dict(b=MORTAR, c=2200.)
    for x, e in ((0, door), (D - t, [])): B((x, 0, 0), (x + t, W, H), h, wall, keep=holes(f + e, 1), **k)
    for y in (0, W - t): B((t, y, 0), (D - t, y + t, H), h, wall, keep=holes(s, 0), **k)
    g = lambda G: G      # panes, frames and door
    for x in (0, D - t): [B((x + h * .7, a - y0, z), (x + h * .7 + .03, b - y0, z1), (.03, .13, .13), GLASS, c=700., b=.0012, grain=3.) for a, b, z, z1 in f]; [B((x + h * .3, (a + b) / 2 - y0 - .04, z), (x + h * 1.3, (a + b) / 2 - y0 + .04, z1), (h, .08, .2), FRAME, c=900., b=.004) for a, b, z, z1 in f]
    for y in (0, W - t): [B((a - x0, y + h * .7, z), (b - x0, y + h * .7 + .03, z1), (.13, .03, .13), GLASS, c=700., b=.0012, grain=3.) for a, b, z, z1 in s]
    B((h * .5, W / 2 - .55, 0), (h * .5 + .08, W / 2 + .55, 2.2), (.08, .14, .14), WOOD, c=1200., b=.006)
    for z in np.arange(1, fl + 1) * 2.8: B((t, t, z - .22), (D - t, W - t, z), (.16, .22, .11), WOOD if z < H else PLASTER, c=1500., b=.004)
    rise = .62; mid = D / 2; roof = lambda G: G + np.stack([0 * G[..., 0], 0 * G[..., 0], rise * (mid - np.abs(G[..., 0] - x0 - mid))], -1)
    B((-.45, -.35, H), (D + .45, W + .35, H + .16), (.17, .17, .16), TILE, shape=roof, b=.0005, c=1800., grain=3.)
    for y in (0, W - t): B((0, y, H - .02), (D, y + t, H + mid * rise), (h * 1.6, t, h * 1.6), wall, keep=lambda c: c[..., 2] < H - .05 + rise * (mid - abs(c[..., 0] - x0 - mid)), **k)
    B((D * .3, W * .72, H + rise * D * .3 - .2), (D * .3 + .75, W * .72 + .75, H + mid * rise + .9), .15, BRICK, **k)
    if inside:
        B((t, W * .5 - .06, 0), (D - t, W * .5 + .06, H - .24), (.16, .12, .16), PLASTER, keep=holes([(x0 + D * .4, x0 + D * .4 + 1, z, z + 2.1) for z in (0, 2.8)], 0), b=.0015, c=1500.)
        for z in np.arange(fl) * 2.8:
            for sy in (0, 1):
                y = .8 + sy * W * .5
                for x, w, d, e, p in ((1.2, .9, 2.0, .75, CLOTH), (3.4, .8, 1.3, .75, WOOD), (5.9, .5, 1.6, 1.9, WOOD), (5.2, 1.4, 2., .5, CLOTH)): B((x, y + r.uniform(0, .8), z + .02), (x + w, y + d + .6, z + e), .13, p, c=700., b=.01, soft=.9)
    return R
SCENES = {}
def scene(f): SCENES[f.__name__] = f; return f
@scene
def brick(R): R.block([0, -.1075, 0], [.1025, .1075, .065], .0042, RHO[RED], b=.0008, part=RED); return dict(k=0, tip=(-.09, .004, .036), dt=1 / 30 / 300, n=230, air=([-.18, -.32, 0], [.55, .32, .5], .0042), unit=.05)
@scene
def bricks(R):
    for i in range(10): R.block([i * .15, -.1075, 0], [i * .15 + .1025, .1075, .065], .0056, RHO[RED], b=.0008, part=RED, seed=i)
    return dict(k=0, tip=(-.09, .004, .034), dt=1 / 30 / 160, n=200, air=([-.2, -.36, 0], [1.8, .36, .75], .0068), unit=.05)
@scene
def housea(R): house(R, (0, -5.), h=.115); return dict(k=2, tip=(-4.5, .55, 2.05), dt=1 / 30 / 5, n=340, air=([-16, -21, 0], [36, 21, 22], .22), unit=2., join=.24, df=.55)
@scene
def street(R):      # four houses in a row, the bullet goes in at the first front door and out at the last back wall
    for i in range(4): house(R, (i * 17., -5. + .5 * (i % 2)), h=.15, sd=i, W=10. + (i % 3 == 1), wall=[BRICK, PLASTER, BRICK, PLASTER][i])
    return dict(k=2, tip=(-6, .55, 2.15), dt=1 / 30 / 5, n=330, air=([-17, -27, 0], [96, 27, 27], .34), unit=2., join=.31, df=.5)
def tower(R, at, w=36., fl=60, H=4., h=1.2, sd=0):
    x0, y0 = at; Z = fl * H; t = .6; a0, b0 = x0 - w / 2, y0 - w / 2; k = dict(c=2500., b=.0004, seed=sd)
    def skin_(ax):      # one column of blocks, then windows: counted in blocks, so every window has straight sides
        o, L = ((a0 + t, w - 2 * t), (b0, w))[ax]; d = L / max(1, round(L / h)); B_ = max(2, round(6 / d)); return lambda c: np.where((np.floor((c[:, ax] - o) / d) % B_ == (B_ - 1 if ax == 0 else 0)) | (np.floor((c[:, ax] - o) / d) >= round(L / d) - 1) | (c[:, 2] % H > H * .68) | (c[:, 2] < H), CONC, GLASS)
    for x in (a0, a0 + w - t): R.block([x, b0, 0], [x + t, b0 + w, Z], (t, h, H / 3), RT, part=skin_(1), jit=.1, **k)
    for y in (b0, b0 + w - t): R.block([a0 + t, y, 0], [a0 + w - t, y + t, Z], (h, t, H / 3), RT, part=skin_(0), jit=.1, **k)
    q = w * .17
    for x in (-q, q - t): R.block([x0 + x, y0 - q, 0], [x0 + x + t, y0 + q, Z], (t, h * 1.1, H / 3), RHO[CONC], part=CONC, **k)
    for y in (-q, q - t): R.block([x0 - q + t, y0 + y, 0], [x0 + q - t, y0 + y + t, Z], (h * 1.1, t, H / 3), RHO[CONC], part=CONC, **k)
    for f in range(1, fl + 1): z = f * H; R.block([a0 + t, b0 + t, z - .5], [a0 + w - t, b0 + w - t, z], (h * 1.45, h * 1.45, .5), RHO[CONC], part=CONC, keep=lambda c: ~((abs(c[..., 0] - x0) < q) & (abs(c[..., 1] - y0) < q)) if f < fl else np.ones(c.shape[:3], bool), **k)
@scene
def towera(R): tower(R, (0, 0)); return dict(k=3, tip=(-75, 1.5, 118.), dt=1 / 30 / 2.5, n=480, air=([-120, -140, 0], [360, 140, 330], 2.5), unit=30., join=1.35, jb=.0012, settle=1.5)
@scene
def towers(R):
    for i in range(6): tower(R, (i * 85., 4. * math.sin(i * 2.)), w=30. + 4 * (i % 3), fl=(50, 62, 45, 58, 48, 66)[i], h=2.2, sd=i)
    return dict(k=3, tip=(-75, 0, 112.), dt=1 / 30 / 2, n=420, air=([-130, -190, 0], [700, 190, 360], 3.8), unit=30., join=2.7, jb=.0012, settle=1.5)
def cityplan(sd=7, X=(-260, 1700), Y=(-660, 660)):      # (x0, y0, x1, y1, height, look) on a street grid
    r = np.random.default_rng(sd); O = []
    for x in np.arange(X[0], X[1], 66.):
        for y in np.arange(Y[0], Y[1], 66.):
            d = math.hypot((x - 620) / 1.5, y); base = 18 + 210 * math.exp(-(d / 300) ** 2) * r.uniform(.35, 1.3) + r.exponential(14)
            if base > 70 or r.random() < .35: w = r.uniform(34, 48); a = (52 - w) / 2; O.append((x + a, y + a, x + a + w, y + a + r.uniform(34, 48), base, int(r.integers(4))))
            else:
                for i in range(2):
                    for j in range(2): O.append((x + i * 26 + 1, y + j * 26 + 1, x + i * 26 + 24, y + j * 26 + 24, base * r.uniform(.5, 1.1), int(r.integers(4))))
    return O
@scene
def city(R):
    for i, (a, b, c, d, z, k) in enumerate(cityplan()): R.block([a, b, 0], [c, d, z], float(os.environ.get('CH', 6.)), RHO[BA], part=BA + k, c=1500., b=.0010, seed=i, grain=2.5, jit=.22)
    return dict(k=4, tip=(-420, 0, 78.), dt=1 / 30 / 3, n=330, air=([-420, -760, 0], [2000, 760, 640], 9.), unit=300., settle=1.)
@scene
def bunker(R): R.block([0, -1.3, 0], [1., 1.3, 2.], (.036, .036, .036), RHO[CONC], part=CONC, b=.0003, grain=6.); return dict(k=1, tip=(-1.1, .02, 1.02), dt=1 / 30 / 60, n=330, air=([-3.4, -3., 0], [5.6, 3., 4.], .045), unit=.3)
@scene
def temple(R):      # Greek temple, 14 x 31 m, 6 x 13 marble columns; the bullet flies down one long row
    h = .27; k = dict(b=.0004, c=2500.); r = .72; H = 8.4; c0 = lambda a, b: (lambda c: np.hypot(c[..., 0] - a, c[..., 1] - b) < r * (1.08 - .22 * c[..., 2] / H))
    def rnd(a, b):      # square rings pulled into circles: a round column whose blocks still fit together
        def f(G): X, Y = G[..., 0] - a, G[..., 1] - b; m = np.maximum(abs(X), abs(Y)); l = np.hypot(X, Y) + 1e-9; q = m / l * (1.08 - .22 * G[..., 2] / H); return np.stack([a + X * q, b + Y * q, G[..., 2]], -1)
        return f
    P = [(x, y) for x in np.linspace(0, 30, 13) for y in (0, 12.5)] + [(x, y) for x in (0, 30) for y in (2.5, 5, 7.5, 10)]
    for i, (x, y) in enumerate(P): R.block([x - r, y - r, 0], [x + r, y + r, H], h, RHO[MARBLE], part=MARBLE, seed=i, jit=.25, shape=rnd(x, y), grain=4., **k); R.block([x - .95, y - .95, H], [x + .95, y + .95, H + .5], h, RHO[MARBLE], part=MARBLE, **k)
    B = lambda lo, hi, **q: R.block(lo, hi, h * 1.25, RHO[MARBLE], **{'part': MARBLE, **k, **q})
    for y in (0, 12.5): B((-.9, y - .8, H + .5), (30.9, y + .8, H + 2.3))
    for x in (0, 30): B((x - .8, .8, H + .5), (x + .8, 11.7, H + 2.3)); B((x - .8, -.8, H + 2.3), (x + .8, 13.3, H + 5.2), keep=lambda c: c[..., 2] < H + 2.35 + .38 * (7.05 - abs(c[..., 1] - 6.25)))
    B((-1.2, -1.4, H + 2.3), (31.2, 13.9, H + 2.65), shape=lambda G: G + np.stack([0 * G[..., 0], 0 * G[..., 0], .38 * (7.65 - abs(G[..., 1] - 6.25))], -1), part=TILE)
    for y in (3.4, 8.6): B((4, y, 0), (26, y + .5, H + 1.8))
    return dict(k=2, tip=(-7, .12, 3.6), dt=1 / 30 / 6, n=420, air=([-22, -24, 0], [62, 36, 31], .36), unit=2., join=.36, jb=.0004, settle=.3, df=.35)
@scene
def pyramid2(R): D = pyramid(R); return {**D, 'k': 4, 'tip': (-330, 1., 62.), 'dt': 1 / 30 / 2, 'air': ([-480, -460, 0], [1050, 460, 640], 7.), 'unit': 300.}
@scene
def pyramid(R):      # Great Pyramid as built: 230 m wide, 147 m tall
    R.block([-115, -115, 0], [115, 115, 147], float(os.environ.get('CH', 3.4)), RHO[LIME], part=LIME, b=.0005, jit=.13, grain=4., keep=lambda c: np.maximum(abs(c[..., 0]), abs(c[..., 1])) < 115 * (1 - c[..., 2] / 147) + .5); return dict(k=3, tip=(-160, 1., 42.), dt=1 / 30 / 3, n=420, air=([-260, -230, 0], [420, 230, 330], 3.6), unit=30., settle=.6)
def everest(wide=False):      # height of the real mountain in metres, x east and y north of the summit (public elevation tiles, 34 m)
    from scipy.interpolate import RegularGridInterpolator
    D = os.path.dirname(os.path.abspath(__file__)) + '/../out/dem/'
    if wide: z = np.load(D + 'wide.npz'); H, s, py, px = z['H'] * 1., float(z['res']), float(z['py']) - .5, float(z['px']) - .5; return RegularGridInterpolator(((py - np.arange(H.shape[0]))[::-1] * s, (np.arange(H.shape[1]) - px) * s), H[::-1], bounds_error=False, fill_value=4500.)
    z = np.load(D + 'everest.npz'); H, s, py, px = z['H'], float(z['res']), int(z['py']), int(z['px']); H = H * 1.; yy, xx = np.mgrid[:H.shape[0], :H.shape[1]]; H += 96 * np.exp(-((yy - py) ** 2 + (xx - px) ** 2) / 18.); q = 300; H = H[py - q:py + q + 1, px - q:px + q + 1]
    from scipy.ndimage import zoom, gaussian_filter; r = np.random.default_rng(5); n = 4 * q + 1; H = zoom(H, n / (2 * q + 1), order=3, grid_mode=False); gy, gx = np.gradient(gaussian_filter(H, 3), s / 2); steep = np.clip(np.hypot(gx, gy) * 1.1 - .25, 0, 1); d = np.zeros((n, n)); w = np.ones((n, n))
    for k, (lam, amp) in enumerate(((46, 60.), (23, 36.), (11, 20.), (5.5, 10.))):      # the survey sees 34 m steps: ribs and gullies finer than that are added on steep ground, sharp-crested like real rock
        m = int(n / lam) + 4; g = zoom(r.normal(0, 1, (m, m)), (n + 2 * lam) / m, order=3)[:n, :n]; g = 1 - np.clip(np.abs(g) * 1.3, 0, 1.6); d += amp * g * w; w = np.clip(g + .35, 0, 1)
    H = H + (d - 45.) * steep * np.clip(np.hypot(*np.mgrid[-1:1:n * 1j, -1:1:n * 1j]) * 40 - .3, 0, 1); a = (np.arange(n) - 2 * q) * s / 2; return RegularGridInterpolator((a, a), H[::-1], bounds_error=False, fill_value=None)
BASE = 6300.
@scene
def everesta(R):
    f = everest(); h = float(os.environ.get('CH', 48.)); T = 2600.; Z = lambda c: f(np.stack([c[..., 1], c[..., 0]], -1)); n = max(4, int(round(T / h)))
    def shape(G): t = (G[..., 2] - BASE) / T; G = G.copy(); G[..., 2] = BASE + t * np.maximum(60., Z(G) - BASE); return G
    R.block([-3600, -3600, BASE], [3600, 3600, BASE + T], (h, h, T / n), RHO[ROCK], part=ROCK, c=2500., b=.0015, grain=4., soft=.35, shape=shape, thick=lambda c: np.maximum(.35, (Z(c) - BASE) / T), keep=lambda c: (Z(c) - BASE > .36 * T) & (np.hypot(c[..., 0], c[..., 1]) < 2900)); return dict(k=5, tip=(-5400, -150, 8080.), dt=1 / 30 * 1.5, n=360, air=([-4000, -3900, 5800], [7000, 3900, 12200], 48.), unit=3000., floor=BASE, settle=20., df=.3, calm=112, fix=lambda X: (X[:, 2] < BASE + 1.2 * h) | (Z(X) - BASE < .42 * T) | (np.hypot(X[:, 0], X[:, 1]) > 2780))
if __name__ == '__main__':
    from smash import Rock, Sim, wp; from dust import Air; name, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); t0 = time.time(); R = Rock(); D = SCENES[name](R)
    if D.get('join'): R.join(D['join'], c=1500., b=D.get('jb', .0006))
    A = R.arrays(); n = int(sys.argv[3]) if len(sys.argv) > 3 else D['n']; S = Sim(A, D['fix'](A['X']) if D.get('fix') else None, floor=D.get('floor', 0.), damp=D.get('damp', .06)); s = slug(D['k']); S.shoot(D['tip'], 850., s['R'], s['L'], s['mass']); R0 = S.shock(); D.get('settle') and S.settle(D['settle']); print('ps settled, snapped', int((S.bd[8].numpy() == 0).sum()), round(time.time() - t0), 's', flush=True); np.savez(out + '/geo.npz', V=A['V'], X=A['X'], part=A['part'], Fb=A['Fb'], bullet=[S.S.R, S.S.L, S.S.N], air=[*D['air'][0], D['air'][2]], dt=D['dt'], unit=D['unit']); print('pieces', len(A['X']), 'glue', len(A['A']), 'mass', round(float(A['M'].sum())), 'dt', S.dt, 'R0', round(R0, 2), flush=True)
    air = Air(*D['air']); AA, BB = A['A'], A['B']; f32 = lambda a: wp.array(np.asarray(a, 'f4'), dtype=wp.float32, device=S.d); size = np.abs(A['V']).mean((1, 2)); vol = f32(8 * np.abs(A['V']).mean(1).prod(1)); DF = np.array([.035, .035, .0, .008, .03, .05, .01, .035, .3, .005, .035, .03, .03, .03, .03, .03, .03])[A['part']] * D.get('df', 1.); per = .5 * (A['M'][AA] * DF[AA] + A['M'][BB] * DF[BB]) / 18; was = np.ones(len(AA), bool); pend = np.zeros(len(AA)); D0 = A['X'][BB] - A['X'][AA]; E0 = S.energy(); sub = D.get('sub', 2)
    for f in range(n):
        if f:
            for q in range(sub):
                h = D['dt'] / sub; S.run(h); al = S.bd[8].numpy() > 0; new = was & ~al; was = al; pend[new] += per[new] * (f > D.get('calm', 0)); j = np.nonzero(pend > 1e-12)[0]; x = S.x.numpy(); gap = np.linalg.norm(x[BB[j]] - x[AA[j]] - D0[j], axis=1) / size[AA[j]]; o = pend[j] * np.clip((gap - .6) / 5, 0, 1); pend[j] -= o; src = np.bincount(AA[j], o / 2, len(x)) + np.bincount(BB[j], o / 2, len(x)); vm = float(np.abs(S.v.numpy()).max()); m = int(min(4, max(1, math.ceil(vm * h / air.h / 5))))
                for i in range(m): air.step(h / m, S.x, S.v, vol, f32(src / m), S.S)
        x, q, al = S.state(); d = air.den.numpy(); np.savez_compressed(f'{out}/{f:04d}.npz', x=x.astype('f4'), q=(q * 32767).astype('i2'), al=np.packbits(al > 0), pb=S.pb, d=(d / max(d.max(), 1e-9) * 65535).astype('u2'), dm=d.max())
        if f % 30 == 0 or f == n - 1: print(f, f'{time.time() - t0:.0f}s bullet {S.vb[0]:.1f} at {S.pb[0]:.2f} snapped {(al == 0).mean():.2f} energy {S.energy() / E0:.3f} dust {air.mass():.3g} kg top {x[:, 2].max():.1f}', flush=True)
