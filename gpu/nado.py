"""The tornado of long-form #11: a moving, growing vortex that pulls build.py parts apart and carries them round and up.
   Wind: tangential V 2x/(1+x^2) (x = r/R), inflow near the ground, and exactly the updraft that inflow needs (mass is conserved); pressure from the balance dp/dr = rho v^2/r. Fastest wind = Fujita's V = 14.1 (F+2)^1.5 mph.
   python nado.py check      python nado.py farm|gas|rail|refinery OUT [frames]"""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, build as B
fuj = lambda F: 14.1 * (F + 2) ** 1.5 * .44704; TOP = math.sqrt(1.25)      # Fujita's number is the 'fastest quarter mile', a wind averaged over 400 m: that is the big vortex (spin and inflow); the small ones are the gusts on top
SV, SI, SH = .19, 2.2, .60      # smaller whirls (suction vortices) going round at the radius of strongest wind: size, spin, inflow, inflow depth, compared with the big one. Their real width stays around 100 m however big the storm is, so big storms have more of them (4 to 14)
@wp.func
def cell(d: wp.vec3, z: wp.float32, V: wp.float32, R: wp.float32, vi: wp.float32, hf: wp.float32):      # one vortex: spin, inflow at the ground, and exactly the updraft that inflow feeds
    r = wp.max(wp.length(d), 1.0e-3); x = r / R; e = d / r; t = wp.vec3(-e[1], e[0], 0.0); h = hf * R; g = 2.0 * x / (1.0 + x * x); k = wp.exp(-z / h); s = 1.0 / (1.0 + x * x)
    return t * (V * g) - e * (vi * V * g * k) + wp.vec3(0.0, 0.0, vi * V * 4.0 * s * s * hf * (1.0 - k))
@wp.func
def ring(d: wp.vec3, z: wp.float32, V: wp.float32, R: wp.float32, vi: wp.float32, hf: wp.float32):      # a very wide tornado (high swirl): quiet core, and the updraft in a ring around it. Inflow f = 2.2 x^5 / (a + x^6), updraft (1/x) d(x f)/dx: nothing made, nothing lost
    r = wp.max(wp.length(d), 1.0e-3); x = r / R; e = d / r; t = wp.vec3(-e[1], e[0], 0.0); h = hf * R; g = 2.0 * x / (1.0 + x * x); k = wp.exp(-z / h); y = wp.min(x, 30.0); x4 = y * y * y * y; q = 3.81 + x4 * y * y
    return t * (V * g) - e * (vi * V * 2.2 * x4 * y / q * k) + wp.vec3(0.0, 0.0, vi * V * 50.3 * x4 / (q * q) * hf * (1.0 - k))
@wp.func
def air(p: wp.vec3, c: wp.vec3, V: wp.float32, R: wp.float32, fw: wp.vec3, ph: wp.float32):      # V = fastest wind of the big vortex alone; ph = angle of the first small one
    z = wp.max(p[2], 0.0); d = wp.vec3(p[0] - c[0], p[1] - c[1], 0.0); r = wp.length(d) / R; u = fw * (1.0 / (1.0 + r * r))
    if R > 400.0: u = u + ring(d, z, V, R, .5, .5)
    else: u = u + cell(d, z, V, R, .5, .5)
    sr = wp.clamp(70.0 / R, .06, .26); n = int(wp.clamp(1.04 / sr, 4.0, 14.0))
    for i in range(n):
        a = ph + 6.2831853 * float(i) / float(n); u = u + cell(d - wp.vec3(wp.cos(a) * R, wp.sin(a) * R, 0.0), z, SV * V, sr * R, SI, SH) * wp.exp(0.0)
    return u
