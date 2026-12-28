# Short #197: the train, the track and the loop, all of parts that bend and break.   python coaster_sim.py KMH OUT SECONDS SLOW [x0]      SLOW = times slower than life; one file per film frame
# The train is held on the rails by its wheels (springs across the track, free along it); a wheel lets go when its force passes the strength of the wheel assembly. The rails feel the same force back.
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]
import numpy as np, warp as wp, build as B
Z0, PITCH, R0, R1, HL, SH = 2.6, 2.0, 20., 8., 30., 4.4; SHOP = [0]      # height of the flat track, length of a piece, loop radii (bottom, top), loop height, sideways shift through the loop
def shop(on=1): global Z0, SH; SHOP[0] = on; Z0, SH = (1.05, 0.) if on else (2.6, 4.4)      # the end of the ride: a flat track straight at the gift shop
def path():      # centre line of the track: flat, once round the loop, flat; returns points, tangents, normals (towards the riders' heads)
    n = 4000; s = np.linspace(0, 1, n + 1); th = np.pi * s; r = R0 + (R1 - R0) * np.sin(th / 2) ** 2; ds = np.pi / n; x = np.r_[0, np.cumsum((np.cos(th) * r)[:-1] * ds)]; z = np.r_[0, np.cumsum((np.sin(th) * r)[:-1] * ds)]; k = HL / z[-1]; x, z = x * k, z * k      # half a teardrop
    X = np.r_[x, 2 * x[-1] - x[::-1][1:]]; Z = np.r_[z, z[::-1][1:]]; u = np.linspace(0, 1, len(X)); Y = -SH / 2 + SH * u * u * (3 - 2 * u); L = np.stack([X, Y, Z + Z0], 1)
    a = np.stack([np.arange(-70, 0, .1), np.full(700, -SH / 2), np.full(700, Z0)], 1); e = X[-1]; b = np.stack([e + np.arange(.1, 70, .1), np.full(699, SH / 2), np.full(699, Z0)], 1); L = np.concatenate([a, L, b]) if not SHOP[0] else np.stack([np.arange(-76, -5.9, .1), np.zeros(701), np.full(701, Z0)], 1); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; m = int(d[-1] / PITCH); q = np.linspace(0, d[-1], m * 10 + 1); P = np.stack([np.interp(q, d, L[:, i]) for i in range(3)], 1)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.cross(T, (0, 1., 0)) * -1; N = np.where((np.abs(N).sum(1) < 1e-6)[:, None], (0, 0, 1.), N); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(N[0, 2]); return P, T, N
def clear(K, tr):      # does any column stand in the way of the train (1.5 m wide each side of the middle is too close)?
    own = {t[0] for t in tr}; bad = 0
    for i in range(tr[-1][0] + 4, len(K.X)):
        q = np.asarray(K.X[i]) + np.asarray(K.Q[i])[:, 0] * np.linspace(-.5, .5, 9)[:, None] * np.ptp(K.poly[i][:, 0])
        for sp, o, t, n, ln in tr: d = q - o; b = np.cross(n, t); bad += int(((np.abs(d @ t) < ln / 2) & (np.abs(d @ b) < 1.0) & (d @ n > .1) & (d @ n < 1.9)).any())
    print('columns in the way of the train:', bad, flush=True)
