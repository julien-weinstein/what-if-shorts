"""Air as a real gas flow on the GPU (compressible Euler equations, MUSCL + HLLC, two-stage), from a breeze to hypersonic, around things that break (build.py World).
   Pressure on every solid cell's faces pushes the parts inside it: walls feel stagnation pressure, roofs and lee sides feel suction. Slow winds run at Mach 0.3 with the pressures scaled (below that, pressure coefficients hardly change).
   python wind.py sod|cube|wedge   known cases"""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp
GA = 1.4; RG = 287.; f32 = wp.float32
class U5(wp.types.vector(length=5, dtype=wp.float32)): pass
A5 = wp.array3d(dtype=U5); B3 = wp.array3d(dtype=wp.int32)
@wp.func
def prim(q: U5): r = wp.max(q[0], 1.0e-6); u = q[1] / r; v = q[2] / r; w = q[3] / r; return U5(r, u, v, w, wp.max((GA - 1.0) * (q[4] - .5 * r * (u * u + v * v + w * w)), 1.0e-4))
@wp.func
def cons(p: U5): return U5(p[0], p[0] * p[1], p[0] * p[2], p[0] * p[3], p[4] / (GA - 1.0) + .5 * p[0] * (p[1] * p[1] + p[2] * p[2] + p[3] * p[3]))
@wp.func
def mm(a: f32, b: f32):      # van Leer limiter
    if a * b <= 0.0: return 0.0
    return 2.0 * a * b / (a + b)
@wp.func
def sw(p: U5, ax: wp.int32):      # turn axes so that the face normal is first
    if ax == 0: return p
    if ax == 1: return U5(p[0], p[2], p[1], p[3], p[4])
    return U5(p[0], p[3], p[2], p[1], p[4])
@wp.func
def hllc(l: U5, r: U5):
    cl = wp.sqrt(GA * l[4] / l[0]); cr = wp.sqrt(GA * r[4] / r[0]); sl = wp.min(l[1] - cl, r[1] - cr); sr = wp.max(l[1] + cl, r[1] + cr); ql = cons(l); qr = cons(r)
    fl = U5(ql[1], ql[1] * l[1] + l[4], ql[2] * l[1], ql[3] * l[1], (ql[4] + l[4]) * l[1]); fr = U5(qr[1], qr[1] * r[1] + r[4], qr[2] * r[1], qr[3] * r[1], (qr[4] + r[4]) * r[1])
    if sl >= 0.0: return fl
    if sr <= 0.0: return fr
    if l[4] > 3.0 * r[4] or r[4] > 3.0 * l[4]: return (fl * sr - fr * sl + (qr - ql) * (sl * sr)) / (sr - sl)      # strong shocks: the calmer two-wave form, so they do not ripple
    sm = (r[4] - l[4] + ql[1] * (sl - l[1]) - qr[1] * (sr - r[1])) / (l[0] * (sl - l[1]) - r[0] * (sr - r[1]))
    if sm >= 0.0: k = l[0] * (sl - l[1]) / (sl - sm); s = U5(k, k * sm, k * l[2], k * l[3], k * (ql[4] / l[0] + (sm - l[1]) * (sm + l[4] / (l[0] * (sl - l[1]))))); return fl + (s - ql) * sl
    k = r[0] * (sr - r[1]) / (sr - sm); s = U5(k, k * sm, k * r[2], k * r[3], k * (qr[4] / r[0] + (sm - r[1]) * (sm + r[4] / (r[0] * (sr - r[1]))))); return fr + (s - qr) * sr
@wp.func
def cell(q: A5, so: B3, i: wp.int32, j: wp.int32, k: wp.int32, inf: U5, wl: wp.int32):      # state with the outer edges: wind comes in at x = 0, floor is solid, the rest is open
    if i < 0: return inf
    return prim(q[wp.min(i, q.shape[0] - 1), wp.clamp(j, 0, q.shape[1] - 1), wp.clamp(k, 0, q.shape[2] - 1)])      # a blast: the wave comes in at x = 0, every other edge lets it out

@wp.func
def sol(so: B3, i: wp.int32, j: wp.int32, k: wp.int32):
    if k < 0: return 1
    if i < 0 or j < 0 or i >= so.shape[0] or j >= so.shape[1] or k >= so.shape[2]: return 0
    return so[i, j, k]
