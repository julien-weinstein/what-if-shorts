# "What if you dropped a jumbo jet on a trampoline?" (#193): a mat of stretching, tearing threads hung on breakable springs (numba), two-way coupled to jointed bodies in MuJoCo.
#   python3 blender/tramp_sim.py ball|piano|car|elephant|jumbo [seconds]     -> out/tr/NAME.npz
# Known cases checked with `test`: an 80 kg weight standing on the garden trampoline, and a dropped ball's energy never growing.
import sys, os, math, time; os.chdir('/home/user/what-if-shorts')
import numpy as np, mujoco; from numba import njit
from scipy.spatial import Delaunay
G = 9.81
def mat(R, n, g):      # round mat, n rings of threads; returns points, triangles, edges, rim nodes
    P = [np.zeros((1, 2))]
    for i in range(1, n + 1): a = np.arange(6 * i) / (6 * i) * 2 * np.pi + (0 if i == n else g.uniform(0, 1)); r = R * i / n; P.append(np.stack([np.cos(a), np.sin(a)], 1) * r)
    P = np.concatenate(P); P[1:-6 * n] += g.uniform(-.12, .12, (len(P) - 1 - 6 * n, 2)) * R / n; T = Delaunay(P).simplices; q = P[T]; ar = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0]); T = T[np.abs(ar) > .02 * (R / n) ** 2]; ar = np.abs(ar[np.abs(ar) > .02 * (R / n) ** 2]) / 2
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); E, inv = np.unique(e, axis=0, return_inverse=True); return P, T, E, inv.reshape(3, -1).T, np.arange(len(P) - 6 * n, len(P)), np.bincount(T.ravel(), np.repeat(ar / 3, 3), len(P))
@njit(fastmath=True, cache=True)
def sub(X, V, m, E, L, ke, em, ok, SA, SN, SL, SK, SF, sok, ar, gt, gs, gp, gR, gv, gw, gc, gb, J, dt, ns, pad, zeta, rough, air):
    # gt type (0 capsule along z: size r, half length; 1 box), gp centre, gR rotation, gv/gw body velocity at the body's centre of mass gc; J collects the push on each body
    N = len(X); F = np.zeros((N, 3)); U = 0.
    for s in range(ns):
        F[:] = 0.
        for e in range(len(E)):
            if not ok[e]: continue
            a, b = E[e]; d0, d1, d2 = X[b, 0] - X[a, 0], X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-12; x = l / L[e] - 1
            if x <= 0: continue
            if x > em[e]: ok[e] = False; continue
            vr = ((V[b, 0] - V[a, 0]) * d0 + (V[b, 1] - V[a, 1]) * d1 + (V[b, 2] - V[a, 2]) * d2) / l; f = (ke[e] * (l - L[e]) + zeta * ke[e] * vr) / l
            if f < 0: continue
            F[a, 0] += f * d0; F[a, 1] += f * d1; F[a, 2] += f * d2; F[b, 0] -= f * d0; F[b, 1] -= f * d1; F[b, 2] -= f * d2
        for e in range(len(SN)):
            if not sok[e]: continue
            i = SN[e]; d0, d1, d2 = SA[e, 0] - X[i, 0], SA[e, 1] - X[i, 1], SA[e, 2] - X[i, 2]; l = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-12; f = SK * (l - SL)
            if f > SF[e]: sok[e] = False; continue
            if f > 0: F[i, 0] += f * d0 / l; F[i, 1] += f * d1 / l; F[i, 2] += f * d2 / l
        for i in range(N):
            v0, v1, v2 = V[i, 0], V[i, 1], V[i, 2]; k = .6 * ar[i] * math.sqrt(v0 * v0 + v1 * v1 + v2 * v2) * air; q = dt / m[i]
            v0 += (F[i, 0] - k * v0) * q; v1 += (F[i, 1] - k * v1) * q; v2 += (F[i, 2] - k * v2) * q - 9.81 * dt
            x0, x1, x2 = X[i, 0] + v0 * dt, X[i, 1] + v1 * dt, X[i, 2] + v2 * dt
            for j in range(len(gt)):
                d0, d1, d2 = x0 - gp[j, 0], x1 - gp[j, 1], x2 - gp[j, 2]
                if d0 * d0 + d1 * d1 + d2 * d2 > gb[j]: continue
                R = gR[j]; q0, q1, q2 = R[0, 0] * d0 + R[1, 0] * d1 + R[2, 0] * d2, R[0, 1] * d0 + R[1, 1] * d1 + R[2, 1] * d2, R[0, 2] * d0 + R[1, 2] * d1 + R[2, 2] * d2; n0 = n1 = n2 = 0.
                if gt[j] == 0:
                    z = min(gs[j, 1], max(-gs[j, 1], q2)); r = math.sqrt(q0 * q0 + q1 * q1 + (q2 - z) ** 2) + 1e-12; dp = gs[j, 0] + pad - r
                    if dp <= 0: continue
                    n0, n1, n2 = q0 / r, q1 / r, (q2 - z) / r
                else:
                    a0, a1, a2 = gs[j, 0] + pad - abs(q0), gs[j, 1] + pad - abs(q1), gs[j, 2] + pad - abs(q2)
                    if a0 <= 0 or a1 <= 0 or a2 <= 0: continue
                    if a0 < a1 and a0 < a2: dp = a0; n0 = 1. if q0 > 0 else -1.
                    elif a1 < a2: dp = a1; n1 = 1. if q1 > 0 else -1.
                    else: dp = a2; n2 = 1. if q2 > 0 else -1.
                N0, N1, N2 = R[0, 0] * n0 + R[0, 1] * n1 + R[0, 2] * n2, R[1, 0] * n0 + R[1, 1] * n1 + R[1, 2] * n2, R[2, 0] * n0 + R[2, 1] * n1 + R[2, 2] * n2
                c0, c1, c2 = x0 - gc[j, 0], x1 - gc[j, 1], x2 - gc[j, 2]; u0, u1, u2 = gv[j, 0] + gw[j, 1] * c2 - gw[j, 2] * c1, gv[j, 1] + gw[j, 2] * c0 - gw[j, 0] * c2, gv[j, 2] + gw[j, 0] * c1 - gw[j, 1] * c0
                r0, r1, r2 = u0 - v0, u1 - v1, u2 - v2; dv = r0 * N0 + r1 * N1 + r2 * N2; sh = min(dp, .02 * pad + .002 * dp); x0 += N0 * sh; x1 += N1 * sh; x2 += N2 * sh; dv += (dp - sh) * .05 / dt * .2
                if dv > 0:
                    t0, t1, t2 = r0 - (r0 * N0 + r1 * N1 + r2 * N2) * N0, r1 - (r0 * N0 + r1 * N1 + r2 * N2) * N1, r2 - (r0 * N0 + r1 * N1 + r2 * N2) * N2; tl = math.sqrt(t0 * t0 + t1 * t1 + t2 * t2) + 1e-12; f = min(1., rough * dv / tl); w0, w1, w2 = dv * N0 + f * t0, dv * N1 + f * t1, dv * N2 + f * t2; v0 += w0; v1 += w1; v2 += w2; M = m[i]
                    J[j, 0] -= M * w0; J[j, 1] -= M * w1; J[j, 2] -= M * w2; J[j, 3] -= M * (c1 * w2 - c2 * w1); J[j, 4] -= M * (c2 * w0 - c0 * w2); J[j, 5] -= M * (c0 * w1 - c1 * w0)
            if x2 < pad: x2 = pad; v0 *= .9; v1 *= .9; v2 = max(0., v2)
            X[i, 0] = x0; X[i, 1] = x1; X[i, 2] = x2; V[i, 0] = v0; V[i, 1] = v1; V[i, 2] = v2
