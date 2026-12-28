"""Short #196: the rockets and their foam.   python cola_sim.py path NAME (motion only, quick)  |  python cola_sim.py NAME OUT
Motion: 3D rigid body pushed by the worked-out thrust (cola_calc.py), gravity, air drag, ground contact. Foam: foam.py. 30 pictures a second, real time."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import numpy as np, cola_calc as K
KG = .5; FOAM = 1 / (.001 + .0062 * KG * K.R * K.T / (K.M * K.PA))      # kg/m3 once out in the open
def qmul(a, b): x, y, z, w = a; X, Y, Z, W = b; return np.array([w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z])
def rot(q, v): u = q[:3]; t = 2 * np.cross(u, v); return v + q[3] * t + np.cross(u, t)
def history(s, dt):      # thrust N, flow kg/s, jet speed m/s, drink left kg
    c0 = .0062; A = np.pi / 4 * .0217 ** 2 * s * s; m0 = m = 2. * s ** 3; O = []
    while m > .01 * m0: f = m / m0; v, r, pe = K.jet(K.PA + (4.5e5 - K.PA) * f + K.RHO * K.G * .3 * s * f, 4.5e5, c0, KG); q = r * v * A; O.append((q * v + (pe - K.PA) * A, q, v, m)); m -= q * dt
    return np.array(O)
# name: size, seconds, clearance under the mouth (m), wait before the mint drops, sideways lean of the push (degrees), foam cell, foam box, cap
S = dict(small=dict(s=1., T=3.4, z=.10, wait=.5, lean=(.12, -.08), h=.0125, box=(2.6, 2.6, 1.1), ppc=27),
         person=dict(s=5., T=5., z=.35, wait=.5, lean=(-.06, .05), h=.04, box=(11, 11, 4.4), ppc=27),
         big=dict(s=8., T=5.6, z=.5, wait=.4, lean=(-1.2, .05), h=.07, box=(34, 13, 5), ppc=16, at=(9, 0)),
         house=dict(s=1., T=7.6, z=.3, wait=.5, lean=(0, 0), h=.09, box=(46, 46, 6), ppc=8, n=20000, load=20000., half=(7.3, 7.3)),
         stadium=dict(s=1000., T=9., z=26., wait=.4, lean=(0, 0), h=1.3, box=(330, 330, 110), ppc=8))
def path(k, sub=40):
    c = S[k]; s = c['s']; n = c.get('n', 1); dt = 1 / 30 / sub; H = history(s, dt); N = int(c['T'] * 30); me = .048 * s ** 3; L = .33 * s; R = .055 * s; raft = 'half' in c; p = np.array([0, 0, c['z'] + (0 if raft else L / 2)]); q = np.array([0, 0, 0, 1.]); v = np.zeros(3); w = np.zeros(3); O = []; rng = np.random.default_rng(3)
    ring = [(R * r * math.cos(a), R * r * math.sin(a), z) for r, z in ((.25, -L / 2), (.95, -L * .22), (1., L * .1), (.9, L / 2)) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)] if not raft else [(a * c['half'][0], b * c['half'][1], 0) for a in (-1, 1) for b in (-1, 1)]; ring = np.array(ring); left = False
    if raft: off = rng.uniform(-1, 1, (n, 2)) * c['half']; g = np.exp(rng.normal(0, .10, n)) * (1 + .06 * off[:, 0] / c['half'][0] + .03 * off[:, 1] / c['half'][1]); arm = (off * g[:, None]).sum(0) / g.sum()
    for f in range(N):
        O.append(np.concatenate([p, q, v, w, [m if (m := H[min(len(H) - 1, max(0, int((f / 30 - c['wait']) / dt))), 3]) else 0, *(H[int((f / 30 - c['wait']) / dt)][[1, 2]] if 0 <= f / 30 - c['wait'] < len(H) * dt else (0, 0))]]))
        for j in range(sub):
            t = f / 30 + j * dt - c['wait']; i = int(t / dt); F, qm, vj, m = H[i] if 0 <= i < len(H) else (0, 0, 0, H[-1, 3] if t > 0 else H[0, 3]); M = n * (m + me) + c.get('load', 0.); ax = rot(q, np.array([0, 0, 1.])); a, b = np.radians(c['lean']); d = rot(q, np.array([math.sin(a), math.sin(b), 1.])); d /= np.linalg.norm(d)
            f_ = n * F * d; tq = np.cross(rot(q, np.array([arm[0], arm[1], -4.])) if raft else -ax * L * .45, f_); f_ = f_ + [0, 0, -M * K.G]; A = (np.pi * R * R + (2 * R * L - np.pi * R * R) * (1 - abs(ax @ v) / (np.linalg.norm(v) + 1e-9))) if not raft else 200.; f_ = f_ - .5 * 1.2 * (.6 if not raft else 1.2) * A * np.linalg.norm(v) * v; tq = tq - w * (.02 * M * (L if not raft else 14) ** 2 * (.15 + np.linalg.norm(v) / 30))
            J = M * ((L * L + 3 * R * R) / 12 if not raft else 30.)
            if not left and f_[2] <= 0: f_ = 0 * f_; tq = 0 * tq
            elif not left and f_[2] > 0: left = True
            if left:
                for r in ring:
                    e = rot(q, r); z = p[2] + e[2]
                    if z < 0: u = v + np.cross(w, e); fn = max(0., M * 900 / len(ring) * 8 * -z / max(L, .3) * 2 - 6 * M / len(ring) * 3 * u[2]); ut = np.array([u[0], u[1], 0]); g_ = np.array([0, 0, fn]) - ut / (np.linalg.norm(ut) + .05) * fn * .35; f_ = f_ + g_; tq = tq + np.cross(e, g_)
            v = v + f_ / M * dt; w = w + tq / J * dt; p = p + v * dt; dq = qmul(np.array([*w, 0.]), q); q = q + .5 * dt * dq; q /= np.linalg.norm(q)
    return np.array(O)
def landed(P, d):      # after touchdown the raft is where the crash simulation put it: best rigid fit to its planks
    from scipy.spatial.transform import Rotation as Ro; G = np.load(d + '/geo.npz'); f0 = int(G['f0']); p, q = P[f0][:3], P[f0][3:7]; R = np.stack([rot(q, e) for e in np.eye(3)], 1); l = (G['X'] - p) @ R; import build as B; k = (l[:, 2] < .42) & (G['mat'] != B.NAMES.index('body')); f = f0; P = P.copy()
    while f < len(P) and os.path.exists(f'{d}/{f:04d}.npz'):
        x = np.load(f'{d}/{f:04d}.npz')['x'][k]; a, b = l[k].mean(0), np.median(x, 0) * 0 + x.mean(0); r, _ = Ro.align_vectors(x - b, l[k] - a); P[f][:3] = b - r.apply(a); P[f][3:7] = r.as_quat(); f += 1
    for g in range(f0, f - 1): P[g][7:10] = (P[g + 1][:3] - P[g][:3]) * 30; P[g][10:13] = (Ro.from_quat(P[g + 1][3:7]) * Ro.from_quat(P[g][3:7]).inv()).as_rotvec() * 30
    P[f - 1:] = P[f - 1]; P[f - 1:, 7:13] = 0; return P
def main(k, out):
    import foam as FM, warp as wp; c = S[k]; s = c['s']; P = path(k); h = c['h']; b = c['box']; cx, cy = c.get('at', (0, 0)); lo = [cx - b[0] / 2, cy - b[1] / 2, 0]; hi = [cx + b[0] / 2, cy + b[1] / 2, b[2]]; os.makedirs(out, exist_ok=True); n = c.get('n', 1); raft = 'half' in c; L, R = .33 * s, .055 * s
    F = FM.Foam(lo, hi, h, c.get('cap', 9000000), ppc=c['ppc'], kd=.25, foamlife=8.); rng = np.random.default_rng(7); t0 = time.time()
    if k == 'stadium': C = F.centres(); F.sd = wp.array(stadium(C).astype('f4'), dtype=wp.float32, device=F.d)
    if raft: off = rng.uniform(-1, 1, (n, 2)) * c['half']
    if raft and os.path.exists(out + '/../land/geo.npz'): P = landed(P, out + '/../land')
    np.save(out + '/path.npy', P); acc = 0.
    for f in range(len(P)):
        p, q, v, w, m, qm, vj = P[f][:3], P[f][3:7], P[f][7:10], P[f][10:13], *P[f][13:16]; G = P[min(f + 1, len(P) - 1)]
        x, vv, fo, ta = F.get() if F.N else (np.zeros((0, 3), 'f4'),) * 2 + (np.zeros(0, 'f4'),) * 2; np.savez(f'{out}/{f:04d}.npz', x=x.astype('f4'), v=vv.astype('f2'), f=(fo * 255).astype('u1'), t=ta.astype('f2'))
        if f % 15 == 0: print(k, f, f'{time.time() - t0:.0f}s particles {F.N} body z {p[2]:.2f} tilt {math.degrees(math.acos(np.clip(rot(q, np.array([0, 0, 1.]))[2], -1, 1))):.0f}', flush=True)
        vm = max(vj, 3., F.vmax() if f % 5 == 0 else 0); K_ = int(np.clip(math.ceil(vm / 30 / (3. * h)), 2, 40)); dt = 1 / 30 / K_
        for j in range(K_):
            e = (j + .5) / K_; pp = p + (G[:3] - p) * e; qq = q + (G[3:7] - q) * e; qq /= np.linalg.norm(qq)
            if qm > 0:
                acc += n * qm * dt / FOAM / F.vol; a = int(acc); acc -= a; ax = rot(qq, np.array([0, 0, 1.])); r1 = rng.random(a) ** .5 * .0109 * s; th = rng.uniform(0, 2 * np.pi, a); e1 = rot(qq, np.array([1., 0, 0])); e2 = rot(qq, np.array([0, 1., 0])); X = pp + (r1 * np.cos(th))[:, None] * e1 + (r1 * np.sin(th))[:, None] * e2 - ax * ((0 if raft else L / 2) + (rng.random(a) * vj * dt)[:, None]); sp = .11; V = -ax * (vj * rng.normal(1, .10, a))[:, None] + e1 * (vj * rng.normal(0, sp, a))[:, None] + e2 * (vj * rng.normal(0, sp, a))[:, None] + v
                if raft: i = rng.integers(0, n, a); X = X + off[i, :1] * e1 + off[i, 1:] * e2
                X[:, 2] = np.maximum(X[:, 2], .2 * h); F.add(X, V, tau=(.38 if raft else .22) * s ** .5)
            if not raft and pp[2] < b[2] + L: F.body([dict(kind=0, p=pp, q=qq, v=v, w=w, b=(R, R, L * .40))])
            elif raft: F.body([dict(kind=1, p=pp + rot(qq, np.array([0, 0, o])), q=qq, v=v + np.cross(w, rot(qq, np.array([0, 0, o]))), w=w, b=u) for o, u in ((.18, (7.3, 7.3, .17)), (2.3, (4.3, 3.6, 1.95)))] if pp[2] < b[2] + 1 else [])
            else: F.body([])
            F.step(dt, its=40)
def stadium(C):      # bowl: pitch 118 x 82 m flat, then stands rising 30 m over 45 m; the floor is z = 0
    x, y, z = C[..., 0], C[..., 1], C[..., 2]; a, b = np.abs(x) - 42, np.abs(y) - 24; d = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - 20; g = np.clip(d, 0, 50) * .62; t = np.where(d < 50, (z - g) * .85, np.minimum(np.hypot(np.maximum(d - 50, 0), np.maximum(z - 31, 0)), 1e3)); t = np.where((d > 0) & (d < 50) & (z < g), (z - g) * .85, t); return np.where(d <= 0, 1e3 * 0 + np.maximum(.5, z), t)
if __name__ == '__main__':
    if sys.argv[1] == 'path':
        for k in sys.argv[2:]: P = path(k); print(k, 'top', round(P[:, 2].max(), 1), 'at', round(P[:, 2].argmax() / 30, 1), 's; every .3 s: x z tilt speed'); [print('   %.1f  %6.1f %6.1f %6.1f  %4.0f  %5.1f  drink %.2f' % (f / 30, *P[f][:3], math.degrees(math.acos(np.clip(rot(P[f][3:7], np.array([0, 0, 1.]))[2], -1, 1))), np.linalg.norm(P[f][7:10]), P[f][13] / (2 * S[k]['s'] ** 3))) for f in range(0, len(P), 9)]
    else: main(sys.argv[1], sys.argv[2])
