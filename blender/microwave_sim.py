# Simulations for "What if your microwave kept getting bigger?"   python microwave_sim.py corn|car|rocket  -> out/mw/*.npz
# Oven of width S (see microwave.py): cavity x -.475 S .. .24 S, depth .72 S, floor .04 S, ceiling .555 S, open towards -y, door hinged at the left.
import sys, math, time, numpy as np, numba as nb; sys.path.insert(0, 'blender')
def cav(S): return -.47 * S, .235 * S, -.36 * S, .33 * S, .045 * S, .55 * S      # x0 x1 y0 y1 z0 z1
# ---- 1 m oven, 20,000 kernels (0.15 g each = 3 kg).  A popped flake is ~27 mm across: 20,000 loose flakes = ~0.33 m3, the cavity is ~0.25 m3, so something has to give.
R1, MF, KN, DOOR, LATCH = .0135, 1.5e-4, 30., 4., 14.   # flake radius m, mass kg, stiffness N/m, door kg, torque that opens the latch N m (~20 N at the handle)
@nb.njit(parallel=True, fastmath=True)
def corn_step(X, V, R, on, F, order, start, G, lo, cs, B, th, om, dt):
    n = len(X); c, s = math.cos(th), math.sin(th); TQ = np.zeros(n); C2 = 2 * .35 * math.sqrt(KN * MF / 2)
    for i in nb.prange(n):
        if not on[i]: continue
        fx = fy = 0.; fz = -9.81 * MF; x, y, z = X[i]; vx, vy, vz = V[i]; r = R[i]; sp = math.sqrt(vx * vx + vy * vy + vz * vz); kd = -.5 * 1.2 * 1.0 * math.pi * r * r * sp; fx += kd * vx; fy += kd * vy; fz += kd * vz
        cx, cy, cz = int((x - lo[0]) / cs), int((y - lo[1]) / cs), int((z - lo[2]) / cs)
        for a in range(max(0, cx - 1), min(G[0], cx + 2)):
            for b in range(max(0, cy - 1), min(G[1], cy + 2)):
                for e in range(max(0, cz - 1), min(G[2], cz + 2)):
                    q = (a * G[1] + b) * G[2] + e
                    for k in range(start[q], start[q + 1]):
                        j = order[k]
                        if j == i: continue
                        dx, dy, dz = x - X[j, 0], y - X[j, 1], z - X[j, 2]; d2 = dx * dx + dy * dy + dz * dz; rr = r + R[j]
                        if d2 >= rr * rr or d2 < 1e-12: continue
                        d = math.sqrt(d2); nx, ny, nz = dx / d, dy / d, dz / d; ux, uy, uz = vx - V[j, 0], vy - V[j, 1], vz - V[j, 2]; un = ux * nx + uy * ny + uz * nz; N = max(0., KN * (rr - d) - C2 * un); tx, ty, tz = ux - un * nx, uy - un * ny, uz - un * nz; ut = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-9; m = min(.45 * N, .6 * C2 * ut) / ut; fx += N * nx - m * tx; fy += N * ny - m * ty; fz += N * nz - m * tz
        # solid things: P = overlap, normal
        for w in range(9):
            p = -1.; nx = ny = nz = 0.; wv = 0.; wd = 0.
            ins = B[2] - .02 < y < B[3] + .05 and B[0] - .02 < x < B[1] + .02 and z > B[4] - .02 and z < B[5] + .02
            if w == 0 and ins: p = B[4] + r - z; nz = 1.
            elif w == 1 and ins: p = z + r - B[5]; nz = -1.
            elif w == 2 and ins: p = B[0] + r - x; nx = 1.
            elif w == 3 and ins: p = x + r - B[1]; nx = -1.
            elif w == 4 and ins: p = y + r - B[3]; ny = -1.
            elif w == 5:      # worktop in front of and beside the oven, 0.62 m deep in all
                if y > -.62 and abs(x) < 1.6 and z > -.03 and not ins: p = r - z; nz = 1.
            elif w == 6: p = r - (z + .92); nz = 1.   # kitchen floor
            elif w == 7:      # front of the cupboards / worktop edge
                if z < -.01 and y > -.62 - r: p = y + r + .62; ny = -1.
                if z < -.01 and y > -.55: p = -1.
            elif w == 8:      # the door
                hx, hy = x - B[0], y - (B[2] - .01); u = hx * c - hy * s; v = hx * s + hy * c      # along the door, out of it (v < 0 is outside)
                if 0 < u < .74 and 0. < z < .58 and abs(v) < r + .012:
                    if v >= 0: p = r + .012 - v; nx, ny = s, c
                    else: p = r + .012 + v; nx, ny = -s, -c
                    wv = -om * u; wd = 1. if v >= 0 else -1.   # speed of the door along its inward normal is -om u
            if p <= 0 or p > .03: continue
            un = vx * nx + vy * ny + vz * nz - wv * (wd if wd != 0 else 1.); N = max(0., 2 * KN * p - C2 * 1.4 * un); tx, ty, tz = vx - (vx * nx + vy * ny + vz * nz) * nx, vy - (vx * nx + vy * ny + vz * nz) * ny, vz - (vx * nx + vy * ny + vz * nz) * nz; ut = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-9; m = min(.45 * N, .6 * C2 * ut) / ut; fx += N * nx - m * tx; fy += N * ny - m * ty; fz += N * nz - m * tz
            if w == 8: TQ[i] = N * (hx * c - hy * s) * wd
        F[i, 0] = fx; F[i, 1] = fy; F[i, 2] = fz
    t = 0.
    for i in nb.prange(n):
        t += TQ[i]
        if on[i]:
            for a in range(3): V[i, a] += F[i, a] / MF * dt; X[i, a] += V[i, a] * dt
    return t
