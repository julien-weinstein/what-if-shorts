# Shot list for "What if your washing machine never stopped speeding up?" (#192).  1080x1920, 30 fps.
import math, numpy as np
FPS = 30; lerp = lambda a, b, u: np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u
def sm(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
HOME, ROAD = (-16.3, 50., 0.), (0., 20., 0.)      # where the simulations stand on the street: every one is turned 90 degrees (its -y faces the road)
def W(P, at): P = np.asarray(P, float); return np.stack([-P[..., 1], P[..., 0], P[..., 2]], -1) + at
def shake(q, a, k=4.): return a * math.exp(-q * k) * np.array([math.sin(q * 71), math.sin(q * 57 + 1), math.sin(q * 63 + 2)]) if q > 0 else np.zeros(3)
Z_ = np.load('out/wm/street.npz'); SP = Z_['P']; SDT = float(Z_['dt'])
def cen(t, w=.35): i = np.clip(((t + np.linspace(-w, w, 15)) / SDT).astype(int), 0, len(SP) - 1); return SP[i].mean(0)
_w = np.load('out/wm/wall.npz'); WP, WDT = _w['P'], float(_w['dt'])
def wcen(t, w=.18): i = np.clip(((t + np.linspace(-w, w, 15)) / WDT).astype(int), 0, len(WP) - 1); return WP[i].mean(0)
RZ = np.load('out/wm/rip.npz')['P']
def rp(t): return RZ[int(np.clip(t / 1e-3, 0, len(RZ) - 1))]
def c_hook(s, d): return dict(eye=lerp((2.3, -7.6, 1.0), (1.7, -7.9, .9), s / d) + shake(s - .35, .05), tgt=(.25, -2.2, 1.45), fov=54)
def c_walk(s, d): u = sm(s / d); return dict(eye=lerp((.55, -2.7, 1.15), (.35, -2.9, 1.10), u), tgt=lerp((0, 0, .72), (0, -.1, .66), u), fov=52)
def c_fridge(s, d): u = s / d; return dict(eye=lerp((-.55, -3.2, 1.35), (-.35, -3.45, 1.35), u), tgt=(.12, -.2, 1.12), fov=58)
def c_bolt(s, d): u = s / d; return dict(eye=lerp((1.35, -2.5, .62), (1.05, -2.9, .80), u) + shake(s - 1.31, .02), tgt=(0, -.15, .52), fov=54)
def c_wall(s, d): u = sm(s / d); p = wcen(.02 + s * .5) * [1, 1, 0]; return dict(eye=lerp((-4.4, -10.8, 1.8), (-1.2, -11.6, 1.25), u) + shake(s - .35, .04), tgt=lerp((.2, -2.3, 1.7), p + [0, .4, 1.0], sm((s - .3) / 1.6)), fov=50)
def c_street(s, d): c = cen(s + .1); return dict(eye=(c[0] - 5.2 + .5 * s, 2.2 + .25 * c[1], 1.5), tgt=(c[0] + .6, c[1] * .8, .75 + .35 * c[2]), fov=52)
def c_rip(s, d): u = s / d; return dict(eye=lerp((1.0, -3.7, .75), (.8, -4.2, .65), u), tgt=lerp((0, 0, .75), (-.1, 0, 1.6), sm((s - .5) / 1.8)), fov=48)
def c_sky(s, d): p = rp(.11 + s); u = sm(s / 1.5); return dict(eye=p + lerp((.45, -2.0, .55), (.35, -1.25, 1.75), u), tgt=p + [.12 * u, .15 * u, -.35 * u], fov=lerp(60, 66, u))
def c_sock(s, d): u = sm(s / d); return dict(eye=lerp((.62, -2.7, .60), (.46, -1.15, .42), sm((s - .4) / 2.6)), tgt=lerp((.12, .5, 1.75), (.40, .5, .22), sm((s - .5) / 1.2)), fov=50)
#        (shot, set, simulation, seconds, simulated second at the start, playback speed, camera, place)
SHOTS = [('hook', 'home', 'wall', 1.9, .06, .5, c_hook, HOME), ('walk', 'room', 'walk', 3.7, .80, 1., c_walk, HOME), ('fridge', 'room', 'fridge', 3.9, .55, 1., c_fridge, HOME), ('bolt', 'room', 'bolt', 3.3, .40, 1., c_bolt, HOME), ('wall', 'home', 'wall', 4.0, .02, .5, c_wall, HOME), ('street', 'road', 'street', 4.2, .15, 1., c_street, ROAD), ('rip', 'road', 'rip', 2.4, -.025, .05, c_rip, ROAD), ('sky', 'road', 'sky', 2.4, .11, 1., c_sky, ROAD), ('sock', 'road', 'sock', 3.2, .75, 1., c_sock, ROAD)]
A0 = {}; FR = []
for n_, env, k_, d_, t0, sp, c_, at in SHOTS:
    A0[n_] = len(FR) / FPS; m = round(d_ * FPS); FR += [(n_, env, k_, i / FPS, d_, t0 + i / FPS * sp, sp, c_, at) for i in range(m)]
N = len(FR)
def cam(f, q=0.): n, _, k, s, d, _, _, c, at = FR[f]; r = dict(c(max(0., s + q / FPS), d)); r['eye'], r['tgt'], r['fov'] = W(r['eye'], at), W(r['tgt'], at), float(r['fov']); return r
if __name__ == '__main__': print(N, N / FPS, {k: round(v, 2) for k, v in A0.items()})
