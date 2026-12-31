# The Eiffel Tower's frame as nodes and bars (copied from long/train/eiffel_sim.py)
import numpy as np
H_ = np.array([0, 57.6, 115.7, 190, 276, 300.]); OUT_ = np.array([62.4, 35.3, 20.4, 9.6, 5., 1.6]); LEG = np.array([25., 15.5, 10.6, 9.6, 5., 1.6])      # half width of the tower; width of one leg
BB = [0]
def prof(z): from scipy.interpolate import PchipInterpolator as P; return P(H_, OUT_)(z), P(H_, LEG)(z)
def build(fine=False):
    N, E = [], []; seen = {}
    def node(p):
        k = tuple(np.round(p, 2))
        if k not in seen: seen[k] = len(N); N.append(np.array(p, float))
        return seen[k]
    def beam(a, b, A, kind, mx):      # split into pieces no longer than mx; A = iron cross-section m2
        a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.ceil(np.linalg.norm(b - a) / mx))); q = [node(a + (b - a) * i / n) for i in range(n + 1)]; BB[0] += 1; E.extend([(q[i], q[i + 1], A, kind, 0, BB[0]) for i in range(n)]); E.extend([(q[i], q[i + 2], A, kind, 1, BB[0]) for i in range(n - 1)]); n > 1 and E.append((q[0], q[-1], A, kind, 2, BB[0]))
    zs = [0, 9, 18, 27, 36, 45, 54, 60, 70, 80, 90, 100, 110, 118, 128, 139, 150, 162, 175, 188, 200, 212, 224, 236, 248, 262, 276, 288, 300.]
    if fine: zs = sorted(zs + [(a + b) / 2 for a, b in zip(zs, zs[1:])])
    mx = lambda z: 2.0 if z < 19 else 5.
    def legc(z, sx, sy): o, w = prof(z); i = max(o - w, 0); return [np.array([sx * a, sy * b, z]) for a, b in ((o, o), (o, i), (i, i), (i, o))]
    for a, (z0, z1) in enumerate(zip(zs[:-1], zs[1:])):
        four = z0 < 188
        for sx, sy in ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if four else [(0, 0)]):
            if four: P, Q = legc(z0, sx, sy), legc(z1, sx, sy)
            else: o, q = float(prof(z0)[0]), float(prof(z1)[0]); P = [np.array([a_ * o, b_ * o, z0]) for a_, b_ in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; Q = [np.array([a_ * q, b_ * q, z1]) for a_, b_ in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
            s = 1. if z0 < 60 else .62 if z0 < 118 else .34 if z0 < 190 else .28 if z0 < 276 else .06
            for i in range(4): beam(P[i], Q[i], .115 * s, 0, mx(z0)); j = (i + 1) % 4; beam(P[i], Q[j], .034 * s, 1, mx(z0)); beam(P[j], Q[i], .034 * s, 1, mx(z0)); beam(Q[i], Q[j], .034 * s, 1, mx(z1))
            beam(Q[0], Q[2], .02 * s, 1, 5.); beam(Q[1], Q[3], .02 * s, 1, 5.)
    for z, d in ((54, 6.), (60, 0), (110, 5.), (118, 0), (150, 0)):      # floors: girders between the legs
        o, w = [float(q) for q in prof(z)]; i = o - w
        for ax in (0, 1):
            for v in (o, i, -i, -o):
                a, b = np.array([-i, v, z]), np.array([i, v, z]); a, b = (a, b) if ax == 0 else (a[[1, 0, 2]], b[[1, 0, 2]]); beam(a, b, .07 if z < 100 else .045, 0, 5.)
    for sx, sy, ax in ((1, 0, 0), (-1, 0, 0), (0, 1, 1), (0, -1, 1)):      # the arches under the first floor
        t = np.linspace(0, 1, 13); o18 = float(prof(15.)[0] - prof(15.)[1]); u = np.linspace(-o18, o18, 13); z = 15 + 36 * np.sqrt(np.clip(1 - (u / o18) ** 2, 0, 1)); q = [np.array([(sx * float(prof(zz)[0]) if ax == 0 else uu), (uu if ax == 0 else sy * float(prof(zz)[0])), zz]) for uu, zz in zip(u, z)]
        for a, b in zip(q[:-1], q[1:]): beam(a, b, .03, 2, 5.)
    return np.array(N), E
