"""Long-form #20: things made of real parts (build.py) cut by a blade that is hotter than anything they are made of.   python gpu/sbsim.py SCENE FRAMES   env AS=name   -> out/sb/NAME/geo.npz, NNNN.npz (x, q, on)   30 pictures a second, slowed by the scene's `slow`
Every part is split along the plane of the swing before the start (a strip as wide as the blade is gone) and welded together; the weld lets go when the blade comes by. From then on weight, joints and friction decide.
The cut faces are molten: what stands on them slides with almost no friction (mu .06), but only where there is something underneath (a raster of the lower cut faces)."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, build as B
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
class Plane:      # pivot = hilt, mid = unit direction of the blade half way through the swing, n = normal; swings through `arc` degrees (sign = direction) in T seconds from t0
    def __init__(S, pivot, mid, n, arc, t0, T, th, L): S.P = np.asarray(pivot, float); S.n = unit(n); m = np.asarray(mid, float); S.e1 = unit(m - S.n * (m @ S.n)); S.e2 = np.cross(S.n, S.e1); S.a = math.radians(arc); S.t0, S.T, S.th, S.L = t0, T, th, L
    def f(S, p): return (np.asarray(p) - S.P) @ S.n
    def when(S, p): q = np.asarray(p) - S.P; a = np.arctan2(q @ S.e2, q @ S.e1); return S.t0 + np.clip((a + S.a / 2) / S.a, 0, 1) * S.T
    def dir(S, t): a = -S.a / 2 + S.a * np.clip((t - S.t0) / S.T, 0, 1); return math.cos(a) * S.e1 + math.sin(a) * S.e2
    def pack(S): return np.r_[S.P, S.e1, S.e2, S.n, S.a, S.t0, S.T, S.th, S.L]
def clip(P, g, c):      # the part of outline P where g.p > c
    d = P @ g - c; o = []
    for i in range(len(P)):
        j = (i + 1) % len(P)
        if d[i] >= 0: o.append(P[i])
        if (d[i] > 0) != (d[j] > 0) and abs(d[i] - d[j]) > 1e-12: o.append(P[i] + (P[j] - P[i]) * d[i] / (d[i] - d[j]))
    o = np.array(o)
    if len(o) < 3: return None
    k = np.linalg.norm(o - np.roll(o, 1, 0), axis=1) > 1e-5; o = o[k]
    if len(o) < 3: return None
    x, y = o.T; A = ((x * np.roll(y, -1) - np.roll(x, -1) * y).sum()) / 2; return o if A > 1e-6 + 1e-4 * abs(((P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum()) / 2) else None
CUT = []      # the parts as they were before the blade came: shown until then
def whole():
    if not CUT: return {}
    P, t, X, R, m, me, u, a, b = zip(*CUT); return dict(o_poly=np.concatenate(P), o_po=np.r_[0, np.cumsum([len(p) for p in P])], o_T=np.array(t, float), o_X=np.array(X), o_R=np.array(R), o_mat=np.array(m), o_mem=np.array(me), o_uv0=np.array(u), o_ch=np.array(a), o_lo=np.array(b))
def slice_(K, pl, keep=()):      # splits every part of K that pl goes through; returns welds (a, b, where)
    o = K.__dict__.copy(); K.poly, K.t, K.X, K.Q, K.mat, K.mem, K.J, K.uv0 = [], [], [], [], [], [], [], []; ch = []; W = []; h = pl.th / 2; new = {}
    for i in range(len(o['poly'])):
        P, X, R, nm = o['poly'][i], o['X'][i], o['Q'][i], B.NAMES[o['mat'][i]]; g = np.array([R[:, 0] @ pl.n, R[:, 1] @ pl.n]); c0 = pl.f(X); d = P @ g + c0; cp = lambda Q: K.part(Q + o['uv0'][i], o['t'][i], X - R[:, :2] @ o['uv0'][i], R[:, 0], R[:, 1], nm, o['mem'][i]); a = b = -1; u = pl.P + np.linalg.norm(X - pl.P)
        if d.min() > -h or i in keep and c0 >= 0: a = cp(P)
        elif d.max() < h or i in keep: b = cp(P)
        else:
            p, q = clip(P, g, h - c0), clip(P, -g, h + c0); a = cp(p) if p is not None else -1; b = cp(q) if q is not None else -1
            if a < 0 and b < 0: a = cp(P)
            elif a >= 0 and b >= 0: W.append((a, b, (K.X[a] + K.X[b]) / 2 - pl.n * pl.f((K.X[a] + K.X[b]) / 2)))
        ch.append((a, b)); a >= 0 and b >= 0 and CUT.append((P, o['t'][i], X, R, o['mat'][i], o['mem'][i], o['uv0'][i], a, b))
    for i, j, p, *s in o['J']:
        q = (o['X'][i] + o['X'][j]) / 2 if p is None else np.asarray(p, float); (ia, ib), (ja, jb) = ch[i], ch[j]; sd = pl.f(q) > 0; both = (ia >= 0 and ja >= 0, ib >= 0 and jb >= 0)
        for up, ok, u, v in ((1, both[0], ia, ja), (0, both[1], ib, jb)):
            if ok: w = q if (sd == bool(up)) else q - pl.n * (pl.f(q) + (-h if up else h)); K.J.append((u, v, w, *s))
        if not any(both): u, v = [max(c) for c in (ch[i], ch[j])]; u != v and K.J.append((u, v, q, *s))
    return ch, W
# ---- scenes
def moved(K, i0, j0, yaw, at):      # everything added since (i0, j0): turned and carried to its place
    a = math.radians(yaw); M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])
    for i in range(i0, len(K.X)): K.X[i] = M @ K.X[i] + at; K.Q[i] = M @ K.Q[i]
    for j in range(j0, len(K.J)):
        q = list(K.J[j])
        if q[2] is not None: q[2] = M @ np.asarray(q[2], float) + at
        K.J[j] = tuple(q)
def tilt(az, deg, toward):      # normal of a plane that falls `deg` degrees towards compass-free direction `toward` (radians)
    a = math.radians(deg); return np.array([math.sin(a) * math.cos(toward), math.sin(a) * math.sin(toward), math.cos(a)])
def tower(K):      # 512 m: an office tower; FLOORS, AT (share of the height), TILT, TO (degrees)
    import wsim; E = os.environ.get; nf = int(E('FLOORS', 40)); wd = float(E('WIDE', 30)); wsim.tower(K, (0., 0.), wd, wd, nf, 3.6, 4, 1, 2); H = 3.6 * nf; to = math.radians(float(E('TO', -90))); n = tilt(0, float(E('TILT', 30)), to); C = np.array([0, 0, H * float(E('AT', .58))]); e = unit(np.cross(n, (0, 0, 1.))); return dict(pl=[Plane(C + e * 150., -e, n, float(E('ARC', 50)), float(E('T0', .3)), .6, .7, 512.)], fix=lambda X: X[:, 2] < 2.2, r=.4, reach=.9, jf=wsim.jt, flex=(.05, .02), hollow=.3, dt=2e-4, tame=40., vm=70., slow=1.)
def ship(K):      # 256 m: a cruise ship in dry dock, chopped from bow to stern
    import sbship as H; H.ship(K); return dict(pl=[Plane((-136., .07, 1.7), (math.cos(.62), 0, math.sin(.62)), (0, 1., 0), 72, .3, .8, .48, 256.)], fix=lambda X: X[:, 2] < 1.2, r=.55, reach=.6, jf=H.jship, flex=(.05, .02), hollow=.35, dt=2e-4, tame=40., vm=60., slow=1., low=0, tough=1.)
def room(K):      # 4 m: a full turn in your own living room
    import sbroom as H; H.room(K); n = tilt(0, 15, math.radians(-100)); return dict(pl=[Plane((0., 0., 1.34), unit((0, 1., 0) - n * n[1]), n, -359, .35, .55, .03, 4.8)], fix=lambda X: X[:, 2] < .04, r=.05, reach=.05, jf=H.jroom, dt=1e-4, tame=12., vm=12., slow=2., tough=1.5, dmax=.15)
def jsite(a, b):      # a steel frame with concrete floors; crane pieces ('soft') are bolted box lattices
    s = {a, b}
    if s == {'soft'}: return (2.4e6, 7e6, .06)
    if s == {'soft', 'slab'}: return (1.5e6, 2.5e6, .05)
    if s == {'white', 'stud'} or s == {'stud'}: return (4e4, 6e4, .06)
    import wsim; return wsim.jt(a, b)
def crane_(K, x, y, H, yaw, J=44., C=14.):      # tower crane: mast, jib, counter-jib with its weights
    a = math.radians(yaw); d = np.array([math.cos(a), math.sin(a), 0]); n = int(H / 6); [K.box((x, y, 6 * k + 3), (2., 2., 5.98), 'soft') for k in range(n)]; z = 6 * n; K.box((x, y, z + 1.5), (2.4, 2.4, 2.98), 'soft'); o = np.array([x, y, z + 1.6]); m = int(J / 5.5); [K.box(o + d * (1.25 + 5.5 * (k + .5)), (5.48, 1.3, 1.5), 'soft', yaw) for k in range(m)]; m = int(C / 5.5) + 1; [K.box(o - d * (1.25 + 5.5 * (k + .5)), (5.48, 1.5, 1.3), 'soft', yaw) for k in range(m)]; K.box(o - d * (1.25 + 5.5 * m - 1.5) - [0, 0, 1.75], (2.6, 1.6, 2.1), 'slab', yaw); K.box((x, y, z + 5.), (1.2, 1.2, 3.98), 'soft')
def site(K):      # 128 m: a tower that would have been finished on Friday, two cranes; the swing rises away from the holder, so everything above it slides towards you
    import wsim; W, nf, fh = 20., 23, 3.6; wsim.tower(K, (0., 0.), W, W, nf, fh, 4, 1, 0)
    for k in range(9):      # the part that already has its front
        for i in range(4):
            a = (i + .5) * W / 4 - W / 2; z = (k + .5) * fh
            for o, ex in (((a, -W / 2 - .6, z), (1., 0, 0)), ((a, W / 2 + .6, z), (1., 0, 0)), ((-W / 2 - .6, a, z), (0, 1., 0)), ((W / 2 + .6, a, z), (0, 1., 0))): w, h = W / 8 * .98, fh * .48; K.part([(-w, -h), (w, -h), (w, h), (-w, h)], .07, o, ex, (0, 0, 1.), 'glass')
    crane_(K, -19., 4., 96., -62.); crane_(K, 20., -2., 84., 200., 38.)
    for s in (-1, 1): [K.box((s * 7., -33., 1. + 2 * k), (.5, .5, 1.98), 'stud') for k in range(4)]
    K.part([(-9.5, 0), (9.5, 0), (9.5, 5.4), (-9.5, 5.4)], .25, (0, -33.45, 3.4), (1., 0, 0), (0, 0, 1.), 'white'); e = math.radians(25); return dict(pl=[Plane((0., -84., 1.5), (0, math.cos(e), math.sin(e)), (0, -math.sin(e), math.cos(e)), 64, .3, .55, .35, 128.)], fix=lambda X: X[:, 2] < 2.2, r=.4, reach=.75, jf=jsite, flex=(.05, .02), hollow=.3, dt=2e-4, tame=35., vm=60., slow=1., sink=.6, ck=.0015)
def jpow(a, b): return (7e6, 1.6e6, .02) if {a, b} == {'slab'} else (4e6, 1.5e6, .02)
def power(K):      # half a kilometre: two cooling towers and a chimney
    def ring(x, y, R, Z, n, t, m='slab', tw=0.):      # a shell cracked along jagged lines that neighbours share
        r = K.r; nz = len(Z) - 1; A = np.arange(n) * 2 * math.pi / n; da = 2 * math.pi / n; C_ = np.zeros((nz + 1, n, 2)); C_[..., 0] = A + r.uniform(-.24, .24, (nz + 1, n)) * da; C_[..., 1] = Z[:, None] + r.uniform(-.26, .26, (nz + 1, n)) * (Z[1] - Z[0]); C_[0, :, 1], C_[-1, :, 1] = Z[0], Z[-1]; Rf = lambda z: np.interp(z, Z, R); dz = Z[1] - Z[0]
        def edge(p, q, flat_): k = 4; u = np.linspace(0, 1, k + 1)[1:-1, None]; e = p + (q - p) * u + (0 if flat_ else r.uniform(-.13, .13, (k - 1, 2)) * [da, dz]); return e
        Hh = [[None] * n for _ in range(nz + 1)]; Vv = [[None] * n for _ in range(nz)]; nx = lambda k, i: C_[k, (i + 1) % n] + [2 * math.pi * (i + 1 == n), 0]
        for k in range(nz + 1):
            for i in range(n): Hh[k][i] = edge(C_[k, i], nx(k, i), k in (0, nz)); k < nz and Vv[k].__setitem__(i, edge(C_[k, i], C_[k + 1, i], False))
        for k in range(nz):
            for i in range(n):
                j = (i + 1) % n; w = np.array([2 * math.pi * (i + 1 == n), 0]); Q = np.concatenate([C_[k, i][None], Hh[k][i], nx(k, i)[None], Vv[k][j] + w, nx(k + 1, i)[None], Hh[k + 1][i][::-1], C_[k + 1, i][None], Vv[k][i][::-1]]); rr = Rf(Q[:, 1]); p = np.c_[x + rr * np.cos(Q[:, 0]), y + rr * np.sin(Q[:, 0]), Q[:, 1]]; c = p.mean(0); nn = np.linalg.svd(p - c)[2][2]; ex = unit(np.cross((0, 0, 1.), nn)); ey = np.cross(nn, ex); K.part(np.c_[(p - c) @ ex, (p - c) @ ey] * .995, t, c, ex, ey, m)
    Z = np.linspace(0, 118, 17); hyp = lambda z: 27 * np.sqrt(1 + ((z - 88) / (66 if 0 else 62.)) ** 2); [ring(x, y, hyp(Z), Z, 24, .5) for x, y in ((-62, 0.), (64, 12.))]; Zc = np.linspace(0, 190, 25); ring(4., 62., 8.5 - Zc * .018, Zc, 8, .7, 'brick'); e = math.radians(22); return dict(pl=[Plane((0., -160., 1.5), (0, math.cos(e), math.sin(e)), (0, -math.sin(e), math.cos(e)), 84, .3, .7, 1., 512.)], fix=lambda X: X[:, 2] < 5.5, r=.8, reach=1.3, jf=jpow, flex=(.05, .02), dt=3e-4, tame=45., vm=75., slow=1., cell=.8, sink=.7, ck=.0015)
SC = dict(room=room, tower=tower, ship=ship, site=site, power=power)
# ---- the world with a molten cut
@wp.kernel
def touch2(grid: wp.uint64, y: B.V3, y0: B.V3, so: B.I1, rad: B.F1, rm: wp.float32, x: B.V3, v: B.V3, w: B.V3, m: B.F1, ns: B.F1, ck: wp.float32, dt: wp.float32, mu: wp.float32, floor: wp.float32, f: B.V3, tq: B.V3, gmu: wp.float32, side: B.I1, pn: wp.vec3, pd: wp.float32, th: wp.float32):      # build.touch, but parts above the cut don't feel the lumps of those below it
    i = wp.hash_grid_point_id(grid, wp.tid()); a = so[i]; p = y[i]; ra = p - x[a]; va = v[a] + wp.cross(w[a], ra); Q = wp.hash_grid_query(grid, p, rad[i] + rm); j = wp.int32(0); F = wp.vec3(0.0); G = wp.vec3(0.0); si = side[a]; di = wp.dot(p, pn) - pd
    while wp.hash_grid_query_next(Q, j):
        b = so[j]
        if b == a: continue
        if side[b] != si:
            dj = wp.dot(y[j], pn) - pd; up = wp.where(si > 0, di, dj)
            if up > -rad[i] * .8: continue
        d = p - y[j]; l = wp.length(d); l0 = wp.length(y0[i] - y0[j]); lim = wp.min(rad[i] + rad[j], wp.where(l0 < .25 * (rad[i] + rad[j]), 0.0, l0 * .98))
        if l < lim and l > 1.0e-7:
            n = d / l; ma = m[a] / ns[a]; mb = m[b] / ns[b]; mm = m[a] * m[b] / (m[a] + m[b]); mm = wp.min(mm, 3.0 * (ma + mb)); u = va - v[b] - wp.cross(w[b], y[j] - x[b]); un = wp.dot(u, n); fn = mm * ck * (lim - l)
            if un > 0.0: fn = fn * .25
            fn = wp.max(0.0, fn - .1 * mm / dt * wp.min(un, 0.0)); ut = u - n * un; lt = wp.length(ut) + 1.0e-9; c = n * fn - ut / lt * wp.min(mu * fn, .15 * mm / dt * lt); F = F + c; G = G + wp.cross(ra, c)
    z = floor + rad[i] * .6 - p[2]
    if z > 0.0: mm = m[a] / ns[a] * 1.5; fn = mm * ck * z; fn = wp.where(va[2] > 0.0, fn * .2, fn) - .2 * mm / dt * wp.min(va[2], 0.0); h = wp.vec3(va[0], va[1], 0.0); lh = wp.length(h) + 1.0e-9; c = wp.vec3(0.0, 0.0, fn) - h / lh * wp.min(gmu * fn, .2 * mm / dt * lh); F = F + c; G = G + wp.cross(ra, c)
    wp.atomic_add(f, a, F); wp.atomic_add(tq, a, G)
@wp.kernel
def bear(cp: B.V3, co: B.I1, x: B.V3, q: B.Q4, v: B.V3, w: B.V3, m: B.F1, nc: B.F1, pn: wp.vec3, pd: wp.float32, P: wp.vec3, e1: wp.vec3, e2: wp.vec3, lo: wp.vec2, c: wp.float32, ids: wp.array2d(dtype=wp.int32), ck: wp.float32, dt: wp.float32, mu: wp.float32, dmax: wp.float32, f: B.V3, tq: B.V3):      # points on the upper cut faces resting on the lower ones
    i = wp.tid(); a = co[i]; r = wp.quat_rotate(q[a], cp[i]); p = x[a] + r; s = wp.dot(p, pn) - pd
    if s > 0.0 or s < -dmax: return
    u = int(wp.floor((wp.dot(p - P, e1) - lo[0]) / c)); k = int(wp.floor((wp.dot(p - P, e2) - lo[1]) / c))
    if u < 0 or k < 0 or u >= ids.shape[0] or k >= ids.shape[1]: return
    b = ids[u, k]
    if b < 0: return
    rb = p - x[b]; d = v[a] + wp.cross(w[a], r) - v[b] - wp.cross(w[b], rb); un = wp.dot(d, pn); mm = wp.min(m[a] / nc[i], 3.0 * m[b]); fn = mm * ck * (-s)
    if un > 0.0: fn = fn * .2
    fn = fn - .25 * mm / dt * wp.min(un, 0.0); ut = d - pn * un; lt = wp.length(ut) + 1.0e-9; F = pn * fn - ut / lt * wp.min(mu * fn, .15 * mm / dt * lt)
    wp.atomic_add(f, a, F); wp.atomic_add(tq, a, wp.cross(r, F)); wp.atomic_sub(f, b, F); wp.atomic_sub(tq, b, wp.cross(rb, F))
@wp.kernel
def hold(x: B.V3, x0: B.V3, v: B.V3, m: B.F1, side: B.I1, low: wp.int32, free: B.I1, dmax: wp.float32, ext: B.V3):      # carried until the blade has gone through (the lower half, where it stays standing, until it is pushed out of place): no springs to settle first
    i = wp.tid(); ext[i] = wp.vec3(0.0)
    if free[i] == 1: return
    if free[i] == 2 and (side[i] > 0 or low == 0): free[i] = 1; return
    if wp.length(x[i] - x0[i]) > dmax: free[i] = 1; return
    ext[i] = wp.vec3(0.0, 0.0, m[i] * 9.81)
def main(sc, n):
    t0 = time.time(); K = B.Kit(3); o = SC[sc](K); out = f'out/sb/{os.environ.get("AS", sc)}'; os.makedirs(out, exist_ok=True); cars = o.get('cars', []); weld = []; E = os.environ.get
    for pl in o['pl']: ch, W_ = slice_(K, pl, cars); weld = [(max(ch[a]), max(ch[b]), p, k) for a, b, p, k in weld]; weld += [(*q, 0) for q in W_]; len(o['pl']) > 1 and CUT.clear(); cars = [max(ch[c]) for c in cars]
    A = K.arrays(**{k: o[k] for k in ('r', 'reach', 'jf') if k in o}); cs = np.array(cars, int); N = len(A['X']); pl = o['pl'][0]; side = np.where(pl.f(A['X']) > 0, 1, -1)
    for nm, (a, b_, e) in o.get('tj', {}).items(): q = (A['mat'][A['ja']] == B.NAMES.index(nm)) & (A['mat'][A['jb']] == B.NAMES.index(nm)); J_ = A['js']; J_[q, 0] = np.minimum(J_[q, 0], a * K.r.lognormal(0, .12, q.sum())); J_[q, 1] = np.minimum(J_[q, 1], b_ * K.r.lognormal(0, .12, q.sum())); J_[q, 2] = np.minimum(J_[q, 2], e)
    if len(cs): ok = ~(np.isin(A['ja'], cs) | np.isin(A['jb'], cs)); [A.__setitem__(k, A[k][ok]) for k in ('ja', 'jb', 'jp', 'js')]; A['M'][cs] = 1500.; A['I'][cs] = np.array([1.7 ** 2 + 1.3 ** 2, 4.4 ** 2 + 1.3 ** 2, 4.4 ** 2 + 1.7 ** 2]) * 1500 / 12
    A['js'][:, :2] *= float(E('TOUGH', o.get('tough', 1)))
    A['fix'] = o['fix'](A['X']); nj = len(A['ja']); wa, wb, wp_ = np.array([w[0] for w in weld]), np.array([w[1] for w in weld]), np.array([w[2] for w in weld]); A['ja'], A['jb'], A['jp'] = np.r_[A['ja'], wa], np.r_[A['jb'], wb], np.r_[A['jp'], wp_]; A['js'] = np.r_[A['js'], np.tile([1e12, 1e12, 9.], (len(wa), 1))]
    st = A['mat'] == B.NAMES.index('steel'); A['M'][st] *= o.get('hollow', 1.); A['I'][st] *= o.get('hollow', 1.); 'flex' in o and A.__setitem__('flex', o['flex']); cross = side[A['ja']] != side[A['jb']]; tc = np.where(cross, pl.when(A['jp']), 1e9)
    # the cut faces: points on the upper ones, a raster of the lower ones
    up, lowc = [], []; cell = o.get('cell', max(.1, .6 * o['r'])); ho = np.zeros(len(A['poly']), bool)
    for i in range(N):
        a, b = A['po'][i], A['po'][i + 1]; Q = A['poly'][a:b]; w = A['X'][i] + Q @ A['R'][i][:, :2].T; on = np.abs(np.abs(pl.f(w)) - pl.th / 2) < 1e-4; e = on & np.roll(on, -1); ho[a:b] = e
        if abs(A['R'][i][:, 2] @ pl.n) > .7: continue      # boards lying almost in the plane carry nothing on their edge (their drawn slant is not their simulated one)
        for k in np.flatnonzero(e):
            p, q = w[k], w[(k + 1) % (b - a)]; l = np.linalg.norm(q - p); m = max(2, int(l / cell) + 1); tz = A['R'][i][:, 2] * A['T'][i] / 2
            for s in np.linspace(.02, .98, m):
                for z in np.linspace(-.9, .9, max(1, int(A['T'][i] / cell) + 1)) if A['T'][i] > cell else (0.,): (up if side[i] > 0 else lowc).append((i, *(p + (q - p) * s + tz * z)))
    up, lowc = np.array(up), np.array(lowc); c2 = np.c_[(lowc[:, 1:] - pl.P) @ pl.e1, (lowc[:, 1:] - pl.P) @ pl.e2]; lo = c2.min(0) - 3 * cell; sh = ((c2.max(0) - lo) / cell).astype(int) + 4; ids = np.full(sh, -1, 'i4'); hv = np.argsort(A['M'][lowc[:, 0].astype(int)])
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)): u = ((c2[hv] - lo) / cell).astype(int) + d; ids[u[:, 0], u[:, 1]] = lowc[hv, 0].astype(int)
    sv = lambda: np.savez(out + '/geo.npz', cars=cs, car=-1, slow=o['slow'], plan=np.full(n, o['slow']), kmh=0, plane=pl.pack(), side=side, hot=ho, **whole(), **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')}); sv()
    if E('GEO'): return
    dt = o['dt']; W = B.World(A, dt=dt, mu=o.get('mu', .5)); d = W.d; W.tame(o['tame']); W.vm = o['vm']; f3 = lambda a, t=wp.float32: wp.array(np.asarray(a, 'i4' if t == wp.int32 else 'f4'), dtype=t, device=d); ui = up[:, 0].astype(int); cp = f3(np.einsum('nji,nj->ni', A['R'][ui], up[:, 1:] - A['X'][ui]), wp.vec3); co = f3(ui, wp.int32); nc = f3(np.bincount(ui, minlength=N)[ui]); gi = wp.array(ids, dtype=wp.int32, device=d); sd = f3(side, wp.int32); v3 = lambda a: wp.vec3(*map(float, a)); ud = float(pl.n @ pl.P) - pl.th / 2      # contact where the lower faces are
    print(sc, 'parts', N, 'joints', nj, 'welds', len(wa), 'cut joints', int(cross.sum()), 'balls', len(A['s']), 'mass t', round(A['M'].sum() / 1e3, 1), 'cut points', len(up), f'{time.time() - t0:.0f}s', flush=True); ck = o.get('ck', .06) / dt ** 2; W.ck = ck if 'ck' in o else W.ck; g = 9.81; lc = [False]; x0 = f3(A['X'], wp.vec3); free = f3(np.zeros(N), wp.int32)
    def run(T, soft=1., calm=1.):
        for i in range(max(1, int(round(T / dt)))):
            S = W; L = lambda k, m, a: wp.launch(k, m, a, device=d); L(B.joints, len(S.J[0]), [*S.J, S.x, S.q, S.v, S.w, S.bent, S.used, S.on, S.f, S.tq, soft]); L(B.place, len(S.s), [S.s, S.so, S.x, S.q, S.y])
            if i % 10 == 0: S.g.build(S.y, 2.05 * S.rm)
            L(touch2, len(S.s), [S.g.id, S.y, S.y0, S.so, S.rad, S.rm, S.x, S.v, S.w, S.m, S.ns, S.ck, S.dt, S.mu, S.floor, S.f, S.tq, .65, sd, v3(pl.n), ud, pl.th])
            if lc[0]: L(bear, len(ui), [cp, co, S.x, S.q, S.v, S.w, S.m, nc, v3(pl.n), ud, v3(pl.P), v3(pl.e1), v3(pl.e2), wp.vec2(*map(float, lo)), float(cell), gi, ck, dt, o.get('slip', .06), o.get('sink', 4 * o['r'] + pl.th), S.f, S.tq])
            L(hold, S.n, [S.x, x0, S.v, S.m, sd, int(o.get('low', 1)), free, o.get('dmax', .4), S.ext]); L(B.move, S.n, [S.x, S.q, S.v, S.w, S.m, S.I, S.fix, S.ext, S.ar, wp.vec3(0.), S.f, S.tq, dt, g, calm, S.etq, S.own, S.wl, S.wd, S.vm])
    run(o.get('calm', .12), 1e6, 1 - 40 * dt); W.v.zero_(); W.w.zero_(); W.bent.assign(np.zeros((len(A['ja']), 3), 'f4')); W.used.zero_(); run(.05); print('standing: broken %.4f speed %.2f max %.1f' % ((W.on.numpy() == 0).mean(), np.percentile(np.linalg.norm(W.v.numpy(), axis=1), 99), np.linalg.norm(W.v.numpy(), axis=1).max()), flush=True); 
    if os.environ.get('WHO'):
        from collections import Counter; b = W.on.numpy() == 0; nm = lambda i: B.NAMES[A['mat'][i]]; print(Counter(tuple(sorted((nm(i), nm(j)))) for i, j in zip(A['ja'][b], A['jb'][b]))); cu = np.zeros(N, bool); cu[wa] = cu[wb] = True; print('with a cut part', cu[A['ja'][b]].mean(), cu[A['jb'][b]].mean()); d = np.abs(pl.f(A['jp'][b])); print('distance from cut', np.percentile(d, [5, 50, 95]), 'lightest', np.sort(A['M'])[:8]); v = np.linalg.norm(W.v.numpy(), axis=1); k = np.argsort(-v)[:10]; print([(nm(i), round(float(A['M'][i]), 2), round(float(v[i]), 1), np.round(A['X'][i], 1).tolist()) for i in k]); return
    W.v.zero_(); W.w.zero_(); rel = pl.t0 + .8 * pl.T; done = False
    T_ = 0.; lc[0] = True; FT = 1 / 30 / o['slow']; sub = 4; base = W.on.numpy() != 0
    for f in range(n):
        x, q, on = W.state(); np.savez(f'{out}/{f:04d}.npz', x=x, q=q, on=np.packbits(on.astype(bool)), t=T_)
        if f % 10 == 0: v = np.linalg.norm(W.v.numpy(), axis=1); u = side > 0; M = A['M']; print(f, f'{time.time() - t0:.0f}s t {T_:.2f} broken {1 - on[base & ~cross].astype(bool).mean():.3f} top at {np.round((x[u] * M[u, None]).sum(0) / M[u].sum(), 1).tolist()} bottom {np.round((x[~u] * M[~u, None]).sum(0) / M[~u].sum(), 1).tolist()} speed 99% {np.percentile(v, 99):.0f} max {v.max():.0f}', flush=True)
        for s in range(sub):
            T_ += FT / sub; c = (tc < T_)
            if c.any(): on = W.on.numpy(); on[c] = 0; W.on.assign(on); tc[c] = 1e9
            if T_ > rel and not done: done = True; fr = free.numpy(); fr[fr == 0] = 2; free.assign(fr)
            run(FT / sub)
    print('DONE', flush=True)
if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]))
