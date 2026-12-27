# #192 washing machine with a brick: rigid machine + spinning drum (MuJoCo), breakable house wall (breaksheet.py).
#   python3 blender/washer_sim.py test | walk | fridge | bolt | wall | street | drum      -> out/wm/NAME.npz
# Casing .60 x .60 x .85 m, 65 kg with motor and concrete weight; steel drum radius .25 m, 6 kg + 3 kg brick at .22 m (centre of mass 7.3 cm off the axle).
# Hop: 9 kg x .0733 m x w^2 = 74 kg x g -> ~316 rpm.   Four coach bolts in floorboards (~8 kN each, 32 kN): w = 220 rad/s = 2,100 rpm.   Drum steel (600 MPa) would burst at 275 m/s rim speed = 10,500 rpm.
import numpy as np, math, sys, os, mujoco
from numba import njit
MU = 9 * .0733; RP = math.pi / 30; H3 = np.array([.30, .30, .425])
def xml(pos=(0, 0, .4351), quat=(1, 0, 0, 0), extra='', fridge=None, bolt=False, room=True, free_drum=None):
    r = '<geom type="box" size="3 .1 1.5" pos=".4 .45 1.5"/><geom type="box" size=".1 3 1.5" pos="-1.35 -1.5 1.5"/><geom type="box" size=".45 .31 .45" pos="-.80 .03 .45"/><geom type="box" size=".6 .31 .45" pos=".95 .03 .45"/><geom type="box" size=".1 3 1.5" pos="2.25 -1.5 1.5"/>' if room else ''
    f = f'<body name="fr" pos="{fridge[0]} {fridge[1]} {fridge[2]}"><freejoint/><geom type="box" size=".30 .31 .85" mass="72"/></body>' if fridge else ''
    q = ' '.join(map(str, quat)); p = ' '.join(map(str, pos)); dr = '<body name="drum" pos="0 0 .02"><joint name="spin" type="hinge" axis="0 1 0"/><inertial pos=".0733 0 0" mass="9" diaginertia=".30 .42 .30"/><geom type="sphere" size=".001" contype="0" conaffinity="0" mass="0"/></body>'
    b = f'<body name="case" pos="{p}" quat="{q}"><freejoint name="free"/><inertial pos="0 .03 -.05" mass="65" diaginertia="4.6 4.6 3.6"/><geom name="cg" type="box" size=".28 .28 .415"/>' + ''.join(f'<geom type="sphere" size=".025" pos="{x} {y} -.41"/>' for x in (-.25, .25) for y in (-.25, .25)) + dr + '</body>'
    if free_drum: b = f'<body name="drum" pos="{p}" quat="{q}"><freejoint name="free"/><inertial pos=".0733 0 0" mass="9" diaginertia=".30 .42 .30"/><geom type="cylinder" size=".25 .16" euler="90 0 0"/></body>'
    eq = '<equality><weld name="bolt" body1="case" solref=".002 1"/></equality>' if bolt else ''
    return f'<mujoco><option timestep="0.0001" integrator="implicitfast" cone="elliptic" impratio="5"/><default><geom solref="-60000 -900" solimp=".95 .99 .002" friction=".45 .01 .001"/></default><worldbody><geom name="floor" type="plane" size="400 400 1" friction=".6 .01 .001"/>{r}{extra}{b}{f}</worldbody>{eq}</mujoco>'
