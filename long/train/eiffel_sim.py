# The Eiffel Tower standing over the track: 7,300 t of iron (10,100 t with everything), its two near legs on the rails.   -> out/tn/eiffel.npz
from core import *
H_ = np.array([0, 57.6, 115.7, 190, 276, 300.]); OUT_ = np.array([62.4, 35.3, 20.4, 9.6, 5., 1.6]); LEG = np.array([25., 15.5, 10.6, 9.6, 5., 1.6])      # half width of the tower; width of one leg
BB = [0]
def prof(z): from scipy.interpolate import PchipInterpolator as P; return P(H_, OUT_)(z), P(H_, LEG)(z)
def build():
    N, E = [], []; seen = {}
    def node(p):
        k = tuple(np.round(p, 2))
        if k not in seen: seen[k] = len(N); N.append(np.array(p, float))
        return seen[k]
    def beam(a, b, A, kind, mx):      # split into pieces no longer than mx; A = iron cross-section m2
        a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.ceil(np.linalg.norm(b - a) / mx))); q = [node(a + (b - a) * i / n) for i in range(n + 1)]; BB[0] += 1; E.extend([(q[i], q[i + 1], A, kind, 0, BB[0]) for i in range(n)]); E.extend([(q[i], q[i + 2], A, kind, 1, BB[0]) for i in range(n - 1)]); n > 1 and E.append((q[0], q[-1], A, kind, 2, BB[0]))
    zs = [0, 9, 18, 27, 36, 45, 54, 60, 70, 80, 90, 100, 110, 118, 128, 139, 150, 162, 175, 188, 200, 212, 224, 236, 248, 262, 276, 288, 300.]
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
if __name__ == '__main__':
    P, E = build(); I = np.array([e[:2] for e in E]); A = np.array([e[2] for e in E]); kind = np.array([e[3] for e in E]); ax_ = np.array([e[4] for e in E]); aux = ax_ > 0; bm = np.array([e[5] for e in E]); L = np.linalg.norm(P[I[:, 0]] - P[I[:, 1]], axis=1); iron = 7800 * (A * L)[~aux].sum(); print('nodes', len(P), 'pieces', (~aux).sum(), 'iron before scaling t', round(iron / 1e3)); A = A * 7.3e6 / iron; m = np.zeros(len(P)); w = 7800 * A * L
    for a in (0, 1): np.add.at(m, I[~aux, a], w[~aux] / 2)
    z = P[:, 2]; fl = np.zeros(len(P))
    for q, t in ((60, 1300e3), (118, 900e3), (276, 300e3), (54, 300e3)): k = abs(z - q) < .5; fl[k] += t / k.sum()
    m += fl; m = np.maximum(m, 60.); P[:, 1] -= 28. if 'drop' in sys.argv else 50.; F = A * 240e6 * np.choose(ax_, [1., .25, .8]); g = np.random.default_rng(2); W = World(); o = g.permutation(len(I)); print('mass t', round(m.sum() / 1e3))      # track runs under the middle of the two legs at +y
    W.add(P, m, .35, awake=True, E=I[o], F=F[o] * np.exp(.15 * g.normal(size=len(I))), lo=.5, hi=np.where(aux[o], 1.5, 1.13)); W.meta['eiffel'] = dict(I=I[~aux], kind=kind[~aux], A=A[~aux], map=np.flatnonzero(~aux), o=o); foot = P[:, 2] < .1; r0 = W.ready
    def ready(): r0(); W.rest[:] = np.where(W.X0[:, 2] < .1, 0., .3); return W
    cut = (P[I[:, 0], 2] < 9.5) & (P[I[:, 1], 2] < 9.5) & (P[I].mean(1)[:, 1] > -28) if 'drop' in sys.argv else np.zeros(len(I), bool)      # the demolition crew takes the bottom 9 m out of the two legs nearest the track
    W.ready = ready; OK = []; inv = np.argsort(o)
    def af(s, t, tr): k = s.ok[inv]; gone = np.zeros(bm.max() + 1, bool); gone[bm[~aux & ~k]] = True; L_ = s.L[inv]; gone[bm[(ax_ == 2) & (L_ < .93 * s.L0[inv])]] = True; kill = np.zeros(len(o), bool); kill[inv] = (ax_ == 2) & gone[bm]; s.ok &= ~kill; s.ok &= ~(cut[o] & (t >= .5)); OK.append(k[~aux].copy()); q = foot & (s.X[:, 2] < .4) & (abs(s.X[:, 0] - s.X0[:, 0]) + abs(s.X[:, 1] - s.X0[:, 1]) < .3); s.m[:] = np.where(q, 1e9, m)
    T = float(sys.argv[1]) if len(sys.argv) > 1 else 22.; mode = sys.argv[2] if len(sys.argv) > 2 else ''; still = mode == 'still'; drop_ = mode == 'drop'; W.go('eiffel_' + mode if mode else 'eiffel', T, -400. if still else -190. if drop_ else -120., dt=1 / 9000, it=1, mu=.1, bo=.6, fps=30, after=af, rel=99.); print('highest point', W.O[-1][:, 2].max().round(1), 'broken pieces', (~OK[-1]).sum()); np.savez_compressed('out/tn/eiffel_ok{}.npz'.format(mode)+'', ok=np.array(OK))
