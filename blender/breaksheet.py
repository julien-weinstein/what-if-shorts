# Buildings as thin stiff sheets that water can push, bend, snap and carry away (two-way: the water loses the momentum the sheet gains).  Used by balloon_sim.py.
import numpy as np, math
from numba import njit
from scipy.spatial import Delaunay, cKDTree
from water import samp, fm
def panel(o, u, v, h, g, jit=(.3, .3)):      # rectangle o + a u + b v as irregular triangles
    o, u, v = map(lambda a: np.array(a, float), (o, u, v)); a, b = np.linalg.norm(u), np.linalg.norm(v); na, nb = max(1, round(a / h)), max(1, round(b / h)); i, j = np.meshgrid(np.arange(na + 1), np.arange(nb + 1), indexing='ij'); q = np.stack([i / na * a, j / nb * b], -1).astype(float); q[1:-1, 1:-1] += g.uniform(-1, 1, (max(na - 1, 0), max(nb - 1, 0), 2)) * jit * [a / na, b / nb]; q = q.reshape(-1, 2)
    if na == 1 or nb == 1: I = np.arange((na + 1) * (nb + 1)).reshape(na + 1, nb + 1); t = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])
    else: t = Delaunay(q + g.normal(0, 1e-7 * h, q.shape)).simplices; e1, e2 = q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]; t = t[np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) > .04 * a / na * b / nb]
    return o + q[:, :1] * u / a + q[:, 1:] * v / b, t
def assemble(parts, tol):      # parts = [(points, triangles, kind)] -> welded where points coincide
    P = np.concatenate([p for p, _, _ in parts]); n = np.cumsum([0] + [len(p) for p, _, _ in parts]); F = np.concatenate([t + k for (_, t, _), k in zip(parts, n)]); K = np.concatenate([np.full(len(t), k) for _, t, k in parts]); w = np.arange(len(P)); pr = cKDTree(P).query_pairs(tol, output_type='ndarray')
    for a, b in pr[np.lexsort((pr[:, 1], pr[:, 0]))]: w[b] = w[a]
    u, m = np.unique(w, return_inverse=True); T = m.reshape(-1)[F]; ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); return P[u], T[ok], K[ok]
