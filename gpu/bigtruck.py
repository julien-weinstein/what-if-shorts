# Monster truck from sheets, tubes and tyres (crush.py), built at real size and scaled up k times.   python gpu/bigtruck.py OUT k SECONDS [h] : drop it from its own height
# Scaling: stiffness (wave speed) and yield strain belong to the material and stay the same; weight per area of cross-section grows with k, so big trucks fold under themselves without any help.
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np; from crush import *; from things import loft, shatter
C, Y = 1200., .01      # yields when hit at C*Y = 12 m/s, close to real steel (about 10 m/s)
def truck(h, k=1.):      # long side y (front +y), 5.9 m long, 3.7 m wide over the tyres, 3.4 m tall. parts: 0 paint, 1 glass, 2 frame, 3 tyre, 4 engine, 5 rim, 6 lamp, 7 dark trim
    S = Body(); a = dict(y=Y * 1.5, b=.3)
    B = lambda ys, w, z0, z1, part, q=14., wt=24.: loft(S, ys, w, z0, z1, h, wt, C, part, p=q, **a)
    B([-2.75, -.80], [.98, .98], [1.75, 1.62], [2.52, 2.52], 0); B([-.80, 1.0], [1.0, 1.0], [1.60, 1.60], [2.50, 2.50], 0); B([1.0, 2.45, 2.70], [.99, .96, .90], [1.66, 1.78, 1.92], [2.46, 2.38, 2.30], 0, 9.)      # bed, doors, bonnet
    for y, w, z0, z1 in ((2.70, .88, 1.95, 2.27), (-2.75, .92, 1.80, 2.48)): S.panel([-w, y, z0], [2 * w, 0, 0], [0, 0, z1 - z0], h, 24., C, 7 if y > 0 else 0, **a)      # grille, tailgate
    B([-.82, -.70, .45, 1.22], [.92, .86, .82, .92], [2.48] * 4, [2.66, 3.34, 3.38, 2.54], 0, 12., 20.); X, K = S.X[-1], S.K[-1]; z = X[:, 2]; g = (z > 2.66) & (z < 3.22); fr = .45 + .77 * (3.38 - z) / .84; pil = (abs(X[:, 1] + .70) < .12) | (abs(X[:, 1] - .10) < .06) | ((abs(X[:, 0]) > .74) & (abs(X[:, 1] - fr) < .10)); K[g & ~pil] = 1
    for s in (-1, 1):
        S.panel([s * .70 - .17, 2.72, 2.02], [.34, 0, 0], [0, 0, .19], h, 12., C, 6, **a); S.panel([s * .86 - .06, -2.77, 2.05], [.12, 0, 0], [0, 0, .32], h, 12., C, 6, **a)
        for y in (-1.65, 1.65): t_ = np.linspace(.12, math.pi - .12, max(8, int(3.0 / h))); S.patch(np.stack([np.stack([np.full_like(t_, s * q), y + 1.02 * np.cos(t_), 1.62 + .62 * np.sin(t_)], -1) for q in np.linspace(.96, 1.22, max(2, int(.26 / h) + 1))]), 24., C, 7, **a)      # flared arches
    f = dict(y=Y * 2, b=.35, bend=1.1); r = .055 + .5 * h; T = lambda p, q, w=70.: S.tube(p, q, r, h, w, C, 2, **f)
    for s in (-1, 1):
        T((s * .5, -2.5, 1.45), (s * .5, 2.5, 1.45), 110.); T((s * .5, -1.65, .95), (s * .5, -.3, 1.45)); T((s * .5, 1.65, .95), (s * .5, .3, 1.45)); T((s * .5, -1.65, .95), (s * .62, -1.9, 1.72)); T((s * .5, 1.65, .95), (s * .62, 1.9, 1.72))
        T((s * .8, -.7, 1.6), (s * .74, -.6, 3.3)); T((s * .8, 1.15, 1.6), (s * .72, .55, 3.3)); T((s * .74, -.6, 3.3), (s * .72, .55, 3.3)); T((s * .72, -2.5, 1.75), (s * .74, -.6, 3.25))
        for y in (-1.65, 1.65):      # 1.7 m tyres, rounded shoulders, deep rims
            S.tube([s * 1.14, y, .85], [s * 1.84, y, .85], [.66, .82, .85, .85, .85, .82, .66], h * .9, 75., C * .35, 3, y=.12, b=.7, bend=.5); Q = S.X[-1]; th = np.arctan2(Q[:, 2] - .85, Q[:, 1] - y); rr = np.hypot(Q[:, 1] - y, Q[:, 2] - .85); u_ = (Q[:, 0] * s - 1.49) / .35; lug = ((th * 20 / (2 * math.pi) + .9 * abs(u_) + .5 * (u_ > 0)) % 1 < .55) & (abs(u_) > .06); k_ = 1 - .055 * (~lug) * (rr > .74) / rr; Q[:, 1] = y + (Q[:, 1] - y) * k_; Q[:, 2] = .85 + (Q[:, 2] - .85) * k_; S.tube([s * 1.16, y, .85], [s * 1.82, y, .85], .42, h * .9, 90., C, 5, **f)
            for x in (1.17, 1.81):
                u = np.linspace(.42, .70, max(3, int(.28 / h) + 1))[:, None]; n = int(4.6 / h); w = np.arange(n)[None] * 2 * math.pi / n; S.patch(np.stack([np.full((len(u), n), s * x), y + u * np.cos(w), .85 + u * np.sin(w)], -1), 60., C * .35, 3, y=.12, b=.7, closed=(False, True))
            u = np.linspace(.03, .40, max(3, int(.37 / h) + 1))[:, None]; n = int(2.6 / h); w = np.arange(n)[None] * 2 * math.pi / n; S.patch(np.stack([s * (1.66 - .25 * (1 - u / .4)), y + u * np.cos(w), .85 + u * np.sin(w)], -1) if False else np.stack([s * (1.72 - .3 * (1 - u / .4)) + 0 * w, y + u * np.cos(w), .85 + u * np.sin(w)], -1), 70., C, 5, closed=(False, True), **f)
    for y in (-1.65, 1.65): S.tube([-1.45, y, .85], [1.45, y, .85], .09 + .4 * h, h, 260., C, 2, **f); T((-.5, y, 1.45), (.5, y, 1.45))
    for y in (-2.5, 2.5, 0.): T((-.5, y, 1.45), (.5, y, 1.45))
    for y, z in ((-.6, 3.3), (.55, 3.3), (-.7, 1.6), (1.15, 1.6)): T((-.74, y, z), (.74, y, z))
    S.solid([-.34, 1.25, 1.5], [.34, 2.15, 2.15], 1.5 * h, 1500., C, 4, y=Y * 2, b=.3); S.weld(h, C, y=Y * 2, b=.25, reach=1.45); A = S.arrays(); q = 5400. / A['M'].sum(); A['M'] *= q * k ** 3; A['k'] *= q * k ** 3 / (h * k); A['X'] *= k      # crush.py sets force per strain = m c^2, which lacks the division by the spacing: with it, strength per area is the same at every size
    return shatter(A, 1, .03)
