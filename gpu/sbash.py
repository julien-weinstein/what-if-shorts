"""The uncorked volcano of long-form #20: ash and gas from the opened conduit.   python gpu/sbash.py FRAMES CELL   -> out/ox/ash/NNNN.npz
Worked out 25 times smaller and 5 times faster (Froude: the same flow); 30 pictures a second here = the mountain seen 5 times faster than life. Origin = vent; the cut slopes down towards -y, as in gpu/sbfuji.py."""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import numpy as np, oxfire as OX; from oxfire import Fire, sm
M, TILT = 25., math.radians(18.)
def hill(x, y):      # the cut mountain round the vent, in model metres: a flat slanted top, then the flanks
    r = np.sqrt(x * x + y * y); return np.minimum(y * math.tan(TILT), (1500. - r * M) * .62 / M + 8.)
def main(N, h):
    os.environ.setdefault('NUMBA_NUM_THREADS', '2'); s = Fire((-120, -150, -64), (120, 110, 210), h, .5, .9); X, Y, Z = s.X; s.solid = np.broadcast_to(Z < hill(X, Y), s.T.shape).copy(); s.cap = 1050.; s.vm = 75.; s.eddies((20., 9.5, 4.2), 77); s.ga = 11.; s.N = np.ones_like(s.T); lum = [np.clip(1 + .9 * s.noise(7., 20 + e), .05, 4).astype('f4') for e in range(2)]; P = dict(tau=.2, E=0., Tb=1200., cool=.10, sy=1., eps=.25, size=20., amp=0.); out = 'out/ox/ash'; os.makedirs(out, exist_ok=True); [os.remove(out + '/' + q) for q in os.listdir(out)]; sub = 3; dt = 1 / 30 / sub; t0 = time.time(); print(s.n, flush=True)
    for i in range(N):
        s.keep(f'{out}/{i:04d}.npz')
        for _ in range(sub):
            t = s.t; R = 4. + 6.5 * sm(t / 5.); k = sm(t / .6) * (.8 + .2 * math.sin(t * 2.1) * math.sin(t * 3.7 + 1)); j = int(t * 26 / h); g = (np.exp(-((X * X + Y * Y) / (R * R)) ** 2) * (Z > hill(X, Y)) * (Z < 9.)).astype('f4'); L = np.roll(lum[0], j, 2) * .6 + np.roll(lum[1], j // 2, 2) * .4; a = np.minimum(1., g * dt * 9.)
            bl = math.exp(-t / 1.1); s.w += a * (46. * k * (.6 + .5 * L) - s.w); s.v += a * (-34. * bl - s.v) * .8; s.u += a * (np.sign(X) * 8 * bl - s.u) * .5; s.T += a * (880. * (.8 + .3 * L) - s.T); s.so += a * (1.5 * L * k - s.so) * .9; np.clip(s.so, 0, 1.8, out=s.so); s.u += np.float32(.22 * dt) * np.clip((Z + 20) / 60, 0, 3); s.go(dt, **P)
        if i % 10 == 0: print(i, 't %.2f' % s.t, 'Tmax %.0f' % s.T.max(), 'top %.0f' % (Z[0, 0, np.flatnonzero((s.so > .02).any((0, 1))).max()] if (s.so > .02).any() else 0), 'vmax %.0f' % np.sqrt(s.u ** 2 + s.v ** 2 + s.w ** 2).max(), '%.0f s' % (time.time() - t0), flush=True)
    print('DONE')
if __name__ == '__main__': main(int(sys.argv[1]), float(sys.argv[2]))