@njit(fastmath=True, cache=True)
def boxhit(X, V, act, m, c, R, hs, v, w, M, I, dt):      # sheet points caught inside the machine are pushed out through the nearest side and share its speed; returns the kick back
    J = np.zeros(3); T = np.zeros(3)
    for i in range(len(X)):
        d0, d1, d2 = X[i, 0] - c[0], X[i, 1] - c[1], X[i, 2] - c[2]
        if d0 * d0 + d1 * d1 + d2 * d2 > .36: continue
        q0, q1, q2 = R[0, 0] * d0 + R[1, 0] * d1 + R[2, 0] * d2, R[0, 1] * d0 + R[1, 1] * d1 + R[2, 1] * d2, R[0, 2] * d0 + R[1, 2] * d1 + R[2, 2] * d2; e0, e1, e2 = hs[0] - abs(q0), hs[1] - abs(q1), hs[2] - abs(q2)
        if e0 < 0 or e1 < 0 or e2 < 0: continue
        a = 0 if e0 < e1 and e0 < e2 else (1 if e1 < e2 else 2); e = (e0, e1, e2)[a]; s = 1. if (q0, q1, q2)[a] > 0 else -1.; n0, n1, n2 = R[0, a] * s, R[1, a] * s, R[2, a] * s; act[i] = True
        u0, u1, u2 = v[0] + w[1] * d2 - w[2] * d1, v[1] + w[2] * d0 - w[0] * d2, v[2] + w[0] * d1 - w[1] * d0; dv = (u0 - V[i, 0]) * n0 + (u1 - V[i, 1]) * n1 + (u2 - V[i, 2]) * n2
        g = min(e, .02); X[i, 0] += n0 * g; X[i, 1] += n1 * g; X[i, 2] += n2 * g
        if dv > 0:
            p = dv * m[i]; V[i, 0] += dv * n0; V[i, 1] += dv * n1; V[i, 2] += dv * n2; J[0] -= p * n0; J[1] -= p * n1; J[2] -= p * n2; T[0] -= p * (d1 * n2 - d2 * n1); T[1] -= p * (d2 * n0 - d0 * n2); T[2] -= p * (d0 * n1 - d1 * n0)
    return J, T
def run(x, rpm, T, v0=None, w0=None, fps=240, sheet=None, limit=None, spin0=None, stop=None):
    m = mujoco.MjModel.from_xml_string(x); d = mujoco.MjData(m); nm = lambda k: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, k); sp = nm('spin'); da = m.jnt_dofadr[sp] if sp >= 0 else None; O = dict(P=[], Q=[], A=[], W=[], FP=[], FQ=[], SX=[], SV=[], jo=[]); n = int(round(1 / fps / m.opt.timestep)); fr = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, 'fr'); bolted = m.neq > 0; tb = None
    if v0 is not None: d.qvel[:3] = v0
    if w0 is not None: d.qvel[3:6] = w0
    if spin0 is not None: d.qvel[da] = spin0 * RP
    R = np.zeros(9); mujoco.mj_forward(m, d); air = .5 * 1.2 * (1.0 * .16 if da is None else 1.05 * .5)      # drag
    for i in range(int(T / m.opt.timestep)):
        t = d.time
        if da is not None: d.qfrc_applied[da] = np.clip(60 * (rpm(t) * RP - d.qvel[da]), -400, 400)      # the motor turns the drum and pushes the casing back the other way
        if bolted and MU * d.qvel[da] ** 2 > limit: d.eq_active[0] = 0; bolted = False; tb = t; print('bolts let go at', round(d.qvel[da] / RP), 'rpm, t', round(t, 2))
        if i % n == 0:
            O['P'].append(d.qpos[:3].copy()); O['Q'].append(d.qpos[3:7].copy()); O['A'].append(d.qpos[7] if da is not None else 0.); O['W'].append(d.qvel[3:6].copy())
            if fr >= 0: O['FP'].append(d.xpos[fr].copy()); O['FQ'].append(d.xquat[fr].copy())
        if sheet is not None:
            if i % 10 == 0:
                mujoco.mju_quat2Mat(R, d.qpos[3:7]); Rm = R.reshape(3, 3); J, Tq = boxhit(sheet.X, sheet.V, sheet.act, sheet.m, d.qpos[:3].copy(), Rm, H3, d.qvel[:3].copy(), Rm @ d.qvel[3:6], 74., 4., .001); d.qvel[:3] += J / 74; d.qvel[3:6] += Rm.T @ Tq / 4.; sheet.free(.001); import breaksheet as B; B.move(sheet.X, sheet.V, sheet.X0, sheet.act, sheet.m, sheet.E, sheet.L, sheet.BP, sheet.LB, sheet.L0B, sheet.BC, sheet.J, sheet.JL, sheet.JF, sheet.JB, sheet.jo, sheet.le, .00025, 4, .25 * sheet.L.mean())
            if i % (n * 8) == 0: O['SX'].append(sheet.X.astype('f4')); O['SV'].append(sheet.V.astype('f4')); O['jo'].append(sheet.jo.mean())
        d.qfrc_applied[:3] = -air * np.linalg.norm(d.qvel[:3]) * d.qvel[:3]; mujoco.mj_step(m, d)
        if stop and stop(d): break
    O = {k: np.array(v) for k, v in O.items() if len(v)}; O['dt'] = 1 / fps; O['tb'] = tb or 0.; return O