def scene(x0=-42., cars=5):
    K = B.Kit(3); P, T, N = path(); m = (len(P) - 1) // 10; tr = []; J = K.J; rect = lambda a, b: [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)]
    def steel(o, ex, ey, a, b, t, mat='steel', mem=None): return K.part(rect(a, b), t, np.asarray(o, float), np.asarray(ex, float), np.asarray(ey, float), mat, mem)
    prev = None
    for i in range(m):
        o, t, n = P[i * 10 + 5], P[i * 10 + 10] - P[i * 10], N[i * 10 + 5]; ln = np.linalg.norm(t); t = t / ln; n = n - t * (n @ t); n /= np.linalg.norm(n); b = np.cross(n, t); e = P[i * 10]
        sp = steel(o - n * .55, t, b, ln, .42, .10); rl = [steel(o + b * s * .55, t, b, ln, .11, .10) for s in (-1, 1)]; ti = steel(o - n * .28, b, n, 1.15, .50, .035)      # spine (weight of the real tube), two rails, a tie
        J += [(sp, ti, o - n * .5, 1.2e6, 2.0e5, .25)] + [(ti, q, o + b * s * .55, 6e5, 6e4, .3) for q, s in zip(rl, (-1, 1))]
        if prev: J += [(prev[0], sp, e - n * .55, 4.6e6, 7.5e5, .35)] + [(p, q, e + b * s * .55, 9e5, 5e4, .45) for p, q, s in zip(prev[1], rl, (-1, 1))]
        prev = (sp, rl); tr.append((sp, o, t, n, ln))
    fixed = set(); feet = []
    def leg(top, foot, piece, w=.38):      # a column in lengths of about 4 m
        d = top - foot; L = np.linalg.norm(d); d = d / L; k = max(1, int(round(L / 4.))); y = np.cross(d, (0, 1., 0)); y = y / np.linalg.norm(y); I = [steel(foot + d * L * (j + .5) / k, d, y, L / k, w, .07) for j in range(k)]; fixed.add(I[0]); feet.append(foot)
        for j in range(k - 1): J.append((I[j], I[j + 1], foot + d * L * (j + 1) / k, 3.2e6, 4.0e5, .3))
        J.append((I[-1], piece, top, 1.6e6, 2.2e5, .25)); return I
    cx = 0 if SHOP[0] else P[:, 0][(P[:, 2] > Z0 + HL - .05)].mean()
    for i in range(3, m - 2):
        sp, o, t, n, ln = tr[i]; base = o - n * .75
        if o[2] < Z0 + .1 and i % 5 == 0: [leg(base, np.array([base[0], base[1] + s * .8, 0.]), sp, .30) for s in (-1, 1)]
    up = [i for i in range(m) if tr[i][1][2] > Z0 + 5]
    for h in (13., 20., 27.) if not SHOP[0] else ():      # both sides of the loop: slanting columns on the outside
        for side in (-1, 1):
            c = [i for i in up if (tr[i][1][0] - cx) * side > 0]; i = min(c, key=lambda i: abs(tr[i][1][2] - h)); sp, o, t, n, ln = tr[i]; top = o - n * .78
            f = 5.6 / top[2]
            for s in (-1, 1): leg(top, np.array([cx + side * (12. + h * .42), s * max(4.0 + h * .1, (4.0 - s * top[1] * f) / (1 - f)), 0.]), sp)      # wide enough for the trains to pass between
    clear(K, tr); ntrack = len(K.X); wheels = []; prev = None
    for c in range(cars):      # the train: a steel frame, shaped fibreglass sides in ragged pieces, four seats
        x = x0 - c * 3.0; y = -SH / 2; z = Z0 + .42; f0 = [steel((x + dx, y, z), (1, 0, 0), (0, 1, 0), .84, 1.25, .062) for dx in (-.85, 0, .85)]; J += [(f0[a], f0[a + 1], np.array([x - .425 + .85 * a, y, z]), 2.4e6, 2.2e5, .5) for a in (0, 1)]; g = []; pr = np.array([x, y, z])
        def shell(P, o, ex, ey, hold, F=4.5e5, Tq=2.8e4, be=1.1): q = K.part(P, .032, np.asarray(o, float), np.asarray(ex, float), np.asarray(ey, float), 'body'); [J.append((h, q, np.array(pt, float), f * F, f * Tq, be)) for h, pt, f in hold]; return q
        for s in (-1, 1):      # outline seen from the side: low in front of each seat, high behind it
            T = [(-1.30, .60), (-1.18, .88), (-.98, .90), (-.80, .62), (-.52, .50), (-.22, .56), (-.05, .84), (.14, .85), (.32, .58), (.62, .46), (.95, .44), (1.22, .50), (1.31, .40)]; T = np.array(T); cut = [-1.31, -.62, .02, .66, 1.32]; rag = [K.r.uniform(-.11, .11, 5) for _ in cut]; rag[0] = rag[-1] = np.zeros(5); top = lambda u: np.interp(u, T[:, 0], T[:, 1]); q = []; ed = lambda k: np.c_[np.clip(cut[k] + rag[k], -1.31, 1.32), np.linspace(-.04, top(cut[k] + rag[k][-1]), 5)]
            for k in range(4): a, b = ed(k), ed(k + 1); m = T[(T[:, 0] > a[-1, 0] + .02) & (T[:, 0] < b[-1, 0] - .02)]; mx = (cut[k] + cut[k + 1]) / 2; q.append(shell(np.concatenate([b, m[::-1], a[::-1]]), (x, y + s * .645, z), (1, 0, 0), (0, 0, 1), [(f0[[0, 0, 2, 2][k] if k in (0, 3) else 1], (x + mx, y + s * .63, z), 1.)]))
            J += [(q[k], q[k + 1], np.array([x + cut[k + 1], y + s * .645, z + .3]), 2.6e5, 1.6e4, .9) for k in range(3)]; g.append(q)
        e = [shell([(-.62, 0), (.62, 0), (.60, hh * .8), (.42, hh), (-.42, hh), (-.60, hh * .8)], (x + dx, y, z - .02), (0, 1, 0), (0, 0, 1), [(f0[2 if dx > 0 else 0], (x + dx, y, z), .9), (g[0][3 if dx > 0 else 0], (x + dx, y - .62, z + .28), .5), (g[1][3 if dx > 0 else 0], (x + dx, y + .62, z + .28), .5)]) for dx, hh in ((1.31, .42), (-1.30, .74))]
        for dx in (-.45, .55): b = K.part([(-.5, -.42), (.5, -.42), (.5, .25), (.3, .42), (-.3, .42), (-.5, .25)], .10, np.array([x + dx - .28, y, z + .55]), np.array([0, 1., 0]), np.array([-.17, 0, .985]) / np.linalg.norm([-.17, 0, .985]), 'soft'); a = K.part(rect(.45, 1.05), .12, np.array([x + dx, y, z + .22]), np.array([1., 0, 0]), np.array([0, 1., 0]), 'soft'); J += [(f0[1 if dx > 0 else 0], a, np.array([x + dx, y, z + .1]), 2e5, 2.6e4, .8), (a, b, np.array([x + dx - .25, y, z + .25]), 1.8e5, 2.4e4, .8)]
        if c == 0:      # rounded nose in three strips
            Q = [(1.32, -.02, .62), (1.66, .06, .56), (1.84, .26, .47), (1.70, .46, .40), (1.32, .60, .46)]; prv = None
            for (a0, h0, w0), (a1, h1, w1) in zip(Q, Q[1:]): u = np.array([a1 - a0, 0, h1 - h0]); L = np.linalg.norm(u); n = K.part([(-w0, 0), (w0, 0), (w1, L), (-w1, L)], .034, pr + [a0, 0, h0], np.array([0, 1., 0]), u / L, 'body'); J.append((f0[2] if prv is None else prv, n, pr + [a0, 0, h0], 3.5e5, 2.4e4, .9)); prv = n
            J.append((e[0], prv, pr + [1.32, 0, .5], 3e5, 2e4, .9)); J.append((g[0][3], prv, pr + [1.3, -.5, .5], 2e5, 1e4, .9)); J.append((g[1][3], prv, pr + [1.3, .5, .5], 2e5, 1e4, .9))
        if prev is not None: J.append((prev, f0[2], np.array([x + 1.5, y, z]), 6e5, 3.5e4, 1.2))
        prev = f0[0]; wheels += [(f0[2 if dx > 0 else 0], (x + dx, y + s * .55, z - .30)) for dx in (-.95, .95) for s in (-1, 1)]
    return K, tr, wheels, fixed, ntrack, x0, feet
