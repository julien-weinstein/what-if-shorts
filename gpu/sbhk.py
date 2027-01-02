"""Hong Kong under a 2,048 m lightsaber, swung from Victoria Peak (long-form #20).   python gpu/sbhk.py SECONDS  -> out/sb/hk.npz
Real outlines and heights; the blade sweeps one plane that falls away from the Peak. Above it every tower is a stack of 12 m storeys-blocks held by joints that snap; it slides off on the molten cut, tips, and breaks on what it hits. Everything else stands still and is hit."""
import numpy as np, math, sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]; os.chdir(H_ + '/..')
EYE = np.array([-1040., -1190.]); TO = np.array([965., 1578.]); TO /= np.linalg.norm(TO); GR = .22 * TO + .16 * np.array([TO[1], -TO[0]]); L, BH, R_, T0, TS = 2048., 12., 4.2, .5, 2.2; SWEEP = math.radians(170)
def area(P): x, y = P.T; return ((x * np.roll(y, -1) - np.roll(x, -1) * y).sum()) / 2
def town():
    z = np.load('out/nb/map/hkg_b.npz', allow_pickle=True); P, O, H = z['P'], z['O'], z['H'].copy(); [H.__setitem__(np.flatnonzero(np.char.find(z['NM'], n) >= 0), h) for n, h in (('Bank of China Tower', 315.), ('Standard Chartered Bank Building', 185.), ('Entertainment Building', 150.), ('Bank of China Building', 68.), ('Agricultural Bank of China', 120.))]; D = np.load('out/nb/map/hkg_z.npy'); PL = [P[O[i]:O[i + 1]].astype(float) for i in range(len(H))]; PL = [p[:-1] if len(p) > 3 and np.allclose(p[0], p[-1]) else p for p in PL]; PL = [p if area(p) > 0 else p[::-1] for p in PL]; C = np.array([p.mean(0) for p in PL]); A = np.array([area(p) for p in PL]); r = np.random.default_rng(4)
    g = np.maximum(D[((6000 - C[:, 1]) / 20).astype(int).clip(0, 599), ((C[:, 0] + 6000) / 20).astype(int).clip(0, 599)], 3.)
    from scipy.spatial import cKDTree; k = H > 0; d, j = cKDTree(C[k]).query(C, 6); near = np.median(H[k][j], 1); H = np.where(k, H, np.clip(near * r.uniform(.5, 1.0, len(H)) * np.clip(np.sqrt(np.maximum(A, 1)) / 22, .25, 1.1), 6, 130)); ok = A > 40; i = np.flatnonzero(ok); order = np.argsort(-H[i]); i = i[order]
    keep = []; cen = cKDTree(C[i]); gone = np.zeros(len(i), bool)      # doubles: a part inside a taller one
    for a in range(len(i)):
        if gone[a]: continue
        keep.append(i[a]); rad = math.sqrt(A[i[a]]) * .45
        for b in cen.query_ball_point(C[i[a]], rad):
            if b > a and A[i[b]] < 1.4 * A[i[a]]: gone[b] = True
    i = np.array(keep); return [PL[q] for q in i], C[i], A[i], H[i], g[i]
Z0 = 436.
def plane(p): return Z0 - (np.atleast_2d(p) - EYE) @ GR
def when(p): d = np.atleast_2d(p) - EYE; a = np.arctan2(d @ np.array([-TO[1], TO[0]]), d @ TO); return T0 + (a + SWEEP / 2) / SWEEP * TS      # from right to left
def inside(P, G):
    ins = np.zeros(len(G), bool)
    for (x1, y1), (x2, y2) in zip(P, np.roll(P, -1, 0)): c = (y1 > G[:, 1]) != (y2 > G[:, 1]); ins ^= c & (G[:, 0] < (x2 - x1) * (G[:, 1] - y1) / (y2 - y1 + 1e-12) + x1)
    return ins
