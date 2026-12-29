"""The mountain-sized truck lands on a city. The truck (bigtruck.py run) moves the air, the air and the truck break the city, broken buildings and scoured ground feed the dust.   python gpu/landing.py TRUCKDIR OUT CELL [radius m]
One way only: air under the truck weighs about 3 % of the truck and the city far less, so neither can slow it. Buildings: storeys grouped in lumps; a lump lets go when the wind's pressure passes its strength (whole-building failure 5 to 25 kPa), when what holds it up is gone, or when the truck reaches it."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp; from dust import Air, tri, vel, F3
V3, F1, I1 = wp.array(dtype=wp.vec3), wp.array(dtype=wp.float32), wp.array(dtype=wp.int32)
def city(R=5500., seed=4):      # one lump per row: centre, size, building number, lump below (-1 = ground)
    r = np.random.default_rng(seed); X, Z, B, U = [], [], [], []; n = 0; P = 130.
    for i in range(int(-R / P), int(R / P) + 1):
        for j in range(int(-R / P), int(R / P) + 1):
            c = np.array([i, j]) * P; d = np.hypot(*c)
            if d > R or r.random() < .05: continue
            core = math.exp(-(d / 1100.) ** 2)
            for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                w = r.uniform(26, 46, 2); H = r.lognormal(math.log(14 + 120 * core), .45) * (1 + 1.2 * (r.random() < .1) * core); H = min(H, 420.); m = max(1, int(round(H / 32))); h = H / m; q = c + np.array([a, b]) * 27.
                for s in range(m): t = 1 - .25 * (s > .7 * m) * (H > 150); X.append([*q, (s + .5) * h]); Z.append([w[0] * t, w[1] * t, h]); B.append(n); U.append(len(U) - 1 if s else -1)
                n += 1
    return np.array(X, 'f4'), np.array(Z, 'f4'), np.array(B, 'i4'), np.array(U, 'i4')
def pieces(X, Z, B, U, xm=750.):      # buildings within xm of the rock's path become floors, window walls and roof gear. Returns also kg per m2 of the face each shows the wind, and kind: 0 lump, 1 wall, 2 floor, 3 roof gear
    r = np.random.default_rng(6); near = np.abs(X[:, 0]) < xm; x, z, b, u, ma, kd = [list(q[~near]) for q in (X, Z, B, U)] + [list(200. * Z[~near][:, :2].min(1)), [0] * int((~near).sum())]; re = np.full(len(X), -1); re[~near] = np.arange((~near).sum()); u = [re[q] if q >= 0 else -1 for q in u]
    for n in np.unique(B[near]):
        k = np.where(B == n)[0]; H = Z[k, 2].sum(); c = X[k[0], :2]; m = max(1, int(round(H / 13.))); h = H / m; prev = [-1] * 8
        for s in range(m):
            w = Z[k[min(len(k) - 1, int(s * len(k) / m))]]; zc = (s + .5) * h; new = []
            def put(p, q, a, t, on): x.append(p); z.append(q); b.append(n); u.append(on); ma.append(a); kd.append(t); return len(x) - 1
            for i in range(8): a = i // 4; g = (i // 2) % 2 * 2 - 1; e = (i % 2 - .5) / 2; L = w[1 - a] if a == 0 else w[0]; new.append(put([c[0] + (g * w[0] / 2 if a == 0 else e * L), c[1] + (e * L if a == 0 else g * w[1] / 2), zc], [.5, L / 2, h] if a == 0 else [L / 2, .5, h], 420., 1, prev[i]))
            for i in (-.5, .5): put([c[0] + i * w[0] / 2, c[1], (s + 1) * h - .4], [w[0] / 2 - .3, w[1] - .6, .7], 1300., 2, new[int(i > 0)])
            prev = new
        for _ in range(r.integers(1, 4)): q = r.uniform(3, 8, 3); put([c[0] + r.uniform(-.28, .28) * w[0], c[1] + r.uniform(-.28, .28) * w[1], H + q[2] / 2], [q[0], q[1], q[2]], 500., 3, prev[0])
    return np.array(x, 'f4'), np.array(z, 'f4'), np.array(b, 'i4'), np.array(u, 'i4'), np.array(ma, 'f4'), np.array(kd, 'i4')
@wp.func
def capped(new: wp.vec3, old: wp.vec3, most: wp.float32):      # a push can't make the edge of a piece move faster than whatever pushed it
    l = wp.length(new); return new * (wp.min(l, wp.max(most, wp.length(old))) / wp.max(l, 1.0e-6))
@wp.func
def quat(a: wp.vec3): l = wp.length(a); return wp.quat_from_axis_angle(a / wp.max(l, 1.0e-9), l)
@wp.func
def turned(a: wp.vec3, d: wp.vec3):      # turns must be chained, never added
    if wp.length(d) < 1.0e-9: return a
    q = wp.normalize(quat(d) * quat(a)); c = wp.vec3(q[0], q[1], q[2]); g = q[3]
    if g < 0.0: c = -c; g = -g
    l = wp.length(c); return c * (2.0 * wp.atan2(l, g) / wp.max(l, 1.0e-9))
@wp.func
def settle(w: wp.vec3, a: wp.vec3, s: wp.vec3, L: wp.float32, dt: wp.float32):      # on the ground: gravity tips a piece onto its widest side
    e = wp.vec3(0.0, 0.0, 1.0)
    if s[0] <= s[1] and s[0] <= s[2]: e = wp.vec3(1.0, 0.0, 0.0)
    elif s[1] <= s[2]: e = wp.vec3(0.0, 1.0, 0.0)
    n = wp.quat_rotate(quat(a), e); u = wp.vec3(0.0, 0.0, wp.sign(n[2] + 1.0e-6)); return (w + wp.cross(n, u) * (14.7 / L * dt)) * wp.exp(-2.5 * wp.sqrt(9.81 / L) * dt)
@wp.kernel
def lumps(x: V3, v: V3, w: V3, ang: V3, z: V3, up: I1, st: F1, off: F1, u: F3, vv: F3, ww: F3, lo: wp.vec3, h: wp.float32, g: wp.uint64, tx: V3, tv: V3, reach: wp.float32, dt: wp.float32, t: wp.float32, src: F1, ma: F1, heap: F1):
    i = wp.tid(); p = (x[i] - lo) / h; a = vel(u, vv, ww, p); s = z[i]; L = wp.max(s[0], wp.max(s[1], s[2])); src[i] = 0.0; a = a * wp.min(1.0, 400.0 / (wp.length(a) + 1.0)); q = .6 * wp.length_sq(a)
    hit = wp.int32(-1); best = reach; it = wp.hash_grid_query(g, x[i], reach); j = wp.int32(0)
    while wp.hash_grid_query_next(it, j):
        d = wp.length(tx[j] - x[i])
        if d < best: best = d; hit = j
    if off[i] < 0.0:
        k = up[i]; lost = False
        if k >= 0: lost = off[k] >= 0.0 and t - off[k] > .25
        if q > st[i] or lost or hit >= 0: off[i] = t; v[i] = a * .05; src[i] = wp.max(s[0], s[1]) * s[2] * ma[i] * .012      # 6 kg of fine dust per m3 of building
        else: return
    m = ma[i]; r = a - v[i]; f = .5 * 1.2 * 1.3 * wp.length(r) / m; v[i] = v[i] + r * (f * dt / (1.0 + f * dt)) - wp.vec3(0.0, 0.0, 9.81 * dt)
    if hit >= 0:      # pushed out of the way, not glued on: it takes over the speed into the surface and is only dragged a little along it
        e = v[i] - tv[hit]; nn = wp.normalize(x[i] - tx[hit]); c = wp.dot(e, nn); tn = e - nn * c; c1 = wp.max(c, .12 * (reach - best) / wp.max(dt, .004) * .2); l = wp.length(tn) + 1.0e-6; v[i] = tv[hit] + nn * c1 + tn * wp.max(0.0, 1.0 - .8 * (c1 - c + 9.81 * dt * .5) / l); w[i] = capped(w[i] + wp.cross(nn, tn) * (-.12 / wp.max(L, 1.5)), w[i], wp.length(e) / L)
    n = wp.vec3(-a[1], a[0], 0.0) * (.6 * 1.2 * wp.length(a) / m / wp.max(s[2], 8.0) * .6 * dt); w[i] = capped(w[i] + n, w[i], wp.length(r) / L); w[i] = w[i] / (1.0 + (.1 + .22 * L / m * wp.length(w[i])) * dt); y = x[i] + v[i] * dt; fl = heap[i]      # air brakes the tumbling of a flat piece
    if y[2] < fl: src[i] = src[i] + ma[i] * s[0] * s[2] * 2.0e-5 * wp.length(v[i]) * dt; y = wp.vec3(y[0], y[1], fl); v[i] = wp.vec3(v[i][0], v[i][1], 0.0) * wp.exp(-.8 * dt); w[i] = settle(w[i], ang[i], s, L, dt)
    ang[i] = turned(ang[i], w[i] * dt)
    x[i] = y
@wp.kernel
def scour(u: F3, vv: F3, den: F3, h: wp.float32, dt: wp.float32):      # wind over about 40 m/s lifts soil and rubble: flux grows with the square of the excess
    i, j = wp.tid(); a = wp.vec2(.5 * (u[i, j, 0] + u[i + 1, j, 0]), .5 * (vv[i, j, 0] + vv[i, j + 1, 0])); s = wp.max(0.0, wp.length(a) - 40.0); den[i, j, 0] = den[i, j, 0] + wp.min(2.0e-5 * s * s, 1.0) * dt / h
@wp.func
def cc(u: F3, v: F3, w: F3, i: wp.int32, j: wp.int32, k: wp.int32): return wp.vec3(.5 * (u[i, j, k] + u[i + 1, j, k]), .5 * (v[i, j, k] + v[i, j + 1, k]), .5 * (w[i, j, k] + w[i, j, k + 1]))
@wp.kernel
def curl(u: F3, v: F3, w: F3, o: wp.array3d(dtype=wp.vec3), n: wp.vec3i):
    i, j, k = wp.tid()
    if i == 0 or j == 0 or k == 0 or i == n[0] - 1 or j == n[1] - 1 or k == n[2] - 1: o[i, j, k] = wp.vec3(0.0); return
    X = cc(u, v, w, i + 1, j, k) - cc(u, v, w, i - 1, j, k); Y = cc(u, v, w, i, j + 1, k) - cc(u, v, w, i, j - 1, k); Z = cc(u, v, w, i, j, k + 1) - cc(u, v, w, i, j, k - 1); o[i, j, k] = wp.vec3(Y[2] - Z[1], Z[0] - X[2], X[1] - Y[0]) * .5
@wp.kernel
def swirl(o: wp.array3d(dtype=wp.vec3), den: F3, dt: wp.float32, h: wp.float32, eps: wp.float32, step: wp.int32, f: wp.array3d(dtype=wp.vec3), n: wp.vec3i):      # vorticity confinement (Fedkiw 2001): gives back the small eddies the grid smears out, plus gusts of 6 % of the local shear, so a perfectly smooth sheet can roll up
    i, j, k = wp.tid(); f[i, j, k] = wp.vec3(0.0)
    if i < 2 or j < 2 or k < 1 or i > n[0] - 3 or j > n[1] - 3 or k > n[2] - 3 or den[i, j, k] < 1.0e-6: return
    g = wp.vec3(wp.length(o[i + 1, j, k]) - wp.length(o[i - 1, j, k]), wp.length(o[i, j + 1, k]) - wp.length(o[i, j - 1, k]), wp.length(o[i, j, k + 1]) - wp.length(o[i, j, k - 1])); l = wp.length(g); s = wp.length(o[i, j, k])
    if l > 1.0e-6: f[i, j, k] = wp.cross(g / l, o[i, j, k]) * (eps * wp.min(1.0, dt * s / h))
    r = wp.rand_init(step / 6, (i / 2) * 700000 + (j / 2) * 800 + k / 2); f[i, j, k] = f[i, j, k] + wp.vec3(wp.randn(r), wp.randn(r), wp.randn(r)) * (.25 * wp.min(s, 60.0) * wp.min(1.0, dt * s / h))
@wp.kernel
def addf(f: wp.array3d(dtype=wp.vec3), ax: wp.int32, u: F3, n: wp.vec3i):
    i, j, k = wp.tid()
    if i >= n[0] or j >= n[1] or k >= n[2] or (ax == 0 and i == 0) or (ax == 1 and j == 0) or (ax == 2 and k == 0): return
    b = wp.vec3i(i, j, k); b[ax] = b[ax] - 1; u[i, j, k] = u[i, j, k] + .5 * (f[i, j, k][ax] + f[b[0], b[1], b[2]][ax])
if __name__ == '__main__':
    D, out, h = sys.argv[1], sys.argv[2], float(sys.argv[3]); R = float(sys.argv[4]) if len(sys.argv) > 4 else 5500.; os.makedirs(out, exist_ok=True); fr = sorted(f for f in os.listdir(D) if f[0] in '0123456789'); T = np.stack([np.load(f'{D}/{f}')['x'] for f in fr]); FT = float(os.environ.get('FT', .5)); ball = 'pose' in np.load(f'{D}/{fr[0]}').files; VY = float(os.environ.get('VY', 0)); PRE = 0 if ball else int(round(float(os.environ.get('PRET', 4)) / FT)); T = T.astype('f4') if ball else np.concatenate([[T[0] + np.array([0, -VY * FT * q, 243. * FT * q - 4.9 * (FT * q) ** 2]) for q in range(PRE, 0, -1)], T]).astype('f4'); T[..., 1] -= 0 if ball else T[PRE, :, 1].mean()
    town = os.environ.get('TOWN')
    if town: import towns; K_ = towns.TOWN[town](); X, Z, B, U, MA, KD, A0, ST = [K_[q] for q in ('X', 'Z', 'B', 'U', 'MA', 'KD', 'A0', 'ST')]
    else:
        X, Z, B, U = city(R); MA, KD = 200. * Z[:, :2].min(1), np.zeros(len(X), 'i4')
        if os.environ.get('FINE'): X, Z, B, U, MA, KD = pieces(X, Z, B, U)
        A0 = X * 0; ST = None
    rr_ = np.random.default_rng(9).random(len(X)); big = min(9., 6 * float(np.cbrt(np.median(Z.prod(1))))); HP = np.where(KD == 0, .22 * np.minimum(Z[:, 2], Z[:, 0]), .05 * big + big * rr_ ** 2)      # rubble lies in heaps, not in one flat layer
    W = R * 1.35; A = Air([-W, -W, 0], [W, W, float(os.environ.get('TOP', 5400))], h); d = A.d; f = lambda a, t=wp.float32: wp.array(a, dtype=t, device=d); n = len(X); r = np.random.default_rng(1); st = ST if ST is not None else (5e3 * np.exp(r.uniform(0, 1.6, B.max() + 1)))[B]; X = X.astype('f4'); x, v, w, ang, z, up, s, off, src = f(X, wp.vec3), f(X * 0, wp.vec3), f(X * 0, wp.vec3), f(A0.astype('f4'), wp.vec3), f(Z.astype('f4'), wp.vec3), f(U, wp.int32), f(st), f(np.full(n, -1., 'f4')), f(np.zeros(n, 'f4')); G = wp.HashGrid(128, 128, 32, device=d); K = T.shape[1]; vol = f(np.full(K, float(np.load(f'{D}/{fr[0]}')['vol']) if ball else 1.2 * 123. ** 3, 'f4')); lump = f(np.zeros(n, 'f4')); ma_, hp_ = f(MA.astype('f4')), f(HP.astype('f4')); om_, fo = wp.zeros(A.n, dtype=wp.vec3, device=d), wp.zeros(A.n, dtype=wp.vec3, device=d); none = f(np.zeros(K, 'f4')); np.savez(out + '/city.npz', X=X, Z=Z, B=B, U=U, KD=KD, A0=A0, meta=np.array([FT, PRE, W, h])); SV = np.load(f'{D}/{fr[0]}')['sv'] if 'sv' in np.load(f'{D}/{fr[0]}').files else None; reach = float(os.environ.get('REACH', 100)); sub = int(os.environ.get('SUB', 0)) or max(1, int(math.ceil(FT / .125 * 60. / h))); t = 0.; t0 = time.time(); print('buildings', B.max() + 1, 'lumps', n, 'air cells', np.prod(A.n), 'substeps', sub, flush=True)
    for q in range(len(T) - 1):
        for k in range(sub):
            a = (k + .5) / sub; tx, tv = f(T[q] * (1 - a) + T[q + 1] * a, wp.vec3), f((T[q + 1] - T[q]) / FT, wp.vec3); G.build(tx, reach); dt = FT / sub; ts = f(SV, wp.vec3) if SV is not None else tv
            wp.launch(lumps, n, [x, v, w, ang, z, up, s, off, *A.u, wp.vec3(*A.lo), h, G.id, tx, ts, reach, dt, t, src, ma_, hp_], device=d); A.step(dt, x, v, lump, src); [wp.launch(curl, A.n, [*A.u, om_, wp.vec3i(*A.n)], device=d), wp.launch(swirl, A.n, [om_, A.den, dt, h, float(os.environ.get('EPS', .35)), int(t / dt + .5), fo, wp.vec3i(*A.n)], device=d)]; [wp.launch(addf, A.u[a_].shape, [fo, a_, A.u[a_], wp.vec3i(*A.n)], device=d) for a_ in range(3)]; wp.launch(scour, A.n[:2], [A.u[0], A.u[1], A.den, h, dt], device=d); A.step(1e-4, tx, tv, vol, none); t += dt
        o = off.numpy(); u = np.hypot(*[(c[1:] + c[:-1]) / 2 if i == 0 else (c[:, 1:] + c[:, :-1]) / 2 for i, c in enumerate((A.u[0].numpy()[:, :, 0], A.u[1].numpy()[:, :, 0]))]); np.savez_compressed(f'{out}/{q:04d}.npz', x=x.numpy(), ang=ang.numpy(), off=o, den=A.den.numpy().astype('f2')); rr = np.hypot(X[:, 0], X[:, 1])
        if q % max(1, len(T) // 12) == 0 or q == len(T) - 2: print(f't {t:5.1f} s truck bottom {T[q + 1, :, 2].min():5.0f} top {T[q + 1, :, 2].max():5.0f}  ground wind {u.max():4.0f} m/s  down {(o >= 0).mean():.2f}, out to {np.percentile(rr[o >= 0], 95) if (o >= 0).any() else 0:.0f} m  dust {A.mass() / 1e9:.1f} Mt  {time.time() - t0:.0f}s', flush=True)
