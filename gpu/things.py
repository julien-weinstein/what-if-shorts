# Things to crush, built from sheets and blocks (gpu/crush.py). Every builder: thing(h) -> arrays, sitting on z = 0, long side along y.
import numpy as np, math
from crush import Body
import os; C = float(os.environ.get('CW', 280.))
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
    for s in (-1, 1):      # the frame: sills, side members, pillars, roof rails
        for a, b in [((.78, -1.0, .30), (.78, 1.0, .30)), ((.45, -2.0, .45), (.45, 2.0, .45)), ((.76, -1.0, .90), (.60, -.35, 1.38)), ((.80, -.02, .30), (.60, -.02, 1.40)), ((.80, .98, .30), (.60, .98, 1.38)), ((.60, -.35, 1.38), (.60, 1.05, 1.38)), ((.78, -1.0, .30), (.76, -1.0, .90)), ((.60, 1.05, 1.38), (.74, 1.7, .95)), ((.80, -1.9, .72), (.78, -1.0, .80))]: S.tube([s * a[0], *a[1:]], [s * b[0], *b[1:]], 1.6 * h + .014, h, 45., C, 2, y=.03, b=.3, bend=1.)
    for y, z in ((-2.0, .5), (-1.0, .32), (-1.0, .88), (0., .28), (1., .28), (2.0, .5), (-.35, 1.38), (1.05, 1.38)): S.tube([-.72 if z < 1 else -.6, y, z], [.72 if z < 1 else .6, y, z], 1.6 * h + .014, h, 45., C, 2, y=.03, b=.3, bend=1.)
    for y in (-.25, .75):
        for s in (-1, 1): S.panel([s * .38 - .25, y, .5], [.5, 0, 0], [0, .5, 0], h, 9., C * .6, 2, y=.1, b=.8); S.panel([s * .38 - .25, y + .5, .5], [.5, 0, 0], [0, .15, .65], h, 9., C * .6, 2, y=.1, b=.8)
    S.weld(h, C); A = S.arrays(); q = 1300. / A['M'].sum(); A['M'] *= q; A['k'] *= q; return A
def tank(h):      # 7.4 m tank, ~50 t: armour is thick plate, so it is heavy and very strong. parts: 0 paint, 2 tracks, 4 engine, 5 bare steel
    S = Body(); a = dict(y=.03, b=.35, bend=1.2); c = C * 1.9; W = 1.75
    P = [(-3.6, .75), (-3.3, .45), (3.2, .45), (3.7, .95), (2.6, 1.55), (-3.4, 1.55)]; P.append(P[0])
    for s in (-1, 1): S.panel([s * 1.05, -3.3, .5], [0, 6.2, 0], [0, 0, 1.0], h, 420., c, 0, **a)
    for (y0, z0), (y1, z1) in zip(P[:-1], P[1:]): S.panel([-W if z0 > 1.5 and z1 > 1.5 else -1.05, y0, z0], [2 * W if z0 > 1.5 and z1 > 1.5 else 2.1, 0, 0], [0, y1 - y0, z1 - z0], h, 420., c, 0, **a)
    for s in (-1, 1):      # tracks and wheels
        q = [(-3.0, .02), (2.9, .02), (3.6, .55), (3.3, 1.0), (-3.3, 1.0), (-3.6, .5)]; q.append(q[0])
        for (y0, z0), (y1, z1) in zip(q[:-1], q[1:]): S.panel([s * 1.4 - .32, y0, z0], [.64, 0, 0], [0, y1 - y0, z1 - z0], h, 260., c, 2, **a)
        for y in np.linspace(-2.7, 2.7, 7): S.tube([s * 1.4 - .22, y, .42], [s * 1.4 + .22, y, .42], .37, h, 160., c, 5, **a); S.panel([s * 1.62, y - .26, .16], [0, .52, 0], [0, 0, .52], h, 160., c, 5, **a)
    loft(S, [-1.7, -1.3, .6, 1.5], [.9, 1.25, 1.25, .75], [1.58, 1.58, 1.58, 1.62], [2.25, 2.4, 2.4, 2.1], h, 480., c, 0, **a); S.panel([-1.1, -1.6, 1.62], [2.2, 0, 0], [0, 0, .65], h, 480., c, 0, **a); S.panel([-.75, 1.5, 1.66], [1.5, 0, 0], [0, 0, .42], h, 480., c, 0, **a)
    S.tube([0, 1.45, 1.95], [0, 5.6, 2.0], [.13, .10, .09, .09], h * .7, 500., c, 0, y=.03, b=.35, bend=1.2); S.solid([-.7, -3.1, .6], [.7, -1.7, 1.35], 1.8 * h, 3500., c, 4, y=.03, b=.3); S.tube([-.4, -.5, 2.4], [-.4, -.5, 2.6], .3, h, 200., c, 0, **a)
    S.weld(h, c, b=.25); return S.arrays()