if __name__ == '__main__':
    out, k, T = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); h = float(sys.argv[4]) if len(sys.argv) > 4 else .13; os.makedirs(out, exist_ok=True); A = truck(h, k); H = A['X'][:, 2].max(); t = Tool(); t.a = 1e9; t.z0 = 0.; t.R = .85 * k; t.L = 1e9; t.top = -1e9; t.kc = .02; t.mu = .5; t.floor = 0.; t.on = 0; t.n = 1; t.w = 1.; t.Rs = 0.; t.hook = 0.; t.slope = 0.; drop = float(os.environ.get('DROP', 1.)) * H; ti = float(os.environ.get('TILT', 6.)) * math.pi / 180; X = A['X'].copy(); A['X'][:, 1], A['X'][:, 2] = X[:, 1] * math.cos(ti) + X[:, 2] * math.sin(ti), -X[:, 1] * math.sin(ti) + X[:, 2] * math.cos(ti); A['X'][:, 2] += .02 * H - A['X'][:, 2].min()
    S = Sim(A, t, 130., h * k); S.v.fill_(wp.vec3(0., float(os.environ.get('VY', 0.)), -math.sqrt(2 * 9.81 * drop))); np.savez(out + '/mesh.npz', F=A['F'], part=A['part'], X=A['X'].astype('f4')); n = int(os.environ.get('NF', 60)); T0 = time.time(); E0 = None; print('nodes', len(A['M']), 'springs', len(A['I']), f'height {H:.0f} m, mass {A["M"].sum():.3g} kg, hits at {math.sqrt(2 * 9.81 * drop):.0f} m/s, dt {S.dt:.2e}', flush=True)
    for f in range(n + 1):
        if f: S.run(T / n, 0., 0., 1., vmax=3000.)
        al = S.tris(); X = S.x.numpy(); np.savez(f'{out}/{f:04d}.npz', x=X.astype('f4'), al=np.packbits(al)); v = S.v.numpy()
        if f % max(1, n // 6) == 0: E = (A['M'] * ((v ** 2).sum(1) / 2 + 9.81 * X[:, 2])).sum(); E0 = E0 or E; print(f, f'{time.time() - T0:.0f}s energy {E / E0:.3f} torn {1 - al.mean():.3f} height {np.percentile(X[:, 2], 99.5) / H:.2f} of its own, up {np.average(v[:, 2], weights=A["M"]):.0f} m/s', flush=True)