A_ = 'friction=".6 .01 .001"'
def ob_ball(): return f'<body name="ball" pos="0 0 0"><freejoint/><geom type="sphere" size=".109" mass="7.26" {A_}/></body>'
def ob_piano(): return f'<body name="piano" pos="0 0 0"><freejoint/><geom type="box" size=".74 .19 .62" pos="0 .10 0" mass="190" {A_}/><geom type="box" size=".74 .17 .09" pos="0 -.24 .06" mass="35" {A_}/><geom type="box" size=".72 .03 .03" pos="0 -.36 -.58" mass="5" {A_}/></body>'
def ob_car():
    w = ''.join(f'<geom type="capsule" size=".31 .03" pos="{x} {y} -.40" euler="90 0 0" mass="35" {A_}/>' for x in (-1.32, 1.32) for y in (-.72, .72)); return f'<body name="car" pos="0 0 0"><freejoint/><geom type="box" size="2.1 .86 .30" pos="0 0 -.10" mass="1130" {A_}/><geom type="box" size="1.05 .70 .26" pos="-.15 0 .42" mass="130" {A_}/>{w}</body>'
def ob_elephant():      # bull, 6 t, 3.3 m at the shoulder; joints are springy and well damped
    J = lambda n, ax, k, c, lo, hi: f'<joint name="{n}" type="hinge" axis="{ax}" stiffness="{k}" damping="{c}" range="{lo} {hi}"/>'; s = f'<body name="torso" pos="0 0 0"><freejoint/><geom type="capsule" size=".86 .55" euler="0 90 0" mass="3400" {A_}/><geom type="capsule" size=".72 .2" pos="-.9 0 .02" euler="0 90 0" mass="700" {A_}/>'
    for k, (x, y) in enumerate(((.78, .48), (.78, -.48), (-1.05, .46), (-1.05, -.46))): s += f'<body name="leg{k}" pos="{x} {y} -.45">{J(f"hy{k}", "0 1 0", 9e4, 7e3, -55, 55)}{J(f"hx{k}", "1 0 0", 9e4, 7e3, -30, 30)}<geom type="capsule" size=".27 .32" pos="0 0 -.40" mass="190" {A_}/><body name="shin{k}" pos="0 0 -.85">{J(f"kn{k}", "0 1 0", 6e4, 5e3, *((-8, 70) if x < 0 else (-70, 8)))}<geom type="capsule" size=".22 .32" pos="0 0 -.42" mass="110" {A_}/></body></body>'
    t = ''
    for k in range(5, -1, -1): r = .20 - .022 * k; t = f'<body name="tr{k}" pos="{".33 0 -.10" if k == 0 else "0 0 -.34"}">{J(f"ty{k}", "0 1 0", 260 / (1 + k), 60 / (1 + k), -60, 60)}{J(f"tx{k}", "1 0 0", 260 / (1 + k), 60 / (1 + k), -40, 40)}<geom type="capsule" size="{r:.3f} .16" pos="0 0 -.17" mass="{34 - 5 * k}" {A_}/>{t}</body>'
    ears = ''.join(f'<body name="ear{i}" pos="-.15 {sg * .42} .18">{J(f"ea{i}", "0 0 1", 90, 22, -60, 60)}{J(f"eb{i}", "1 0 0", 90, 22, -60, 60)}<geom type="box" size=".10 .42 .50" pos="-.15 {sg * .42} -.18" mass="35" {A_}/></body>' for i, sg in enumerate((1, -1)))
    return s + f'<body name="head" pos="1.35 0 .42">{J("ny", "0 1 0", 4.5e4, 5e3, -35, 35)}{J("nz", "0 0 1", 4.5e4, 5e3, -30, 30)}<geom type="capsule" size=".50 .12" pos=".15 0 .05" euler="0 60 0" mass="560" {A_}/><geom type="capsule" size=".055 .42" pos=".62 .22 -.42" euler="0 35 0" mass="25" {A_}/><geom type="capsule" size=".055 .42" pos=".62 -.22 -.42" euler="0 35 0" mass="25" {A_}/>{ears}<body name="mz" pos=".33 0 0">{t}</body></body></body>'