@wp.func
def face(q: A5, so: B3, i: wp.int32, j: wp.int32, k: wp.int32, ax: wp.int32, inf: U5):      # flux through the face between this cell and the one before it
    di = int(ax == 0); dj = int(ax == 1); dk = int(ax == 2); sa = sol(so, i - di, j - dj, k - dk); sb = sol(so, i, j, k)
    if sa == 1 and sb == 1: return U5(0.0, 0.0, 0.0, 0.0, 0.0)
    b = sw(cell(q, so, i, j, k, inf, 0), ax); a = sw(cell(q, so, i - di, j - dj, k - dk, inf, 0), ax)
    if sa == 1: a = U5(b[0], -b[1], b[2], b[3], b[4]); return hllc(a, b)
    if sb == 1: b = U5(a[0], -a[1], a[2], a[3], a[4]); return hllc(a, b)
    aa = a; bb = b
    if sol(so, i - 2 * di, j - 2 * dj, k - 2 * dk) == 0: aa = sw(cell(q, so, i - 2 * di, j - 2 * dj, k - 2 * dk, inf, 0), ax)
    if sol(so, i + di, j + dj, k + dk) == 0: bb = sw(cell(q, so, i + di, j + dj, k + dk, inf, 0), ax)
    l = U5(); r = U5()
    for n in range(5): d = b[n] - a[n]; l[n] = a[n] + .5 * mm(a[n] - aa[n], d); r[n] = b[n] - .5 * mm(d, bb[n] - b[n])
    return hllc(l, r)
@wp.kernel
def stage(q0: A5, q: A5, so: B3, o: A5, c: f32, wa: f32, inf: U5):      # o = wa*q0 + (1-wa)*(q + dt*L(q)), c = dt/h
    i, j, k = wp.tid()
    if so[i, j, k] == 1: o[i, j, k] = q[i, j, k]; return
    f = U5(0.0, 0.0, 0.0, 0.0, 0.0)
    for ax in range(3): f = f + sw(face(q, so, i, j, k, ax, inf) - face(q, so, i + int(ax == 0), j + int(ax == 1), k + int(ax == 2), ax, inf), ax)
    n = q0[i, j, k] * wa + (q[i, j, k] + f * c) * (1.0 - wa); p = prim(n)
    if not (n[0] > 1.0e-3) or not wp.isfinite(n[4]): p = U5(.05, inf[1] * .5, 0.0, 0.0, inf[4] * .05)
    vm = 1.3 * inf[1] + 3.0 * wp.sqrt(GA * inf[4] / inf[0]); o[i, j, k] = cons(U5(wp.max(p[0], .01 * inf[0]), wp.clamp(p[1], -vm, vm), wp.clamp(p[2], -vm, vm), wp.clamp(p[3], -vm, vm), wp.max(p[4], .004 * inf[4])))
@wp.kernel
def fresh(so: B3, old: B3, q: A5, inf: U5):      # a cell that something has just left takes the state of its neighbours
    i, j, k = wp.tid()
    if so[i, j, k] == 0 and old[i, j, k] == 1:
        s = U5(0.0, 0.0, 0.0, 0.0, 0.0); n = 0.0
        for a in range(6):
            x = i + int(a == 0) - int(a == 1); y = j + int(a == 2) - int(a == 3); z = k + int(a == 4) - int(a == 5)
            if x >= 0 and y >= 0 and z >= 0 and x < so.shape[0] and y < so.shape[1] and z < so.shape[2]:
                if so[x, y, z] == 0 and old[x, y, z] == 0: s = s + q[x, y, z]; n = n + 1.0
        if n > 0.0: q[i, j, k] = s / n
        else: q[i, j, k] = cons(U5(inf[0], 0.0, 0.0, 0.0, inf[4]))
@wp.kernel
def mark(y: wp.array(dtype=wp.vec3), pt: wp.array(dtype=wp.int32), v: wp.array(dtype=wp.vec3), ar: wp.array(dtype=f32), lo: wp.vec3, h: f32, vm: f32, so: B3, aw: wp.array3d(dtype=f32)):
    n = wp.tid(); g = (y[n] - lo) / h; i = int(wp.floor(g[0])); j = int(wp.floor(g[1])); k = int(wp.floor(g[2]))
    if wp.length(v[pt[n]]) > vm: return
    if i >= 0 and j >= 0 and k >= 0 and i < so.shape[0] and j < so.shape[1] and k < so.shape[2]: so[i, j, k] = 1; wp.atomic_add(aw, i, j, k, ar[n])