def giftshop():      # timber shop full of shelves of toys, door towards the track (-x)
    K = B.Kit(5); B.house(K, chimney=False, inside=False); r = K.r; up = (0, 0, 1.)
    for y in (-1.9, -.2, 1.5):
        for s in (-1, 1):
            for zz in (.55, 1.05, 1.55, 2.05):
                K.plank((s * 1.05, y, zz), (s * 3.7, y, zz), .34, .03, up, 'floor', 1.3); u = 1.2
                while u < 3.55: w = r.uniform(.16, .30); h = r.uniform(.14, .32); K.box((s * (u + w / 2), y + r.uniform(-.04, .04), zz + .018 + h / 2), (w * .92, r.uniform(.16, .28), h), 'light', r.uniform(-9, 9)); u += w
            for xx in (1.08, 2.4, 3.68): K.plank((s * xx, y + .19, .29), (s * xx, y + .19, 2.3), .05, .05, (0, 1, 0), 'floor', 1.)
    K.sign = K.part([(-1.75, -.36), (1.75, -.36), (1.75, .36), (-1.75, .36)], .05, (0, -4.02, 3.42), (1, 0, 0), (0, 0, 1), 'white'); [K.plank((q, -4.02, 2.98), (q, -4.02, 3.7), .06, .04, (0, 1, 0), 'stud', 1.) for q in (-1.2, 1.2)]; A = K.arrays(r=.075, reach=.045, fix=lambda X: X[:, 2] < .2); Q = np.array([[0, 1., 0], [-1., 0, 0], [0, 0, 1.]]); A['X'] = A['X'] @ Q.T; A['jp'] = A['jp'] @ Q.T; A['w'] = A['w'] @ Q.T; A['R'] = Q @ A['R']; A['sign'] = K.sign; n = np.array(B.NAMES)[A['mat']]; k = np.isin(n[A['ja']], ('glass', 'roof')) | np.isin(n[A['jb']], ('glass', 'roof')); A['js'][k, :2] *= 4; return A      # so that window panes and shingles stay put while the shop settles
