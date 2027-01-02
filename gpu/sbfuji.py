"""Mount Fuji's top cut off by an 8,192 m lightsaber (long-form #20).   python gpu/sbfuji.py SECONDS  -> out/sb/fuji.npz
Real terrain (20 m). The cut slopes 14 degrees down towards the viewer (-y), so the top slides that way on its molten face, breaks up over the edge and runs down the flank. Blocks of rock held by joints, on the real ground. U = 10 m: the solver works in units of ten metres with gravity to match."""
import numpy as np, math, sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]; os.chdir(H_ + '/..')
TILT = math.radians(14.); ZC = 2950.; MU = .05; CELL = 20.; LAY = (0., 170., 340., 560., 1200.)      # height of the cut at the axis; layers above the cut
def terrain():
    from scipy import ndimage as ND; z = np.load('out/nb/map/fuj_z.npy'); z = ND.gaussian_filter(z, .8); n = z.shape[0]; a = (np.arange(n) + .5) * CELL - 16000; i, j = np.unravel_index(z.argmax(), z.shape); return z, a, a[j], -a[i]      # z[row, col]; x = a[col], y = -a[row]
def cut_plane(x, y, cx, cy): return ZC + (y - cy) * math.tan(TILT)
def blocks(seed=6):      # Voronoi columns x layers on the part above the cut -> labels per terrain cell, layer limits
    z, a, cx, cy = terrain(); X, Y = np.meshgrid(a, -a); pz = cut_plane(X, Y, cx, cy); R = np.hypot(X - cx, Y - cy); m = (z > pz + 4) & (R < 5200); from scipy import ndimage as ND; lb, k = ND.label(m); m = lb == lb[np.unravel_index(np.argmin(R), R.shape)]; r = np.random.default_rng(seed); pts = []
    for p in r.uniform(-1, 1, (60000, 2)) * 4200 + [cx, cy]:
        if all(np.hypot(*(p - q)) > 150 for q in pts): pts.append(p)
    from scipy.spatial import cKDTree; wob = [ND.gaussian_filter(r.normal(0, 1, z.shape), 3.) for _ in range(2)]; wob = [w / w.std() * 26 for w in wob]; lab = np.full(z.shape, -1, 'i4'); lab[m] = cKDTree(np.array(pts)).query(np.c_[(X + wob[0])[m], (Y + wob[1])[m]])[1]; return z, a, cx, cy, X, Y, pz, m, lab, np.array(pts)