@wp.func
def dip(p: wp.vec3, c: wp.vec3, V: wp.float32, R: wp.float32): x2 = ((p[0] - c[0]) ** 2.0 + (p[1] - c[1]) ** 2.0) / (R * R); return 101325.0 * (wp.exp(-2.0 * V * V / (82656.0 * (1.0 + x2))) - 1.0)      # Pa below normal (dp/dr = rho v^2/r with air that thins out as the pressure falls; 82656 = 287 * 288 K)
@wp.kernel
def pull(x: wp.array(dtype=wp.vec3), q: wp.array(dtype=wp.quat), v: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), ar: wp.array(dtype=wp.vec3), out: wp.array(dtype=wp.vec3), pin: wp.array(dtype=wp.float32), hold: wp.array(dtype=wp.float32), c: wp.vec3, V: wp.float32, R: wp.float32, fw: wp.vec3, dt: wp.float32, vent: wp.float32, ph: wp.float32, F: wp.array(dtype=wp.vec3)):
    i = wp.tid(); u = air(x[i], c, V, R, fw, ph); r = wp.quat_rotate_inv(q[i], u - v[i]); a = ar[i]
    D = wp.quat_rotate(q[i], wp.vec3(r[0] * wp.abs(r[0]) * a[0], r[1] * wp.abs(r[1]) * a[1], r[2] * wp.abs(r[2]) * a[2])) * (.6 * 1.2 * (1.0 + .25 * wp.min(wp.length_sq(r) / 115600.0, 1.5)))      # (air piles up as it nears the speed of sound) each face feels the wind across it
    n = wp.quat_rotate(q[i], wp.vec3(0.0, 0.0, 1.0)); po = dip(x[i], c, V, R); pin[i] = pin[i] + (po - pin[i]) * wp.min(1.0, dt / vent); s = 1.0
    if wp.dot(n, out[i]) < 0.0: s = -1.0
    P = n * (s * (pin[i] - po) * a[2] * wp.abs(wp.dot(n, out[i])) * wp.max(hold[i], 0.0)); lim = m[i] * 900.0; T = D + P; l = wp.length(T)      # air shut inside pushes walls and roof outwards until it has leaked out
    if hold[i] < 0.0:      # solid things (hold = -height): air speeding up over the top lifts them, as measured on cars and rail cars (lift coefficient about .7 side on), until they are well clear of the ground
        U2 = (u[0] - v[i][0]) * (u[0] - v[i][0]) + (u[1] - v[i][1]) * (u[1] - v[i][1]); T = T + wp.vec3(0.0, 0.0, .7 * .5 * 1.2 * U2 * a[2] * wp.clamp(1.0 + (x[i][2] / hold[i] + .6) / 6.0, 0.0, 1.0))
    if l > lim: T = T * (lim / l)
    F[i] = T
@wp.kernel
def fly(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), vt: wp.array(dtype=wp.float32), c: wp.vec3, V: wp.float32, R: wp.float32, fw: wp.vec3, ph: wp.float32, dt: wp.float32, sd: wp.int32):      # leaves, boards, roofing torn up all along the way: drag against weight (vt = speed at which each falls)
    i = wp.tid(); u = air(x[i], c, V, R, fw, ph); r = u - v[i]; l = wp.length(r); k = 9.81 / (vt[i] * vt[i]); f = 1.0 / (1.0 + k * l * dt); v[i] = u - r * f - wp.vec3(0.0, 0.0, 9.81 * dt * f) + wp.vec3(0.0, 0.0, .5 * k * (r[0] * r[0] + r[1] * r[1]) * wp.max(0.0, 1.0 - x[i][2] / (1.5 * vt[i])) * dt * f);      # near the ground, wind over the top lifts as well (half the drag)
    y = x[i] + v[i] * dt
    if y[2] < .05: y = wp.vec3(y[0], y[1], .05); v[i] = wp.vec3(v[i][0] * .8, v[i][1] * .8, wp.max(0.0, v[i][2]))
    d = wp.vec3(y[0] - c[0], y[1] - c[1], 0.0)
    if wp.length(d) > 5.0 * R or y[2] > 9.0 * R: s = wp.rand_init(sd, i); a = 6.2831853 * wp.randf(s); q = R * (.8 + 2.4 * wp.randf(s)); y = wp.vec3(c[0] + q * wp.cos(a), c[1] + q * wp.sin(a), .05); v[i] = wp.vec3(0.0)
    x[i] = y
class Storm:
    def __init__(S, W, x0, y0, speed, R, F, centre=(0, 0, 0), vent=.8):
        S.ph = 0.; S.W = W; S.p0 = (x0, y0); S.sp = speed; S.R = R; S.F = F; S.vent = vent; S.ext = W.ext; o = W.x.numpy() - np.array(centre); o /= np.maximum(np.linalg.norm(o, axis=1), 1e-6)[:, None]; S.out = wp.array(o.astype('f4'), dtype=wp.vec3, device=W.d); S.pin = wp.zeros(W.n, dtype=wp.float32, device=W.d); S.hold = wp.ones(W.n, dtype=wp.float32, device=W.d); W.own = 0.; W.every = 5
    def at(S, t): return S.p0[0] + S.sp * t, S.p0[1]
    def act(S, W, t):
        f = S.F(t) if callable(S.F) else S.F; R = S.R(t) if callable(S.R) else S.R; c = S.at(t); S.ph += .5 * fuj(f) / TOP / R * 5 * W.dt; wp.launch(pull, W.n, [W.x, W.q, W.v, W.m, W.ar, S.out, S.pin, S.hold, wp.vec3(c[0], c[1], 0.), fuj(f) / TOP, R, wp.vec3(S.sp, 0., 0.), 5 * W.dt, S.vent, S.ph, W.ext], device=W.d)