@wp.kernel
def push(so: B3, q: A5, h: f32, scale: f32, pinf: f32, F: wp.array3d(dtype=wp.vec3)):      # what the gas does to each solid cell
    i, j, k = wp.tid(); F[i, j, k] = wp.vec3(0.0, 0.0, 0.0)
    if so[i, j, k] == 0: return
    s = wp.vec3(0.0, 0.0, 0.0)
    for a in range(6):
        d = wp.vec3(float(int(a == 0) - int(a == 1)), float(int(a == 2) - int(a == 3)), float(int(a == 4) - int(a == 5))); x = i + int(d[0]); y = j + int(d[1]); z = k + int(d[2])
        if x >= 0 and y >= 0 and z >= 0 and x < so.shape[0] and y < so.shape[1] and z < so.shape[2]:
            if so[x, y, z] == 0: a_ = prim(q[x, y, z]); un = -wp.dot(d, wp.vec3(a_[1], a_[2], a_[3])); s = s - d * (wp.max(a_[4] + a_[0] * un * (un + wp.abs(un) + wp.sqrt(GA * a_[4] / a_[0])), 0.0) - pinf)      # pressure at the wall itself (the same one the flow feels)
    F[i, j, k] = s * (h * h * scale)
@wp.kernel
def load(y: wp.array(dtype=wp.vec3), pt: wp.array(dtype=wp.int32), ar: wp.array(dtype=f32), x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), lo: wp.vec3, h: f32, vm: f32, vs: f32, rs: f32, so: B3, aw: wp.array3d(dtype=f32), F: wp.array3d(dtype=wp.vec3), q: A5, ext: wp.array(dtype=wp.vec3), etq: wp.array(dtype=wp.vec3), fl: wp.array(dtype=wp.vec3), m: wp.array(dtype=f32), ns: wp.array(dtype=f32), kd: f32):
    n = wp.tid(); g = (y[n] - lo) / h; i = int(wp.floor(g[0])); j = int(wp.floor(g[1])); k = int(wp.floor(g[2])); p = pt[n]
    if i < 0 or j < 0 or k < 0 or i >= so.shape[0] or j >= so.shape[1] or k >= so.shape[2]: return
    if so[i, j, k] == 1:
        if wp.length(v[p]) <= vm: f = F[i, j, k] * (ar[n] / wp.max(aw[i, j, k], 1.0e-6)); wp.atomic_add(ext, p, f); wp.atomic_add(etq, p, wp.cross(y[n] - x[p], f))
        return
    a = prim(q[i, j, k]); r = wp.vec3(a[1], a[2], a[3]) * vs - v[p]; f = r * wp.length(r) * (.5 * a[0] * rs * ar[n] * kd); lm = m[p] / ns[p] * wp.length(r) * 60.0; l = wp.length(f)      # loose pieces: drag in the local wind
    if l > lm: f = f * (lm / l)
    wp.atomic_add(ext, p, f); wp.atomic_add(etq, p, wp.cross(y[n] - x[p], f) * .5)
class Air:
    def __init__(S, lo, hi, h, U, T=288., p=101325., Mmin=.3, dev=None):
        S.d = dev or ('cuda:0' if wp.is_cuda_available() else 'cpu'); S.lo, S.h = np.asarray(lo, float), h; S.n = tuple(int(math.ceil((b - a) / h)) for a, b in zip(lo, hi)); c = math.sqrt(GA * RG * T); S.U = U; S.Us = max(U, Mmin * c); S.vs = U / S.Us; S.ps = S.vs ** 2; S.r0, S.p0, S.c = p / RG / T, p, c      # Us: speed used in the solver; vs, ps: back to real speeds and pressure differences
        S.inf = U5(S.r0, S.Us, 0., 0., p); z = lambda t: wp.zeros(S.n, dtype=t, device=S.d); S.q, S.q1, S.q2 = z(U5), z(U5), z(U5); S.so, S.old, S.aw, S.F = z(wp.int32), z(wp.int32), z(f32), z(wp.vec3); S.t = 0.; S.still(0.)
    def still(S, u):
        r, p = S.r0, S.p0; a = np.zeros((*S.n, 5), 'f4'); a[..., 0] = r; a[..., 1] = r * u; a[..., 4] = p / (GA - 1) + .5 * r * u * u; S.q.assign(a)
    def step(S, dt, u=None):      # dt in solver time
        inf = S.inf if u is None else U5(S.r0, float(u), 0., 0., S.p0); c = dt / S.h; wp.launch(stage, S.n, [S.q, S.q, S.so, S.q1, c, 0., inf], device=S.d); wp.launch(stage, S.n, [S.q, S.q1, S.so, S.q2, c, .5, inf], device=S.d); S.q, S.q2 = S.q2, S.q
    def dt(S, cfl=.38): v = (S.Us + S.c * (1 + .45 * (S.Us / S.c) ** 2 * .3) ** .5 * 1.25); return cfl * S.h / v
    def solid(S, W, vm): S.old, S.so = S.so, S.old; S.so.zero_(); S.aw.zero_(); wp.launch(mark, len(W.s), [W.y, W.so, W.v, W.sa, wp.vec3(*map(float, S.lo)), S.h, vm, S.so, S.aw], device=S.d); wp.launch(fresh, S.n, [S.so, S.old, S.q, S.inf], device=S.d)
    def blow(S, W, vm, kd=1.1): wp.launch(push, S.n, [S.so, S.q, S.h, S.ps, S.p0, S.F], device=S.d); W.ext.zero_(); W.etq.zero_(); wp.launch(load, len(W.s), [W.y, W.so, W.sa, W.x, W.v, wp.vec3(*map(float, S.lo)), S.h, vm, S.vs, 1., S.so, S.aw, S.F, S.q, W.ext, W.etq, W.ext, W.m, W.ns, kd], device=S.d)
    def fields_small(S, m):      # temperature (K) and density, every m-th cell, for drawing
        r, v, p, T = S.fields(); o = S.so.numpy() == 1; T[o] = 0; r[o] = 0; return T[::m, ::m, ::m].astype('f2'), r[::m, ::m, ::m].astype('f2')
    def fields(S): a = S.q.numpy(); r = a[..., 0]; v = a[..., 1:4] / r[..., None]; p = (GA - 1) * (a[..., 4] - .5 * r * (v ** 2).sum(-1)); return r, v, p, p / r / RG
