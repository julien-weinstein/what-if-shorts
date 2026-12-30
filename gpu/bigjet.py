"""Long-form #14: a jumbo jet of any size lands on its belly.   python gpu/bigjet.py STAGE [h]     -> out/jj/STAGE/s/NNNN.npz
Sheets that bend, fold and tear (crush.py), at the real strength of aluminium at every size: weight grows faster than strength, so big ones fold under themselves without any help.
Landing speed 67 m/s x sqrt(k) (lift grows with area, weight with volume). Ground: a height field that gives way when the pressure passes its bearing strength. Buildings in the way are a field of mass that the plane has to push aside."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np; import things, njet; from jstages import STAGE, ROOT
YS = 14000.      # strength over density, m2/s2
def cs(v0): return max(800., 1.25 * v0)      # stiffness as a wave speed: never slower than the plane itself
CC = [800.]
def jet(h, k):      # nose towards +y, belly at about z = 0 (no wheels)
    C = CC[0]; Y = YS / C ** 2; things.C = C; A = things.jet(h); A['X'][:, 1] *= -1; z = A['X'][:, 2]; A['X'][:, 2] -= 1.0; A['R'] = A['X'].copy(); q = 200e3 / A['M'].sum(); A['M'] *= q * k ** 3; A['k'] *= q * k ** 3 / (h * k); A['X'] *= k; A['y'][:] = np.where(A['T'] == 1, Y * 1.6, Y); A['b'][:] = np.where(A['T'] == 1, 9., .11); pt = A['part']; e = (pt == 5) | (pt == 4); w_ = e[A['I']] != e[A['J']]; A['b'][w_] = .007; A['y'][w_] = .006; return A      # engine mounts are built to shear off
def turn(A, a, at, k=1.): X = A['X']; c, s = math.cos(a), math.sin(a); A['X'] = np.c_[X[:, 0] * c - X[:, 1] * s + at[0], X[:, 0] * s + X[:, 1] * c + at[1], X[:, 2] + (at[2] if len(at) > 2 else 0.)]; return A
if __name__ == '__main__':
    st = sys.argv[1]; P = STAGE[st]; k = P['k']; h = float(sys.argv[2]) if len(sys.argv) > 2 else P['h']; out = f'{ROOT}/{st}/s'; os.makedirs(out, exist_ok=True); [os.remove(out + '/' + q) for q in os.listdir(out)]
    v0 = 67. * math.sqrt(k); CC[0] = C = cs(v0); vz = P.get('sink', 3.2) * math.sqrt(k); A = jet(h, k); tilt = P.get('tilt', .075); X = A['X']; c, s = math.cos(tilt), math.sin(tilt); A['X'] = np.c_[X[:, 0], X[:, 1] * c - X[:, 2] * s, X[:, 1] * s + X[:, 2] * c]; ro = P.get('roll', 0.); X = A['X']; A['X'] = np.c_[X[:, 0] * math.cos(ro) - X[:, 2] * math.sin(ro), X[:, 1], X[:, 0] * math.sin(ro) + X[:, 2] * math.cos(ro)]; A['X'][:, 2] -= A['X'][:, 2].min(); n0 = len(A['X']); tl = P.get('lead', 1.5) * math.sqrt(k) if P.get('leadk') else P.get('lead', 1.5)
    A['X'] += [P.get('x0', 0.), P.get('y0', 0.) - v0 * tl, vz * tl]; body = [np.zeros(n0, 'i4')]; PARK = []
    for i, (x, y, a) in enumerate(P.get('parked', [])): B = turn(jet(h * k, 1.), a, (x, y, 1.9)); PARK.append(B); body.append(np.full(len(B['X']), i + 1, 'i4'))
    # parked jets stand on their wheels: three stiff legs
    A = things.join(A, *PARK); body = np.concatenate(body); H = h * k; Ar = H * H * .8; X = A['X']; S = njet.Sim(A, H, body); v = np.zeros_like(X); v[:n0] = [0, v0, -vz]; S.v[:] = v
    x0, x1, y0, y1 = P['ground']; c = P.get('gc', 1.6) * H; gx, gy = np.arange(x0, x1 + c, c), np.arange(y0, y1 + c, c); Z = P['terrain'](*np.meshgrid(gx, gy, indexing='ij')).astype('f4') if 'terrain' in P else np.zeros((len(gx), len(gy)), 'f4'); G, G0, SC = Z.astype('f8'), Z.astype('f8'), Z * 0.; lo2 = np.array([x0, y0], float); Q, qc = np.zeros((1, 1, 1)), 1.
    if P.get('town'):
        K = P['town'](); np.savez(f'{ROOT}/{st}/town.npz', **K); m = K['MA'] * np.maximum(K['Z'][:, 0], K['Z'][:, 1]) * K['Z'][:, 2]; qc = 2.2 * H; w = 36. * k; g = np.floor((K['X'] - [-w, y0, 0]) / qc).astype(int); nq = np.array([int(2 * w / qc) + 1, int((y1 - y0) / qc) + 1, int(20 * k / qc) + 1]); ok = np.all((g >= 0) & (g < nq), 1); Q_ = np.zeros(nq); np.add.at(Q_, tuple(g[ok].T), m[ok]); Q = Q_; print('town pieces', len(m), f'{m.sum():.3g} kg, in the path {Q_.sum():.3g}')
    T, FT = P['T'], P['FT']; n = int(round(T / FT)); pick = np.random.default_rng(1).choice(n0, min(n0, 6000), replace=False); np.savez(out + '/mesh.npz', F=A['F'], part=A['part'], X=X.astype('f4'), n0=n0, body=body, k=k, FT=FT, rest=A['R'].astype('f4'), gx=gx, gy=gy, G0=Z); t0 = time.time(); m = A['M']; M0 = m[:n0].sum(); E = lambda v: .5 * (m[:n0] * (v[:n0] ** 2).sum(1)).sum(); E0 = E(v)
    print(f'{st}: k {k}, {70.7 * k:.0f} m long, {M0 / 1e3:.3g} t, {v0 * 3.6:.0f} km/h, energy {E0 / 4.184e9:.3g} t TNT; nodes {len(m)}, springs {len(A["I"])}, dt {S.dt:.2e}, {T / S.dt:.0f} steps', flush=True); lift = 1.; down = False
    ns = max(1, int(math.ceil(FT / S.dt))); dt = FT / ns; mu = P.get('mu', .4); pb, pd = P.get('bear', (4e5, 2.2e4)); N = len(m)
    for fr in range(n + 1):
        x_, v_ = S.x, S.v; al = S.tris(); g = G; cy = x_[:n0].mean(0); np.savez(f'{out}/{fr:04d}.npz', full=x_.astype('f4'), al=np.packbits(al), x=x_[pick].astype('f4'), pose=np.array([0, 0, 0, 1, *cy]), vol=2400. * k ** 3 / len(pick), G=(g - Z).astype('f4'), SC=np.packbits(SC > .15))
        if not np.isfinite(x_).all(): print('BLOWN UP at', fr); break
        vm = (v_[:n0] * m[:n0, None]).sum(0) / M0
        if fr % max(1, n // 14) == 0: print(f'{fr:4d} t {fr * FT:6.1f} s  y {cy[1]:8.0f} z {cy[2]:6.1f}  speed {np.linalg.norm(vm) * 3.6:6.0f} km/h  energy {E(v_) / E0:.3f}  torn {1 - al.mean():.3f}  tall {np.percentile(x_[:n0, 2], 99) - np.percentile(g, 50):.0f}  deepest rut {-(g - Z).min():.1f}  fastest {np.linalg.norm(v_, axis=1).max() / v0:.2f} v0  {time.time() - t0:.0f} s', flush=True)
        down = down or (x_[:n0, 2] < g[0, 0] + .02 * H).sum() > 30; lift = 0. if (down and k > 5) else min(1., (np.linalg.norm(vm[:2]) / v0) ** 2) * (1. if not down else .6); gr = np.where(body == 0, 9.81 * (1 - lift), 9.81)
        S.run(ns, dt, gr, Ar, G, G0, SC, lo2, c, mu, pb, pd, Q, np.array([-36. * k, y0, 0.]), qc, 1.6 * v0)
    print('DONE', st, round(time.time() - t0), 's')
