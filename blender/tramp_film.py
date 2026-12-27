# Shot list for "What if you dropped a jumbo jet on a trampoline?" (#193).  1080x1920, 30 fps.
import math, os, numpy as np
FPS = 30; lerp = lambda a, b, u: np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u
def sm(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
Z = {}
def Zk(k):
    if k not in Z: q = np.load(f'out/tr/{k}.npz'); Z[k] = {a: q[a] for a in q.files}
    return Z[k]
def cz(k, t, w=.12): q = Zk(k); P = q['bp'][:, 0]; i = np.clip(((t + np.linspace(-w, w, 9)) / float(q['dt'])).astype(int), 0, len(P) - 1); return P[i].mean(0)
def c_hook(s, d): u = s / d; return dict(eye=lerp((96, -138, 9.), (88, -126, 7.), u), tgt=lerp((0, 0, 84), (0, 0, 58), u), fov=76)
def c_ball(s, d): u = sm(s / d); return dict(eye=lerp((1.6, -5.4, 2.0), (1.1, -4.9, 1.7), u), tgt=(0, 0, 1.25), fov=56)
def c_piano(s, d): u = sm(s / d); return dict(eye=lerp((-2.4, -6.6, 2.3), (-1.7, -5.3, 1.9), u), tgt=lerp((0, 0, 2.0), (0, 0, .95), sm((s - .1) / 1.1)), fov=60)
def c_car(s, d): p = cz('car', s + .15, .3); return dict(eye=lerp((6.6, -12.2, 6.3), (5.2, -11.6, 5.7), s / d), tgt=(p[0] * .5, p[1] * .4, 4.3 + .5 * (p[2] - 4.2)), fov=60)
def c_eleph(s, d): p = cz('elephant', s + .15, .3); u = s / d; return dict(eye=lerp((-6.4, -11.1, 2.4), (-4.7, -8.1, 1.6), sm(u)), tgt=(p[0] * .5, p[1] * .4, max(1.6, 4.0 + .55 * (p[2] - 4.0))), fov=62)
def c_wide(s, d): u = s / d; return dict(eye=lerp((-190, -230, 150.), (-150, -205, 95.), u), tgt=lerp((0, 0, 95), (0, 0, 52), u), fov=66)
def c_under(s, d): u = s / d; return dict(eye=lerp((4.6, -10.5, 1.25), (2.4, -5.6, 1.0), sm(s / 2.)), tgt=lerp((0, 0, 6.5), (0, 0, 1.9), sm(s / 1.8)) if s < 2.7 else lerp((0, 0, 1.9), (0, 0, 3.7), sm((s - 2.7) / 1.8)), fov=74)
def c_up(s, d): p = cz('jumbo', 8.55 + s, .3); u = s / d; return dict(eye=lerp((118, -96, 150), (84, -92, 196), sm(u)), tgt=lerp((0, 0, 70), p, sm((s + .5) / 1.6)), fov=58)
G1, G2 = 'garden', 'jumbo'
#        (shot, set, simulation, seconds, simulated second at the start, playback speed, camera)
SHOTS = [('hook', 'city', 'jumbo', 2.0, 4.25, 1., c_hook), ('ball', 'garden', 'ball', 2.3, .22, 1., c_ball), ('piano', 'garden', 'piano', 3.3, .30, 1., c_piano), ('car', 'field', 'car', 4.0, .30, 1., c_car), ('elephant', 'field', 'elephant', 3.9, .35, 1., c_eleph), ('wide', 'city', 'jumbo', 2.6, 3.65, 1., c_wide), ('under', 'city', 'jumbo', 4.7, 6.25, .5, c_under), ('up', 'city', 'jumbo', 3.6, 8.55, 1., c_up)]
A0 = {}; FR = []
for n_, env, k_, d_, t0, sp, c_ in SHOTS:
    A0[n_] = len(FR) / FPS; m = round(d_ * FPS); FR += [(n_, env, k_, i / FPS, d_, t0 + i / FPS * sp, sp, c_) for i in range(m)]
N = len(FR)
def cam(f, q=0.): n, _, k, s, d, _, _, c = FR[f]; r = dict(c(max(0., s + q / FPS), d)); r['eye'], r['tgt'], r['fov'] = np.array(r['eye'], float), np.array(r['tgt'], float), float(r['fov']); return r
if __name__ == '__main__': print(N, N / FPS, {k: round(v, 2) for k, v in A0.items()})