def join(a, b):      # two sets of parts in one world
    n, o = len(a['X']), {}; m = a['mem'].max() + 1; b = dict(b); b['so'] = b['so'] + n; b['ja'] = b['ja'] + n; b['jb'] = b['jb'] + n; b['mem'] = b['mem'] + m; po = np.r_[a['po'], a['po'][-1] + b['po'][1:]]
    for k in a: o[k] = po if k == 'po' else a[k] if np.ndim(a[k]) == 0 else np.concatenate([a[k], b[k]])
    o['sign'] = b['sign'] + n; return o
@wp.kernel
def roll(wb: wp.array(dtype=wp.int32), wl: B.V3, side: B.F1, ok: B.I1, tp: B.I1, tl: B.F1, x: B.V3, q: B.Q4, v: B.V3, w: B.V3, m: B.F1, dt: wp.float32, fin: wp.float32, fout: wp.float32, cu: B.V3, ext: B.V3, etq: B.V3, load: B.F1):
    i = wp.tid(); a = wb[i]; r = wp.quat_rotate(q[a], wl[i]); p = x[a] + r
    if ok[i] != 1: return
    load[i] = 0.0
    best = wp.float32(1.0e9); bj = wp.int32(-1); bu = wp.float32(0.0)
    for j in range(tp.shape[0]):
        k = tp[j]; d = p - x[k]; ax = wp.quat_rotate(q[k], wp.vec3(1.0, 0.0, 0.0)); u = wp.dot(d, ax); h = .5 * tl[j]; c = wp.length(d - ax * wp.clamp(u, -h, h))
        if c < best: best = c; bj = j; bu = u
    k = tp[bj]; h = .5 * tl[bj]
    if wp.abs(bu) > h + .35 or best > 1.3: ok[i] = -2; load[i] = best; return      # the end of a broken track
    ax = wp.quat_rotate(q[k], wp.vec3(1.0, 0.0, 0.0)); by = wp.quat_rotate(q[k], wp.vec3(0.0, 1.0, 0.0)); nz = wp.quat_rotate(q[k], wp.vec3(0.0, 0.0, 1.0)); arc = .5 * (bu * bu - h * h); goal = x[k] + (by * cu[bj][1] + nz * cu[bj][2]) * arc + ax * bu + by * (side[i] * .55) + nz * .67; ax = wp.normalize(ax + (by * cu[bj][1] + nz * cu[bj][2]) * bu); e = p - goal; e = e - ax * wp.dot(e, ax); rk = p - x[k]; sl = v[a] + wp.cross(w[a], r) - v[k] - wp.cross(w[k], rk); vt = wp.dot(sl, ax); sl = sl - ax * vt
    F = e * -1.0e7 - sl * 2.5e4; up = wp.dot(F, nz); L = wp.length(F); load[i] = L
    if up < -fout or L > fin or wp.length(e) > .30: ok[i] = wp.where(wp.length(e) > .3, -3, wp.where(L > fin, -4, -5)); return
    F = F - ax * (wp.sign(vt) * wp.min(.012 * L, wp.abs(vt) * 2.5e4)); wp.atomic_add(ext, a, F); wp.atomic_add(etq, a, wp.cross(r, F)); wp.atomic_sub(ext, k, F); wp.atomic_sub(etq, k, wp.cross(rk, F))