def rim(P, st):      # points along the outline, a little inside
    o = []; c = P.mean(0)
    for a, b in zip(P, np.roll(P, -1, 0)): l = np.linalg.norm(b - a); n = max(1, int(round(l / st))); o.append(a + (b - a) * (np.arange(n)[:, None] + .5) / n)
    q = np.concatenate(o); d = c - q; l = np.linalg.norm(d, axis=1, keepdims=True); return q + d / np.maximum(l, 1e-6) * np.minimum(R_ * .8, .6 * l)
def stacks(PL, C, A, H, G):      # the cut towers
    d = np.linalg.norm(C - EYE, axis=1); top = G + H; pz = plane(C); cut = np.flatnonzero((d < L - 20) & (d > 150) & (top > pz + 10) & (pz > G + 4) & ((C - EYE) @ TO > 0)); return cut
SF = float(os.environ.get('SF', 1))      # strength of the joints between the 12 m pieces
def main(T):
    import warp as wp, build as B; from scipy.spatial import cKDTree; PL, C, A, H, G = town(); cut = stacks(PL, C, A, H, G); print('buildings', len(C), 'cut', len(cut), 'tallest top', np.sort((G + H - plane(C))[cut])[-8:].round()); rn = np.random.default_rng(1)
    X, M, I, S, so, J, base, bid, lv, ar = [], [], [], [], [], [], [], [], [], []; cp, co = [], []
    for b in cut:
        P, c = PL[b], C[b]; zb = float(plane(c)[0]); h = G[b] + H[b] - zb; n = max(1, int(round(h / BH))); e = np.linspace(0, h, n + 1); W = math.sqrt(A[b]); Q = rim(P, 2.1 * R_); up = 0
        ix, iy = ((P - c) ** 2).mean(0) * .6; m_ = 260. * A[b] * h / n; i0 = len(X)
        for k in range(n):
            z = zb + (e[k] + e[k + 1]) / 2; X.append([*c, z]); M.append(m_); t = h / n; I.append([m_ * (iy + t * t / 12), m_ * (ix + t * t / 12), m_ * (ix + iy)]); bid.append(b); lv.append(k); ar.append([W * t, W * t, A[b]]); i = len(X) - 1
            s = np.c_[Q - c, np.zeros(len(Q))]; lo = np.maximum(0, plane(Q) - zb) if k == 0 else 0; s[:, 2] += lo * .5; S.append(s); so += [i] * len(s)
            if k == n - 1: S.append([[0, 0, t / 2 - R_]]); so += [i]
            if k: ab = (n - k) * m_ * 9.81; J.append((i - 1, i, [*c, zb + e[k]], SF * (ab * 3.5 * rn.lognormal(0, .3) + 2e7), SF * (ab * W * 1.5 * rn.lognormal(0, .3) + 2e8), .03))
        g = np.stack(np.meshgrid(np.arange(P[:, 0].min(), P[:, 0].max() + 3, 5.), np.arange(P[:, 1].min(), P[:, 1].max() + 3, 5.)), -1).reshape(-1, 2); g = np.r_[g[inside(P, g)], rim(P, 5.)]; cp += np.c_[g - c, plane(g) - (zb + e[1] / 2)].tolist(); co += [i0] * len(g)
    nb = len(X); st = np.setdiff1d(np.arange(len(C)), []); dd = cKDTree(C[cut]).query(C)[0]; ahead = ((C - EYE) @ TO > 0) & (np.linalg.norm(C - EYE, axis=1) < L + 250); st = st[(dd < 230) & ahead]; fixp = []
    for b in st:      # what stands still
        top = min(G[b] + H[b], float(plane(C[b])[0]) if b in set(cut.tolist()) else 1e9); zz = np.arange(top - R_, max(G[b], top - 90), -2. * R_); Q = rim(PL[b], 2. * R_)[::1]
        for z in zz: fixp.append(np.c_[Q, np.full(len(Q), z)])
        g = np.stack(np.meshgrid(np.arange(PL[b][:, 0].min() + R_, PL[b][:, 0].max(), 2 * R_), np.arange(PL[b][:, 1].min() + R_, PL[b][:, 1].max(), 2 * R_)), -1).reshape(-1, 2); g = g[inside(PL[b], g)]; len(g) and b not in cut and fixp.append(np.c_[g, np.full(len(g), top - R_)])
    F = np.concatenate(fixp); X.append([0, 0, 0]); M.append(1e12); I.append([1e18] * 3); S.append(F); so += [nb] * len(F); ar.append([1, 1, 1]); S = np.concatenate(S); so = np.array(so); X = np.array(X, float); N = len(X); print('blocks', nb, 'balls', len(S), 'fixed', len(F), flush=True)
    fix = np.zeros(N, int); fix[-1] = 1; j = list(zip(*J)); hw = np.sqrt(np.array(ar)[:, 2]); sq = [np.array([[-a, -a], [a, -a], [a, a], [-a, a]]) / 2 for a in hw]; A_ = dict(X=X, R=np.tile(np.eye(3), (N, 1, 1)), M=np.array(M), I=np.array(I), T=np.full(N, BH), A=np.array(ar)[:, 2], poly=np.concatenate(sq), po=np.arange(N + 1) * 4, s=S, so=so, w=S + X[so], ja=np.array(j[0]), jb=np.array(j[1]), jp=np.array(j[2]), js=np.c_[j[3], j[4], j[5]], r=R_, fix=fix, flex=(.5, .02)); dt = 2.5e-3; W = B.World(A_, dt=dt, mu=.45, floor=-1e5); W.vm = 90.; W.wl.assign(np.full(N, 1.3, 'f4'))
    f3 = lambda a, t=wp.float32: wp.array(np.asarray(a), dtype=t); gs = 4.; lo = np.array([-3300., -2000.]); nx = 1500; stub = np.zeros((nx, nx), 'i4'); D = np.load('out/nb/map/hkg_z.npy')
    for b in cut: P = PL[b]; a0 = ((P.min(0) - lo) / gs).astype(int) - 1; a1 = ((P.max(0) - lo) / gs).astype(int) + 2; g = np.stack(np.meshgrid(np.arange(a0[0], a1[0]), np.arange(a0[1], a1[1]), indexing='ij'), -1).reshape(-1, 2); k = inside(P, lo + (g + .5) * gs); g = g[k]; stub[g[:, 0], g[:, 1]] = 1
    hm = f3(np.maximum(D, 2.).astype('f4')); stub = f3(stub, wp.int32); cp, co = f3(np.array(cp, 'f4'), wp.vec3), np.array(co); nc = f3(np.bincount(co, minlength=N)[co].astype('f4')); co = f3(co.astype('i4'), wp.int32); nn = np.array([*GR, 1.]) / math.sqrt(1 + GR @ GR); tcut = when(C[np.array(bid)]); first = np.array(lv) == 0; go = np.zeros(N, bool); go[-1] = True; x0 = X.copy()
    Q, E = [], []; fps = 30; t = 0.; n = int(T * fps); sub = max(1, int(round(1 / fps / dt))); fx = W.fix.numpy(); fx[:nb] = 1; W.fix.assign(fx); on0 = None
    for f in range(n):
        x, q, on = W.state(); Q.append(np.c_[x[:nb], q[:nb]].astype('f4')); E.append(on.copy())
        if f % 30 == 0: v = np.linalg.norm(W.v.numpy()[:nb], axis=1); print(f, 't %.1f' % t, 'broken %.3f' % (on == 0).mean(), 'moved>10m %.2f' % (np.linalg.norm(x[:nb] - x0[:nb], axis=1) > 10).mean(), 'speed 50/99 %.0f %.0f' % (np.median(v), np.percentile(v, 99)), flush=True)
        for _ in range(sub):
            k = ~go[:nb] & (tcut <= t)
            if k.any(): go[:nb] |= k; fx = W.fix.numpy(); fx[:nb][k] = 0; W.fix.assign(fx)
            wp.launch(slide, len(co), [cp, co, W.x, W.q, W.v, W.w, W.m, nc, wp.vec3(*nn), float(nn[:2] @ EYE + nn[2] * Z0), wp.vec2(*lo), gs, stub, nx, dt, W.f, W.tq]); wp.launch(ground, len(W.s), [W.y, W.so, W.x, W.v, W.w, W.m, W.ns, W.fix, hm, R_, dt, W.f, W.tq]); W.run(dt); t += dt
    np.savez(f"out/sb/{os.environ.get('AS', 'hk')}.npz", Q=np.array(Q), on=np.packbits(np.array(E).astype(bool), axis=1), nj=len(J), ja=A_['ja'], jb=A_['jb'], bid=np.array(bid), lv=np.array(lv), x0=x0[:nb], cut=cut, fps=fps); print('DONE', flush=True)
