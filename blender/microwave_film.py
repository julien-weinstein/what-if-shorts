# Shot list for "What if your microwave kept getting bigger?" (shared by microwave.py = Blender sets, and microwave_post.py = fire, text, sound).  1080x1920, 30 fps.
import math, numpy as np
FPS = 30; lerp = lambda a, b, u: np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u
SLOW = .6      # the rocket blast plays at one steady 60 % speed
def sm(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
SG, SC_, SK_, SR, SM = .5, 1.0, 8.5, 150., 4.45       # oven widths: metres; the last in Moon radii (x 1,737 km = 7,700 km)
CAR_T, CORN0, ROCK_T, COOK0, COOK1 = 2.75, .15, 3.35, 2.3, 6.5      # blast time in the car shot; simulated second the corn shot starts at; rocket blast; Moon cooking from..to
def shake(s, t0, a, k=3.2):
    q = s - t0; return a * math.exp(-q * k) * np.array([math.sin(s * 71), math.sin(s * 57 + 1), math.sin(s * 63 + 2)]) if q > 0 else np.zeros(3)
def c_hook(s, d): u = s / d; return dict(eye=lerp((1.2, -7.4, 2.5), (.4, -6.6, 2.4), u), tgt=lerp((-1.1, 0, 2.15), (-1.1, 0, 2.05), u), fov=54)
def c_grape(s, d): u = sm(s / 1.1); v = s / d; return dict(eye=lerp((.06, -1.45, .34), (-.045, -.36 + .02 * v, .092), u), tgt=lerp((-.03, 0, .16), (-.059, 0, .078), u), fov=lerp(48, 40, u))
def c_corn(s, d): u = sm((s - 2.4) / 1.6); return dict(eye=lerp((-.02, -2.15, .50), (.12, -3.15, .55), u), tgt=lerp((-.05, 0, .26), (-.02, -.1, -.10), u), fov=48)
def c_car(s, d): u = sm(s / d); e = lerp((3.6, -25., 2.5), (2.6, -26.5, 2.8), u) + shake(s, CAR_T, .32); return dict(eye=e, tgt=lerp((.3, 0, 4.2), (.3, 0, 4.4), u) + shake(s + 1, CAR_T + 1, .25), fov=47)
def c_rocket(s, d): u = s / d; w = ROCK_T + 430 / 340. / SLOW; e = lerp((60, -430, 9), (52, -422, 9.5), u) + shake(s, w, 2.2, 1.7); return dict(eye=e, tgt=lerp((0, 0, 70), (0, 0, 98), sm((s - 1.6) / 3.5)) + shake(s + 1, w + 1, 7., 1.7), fov=36 + 7 * sm((s - 1.6) / 2.2))
def c_moon(s, d): u = sm(s / 2.6); v = sm((s - COOK1) / 1.6); e = lerp(lerp((3.2, -13.2, 3.9), (1.0, -11.3, 2.5), u), (.1, -9.6, 2.0), v); return dict(eye=e, tgt=lerp(lerp((-.9, 0, 3.0), (-.12, 0, 1.9), u), (-.45, 0, 1.75), v), fov=46)
SHOTS = [('hook', 'car', 1.9, c_hook), ('grape', 'grape', 4.1, c_grape), ('corn', 'corn', 6.6, c_corn), ('car', 'car', 6.1, c_car), ('rocket', 'rocket', 7.8, c_rocket), ('moon', 'moon', 10.2, c_moon)]
A0 = {}; FR = []
for n_, env, d_, c_ in SHOTS:
    A0[n_] = len(FR) / FPS; k = round(d_ * FPS); FR += [(n_, env, i / FPS, d_, c_) for i in range(k)]
N = len(FR)
if __name__ == '__main__': print(N, N / FPS, {k: round(v, 2) for k, v in A0.items()})