def field(P, V, R):
    @wp.kernel
    def k(p: wp.array(dtype=wp.vec3), o: wp.array(dtype=wp.vec3)): i = wp.tid(); o[i] = air(p[i], wp.vec3(0.0), V, R, wp.vec3(0.0), 0.0)
    a = wp.array(P.astype('f4'), dtype=wp.vec3); o = wp.zeros(len(P), dtype=wp.vec3); wp.launch(k, len(P), [a, o]); return o.numpy().astype(float)
def check():
    for F, R in ((1, 25.), (5, 80.), (12, 2500.)):
        V = fuj(F) / TOP; r = np.random.default_rng(0); P = np.c_[r.uniform(-3, 3, (20000, 2)) * R, r.uniform(.05, 3, 20000) * R]; e = .003 * R; dv = sum((field(P + np.eye(3)[a] * e, V, R) - field(P - np.eye(3)[a] * e, V, R))[:, a] for a in range(3)) / (2 * e)
        g = np.linspace(-2, 2, 301) * R; X, Y = np.meshgrid(g, g); o = []
        for z in (0., .03, .1, .3, 1.): u = field(np.c_[X.ravel(), Y.ravel(), np.full(X.size, z * R)], V, R); o.append((np.linalg.norm(u, axis=1).max(), u[:, 2].max()))
        m = max(q[0] for q in o); print(f'F{F}: fastest wind {m * 3.6:.0f} km/h in gusts, {fuj(F) * 3.6:.0f} averaged (Fujita), gust factor {m / fuj(F):.2f}; strongest updraft by height/R ' + ' '.join(f'{z}:{q[1]:.0f}' for z, q in zip((0, .03, .1, .3, 1), o)) + f' m/s; air made from nothing {np.abs(dv).max() * R / V:.3f} (want 0)'); assert 1.2 < m / fuj(F) < 1.75