def ob_jumbo():      # 747 with half its fuel, 300 t: 70 m long, 64 m span; each wing is three hinged pieces, so it bends
    s = f'<body name="jet" pos="0 0 0"><freejoint/><geom type="capsule" size="3.25 30" euler="0 90 0" mass="150000" {A_}/><geom type="box" size="3.6 .25 4.6" pos="-30 0 7.2" mass="4000" {A_}/><geom type="box" size="2.6 10.5 .22" pos="-31 0 1.4" mass="5000" {A_}/>'
    for i, sg in enumerate((1, -1)):
        c = ''
        for k, (L, ch, m, stf) in reversed(list(enumerate(((10., 6.5, 26000, 9e8), (10., 4.5, 14000, 3.4e8), (8.6, 2.7, 5500, 9e7))))): eng = f'<geom type="capsule" size="1.35 1.5" pos="{4.7 if k == 0 else 0.} {sg * (8.5 if k == 0 else 7.5):.1f} -.9" euler="0 90 0" mass="6500" {A_}/>' if k < 2 else ''; c = f'<body name="w{i}{k}" pos="{(4., -4.6, -5.2)[k]} {sg * (3. if k == 0 else 10.)} {(-1.8, .6, .6)[k]}"><joint name="wj{i}{k}" type="hinge" axis="1 0 0" stiffness="{stf}" damping="{stf * .05}" range="-40 40"/><geom type="box" size="{ch} {L / 2 + .3} .55" pos="{(1.1, -2.6, -5.)[k]} {sg * L / 2} .3" mass="{m}" {A_}/>{eng}{c}</body>'
        s += c
    return s + '</body>'
