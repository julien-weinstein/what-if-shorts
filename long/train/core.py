# Things in the way of a 10,000 t train: points joined by links that stretch, stay bent and snap, that pile up on each other and take momentum from the train.
# x = along the track (the train comes from -x), y = across, z up, SI units.  The train itself cannot break or leave the rails (the film says so).
import sys, os, math, time; R_ = '/home/user/what-if-shorts/'; os.chdir(R_); sys.path[:0] = [R_ + 'blender', R_ + 'long/train']
import numpy as np; from numba import njit
from breaksheet import Sheets, panel, assemble
FM_ = dict(cache=True, fastmath=True); TM = 1.0e7; TL = 1500.; HW = 1.62; ZT = 4.75; ZB = .28     # train: mass, length, half width, roof, underside
@njit(**FM_)
def nose(y, z):      # how far behind the very front the train's skin is at this height and side: low nose, windscreen set back
    a = abs(y) / HW; d = .55 * a ** 4
    if z > 2.55: d += 1.25 + .45 * min(1., (z - 2.55) / 2.2)
    elif z > 2.2: d += 1.25 * (z - 2.2) / .35
    return d
@njit(**FM_)
def pairs(X, r, grp, on, cell, out):      # neighbours that may touch soon (different things only)
    n = len(X); H = 1 << 19; head = np.full(H, -1, np.int32); nxt = np.full(n, -1, np.int32); k = 0
    for i in range(n):
        if r[i] <= 0 or not on[i]: continue
        a, b, c = int(math.floor(X[i, 0] / cell)), int(math.floor(X[i, 1] / cell)), int(math.floor(X[i, 2] / cell))
        for da in range(-1, 2):
            for db in range(-1, 2):
                for dc in range(-1, 2):
                    h = ((a + da) * 73856093 ^ (b + db) * 19349663 ^ (c + dc) * 83492791) & (H - 1); j = head[h]
                    while j >= 0:
                        if grp[i] != grp[j]:
                            d = (X[i, 0] - X[j, 0]) ** 2 + (X[i, 1] - X[j, 1]) ** 2 + (X[i, 2] - X[j, 2]) ** 2
                            if d < cell * cell and k < len(out): out[k, 0] = i; out[k, 1] = j; k += 1
                        j = nxt[j]
        h = (a * 73856093 ^ b * 19349663 ^ c * 83492791) & (H - 1); nxt[i] = head[h]; head[h] = i
    return k
@njit(**FM_)
def lk(X, w, a, b, L, al):      # pull two points towards distance L; returns the needed correction
    s = w[a] + w[b]
    if s == 0: return 0.
    d0, d1, d2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-12; k = (l - L) / l / (s + al); u, v = k * w[a], k * w[b]; X[a, 0] += u * d0; X[a, 1] += u * d1; X[a, 2] += u * d2; X[b, 0] -= v * d0; X[b, 1] -= v * d1; X[b, 2] -= v * d2; return l
