# The giant trampoline on its side: elastic ropes between two towers catch 10,000 t at 100 km/h and throw it back.  -> out/tn/net.npz
from core import *
@njit(fastmath=True, cache=True)
def go(X, V, pin, E, L0, k, m, zeta, ns, dt, tr, M, held):
    n = len(X); F = np.zeros((n, 3)); en = 0.
    for s in range(ns):
        F[:] = 0.
        for e in range(len(E)):
            a, b = E[e]; d0, d1, d2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-9
            if l <= L0[e]: continue
            vr = ((V[b, 0] - V[a, 0]) * d0 + (V[b, 1] - V[a, 1]) * d1 + (V[b, 2] - V[a, 2]) * d2) / l; f = max(0., k[e] * (l - L0[e]) * (1 + .055 * math.tanh(vr / .5)) + zeta * vr) / l; F[a, 0] += f * d0; F[a, 1] += f * d1; F[a, 2] += f * d2; F[b, 0] -= f * d0; F[b, 1] -= f * d1; F[b, 2] -= f * d2
        P = 0.; tr[0] += tr[1] * dt
        for i in range(n):
            if pin[i]: continue
            F[i, 2] -= 9.81 * m
            for c in range(3): V[i, c] = V[i, c] * (1 - .12 * dt) + F[i, c] / m * dt; X[i, c] += V[i, c] * dt
            f = tr[0]
            if abs(X[i, 1]) < 1.75 and .1 < X[i, 2] < 4.9 and X[i, 0] < f - nose(min(HW, abs(X[i, 1])), X[i, 2]) + .12 and X[i, 0] > f - 6:
                P += m * (tr[1] - V[i, 0]); X[i, 0] = f - nose(min(HW, abs(X[i, 1])), X[i, 2]) + .12; V[i, 0] = tr[1]; X[i, 1] -= V[i, 1] * dt; X[i, 2] -= V[i, 2] * dt; V[i, 1] = V[i, 2] = 0.; held[i] = True
            if X[i, 2] < .06: X[i, 2] = .06; V[i, 2] = max(0., V[i, 2]); V[i, 0] *= .999; V[i, 1] *= .999
        tr[1] -= P / M; tr[2] = P / dt
if __name__ == '__main__':
    ny, nz = 76, 13; H = 14.; WID = 90.; Y, Z = np.meshgrid(np.linspace(-WID / 2, WID / 2, ny), np.linspace(.4, H, nz), indexing='ij'); X = np.stack([0 * Y, Y, Z], -1).reshape(-1, 3); I = np.arange(ny * nz).reshape(ny, nz); h1 = np.stack([I[:-1].ravel(), I[1:].ravel()], 1); h2 = np.stack([I[:, :-1].ravel(), I[:, 1:].ravel()], 1); E = np.concatenate([h1, h2]); L0 = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); KH = float(sys.argv[1]) if len(sys.argv) > 1 else 1.05e6; k = np.r_[np.full(len(h1), KH), np.full(len(h2), KH * .7)]; pin = np.zeros(len(X), bool); pin[I[[0, -1]]] = True; V = np.zeros_like(X); tr = np.array([-28., 100 / 3.6, 0.]); m = 130.; ns = 120; dt = 1 / 30 / ns; O, T = [], []; held = np.zeros(len(X), bool)
    for f in range(int(34 * 30)): O.append(X.astype('f4')); T.append(tr.copy()); go(X, V, pin, E, L0, k, m, 900., ns, dt, tr, TM, held)
    T = np.array(T); i = T[:, 0].argmax(); print('rope springs', KH, 'stopped after', (i / 30 - 28 / 27.8).round(1), 's,', T[i, 0].round(0), 'm past the towers; max push', (T[:, 2].max() / 1e6).round(0), 'MN; goes back at', (T[-1, 1] * 3.6).round(1), 'km/h; ropes stretched at most', (max(np.linalg.norm(o[E[:, 0]] - o[E[:, 1]], axis=1).__truediv__(L0).max() for o in O[::15])).round(1), 'x'); np.savez('out/tn/net.npz', X=np.array(O), TR=T[:, :2], F=T[:, 2], fps=30, E=E, I=I, pin=pin, meta=np.array({}, object))
