"""The tornado of long-form #11: a moving, growing vortex that pulls build.py parts apart and carries them round and up.
   Wind: tangential V 2x/(1+x^2) (x = r/R), inflow near the ground, and exactly the updraft that inflow needs (mass is conserved); pressure from the balance dp/dr = rho v^2/r. Fastest wind = Fujita's V = 14.1 (F+2)^1.5 mph.
   python nado.py check      python nado.py SCENE F RADIUS OUT FRAMES [forward speed m/s] [first x] [side y]"""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, warp as wp, build as B
fuj = lambda F: 14.1 * (F + 2) ** 1.5 * .44704; VI = .5; HF = .5; TOP = math.sqrt(1 + VI * VI)      # inflow share, inflow depth in radii
@wp.func
def air(p: wp.vec3, c: wp.vec3, V: wp.float32, R: wp.float32, fw: wp.vec3):
    d = wp.vec3(p[0] - c[0], p[1] - c[1], 0.0); r = wp.max(wp.length(d), 1.0e-3); x = r / R; e = d / r; t = wp.vec3(-e[1], e[0], 0.0); z = wp.max(p[2], 0.0); h = .5 * R; g = 2.0 * x / (1.0 + x * x); k = wp.exp(-z / h); s = 1.0 / (1.0 + x * x)
    return t * (V * g) - e * (.5 * V * g * k) + wp.vec3(0.0, 0.0, .5 * V * 4.0 * s * s * (h / R) * (1.0 - k)) + fw * s
@wp.func
def dip(p: wp.vec3, c: wp.vec3, V: wp.float32, R: wp.float32): x2 = ((p[0] - c[0]) ** 2.0 + (p[1] - c[1]) ** 2.0) / (R * R); return 101325.0 * (wp.exp(-2.0 * V * V / (82656.0 * (1.0 + x2))) - 1.0)      # Pa below normal (dp/dr = rho v^2/r with air that thins out as the pressure falls; 82656 = 287 * 288 K)
@wp.kernel
def pull(x: wp.array(dtype=wp.vec3), q: wp.array(dtype=wp.quat), v: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), ar: wp.array(dtype=wp.vec3), out: wp.array(dtype=wp.vec3), pin: wp.array(dtype=wp.float32), hold: wp.array(dtype=wp.float32), c: wp.vec3, V: wp.float32, R: wp.float32, fw: wp.vec3, dt: wp.float32, vent: wp.float32, F: wp.array(dtype=wp.vec3)):
    i = wp.tid(); u = air(x[i], c, V, R, fw); r = wp.quat_rotate_inv(q[i], u - v[i]); a = ar[i]
    D = wp.quat_rotate(q[i], wp.vec3(r[0] * wp.abs(r[0]) * a[0], r[1] * wp.abs(r[1]) * a[1], r[2] * wp.abs(r[2]) * a[2])) * (.6 * 1.2)      # each face feels the wind across it
    n = wp.quat_rotate(q[i], wp.vec3(0.0, 0.0, 1.0)); po = dip(x[i], c, V, R); pin[i] = pin[i] + (po - pin[i]) * wp.min(1.0, dt / vent); s = 1.0
    if wp.dot(n, out[i]) < 0.0: s = -1.0
    P = n * (s * (pin[i] - po) * a[2] * wp.abs(wp.dot(n, out[i])) * hold[i]); lim = m[i] * 900.0; T = D + P; l = wp.length(T)      # air shut inside pushes walls and roof outwards until it has leaked out
    if l > lim: T = T * (lim / l)
    F[i] = T
