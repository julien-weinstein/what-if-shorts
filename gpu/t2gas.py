"""Dust, coal dust, diesel fire and smoke of the train crash, fed by the simulated wreck (gpu/trains.py).   python3 gpu/t2gas.py KMH [CELL FRAMES]   -> out/tt/gasKMH/NNNN.npz, one per saved step
Picture axes: x along the track, y across, z up. Dust: where broken steel ploughs the ground. Black: spilled coal. Fire: a locomotive's 15,000 litres of diesel, let go when the locomotive has been crushed."""
import sys, os, time, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']; import numpy as np; os.environ.setdefault('NUMBA_NUM_THREADS', '4'); import firesim as FS; from numba import njit
SW = lambda X: np.stack([X[..., 1], -X[..., 0], X[..., 2]], -1); FUEL = {50: 0, 100: 0, 200: 25, 400: 90, 800: 140, 1600: 170, 3200: 190}
@njit(cache=True)
def put(F, W, I, w, v): 
    for k in range(len(I)):
        i, j, l = I[k]
        if 0 <= i < F.shape[0] and 0 <= j < F.shape[1] and 0 <= l < F.shape[2]: F[i, j, l] += w[k] * v[k]; W[i, j, l] += w[k]
if __name__ == '__main__':
    k = int(sys.argv[1]); os.path.exists(f'out/tt/gas{k}.skip') and sys.exit('skipped'); h = float(sys.argv[2]) if len(sys.argv) > 2 else .9; d = f'out/tt/{k}'; o = f'out/tt/gas{k}'; os.makedirs(o, exist_ok=True); M = np.load(d + '/mesh.npz'); FT = float(M['FT']); v0 = float(M['v0']); side, veh, part, F = M['side'], M['veh'], M['part'], M['F']; N = sum(q[0].isdigit() for q in os.listdir(d)); N = min(N, int(sys.argv[3])) if len(sys.argv) > 3 else N
    def X(i): z = np.load(f'{d}/{min(i, N - 1):04d}.npz'); return SW(z['x'] * .003 + z['c'][side * 100 + veh]), np.unpackbits(z['al'])[:len(F)] == 1
    s = FS.Sim((-72, -38, 0), (72, 38, 62), h, .30); s.N = np.clip(1 + .7 * s.noise(7, 3), .12, 3).astype('f4'); s.dr = .4; s.du = np.zeros(s.n, 'f4'); gx = [q[..., :] for q in s.X]; r = np.random.default_rng(4); P = dict(tau=.40, E=6., Tb=2150., cool=.12, sy=2.2, eps=.35, size=6., amp=40.); sub = max(1, math.ceil(FT / .03)); dt = FT / sub
    pk = np.flatnonzero(r.random(len(side)) < .5); coal = part[pk] == 7; loc = [(q, np.flatnonzero((side == q[0]) & (veh == q[1]) & (part != 7))) for q in ((a, b) for a in (0, 1) for b in range(3))]; L0 = {}; rel = {}; x0, _ = X(0); PH = 1.; ph = [-1, -1]; C = [[np.broadcast_to(a, s.T.shape).astype('f4').copy() for a in s.X] for _ in (0, 1)]; tmp = np.empty_like(s.T); t = 0.; T0 = time.time(); print(k, s.n, 'frames', N, 'x', sub, flush=True)
    for q, w in loc: L0[q] = np.ptp(np.percentile(x0[w, 0], (2, 98)))
    for i in range(N):
        m = s.so > .005
        if m.any():
            e_ = [np.flatnonzero(m.any(axis=tuple(j for j in range(3) if j != a))) for a in range(3)]; Q = tuple(slice(max(0, e[0] - 2) // 2 * 2, e[-1] + 3) for e in e_); D = [np.stack([(C[m_][a] - s.X[a])[Q][::2, ::2, ::2] for a in range(3)]).astype('f2') for m_ in (0, 1)]; g = [(t / PH + .5 * m_) % 1. for m_ in (0, 1)]
            np.savez_compressed(f'{o}/{i:04d}.npz', T=(np.round(s.T[Q] / 4) * 4).astype('f2'), so=np.round(s.so[Q], 3).astype('f2'), du=np.clip(np.round((s.du[Q] / (s.so[Q] + 1e-4))[::2, ::2, ::2], 2), 0, 1).astype('f2'), lo=s.lo + [e.start * h for e in Q], h=h, d0=np.round(D[0], 1), d1=np.round(D[1], 1), wt=1 - 2 * abs(g[0] - .5), cyc=ph)
        else: np.savez_compressed(f'{o}/{i:04d}.npz', T=np.full((4, 4, 4), 290, 'f2'), so=np.zeros((4, 4, 4), 'f2'), lo=s.lo, h=h)
        x1, al = X(i + 1); v = (x1 - x0) / FT; own = np.where(side == 0, 1, -1) * v0; hurt = np.linalg.norm(v - np.c_[own, 0 * own, 0 * own], axis=1) > .12 * v0; dead = np.zeros(len(side), bool); dead[F[~al].ravel()] = True; p = x1[pk]; vp = v[pk]; hp = hurt[pk]; low = p[:, 2] < 1.6; W = np.zeros(s.n, 'f4'); U = [np.zeros(s.n, 'f4') for _ in range(3)]; I = np.floor((p - s.lo) / h).astype('i8'); w = (hp * 1.).astype('f4'); [put(U[a], W, I, w, vp[:, a].astype('f4')) for a in range(3)]; W /= 3; q_ = W > 0
        # dust by speed over the ground, coal dust from spilled loads, chips from torn plates
        sp = np.linalg.norm(vp, axis=1); S = np.zeros(s.n, 'f4'); Du = np.zeros(s.n, 'f4'); Z_ = np.zeros(s.n, 'f4'); one = np.ones(len(pk), 'f4'); dust = (hp & low & ~coal) * np.minimum(sp / 25, 1.5) * .10 + (dead[pk] & hp) * .02; cd = (coal & hp) * np.minimum(sp / 20, 1.5) * .05; put(Du, Z_, I, dust.astype('f4'), one); put(S, Z_, I, cd.astype('f4'), one); rate = FT * 14; from scipy.ndimage import gaussian_filter as gf; Du = np.minimum(gf(Du, 1.) * 9, 1.4); S = np.minimum(gf(S, 1.) * 9, 1.4)
        for (q, w_) in loc:
            c = np.percentile(x1[w_], (2, 50, 98), axis=0)
            if q not in rel and FUEL[k] and (c[2, 0] - c[0, 0]) < .72 * L0[q]: rel[q] = t
        for j in range(sub):
            t += dt; f = dt / FT; s.so += (Du + S) * rate * f; s.du += Du * rate * f; m = np.minimum(.6, W * .12 * min(1, dt * 60)) * q_
            for A, a in ((s.u, 0), (s.v, 1), (s.w, 2)): vv = np.clip(U[a] / np.maximum(W, 1e-3), -70, 70); A += m * (vv * .55 - A) * (np.abs(vv) > 1.)
            for q, w_ in loc:
                if q not in rel: continue
                a = t - rel[q]; am = FUEL[k] * (math.exp(-max(0, a - dt) / .16) - math.exp(-a / .16)) * .8 + FUEL[k] * .2 * dt / 3 * (a < 3)
                if am < .02: continue
                B = r.choice(w_, 14); 
                for b in B:
                    c = x1[b] + r.normal(0, .8, 3); c[2] = max(c[2], .8); R = r.uniform(1.6, 3.4); G = np.exp(-((s.X[0] - c[0]) ** 2 + (s.X[1] - c[1]) ** 2 + (s.X[2] - c[2]) ** 2) / (.6 * R * R)).astype('f4'); add = G * (am / 14 / max(1e-3, G.sum() * h ** 3)); s.fu = np.minimum(1.6, s.fu + add); mm = np.clip(add * 14, 0, .6); s.T += np.maximum(0, 1600 - s.T) * mm; s.so += add * .2; s.w += mm * (r.uniform(2, 14) - s.w) * .5; s.v += mm * (r.normal(0, 9) - s.v) * .5
            FS.adv(s.du, s.u, s.v, s.w, dt / h, 0, 0, 0, tmp); s.du, tmp = tmp, s.du; s.step(dt, **P); s.so = np.minimum(s.so, 2.5); s.du = np.minimum(s.du, s.so); spd = np.sqrt(s.u ** 2 + s.v ** 2 + s.w ** 2); l = np.minimum(1, 85 / np.maximum(spd, 1e-3)); s.u *= l; s.v *= l; s.w *= l
            for m_ in (0, 1):
                cy = int(t / PH + .5 * m_)
                if cy != ph[m_]: ph[m_] = cy; C[m_] = [np.broadcast_to(a, s.T.shape).astype('f4').copy() for a in s.X]
                for a in range(3): FS.adv(C[m_][a], s.u, s.v, s.w, dt / h, 0, 0, 0, tmp); C[m_][a], tmp = tmp, C[m_][a]
        x0 = x1
        if i % 20 == 0 or i == N - 1: b = s.so > .03; hot = s.T > 1000; print(i, 't %.2f' % t, 'released', len(rel), 'hot %.0f m3' % (hot.sum() * h ** 3), 'haze %.0f' % (b.sum() * h ** 3), 'top %.0f' % ((np.flatnonzero(b.any((0, 1))).max() * h) if b.any() else 0), 'Tmax %.0f' % s.T.max(), '%.0f s' % (time.time() - T0), flush=True)
    print('DONE')
