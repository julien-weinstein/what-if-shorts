# Physics for speedbump.py: 1290 kg car, springs, dampers, bump stops, tyres, over a standard 3.7 m x 10 cm road hump at constant speed (pitch plane).
# Tyre: 220 kN/m, rim touches after 9 cm. Hub/suspension mounts assumed to fail above 150 kN (many times a normal pothole hit). After failure: slide with friction 0.5 + air drag.
import numpy as np, numba as nb, math
L, HH = 3.7, .10; R = L * L / 8 / HH + HH / 2; A = 1.3; WR = .32
@nb.njit
def road(x):
    x = abs(x); return 0. if x >= L / 2 else math.sqrt(R * R - x * x) - (R - HH)
@nb.njit
def run(v, T, dt, every):
    m, I, mu = 1200., 1900., 45.; k, c = 56e3, 5.2e3; kt, ct = 440e3, 400.; tr = .09
    s0 = m * 9.81 / 2 / k; t0 = (m / 2 + mu) * 9.81 / kt; x, z, th, vz, w = -4., 0., 0., 0., 0.; zu = np.zeros(2); vu = np.zeros(2); n = int(T / dt); O = np.zeros((n // every + 1, 8)); pk = np.zeros(2); S = (A, -A)
    for i in range(n):
        if i % every == 0: O[i // every] = (i * dt, x, z, th, zu[0], zu[1], pk[0], pk[1])
        F = np.zeros(2); Q = np.zeros(2)
        for j in range(2):
            xb = x + S[j]; e = zu[j] - (z + S[j] * th); dv = vu[j] - (vz + S[j] * w); f = k * (e + s0) + c * dv
            if e > tr: f += 2.5e6 * (e - tr) + 9e3 * dv
            if e < -tr: f += 2.5e6 * (e + tr) + 9e3 * dv
            g = road(xb) - zu[j] + t0; vr = (road(xb + v * dt) - road(xb)) / dt
            if g > 0: Q[j] = max(0., kt * g + ct * (vr - vu[j]) + (5e6 * (g - .09) if g > .09 else 0.))
            F[j] = f; pk[j] = max(pk[j], Q[j] / 2)
        for j in range(2): vu[j] += (Q[j] - F[j] - mu * 9.81) / mu * dt; zu[j] += vu[j] * dt
        vz += (F.sum() / m - 9.81) * dt; z += vz * dt; w += A * (F[0] - F[1]) / I * dt; th += w * dt; x += v * dt
    return O
if __name__ == '__main__':
    out = {}
    for kmh in (30, 100, 250, 500, 1000):
        v = kmh / 3.6; T = 8 / v + 1.6; O = run(v, T, 4e-6, 25); out[f's{kmh}'] = O.astype('f4')
        d = np.diff(O[:, 2]) / 1e-4; print(kmh, 'km/h: body lifts cm', round(O[:, 2].max() * 100, 1), ' wheel lifts cm', round(O[:, 4:6].max() * 100, 1), ' peak load per wheel kN', (O[-1, 6:] / 1e3).round(), ' max pitch deg', round(np.degrees(abs(O[:, 3]).max()), 1), 'max wheel up-speed', round(float((np.diff(O[:, 4]) / 1e-4).max()), 1))
    v, x, t, c, dt = 1000 / 3.6, 0., 0., .5 * 1.2 * .65 / 1200, .001; P = []
    while v > 0: P.append((t, x, v)); v -= (.5 * 9.81 + c * v * v) * dt; x += v * dt; t += dt
    print('slides', round(x), 'm in', round(t, 1), 's'); out['slide'] = np.array(P[::10], 'f4'); np.savez_compressed('out/bl/speedbump.npz', **out)