@njit(**FM_)
def ds(X, a, b): return math.sqrt((X[a, 0] - X[b, 0]) ** 2 + (X[a, 1] - X[b, 1]) ** 2 + (X[a, 2] - X[b, 2]) ** 2)
@njit(**FM_)
def run(X, V, X0, m, act, r, E, L, L0, F, lo, hi, al, ok, J, JL, JF, JB, jo, le, PR, np_, tr, dt, ns, it, wake, mu, bo, tmu, rest, cap, deep, ground=True):
    # E links: L rest now, L0 at first, F yield force, lo crush limit, hi snap limit, al give (0 = stiff).  J: seams of pre-cut sheets.  tr = [front, speed, mass, push, moving?]
    n = len(X); Y = np.empty_like(X); w = np.empty(n); idt = 1 / dt
    for s in range(ns):
        for i in range(n):
            w[i] = 1 / m[i] if act[i] else 0.
            if act[i]: V[i, 2] -= 9.81 * dt
            for c in range(3): Y[i, c] = X[i, c]; X[i, c] += V[i, c] * dt if act[i] else 0.
        tr[0] += tr[1] * dt; tr[1] += tr[3] / tr[2] * dt
        for q in range(len(J)):
            if not jo[q]: continue
            a, b, c, d, o1, o2 = J[q]
            if w[a] + w[b] + w[c] + w[d] == 0: continue
            s1, s2 = ds(X, a, b), ds(X, c, d)
            if s1 > JF[q] * (w[a] + w[b] + 1e-12) * dt * dt or s2 > JF[q] * (w[c] + w[d] + 1e-12) * dt * dt or max(s1, s2) > .08 * le[q] or abs(ds(X, o1, o2) / JL[q] - 1) > JB[q]: jo[q] = False; continue
            lk(X, w, a, b, 0., 0.); lk(X, w, c, d, 0., 0.); l = ds(X, o1, o2); lk(X, w, o1, o2, l + .5 * (JL[q] - l), 0.)
        for z in range(it):
            for e in range(len(E)):
                if not ok[e]: continue
                a, b = E[e]; sw = w[a] + w[b]
                if sw == 0: continue
                l = ds(X, a, b)
                if z == 0:
                    if al[e] > 0:
                        if l > hi[e] * L0[e]: ok[e] = False; continue
                    else:
                        cm = F[e] * sw * dt * dt
                        if abs(l - L[e]) > cm:
                            L[e] = max(lo[e] * L0[e], l + (cm if L[e] > l else -cm))
                            if L[e] > hi[e] * L0[e]: ok[e] = False; continue
                if al[e] > 0 and l < lo[e] * L[e]: lk(X, w, a, b, lo[e] * L[e], 0.)      # jelly gives way, but keeps its volume
                else: lk(X, w, a, b, L[e], al[e] * idt * idt)
        for p in range(np_):
            i, j = PR[p]; R = min(r[i] + r[j], ds(X0, i, j)); d0, d1, d2 = X[j, 0] - X[i, 0], X[j, 1] - X[i, 1], X[j, 2] - X[i, 2]; q = d0 * d0 + d1 * d1 + d2 * d2; sw = w[i] + w[j]
            if q >= R * R:
                continue
            if sw == 0:      # something still standing is touched: it wakes up
                continue
            if w[i] == 0: act[i] = True
            if w[j] == 0: act[j] = True
            l = math.sqrt(q) + 1e-9; k = min(R - l, 3. * R * idt * 0 + .25 * R) / l / sw * .6; X[i, 0] -= k * w[i] * d0; X[i, 1] -= k * w[i] * d1; X[i, 2] -= k * w[i] * d2; X[j, 0] += k * w[j] * d0; X[j, 1] += k * w[j] * d1; X[j, 2] += k * w[j] * d2
            for c in range(3):      # rubbing: part of the sideways slip is shared
                u = ((X[j, c] - Y[j, c]) - (X[i, c] - Y[i, c])) * mu / sw; X[i, c] += u * w[i]; X[j, c] -= u * w[j]
        P = 0.
        if tr[4] > 0:
            f = tr[0]; vd = tr[1] * dt
            for i in range(n):
                x, y, z = X[i]; h = HW + r[i] * .5
                if x > f + r[i] * .5 or x < f - TL or y > h or y < -h or z > ZT + r[i] * .5 or z < ZB: continue
                act[i] = True; q = nose(min(HW, abs(y)), z) if z < ZT else 1.7; dx = f - q + r[i] * .5 - x
                if dx <= 0: continue
                dy = h - abs(y); dz = ZT + r[i] * .5 - z; db = z - ZB; mv = .35 * abs(vd) + 1e-4
                p0, p1, p2 = X[i, 0], X[i, 1], X[i, 2]
                if dx < dy + .5 * vd and dx < dz + .5 * vd or dx < deep * abs(vd): X[i, 0] += min(dx, .55 * deep * abs(vd) + .001)
                elif db < dy and db < dz: X[i, 2] -= min(db, mv)
                elif dy < dz: dy = min(dy, mv); X[i, 1] += dy if y > 0 else -dy
                else: X[i, 2] += min(dz, mv)
                nn = abs(X[i, 0] - p0) + abs(X[i, 1] - p1) + abs(X[i, 2] - p2); fx = p0 == X[i, 0]; u0 = (vd - (X[i, 0] - Y[i, 0])) if fx else 0.; u1 = -(X[i, 1] - Y[i, 1]) if p1 == X[i, 1] else 0.; u2 = -(X[i, 2] - Y[i, 2]) if p2 == X[i, 2] else 0.; ul = math.sqrt(u0 * u0 + u1 * u1 + u2 * u2) + 1e-12; g = min(1., tmu * nn / ul); X[i, 0] += g * u0; X[i, 1] += g * u1; X[i, 2] += g * u2
                P += m[i] * (X[i, 0] - p0) * idt      # exactly what the train gave
        if ground:
            for i in range(n):
                if act[i] and X[i, 2] < rest[i]:
                    dn = rest[i] - X[i, 2]; X[i, 2] = rest[i]; vx, vy = X[i, 0] - Y[i, 0], X[i, 1] - Y[i, 1]; t = math.sqrt(vx * vx + vy * vy) + 1e-12; k = min(1., bo * (dn + 9.81 * dt * dt) / t); X[i, 0] -= vx * k; X[i, 1] -= vy * k
        for i in range(n):
            if act[i]:
                for c in range(3): V[i, c] = (X[i, c] - Y[i, c]) * idt
                q = math.sqrt(V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2)
                if q > cap:
                    tr[5] += m[i]
                    for c in range(3): V[i, c] *= cap / q
        tr[1] -= P / tr[2] if tr[4] > 0 else 0.
    for q in range(len(J)):
        for z in range(2):
            a, b = J[q, 2 * z], J[q, 2 * z + 1]
            if act[a] != act[b]:
                u = a if act[a] else b
                if (X[u, 0] - X0[u, 0]) ** 2 + (X[u, 1] - X0[u, 1]) ** 2 + (X[u, 2] - X0[u, 2]) ** 2 > wake * wake: act[a] = act[b] = True
    for e in range(len(E)):
        a, b = E[e]
        if act[a] != act[b]: act[a] = act[b] = True