class Sheets:
    """Walls cut in advance into jagged pieces (a few triangles each).  Pieces are stiff, bend a little for good, and hang together by joints that snap when pulled or bent too far."""
    def __init__(s, P, T, K, ma, CY, bend, avg=5., seed=0):      # ma kg/m2, CY = strength per metre / ma, bend = how far a joint bends before it snaps; per kind (dict) or numbers; avg = triangles per piece
        import heapq; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        g = np.random.default_rng(seed); nT = len(T); q = lambda v: np.array([v[k] for k in K], float) if isinstance(v, dict) else np.full(nT, float(v)); ma, CY, bend = q(ma), q(CY), q(bend); e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); f = np.tile(np.arange(nT), 3); ky = e[:, 0] * len(P) + e[:, 1]; o = np.lexsort((f, ky)); ky, f, e = ky[o], f[o], e[o]; m = np.flatnonzero(ky[1:] == ky[:-1]); JT = np.stack([f[m], f[m + 1]], 1); JE = e[m]      # triangles that share an edge
        nrm = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ar = np.linalg.norm(nrm, axis=1); nrm /= ar[:, None] + 1e-12; ar /= 2; flat = (np.abs((nrm[JT[:, 0]] * nrm[JT[:, 1]]).sum(1)) > .97) & (K[JT[:, 0]] == K[JT[:, 1]]); nb = [[] for _ in range(nT)]
        for (a, b), c in zip(JT[flat], g.uniform(.4, 1.6, flat.sum())): nb[a].append((b, c)); nb[b].append((a, c))
        sh = np.full(nT, -1); hp = [(g.uniform(0, 1.2), int(a), n) for n, a in enumerate(g.choice(nT, max(1, int(nT / avg)), False))]; heapq.heapify(hp); n = len(hp)
        while True:
            while hp:
                d, a, c = heapq.heappop(hp)
                if sh[a] >= 0: continue
                sh[a] = c; [heapq.heappush(hp, (d + w, b, c)) for b, w in nb[a] if sh[b] < 0]
            r = np.flatnonzero(sh < 0)
            if not len(r): break
            hp = [(0., int(r[0]), n)]; n += 1
        ky, inv = np.unique(np.repeat(sh, 3).astype('i8') * len(P) + T.reshape(-1), return_inverse=True); old = ky % len(P); s.T = inv.reshape(-1, 3); s.K = K; s.sh = sh; T_ = s.T; s.old = old; s.X0 = P[old]; s.X = s.X0.copy(); s.V = np.zeros_like(s.X); N = len(old); s.m = sum(np.bincount(T_[:, a], ar * ma / 3, N) for a in range(3)) + 1e-9
        s.nc, co = connected_components(coo_matrix((np.ones(3 * nT), (T[:, [0, 1, 2]].T.reshape(-1), T[:, [1, 2, 0]].T.reshape(-1))), (len(P), len(P))), False); s.co = co[old]; look = {}
        def at(t, v): c = T_[t]; return c[np.arange(len(t)), (T[t] == v[:, None]).argmax(1)]      # the copy of point v that belongs to triangle t
        def opp(t, e): return T_[t][np.arange(len(t)), ((T[t] != e[:, :1]) & (T[t] != e[:, 1:])).argmax(1)]
        cut = sh[JT[:, 0]] != sh[JT[:, 1]]; c, E_ = JT[cut], JE[cut]; s.J = np.stack([at(c[:, 0], E_[:, 0]), at(c[:, 1], E_[:, 0]), at(c[:, 0], E_[:, 1]), at(c[:, 1], E_[:, 1]), opp(c[:, 0], E_), opp(c[:, 1], E_)], 1); g.shuffle(per := np.arange(len(c))); s.J = s.J[per]; c, E_ = c[per], E_[per]; s.JL = np.linalg.norm(s.X0[s.J[:, 4]] - s.X0[s.J[:, 5]], axis=1) + 1e-9; le = np.linalg.norm(P[E_[:, 0]] - P[E_[:, 1]], axis=1); s.JF = (CY * ma)[c[:, 0]] * le / 2 * np.exp(.4 * g.normal(0, 1, len(c))); s.JB = bend[c[:, 0]] * np.exp(.4 * g.normal(0, 1, len(c))); s.jo = np.ones(len(c), bool); s.le = le
        c, E_ = JT[~cut], JE[~cut]; s.BP = np.stack([opp(c[:, 0], E_), opp(c[:, 1], E_)], 1); s.BC = CY[c[:, 0]]; r = s.BP[:, 0] != s.BP[:, 1]; s.BP, s.BC = s.BP[r], s.BC[r]; s.LB = np.linalg.norm(s.X0[s.BP[:, 0]] - s.X0[s.BP[:, 1]], axis=1); s.L0B = s.LB.copy(); e = np.unique(np.sort(np.concatenate([T_[:, [0, 1]], T_[:, [1, 2]], T_[:, [2, 0]]]), 1), axis=0); g.shuffle(e); s.E = e; s.L = np.linalg.norm(s.X0[e[:, 0]] - s.X0[e[:, 1]], axis=1); s.ok = np.ones(nT, bool); s.act = np.zeros(N, bool); s.t = 0.; s.rel = .3; s.hit = np.full(s.nc, 1e9); print('pieces', n, 'joints', len(s.J), flush=True)
    def free(s, dt):      # a building stands still until it is touched; soon after, everything in it is free to fall
        s.t += dt; c = np.unique(s.co[s.act]); s.hit[c] = np.minimum(s.hit[c], s.t); s.act |= s.t > s.hit[s.co] + s.rel
    def step(s, w, dt, ns): s.free(dt); couple(s.X, s.V, s.act, s.m, s.T, s.ok, w.U, w.M, w.cnt, w.lo, w.h, 1000. * w.h ** 3 / 8, dt); move(s.X, s.V, s.X0, s.act, s.m, s.E, s.L, s.BP, s.LB, s.L0B, s.BC, s.J, s.JL, s.JF, s.JB, s.jo, s.le, dt / ns, ns, .25 * s.L.mean())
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
        if cnt[i, j, k] == 0 or (not act[v] and cnt[i, j, k] + cnt[i, j, k + 1] < 7): continue      # a stray drop does not knock a building over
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
def link(X, act, m, a, b, L):      # pull two points to distance L, sharing the move by their masses
    wa, wb = (1 / m[a] if act[a] else 0.), (1 / m[b] if act[b] else 0.)
    if wa + wb == 0: return
    d0, d1, d2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-12; k = (l - L) / l / (wa + wb); X[a, 0] += k * d0 * wa; X[a, 1] += k * d1 * wa; X[a, 2] += k * d2 * wa; X[b, 0] -= k * d0 * wb; X[b, 1] -= k * d1 * wb; X[b, 2] -= k * d2 * wb
