# Five wooden houses, 130 km from the crash: a 27 kPa shock, then the wind behind it (27 kPa over 101 kPa -> Mach 1.11, wind ~58 m/s). MuJoCo, loose panels.  -> out/dc/house.npz
import mujoco, numpy as np, math
P0, DP = 101325., 27000.; U = 340 * math.sqrt(1 + 6 / 7 * DP / P0); WIND = 5 / 7 * DP / P0 * 340 / math.sqrt(1 + 6 / 7 * DP / P0); q = .5 * 1.45 * WIND ** 2; print('shock m/s', round(U), 'wind', round(WIND), 'dyn pressure', round(q))
B = []   # (house, centre, half size, turn, kind)
def bx(h, c, s, e=(0, 0, 0), k=0): B.append((h, np.array(c, float), np.array(s, float), e, k))
L, D, HT, T = 9., 7.2, 2.7, .09   # house length (y), depth (x), storey height
for h in range(5):
    for st in range(2):
        z = .02 + st * (HT + .10)
        for i in range(4):
            y = -L / 2 + (i + .5) * L / 4
            for sx in (-1, 1): bx(h, (sx * (D / 2 - T / 2), y, z + HT / 2), (T / 2, L / 8 - .012, HT / 2), k=1 if (i + st) % 2 == 0 else 0)
        for i in range(3):
            x = -D / 2 + T + (i + .5) * (D - 2 * T) / 3
            for sy in (-1, 1): bx(h, (x, sy * (L / 2 - T / 2), z + HT / 2), ((D - 2 * T) / 6 - .012, T / 2, HT / 2), k=2 if i == 1 else 0)
        for i in range(4): bx(h, (0, -L / 2 + (i + .5) * L / 4, z + HT + .05), (D / 2, L / 8 - .006, .045), k=3)
    zt = .02 + 2 * (HT + .10); a = math.radians(33); w = (D / 2 + .3) / math.cos(a)
    for s in (-1, 1):
        for i in range(4): bx(h, (s * (D / 2 + .3) / 2, -L / 2 + (i + .5) * L / 4, zt + math.tan(a) * (D / 2 + .3) / 2 + .10), (w / 2, L / 8 - .01, .05), (0, s * a * 180 / math.pi, 0), 4)
    bx(h, (D / 4, L / 4, zt + 2.2), (.32, .32, .9), k=5)
RHO = {0: 260, 1: 260, 2: 260, 3: 350, 4: 220, 5: 900}; DX = [0, 0, 0, 0, 0]; DY = [-26, -13, 0, 13, 26]
W = np.array([b[1] + [DX[b[0]], DY[b[0]], 0] for b in B])
x = '<mujoco><compiler angle="degree"/><option timestep=".0015" gravity="0 0 -9.81" iterations="25" cone="elliptic" integrator="implicitfast"/><size memory="300M"/><default><geom friction=".6 .01 .001" solref=".006 1.1"/></default><worldbody><geom type="plane" size="400 400 1"/>'
for (h, c, s, e, k), w in zip(B, W): x += f'<body pos="{w[0]:.4f} {w[1]:.4f} {w[2]:.4f}" euler="{e[0]} {e[1]:.3f} {e[2]}"><freejoint/><geom type="box" size="{s[0]:.4f} {s[1]:.4f} {s[2]:.4f}" density="{RHO[k]}"/></body>'
m = mujoco.MjModel.from_xml_string(x + '</worldbody></mujoco>'); d = mujoco.MjData(m); n = len(B); S = np.array([b[2] for b in B]); A = 8 * np.stack([S[:, 1] * S[:, 2], S[:, 0] * S[:, 2], S[:, 0] * S[:, 1]], 1) / 2; dt = m.opt.timestep; T0 = 1.0; GL = 4 * 5.6 / U   # frame joints hold until the shock arrives
P = []; Q = []; X0 = d.qpos.copy()
for i in range(int(6. / dt)):
    t = i * dt; X = d.qpos.reshape(-1, 7)[:, :3]; tr = T0 + (X[:, 0] + D / 2) / U; on = t > tr; k = np.exp(-np.maximum(0, t - tr) / 2.5)
    if t < T0 - .02: d.qpos[:] = X0; d.qvel[:] = 0; mujoco.mj_forward(m, d)
    else:
        R = d.xmat[1:].reshape(-1, 3, 3); V = d.qvel.reshape(-1, 6)[:, :3]; rel = np.array([WIND, 0, 0]) * k[:, None] * on[:, None] - V * on[:, None]; f = np.einsum('nij,ni->nj', R, rel); sp = np.linalg.norm(rel, axis=1)
        F = 1.2 * .5 * 1.45 * A * f * np.abs(f); F = np.einsum('nij,nj->ni', R, F); shock = np.where(on & (t < tr + GL), 1., 0) * DP * .5 * (1 - (t - tr) / GL); ax = np.abs(R[:, 0, :]) @ np.ones(3) * 0 + (np.abs(R[:, 0, :]) * A).sum(1); F[:, 0] += np.maximum(0, shock) * ax; F[:, 2] += on * np.maximum(0, sp) ** 2 * .5 * 1.45 * .35 * (np.abs(R[:, 2, :]) * A).sum(1) * np.array([1. if b[4] == 4 else 0 for b in B])
        d.xfrc_applied[1:, :3] = F; mujoco.mj_step(m, d)
    if i % 11 == 0: P.append(X.copy()); Q.append(d.qpos.reshape(-1, 7)[:, 3:].copy())
P = np.array(P, 'f4'); np.savez('out/dc/house.npz', P=P, Q=np.array(Q, 'f4'), S=S, k=np.array([b[4] for b in B]), dt=dt * 11, T0=T0, h=np.array([b[0] for b in B])); v = np.linalg.norm(np.diff(P, axis=0), axis=2) / (dt * 11); print('panels', n, 'max speed', v.max().round(1), 'median shift at end', np.median(np.linalg.norm(P[-1] - P[0], axis=1)).round(1), 'nan', np.isnan(P).any())
