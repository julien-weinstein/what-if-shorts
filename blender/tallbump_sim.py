# Side-on car crash model for "speed bumps keep getting taller". Real units, explicit forces, no engine contact tricks.
# Car: 1200 kg body + two 45 kg axles. Springs 56 kN/m, dampers 5.2 kNs/m, 9 cm bump travel, tyres 440 kN/m per axle, rim touches after 9 cm.
# Bodywork: outline points that crumple (yield force + hardening, almost no spring-back). An axle tears off above FT. Bump: cosine profile, length = 4 x height.
import numpy as np, numba as nb, math, sys
A = 1.3; WR = .32; CG = .52; FT = 200e3
POLY = np.array([(-1.9, .2), (1.9, .2), (2.1, .28), (2.1, .65), (1.95, .78), (1.0, .98), (.3, 1.42), (-1.5, 1.42), (-2.1, .95), (-2.1, .3)])
def outline(step=.05):
    P = []
    for p, q in zip(POLY, np.roll(POLY, -1, 0)): n = max(1, int(np.hypot(*(q - p)) / step)); P += [p + (q - p) * i / n for i in range(n)]
    return np.array(P) - [0, CG]
@nb.njit
def prof(x, h, L): return h * math.cos(math.pi * x / L) if abs(x) < L / 2 else 0.
@nb.njit
def near(px, pz, h, L):    # nearest point on the bump's curve: coarse search, then two refinements
    lo, hi = -L / 2, L / 2; b = 0.
    for r in range(4):
        n = 24; bd = 1e18; st = (hi - lo) / n
        for i in range(n + 1):
            x = lo + st * i; d = (x - px) ** 2 + (h * math.cos(math.pi * x / L) - pz) ** 2
            if d < bd: bd = d; b = x
        lo, hi = max(-L / 2, b - st), min(L / 2, b + st)
    return b, h * math.cos(math.pi * b / L), math.sqrt(bd)