try:
    import warp as wp
    @wp.kernel
    def slide(cp: wp.array(dtype=wp.vec3), co: wp.array(dtype=wp.int32), x: wp.array(dtype=wp.vec3), q: wp.array(dtype=wp.quat), v: wp.array(dtype=wp.vec3), w: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), nc: wp.array(dtype=wp.float32), n: wp.vec3, d: wp.float32, lo: wp.vec2, gs: wp.float32, stub: wp.array2d(dtype=wp.int32), nx: wp.int32, dt: wp.float32, f: wp.array(dtype=wp.vec3), tq: wp.array(dtype=wp.vec3)):
        i = wp.tid(); a = co[i]; r = wp.quat_rotate(q[a], cp[i]); p = x[a] + r; h = wp.dot(p, n) - d
        if h > 0.0 or h < -9.0: return
        u = wp.int32((p[0] - lo[0]) / gs); k = wp.int32((p[1] - lo[1]) / gs)
        if u < 0 or k < 0 or u >= nx or k >= nx: return
        if stub[u, k] == 0: return
        mm = m[a] * 6.0 / nc[a]; vp = v[a] + wp.cross(w[a], r); un = wp.dot(vp, n); fn = wp.max(0.0, -mm * 14.0 * 14.0 * h - mm * 18.0 * un); ut = vp - n * un; l = wp.length(ut) + 1.0e-6; F = n * fn - ut / l * wp.min(.05 * fn, .2 * mm / dt * l); wp.atomic_add(f, a, F); wp.atomic_add(tq, a, wp.cross(r, F))
    @wp.kernel
    def ground(y: wp.array(dtype=wp.vec3), so: wp.array(dtype=wp.int32), x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), w: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), ns: wp.array(dtype=wp.float32), fix: wp.array(dtype=wp.int32), hm: wp.array2d(dtype=wp.float32), R: wp.float32, dt: wp.float32, f: wp.array(dtype=wp.vec3), tq: wp.array(dtype=wp.vec3)):
        i = wp.tid(); a = so[i]
        if fix[a] == 1: return
        p = y[i]; g = hm[wp.clamp(wp.int32((6000.0 - p[1]) / 20.0), 0, 599), wp.clamp(wp.int32((p[0] + 6000.0) / 20.0), 0, 599)]; z = g + R * .6 - p[2]
        if z <= 0.0: return
        r = p - x[a]; vp = v[a] + wp.cross(w[a], r); mm = m[a] / ns[a] * 1.5; fn = mm * .02 / dt / dt * wp.min(z, 2.0)
        if vp[2] > 0.0: fn = fn * .1
        fn = fn - .2 * mm / dt * wp.min(vp[2], 0.0); h = wp.vec3(vp[0], vp[1], 0.0); l = wp.length(h) + 1.0e-6; F = wp.vec3(0.0, 0.0, fn) - h / l * wp.min(.7 * fn, .2 * mm / dt * l); wp.atomic_add(f, a, F); wp.atomic_add(tq, a, wp.cross(r, F))
except ImportError: pass
if __name__ == '__main__': main(float(sys.argv[1]))