class Storm:
    def __init__(S, W, x0, y0, speed, R, F, centre=(0, 0, 0), vent=.8):
        S.W = W; S.p0 = (x0, y0); S.sp = speed; S.R = R; S.F = F; S.vent = vent; S.ext = W.ext; o = W.x.numpy() - np.array(centre); o /= np.maximum(np.linalg.norm(o, axis=1), 1e-6)[:, None]; S.out = wp.array(o.astype('f4'), dtype=wp.vec3, device=W.d); S.pin = wp.zeros(W.n, dtype=wp.float32, device=W.d); S.hold = wp.ones(W.n, dtype=wp.float32, device=W.d); W.own = 0.; W.every = 5
    def at(S, t): return S.p0[0] + S.sp * t, S.p0[1]
    def act(S, W, t):
        f = S.F(t) if callable(S.F) else S.F; R = S.R(t) if callable(S.R) else S.R; c = S.at(t); wp.launch(pull, W.n, [W.x, W.q, W.v, W.m, W.ar, S.out, S.pin, S.hold, wp.vec3(c[0], c[1], 0.), fuj(f) / TOP, R, wp.vec3(S.sp, 0., 0.), 5 * W.dt, S.vent, W.ext], device=W.d)
def field(P, V, R):
    @wp.kernel
    def k(p: wp.array(dtype=wp.vec3), o: wp.array(dtype=wp.vec3)): i = wp.tid(); o[i] = air(p[i], wp.vec3(0.0), V, R, wp.vec3(0.0))
    a = wp.array(P.astype('f4'), dtype=wp.vec3); o = wp.zeros(len(P), dtype=wp.vec3); wp.launch(k, len(P), [a, o]); return o.numpy().astype(float)
def check():
    for F, R in ((1, 25.), (5, 300.), (12, 8000.)):
        V = fuj(F) / TOP; r = np.random.default_rng(0); P = np.c_[r.uniform(-3, 3, (4000, 2)) * R, r.uniform(.05, 3, 4000) * R]; e = .01 * R; dv = sum((field(P + np.eye(3)[a] * e, V, R) - field(P - np.eye(3)[a] * e, V, R))[:, a] for a in range(3)) / (2 * e)
        g = np.c_[np.linspace(0, 6, 3000) * R, np.zeros(3000), np.zeros(3000)]; u = np.linalg.norm(field(g, V, R), axis=1); print(f'F{F}: fastest wind {u.max() * 3.6:.0f} km/h (Fujita {fuj(F) * 3.6:.0f}) at r/R {g[u.argmax(), 0] / R:.2f}; air made from nothing {np.abs(dv).max() * R / V:.4f} (want 0); deepest pressure {101.325 * (1 - math.exp(-2 * V * V / 82656)):.1f} kPa below normal, of 101.3 there is'); assert abs(u.max() / fuj(F) - 1) < .01 and np.abs(dv).max() * R / V < .01
def main(name, F, R, out, N, sp=14., x0=None, y0=0.):
    import wsim; os.makedirs(out, exist_ok=True); K = B.Kit(5); c = wsim.SC[name](K); A = K.arrays(fix=c['fix'], **{k: c[k] for k in ('r', 'reach', 'jf') if k in c}); c['tune'](A) if 'tune' in c else None; W = B.World(A, dt=c.get('dt', 1e-4), mu=c.get('mu', .5)); W.settle(.25); x0 = -3 * R if x0 is None else x0; S = Storm(W, x0, y0, sp, R, F); t0 = time.time()
    np.savez(out + '/geo.npz', f0=0, b=-1, U=fuj(F), **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')}); print(name, 'parts', W.n, 'joints', len(A['ja']), 'wind', round(fuj(F) * 3.6), 'km/h', flush=True)
    for f in range(N):
        x, q, on = W.state(); np.savez(f'{out}/{f:04d}.npz', x=x, q=q, on=np.packbits(on.astype(bool)), c=np.array([*S.at(f / 30), R]))
        if f % 5 == 0: v = np.linalg.norm(W.v.numpy(), axis=1); print(f, f'{time.time() - t0:.0f}s funnel at {S.at(f / 30)[0]:.0f} m, broken {(on == 0).mean():.3f}, moving {(v > 1).mean():.3f}, fastest {v.max():.0f} m/s, highest {x[:, 2].max():.0f} m', flush=True)
        W.run(1 / 30, act=S.act)
if __name__ == '__main__': check() if sys.argv[1] == 'check' else main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], int(sys.argv[5]), *map(float, sys.argv[6:9]))