def hot(T):      # temperature of real air (it splits into atoms and glows) with the same heat as an ideal gas at T; equilibrium air near 100 atm
    h = 1004.5e-6 * np.asarray(T, float); return np.interp(h, [0, .30, .61, 1.05, 1.64, 2.25, 2.95, 3.65, 5.5, 8., 10.8, 14., 18., 28., 45.], [0, 300, 600, 1000, 1500, 2000, 2500, 3000, 4000, 5000, 6000, 7000, 8000, 10000, 13000])
if __name__ == '__main__':
    m = sys.argv[1]; t0 = time.time()
    if m == 'sod':      # shock tube against the exact answer: 0.1 -> star pressure .30313, contact density .42632/.26557, shock at x = .8504 (t = .2)
        S = Air((0, 0, 0), (2, .03, .03), .005, 1.); n = S.n; a = np.zeros((*n, 5), 'f4'); L = np.arange(n[0]) < n[0] // 4; a[..., 0] = np.where(L, 1., .125)[:, None, None]; a[..., 4] = np.where(L, 1., .1)[:, None, None] / .4; S.q.assign(a); S.r0 = 1.; S.p0 = 1.; b = np.zeros(n, 'i4'); b[:, 0] = b[:, -1] = 1; b[:, :, -1] = 1; S.so.assign(b); S.inf = U5(1., 3., 0., 0., 1.)
        for i in range(200): S.step(.001, 0.)
        r, v, p, T = S.fields(); x = (np.arange(n[0]) + .5) * S.h; q = lambda A, X: A[np.argmin(abs(x - X)), 2, 2]; print('p*', q(p, .75).round(3), 'want .303 | rho', q(r, .6).round(3), q(r, .78).round(3), 'want .426 .266 | shock at', x[np.argmax((p[:, 2, 2] < .2) & (x > .6))].round(3), 'want .850')
    if m == 'cube':      # drag of a cube on the ground side by side with measured values, and stagnation pressure
        U = float(sys.argv[2]); b = 8; h = 1 / b; S = Air((-3, -3, 0), (6, 3, 4), h, U); i, j, k = np.indices(S.n); x, y, z = [(a + .5) * h + l for a, l in zip((i, j, k), S.lo)]; so = ((abs(x - .5) < .5) & (abs(y) < .5) & (z < 1)).astype('i4'); S.so.assign(so); S.still(S.Us); dt = S.dt(); N = int(float(sys.argv[3]) / S.Us / dt); D = []; FR = []
        for f in range(N):
            S.step(dt)
            if f > N * .5 and f % 20 == 0: wp.launch(push, S.n, [S.so, S.q, h, S.ps, S.p0, S.F], device=S.d); D.append(S.F.numpy().sum((0, 1, 2))); FR.append(S.F.numpy()[so == 1][:, 0].reshape(b, b, b)[0].max() * S.h ** -2)
        q0 = .5 * S.r0 * U * U; r, v, p, T = S.fields(); fr = p[(so == 0) & (abs(x + h / 2) < h * .6) & (abs(y) < .3) & (abs(z - .5) < .3)]; print(f'U {U} M {S.Us / S.c:.2f} Cd {np.mean(D, 0)[0] / q0:.2f} lift {np.mean(D, 0)[2] / q0:.2f} front Cp {np.mean(FR) / q0:.2f}, swing {np.std(np.array(D)[:, 0]) / q0:.2f} hottest {T[so == 0].max():.0f} K, stagnation should be {288 + S.Us ** 2 / 2009:.0f} | steps {N} {time.time() - t0:.0f}s')
