"""Long-form #15: two freight trains meet head-on on one track.   python gpu/trains.py KMH SECONDS [h] [OUT]      -> out/tt/KMH/NNNN.npz + mesh.npz
Every vehicle is thin steel plate on a steel frame (plates that fold and tear, frames that buckle), on wheels that stay on the rails until they are pushed off. Coal is loose lumps.
Per train: 3 locomotives of 180 t and the first cars of 100 t; the rest of the 10,000 t rides on the last car that is drawn, so the push from behind is right.
Strengths from published values: a car's frame yields at about 4.5 MN, a locomotive's at 9 MN, couplers break at about 2 MN of pull."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; os.environ.setdefault('CW', '500')
import numpy as np; from crush import Body
KIND = [0, 2, 3, 0, 1, 0, 2, 3, 0, 1, 0, 3, 2, 0]      # cars behind the engines: 0 coal, 1 tank, 2 boxcar, 3 containers
LL, WL, GAP = 19., 13.6, 1.1; NL = 3
def place(i): return i * (LL + GAP) if i < NL else NL * (LL + GAP) + (i - NL) * (WL + GAP)      # distance of vehicle i's front behind the front of the train
def poly(S, prof, x0, x1, h, *a, **k):      # closed shell: side outline (s, z) pulled across the track; s = distance behind the vehicle's front
    p = np.array(prof, float); p = np.r_[p, p[:1]]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; m = max(8, int(d[-1] / h)); t = np.arange(m) / m * d[-1]; Y, Z = np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1]); n = max(2, int((x1 - x0) / h) + 1)
    S.patch(np.stack(np.broadcast_arrays(np.linspace(x0, x1, n)[:, None], -Y[None], Z[None]), -1), *a, closed=(False, True), **k)
    for x in (x0, x1):      # side walls: a grid inside the outline
        from matplotlib.path import Path; lo, hi = p.min(0), p.max(0); nu, nv = [max(2, int(round((b - a_) / h)) + 1) for a_, b in zip(lo, hi)]; U, V = np.meshgrid(np.linspace(lo[0], hi[0], nu), np.linspace(lo[1], hi[1], nv), indexing='ij'); ok = Path(p).contains_points(np.c_[U.ravel(), V.ravel()], radius=1e-6) | Path(p).contains_points(np.c_[U.ravel(), V.ravel()], radius=-1e-6); grid(S, np.stack([np.full(U.shape, x), -U, V], -1), ok.reshape(U.shape), *a, **k)
def grid(S, P, ok, rho, c, part, y=.02, b=.25, bend=.8):      # flat sheet with holes
    n0 = S.n; du, dv = np.linalg.norm(P[1, 0] - P[0, 0]), np.linalg.norm(P[0, 1] - P[0, 0]); m = rho * du * dv; g = np.full(ok.shape, -1); g[ok] = np.arange(ok.sum()); S.add(P[ok], m, part); E = m * c * c
    for a, b_, q, t in [(g[:-1], g[1:], 1, 0), (g[:, :-1], g[:, 1:], 1, 0), (g[:-1, :-1], g[1:, 1:], .6, 0), (g[1:, :-1], g[:-1, 1:], .6, 0), (g[:-2], g[2:], bend, 1), (g[:, :-2], g[:, 2:], bend, 1)]: w = (a >= 0) & (b_ >= 0); S.spring(a[w] + n0, b_[w] + n0, E * q, y * (1.2 if t else 1), 9. if t else b, t)
    q = np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:], g[:-1, 1:]], -1).reshape(-1, 4); q = q[(q >= 0).all(1)] + n0; S.F.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))
def bogie(S, s, h, C, n=2):      # wheels and their frame: one stiff lump, held to the car by its centre pin only
    S.solid([-1., -s - 1.4, 0.], [1., -s + 1.4, .72], .48, 2300. if n == 2 else 4200., C, 3, y=.03, b=.5)
def loco(h, C, ys):      # parts: 0 paint, 1 glass, 2 dark steel, 3 wheels, 4 engine
    S = Body(); w = dict(y=ys(55., .55e6), b=.22)
    S.solid([-1.35, -18.5, .80], [1.35, -.15, 1.6], .45, 1500., C, 2, y=ys(1500., 11e6), b=.30)
    poly(S, [(0, .8), (0, 1.9), (.12, 2.5), (1.3, 2.62), (1.3, .8)], -1.42, 1.42, h, 80., C, 0, y=ys(80., .8e6), b=.25)
    poly(S, [(1.3, 1.4), (1.3, 2.66), (1.75, 4.45), (2.1, 4.72), (4.6, 4.72), (4.8, 4.5), (4.8, 1.4)], -1.55, 1.55, h, 55., C, 0, **w)
    poly(S, [(4.8, 1.55), (4.8, 4.35), (18.2, 4.35), (18.5, 4.), (18.5, 1.55)], -1.02, 1.02, h, 45., C, 0, y=ys(45., .35e6), b=.20)
    S.solid([-.6, -13.5, 1.6], [.6, -7., 3.5], .55, 2600., C, 4, y=ys(2600., 14e6), b=.10); S.solid([-1.2, -12.1, .42], [1.2, -7., .82], .45, 1500., C, 2, y=ys(1500., 2.5e6), b=.25)
    bogie(S, 3.6, h, C, 3); bogie(S, 15.4, h, C, 3); S.weld(h, C, y=.012, b=.10, reach=1.5); return S.arrays(), 180e3
def wagon(kind, h, C, ys, r):
    S = Body(); L = WL - .2
    S.solid([-.45, -L, .85], [.45, -.1, 1.35], .45, 1800., C, 2, y=ys(1800., 9e6), b=.30)
    if kind == 0:
        for s in (-1, 1): S.panel([s * 1.48, -.2, 1.3], [0, -L + .3, 0], [0, 0, 2.7], h, 50., C, 0, y=ys(50., .32e6), b=.16)
        for y in (-.2, -L + .1): S.panel([-1.48, y, 1.3], [2.96, 0, 0], [0, 0, 2.7], h, 50., C, 0, y=ys(50., .32e6), b=.16)
        S.panel([-1.48, -.2, 1.35], [2.96, 0, 0], [0, -L + .3, 0], h, 60., C, 2, y=ys(60., .4e6), b=.16)
    elif kind == 1:
        S.tube([0, -.3, 2.72], [0, -L + .1, 2.72], [.9, 1.38, 1.42, 1.42, 1.42, 1.42, 1.42, 1.42, 1.38, .9], h, 75., C, 0, y=ys(75., 1.1e6), b=.20)
        for y in (-2., -L + 2.): S.solid([-1.2, y - .3, 1.3], [1.2, y + .3, 1.75], .45, 1200., C, 2)
    elif kind == 2: poly(S, [(.1, 1.3), (.1, 4.25), (L, 4.25), (L, 1.3)], -1.46, 1.46, h, 45., C, 0, y=ys(45., .24e6), b=.15)
    else:
        for a in (.2, 6.9): poly(S, [(a, 1.42), (a, 4.1), (a + 6.4, 4.1), (a + 6.4, 1.42)], -1.3, 1.3, h, 40., C, 0, y=ys(40., .22e6), b=.15)
    bogie(S, 2.1, h, C); bogie(S, 11.5, h, C); S.weld(h, C, y=.012, b=.10, reach=1.5); A = S.arrays()
    if kind == 0:      # coal
        d = .52; G = np.stack(np.meshgrid(np.arange(-1.15, 1.2, d), -np.arange(.6, L - .3, d), 1.85 + d * np.arange(5), indexing='ij'), -1).reshape(-1, 3); G = G + r.normal(0, .02, G.shape); n = len(A['X']); A['X'] = np.r_[A['X'], G]; A['part'] = np.r_[A['part'], np.full(len(G), 7)]; A['M'] = np.r_[A['M'], np.full(len(G), 72e3 / len(G))]
    return A, 100e3
def train(h, C, nc, r):      # heading +y with its front at y = 0
    ys = lambda rho, N: min(.05, N / (rho * C * C)); O = dict(X=[], M=[], part=[], F=[], I=[], J=[], k=[], y=[], b=[], T=[], veh=[]); o = 0; ends = []
    for i in range(NL + nc):
        A, M = loco(h, C, ys) if i < NL else wagon(KIND[(i - NL) % len(KIND)], h, C, ys, r); q = A['part'] == 7; st = A['M'][~q].sum(); A['k'] = A['k'] / h * 1.; miss = M - A['M'].sum()
        low = ~q & (A['X'][:, 2] < 2.6) & (A['X'][:, 2] > .8); A['M'][low] += max(0., miss) * A['M'][low] / A['M'][low].sum()      # load
        A['X'][:, 1] -= place(i); f = [np.where((A['part'] == 2) & (abs(A['X'][:, 0]) < .5) & (A['X'][:, 1] * -1 - place(i) < .5))[0], np.where((A['part'] == 2) & (abs(A['X'][:, 0]) < .5) & (-A['X'][:, 1] - place(i) > (18.1 if i < NL else 12.95)) & (A['X'][:, 2] < 1.6))[0]]; ends.append([w + o for w in f])
        for k_ in 'X M part k y b T'.split(): O[k_].append(A[k_])
        for k_ in 'FIJ': O[k_].append(A[k_] + o)
        O['veh'].append(np.full(len(A['X']), i)); o += len(A['X'])
    X = np.concatenate(O['X']); M = np.concatenate(O['M'])
    for i in range(NL + nc - 1):      # couplers: one ball joint between two frames
        a, b = ends[i][1], ends[i + 1][0]; c = np.array([[r.normal(0, .02), (X[a, 1].min() + X[b, 1].max()) / 2, 1.1 + r.normal(0, .02)]]); O['X'].append(c); O['M'].append([600.]); O['part'].append([2]); O['veh'].append([i])
        for e in (a, b): O['I'].append(e); O['J'].append(np.full(len(e), o)); O['k'].append(np.full(len(e), 60e6 / len(e))); O['y'].append(np.full(len(e), .10)); O['b'].append(np.full(len(e), .16)); O['T'].append(np.zeros(len(e), int))
        o += 1
    R = {k_: np.concatenate(v) for k_, v in O.items()}; R['X'][:, 0] += .0; return R
def both(h, C, nc, gap):
    r = np.random.default_rng(5); a, b = train(h, C, nc, r), train(h, C, nc, r); a['X'][:, 1] -= gap / 2; b['X'][:, 0] *= -1; b['X'][:, 1] = -b['X'][:, 1] + gap / 2; b['F'] = b['F']; R = {}; n = len(a['X'])
    for k_ in a: R[k_] = np.concatenate([a[k_], b[k_] + n if k_ in 'FIJ' else b[k_]])
    R['side'] = np.r_[np.zeros(n, int), np.ones(len(b['X']), int)]; return R
if __name__ == '__main__':
    kmh = float(sys.argv[1]); TT = float(sys.argv[2]); h = float(sys.argv[3]) if len(sys.argv) > 3 else .36; out = sys.argv[4] if len(sys.argv) > 4 else f'out/tt/{kmh:.0f}'; v0 = kmh / 3.6; C = max(450., 1.3 * v0); nc = int(os.environ.get('NC', 11)); FT = float(os.environ.get('FT', {50: 1 / 40, 100: 1 / 60, 200: 1 / 75, 400: 1 / 100, 800: 1 / 180, 1600: 1 / 360, 3200: 1 / 600}.get(kmh, 1 / 60))); import tnet
    os.makedirs(out, exist_ok=True); A = both(h, C, nc, 2 * v0 * .05); side = A['side']; veh = A['veh']; coal = A['part'] == 7; body = side * 100 + veh; body = np.where(coal, 1000 + np.arange(len(body)), body); rail = ((A['part'] == 3) & (A['X'][:, 2] < .01)).astype('i8'); hold = np.where(rail == 1, .35 * 100e3 * 9.81 / 40, 0.)
    last = veh == veh.max(); A['M'] = A['M'].astype(float); own = A['M'][side == 0].sum()
    for s in (0, 1): w = last & (side == s) & ~coal; A['M'][w] *= 1 + max(0, 1e7 - own) / A['M'][w].sum()
    S = tnet.Sim(A, h, body, side, rail, hold); S.vmax = 1.6 * v0 + 60; S.v[:, 1] = np.where(side == 0, v0, -v0); S.pairs(); m = S.m; X = S.x
    y1 = place(NL + nc) + 60; c = .5; gx, gy = np.arange(-60, 60 + c, c), np.arange(-y1, y1 + c, c); Z = np.where(abs(gx) < 1.9, -.0, np.maximum(-.75, -.0 - (abs(gx) - 1.9) * .55))[:, None] * np.ones((1, len(gy))); G, G0, SC = Z.copy(), Z.copy(), Z * 0
    np.savez(out + '/mesh.npz', X=X.astype('f4'), F=A['F'], part=A['part'], side=side, veh=veh, gx=gx, gy=gy, G0=Z.astype('f4'), FT=FT, v0=v0, h=h, nc=nc); ns = max(1, int(math.ceil(FT / S.dt))); dt = FT / ns; n = int(round(TT / FT)); t0 = time.time(); E = lambda: .5 * (m * (S.v ** 2).sum(1)).sum(); E0 = E(); light = ~last; grp = side * 100 + veh; ng = grp.max() + 1; cnt = np.maximum(1, np.bincount(grp, minlength=ng))[:, None]
    print(f'{kmh:.0f} km/h: nodes {len(m)}, springs {len(A["I"])}, {ns} steps a frame, {n} frames, train {A["M"][side == 0].sum() / 1e3:.0f} t', flush=True)
    for fr in range(n + 1):
        al = S.tris(); c0 = np.stack([np.bincount(grp, S.x[:, q], ng) for q in range(3)], 1) / cnt; np.savez(f'{out}/{fr:04d}.npz', c=c0, x=np.clip(np.round((S.x - c0[grp]) / .003), -32000, 32000).astype('i2'), al=np.packbits(al), G=(G - Z).astype('f2'), SC=np.packbits(SC > .15))
        if not np.isfinite(S.x).all(): print('BLOWN UP at', fr); break
        if fr % max(1, n // 12) == 0: sp = np.linalg.norm(S.v, axis=1); a = side == 0; print(f'{fr:4d} t {fr * FT:5.2f}  tail a {S.v[last & a, 1].mean() * 3.6:6.1f} km/h  energy {E() / E0:.4f}  torn {1 - al.mean():.3f}  top {np.percentile(S.x[light, 2], 99.9):5.1f} m  wide {np.percentile(abs(S.x[light, 0]), 99.9):5.1f}  fastest {np.percentile(sp[light], 99.9) * 3.6:6.0f} km/h  off rails {1 - S.rail[rail == 1].mean():.2f}  {time.time() - t0:.0f} s' if fr else f'start {time.time() - t0:.0f} s', flush=True)
        S.run(ns, dt, h * h * .8, G, G0, SC, np.array([gx[0], gy[0]]), c, .5, 3e5, 4e5)
    print('DONE', kmh, round(time.time() - t0), 's')
