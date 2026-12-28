# Shot list of #194 "Can a water slide launch a whale into the ocean?" (shared by whale.py = Blender sets, whale_post.py = captions, sound).  1080x1920, 30 fps.
import math, os, numpy as np
FPS = 30; lerp = lambda a, b, u: np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u; S0 = -1.44      # height of the drawn sea
def sm(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
smv = lambda x: (lambda y: y * y * (3 - 2 * y))(np.clip(x, 0, 1))
def seadrops(D, V, t):      # keep the splash, not the crumbs of solver noise far from it
    c = R('sea').at(ts)[0]; r = np.hypot((D[:, 0] - c) * .7, D[:, 1]); return (t > ts) & ((np.linalg.norm(V, axis=1) > 4) | (D[:, 2] > 5)) & (r < 12 + 16 * (t - ts))
_R = {}; OFF = dict(small=(-72., 0., 0.))      # the ordinary slide stands on the lawn, clear of the pool
class Rec:      # one simulated attempt
    def __init__(s, k):
        Z = np.load(f'/home/user/what-if-shorts/out/wh/{k}.npz', allow_pickle=True); s.X = Z['X'] + np.array(OFF.get(k, (0, 0, 0)), 'f4'); s.prof = Z['prof']; s.meta = Z['meta'].item(); n = s.meta['whale'][1]; s.n = n; c = s.X[:, :n].mean(1).astype(float); q = np.arange(-6, 7); w = np.exp(-(q / 3.) ** 2); w /= w.sum(); s.c = np.stack([np.convolve(np.pad(c[:, a], 6, mode='edge'), w, 'valid') for a in range(3)], 1); s.k = k
        if k in ('sea',): s.far = 1
    def raw(s, t, i=slice(None)):
        f = min(max(t * 60, 0), len(s.X) - 1.001); a = int(f); u = f - a; return s.X[a, i].astype(float) * (1 - u) + s.X[a + 1, i] * u
    def drop_(s, x): return np.clip((x - 712.) / 500., 0, 1) * (S0 + .6) if s.k == 'sea' else 0. * x      # the sea is drawn a little lower than it was simulated
    def whale(s, t): X = s.raw(t, slice(0, s.n)); X[:, 2] += s.drop_(X[:, 0].mean()); return X
    def at(s, t): f = min(max(t * 60, 0), len(s.c) - 1.001); a = int(f); u = f - a; c = s.c[a] * (1 - u) + s.c[a + 1] * u; c[2] += s.drop_(c[0]); return c
    def when(s, x): i = int(np.argmax(s.c[:, 0] > x)); return i / 60.
def R(k):
    if k not in _R: _R[k] = Rec(k)
    return _R[k]
def ride(k, off, off2, look=(0, 0, 0), look2=None, fov=50, fov2=None, lag=0.):      # camera travels with the whale
    return lambda t, u: dict(eye=R(k).at(t - lag) + lerp(off, off2, sm(u)), tgt=R(k).at(t) + lerp(look, look if look2 is None else look2, sm(u)), fov=float(lerp(fov, fov2 or fov, sm(u))))
def fix(e, e2, g, g2=None, fov=50, fov2=None, shake=None):
    def c(t, u, s=0.):
        q = np.zeros(3)
        if shake and t > shake[0]: d = t - shake[0]; q = shake[1] * math.exp(-d * 3) * np.array([math.sin(d * 61), math.sin(d * 53 + 1), math.sin(d * 67 + 2)])
        return dict(eye=lerp(e, e2, sm(u)) + q, tgt=lerp(g, g if g2 is None else g2, sm(u)), fov=float(lerp(fov, fov2 or fov, sm(u))))
    return c
def follow(k, e, e2, fov=50, fov2=None, up=(0, 0, 0)): return lambda t, u: dict(eye=lerp(e, e2, sm(u)), tgt=R(k).at(t) + up, fov=float(lerp(fov, fov2 or fov, sm(u))))
W = lambda k, x: R(k).when(x)
tl = W('sea', 0.); tr = W('ramp', 0.); tb = W('beach', 0.); tp = W('pool', 0.); ts = np.argmax(R('sea').X[:, :, 2].min(1) < 3.) / 60.; TW = dict(pool=np.argmax(R('pool').X[:, 0:9, 0].max(1) > -3.) / 60., sea=ts)
#       (shot, slide standing, recording, seconds, clock at the start, playback speed, camera, water?)
SHOTS = [
 ('hook', 'sea', 'sea', 2.3, tl + .30, 1., ride('sea', (-27, -17, 11), (-25, -20, 9), (22, 5, -8), (20, 5, -5), 70), 0),
 ('small', 'small', 'small', 3.4, .10, 1., fix((-47, -23, 2.6), (-48, -22, 2.4), (-69, 0, 9.), (-69, 0, 6.2), 62, 58, shake=(.95, .25)), 0),
 ('pool1', 'pool', 'pool', 1.7, tp - 2.35, 1., follow('pool', (18, -30, 9), (16, -27, 7), 62, 66), 1),
 ('pool2', 'pool', 'pool', 3.7, tp - .15, 1., fix((55, -17, 6.5), (63, -19, 9.), (8, 0, 5.), (33, 0, 1.5), 62, 66, shake=(tp + .55, .35)), 1),
 ('ramp1', 'ramp', 'ramp', 1.8, tr - 1.0, 1., follow('ramp', (46, -40, 16), (52, -42, 26), 62, 58), 0),
 ('ramp2', 'ramp', 'ramp', 2.2, W('ramp', 190.), 1., fix((284, -43, 56), (290, -40, 52), (214, 0, 56), (236, 0, 38), 60, shake=(W('ramp', 229.), .5)), 0),
 ('ramp3', 'ramp', 'ramp', 1.7, R('ramp').X.shape[0] / 60 - 1.8, 1., fix((275, -27, 33), (271, -25, 37), (250.5, 0, 33.5), None, 54, 50), 0),
 ('beach1', 'beach', 'beach', 1.8, tb + .1, 1., follow('beach', (190, -88, 74), (205, -80, 82), 78, 56), 0),
 ('beach2', 'beach', 'beach', 2.6, W('beach', 566.), 1., (lambda t, u: dict(eye=np.array([R('beach').at(t)[0] * .55 + .45 * 655 + 15 - 1 * sm(u), -20 + 2 * sm(u), 4.0 - 1.8 * sm(u)]), tgt=R('beach').at(t) * [1, 1, .85] + [0, 0, 1], fov=62)), 0),
 ('beach3', 'beach', 'beach', 1.9, R('beach').X.shape[0] / 60 - 2.0, 1., fix((727, -20, 1.7), (725, -18.5, 1.6), (705, -3, 1.2), None, 54, 50), 0),
 ('sea1', 'sea', 'sea', 2.1, W('sea', R('sea').prof[0, 0] + 45.), 1., ride('sea', (-24, -13, 19), (-19, -12, 20), (24, 2, -10), (24, 0, -18), 72), 0),
 ('sea2', 'sea', 'sea', 1.3, W('sea', -330.), 1., ride('sea', (24, -9, 9), (22, -10, 8), (-4, 0, 1), None, 72, 78), 0),
 ('sea3', 'sea', 'sea', 1.9, tl + 3.3, 1., ride('sea', (-14, -48, 17), (-26, -44, 14), (6, 0, -9), (10, 0, -8), 56), 0),
 ('sea4', 'sea', 'sea', 4.3, ts - .95, 1., None, 1),
 ('end', 'sea', 'sea', 1.9, .25, 1., None, 0)]
_c = R('sea').at(ts + .15); SHOTS[13] = SHOTS[13][:6] + (fix(_c + [58, -74, 8], _c + [62, -76, 10], _c + [-15, 0, 24], _c + [33, 0, 22], 63, 66, shake=(ts + .05, .6)), 1)
_e = R('sea').at(.3); SHOTS[14] = SHOTS[14][:6] + (fix(_e + [10, -30, 9], _e + [-2, -30, 13], _e + [2, 0, 0], _e + [12, 0, -4], 52, 62), 0)
A0 = {}; FR = []
for i_, (n_, sl_, k_, d_, t0_, r_, c_, w_) in enumerate(SHOTS):
    A0[n_] = len(FR) / FPS; m = round(d_ * FPS); FR += [(i_, i / FPS, t0_ + r_ * i / FPS) for i in range(m)]
N = len(FR)
def cam(f, q=0.): i, s, t = FR[f]; S = SHOTS[i]; return S[6](t + q / FPS * S[5], min(1., max(0., (s + q / FPS) / S[3])))
if __name__ == '__main__':
    print(N, N / FPS, {k: round(v, 2) for k, v in A0.items()}); print('lip', tl, tr, tb, tp, 'splash', ts)
    for S in SHOTS: k = R(S[2]); print(S[0], 'clock', round(S[4], 2), '->', round(S[4] + S[3] * S[5], 2), 'of', round(len(k.X) / 60, 1), 'whale', k.at(S[4]).round(0), '->', k.at(S[4] + S[3] * S[5]).round(0))
