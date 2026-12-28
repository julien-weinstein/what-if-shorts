# Things to crush, built from sheets and blocks (gpu/crush.py). Every builder: thing(h) -> arrays, sitting on z = 0, long side along y.
import numpy as np, math
from crush import Body
C = 130.
def loft(S, ys, w, z0, z1, h, *a, p=5., **k):      # closed shell along y: half width, bottom and top at stations ys, rounded-box sections
    L = ys[-1] - ys[0]; n = int(L / h) + 1; y = np.linspace(ys[0], ys[-1], n); W, A, B = (np.interp(y, ys, q) for q in (w, z0, z1)); per = 2 * (2 * max(w) + max(z1) - min(z0)); m = int(per / h); t = np.linspace(0, 2 * math.pi, 4001); c, s = np.cos(t), np.sin(t); q = (abs(c) ** p + abs(s) ** p) ** (-1 / p); X, Z = q * c * max(w), q * s * (max(z1) - min(z0)) / 2; d = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Z)))]; u = np.interp(np.arange(m) / m * d[-1], d, t); c, s = np.cos(u), np.sin(u); q = (abs(c) ** p + abs(s) ** p) ** (-1 / p); c, s = c * q, s * q
    return S.patch(np.stack([W[:, None] * c, np.repeat(y[:, None], m, 1), ((A + B) / 2)[:, None] + ((B - A) / 2)[:, None] * s], -1), *a, closed=(False, True), **k)
def car(h):      # 4.3 m hatchback, ~1.3 t. parts: 0 paint, 1 glass, 2 dark (underbody, seats), 3 tyre, 4 engine, 5 wheel rim, 6 lamp
    S = Body(); g = loft(S, [-2.15, -2.05, -1.2, 1.3, 2.05, 2.15], [.72, .82, .88, .88, .82, .74], [.42, .30, .24, .24, .30, .45], [.72, .82, .95, .95, .92, .80], h, 14., C, 0); S.panel([-.72, 2.15, .45], [1.44, 0, 0], [0, 0, .35], h, 14., C, 0); S.panel([-.70, -2.15, .42], [1.40, 0, 0], [0, 0, .30], h, 14., C, 0)
    c = loft(S, [-1.05, -.35, .2, 1.05, 1.75], [.80, .70, .68, .70, .78], [.90, .90, .90, .90, .90], [.96, 1.42, 1.46, 1.42, .98], h, 12., C, 0, p=4.); X = S.X[-1]; K = S.K[-1]; K[(X[:, 2] > 1.0) & (X[:, 2] < 1.36)] = 1; pil = (abs(X[:, 1] + .02) < .05) | (abs(X[:, 1] - .98) < .05); K[pil & (abs(X[:, 0]) > .5) & (K == 1)] = 0
    q = S.X[0]; S.K[0][q[:, 2] < .34] = 2; S.K[0][(abs(q[:, 1]) > 2.0) & (q[:, 2] > .60) & (q[:, 2] < .74) & (abs(q[:, 0]) > .45)] = 6
    for y in (-1.33, 1.33):
        for s in (-1, 1): S.tube([s * .62, y, .33], [s * .87, y, .33], .32, h, 30., C * .6, 3, y=.10, b=.6); S.panel([s * .86 - .0, y - .15, .18], [0, .30, 0], [0, 0, .30], h, 25., C, 5); S.panel([s * .63, y - .2, .13], [0, .40, 0], [0, 0, .40], h, 25., C, 5)
        S.tube([-.62, y, .33], [.62, y, .33], .04, h, 60., C, 2)
    S.solid([-.35, -1.85, .35], [.35, -1.25, .80], 1.6 * h, 1100., C, 4)
    for y in (-.25, .75):
        for s in (-1, 1): S.panel([s * .38 - .25, y, .5], [.5, 0, 0], [0, .5, 0], h, 9., C * .6, 2, y=.1, b=.8); S.panel([s * .38 - .25, y + .5, .5], [.5, 0, 0], [0, .15, .65], h, 9., C * .6, 2, y=.1, b=.8)
    S.weld(h, C); return S.arrays()