RUN = dict(farm=((1, 3.5), (22., 42.), 17., -120., 40., 330), gas=((3, 5), (42., 80.), 24., -170., 72., 330), suburb=((6, 7), (90., 150.), 34., -330., 200., 360), rail=((7, 8), (150., 220.), 38., -360., 235., 360), refinery=((8, 9.5), (230., 400.), 50., -700., 430., 420), downtown=((10, 11.4), (520., 1050.), 45., -1000., 780., 420), metro=((11.5, 12), (1300., 2700.), 45., -2600., 300., 660))      # F from-to, radius from-to (it grows all the way through), forward speed, start x, side y, frames
SLOW = dict(metro=1 / 4, downtown=1 / 1.5)      # shown faster than real by 1 / this: from kilometres away even 1,000 km/h looks like standing still
def main(name, out, N=None):
    import nsets; fps = 30. * SLOW.get(name, 1.); os.makedirs(out, exist_ok=True); F, R, sp, x0, y0, n = RUN[name]; N = N or n; K, A, c = nsets.make(name); ft = nsets.feet(A, K, c['anchor'][0]); A['fix'][ft] = 1; W = B.World(A, dt=c['dt'], mu=.55); W.settle(.3); rng = np.random.default_rng(2); let = rng.lognormal(math.log(c.get('let', 78.)), .28, len(ft)); free = np.zeros(len(ft), bool); t0 = time.time()
    grow = lambda ab: (lambda t: ab[0] + (ab[1] - ab[0]) * min(1., max(0., t * fps / n))); fF, fR = grow(F), grow(R); S = Storm(W, x0, y0, sp, fR, fF); ids = np.array([p[0] for p in K.props], int); PR = np.array([p[1:] for p in K.props], float).reshape(len(ids), 7); ar = W.ar.numpy(); hold = np.ones(W.n, 'f4'); hold[ids] = -PR[:, 3]; bl = np.zeros(W.n, bool) if 'rho' not in c else np.ones(W.n, bool); hold[bl] = -A['T'][bl]
    for i, p in zip(ids, PR): L, w, H = p[1:4]; ar[i] = np.array([w * H, L * H, L * w]) * (1. if p[0] in (1, 3, 7, 2) else .6)
    W.ar.assign(ar); S.hold.assign(hold); np.savez(out + '/geo.npz', f0=0, b=-1, U=fuj(F[1]), props=PR, pid=ids, big=np.array(K.big), storm=np.array([*F, *R, sp, x0, y0, n, fps]), **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')}); print(name, 'parts', W.n, 'joints', len(A['ja']), f'F{F[0]} to F{F[1]}, {fuj(F[1]) * 3.6:.0f} km/h', flush=True)
    nd = 90000 if name == 'metro' else 60000 if name == 'downtown' else 40000; a = rng.uniform(0, 2 * np.pi, nd); r_ = R[0] * rng.uniform(.6, 3.2, nd); dx = wp.array(np.c_[x0 + r_ * np.cos(a), y0 + r_ * np.sin(a), np.full(nd, .05)].astype('f4'), dtype=wp.vec3, device=W.d); dv_ = wp.zeros(nd, dtype=wp.vec3, device=W.d); vt = wp.array(rng.lognormal(math.log(dict(downtown=40., metro=55.).get(name, 9.)), .5, nd).astype('f4'), dtype=wp.float32, device=W.d)
    def debris(t, T): [wp.launch(fly, nd, [dx, dv_, vt, wp.vec3(*S.at(t + k * T / 8), 0.), fuj(fF(t)) / TOP, fR(t), wp.vec3(sp, 0., 0.), S.ph, T / 8, int(t * 300) * 8 + k], device=W.d) for k in range(8)]
    for k in range(90): debris(-3 + k / fps, 1 / fps)
    v0 = W.v.numpy(); gone = np.zeros(len(ids), bool); hit = np.zeros(len(K.big), bool); EV = []; top = np.array([p[-1] for p in K.big])
    def bang(f, p, m, W_, kind):      # push = 200 W^(2/3)/r per square metre facing the blast, never faster than 250 m/s
        EV.append([f, *p, m, W_, kind]); x = W.x.numpy(); v = W.v.numpy(); d = x - p; r = np.maximum(np.linalg.norm(d, axis=1), .6 * W_ ** (1 / 3)); dv = np.minimum(200 * W_ ** (2 / 3) / r * ar.max(1) * .6 / A['M'], 250.); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]; d[:, 2] = np.abs(d[:, 2]) + .15; k = W.fix.numpy() == 0; v[k] += (d * dv[:, None])[k]; W.v.assign(v.astype('f4')); return v
    for f in range(N):
        x, q, on = W.state(); cx = S.at(f / fps)[0]; Fn, Rn = fF(f / fps), fR(f / fps); np.savez(f'{out}/{f:04d}.npz', x=x, q=q, on=np.packbits(on.astype(bool)), c=np.array([cx, y0, Rn, Fn, S.ph]), d=dx.numpy().astype('f4'), dv=dv_.numpy().astype('f2'), gone=gone); v = W.v.numpy()
        rr = np.hypot(x[ft, 0] - cx, x[ft, 1] - y0) / Rn; loose = ~free & ((fuj(Fn) / TOP * 2 * rr / (1 + rr * rr)) > let)
        if loose.any(): fx = W.fix.numpy(); fx[ft[loose]] = 0; W.fix.assign(fx); free |= loose
        if len(ids):
            jolt = np.linalg.norm(v[ids] - v0[ids], axis=1); go = ~gone & (PR[:, 5] > 0) & (f > 3) & ((jolt > 4.) | (x[ids, 2] > np.where(PR[:, 5] > 1000, 60., 25.) + 9. * (ids % 7)))
            for j in np.where(go)[0][:2]: gone[j] = 1; v = bang(f, x[ids[j]], PR[j, 5], PR[j, 6], 0)
        for j, b in enumerate(K.big):      # a storage tank lets go when its shell has come apart; then its fuel burns
            if not hit[j]:
                k = np.where((A['mem'] == A['mem'][np.argmin(np.hypot(A['X'][:, 0] - b[0] - b[2], A['X'][:, 1] - b[1]) + A['X'][:, 2])]))[0]; m = np.linalg.norm(x[k] - A['X'][k], axis=1) > 2.
                if m.mean() > .12: hit[j] = 1; v = bang(f, np.array([b[0], b[1], 6.]), min(b[4] * .12, 9e5), 900., 1); break
        v0 = v
        if f % 15 == 0 or f == N - 1: s = np.linalg.norm(v, axis=1); print(f, f'{time.time() - t0:.0f}s funnel {cx:.0f} m, joints broken {(on == 0).mean():.2f}, moving {(s > 1).mean():.2f}, fastest {s.max():.0f} m/s, highest part {x[:, 2].max():.0f} m, props over 5 m up {(x[ids, 2] > 5 + PR[:, 3]).sum()}, highest {x[ids, 2].max(initial=0):.0f} m, bursts {len(EV)}', flush=True)
        W.run(1 / fps, act=S.act); debris(f / fps, 1 / fps)
    np.save(out + '/events.npy', np.array(EV)); print('events', [(int(e[0]), *map(round, e[1:5])) for e in EV][:14])
if __name__ == '__main__': check() if sys.argv[1] == 'check' else main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