def jet(h, L=70.7):      # jumbo jet, 70.7 m long, 64 m wing, ~180 t empty (h about 0.2). parts: 0 white, 1 windows, 6 stripe, 5 engine metal, 4 core
    S = Body(); q = L / 70.7; ys = np.array([-35, -33.5, -30, -24, -14, 14, 24, 32, 35.3]) * q; loft(S, list(ys), [.4 * q, 1.7 * q, 2.8 * q, 3.25 * q, 3.25 * q, 3.25 * q, 2.6 * q, 1.1 * q, .3 * q], [v * q for v in (4.2, 3.0, 2.2, 2., 2., 2., 2.9, 4.8, 5.8)], [v * q for v in (5.2, 7.4, 9.4, 9.8, 9.0, 8.6, 8.4, 7.6, 6.9)], h, 32., C, 0, p=2.4); X, K = S.X[-1], S.K[-1]; z = X[:, 2] / q; K[(abs(z - 6.) < .22) & (abs(X[:, 0]) > 2.2 * q) & (np.floor(X[:, 1] / (1.1 * q)) % 2 == 0)] = 1; K[(z > 4.6) & (z < 5.2)] = 6
    S.panel([-3 * q, -28 * q, 4.6 * q], [6 * q, 0, 0], [0, 54 * q, 0], h, 40., C, 2)
    def wing(o, u, v0, v1, th, rho, pt=0):      # tapered box: root corner o, span u, root chord v0, tip chord v1, thickness th
        o, u, v0, v1 = (np.asarray(x, float) * q for x in (o, u, v0, v1)); nu, nv = int(np.linalg.norm(u) / h) + 1, int(np.linalg.norm(v0) / h) + 1; a = np.linspace(0, 1, nu)[:, None, None]; b = np.linspace(0, 1, nv)[None, :, None]; n = np.cross(u, v0); n /= np.linalg.norm(n)
        for s in (-1, 1): S.patch(o + a * u + b * ((1 - a) * v0 + a * v1) + n * s * th * q / 2 * (1 - .75 * a) * np.sqrt(np.maximum(0, 4 * b * (1 - b))) , rho, C, pt)
    for s in (-1, 1):
        wing([s * 2.6, -9, 3.0], [s * 29.5, 17, 2.6], [0, 14.5, 0], [0, 4.2, 0], 1.7, 48.); wing([s * 1.2, 27.5, 6.2], [s * 10, 6.2, .8], [0, 7.2, 0], [0, 2.4, 0], .7, 34.)
        for d in (11.7, 21.): x, y, z = s * d * q, (-10.5 + (d - 2.6) * .576) * q, (1.7 + (d - 2.6) * .088) * q; S.tube([x, y, z], [x, y + 5.6 * q, z], [1.35 * q, 1.45 * q, 1.3 * q, .8 * q], h, 60., C, 5); S.solid([x - .6 * q, y + .8 * q, z - .6 * q], [x + .6 * q, y + 4.6 * q, z + .6 * q], 1.7 * h, 900., C, 4); S.panel([x, y + 2.5 * q, z + 1.3 * q], [0, 4 * q, 0], [0, 1.5 * q, 1.0 * q], h, 80., C, 0)
    wing([0, 23.5, 7.6], [0, 8.5, 11], [0, 10.5, 0], [0, 4., 0], .8, 36., 6); S.weld(h, C, reach=1.6); return S.arrays()
