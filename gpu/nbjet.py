"""An airliner at 11 km, caught from behind (long-form #16).   python gpu/nbjet.py OUT [h]   -> out/nb/OUT/mesh.npz, NNNN.npz, 30 pictures a second, 6 times slower than real
Seen from the plane (nose +y, 250 m/s): the front comes from behind at 340 m/s, then the air outside is at 4.5 times its pressure (79 kPa more on every square metre of a hull built to hold air IN) and blows from behind at 119 m/s, full of turbulence. Metal sheet solver: njet.py / bigjet.py. The hull is riveted together from sections: metal that has buckled or stretched too far cracks, first along the joints between sections, at the wing roots and along the frames."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, bigjet as BJ, njet; from scipy.ndimage import map_coordinates
DP, UR, W0, RHO = 79e3, 340., 119., .97; SLOW, N = 6., 200
if __name__ == '__main__':
    out = 'out/nb/' + sys.argv[1]; h = float(sys.argv[2]) if len(sys.argv) > 2 else .34; os.makedirs(out, exist_ok=True); BJ.CC[0] = 800.; A = BJ.jet(h, 1.); n = len(A['X']); S = njet.Sim(A, h, np.zeros(n, 'i4')); F = A['F'].astype(int); X = A['X']; pt = A['part'].astype(int); FT = 1 / 30 / SLOW
    np.savez(out + '/mesh.npz', F=A['F'], part=A['part'], X=X.astype('f4'), n0=n, body=np.zeros(n, 'i4'), k=1., FT=FT, rest=A['R'].astype('f4'), gx=np.zeros(2), gy=np.zeros(2), G0=np.zeros((2, 2)))
    c = X[F].mean(1); hull = (np.abs(X[F][..., 0]).max(1) < 3.6) & (pt[F].min(1) != 5) & (np.linalg.norm(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]), axis=1) > 1e-6); hull &= ~((c[:, 1] < -23) & (c[:, 2] > 8.4) & (np.abs(c[:, 0]) < .7)); ax = np.c_[0 * c[:, 0], c[:, 1], np.interp(c[:, 1], [-35, -14, 14, 24, 35], [4.8, 5.4, 5.3, 5.6, 6.3])]
    n0 = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); sg = np.where((n0 * (c - ax)).sum(1) > 0, 1., -1.); r = np.random.default_rng(3); T = np.stack([np.fft.ifftn(np.fft.fftn(r.normal(size=(48,) * 3)) * (lambda K: np.where(K > 0, K, 1) ** -1.6 * (K > 0) * (K < 16))(np.sqrt(sum(g ** 2 for g in np.meshgrid(*[np.fft.fftfreq(48) * 48] * 3, indexing='ij'))))).real for _ in range(3)], -1); T /= T.std(); t0 = time.time(); m = S.m
    dt = S.dt; ex = max(1, int(math.ceil(FT / dt / 12))); sub = int(math.ceil(FT / ex / dt)); dt = FT / ex / sub; Z = np.zeros((8, 8)); print(n, 'nodes', len(F), 'faces', 'steps a frame', ex * sub, 'mass', m.sum(), flush=True); s0 = -52.; gust = 1.1
    I, K, kk, yy, bb, L0, L, cc, live, ty = S.sp; M_ = (S.x0[I] + S.x0[K]) / 2; rg = np.random.default_rng(9); near = lambda v, P: np.min([np.abs(v - q) for q in P], 0) < .3 * h; body = np.abs(M_[:, 0]) < 3.6; fin = body & (M_[:, 1] < -23) & (M_[:, 2] > 8.4) & (np.abs(M_[:, 0]) < .7)
    an = np.arctan2(M_[:, 2] - 5.4, M_[:, 0]); lim = rg.uniform(.08, .20, len(I)); pan = body & ~fin & ((np.abs((M_[:, 1] + 100) % 2.4 - 1.2) < .3 * h) | (np.abs((an + 9.4) % .9 - .45) < .05)); lim[pan] = rg.uniform(.03, .09, pan.sum())      # how far each bit may be deformed before it cracks; skin panels are riveted, 2.4 m long
    J = []; a_, b_ = S.x0[I], S.x0[K]; cut = lambda ax, v, w: J.append(np.flatnonzero(w & ((a_[:, ax] - v) * (b_[:, ax] - v) <= 0)))
    for v in (-28.3, -21.7, -15.1, -9.5, 8.3, 13.1, 19.7, 25.3): cut(1, v, body & ~fin)
    for v in (4.1, 11.7, 19.9, 26.3):
        for q in (-1, 1): cut(0, q * v, ~body)
    cut(2, 8.7, body & (M_[:, 1] < -23) & (np.abs(M_[:, 0]) < .7))
    for q in J: lim[q] = .035
    lim[np.linalg.norm(a_ - b_, axis=1) < .45 * h] = 9.      # very short edges are padded by the solver, so their stretch means nothing
    def crack():
        d = (live == 1) & (ty == 0) & (np.abs(L / L0 - 1) > lim); live[d] = 0
        for q in J:      # a joint that has failed along a third of its length unzips
            e = q[ty[q] == 0]
            if len(e) and (b := 1 - live[e].mean()) > .33: live[q[rg.random(len(q)) < (.10 if b < .85 else 1.)]] = 0
        c_ = np.bincount(I[(live == 0) & (ty == 0)], minlength=n) + np.bincount(K[(live == 0) & (ty == 0)], minlength=n); live[(ty == 1) & ((c_[I] >= 2) | (c_[K] >= 2))] = 0
    for f in range(N):
        al = S.tris(); np.savez(f'{out}/{f:04d}.npz', full=S.x.astype('f4'), al=np.packbits(al), G=np.zeros((2, 2), 'f4'), SC=np.packbits(np.zeros(4, bool)), pose=np.array([0, 0, 0, 1, *S.x.mean(0)]))
        if f % 20 == 0: print(f, f'{f * FT:.2f} s torn {1 - al.mean():.3f} width {np.ptp(S.x[:, 0]):.0f} length {np.ptp(S.x[:, 1]):.0f} speed {np.linalg.norm((S.v * m[:, None]).sum(0) / m.sum()):.0f} joints {sum(live[q].mean() < .1 for q in J)}/{len(J)} fastest {np.linalg.norm(S.v, axis=1).max():.0f} {time.time() - t0:.0f} s', flush=True)
        for e in range(ex):
            t = f * FT + e * FT / ex; P = S.x[F]; q = P.mean(1); nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * .5; hit = (UR * t + s0 - q[:, 1]) / UR; on = (hit > 0) & al; p = np.where(hull, DP * np.clip(hit / .004, 0, 1) * np.maximum(0, 1 - np.maximum(0, hit - .10) / .25), 0.); fo = -nn * (sg * p)[:, None]      # the crush; once torn open the air gets in and it evens out
            g = np.stack([map_coordinates(T[..., k], ((q - [0, W0 * t, 0]) / 1.1).T, order=1, mode='grid-wrap') for k in range(3)], 1); w = np.array([0, W0, 0.]) * 1. + g * W0 * gust - S.v[F].mean(1); a = np.linalg.norm(nn, axis=1) + 1e-9; vn = (w * nn).sum(1) / a; fo += nn * (.5 * RHO * 2.2 * vn * np.abs(vn))[:, None]; fo[~on] = 0; fn = np.zeros((n, 3)); [np.add.at(fn, F[:, k], fo / 3) for k in range(3)]; dv = fn / m[:, None] * (FT / ex); l = np.linalg.norm(dv, axis=1, keepdims=True); S.v += dv * np.minimum(1, 60 / np.maximum(l, 1e-9))
            S.run(sub, dt, np.zeros(n), h * h * .8, Z, Z, Z * 0, np.array([-1e6, -1e6]), 1., 0., 1e5, 1e4, np.zeros((1, 1, 1)), np.zeros(3), 1., 420.); crack()
    print('DONE')
