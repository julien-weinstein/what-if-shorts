# Buildings as thin stiff sheets that water can push, bend, snap and carry away (two-way: the water loses the momentum the sheet gains).  Used by balloon_sim.py.
import numpy as np, math
from numba import njit
from scipy.spatial import Delaunay, cKDTree
from water import samp, fm
def panel(o, u, v, h, g):      # rectangle o + a u + b v as irregular triangles
    o, u, v = map(lambda a: np.array(a, float), (o, u, v)); a, b = np.linalg.norm(u), np.linalg.norm(v); na, nb = max(1, round(a / h)), max(1, round(b / h)); i, j = np.meshgrid(np.arange(na + 1), np.arange(nb + 1), indexing='ij'); q = np.stack([i / na * a, j / nb * b], -1).astype(float); q[1:-1, 1:-1] += g.uniform(-.3, .3, (max(na - 1, 0), max(nb - 1, 0), 2)) * [a / na, b / nb]; q = q.reshape(-1, 2)
    if na == 1 or nb == 1: I = np.arange((na + 1) * (nb + 1)).reshape(na + 1, nb + 1); t = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])
    else: t = Delaunay(q + g.normal(0, 1e-7 * h, q.shape)).simplices; e1, e2 = q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]; t = t[np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) > .04 * a / na * b / nb]
    return o + q[:, :1] * u / a + q[:, 1:] * v / b, t
def assemble(parts, tol):      # parts = [(points, triangles, kind)] -> welded where points coincide
    P = np.concatenate([p for p, _, _ in parts]); n = np.cumsum([0] + [len(p) for p, _, _ in parts]); F = np.concatenate([t + k for (_, t, _), k in zip(parts, n)]); K = np.concatenate([np.full(len(t), k) for _, t, k in parts]); w = np.arange(len(P)); pr = cKDTree(P).query_pairs(tol, output_type='ndarray')
    for a, b in pr[np.lexsort((pr[:, 1], pr[:, 0]))]: w[b] = w[a]
    u, m = np.unique(w, return_inverse=True); T = m.reshape(-1)[F]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); return P[u], T[ok], K[ok]
class Sheets:
    def __init__(s, P, T, K, ma, CY, rip, seed=0):      # ma kg/m2, CY = strength per metre / ma, rip = plastic stretch at which it snaps; the last three per kind (dict) or numbers
        g = np.random.default_rng(seed); s.X0 = P.copy(); s.X = P.copy(); s.V = np.zeros_like(P); s.T = T; s.K = K; e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); s.E, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(-1); f = np.tile(np.arange(len(T)), 3); op = np.concatenate([T[:, 2], T[:, 0], T[:, 1]]); o = np.argsort(inv, kind='stable'); st = np.searchsorted(inv[o], np.arange(len(s.E))); ct = np.bincount(inv); s.EF = np.stack([f[o][st], np.where(ct > 1, f[o][np.minimum(st + 1, len(o) - 1)], -1)], 1); B = np.stack([op[o][st], op[o][np.minimum(st + 1, len(o) - 1)], np.arange(len(s.E))], 1)[ct == 2]; s.BP = B[B[:, 0] != B[:, 1]]
        g.shuffle(s.BP); q = lambda v: np.array([v[k] for k in K], float) if isinstance(v, dict) else np.full(len(T), float(v)); ar = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1) / 2; s.m = sum(np.bincount(T[:, a], ar * q(ma) / 3, len(P)) for a in range(3)) + 1e-9; s.L = np.linalg.norm(P[s.E[:, 0]] - P[s.E[:, 1]], axis=1); s.e0 = s.L.copy(); s.LB = np.linalg.norm(P[s.BP[:, 0]] - P[s.BP[:, 1]], axis=1); s.CY = q(CY)[s.EF[:, 0]]; s.eb = q(rip)[s.EF[:, 0]] * np.exp(.45 * g.normal(0, 1, len(s.E))); s.ps = np.zeros(len(s.E)); s.ok = np.ones(len(T), bool); s.eo = np.ones(len(s.E), bool); s.act = np.zeros(len(P), bool); s.t = 0.; s.rel = .3; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; s.nc, s.co = connected_components(coo_matrix((np.ones(len(s.E)), (s.E[:, 0], s.E[:, 1])), (len(P), len(P))), False); s.hit = np.full(s.nc, 1e9)
    def free(s, dt):      # a building stands still until it is touched; soon after, everything in it is free to fall
        s.t += dt; c = np.unique(s.co[s.act]); s.hit[c] = np.minimum(s.hit[c], s.t); s.act |= s.t > s.hit[s.co] + s.rel
    def step(s, w, dt, ns): s.free(dt); couple(s.X, s.V, s.act, s.m, s.T, s.ok, w.U, w.M, w.cnt, w.lo, w.h, 1000. * w.h ** 3 / 8, dt); move(s.X, s.V, s.X0, s.act, s.E, s.EF, s.eo, s.L, s.e0, s.eb, s.ps, s.CY, s.BP, s.LB, s.ok, dt / ns, ns, .3 * s.e0.mean())