def main(T):
    import warp as wp, build as B; from sbhk import rim; from scipy.spatial import cKDTree; z, a, cx, cy, X, Y, pz, m, lab, pts = blocks(); U = 10.; rn = np.random.default_rng(2); P, M, I, S, so, lay, col = [], [], [], [], [], [], []; h = z - pz; RB = 32.
    for c in np.unique(lab[m]):
        q = lab == c; x, y, hh, p0 = X[q], Y[q], h[q], pz[q]; jit = rn.uniform(-35, 35)
        for k in range(len(LAY) - 1):
            lo, hi = max(0, LAY[k] + (jit if k else 0)), LAY[k + 1] + jit; d = np.clip(hh, lo, hi) - lo; n = d > 8
            if n.sum() < 6: continue
            zc = p0[n] + lo + d[n] / 2; w = d[n]; cc = np.array([np.average(x[n], weights=w), np.average(y[n], weights=w), np.average(zc, weights=w)]); mass = 2300. * CELL ** 2 * w.sum(); v = [np.average((q_ - c_) ** 2, weights=w) + e for q_, c_, e in zip((x[n], y[n], zc), cc, (35, 35, np.average(w ** 2, weights=w) / 12))]; g = np.c_[x[n], y[n]]; st = np.flatnonzero((np.round(x[n] / CELL).astype(int) % 2 == 0) & (np.round(y[n] / CELL).astype(int) % 2 == 0)); st = st if len(st) > 3 else np.arange(len(g)); i = len(P)
            for s in st:
                dd = d[n][s]; zz = [zc[s] - dd / 2 + RB, zc[s] + dd / 2 - RB] if dd > 2.2 * RB else [zc[s]]
                for e in zz: S.append([*g[s], e] - cc); so.append(i)
            P.append(cc); M.append(mass); I.append([mass * (v[1] + v[2]), mass * (v[0] + v[2]), mass * (v[0] + v[1])]); lay.append(k); col.append(c)
    P, M, I, S, so, lay, col = [np.array(q) for q in (P, M, I, S, so, lay, col)]; N = len(P); w = S + P[so]; row = lambda v, s_: ((v * s_ + 16000) / CELL).astype(int).clip(0, 1599); base = pz[row(w[:, 1], -1), row(w[:, 0], 1)]; lim = np.clip((w[:, 2] - base) * math.cos(TILT) - .5, 0, RB * .9); tr = cKDTree(w); pr = tr.query_pairs(70., output_type='ndarray'); A_, B_ = so[pr[:, 0]], so[pr[:, 1]]; k = A_ != B_; pr, A_, B_ = pr[k], A_[k], B_[k]; key = np.minimum(A_, B_) * N + np.maximum(A_, B_); u, inv = np.unique(key, return_inverse=True); cnt = np.bincount(inv); jp = np.zeros((len(u), 3)); np.add.at(jp, inv, (w[pr[:, 0]] + w[pr[:, 1]]) / 2); jp /= cnt[:, None]; ja, jb = u // N, u % N; mm = np.minimum(M[ja], M[jb]); print('blocks', N, 'joints', len(u), 'balls', len(S), 'rock km3 %.2f' % (M.sum() / 2300 / 1e9), 'cut %.0f m wide' % (2 * math.sqrt(m.sum() * 400 / math.pi)), flush=True)
    sz = np.sqrt(I[:, 0] / M) * 2; dt = .01; js = np.c_[mm * 9.81 * 2.2 * rn.lognormal(0, .4, len(u)), mm * 9.81 * 90 * rn.lognormal(0, .4, len(u)), np.full(len(u), .04)]; sq = [np.array([[-b, -b], [b, -b], [b, b], [-b, b]]) for b in sz / 2]; A = dict(X=P, R=np.tile(np.eye(3), (N, 1, 1)), M=M, I=I, T=sz, A=sz * sz, poly=np.concatenate(sq), po=np.arange(N + 1) * 4, s=S, so=so, w=w, ja=ja, jb=jb, jp=jp, js=js, r=RB, fix=np.zeros(N, int), flex=(4., .02)); W = B.World(A, dt=dt, mu=.35, floor=-1e6); W.vm = 130.; W.wl.assign(np.full(N, .35, 'f4')); W.own = 0.
    f3 = lambda q, t=wp.float32: wp.array(np.asarray(q, 'f4'), dtype=t); g0 = np.where(np.hypot(X - cx, Y - cy) < 5200, np.minimum(pz, z), z); hm = f3(g0); cutm = f3(m.astype('f4')); lim = f3(lim); Q, E = [], []; fps = 6; t = 0.; n = int(T * fps); sub = int(round(1 / fps / dt))
    for f in range(n):
        x, q, on = W.state(); Q.append(np.c_[x, q].astype('f4')); E.append(on.copy())
        if f % 30 == 0: v = np.linalg.norm(W.v.numpy(), axis=1); print(f, 't %.1f' % t, 'broken %.3f' % (on == 0).mean(), 'middle moved %.0f m' % -(np.average(x[:, 1] - P[:, 1], weights=M)), 'height %.0f' % np.average(x[:, 2], weights=M), 'speed 50/99 %.0f %.0f' % (np.median(v), np.percentile(v, 99)), flush=True)
        for _ in range(sub): wp.launch(land, len(W.s), [W.y, W.so, W.x, W.v, W.w, W.m, W.ns, hm, cutm, lim, RB, dt, W.f, W.tq]); W.run(dt); t += dt
    np.savez('out/sb/fuji.npz', Q=np.array(Q), on=np.packbits(np.array(E).astype(bool), axis=1), nj=len(u), ja=ja, jb=jb, jp=jp, lay=lay, col=col, P=P, M=M, fps=fps); print('DONE')
import warp as wp
@wp.func
def hgt(hm: wp.array2d(dtype=wp.float32), x: wp.float32, y: wp.float32): u = wp.clamp((x + 16000.0) / 20.0 - .5, 0.0, 1598.0); v = wp.clamp((16000.0 - y) / 20.0 - .5, 0.0, 1598.0); i = int(v); j = int(u); a = v - float(i); b = u - float(j); return (hm[i, j] * (1.0 - b) + hm[i, j + 1] * b) * (1.0 - a) + (hm[i + 1, j] * (1.0 - b) + hm[i + 1, j + 1] * b) * a
@wp.kernel
def land(y: wp.array(dtype=wp.vec3), so: wp.array(dtype=wp.int32), x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), w: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), ns: wp.array(dtype=wp.float32), hm: wp.array2d(dtype=wp.float32), cut: wp.array2d(dtype=wp.float32), lim: wp.array(dtype=wp.float32), R: wp.float32, dt: wp.float32, f: wp.array(dtype=wp.vec3), tq: wp.array(dtype=wp.vec3)):
    i = wp.tid(); a = so[i]; p = y[i]; g = hgt(hm, p[0], p[1]); d = p[2] - g
    if d > R * 1.3: return
    sx = (hgt(hm, p[0] + 30.0, p[1]) - hgt(hm, p[0] - 30.0, p[1])) / 60.0; sy = (hgt(hm, p[0], p[1] + 30.0) - hgt(hm, p[0], p[1] - 30.0)) / 60.0; n = wp.normalize(wp.vec3(-sx, -sy, 1.0)); z = lim[i] - d * n[2]
    if z <= 0.0: return
    r = p - x[a]; vp = v[a] + wp.cross(w[a], r); un = wp.dot(vp, n); mm = m[a] / ns[a] * 2.0; fn = mm * .01 / dt / dt * wp.min(z, 25.0)
    if un > 0.0: fn = fn * .1
    fn = fn - .1 * mm / dt * wp.min(un, 0.0); ut = vp - n * un; l = wp.length(ut) + 1.0e-6; c = hgt(cut, p[0], p[1]); mu = .05 * c + .42 * (1.0 - c); F = n * fn - ut / l * wp.min(mu * fn, .1 * mm / dt * l); wp.atomic_add(f, a, F); wp.atomic_add(tq, a, wp.cross(r, F))
if __name__ == '__main__': main(float(sys.argv[1]))
