# Long-form #9, "What if a bullet kept getting 10 times bigger?": what the bullet hits.   python bsim.py NAME OUT [frames]   -> OUT/geo.npz + OUT/ffff.npz (one per video frame)
# The bullet flies along +x at 850 m/s. Every scene: solids cut into glued pieces (smash.py), dust and air (dust.py), and the bullet's own shock wave.
import sys, os, time, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BRICK, CONC, GLASS, WOOD, TILE, PLASTER, CLOTH, ROCK, SNOW, FRAME = range(10); RHO = {BRICK: 1900, CONC: 2400, GLASS: 2500, WOOD: 600, TILE: 1900, PLASTER: 900, CLOTH: 200, ROCK: 2700, SNOW: 400, FRAME: 700}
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
def brick(R): R.block([0, -.1075, 0], [.1025, .1075, .065], .0042, RHO[BRICK], b=.0012, part=BRICK); return dict(k=0, tip=(-.09, .004, .036), dt=1 / 30 / 300, n=230, air=([-.10, -.24, 0], [.42, .24, .34], .0035), unit=.05)
@scene
def bricks(R):
    for i in range(10): R.block([i * .15, -.1075, 0], [i * .15 + .1025, .1075, .065], .0056, RHO[BRICK], b=.0012, part=BRICK, seed=i)
    return dict(k=0, tip=(-.09, .004, .034), dt=1 / 30 / 160, n=200, air=([-.12, -.26, 0], [1.7, .26, .34], .0055), unit=.05)
@scene
def housea(R): house(R, (0, -5.), h=.115); return dict(k=2, tip=(-4.5, .55, 2.05), dt=1 / 30 / 5, n=330, air=([-9, -13, 0], [27, 13, 13], .16), unit=2., join=.24)
if __name__ == '__main__':
    from smash import Rock, Sim, wp; from dust import Air; name, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); t0 = time.time(); R = Rock(); D = SCENES[name](R)
    if D.get('join'): R.join(D['join'], c=1500., b=D.get('jb', .0006))
    A = R.arrays(); n = int(sys.argv[3]) if len(sys.argv) > 3 else D['n']; S = Sim(A, floor=0., damp=D.get('damp', .06)); s = slug(D['k']); S.shoot(D['tip'], 850., s['R'], s['L'], s['mass']); R0 = S.shock(); np.savez(out + '/geo.npz', V=A['V'], X=A['X'], part=A['part'], Fb=A['Fb'], bullet=[S.S.R, S.S.L, S.S.N], air=[*D['air'][0], D['air'][2]], dt=D['dt'], unit=D['unit']); print('pieces', len(A['X']), 'glue', len(A['A']), 'mass', round(float(A['M'].sum())), 'dt', S.dt, 'R0', round(R0, 2), flush=True)
    air = Air(*D['air']); AA, BB = A['A'], A['B']; f32 = lambda a: wp.array(np.asarray(a, 'f4'), dtype=wp.float32, device=S.d); size = np.abs(A['V']).mean((1, 2)); vol = f32(8 * np.abs(A['V']).mean(1).prod(1)); DF = np.array([.035, .035, .0, .008, .03, .05, .01, .035, .3, .005])[A['part']]; per = .5 * (A['M'][AA] * DF[AA] + A['M'][BB] * DF[BB]) / 18; was = np.ones(len(AA), bool); pend = np.zeros(len(AA)); D0 = A['X'][BB] - A['X'][AA]; E0 = S.energy(); sub = D.get('sub', 2)
    for f in range(n):
        if f:
            for q in range(sub):
                h = D['dt'] / sub; S.run(h); al = S.bd[8].numpy() > 0; new = was & ~al; was = al; pend[new] += per[new]; j = np.nonzero(pend > 1e-12)[0]; x = S.x.numpy(); gap = np.linalg.norm(x[BB[j]] - x[AA[j]] - D0[j], axis=1) / size[AA[j]]; o = pend[j] * np.clip((gap - .6) / 5, 0, 1); pend[j] -= o; src = np.bincount(AA[j], o / 2, len(x)) + np.bincount(BB[j], o / 2, len(x)); vm = float(np.abs(S.v.numpy()).max()); m = int(min(4, max(1, math.ceil(vm * h / air.h / 5))))
                for i in range(m): air.step(h / m, S.x, S.v, vol, f32(src / m), S.S)
        x, q, al = S.state(); d = air.den.numpy(); np.savez_compressed(f'{out}/{f:04d}.npz', x=x.astype('f4'), q=(q * 32767).astype('i2'), al=np.packbits(al > 0), pb=S.pb, d=(d / max(d.max(), 1e-9) * 65535).astype('u2'), dm=d.max())
        if f % 30 == 0 or f == n - 1: print(f, f'{time.time() - t0:.0f}s bullet {S.vb[0]:.1f} at {S.pb[0]:.2f} snapped {(al == 0).mean():.2f} energy {S.energy() / E0:.3f} dust {air.mass():.3g} kg top {x[:, 2].max():.1f}', flush=True)
