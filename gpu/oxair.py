"""New York from the air (km) with the pool explosion of long-form #17: 5.6 billion tonnes of TNT. Ground, sea and shock from nbair.py, fire from out/ox/pool drawn 22 times bigger."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, nbair as A, oxlook as O; from tween import between; M = .0222; SUN = np.array([.50, -.35, .60]); SUN /= np.linalg.norm(SUN); _i = A.Crash.__init__
def crash(s, i, E=5.6e9 * 4.184e9 * .1):      # a tenth of the total: what is let go in the first seconds
    _i(s, i); W = E / 4.184e12; s.E = E; s.Rc = 1.6; r = s.r; x = r * 1e3 / W ** (1 / 3); p = 75000 * 290 / 4 / x * (1 + 3 * (290 / x) ** 1.3) / 101325; U = .343 * np.sqrt(1 + 6 / 7 * np.minimum(p, 3e4)); s.p = p * 101.325; s.t = np.r_[0, np.cumsum(np.diff(r) / (.5 * (U[1:] + U[:-1])))]; s.Rf = 3.2
A.Crash.__init__ = crash; D = 'out/ox/' + os.environ.get('FP_', 'pool')
def render(t, c, W, H):      # t in film seconds; the fire runs 4.7 times faster than it looks from here
    T = max(0., t) * 4.7; img, dep, s = A.render(1, T if t > 0 else -1., (c[0], c[1], c[2]), W, H, cloud=False, real=1, sun=tuple(SUN)); n = len([q for q in os.listdir(D) if q[0].isdigit()])
    if t < 0: return img
    e, g = np.array(c[0], float), np.array(c[1], float); d = np.minimum(dep, 1e8).astype('f4')
    def lay(j): q = O.load(f'{D}/{j:04d}.npz'); q['h'] = float(q['h']) * M; q['lo'] = np.asarray(q['lo']) * M; q['d0'] = q['d0'] * M; q['d1'] = q['d1'] * M; return O.view(q, e, g, c[2], W, H, .10 / M, dep=d, sund=SUN, sun=(1.3, 1.15, .95), sky=(.28, .32, .38), alb=.22, L=360. * M, cold=.8, gself=.22)
    f, a = between(lay, t * 30, n) if t * 30 < n - 1 else lay(n - 1); fire = f.reshape(-1, 3).mean(0); return img * (1 - a[..., None]) * (1 + 0 * fire) + f