OB = dict(ball=ob_ball, piano=ob_piano, car=ob_car, elephant=ob_elephant, jumbo=ob_jumbo)
#   mat radius, rings, height, kg/m2, thread stiffness N/m, breaking stretch, springs: number, gap, N/m, slack fraction, breaking N
TR = dict(garden=dict(R=1.85, n=46, H=.92, rho=.40, Et=70e3, em=.19, ns=96, gap=.24, k=5.2e3, sl=.80, F=2.6e3), strong=dict(R=5.2, n=50, H=4.2, rho=2.0, Et=6e5, em=.22, ns=120, gap=.70, k=9.0e3, sl=.72, F=24e3), giant=dict(R=78., n=84, H=43.2, rho=6., Et=8e6, em=.6, ns=120, gap=12., k=5e4, sl=.60, F=1e8, air=.2))
#   object: trampoline, height of its middle above the mat at t = 0, start velocity, orientation (axis angle, degrees), spin
SC = dict(ball=('garden', 1.6, (0, 0, 0), (0, 0, 0), (0, 0, 0)), piano=('garden', 3.6, (0, 0, 0), (12, 9, 20), (.2, .3, 0)), car=('strong', 6.0, (0, 0, 0), (4, 6, 25), (.15, .25, 0)), elephant=('strong', 7.0, (0, 0, 0), (0, 3, 30), (0, 0, 0)), jumbo=('giant', 200., (0, 0, 0), (0, 4, 0), (0, 0, 0)))
def world(name, T):
    ring = ''.join(f'<geom type="capsule" size="{T["R"] * .018} {math.pi * (T["R"] + T["gap"]) / 32}" pos="{(T["R"] + T["gap"]) * math.cos(a):.4f} {(T["R"] + T["gap"]) * math.sin(a):.4f} {T["H"]}" euler="90 0 0" axisangle="0 0 1 0"/>'.replace(' euler="90 0 0" axisangle="0 0 1 0"', f' zaxis="{-math.sin(a):.5f} {math.cos(a):.5f} 0"') for a in np.arange(32) / 32 * 2 * math.pi)
    big = T['R'] > 50; return f'<mujoco><compiler angle="degree"/><option timestep="{2e-4 if not big else 1e-3}" integrator="implicitfast"/><worldbody><geom type="plane" size="0 0 1" solref="{".012 .8" if not big else ".05 .9"}" friction=".7 .01 .001"/>{ring}{OB[name]()}</worldbody></mujoco>'