@njit(**fm)
def dist(X, a, b): return math.sqrt((X[a, 0] - X[b, 0]) ** 2 + (X[a, 1] - X[b, 1]) ** 2 + (X[a, 2] - X[b, 2]) ** 2)
@njit(**fm)
def move(X, V, X0, act, m, E, L, BP, LB, L0B, BC, J, JL, JF, JB, jo, le, dt, ns, wake, fold=.82):      # fold = how far a piece may crumple (1 = flat, .3 = sheet metal folded over)
    n = len(X); Y = np.empty_like(X)
    for s in range(ns):
        for i in range(n):
            if act[i]: V[i, 2] -= 9.81 * dt
            for c in range(3): Y[i, c] = X[i, c]; X[i, c] += (V[i, c] * dt if act[i] else 0.)
        for q in range(len(J)):
            if not jo[q]: continue
            a, b, c, d, o1, o2 = J[q]
            if not (act[a] or act[b] or act[c] or act[d]): continue
            s1, s2 = dist(X, a, b), dist(X, c, d); wa = (1 / m[a] if act[a] else 0.) + (1 / m[b] if act[b] else 0.) + 1e-12; wc = (1 / m[c] if act[c] else 0.) + (1 / m[d] if act[d] else 0.) + 1e-12
            if s1 > JF[q] * wa * dt * dt or s2 > JF[q] * wc * dt * dt or max(s1, s2) > .06 * le[q] or abs(dist(X, o1, o2) / JL[q] - 1) > JB[q]: jo[q] = False; continue
            link(X, act, m, a, b, 0.); link(X, act, m, c, d, 0.); l = dist(X, o1, o2); link(X, act, m, o1, o2, l + .5 * (JL[q] - l))
        for r in range(2):
            for e in range(len(E)):
                a, b = E[e]
                if act[a] or act[b]: link(X, act, m, a, b, L[e])
        for e in range(len(BP)):      # pieces bend, and stay bent
            a, b = BP[e]
            if not (act[a] or act[b]): continue
            l = dist(X, a, b); cm = 2 * BC[e] * dt * dt / L0B[e]
            if abs(l - LB[e]) > cm: LB[e] = max(fold * L0B[e], min(1.02 * L0B[e], l + (cm if LB[e] > l else -cm)))
            link(X, act, m, a, b, LB[e])
        for i in range(n):
            if not act[i]: continue
            if X[i, 2] < .02: X[i, 2] = .02; X[i, 0] = Y[i, 0] + (X[i, 0] - Y[i, 0]) * .8; X[i, 1] = Y[i, 1] + (X[i, 1] - Y[i, 1]) * .8
            for c in range(3): V[i, c] = (X[i, c] - Y[i, c]) / dt
    for q in range(len(J)):      # what still stands gives way when the piece next to it has been shoved aside
        for z in range(2):
            a, b = J[q, 2 * z], J[q, 2 * z + 1]
            if act[a] != act[b]:
                u = a if act[a] else b
                if (X[u, 0] - X0[u, 0]) ** 2 + (X[u, 1] - X0[u, 1]) ** 2 + (X[u, 2] - X0[u, 2]) ** 2 > wake * wake: act[a] = act[b] = True
    for e in range(len(E)):      # a piece moves as a whole
        a, b = E[e]
        if act[a] != act[b]: act[a] = act[b] = True
