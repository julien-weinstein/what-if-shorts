# Shot list for "What if a water balloon kept getting BIGGER?" (shared by balloon.py = Blender sets, balloon_post.py = mist, text, sound).  1080x1920, 30 fps.
import math, numpy as np
FPS = 30; lerp = lambda a, b, u: np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u
def sm(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
# per size: playback speed, speed of the balloon at simulated frame 0, frames simulated, where it stands in its set (turned 90 degrees on the street)
SIM = dict(head=dict(sp=1 / 12, V=5.4, n=105, at=(9., 47., 0), rot=1), car=dict(sp=1 / 4., V=24., n=140, at=(0, 0, 0), rot=1), house=dict(sp=1., V=17., n=98, at=(24., 84., 0), rot=1), bowl=dict(sp=2., V=40., n=170, at=(0, 0, 0), rot=0), city=dict(sp=4., V=0., n=253, at=(0, 0, 0), rot=0))
def W(k, P):      # simulation axes -> set axes
    P = np.asarray(P, float); return (np.stack([-P[..., 1], P[..., 0], P[..., 2]], -1) if SIM[k]['rot'] else P) + SIM[k]['at']
def Wv(k, V): V = np.asarray(V, float); return np.stack([-V[..., 1], V[..., 0], V[..., 2]], -1) if SIM[k]['rot'] else V
def shake(q, a, k=3.2): return a * math.exp(-q * k) * np.array([math.sin(q * 71), math.sin(q * 57 + 1), math.sin(q * 63 + 2)]) if q > 0 else np.zeros(3)
# cameras in simulation axes; s = seconds into the shot, d = its length
def c_hook(s, d): u = s / d; return dict(eye=lerp((330, -1990, 62), (300, -1900, 66), u), tgt=lerp((0, 0, 560), (0, 0, 470), u), fov=54)
def c_head(s, d): u = sm(s / d); return dict(eye=lerp((.40, -1.12, 1.70), (.18, -1.02, 1.66), u), tgt=(0, 0, 1.63), fov=36, ap=.006, foc=1.12)
def c_car(s, d): u = sm(s / d); return dict(eye=lerp((3.3, -6.6, 3.7), (2.2, -7.0, 3.3), u) + shake(s - .55, .03), tgt=lerp((-.15, 0, 1.5), (-.05, 0, .95), sm(s / 1.2)), fov=50)
def c_house(s, d): u = sm(s / d); return dict(eye=lerp((9, -25.5, 3.6), (6, -26, 4.4), u) + shake(s - .7, .12), tgt=lerp((0, 0, 8.6), (0, 0, 5.6), sm((s - .3) / 1.3)), fov=lerp(50, 47, u))
def c_bowl(s, d): u = sm(s / d); return dict(eye=lerp((170, -400, 150), (90, -430, 190), u), tgt=lerp((0, 0, 52), (0, -10, 10), sm((s - .4) / 2.2)), fov=34)
def c_city(s, d): u = s / d; return dict(eye=lerp((1450, -3150, 820), (1100, -3350, 1080), u), tgt=lerp((0, 0, 170), (0, -350, 60), sm(s / 4.)), fov=40)
def c_roof(s, d): u = s / d; return dict(eye=(ROOF[0] + 1.15, ROOF[1] - lerp(6.6, 5.6, u), ROOF[2] + 1.75), tgt=lerp((0, 0, 560), (0, 0, 215), sm((s - .2) / 2.7)), fov=60)
ROOF = (0., -1302., 27.)      # top of the building the sunbather is on
#        (shot, set, simulation, seconds, simulated film-frame at the start (negative = still falling), camera)
SHOTS = [('hook', 'town', 'city', 1.9, 0, c_hook), ('head', 'street', 'head', 3.9, -14, c_head), ('car', 'street', 'car', 4.9, -15, c_car), ('house', 'street', 'house', 118 / 30, -20, c_house), ('bowl', 'arena', 'bowl', 6.1, -14, c_bowl), ('roof', 'town', 'city', 98 / 30, 8, c_roof), ('city', 'town', 'city', 149 / 30, 104, c_city)]
A0 = {}; FR = []
for n_, env, k_, d_, f0, c_ in SHOTS:
    A0[n_] = len(FR) / FPS; m = round(d_ * FPS); FR += [(n_, env, k_, i / FPS, d_, f0 + i, c_) for i in range(m)]
N = len(FR)
def cam(f, q=0.):      # camera of film frame f (+ q frames) in set axes
    n, _, k, s, d, _, c = FR[f]; r = dict(c(max(0., s + q / FPS), d)); r['eye'] = W(k, r['eye']); r['tgt'] = W(k, r['tgt']); r['fov'] = float(r['fov']); return r
if __name__ == '__main__':
    print(N, N / FPS, {k: round(v, 2) for k, v in A0.items()}); [print(n, 'last sim frame', f0 + round(d * FPS) - 1, 'of', SIM[k]['n']) for n, e, k, d, f0, c in SHOTS]
