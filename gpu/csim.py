# Metal things hit by the bullet: python csim.py NAME OUT [frames]   (cars, jet; engine = crush.py). The thing's long axis is turned to lie along x, the way the bullet flies.
import sys, os, time, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from crush import *; import things; from bsim import slug as SLUG
@wp.struct
class Slug: p: wp.vec3; v: wp.float32; R: wp.float32; L: wp.float32; N: wp.float32; R0: wp.float32; beta: wp.float32; tp: wp.float32; floor: wp.float32
@wp.kernel
def hit(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), m: wp.array(dtype=wp.float32), S: Slug, dt: wp.float32, area: wp.float32, pad: wp.float32, f: wp.array(dtype=wp.vec3), P: wp.array(dtype=wp.float32)):
    i = wp.tid(); d = x[i] - S.p; s = -d[0]; g = m[i] / dt; l = wp.max(1.0e-6, wp.sqrt(d[1] * d[1] + d[2] * d[2])); e = wp.vec3(0.0, d[1] / l, d[2] / l)
    if s > 0.0 and s < S.L:
        u = wp.min(1.0, s / S.N); R = S.R * wp.sqrt(wp.max(0.0, u * (2.0 - u))) + pad
        if l < R:
            sl = S.R / S.N * (1.0 - u) / wp.max(.15, wp.sqrt(wp.max(1.0e-6, u * (2.0 - u)))); n = wp.normalize(e + wp.vec3(sl, 0.0, 0.0)); rel = v[i] - wp.vec3(S.v, 0.0, 0.0); rn = wp.dot(rel, n); fn = .8 * g * wp.max(0.0, -rn) + .02 * g / dt * wp.min(R - l, .1 * S.R) * n[0]; t = rel - n * rn; lt = wp.length(t) + 1.0e-9; F = n * fn - t / lt * wp.min(.12 * fn, .2 * g * lt); f[i] = f[i] + F; wp.atomic_sub(P, 0, F[0] * dt)
    t_ = (s - l * S.beta) / S.v
    if t_ > 0.0 and t_ < 2.0 * S.tp: q = wp.max(1.0, l / S.R) * S.R / S.R0; f[i] = f[i] + e * (101325.0 * wp.min(8.0, .4503 / (wp.pow(1.0 + 4.803 * q * q, .375) - 1.0)) * (1.0 - t_ / S.tp) * area)
    z = S.floor - x[i][2]
    if z > 0.0: h = wp.vec3(v[i][0], v[i][1], 0.0); f[i] = f[i] + wp.vec3(0.0, 0.0, .02 * g / dt * wp.min(z, .02) - .3 * g * wp.min(v[i][2], 0.0)) - h * (.04 * g)
def turn(A): X = A['X'].copy(); A['X'] = np.stack([-X[:, 1], X[:, 0], X[:, 2]], 1); return A
def cars(h=.05, n=1): return things.join(*[shift(turn(things.car(h)), i * 5.2) for i in range(n)]) if n > 1 else turn(things.car(h))
def shift(A, d): A['X'] = A['X'] + [d, 0, 0]; return A
C = dict(cara=dict(make=lambda: cars(float(os.environ.get('CH', .035))), k=1, h=.035, tip=(-2.9, .02, .72), dt=1 / 30 / 60, n=300, rho=8., br=1.),
         cars=dict(make=lambda: cars(.05, 6), k=1, h=.05, tip=(-3.2, .02, .72), dt=1 / 30 / 30, n=300, rho=8., br=1.),
         jet=dict(make=lambda: turn(things.jet(float(os.environ.get('CH', .3)))), k=2, h=.3, tip=(-46., .1, 7.6), dt=1 / 30 / 8, n=360, rho=16., br=.8))
if __name__ == '__main__':
    name, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); D = C[name]; A = D['make'](); h = float(os.environ.get('CH', D['h'])); A['b'] = np.where(A['T'] == 0, A['b'] * D['br'], A['b']); n = int(sys.argv[3]) if len(sys.argv) > 3 else D['n']; t = Tool(); t.on = 0; t.floor = -1e9; t.kc = 0.; t.a = 1e9; t.R = 1.; t.L = 1e9; S = Sim(A, t, 130., h, body=A.get('body')); s = SLUG(D['k']); B = Slug(); B.p = wp.vec3(*D['tip']); B.v = 850.; B.R, B.L, B.N = s['R'], s['L'], s['L'] * .55; B.R0 = math.sqrt(.5 * 1.2 * 850 ** 2 * .3 * math.pi * s['R'] ** 2 / 101325); B.beta = 2.29; B.tp = .6 * s['L'] / 850; B.floor = float(A['X'][:, 2].min()) - .002; P = wp.zeros(1, dtype=wp.float32, device=S.d); pb = np.array(D['tip'], float); N = len(S.m); vb = 850.; W = Tool
    np.savez(out + '/mesh.npz', F=A['F'], part=A['part'], X=A['X'].astype('f4'), bullet=[B.R, B.L, B.N], floor=B.floor); m = max(1, int(math.ceil(D['dt'] / min(S.dt, .25 * h / 850)))); dt = D['dt'] / m; T0 = time.time(); print('nodes', N, 'mass', A['M'].sum().round(), 'dt', S.dt, 'steps a frame', m, 'R0', round(B.R0, 2), flush=True)
    for f in range(n):
        for q in range(m if f else 0):
            wp.launch(springs, len(S.sp[0]), [S.x, S.v, *S.sp, S.f], device=S.d)
            if q % 4 == 0: S.g.build(S.x, .84 * h)
            wp.launch(touch, N, [S.g.id, S.x, S.v, S.m, S.r, S.body, S.x0, .84 * h, dt, S.f], device=S.d); wp.launch(hit, N, [S.x, S.v, S.m, B, dt, .5 * h * h, .5 * h, S.f, P], device=S.d); wp.launch(move, N, [S.x, S.v, S.m, S.f, 9.81, dt, 1500.], device=S.d)
            pb[0] += vb * dt; B.p = wp.vec3(*pb)
            if q % 16 == 15 or q == m - 1: vb += float(P.numpy()[0]) / s['mass']; P.zero_(); B.v = vb
        al = S.tris(); X = S.x.numpy(); np.savez_compressed(f'{out}/{f:04d}.npz', x=X.astype('f4'), al=np.packbits(al), pb=pb)
        if f % 40 == 0 or f == n - 1: v = np.linalg.norm(S.v.numpy(), axis=1); print(f, f'{time.time() - T0:.0f}s bullet {vb:.1f} at {pb[0]:.1f} torn {1 - al.mean():.3f} fastest {v.max():.0f} median {np.median(v):.1f}', flush=True)
