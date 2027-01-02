"""Giant redwoods cut by one full turn (64 m blade) for long-form #20.   python gpu/sbwood.py SECONDS  -> out/sb/wood.npz (t, pose of every tree)
Every tree is a stiff trunk with its weight where a real one has it. The blade points a little upwards, so each stump slopes down towards the middle: the butt slides inwards on the molten cut and the crown goes outwards. Trees outside the circle stand; falling ones break on them (they are pushed, not cut through)."""
import numpy as np, math, mujoco, sys, os; R_ = os.path.dirname(os.path.abspath(__file__)) + '/../'; os.chdir(R_)
L, UP, H0, T0, TS = 64., math.radians(7.), 1.35, .6, 1.5      # blade, slope, height of the grip, start, length of the turn
def stand(seed=11):      # where they grow
    r = np.random.default_rng(seed); P = []
    for _ in range(60000):
        d = 128 * math.sqrt(r.random()); a = r.uniform(0, 2 * math.pi); p = np.array([math.cos(a) * d, math.sin(a) * d])
        if d < 9.5: continue
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (6.6 + .9 * (q[2] + 1)) ** 2 for q in P): P.append((*p, r.uniform(1.1, 2.3), 0))
    P = np.array(P); P[:, 3] = np.clip(34 + 17 * P[:, 2] + r.normal(0, 5, len(P)), 42, 84); return P      # x, y, radius at the cut, height
def main(T):
    P = stand(); d = np.hypot(P[:, 0], P[:, 1]); cut = d + P[:, 2] < L * math.cos(UP) - 1; a = np.arctan2(P[:, 1], P[:, 0]); tc = T0 + ((math.pi / 2 - a) % (2 * math.pi)) / (2 * math.pi) * TS; zc = H0 + d * math.tan(UP); print('trees', len(P), 'cut', cut.sum()); g = []
    for i, (x, y, r, h) in enumerate(P):
        if cut[i]:
            l = h - zc[i]; seg = ''.join(f'<geom type="capsule" fromto="0 0 {l * u + (r if k == 0 else 0):.2f} 0 0 {l * v:.2f}" size="{r * (1 - .86 * (u + v) / 2):.3f}" density="{520 if k < 4 else 420}" friction=".5 .01 .01"/>' for k, (u, v) in enumerate(zip(np.linspace(0, .9, 6)[:-1], np.linspace(0, .9, 6)[1:]))); g.append(f'<body name="t{i}" pos="{x:.3f} {y:.3f} {zc[i]:.3f}"><freejoint/>{seg}</body>')
        else: g.append(f'<geom type="capsule" fromto="{x:.2f} {y:.2f} 0 {x:.2f} {y:.2f} {h:.2f}" size="{r * .62:.2f}" friction=".4 .01 .01" solref=".08 1"/>')
    X = f'<mujoco><option timestep=".002" gravity="0 0 -9.81" integrator="implicitfast"/><size memory="900M"/><default><geom solref=".03 1" condim="4"/></default><worldbody><geom type="plane" size="900 900 1" friction=".8 .01 .01" solref=".05 1"/>{"".join(g)}</worldbody></mujoco>'; m = mujoco.MjModel.from_xml_string(X); D = mujoco.MjData(m); I = np.flatnonzero(cut); b = np.array([m.body(f't{i}').id for i in I]); qa = np.array([m.jnt_qposadr[m.body_jntadr[k]] for k in b]); va = np.array([m.jnt_dofadr[m.body_jntadr[k]] for k in b]); q0 = D.qpos.copy(); free = np.zeros(len(I), bool); u = np.c_[P[I, 0], P[I, 1]] / d[I, None]; Q = []; rng = np.random.default_rng(2); fps = 30; M = m.body_mass[b]; n = int(T * fps); loose = np.zeros(len(I)); wind = rng.normal(0, .012, (len(I), 2))
    for f in range(n):
        Q.append(D.qpos.copy().reshape(-1, 7)); 
        for _ in range(int(round(1 / fps / m.opt.timestep))):
            t = D.time; now = t >= tc[I]; free |= now; w = ~free; J = np.flatnonzero(w)
            for j in J: D.qpos[qa[j]:qa[j] + 7] = q0[qa[j]:qa[j] + 7]; D.qvel[va[j]:va[j] + 6] = 0
            # the butt on its sloping stump: it slides inwards, held up only as long as its edge is over the stump
            D.xfrc_applied[:] = 0; p = D.xpos[b]; R = D.xmat[b].reshape(-1, 3, 3)
            for j in np.flatnonzero(free):
                i = I[j]; r = P[i, 2]; s0 = np.array([P[i, 0], P[i, 1], zc[i]]); nrm = np.array([-u[j, 0] * math.sin(UP), -u[j, 1] * math.sin(UP), math.cos(UP)]); ang = np.linspace(0, 2 * math.pi, 8, endpoint=False); pts = p[j] + np.c_[np.cos(ang) * r, np.sin(ang) * r, 0 * ang] @ R[j].T; h = (pts - s0) @ nrm; off = pts - s0 - h[:, None] * nrm; ok = (h < 0) & (h > -1.2) & (np.linalg.norm(off, axis=1) < r * 1.02)
                if not ok.any(): continue
                c = D.xipos[b[j]]; cv = D.cvel[b[j]]; w_ = cv[:3]; vc = cv[3:] + np.cross(w_, pts[ok] - D.subtree_com[b[j]]); un = vc @ nrm; k = M[j] * 60 ** 2 / 4; fn = np.maximum(0, -k * h[ok] - 2 * .7 * M[j] * 60 / 4 * un); ut = vc - un[:, None] * nrm; F = fn[:, None] * nrm - np.minimum(.05 * fn, 1e4 * np.linalg.norm(ut, axis=1))[:, None] * ut / (np.linalg.norm(ut, axis=1)[:, None] + 1e-6); D.xfrc_applied[b[j], :3] += F.sum(0); D.xfrc_applied[b[j], 3:] += np.cross(pts[ok] - c, F).sum(0)
            fr = np.flatnonzero(free); D.xfrc_applied[b[fr], 0] += M[fr] * wind[fr, 0] * 9.81; D.xfrc_applied[b[fr], 1] += M[fr] * wind[fr, 1] * 9.81
            mujoco.mj_step(m, D)
        if f % 30 == 0: z = D.qpos.reshape(-1, 7); up = D.xmat[b].reshape(-1, 3, 3)[:, 2, 2]; out = (D.xmat[b].reshape(-1, 3, 3)[:, :2, 2] * u).sum(1); v = np.linalg.norm(D.qvel.reshape(-1, 6)[:, :3], axis=1); print(f, 't %.1f' % D.time, 'lean deg median %.0f' % np.degrees(np.arccos(np.clip(np.median(up), -1, 1))), 'outwards %.2f' % (out > 0).mean(), 'down %.2f' % (up < .25).mean(), 'fastest %.1f' % v.max(), flush=True)
    np.savez('out/sb/wood.npz', Q=np.array(Q, 'f4'), I=I, P=P, tc=tc, zc=zc, fps=fps)
if __name__ == '__main__': main(float(sys.argv[1]))