@nb.njit
def cells(X, on, G, lo, cs, order, start):
    start[:] = 0; q = np.empty(len(X), np.int64)
    for i in range(len(X)):
        if not on[i]: q[i] = -1; continue
        a, b, c = [min(G[k] - 1, max(0, int((X[i, k] - lo[k]) / cs))) for k in range(3)]; q[i] = (a * G[1] + b) * G[2] + c; start[q[i] + 1] += 1
    for k in range(len(start) - 1): start[k + 1] += start[k]
    f = start.copy()
    for i in range(len(X)):
        if q[i] >= 0: order[f[q[i]]] = i; f[q[i]] += 1
def corn(n=20000, T=7.):
    g = np.random.default_rng(4); B = np.array(cav(1.)); dt = 2e-4; cx, R = (B[0] + B[1]) / 2, .30; a, q = g.uniform(0, 6.28, n), R * np.sqrt(g.random(n)); lay = g.random(n) * .016
    X = np.stack([cx + q * np.cos(a), q * np.sin(a), B[4] + .008 + lay], 1); X0 = X.copy(); V = np.zeros((n, 3)); Rr = np.full(n, .0035); on = np.zeros(n, bool); u = np.sort(g.beta(2.2, 1.7, n)) * 3.5 + .25; tp = u[np.argsort(np.argsort(-lay + g.normal(0, .012, n)))]   # the top ones go first, roughly
    F = np.zeros((n, 3)); lo = np.array([-1.7, -2.6, -.95]); cs = .0275; G = np.array([int(3.4 / cs) + 1, int(3.1 / cs) + 1, int(1.75 / cs) + 1]); order = np.zeros(n, np.int64); start = np.zeros(G.prod() + 1, np.int64); th = om = 0.; free = False; I = DOOR * .74 ** 2 / 3; ox, ot, orr, mx = [], [], [], 0.
    for s in range(int(T / dt)):
        t = s * dt; new = (~on) & (tp <= t)
        if new.any(): k = new.sum(); on |= new; d = g.normal(size=(k, 3)); d[:, 2] = abs(d[:, 2]) + .6; d /= np.linalg.norm(d, axis=1)[:, None]; V[new] = d * g.uniform(.6, 2.2, k)[:, None]
        Rr = np.where(on, np.minimum(R1, .0035 + (R1 - .0035) * (t - tp) / .03), .0035)
        if s % 5 == 0: cells(X, on, G, lo, cs, order, start)
        tq = corn_step(X, V, Rr, on, F, order, start, G, lo, cs, B, th, om, dt); mx = max(mx, tq)
        if not free and tq > LATCH: free = True; print('latch gives way at', round(t, 2), 's with', int(on.sum()), 'popped')
        if free: om += (tq / I - 2.2 * om) * dt; th += om * dt
        if th > 1.95: th = 1.95; om *= -.25
        if s % 166 == 0: ox.append(X.astype('f4')); ot.append(th); orr.append(Rr.astype('f4'))      # ~30 frames a second
        if s % 5000 == 0: print(round(t, 1), on.sum(), 'torque', round(tq, 1), 'door', round(math.degrees(th)), 'vmax', round(float(np.abs(V[on]).max()) if on.any() else 0, 1), 'spilt', int((X[:, 1] < -.4).sum()), flush=True)
    np.savez_compressed('out/mw/corn.npz', X=np.array(ox), R=np.array(orr), th=np.array(ot), tp=tp, dt=166 * dt)