def main(kmh, out, secs, slow, x0=-42., dt=None):
    os.makedirs(out, exist_ok=True); K, tr, wheels, fixed, nt, x0, feet = scene(x0); A = K.arrays(r=.075, reach=-9., fix=lambda X: np.isin(np.arange(len(X)), list(fixed)), jf=lambda a, b: (1e5, 1e4, .1)); A = join(A, giftshop()) if SHOP[0] else A; U = kmh / 3.6; dt = dt or min(1e-4, 2.4e-2 / max(U, 1)); nT = len(K.X); P = B.World(A, dt=dt, mu=.35); n = P.n; v = np.zeros((n, 3), 'f4'); v[nt:nT, 0] = U
    np.savez(out + '/geo.npz', nt=nt, nT=nT, x0=x0, U=U, slow=slow, sign=A.get('sign', -1), shop=SHOP[0], **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')}); I = lambda a: wp.array(np.asarray(a, 'i4'), dtype=wp.int32, device=P.d); F = lambda a: wp.array(np.asarray(a, 'f4'), dtype=wp.float32, device=P.d); wb = np.array([w[0] for w in wheels]); wp_ = np.array([w[1] for w in wheels]); wl = np.einsum('nji,nj->ni', A['R'][wb], wp_ - A['X'][wb])
    side = np.array([1. if (wp_[i, 1] + SH / 2) > 0 else -1. for i in range(len(wb))]); s0 = np.sign(np.einsum('ni,ni->n', A['R'][[tr[0][0]] * len(wb), :, 1], np.tile([0, 1., 0], (len(wb), 1)))); arg = [I(wb), wp.array(wl.astype('f4'), dtype=wp.vec3, device=P.d), F(side * s0), I(np.ones(len(wb))), I([t[0] for t in tr]), F([t[4] for t in tr])]; ld = F(np.zeros(len(wb)))
    Tn = np.array([t[2] for t in tr]); ln = np.array([t[4] for t in tr]); dT = np.zeros_like(Tn); dT[1:-1] = (Tn[2:] - Tn[:-2]) / (ln[1:-1] + .5 * ln[2:] + .5 * ln[:-2])[:, None]; cu = np.einsum('nji,nj->ni', A['R'][[t[0] for t in tr]], dT); cu = wp.array(cu.astype('f4'), dtype=wp.vec3, device=P.d)      # the rails are smooth curves between the ends of the pieces
    P.own = 1.; P.every = 1; P.v.assign(v); nf = int(secs * slow * 30); t0 = time.time(); peak = 0; k = max(1, int(round(1 / 30 / slow / dt / 5))); e0 = P.energy(); print(kmh, 'km/h  parts', n, 'track', nt, 'joints', len(A['ja']), 'mass of the train', round(A['M'][nt:nT].sum()), 'kg  dt', dt, 'frames', nf, flush=True)
    def act(S, t): S.ext.zero_(); S.etq.zero_(); wp.launch(roll, len(wb), [*arg, S.x, S.q, S.v, S.w, S.m, dt, 2.2e6, 5e5, cu, S.ext, S.etq, ld], device=S.d)
    if SHOP[0]: P.v.zero_(); P.run(.3, soft=1e6, calm=.998, act=act); P.w.zero_(); P.v.assign(v); print('settled', f'{time.time() - t0:.0f} s', flush=True)
    for f in range(nf):
        x, q, on = P.state(); vv = P.v.numpy(); okw = arg[3].numpy(); np.savez(f'{out}/{f:04d}.npz', x=x.astype('f4'), q=q.astype('f4'), on=np.packbits(on.astype(bool)), v=vv.astype('f4'), ok=okw == 1, why=okw, load=ld.numpy()); peak = max(peak, ld.numpy().max())
        if f % max(1, nf // 14) == 0: c = x[nt:nT].mean(0); print(f'{f:4d} {f / 30 / slow:6.3f} s  train at {c.round(1)} {np.linalg.norm(vv[nt:nT].mean(0)) * 3.6:6.0f} km/h  wheels on {(okw == 1).sum()}/{len(wb)}  joints broken {(on == 0).mean():.3f}  wheel load {peak / 1e3:.0f} kN  energy {P.energy() / e0:.3f}  {time.time() - t0:.0f} s', flush=True)
        P.run(k * 5 * dt, act=act)
if __name__ == '__main__':
    a = sys.argv
    if len(a) > 6 and a[6] == 'shop': shop()
    main(float(a[1]), a[2], float(a[3]), float(a[4]), *map(float, a[5:6]))