@njit(**fm)
def couple(X, V, act, m, T, ok, U, M, cnt, lo, h, pm, dt):
    n = len(X); N = np.zeros((n, 3)); w = np.zeros(3)
    for f in range(len(T)):
        if ok[f]:
            a, b, c = T[f]; p0, p1, p2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; q0, q1, q2 = X[c, 0] - X[a, 0], X[c, 1] - X[a, 1], X[c, 2] - X[a, 2]; n0, n1, n2 = p1 * q2 - p2 * q1, p2 * q0 - p0 * q2, p0 * q1 - p1 * q0
            for v in (a, b, c):
                s = 1. if N[v, 0] * n0 + N[v, 1] * n1 + N[v, 2] * n2 >= 0 else -1.; N[v, 0] += s * n0; N[v, 1] += s * n1; N[v, 2] += s * n2
    for v in range(n):
        i, j, k = int((X[v, 0] - lo[0]) / h), int((X[v, 1] - lo[1]) / h), int((X[v, 2] - lo[2]) / h)
        if i < 1 or j < 1 or k < 0 or i >= cnt.shape[0] - 1 or j >= cnt.shape[1] - 1 or k >= cnt.shape[2] - 1: continue
        if cnt[i, j, k] == 0: continue
        if samp(U, M, lo, h, X[v, 0], X[v, 1], X[v, 2], w) < .4: continue
        act[v] = True; l = math.sqrt(N[v, 0] ** 2 + N[v, 1] ** 2 + N[v, 2] ** 2); fill = min(1., cnt[i, j, k] / 8.)
        ar = l / 6; mw = 1000. * ar * 2 * h * fill      # the water within a cell on each side of this bit of sheet
        for c in range(3): V[v, c] += (w[c] - V[v, c]) * min(1., .8 * dt / h * math.sqrt((w[0] - V[v, 0]) ** 2 + (w[1] - V[v, 1]) ** 2 + (w[2] - V[v, 2]) ** 2) * mw / (mw + m[v]))      # dragged along
        if l > 0:
            n0, n1, n2 = N[v] / l; dv = (w[0] - V[v, 0]) * n0 + (w[1] - V[v, 1]) * n1 + (w[2] - V[v, 2]) * n2; J = dv * mw * m[v] / (mw + m[v]); V[v, 0] += J / m[v] * n0; V[v, 1] += J / m[v] * n1; V[v, 2] += J / m[v] * n2
            for a in range(3):      # the same push back on the water, over the faces around
                x, y, z = (X[v, 0] - lo[0]) / h - (0. if a == 0 else .5), (X[v, 1] - lo[1]) / h - (0. if a == 1 else .5), (X[v, 2] - lo[2]) / h - (0. if a == 2 else .5); i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); s = 0.; na = (n0, n1, n2)[a]
                if i < 1 or j < 1 or i + 2 >= U.shape[1] or j + 2 >= U.shape[2] or k + 2 >= U.shape[3]: continue
                for ps in range(2):
                    for di in range(2):
                        for dj in range(2):
                            for dk in range(2):
                                kk = max(0, k + dk); mm = M[a, i + di, j + dj, kk]
                                if ps == 0: s += mm * pm
                                elif mm > 0: U[a, i + di, j + dj, kk] -= max(-1., min(1., J * na / (max(s, mw) + 1e-9) / (abs(dv) + 1e-9))) * abs(dv)