def say(k, O): V = np.linalg.norm(np.diff(O['P'], axis=0), axis=1) / O['dt']; print(k, 'end', O['P'][-1].round(2), 'top', O['P'][:, 2].max().round(2), 'x', O['P'][:, 0].min().round(2), O['P'][:, 0].max().round(2), 'y', O['P'][:, 1].min().round(2), O['P'][:, 1].max().round(2), 'max speed', V.max().round(1), flush=True)
def qrand(g): q = g.normal(0, 1, 4); return q / np.linalg.norm(q)
if __name__ == '__main__':
    os.makedirs('out/wm', exist_ok=True); w = sys.argv[1]; ramp = lambda a, b, t0, t1: (lambda t: a + (b - a) * min(1, max(0, (t - t0) / (t1 - t0))))
    if w == 'test':
        for a in (200, 300, 400, 600, 1000, 1400, 2000, 3000, 4000): say(f'{a} rpm', run(xml(room=False), lambda t: min(a, a * t), 4.))
    if w == 'walk': O = run(xml(), ramp(0, 1400, .4, 3.2), 4.5); say(w, O); np.savez('out/wm/walk.npz', **O)
    if w == 'fridge': O = run(xml(fridge=(0, .03, 1.72)), ramp(0, 2000, .3, 2.6), 4.5); say(w, O); print('fridge', O['FP'][::108].round(2).tolist()); np.savez('out/wm/fridge.npz', **O)
    if w == 'bolt': O = run(xml(bolt=True), ramp(600, 3000, .2, 2.6), 4., limit=32e3, spin0=600); say(w, O); np.savez('out/wm/bolt.npz', **O)
    if w == 'wall':      # it comes out through the front wall of the house (timber frame, 45 kg/m2)
        import breaksheet as B
        def wall(): g = np.random.default_rng(3); A = [(*B.panel((-3.5, -2.3, 0), (7, 0, 0), (0, 0, 2.8), .16, g), 0)]; P, T, K = B.assemble(A, .01); return B.Sheets(P, T, K, 45., 25e3 / 45, .05, 6.)
        def go(s, T, fin=False):
            g = np.random.default_rng(s); q = qrand(g); sh = wall(); sh.rel = 1e9; sh.act[:] = False; O = run(xml(pos=(g.uniform(-.3, .3), -1.3, .75), quat=q), lambda t: 3500 + 500 * t, T, v0=(g.uniform(-1, 1), -4.5, 1.), w0=g.normal(0, 3, 3), sheet=sh, spin0=3500); return O, sh
        if len(sys.argv) > 2 and sys.argv[2] == 'find':
            for s in range(int(sys.argv[3]), int(sys.argv[4])): O, sh = go(s, 1.6); say(f'seed {s} joints {sh.jo.mean():.2f}', O)
        else: s = int(sys.argv[2]); O, sh = go(s, 3.6); say(w, O); np.savez('out/wm/wall.npz', **O); np.savez('out/wm/wall_sheet.npz', X0=sh.X0, T=sh.T, K=sh.K)
    if w == 'street':      # loose on the road at 6,000-10,000 rpm; x is along the road
        for s in range(int(sys.argv[2]), int(sys.argv[3])):
            g = np.random.default_rng(s); O = run(xml(pos=(0, 0, 1.), quat=qrand(g), room=False), lambda t: 6000 + 1000 * t, 4.5, v0=(6, 0, 2.), w0=g.normal(0, 5, 3), spin0=6000); say(f'street {s}', O)
            if len(sys.argv) > 4: np.savez('out/wm/street.npz', **O)
    if w == 'drum':
        g = np.random.default_rng(1); H = []
        for s in range(14):
            a = g.uniform(0, 6.28); O = run(xml(pos=(0, 0, .75), quat=(math.cos(a / 2), 0, math.sin(a / 2), 0), free_drum=True), None, 7., w0=(0, 10000 * RP, 0), v0=(0, 0, 0)); H.append((O['P'][:, 2].max().round(1), O['P'][-1].round(1).tolist()))
        print(H)
