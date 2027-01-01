"""A real town round a hammer that weighs 1.57e16 kg (long-form #19): everything falls towards it.   python3 gpu/thcity.py star|throw|iowa FRAMES [CELL]   -> out/th/c_RUN/city.npz + NNNN.npz   30 pictures a second, real time
star: hangs 150 m over Bryant Park, New York, and gets heavier for five seconds | throw: flies up the avenues 60 m above the street at 150 m/s | iowa: comes up out of the ground after falling through the Earth twice, tops out 75 m up, falls back
Pull = G m / r2 towards the hammer, its own free path, pieces let go when the pull is more than their joints or walls stand (sideways .12 to .5 g, as in earthquake codes) or when what carries them is gone. Ground is lifted out in lumps
where the pull upward beats gravity. Crossing streams of rubble hit each other (mean free path from how full the air is). What reaches the hammer is pressed into a ball round it that grows by its volume."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, nbcity as NC, nbmap as NM, landing as L; from dust import Air, splat
V3, F1, I1, F3 = L.V3, L.F1, L.I1, NC.F3; GM = 6.674e-11 * 1.568e16; g = 9.81; NM.P['ia'] = (40.7570, -93.3188); AV = (math.sin(math.radians(29)), math.cos(math.radians(29))); BP = (573., 2068.)
RUN = dict(star=dict(map='nyc', c=BP, R0=430., R1=2300., pit=(300., 130.), box=760., top=560.), drop=dict(map='nyc', c=BP, R0=430., R1=2300., pit=(300., 130.), box=700., top=560.), throw=dict(map='nyc', c=(BP[0] + 117, BP[1] - 158), R0=560., R1=2600., pit=(0, 0), box=1150., top=420.), iowa=dict(map='ia', c=(0., 0.), R0=420., R1=2000., pit=(300., 90.), box=640., top=420.))
def path(run, t):      # where the hammer is, and how much of its weight it has
    c = RUN[run]['c']
    if run == 'star': return (*c, 150.), min(1., max(0., t) / 5.) ** 2
    if run == 'drop': u = max(0., t - .5) + 4.9; return (*c, 397. - g / 2 * u * u), min(1., max(0., t) / .8) ** 2      # let go at 397 m; the shot starts 4.4 s into the fall
    if run == 'throw': s = -1250. + 150. * t; return (c[0] + AV[0] * s, c[1] + AV[1] * s, 60.), 1.
    u = t - 6.; return (*c, 38.4 * u - g / 2 * u * u), 1.
@wp.func
def pull(p: wp.vec3, c: wp.vec3, gm: wp.float32): d = c - p; return d * (gm / wp.pow(wp.dot(d, d) + 144.0, 1.5))
@wp.kernel
def fld(u: F3, ax: wp.int32, lo: wp.vec3, h: wp.float32, c: wp.vec3, gm: wp.float32, Rb: wp.float32, t: wp.float32):      # the air falls in as well, held back by what is already there; gusts
    i, j, k = wp.tid(); o = wp.vec3(.5); o[ax] = 0.0; p = lo + (wp.vec3(float(i), float(j), float(k)) + o) * h; d = c - p; r = wp.max(wp.length(d), 1.0); e = wp.min(70.0, .30 * wp.sqrt(2.0 * gm / r)) * wp.clamp((r - Rb) / 40.0, 0.0, 1.0); st = wp.rand_init(3); q = wp.vec3(p[0], p[1], p[2] - 7.0 * t) / 42.0; n = wp.vec3(wp.noise(st, q), wp.noise(st, q + wp.vec3(31.0, 0.0, 7.0)), wp.noise(st, q + wp.vec3(0.0, 71.0, 3.0))) + .5 * wp.vec3(wp.noise(st, q * 2.3), wp.noise(st, q * 2.3 + wp.vec3(31.0, 0.0, 7.0)), wp.noise(st, q * 2.3 + wp.vec3(0.0, 71.0, 3.0))); u[i, j, k] = (d / r * e + n * (2.0 + .7 * e))[ax]
    if ax == 2 and k == 0: u[i, j, k] = 0.0
@wp.kernel
def sections(x: V3, v: V3, a_: V3, w: V3, x0: V3, L: F1, lim: F1, up: I1, off: F1, brk: F1, c: wp.vec3, gm: wp.float32, dt: wp.float32, t: wp.float32):      # five storeys or so, or a whole house: tears off in one piece and flies like that until the pull on its near side is too different from that on its far side
    i = wp.tid()
    if brk[i] >= 0.0: return
    a = pull(x[i], c, gm); d = wp.length(c - x[i]); tide = 2.0 * gm * L[i] / (d * d * d + 1000.0); rn = wp.randf(wp.rand_init(21, i))
    if off[i] < 0.0:
        k = up[i]; lost = False
        if k >= 0: lost = off[k] >= 0.0 and t - off[k] > .15 + .5 * rn
        f = wp.sqrt(a[0] * a[0] + a[1] * a[1]) + wp.max(0.0, a[2] - 4.0) + .3 * wp.max(0.0, -a[2])
        if f < lim[i] and not lost: return
        off[i] = t; h = wp.normalize(wp.vec3(a[0], a[1], .01)); w[i] = wp.cross(wp.vec3(0.0, 0.0, 1.0), h) * (.10 + .35 * rn) * wp.min(1.0, 25.0 / L[i] + .3) + wp.vec3(wp.randf(wp.rand_init(22, i)) - .5, wp.randf(wp.rand_init(23, i)) - .5, wp.randf(wp.rand_init(24, i)) - .5) * .35      # it tips over towards the hammer
    v[i] = (v[i] + (a - wp.vec3(0.0, 0.0, 9.81)) * dt) / (1.0 + .0006 * wp.length(v[i]) * dt); x[i] = x[i] + v[i] * dt; a_[i] = L_turn(a_[i], w[i] * dt)
    if tide > 11.0 * (.5 + 1.3 * rn) or (x[i][2] < .30 * L[i] and v[i][2] < -4.0 and x0[i][2] > .6 * L[i]): brk[i] = t
@wp.func
def L_turn(a: wp.vec3, d: wp.vec3): return L.turned(a, d)
@wp.kernel
def fall(cl: I1, cx: V3, cv: V3, ca: V3, cw: V3, cx0: V3, cof: F1, cbr: F1, X0: V3, A00: V3, x: V3, v: V3, w: V3, ang: V3, zz: V3, up: I1, lim: F1, off: F1, ma: F1, kd: I1, vol: F1, rel: V3, stuck: I1, src: F1, pit: wp.array2d(dtype=wp.float32), plo: wp.vec2, ph: wp.float32, occ: F3, mom: wp.array3d(dtype=wp.vec3), lo: wp.vec3, h: wp.float32, c: wp.vec3, vc: wp.vec3, gm: wp.float32, Rb: wp.float32, V: F1, dt: wp.float32, t: wp.float32):
    i = wp.tid(); src[i] = 0.0; s = zz[i]
    if stuck[i] == 1: x[i] = c + rel[i]; v[i] = vc; return
    k0 = cl[i]
    if k0 >= 0:      # part of a section
        if cof[k0] < 0.0: return
        q0 = L.quat(ca[k0]); d0 = wp.quat_rotate(q0, X0[i] - cx0[k0]); x[i] = cx[k0] + d0; v[i] = cv[k0] + wp.cross(cw[k0], d0); ang[i] = L.turned(A00[i], ca[k0]); w[i] = cw[k0]
        if t - cof[k0] < .3: src[i] = vol[i] * .6
        if cbr[k0] < 0.0 or t - cbr[k0] < .5 * wp.randf(wp.rand_init(12, i)): return
        cl[i] = -1; off[i] = t; src[i] = vol[i] * 6.0; w[i] = w[i] + wp.vec3(wp.randf(wp.rand_init(8, i)) - .5, wp.randf(wp.rand_init(9, i)) - .5, wp.randf(wp.rand_init(10, i)) - .5) * 1.5
    a = pull(x[i], c, gm); L_ = wp.max(s[0], wp.max(s[1], s[2])); rn = wp.randf(wp.rand_init(7, i)); pi_ = int((x[i][0] - plo[0]) / ph); pj = int((x[i][1] - plo[1]) / ph); inp = pi_ >= 0 and pj >= 0 and pi_ < pit.shape[0] and pj < pit.shape[1]
    if off[i] < 0.0:
        k = up[i]
        if kd[i] == 9:      # ground: the lump above it must be gone, and the pull must beat gravity
            if a[2] < 10.8 * (1.0 + .5 * rn): return
            if k >= 0:
                if off[k] < 0.0 or t - off[k] < .05 + .12 * rn: return
            off[i] = t; src[i] = vol[i] * 9.0
            if inp: wp.atomic_min(pit, pi_, pj, x[i][2] - .5 * s[2])
        else:
            lost = False
            if k >= 0:
                if cl[k] >= 0: lost = cof[cl[k]] >= 0.0 and t - cof[cl[k]] > .08 + .5 * rn
                else: lost = off[k] >= 0.0 and t - off[k] > .08 + .3 * rn
            f = wp.sqrt(a[0] * a[0] + a[1] * a[1]) + wp.max(0.0, a[2] - 4.0) + .3 * wp.max(0.0, -a[2])
            if f < lim[i] and not lost: return
            off[i] = t; src[i] = wp.max(s[0], wp.max(s[1], s[2])) * 9.0 * wp.min(ma[i], 1500.0) * .008
        w[i] = wp.vec3(wp.randf(wp.rand_init(8, i)) - .5, wp.randf(wp.rand_init(9, i)) - .5, wp.randf(wp.rand_init(10, i)) - .5) * wp.min(2.0, 16.0 / L_)
    v[i] = v[i] + (a - wp.vec3(0.0, 0.0, 9.81)) * dt; q = (x[i] - lo) / h; I = int(q[0]); J = int(q[1]); K = int(q[2])
    if I >= 0 and J >= 0 and K >= 0 and I < occ.shape[0] and J < occ.shape[1] and K < occ.shape[2]:      # streams that cross hit each other
        o = occ[I, J, K]
        if o > 1.0e-5: e = mom[I, J, K] / o - v[i]; b = wp.length(e) * 1.5 * wp.min(o, .5) / wp.min(L_, 12.0) * dt; v[i] = v[i] + e * (b / (1.0 + b)); src[i] = src[i] + .004 * vol[i] * wp.length(e) * b
    f2 = .8 * wp.length(v[i]) / wp.max(ma[i], 60.0); v[i] = v[i] / (1.0 + f2 * dt); y = x[i] + v[i] * dt; d = y - c; r = wp.length(d); rb = Rb + .25 * wp.min(L_, 16.0)
    if r < rb or wp.dot(d, x[i] - c) < 0.0 and wp.length(wp.cross(d, wp.normalize(v[i] - vc))) < Rb: n = wp.where(wp.dot(d, x[i] - c) < 0.0, wp.normalize(x[i] - c), d / wp.max(r, .1)); stuck[i] = 1; rel[i] = n * rb; wp.atomic_add(V, 0, vol[i]); x[i] = c + rel[i]; src[i] = src[i] + vol[i] * .5; return
    fl = .5 * wp.min(s[0], wp.min(s[1], s[2]))
    if inp: fl = fl + pit[pi_, pj]
    if y[2] < fl and x[i][2] >= fl - 3.0: src[i] = src[i] + 2.0e-3 * vol[i] * wp.abs(v[i][2]); y = wp.vec3(y[0], y[1], fl); v[i] = wp.vec3(v[i][0], v[i][1], 0.0) * wp.exp(-1.6 * dt); w[i] = L.settle(w[i], ang[i], s, L_, dt)
    ang[i] = L.turned(ang[i], w[i] * dt); x[i] = y
if __name__ == '__main__':
    run, N = sys.argv[1], int(sys.argv[2]); R = RUN[run]; h = float(sys.argv[3]) if len(sys.argv) > 3 else 12.; out = 'out/th/c_' + os.environ.get('AS', run); os.makedirs(out, exist_ok=True); m_ = R['map']; NM.use(m_); cx, cy = R['c']; NC.FOC[m_] = ((cx, cy), R['R0'], R['R1']); NC.CLEAR[m_] = []; NC.FINE = ('ia',) if run == 'iowa' else NC.FINE; K, T = NC.build(m_); r = np.random.default_rng(9)
    X, Z, B, Up, MA, KD, A0 = [K[q] for q in ('X', 'Z', 'B', 'U', 'MA', 'KD', 'A0')]; m = len(X); hi = T[:, 2][B]; LIM = g * np.where(KD == 1, .55, np.where(hi > 60, .22, .38)) * np.exp(r.uniform(-.4, .5, m)); S3 = np.sort(Z, 1); VOL = np.where(KD == 0, Z.prod(1) * .14, np.maximum(S3[:, 2] * S3[:, 1] * MA / 1900., .02))
    if R['pit'][0]:      # the ground under it, in lumps
        s = 8.; n = int(R['pit'][0] / s); G = []; idx = {}; nz = int(R['pit'][1] / s)
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                q = math.hypot(i, j) / n
                if q > 1: continue
                for k in range(int(nz * (1 - q * q) ** .5) + 1): idx[i, j, k] = len(G); G.append((i, j, k))
        G = np.array(G); u = np.array([idx.get((i, j, k - 1), -1) for i, j, k in G]); u = np.where(u >= 0, u + m, -1); GX = np.c_[cx + G[:, 0] * s, cy + G[:, 1] * s, -(G[:, 2] + .5) * s] + np.c_[r.uniform(-1.2, 1.2, (len(G), 2)), 0 * G[:, 0]]; GZ = s * r.uniform(.75, 1.3, (len(G), 3)); X, Z, B, Up, MA, KD, A0, LIM, VOL = np.r_[X, GX], np.r_[Z, GZ], np.r_[B, np.full(len(G), len(T))], np.r_[Up, u], np.r_[MA, np.full(len(G), 15000.)], np.r_[KD, np.full(len(G), 9)], np.r_[A0, r.uniform(-.25, .25, (len(G), 3))], np.r_[LIM, np.full(len(G), 1e9)], np.r_[VOL, np.full(len(G), s ** 3)]; T = np.vstack([T, [[cx, cy, 3.]]]); m = len(X)
    CL = np.full(m, -1); z_ = np.floor(X[:, 2] / (48 * np.exp(np.random.default_rng(5).uniform(-.35, .35, B.max() + 1))[B])); ok = (KD > 0) & (KD < 9) & ~((KD == 1) & (r.random(m) < .10)); u_, inv = np.unique(np.c_[B, z_][ok], axis=0, return_inverse=True); CL[ok] = inv.ravel(); nc = len(u_); cnt = np.maximum(1, np.bincount(CL[ok], minlength=nc)); CX = np.stack([np.bincount(CL[ok], X[ok, q], nc) / cnt for q in range(3)], 1); E_ = np.zeros(nc); np.maximum.at(E_, CL[ok], np.linalg.norm(X[ok] - CX[CL[ok]], axis=1)); E_ = np.maximum(2 * E_, 6.); below = {(int(a), int(b)): i for i, (a, b) in enumerate(u_)}; CU = np.array([below.get((int(a), int(b) - 1), -1) for a, b in u_]); CH = T[:, 2][u_[:, 0].astype(int)]; CLI = g * np.where(CH > 60, .20, .36) * np.exp(r.uniform(-.35, .5, nc)); print('sections', nc, 'of', int(ok.sum()), 'pieces')
    W = R['box']; A = Air([cx - W, cy - W, 0], [cx + W, cy + W, R['top']], h); d = A.d; f = lambda a, t=wp.float32: wp.array(a, dtype=t, device=d); vec = lambda a: f(a.astype('f4'), wp.vec3); x, v, w, ang, zz, rel = vec(X), vec(X * 0), vec(X * 0), vec(A0), vec(Z), vec(X * 0); up, kd, stuck = [f(np.asarray(a, 'i4'), wp.int32) for a in (Up, KD, KD * 0)]; lim, ma, vol, off, src, Vs, none = [f(np.asarray(a, 'f4')) for a in (LIM, MA, VOL, np.full(m, -1.), np.zeros(m), np.zeros(1), np.zeros(m))]; ph = 8.; pn = 2 * int(R['pit'][0] / ph) + 3; pit = wp.zeros((pn, pn), dtype=wp.float32, device=d); plo = wp.vec2(cx - pn * ph / 2, cy - pn * ph / 2)
    cl, cup = f(CL.astype('i4'), wp.int32), f(CU.astype('i4'), wp.int32); cx_, cv_, ca_, cw_, cx0_ = vec(CX), vec(CX * 0), vec(CX * 0), vec(CX * 0), vec(CX); cL, cli, cof, cbr = [f(np.asarray(a, 'f4')) for a in (E_, CLI, np.full(nc, -1.), np.full(nc, -1.))]; X0_, A00_ = vec(X), vec(A0)
    FT = 1 / 30; sub = 4; dt = FT / sub; P = np.array([np.r_[path(run, q * FT)[0], path(run, q * FT)[1]] for q in range(N)]); np.savez(out + '/city.npz', X=X.astype('f4'), Z=Z.astype('f4'), B=B, U=Up, KD=KD, A0=A0.astype('f4'), T=T, dir=np.array([1., 0.]), s0=0., front=343., wind=100., kpa=100., lo=np.array([cx - W, cy - W, 0.]), h=h, FT=FT, c=np.array([cx, cy]), path=P, plo=np.array([cx - pn * ph / 2, cy - pn * ph / 2]), ph=ph); lo = wp.vec3(*A.lo); t = 0.; t0 = time.time(); print(run, 'buildings', len(T), 'pieces', m, 'cells %.1f M' % (np.prod(A.n) / 1e6), flush=True); RB = []
    for q in range(N):
        Rb = (3 * float(Vs.numpy()[0]) / 4 / math.pi + 2. ** 3) ** (1 / 3); RB.append(Rb); o = off.numpy(); np.savez_compressed(f'{out}/{q:04d}.npz', x=x.numpy(), ang=ang.numpy().astype('f2'), off=o, den=A.den.numpy().astype('f2'), pit=pit.numpy().astype('f2'), Rb=Rb, stuck=np.packbits(stuck.numpy().astype(bool)))
        if q % max(1, N // 12) == 0 or q == N - 1: V_ = np.linalg.norm(v.numpy(), axis=1); print(q, 't %.2f' % t, 'hammer', np.round(P[q], 2), 'let go %.3f' % (o >= 0).mean(), 'ball %.0f m' % Rb, 'furthest gone %.0f m' % (np.percentile(np.linalg.norm(X[o >= 0][:, :2] - [cx, cy], axis=1), 98) if (o >= 0).any() else 0), 'pit %.0f m' % -pit.numpy().min(), 'dust %.1f kt' % (A.den.numpy().sum() * h ** 3 / 1e6), 'fastest %.0f' % V_.max(), '%.0f s' % (time.time() - t0), flush=True)
        for k in range(sub):
            (c, e), (c1, _) = path(run, t), path(run, t + 1e-3); vc = (np.array(c1) - c) / 1e-3; c_ = wp.vec3(*c); gm = GM * e
            if k == 0: [wp.launch(fld, A.u[a].shape, [A.u[a], a, lo, h, c_, gm, Rb, t], device=d) for a in range(3)]
            wp.launch(sections, nc, [cx_, cv_, ca_, cw_, cx0_, cL, cli, cup, cof, cbr, c_, gm, dt, t], device=d); wp.launch(fall, m, [cl, cx_, cv_, ca_, cw_, cx0_, cof, cbr, X0_, A00_, x, v, w, ang, zz, up, lim, off, ma, kd, vol, rel, stuck, src, pit, plo, ph, A.occ, A.mom, lo, h, c_, wp.vec3(*vc), gm, Rb, Vs, dt, t], device=d); A.occ.zero_(); A.mom.zero_(); fv = np.where((off.numpy() >= 0) & (stuck.numpy() == 0), VOL, 0).astype('f4') if k == 0 else fv; none.assign(fv) if k == 0 else None; wp.launch(splat, m, [x, v, none, src, lo, h, A.occ, A.mom, A.den], device=d); A.carry(A.den, wp.vec3(0., 0., 0.), dt / h, A.dt3, A.u, 1); wp.copy(A.den, A.dt3[2]); t += dt
    z = dict(np.load(out + '/city.npz')); z['RB'] = np.array(RB); np.savez(out + '/city.npz', **z); print('DONE', round(time.time() - t0), 's')