@njit(**fm)
def move(X, V, X0, act, E, EF, eo, L, e0, eb, ps, CY, BP, LB, ok, dt, ns, wake):
    n = len(X); Y = np.empty_like(X)
    for s in range(ns):
        for i in range(n):
            if act[i]: V[i, 2] -= 9.81 * dt
            for c in range(3): Y[i, c] = X[i, c]; X[i, c] += (V[i, c] * dt if act[i] else 0.)
        for e in range(len(E)):
            if not eo[e]: continue
            a, b = E[e]
            if not (act[a] or act[b]): continue
            wa, wb = (1. if act[a] else 0.), (1. if act[b] else 0.); d0, d1, d2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-9; cm = CY[e] * dt * dt / e0[e]
            if l - L[e] > 2 * cm: L[e] = l - 2 * cm; ps[e] = max(ps[e], L[e] / e0[e] - 1)
            elif L[e] - l > 2 * cm: L[e] = max(l + 2 * cm, .4 * e0[e]); ps[e] = max(ps[e], .35 * (1 - L[e] / e0[e]))
            if ps[e] > eb[e]:      # snapped: one of the two triangles goes to splinters, the other stays
                eo[e] = False; f, g_ = EF[e]
                if g_ < 0 or (e * 7919) % 100 < 65: ok[f] = False
                elif g_ >= 0: ok[g_] = False
                continue
            k = (l - L[e]) / l / (wa + wb); X[a, 0] += k * d0 * wa; X[a, 1] += k * d1 * wa; X[a, 2] += k * d2 * wa; X[b, 0] -= k * d0 * wb; X[b, 1] -= k * d1 * wb; X[b, 2] -= k * d2 * wb
        for e in range(len(BP)):
            a, b, m = BP[e]
            if not eo[m] or not ok[EF[m, 0]] or not ok[EF[m, 1]] or not (act[a] or act[b]): continue
            wa, wb = (1. if act[a] else 0.), (1. if act[b] else 0.); d0, d1, d2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-9; cm = .4 * CY[m] * dt * dt / LB[e]
            if l - LB[e] > 2 * cm: LB[e] = l - 2 * cm
            elif LB[e] - l > 2 * cm: LB[e] = max(l + 2 * cm, .1 * e0[m]); ps[m] += .5 * max(0., 1 - LB[e] / l) * dt * 30
            k = .7 * (l - LB[e]) / l / (wa + wb); X[a, 0] += k * d0 * wa; X[a, 1] += k * d1 * wa; X[a, 2] += k * d2 * wa; X[b, 0] -= k * d0 * wb; X[b, 1] -= k * d1 * wb; X[b, 2] -= k * d2 * wb
        for i in range(n):
            if not act[i]: continue
            if X[i, 2] < .02: X[i, 2] = .02; X[i, 0] = Y[i, 0] + (X[i, 0] - Y[i, 0]) * .8; X[i, 1] = Y[i, 1] + (X[i, 1] - Y[i, 1]) * .8
            for c in range(3): V[i, c] = (X[i, c] - Y[i, c]) / dt
    for e in range(len(E)):      # what is still standing gives way when its neighbour has been shoved aside
        a, b = E[e]
        if eo[e] and act[a] != act[b]:
            q = a if act[a] else b
            if (X[q, 0] - X0[q, 0]) ** 2 + (X[q, 1] - X0[q, 1]) ** 2 + (X[q, 2] - X0[q, 2]) ** 2 > wake * wake: act[a] = act[b] = True