# ---- 7.5 m oven, a car with petrol vapour in the tank and cabin
def car(a=85., up=9.):   # ~3 m3 of petrol vapour and air holds ~10 MJ; a few per cent of it ends up as motion (a couple of hundred kJ)
    import softcar as SC; c = SC.build(4500.); P = c['P'].copy(); n = c['n']; N = len(P); o = np.array([-.75, .1, .55]); d = P - o; r = np.linalg.norm(d, axis=1); V0 = d / r[:, None] * (a * np.exp(-(r / 1.1) ** 2))[:, None]; M_ = c['M'][:, None]; V0 -= (V0 * M_).sum(0) / M_.sum()   # pressure inside the car cannot push the whole car: only the ground can, upwards
    V0[:, 2] += up * np.exp(-((P[:, 0] + .9) / 1.6) ** 2); V0[n:] *= [.2, .2, 1]
    dt = 2.5e-5; ev = 200; X, A, E, W = SC.run(P, c['M'], c['I'], c['F'], c['L'], c['typ'], c['W'], n, 0., 0., 1e9, 0., 3.2, dt, ev, 0., 0., SC.NOBX, SC.NOSK, -1e9, V0); e = E[:, 0] + E[:, 1]
    cm = (X * c['M'][:, None]).sum(1) / c['M'].sum(); print(a, up, 'kinetic at start kJ', round(E[0, 0] / 1e3), 'lost kJ', round((e[0] - e[-1]) / 1e3), 'max/start', round(e.max() / e[0], 3), 'height', round(cm[:, 2].max() - cm[0, 2], 2), 'end', cm[-1].round(2), 'snapped', int(E[0, 2] - E[-1, 2]), 'of', len(c['I']), 'wheels', W[-1, :, 3], 'span', np.ptp(X[-1, :n], axis=0).round(2), 'v end', np.abs(X[-1] - X[-9]).max())
    np.savez_compressed('out/mw/car.npz', X=X, A=A, AW=W, dt=ev * dt)
    # oven door (0.3 t steel frame + glass), torn off its hinges, and loose bits
    import mujoco; S = 8.5; w, h, th = .74 * S, .56 * S, .025 * S
    x = f'<mujoco><option timestep=".001" integrator="implicitfast" cone="elliptic"/><default><geom friction=".55 .01 .001" solref=".01 1"/></default><worldbody><geom type="plane" size="200 200 1"/><geom type="box" size="{S/2} {.36*S} {.29*S}" pos="0 .05 {.29*S}"/><body pos="{-S/2+w/2} {-.36*S-th*.8} {.29*S+.02}"><freejoint/><geom type="box" size="{w/2} {th/2} {h/2}" mass="900"/></body></worldbody></mujoco>'
    m = mujoco.MjModel.from_xml_string(x); D = mujoco.MjData(m); D.qvel[:] = [1.6, -9., 3.0, 2.6, .25, -.5]; P_, Q_ = [], []
    for i in range(4000):
        if i % 5 == 0: P_.append(D.qpos[:3].copy()); Q_.append(D.qpos[3:].copy())
        mujoco.mj_step(m, D)
    P_, Q_ = np.array(P_), np.array(Q_); print('door lands', P_[-1].round(1), 'peak', P_[:, 2].max().round(1), 'moving', np.abs(P_[-1] - P_[-20]).max()); np.savez('out/mw/cardoor.npz', P=P_, Q=Q_, dt=.005)