def run(name, dur, T=None, z0=None, fps=None, quiet=False, still=False, **over):
    tn, h, v0, ro, w0 = SC[name]; T = dict(T or TR[tn], **over); g = np.random.default_rng(7); m_ = mujoco.MjModel.from_xml_string(world(name, T)); d = mujoco.MjData(m_); big = T['R'] > 50; fps = fps or (60 if big else 240)
    q = np.zeros(4); q[:] = [1, 0, 0, 0]
    for a, ax in zip(ro, np.eye(3)): r = np.zeros(4); mujoco.mju_axisAngle2Quat(r, ax, math.radians(a)); u = np.zeros(4); mujoco.mju_mulQuat(u, r, q); q = u
    d.qpos[:3] = (0, 0, T['H'] + (h if z0 is None else z0)); d.qpos[3:7] = q; d.qvel[:3] = v0; d.qvel[3:6] = w0; mujoco.mj_forward(m_, d)
    P, Tr, E, TE, rim, ar = mat(T['R'], T['n'], g); hh = T['R'] / T['n']; X = np.c_[P, np.full(len(P), T['H'])]; V = np.zeros_like(X); mm = ar * T['rho']; L = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1); isr = np.isin(E, rim).all(1); ke = .577 * T['Et'] * hh / L; em = T['em'] * np.exp(.06 * g.normal(0, 1, len(E))) ; ke[isr] *= 6; em[isr] = 9.; ok = np.ones(len(E), bool); mm[rim] *= 2.5
    a = np.arange(T['ns']) / T['ns'] * 2 * np.pi; SN = rim[np.round(a / (2 * np.pi) * len(rim)).astype(int) % len(rim)]; SA = np.c_[P[SN] * (1 + T['gap'] / T['R']), np.full(len(SN), T['H'])]; sok = np.ones(len(SN), bool); SL = T['gap'] * T['sl']; SF = T['F'] * np.exp(.05 * g.normal(0, 1, len(SN)))
    gi = [i for i in range(m_.ngeom) if m_.geom_bodyid[i] > 0]; gt = np.array([0 if m_.geom_type[i] in (2, 3) else 1 for i in gi]); gs = np.array([m_.geom_size[i] if m_.geom_type[i] != 2 else [m_.geom_size[i][0], 0, 0] for i in gi]); pad = .25 * hh if not big else .4; gb = np.array([(np.linalg.norm(s) if t else s[0] + s[1]) + pad for t, s in zip(gt, gs)]) ** 2; bid = np.array([m_.geom_bodyid[i] for i in gi]); J = np.zeros((len(gi), 6)); dt0 = .30 * math.sqrt((mm.min() + 0) / ke.max()); ns = max(1, math.ceil(m_.opt.timestep / dt0)); dt = m_.opt.timestep / ns; vel = np.zeros(6); gv, gw = np.zeros((len(gi), 3)), np.zeros((len(gi), 3)); every = round(1 / fps / m_.opt.timestep); M = m_.body_mass[1:].sum()
    O = dict(X=[], ok=[], sok=[], bp=[], bq=[]); lg = []; t0 = time.time()
    if not still: b0 = d.qpos.copy(); far = np.full((len(gi), 3), 1e9); [sub(X, V, mm, E, L, ke, em, ok, SA, SN, SL, T['k'], SF, sok, ar, gt, gs, far, np.zeros((len(gi), 3, 3)), gv, gw, far, gb, J, dt, ns, pad, dt * 6, .3, T.get('air', .7)) or V.__imul__(.99) for _ in range(900)]; V[:] = 0
    if not quiet: print(name, 'mass', M, 'points', len(X), 'inner steps', ns, 'dt', dt, flush=True)
    n = round(dur / m_.opt.timestep)
    for i in range(n):
        if i % every == 0:
            O['X'].append(X.astype('f4')); O['ok'].append(ok[TE].all(1)); O['sok'].append(sok.copy()); O['bp'].append(d.xpos[1:].astype('f4')); O['bq'].append(d.xquat[1:].astype('f4')); c = d.subtree_com[1]; lg.append((d.time, c[2], X[:, 2].min(), 1 - ok.mean(), sok.mean()))
        for j, b in enumerate(bid): mujoco.mj_objectVelocity(m_, d, 1, b, vel, 0); gv[j] = vel[3:]; gw[j] = vel[:3]
        gp = d.geom_xpos[gi]; gR = d.geom_xmat[gi].reshape(-1, 3, 3); gc = d.xipos[bid]; J[:] = 0; sub(X, V, mm, E, L, ke, em, ok, SA, SN, SL, T['k'], SF, sok, ar, gt, gs, gp, gR, gv, gw, gc, gb, J, dt, ns, pad, dt * 6, .3, T.get('air', .7))
        d.xfrc_applied[:] = 0; np.add.at(d.xfrc_applied, bid, J / m_.opt.timestep); mujoco.mj_step(m_, d)
    lg = np.array(lg)
    if not quiet:
        for r in lg[::max(1, len(lg) // 24)]: print('t %.2f middle %.2f lowest mat %.2f torn %.3f springs %.2f' % tuple(r))
        print(round(time.time() - t0), 's; highest after 1st touch', lg[lg[:, 2].argmin():, 1].max().round(2))
    return {k: np.array(v) for k, v in O.items()} | dict(T=Tr, X0=np.c_[P, np.zeros(len(P))], SN=SN, SA=SA, dt=1 / fps, names=[m_.body(i).name for i in range(1, m_.nbody)], H=T['H'], R=T['R'], gap=T['gap']), lg
if __name__ == '__main__':
    os.makedirs('out/tr', exist_ok=True); w = sys.argv[1]
    if w == 'test': O, lg = run('ball', 5., z0=1.6); up = [lg[i, 1] for i in range(1, len(lg) - 1) if lg[i, 1] > lg[i - 1, 1] and lg[i, 1] >= lg[i + 1, 1]]; print('bounce tops above mat', np.round(np.array(up) - .92, 2))
    if w == 'test': sys.exit()
    O, lg = run(w, float(sys.argv[2]) if len(sys.argv) > 2 else 4.)
    if w == 'elephant':      # turned half round afterwards, so it faces the camera (a round trampoline looks the same from every side)
        for k in ('X', 'X0', 'SA', 'bp'): O[k] = O[k] * np.array([-1, -1, 1], O[k].dtype)
        a, b, c, e = np.moveaxis(O['bq'].copy(), -1, 0); O['bq'] = np.stack([-e, -c, b, a], -1)
    np.savez(f'out/tr/{w}.npz', **O)
