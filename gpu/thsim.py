"""Long-form #19, stages 1-5: the hammer meets things made of real parts (build.py).   python gpu/thsim.py SCENE FRAMES   -> out/th/SCENE/geo.npz, NNNN.npz (x, q, on, car, cq)   30 pictures a second, slowed down by the scene's plan
table (300 kg, falls freely, a body like any other) | bridge (400 t) | tower (10,000 t) | street (1e14 kg, hangs in the air and pulls).
From 400 t up nothing it meets can slow it noticeably: it falls freely, steel in its path is sheared. Its head is 50 x 28 x 28 cm, handle up."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, build as B
G_ = 6.674e-11
def hammer(step=.07): g = lambda a: np.linspace(-a, a, max(2, int(2 * a / step) + 1)); P = np.array([(x, y, z) for x in g(.21) for y in g(.10) for z in g(.10) if max(abs(x) / .21, abs(y) / .1, abs(z) / .1) > .99]); return np.r_[P, [(0, 0, z) for z in np.arange(.2, .95, .07)]]      # middle of the head is the origin
def car(K, x, y, z, yaw=0.): i = K.box((x, y, z + .72), (4.4, 1.75, 1.35), 'body', yaw); CARS.append(i); return i
CARS = []
def table(K):      # picnic table on a stone patio
    r = K.r; up = (0, 0, 1.); z = 0.      # its feet stand on a stone patio and are held there
    t = z + .76
    for y in np.arange(-.36, .4, .145): K.plank((-.95, y, t), (.95, y, t), .138, .04, up, 'stud', .55)
    for x in (-.65, .65):
        K.plank((x, -.72, z + .42), (x, .72, z + .42), .09, .045, up, 'stud', .9); K.plank((x, -.38, t - .045), (x, .38, t - .045), .09, .045, up, 'stud', .9)
        for s in (-1, 1): K.plank((x + .05, s * .62, z + .02), (x + .05, s * .22, t - .05), .09, .045, (1., 0, 0), 'stud', .8)
    for s in (-1, 1):
        for y in (.60, .75): K.plank((-.95, s * y, z + .46), (.95, s * y, z + .46), .138, .04, up, 'stud', .6)
    for x, y in ((-.6, .25), (-.1, -.24), (.45, .26), (.7, -.2)): a = np.linspace(0, 2 * np.pi, 9)[:-1]; K.part(np.c_[.11 * np.cos(a), .11 * np.sin(a)], .016, (x, y, t + .032), (1., 0, 0), (0, 1., 0), 'white'); K.box((x + .17, y * .8, t + .075), (.055, .055, .10), 'white')
    K.box((-.3, .05, t + .11), (.20, .20, .17), 'soft'); return dict(fix=lambda X: np.zeros(len(X), bool), foot=.12, tj=dict(stud=(.5, .30, .008), floor=(.5, .30, .008)), r=.022, reach=.03, mass=306., z0=t + 2.9, xy=(.12, .02), plan=[(200, 3.)], dt=5e-5)
def bridge(K):      # steel truss bridge over a gorge: 96 m long, 10 m wide, road 34 m up; like the bridge that fell in Minneapolis in 2007 it has no spare load path
    up = (0, 0, 1.); n, p, W, H, z = 12, 8., 5., 11., 34.; x = lambda i: -n * p / 2 + i * p
    for s in (-1, 1):
        y = s * W; N = (0, 1., 0)
        for i in range(n):
            K.plank((x(i), y, z), (x(i + 1), y, z), .60, .5, N, 'steel', 4.2, .15)
            if 0 < i < n - 1: K.plank((x(i), y, z + H), (x(i + 1), y, z + H), .60, .5, N, 'steel', 4.2, .15)
            a, b = ((x(i), z), (x(i + 1), z + H)) if i < n // 2 else ((x(i), z + H), (x(i + 1), z))
            if i not in (0, n - 1): a, b = ((x(i), z + H), (x(i + 1), z)) if i < n // 2 else ((x(i), z), (x(i + 1), z + H))
            K.plank((a[0], y, a[1]), (b[0], y, b[1]), .45, .35, N, 'steel', 30.)
        for i in range(1, n): K.plank((x(i), y, z), (x(i), y, z + H), .40, .32, N, 'steel', 30.)
        for e in (0, n): K.part([(-1.6, -1.2), (1.6, -1.2), (1.6, 1.2), (-1.6, 1.2)], .5, (x(e) + (-1.2 if e == 0 else 1.2), y, z - .35), (1., 0, 0), (0, 1., 0), 'brick')      # bearings on the rock
    for i in range(n + 1): K.plank((x(i), -W, z + .05), (x(i), W, z + .05), .5, .45, up, 'steel', 30.)
    for i in range(1, n): K.plank((x(i), -W, z + H), (x(i), W, z + H), .3, .25, up, 'steel', 30.)
    for i in range(1, n - 1): q = 1 if i % 2 else -1; K.plank((x(i), -q * W, z + H), (x(i + 1), q * W, z + H), .22, .2, up, 'steel', 30.)
    for i in range(n):
        for j in range(3): K.box((x(i) + p / 2, (j - 1) * 3.1, z + .55), (p * .985, 3.04, .24), 'slab')
        for s in (-1, 1): K.plank((x(i), s * 4.55, z + 1.25), (x(i + 1), s * 4.55, z + 1.25), .32, .06, (0, 1., 0), 'sheet', 30.); [K.plank((x(i) + u, s * 4.6, z + .6), (x(i) + u, s * 4.6, z + 1.35), .1, .08, (0, 1., 0), 'steel', 9.) for u in (1.5, 5.5)]
    for u, s, a in ((-33, -1, 0), (-21, 1, 180), (-12, -1, 0), (5, 1, 180), (13, -1, 0), (20, 1, 180), (30, -1, 0), (38, 1, 180)): car(K, u, s * 2., z + .68, a)
    def jf(a, b):
        s = {a, b}
        if 'body' in s: return (1., 1., .01)
        if 'sheet' in s: return (1.5e5, 2e4, .3)
        if 'brick' in s: return (2e7, 2e6, .2)
        if s == {'slab'}: return (4e5, 1e5, .03)
        if 'slab' in s: return (1.2e6, 3e5, .05)
        return (1.1e7, 2.5e6, .22)
    return dict(fix=lambda X: np.array([q == B.NAMES.index('brick') for q in K.mat]), r=.16, reach=.16, jf=jf, flex=(.02, .02), tj=dict(steel=(6.0e6, 5.0e5, .05)), hollow=.16, shear=1.3, z0=34. + 11. + 42., xy=(0.6, -5.), plan=[(400, 1.)], dt=2e-4, tame=22., vm=45.)
def tower(K):      # forty storeys; the hammer comes down on one line of columns
    import wsim; wsim.tower(K, (0., 0.), 30., 30., int(os.environ.get('FLOORS', 40)), 3.6, 4, 1, 2); xy = eval(os.environ.get('XY', '(-7.5,-7.5)'))
    return dict(fix=lambda X: X[:, 2] < 2.2, r=.4, reach=.9, jf=wsim.jt, flex=(.05, .02), hollow=.3, shear=2.2, buckle=3.6, ground=27.5, z0=3.6 * int(os.environ.get('FLOORS', 40)) + 12., xy=xy, plan=[(600, 1.)], dt=2e-4, tame=40., vm=70.)
def street(K):      # two brick houses on either side of a street, cars along it, the hammer hangs between them
    import fast
    for s, y in ((-1, 0.), (1, 0.)):
        k0, j0 = len(K.X), len(K.J); fast.brick(K)
        for i in range(k0, len(K.X)):
            if s > 0: K.X[i] = K.X[i] * [-1, -1, 1]; K.Q[i] = np.diag([-1., -1, 1]) @ K.Q[i]
            K.X[i] = K.X[i] + [s * 13.2, y, 0]
        for j in range(j0, len(K.J)):
            q = list(K.J[j])
            if q[2] is not None: q[2] = (np.array(q[2]) * ([-1, -1, 1] if s > 0 else [1, 1, 1])) + [s * 13.2, y, 0]
            K.J[j] = tuple(q)
    for x, y in ((-4.2, -9.5), (-4.2, 3.), (-4.2, 12.), (4.2, -13.), (4.2, -3.), (4.2, 8.)): car(K, x, y, .02, 90. if x < 0 else -90.)
    return dict(fix=lambda X: X[:, 2] < .1, r=.08, reach=.05, M=1e14, eps=2.0, z0=6.5, xy=(0., 0.), plan=[(300, 1.5)], dt=1e-4, tame=25., vm=42.)
SC = dict(table=table, bridge=bridge, tower=tower, street=street)
@wp.kernel
def pull(x: B.V3, m: B.F1, c: wp.vec3, gm: wp.float32, e: wp.float32, ext: B.V3): i = wp.tid(); d = c - x[i]; ext[i] = d * (gm * m[i] / wp.pow(wp.dot(d, d) + e * e, 1.5))
@wp.kernel
def keep(x: B.V3, q: B.Q4, v: B.V3, w: B.V3, c: wp.int32, p: wp.vec3, u: wp.vec3): x[c] = p; v[c] = u; w[c] = wp.vec3(0.0); q[c] = wp.quat(0.0, 0.0, 0.0, 1.0)
class Buckle:      # as in fast.py: the lowest upright piece of a column that is being stopped while the storeys above still fall on it folds over sideways
    def __init__(Z, A, H, c):
        X = A['X']; i = np.flatnonzero(((A['mat'] == B.NAMES.index('steel')) | (A['mat'] == B.NAMES.index('slab')) & (np.abs(A['R'][:, 2, 2]) < .3)) & (np.arange(len(X)) != c)); key = np.round(X[i][:, :2] * 2).astype(int); Z.L = [i[(key == u).all(1)] for u in np.unique(key, axis=0)]; Z.L = [l[np.argsort(X[l, 2])] for l in Z.L]; Z.gone = np.zeros(len(X), bool); Z.r = np.random.default_rng(9); Z.H = H; Z.n = 0; Z.A = A; Z.q0 = None
    def __call__(Z, S):
        v, w, q = S.v.numpy(), S.w.numpy(), S.q.numpy(); Z.q0 = q.copy() if Z.q0 is None else Z.q0; ch = False; A = Z.A
        for l in Z.L:
            m = l[~Z.gone[l]]; m = m[np.abs((q[m] * Z.q0[m]).sum(1)) > .97]
            if len(m) < 5: continue
            g = v[m[1:5], 2].mean()
            if g < -1.2 and v[m[0], 2] > .5 * g: a = Z.r.uniform(0, 2 * np.pi); d = np.array([np.cos(a), np.sin(a), 0.]); w[m[0]] += np.cross([0, 0, 1.], d) * 5.; v[m[0]] += d * 2.5 * Z.H / 2; Z.gone[m[0]] = 1; Z.n += 1; ch = True
        if ch: S.v.assign(v); S.w.assign(w); on = S.on.numpy(); on[Z.gone[A['ja']] | Z.gone[A['jb']]] = 0; S.on.assign(on); rd = S.rad.numpy(); rd[Z.gone[A['so']]] = -A['r']; S.rad.assign(rd)
def main(sc, n):
    t0 = time.time(); K = B.Kit(3); o = SC[sc](K); out = f'out/th/{os.environ.get("AS", sc)}'; os.makedirs(out, exist_ok=True); c = K.box((0., 0., 900.), (.5, .28, .28), 'steel'); A = K.arrays(**{k: o[k] for k in ('r', 'reach', 'jf') if k in o}); ok = ~(np.isin(A['ja'], [c, *CARS]) | np.isin(A['jb'], [c, *CARS])); [A.__setitem__(k, A[k][ok]) for k in ('ja', 'jb', 'jp', 'js')]
    for nm, (a, b_, e) in o.get('tj', {}).items():      # members break near what they really carry: numbers over 10 are limits (N, N m), below that shares
        q = (A['mat'][A['ja']] == B.NAMES.index(nm)) & (A['mat'][A['jb']] == B.NAMES.index(nm)); J_ = A['js']; J_[q, 0] = np.minimum(J_[q, 0], a * K.r.lognormal(0, .12, q.sum())) if a > 10 else J_[q, 0] * a; J_[q, 1] = np.minimum(J_[q, 1], b_ * K.r.lognormal(0, .12, q.sum())) if b_ > 10 else J_[q, 1] * b_; J_[q, 2] = np.minimum(J_[q, 2], e)
    low = np.array([(A['X'][i] + A['poly'][a:b] @ A['R'][i][:, :2].T)[:, 2].min() for i, (a, b) in enumerate(zip(A['po'], A['po'][1:]))]); A['fix'] = o['fix'](A['X']) if sc != 'bridge' else A['mat'] == B.NAMES.index('brick'); A['fix'] = A['fix'] | (low < .02) & (A['mat'] == B.NAMES.index('stud')) & (A['X'][:, 2] < .6) if 'foot' in o else A['fix']; A['fix'][c] = False
    k = A['so'] != c; S = hammer(); [A.__setitem__(u, A[u][k]) for u in ('s', 'so', 'w')]; A['s'] = np.r_[A['s'], S]; A['so'] = np.r_[A['so'], np.full(len(S), c)]; A['w'] = np.r_[A['w'], S + A['X'][c]]; rh = max(.045, min(.14, o['r'])); A['rad'] = np.r_[np.full(k.sum(), A['r']), np.full(len(S), rh)]; free = o.get('mass'); A['M'][c] = free or 1e5; A['I'][c] = np.array([.28 ** 2 + .28 ** 2, .5 ** 2 + .28 ** 2, .5 ** 2 + .28 ** 2]) / 12 * free * 1.6 if free else 1e9
    for i in CARS: A['M'][i] = 1500.; A['I'][i] = np.array([1.7 ** 2 + 1.3 ** 2, 4.4 ** 2 + 1.3 ** 2, 4.4 ** 2 + 1.7 ** 2]) * 1500 / 12
    st = (A['mat'] == B.NAMES.index('steel')) & (np.arange(len(A['M'])) != c); A['M'][st] *= o.get('hollow', 1.); A['I'][st] *= o.get('hollow', 1.); 'flex' in o and A.__setitem__('flex', o['flex'])
    dt = o['dt']; W = B.World(A, dt=dt); print(sc, 'parts', W.n, 'joints', len(A['ja']), 'balls', len(A['s']), 'mass t', round(A['M'][:c].sum() / 1e3, 1), f'{time.time() - t0:.0f}s', flush=True); W.tame(o.get('tame', 6.)); W.vm = o.get('vm', 12.); hv = np.array([*o['xy'], o['z0']]); far = wp.vec3(0., 0., 900.); W.every = 1; hold0 = lambda s, t: wp.launch(keep, 1, [s.x, s.q, s.v, s.w, c, far, wp.vec3(0.)], device=s.d); W.run(.25, soft=1e6, calm=1 - 20 * dt, act=hold0); W.v.zero_(); W.w.zero_(); W.run(.3, act=hold0)
    print('standing by itself: broken %.4f speed %.2f moved %.3f' % ((W.on.numpy() == 0).mean(), np.percentile(np.linalg.norm(W.v.numpy()[:c], axis=1), 99), np.percentile(np.linalg.norm(W.x.numpy()[:c] - A['X'][:c], axis=1), 99)), flush=True); ph = np.concatenate([np.full(a, b) for a, b in o['plan']]); ph = np.r_[ph, np.full(max(0, n - len(ph)), ph[-1])][:n]; W.t = 0.
    if free: X = W.x.numpy(); X[c] = hv; W.x.assign(X); W.v.zero_(); W.w.zero_()
    np.savez(out + '/geo.npz', car=c, cars=np.array(CARS, int), plan=ph, slow=ph[0], kmh=0, **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')}); M = o.get('M', 0.); ext = W.ext; bk = Buckle(A, o['buckle'], c) if 'buckle' in o else None; jl = wp.array(W.J[2].numpy(), dtype=wp.vec3); last = [-1.]; pa = A['ja']
    z_ = lambda t: hv[2] - (0 if M else 4.905 * t * t)
    def act(s, t):
        if free: return
        z = z_(t); wp.launch(keep, 1, [s.x, s.q, s.v, s.w, c, wp.vec3(hv[0], hv[1], z), wp.vec3(0., 0., 0. if M else -9.81 * t)], device=s.d)
        if M: wp.launch(pull, s.n, [s.x, s.m, wp.vec3(*hv), G_ * M, o['eps'], ext], device=s.d)
        if t - last[0] >= 1 / 240:
            last[0] = t; bk and bk(s)
            if o.get('ground') and z < .8 and not globals().get('HITG'):      # 15 GJ go into the foundation, as much as 3.6 tonnes of TNT: a crater of some 13 m in published tables for charges that size
                globals()['HITG'] = 1; x, q = s.x.numpy(), s.q.numpy(); u, w_ = q[pa, :3], q[pa, 3:]; l = jl.numpy(); tt = 2 * np.cross(u, l); p = x[pa] + l + w_ * tt + np.cross(u, tt); on = s.on.numpy(); on[np.linalg.norm(p - [hv[0], hv[1], 0.], axis=1) < o['ground'] * np.random.default_rng(1).uniform(.8, 1.1, len(p))] = 0; 
                if bk:      # columns and walls of the core inside the blast are broken up and thrown out: they carry nothing any more
                    L_ = np.zeros(len(x), bool); L_[np.concatenate(bk.L)] = True; d_ = x - [hv[0], hv[1], 0.]; c0 = A['X'] - [hv[0], hv[1], 0.]; up_ = (A['mat'] == B.NAMES.index('steel')) | (A['mat'] == B.NAMES.index('slab')) & (np.abs(A['R'][:, 2, 2]) < .3); up_[c] = False; g_ = up_ & ~bk.gone & (np.linalg.norm(c0[:, :2], axis=1) < o['ground']) & (A['X'][:, 2] < 10.5); bk.gone |= g_; v = s.v.numpy(); v[g_] = d_[g_] / (np.linalg.norm(d_[g_], axis=1)[:, None] + .5) * 24 + [0, 0, 6.]; s.v.assign(v); on[bk.gone[A['ja']] | bk.gone[A['jb']]] = 0; rd = s.rad.numpy(); rd[bk.gone[A['so']]] = -A['r']; s.rad.assign(rd); print('broken up:', int(g_.sum()), 'pieces')
                s.on.assign(on); print('ground hit', flush=True)
            if 'shear' in o and z > -3:      # steel in its path is cut
                x, q = s.x.numpy(), s.q.numpy(); u, w_ = q[pa, :3], q[pa, 3:]; l = jl.numpy(); tt = 2 * np.cross(u, l); p = x[pa] + l + w_ * tt + np.cross(u, tt); d = p - [hv[0], hv[1], z]; hit = (np.hypot(d[:, 0], d[:, 1]) < o['shear']) & (d[:, 2] > -.6) & (d[:, 2] < 9.81 * t / 200 + .8); on = s.on.numpy()
                if (on[hit] != 0).any(): on[hit] = 0; s.on.assign(on)
                if bk:      # crushed pieces of the column: out of the way, they carry nothing any more
                    st_ = (A['mat'] == B.NAMES.index('steel')) & ~bk.gone & (np.arange(len(x)) != c) & (np.hypot(x[:, 0] - hv[0], x[:, 1] - hv[1]) < .6) & (x[:, 2] > z - .3)
                    if st_.any(): bk.gone |= st_; v = s.v.numpy(); a = np.random.default_rng(int(t * 1e3)).uniform(0, 6.28, st_.sum()); v[st_] = np.c_[7 * np.cos(a), 7 * np.sin(a), np.full(len(a), -6.)]; s.v.assign(v); on[bk.gone[A['ja']] | bk.gone[A['jb']]] = 0; s.on.assign(on); rd = s.rad.numpy(); rd[bk.gone[A['so']]] = -A['r']; s.rad.assign(rd)
    on0 = W.on.numpy() != 0
    f0 = 0
    if os.environ.get('RESUME'):      # FOLDER:FRAME of an earlier run with the same parts
        import shutil; d_, f0 = os.environ['RESUME'].split(':'); f0 = int(f0); z0, z1 = [np.load(f'out/th/{d_}/{f0 + k:04d}.npz') for k in (-1, 0)]; h_ = float(z1['t'] - z0['t']); A_q0 = W.q.numpy().copy(); W.x.assign(z1['x']); W.q.assign(z1['q']); W.v.assign(((z1['x'] - z0['x']) / h_).astype('f4')); a_, b_q = z0['q'].astype(float), z1['q'].astype(float); b_q = b_q * np.where((a_ * b_q).sum(1, keepdims=True) < 0, -1, 1); W.w.assign((2 * (a_[:, 3:] * b_q[:, :3] - b_q[:, 3:] * a_[:, :3] - np.cross(b_q[:, :3], a_[:, :3])) / h_).astype('f4')); W.on.assign(np.unpackbits(z1['on'])[:len(A['ja'])].astype(W.on.numpy().dtype)); W.t = float(z1['t'])
        if bk: bk.q0 = A_q0; on_ = W.on.numpy(); alive = np.bincount(np.r_[A['ja'], A['jb']], np.r_[on_, on_] != 0, minlength=W.n) > 0; L_ = np.zeros(W.n, bool); L_[np.concatenate(bk.L)] = True; bk.gone |= L_ & ~alive; rd = W.rad.numpy(); rd[bk.gone[A['so']]] = -A['r']; W.rad.assign(rd)
        [shutil.copy(f'out/th/{d_}/{k:04d}.npz', out) for k in range(f0) if d_ != os.path.basename(out)]; print('goes on from', f0, 'gone', int(bk.gone.sum()) if bk else 0, flush=True)
    for f in range(f0, n):
        act(W, W.t); x, q, on = W.state(); np.savez(f'{out}/{f:04d}.npz', x=x, q=q, on=np.packbits(on.astype(bool)), car=x[c], cq=q[c], t=W.t); v = np.linalg.norm(W.v.numpy()[:c], axis=1)
        if f % 15 == 0: print(f, f'{time.time() - t0:.0f}s t {W.t:.2f} hammer z {x[c][2]:.1f} broken {1 - on[on0].astype(bool).mean():.3f} middle height {np.average(x[:c, 2], weights=A["M"][:c]):.1f} of {np.average(A["X"][:c, 2], weights=A["M"][:c]):.1f} fastest {np.percentile(v, 99):.0f}/{v.max():.0f}' + (f' folded {bk.n}' if bk else ''), flush=True)
        W.run(1 / 30 / ph[f], act=act)
    print('DONE', flush=True)
if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]))