# ---- 150 m oven, 70 m rocket, ~500 t of propellant.  20 % TNT equivalence (DoD range-launch figure) = 100 t.  Fireball 11.05 W^.306 ft (Gayle & Bransford, RP-1) = ~240 m.
def rocket():
    import mujoco; S = 150.; W3 = 100000 ** (1 / 3); H, D_, th = .58 * S, .72 * S, 2.2; o = np.array([-.115 * S, 0, 30.]); B = []; rho = 390. / th       # walls: 5 cm of steel skin on frames, 390 kg/m2
    def wall(c, u, v, nu, nv, k):
        c, u, v = map(np.array, (c, u, v))
        for i in range(nu):
            for j in range(nv): p = c + u * ((i + .5) / nu - .5) + v * ((j + .5) / nv - .5); s = np.abs(u) / nu / 2 + np.abs(v) / nv / 2; s = np.where(s < .01, th / 2, s - .06); B.append((p, s, k))
    wall((0, D_ / 2, H / 2), (S, 0, 0), (0, 0, H), 10, 6, 0); wall((0, 0, H), (S, 0, 0), (0, D_, 0), 10, 7, 1); wall((-S / 2, 0, H / 2), (0, D_, 0), (0, 0, H), 7, 6, 2); wall((.24 * S, 0, H / 2), (0, D_, 0), (0, 0, H), 7, 6, 3); wall((S / 2, 0, H / 2), (0, D_, 0), (0, 0, H), 7, 6, 4); wall((.37 * S, -D_ / 2, H / 2), (.26 * S, 0, 0), (0, 0, H), 2, 6, 5); wall((-.13 * S, -D_ / 2 - 1.5, H / 2), (.74 * S, 0, 0), (0, 0, H), 5, 4, 6)
    x = '<mujoco><option timestep=".004" integrator="implicitfast" cone="elliptic" iterations="20"/><size memory="600M"/><default><geom friction=".7 .01 .001" solref=".02 1"/></default><worldbody><geom type="plane" size="5000 5000 1" contype="1" conaffinity="1"/>' + ''.join(f'<body pos="{p[0]} {p[1]} {p[2]+.1}"><freejoint/><geom type="box" size="{s[0]} {s[1]} {s[2]}" density="{rho}" contype="0" conaffinity="1"/></body>' for p, s, k in B) + '</worldbody></mujoco>'
    m = mujoco.MjModel.from_xml_string(x); d = mujoco.MjData(m); g = np.random.default_rng(3); n = len(B)
    for i, (p, s, k) in enumerate(B):
        e = p - o; r = np.linalg.norm(e); e /= r; Z = r / W3; imp = 420 * W3 / Z ** .95; a = np.eye(3)[int(np.argmin(s))]; cosf = .35 + .65 * abs(e @ a); v = imp * cosf / 390.; v = min(v, 85.) * g.uniform(.88, 1.12); d.qvel[6 * i:6 * i + 3] = e * v * .75 + a * np.sign(e @ a) * v * .35 + [0, 0, v * .10]; d.qvel[6 * i + 3:6 * i + 6] = g.normal(0, v / np.sort(s)[1] * (.10 if k != 6 else .14), 3)   # reflected impulse ~420 W^(1/3)/Z Pa s (W in kg TNT, Z = r/W^(1/3))
    P, Q = [], []; A = np.array([4 * max(s[0] * s[1], s[1] * s[2], s[0] * s[2]) for _, s, _ in B]); M = np.array([m.body_mass[i + 1] for i in range(n)]); print('speeds m/s', np.percentile(np.linalg.norm(d.qvel.reshape(-1, 6)[:, :3], axis=1), [5, 50, 95]).round(0))
    for i in range(int(6.5 / .004)):
        if i % 5 == 0: q = d.qpos.reshape(-1, 7); P.append(q[:, :3].copy()); Q.append(q[:, 3:].copy())
        v = d.qvel.reshape(-1, 6)[:, :3]; d.xfrc_applied[1:, :3] = -.5 * 1.2 * .7 * A[:, None] * np.linalg.norm(v, axis=1)[:, None] * v; mujoco.mj_step(m, d)
    P = np.array(P); print('spread', np.abs(P[-1]).max(0).round(0), 'peak', P[..., 2].max().round(0), 'nan', np.isnan(P).any()); np.savez_compressed('out/mw/rocket.npz', P=P.astype('f4'), Q=np.array(Q).astype('f4'), S=np.array([b[1] for b in B]) * 2, k=np.array([b[2] for b in B]), dt=.02)
if __name__ == '__main__': t = time.time(); globals()[sys.argv[1]](*map(float, sys.argv[2:])); print(round(time.time() - t), 's')