@nb.njit
def run(h, L, v0, T, dt, every, pts, ft):
    M, I = 1200., 1900.; mu, Iw = 45., 2.2; k, c = 56e3, 5.2e3; kt, ct = 440e3, 1500.; s0 = M * 9.81 / 2 / k; t0 = (M / 2 + mu) * 9.81 / kt
    q = np.array([-L / 2 - 8., CG, 0.]); u = np.array([v0, 0., 0.]); S = (A, -A); n = int(T / dt); O = np.zeros(((n - 1) // every + 1, 16)); w = np.zeros((2, 6)); on = np.ones(2); pl = np.zeros(len(pts)); pk = np.zeros(2); tear = np.full(2, -1.); H = np.zeros(((n - 1) // (every * 10) + 1, len(pts)))
    for j in range(2): w[j] = (q[0] + S[j], WR - t0, v0, 0., v0 / WR, 0.)
    for i in range(n):
        if i % every == 0:
            r = i // every; O[r, :6] = (i * dt, q[0], q[1], q[2], u[0], u[1]); O[r, 6:10] = (w[0, 0], w[0, 1], w[1, 0], w[1, 1]); O[r, 10:12] = (w[0, 5], w[1, 5]); O[r, 12:14] = pk; O[r, 14:] = tear
            if r % 10 == 0: H[r // 10] = pl
        cs, sn = math.cos(q[2]), math.sin(q[2]); F0, F1, Tq = -.39 * u[0] * abs(u[0]), -M * 9.81, 0.
        for j in range(2):
            G0, G1, Gt = 0., -mu * 9.81, 0.
            if on[j]:
                rx, rz = w[j, 0] - q[0], w[j, 1] - q[1]; a = rx * cs + rz * sn - S[j]; b = -rx * sn + rz * cs + CG - WR + t0; bx, bz = u[0] - u[2] * rz, u[1] + u[2] * rx; dx, dz = w[j, 2] - bx, w[j, 3] - bz; da = dx * cs + dz * sn; db = -dx * sn + dz * cs
                fs = k * (b + s0) + c * db; fs = max(fs, -4e3) if b < .09 else fs
                if b > .09: fs += 2.5e6 * (b - .09) + 9e3 * max(db, 0.)
                if b < -.09: fs += 2.5e6 * (b + .09)
                fl = 4e6 * a + 1.6e4 * da; fx, fz = fl * cs - fs * sn, fl * sn + fs * cs; F0 += fx; F1 += fz; Tq += rx * fz - rz * fx; G0 -= fx; G1 -= fz; f = math.hypot(fl, fs); pk[j] = max(pk[j], f)
                if f > ft: on[j] = 0.; tear[j] = i * dt
            for s in range(2):    # tyre on the flat, tyre on the bump
                if s == 0:
                    if abs(w[j, 0]) < L / 2: continue
                    d = w[j, 1]; nx, nz = 0., 1.
                else:
                    if abs(w[j, 0]) > L / 2 + WR or w[j, 1] > h + WR: continue
                    cx, cz, d = near(w[j, 0], w[j, 1], h, L); sg = 1. if w[j, 1] > prof(w[j, 0], h, L) else -1.
                    if d < 1e-6: continue
                    nx, nz = (w[j, 0] - cx) / d * sg, (w[j, 1] - cz) / d * sg; d *= sg
                    if (cx <= -L / 2 + 1e-9 or cx >= L / 2 - 1e-9): continue
                p = WR - d
                if p > 0:
                    vn = w[j, 2] * nx + w[j, 3] * nz; N = max(0., kt * p - ct * vn + (4e6 * (p - .09) if p > .09 else 0.) * (1. if vn < 0 else .35)); vt = w[j, 2] * nz - w[j, 3] * nx - w[j, 4] * WR; f = -.9 * N * math.tanh(vt / .5); G0 += N * nx + f * nz; G1 += N * nz - f * nx; Gt -= f * WR
            w[j, 2] += G0 / mu * dt; w[j, 3] += G1 / mu * dt; w[j, 4] += Gt / Iw * dt; w[j, 0] += w[j, 2] * dt; w[j, 1] += w[j, 3] * dt; w[j, 5] += w[j, 4] * dt
        if abs(q[0]) < L / 2 + 2.8 or q[1] < CG + .35 or cs < .8:
            for m in range(len(pts)):
                rx, rz = pts[m, 0] * cs - pts[m, 1] * sn, pts[m, 0] * sn + pts[m, 1] * cs; x, z = q[0] + rx, q[1] + rz; g = prof(x, h, L)
                if z >= g: continue
                if g > 0 and h > 0:
                    cx, cz, d = near(x, z, h, L)
                    if d < 1e-6: continue
                    nx, nz = (cx - x) / d, (cz - z) / d
                else: d = -z; nx, nz = 0., 1.
                vx, vz = u[0] - u[2] * rz, u[1] + u[2] * rx; e = d - pl[m]
                if e <= 0: continue
                roof = pts[m, 1] > .5; fy = (14e3 if roof else 45e3) + (30e3 if roof else 70e3) * pl[m]; N = 2.5e6 * e
                if N > fy: pl[m] = d - fy / 2.5e6; N = fy
                vn = vx * nx + vz * nz; N = N if vn < 0 else N * .5; vt = vx * nz - vz * nx; f = -.45 * N * math.tanh(vt / .3); fx, fz = N * nx + f * nz, N * nz - f * nx; F0 += fx; F1 += fz; Tq += rx * fz - rz * fx
        u[0] += F0 / M * dt; u[1] += F1 / M * dt; u[2] += Tq / I * dt; q += u * dt
    return O, pl, H
RUNS = [('a15', .15, 100, 4.), ('b30', .3, 100, 5.), ('c100', 1., 100, 5.), ('d300', 3., 100, 5.), ('e12', 12., 100, 8.), ('f12', 12., 300, 13.)]
if __name__ == '__main__':
    p = outline(); out = dict(pts=p)
    def lowest(O): c, s = np.cos(O[:, 3]), np.sin(O[:, 3]); return np.min([O[:, 2] + a * s + b * c for a, b in p], 0)
    for n, h, kmh, T in RUNS:
        O, pl, H = run(h, 4 * h, kmh / 3.6, T, 1e-5, 50, p, FT); out[n] = O.astype('f4'); out[n + 'p'] = H.astype('f4'); z = O[:, 2] - CG; i = z.argmax(); g = np.degrees(O[:, 3]); q = H.sum(1); dq = np.diff(q); ev = [k * .005 for k in range(1, len(dq)) if dq[k] > .03 and dq[max(0, k - 20):k].max() <= .03]
        print(f'{n}: {h} m {kmh} km/h peak {z.max():.1f} m t={O[i, 0]:.2f} x={O[i, 1]:.0f} torn {O[-1, 14:].round(2)} hits {np.round(ev, 2)}')
        print('    ', ' '.join(f'{t:.1f}:{O[k, 1]:.0f},{O[k, 2]:.1f},{g[k]:.0f}' for t in np.arange(0, T, .4) for k in [int(t * 2000)]))
    np.savez_compressed('out/bl/tallbump.npz', **out)