class World:
    """Collects sheets, lattices and lumps, then runs them against the train."""
    def __init__(s, wake=.15): s.P = []; s.n = 0; s.g = 0; s.K = {k: [] for k in ('X', 'V', 'm', 'r', 'grp', 'act', 'co', 'E', 'L', 'F', 'lo', 'hi', 'al', 'J', 'JL', 'JF', 'JB', 'le')}; s.wake = wake; s.nc = 0; s.meta = {}
    def add(s, X, m, r, grp=None, awake=False, co=None, V=0., E=np.zeros((0, 2), int), F=0., lo=.3, hi=1.6, al=0., J=None):
        n = len(X); K = s.K; K['X'].append(X); K['V'].append(np.zeros((n, 3)) + V); K['m'].append(np.zeros(n) + m); K['r'].append(np.zeros(n) + r); K['grp'].append(np.full(n, s.g) if grp is None else grp + s.g); s.g = K['grp'][-1].max() + 1; K['act'].append(np.full(n, awake)); K['co'].append((np.zeros(n, int) if co is None else co) + s.nc); s.nc = K['co'][-1].max() + 1; k = len(E); K['E'].append(E + s.n); K['L'].append(np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1) + 1e-9)
        for a, v in zip(('F', 'lo', 'hi', 'al'), (F, lo, hi, al)): K[a].append(np.zeros(k) + v)
        if J: K['J'].append(J[0] + s.n); [K[a].append(v) for a, v in zip(('JL', 'JF', 'JB', 'le'), J[1:])]
        i = slice(s.n, s.n + n); s.n += n; return i
    def sheets(s, S, r, name, fold=.3, awake=False):      # a breaksheet.Sheets object
        E = np.concatenate([S.E, S.BP]); k = len(S.E); m = S.m; F = np.concatenate([np.full(k, 1e12), S.BC * (m[S.BP[:, 0]] + m[S.BP[:, 1]]) / 2]); lo = np.r_[np.full(k, .999), np.full(len(S.BP), fold)]; hi = np.r_[np.full(k, 9.), np.full(len(S.BP), 9.)]; grp = np.zeros(len(S.X), int)
        for a in range(3): grp[S.T[:, a]] = S.sh
        i = s.add(S.X0, m, r, grp=np.unique(grp, return_inverse=True)[1], co=S.co, E=E, F=F, lo=lo, hi=hi, awake=awake, J=(S.J, S.JL, S.JF, S.JB, S.le)); s.meta[name] = dict(i=(i.start, i.stop), T=S.T, K=S.K, X0=S.X0); return i
    def lattice(s, c, size, n, mass, F, name=None, r=None, lo=.35, hi=1.7, al=0., yaw=0., awake=True, V=0., jit=0., rng=None):      # a solid block of n = (nx, ny, nz) points
        g = [np.linspace(-.5, .5, k) * q for k, q in zip(n, size)]; I = np.arange(np.prod(n)).reshape(n); X = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3); E = []
        for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1), (1, 1, 1), (1, -1, 1), (1, 1, -1), (1, -1, -1)):
            a = I[tuple(slice(max(0, -q), k - max(0, q)) for q, k in zip(d, n))]; b = I[tuple(slice(max(0, q), k - max(0, -q)) for q, k in zip(d, n))]; E.append(np.stack([a.ravel(), b.ravel()], 1))
        E = np.concatenate(E); (rng or np.random.default_rng(0)).shuffle(E); R = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]]); X = X @ R.T + c; i = s.add(X, mass / len(X), min(q / max(1, k - 1) for q, k in zip(size, n) if k > 1) * .5 if r is None else r, E=E, F=F, lo=lo, hi=hi, al=al, awake=awake, V=V)
        if name: s.meta.setdefault(name, []).append((i.start, i.stop))
        return i
    def ready(s):
        for k, v in s.K.items(): setattr(s, k, np.concatenate(v) if v else np.zeros((0, 6) if k == 'J' else 0))
        s.X = s.X.astype(float); s.J = s.J.astype('i8'); s.X0 = s.X.copy(); s.L0 = s.L.copy(); s.ok = np.ones(len(s.E), bool); s.jo = np.ones(len(s.J), bool); s.hit = np.full(s.nc, 1e9); s.rest = np.minimum(np.maximum(.03, s.r * .5), np.maximum(.03, s.X0[:, 2])); return s
    def go(s, name, T, x0, v=100 / 3.6, dt=1 / 2400, fps=60, it=1, mu=.10, bo=.55, tmu=.35, rel=.35, push=0., M=TM, moving=1., cell=None, stop=None, after=None, quiet=False, save=True, cap=None, deep=3.):
        cap = cap or 2.2 * v; s.ready(); tr = np.array([x0, v, M, push, moving, 0.]); ns = round(1 / fps / dt); dt = 1 / fps / ns; PR = np.zeros((max(40 * s.n, 10), 2), 'i4'); cell = cell or 2.2 * s.r.max(); O, TR, t0 = [], [], time.time(); K = 5
        for f in range(int(T * fps) + 1):
            O.append(s.X.astype('f4')); TR.append(tr[:2].copy())
            if after: after(s, f / fps, tr)
            for a in range(0, ns, K):
                k = pairs(s.X, s.r, s.grp, s.act, cell, PR) if s.r.max() > 0 else 0; run(s.X, s.V, s.X0, s.m, s.act, s.r, s.E, s.L, s.L0, s.F, s.lo, s.hi, s.al, s.ok, s.J, s.JL, s.JF, s.JB, s.jo, s.le, PR, k, tr, dt, min(K, ns - a), it, s.wake, mu, bo, tmu, s.rest, cap, deep)
            c = np.unique(s.co[s.act]); s.hit[c] = np.minimum(s.hit[c], f / fps); s.act |= f / fps > s.hit[s.co] + rel
            if not quiet and f % (fps // 2) == 0: sp = np.linalg.norm(s.V, axis=1); print(f'{name} t {f / fps:.1f} train {tr[0]:.0f} m {tr[1] * 3.6:.2f} km/h  awake {s.act.mean():.2f} seams {s.jo.mean() if len(s.jo) else 1:.2f} links {s.ok.mean() if len(s.ok) else 1:.2f} fastest {np.percentile(sp, 99.5):.0f}/{sp.max():.0f}  touching {k}  {time.time() - t0:.0f}s', flush=True)
            if not np.isfinite(s.X).all(): raise SystemExit('blew up')
        s.TR = np.array(TR); s.O = np.array(O); print(f'== {name}: mass in the way {s.m.sum() / 1e3:.1f} t, {v * 3.6:.0f} -> {tr[1] * 3.6:.2f} km/h; momentum {(s.m * s.V[:, 0]).sum() / 1e3:.0f} + train {M * tr[1] / 1e3:.0f} of {M * v / 1e3:.0f}; speed limit touched {tr[5] / s.m.sum() / (T * fps * ns) * 100:.4f} % per step', flush=True)
        if save: np.savez(f'out/tn/{name}.npz', X=s.O, TR=s.TR, fps=fps, meta=np.array(s.meta, object), ok=s.ok, m=s.m)
        return s
