"""Fireball of a very big explosion on the ground: hot gas rises, rolls into a ring, pulls a stem of dust up behind it.   python3 gpu/t2boom.py [CELL FRAMES]   -> out/tt/boom/NNNN.npz
Froude units: starting radius 10, gravity 9.81. A fireball of radius R km uses lengths x R/10 and times x sqrt(R*1000/10); one simulation serves every size. DT film units between frames."""
import sys, os, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']; import numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '4'); import firesim as FS
DT = .12; OUT = 'out/tt/' + (sys.argv[3] if len(sys.argv) > 3 else 'boom')
if __name__ == '__main__':
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 1.45; N = int(sys.argv[2]) if len(sys.argv) > 2 else 130; os.makedirs(OUT, exist_ok=True)
    s = FS.Sim((-92, -92, 0), (92, 92, 196), h, .30); X, Y, Z = s.X; r = np.sqrt(X * X + Y * Y); n, m = s.noise(9, 1), s.noise(4, 2); d = np.sqrt(r * r + (Z - 6) ** 2 * 1.15); b = np.clip((10 + 1.6 * n + .8 * m - d) / 2.2, 0, 1).astype('f4')
    s.fu = b * .10; s.T += 2300 * b * (1 + .12 * n); s.so = b * 2.2; s.N = np.clip(1 + .7 * s.noise(9, 3), .12, 3).astype('f4'); s.dr = .5; q = 1.1 * b; s.u, s.v, s.w = (q * X).astype('f4'), (q * Y).astype('f4'), (q * Z * .8).astype('f4'); s.project()
    P = dict(tau=.6, E=3., Tb=2300., cool=.020, sy=1.2, eps=.30, size=9., amp=26.); PH = 1.3; ph = [-1, -1]; C = [[np.broadcast_to(a, s.T.shape).astype('f4').copy() for a in s.X] for _ in (0, 1)]; tmp = np.empty_like(s.T); t = 0.; sub = 3; dt = DT / sub; print(s.n, '%.1f M' % (np.prod(s.n) / 1e6), flush=True); T0 = time.time(); gn = np.clip(.6 + .6 * s.noise(6, 8, 3)[:, :, :2], 0, 2)
    for i in range(N):
        k = s.so > .006; e_ = [np.flatnonzero(k.any(axis=tuple(j for j in range(3) if j != a))) for a in range(3)]; q = tuple(slice(max(0, e[0] - 2) // 2 * 2, e[-1] + 3) for e in e_); D = [np.stack([(C[m_][a] - s.X[a])[q][::2, ::2, ::2] for a in range(3)]).astype('f2') for m_ in (0, 1)]; g = [(t / PH + .5 * m_) % 1. for m_ in (0, 1)]
        np.savez_compressed(f'{OUT}/{i:04d}.npz', T=(np.round(s.T[q] / 4) * 4).astype('f2'), so=np.round(s.so[q], 3).astype('f2'), lo=s.lo + [e.start * h for e in q], h=h, d0=np.round(D[0], 1), d1=np.round(D[1], 1), wt=1 - 2 * abs(g[0] - .5), cyc=ph)
        for j in range(sub):
            t += dt; sp = np.sqrt(s.u[:, :, :2] ** 2 + s.v[:, :, :2] ** 2); s.so[:, :, :2] += dt * 1.1 * np.clip(sp / 6 - .25, 0, 1.6) * gn * (r[:, :, :1] < 34)      # wind along the ground lifts dust
            top = np.clip((Z - 105) / 60, 0, 1.6); s.w -= (dt * 9.81 * top * np.minimum(1, s.so * 14) * (.9 + .12 * s.w)).astype('f4')      # the stratosphere: warm air above that lets nothing through, so the cloud spreads out into a cap
            s.step(dt, **P); sp = np.sqrt(s.u ** 2 + s.v ** 2 + s.w ** 2); l = np.minimum(1, 70 / np.maximum(sp, 1e-3)); s.u *= l; s.v *= l; s.w *= l
            for m_ in (0, 1):
                cy = int(t / PH + .5 * m_)
                if cy != ph[m_]: ph[m_] = cy; C[m_] = [np.broadcast_to(a, s.T.shape).astype('f4').copy() for a in s.X]
                for a in range(3): FS.adv(C[m_][a], s.u, s.v, s.w, dt / h, 0, 0, 0, tmp); C[m_][a], tmp = tmp, C[m_][a]
        if i % 10 == 0 or i == N - 1: b = s.so > .03; print(i, 't %.1f' % t, 'top %.0f' % (np.flatnonzero(b.any((0, 1))).max() * h), 'wide %.0f' % (b.any((1, 2)).sum() * h), 'Tmax %.0f' % s.T.max(), 'vmax %.0f' % np.sqrt(s.w ** 2).max(), '%.0f s' % (time.time() - T0), flush=True)
    print('DONE')
