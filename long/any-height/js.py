# Simulations for "jump any height" (MuJoCo). People are jointed 75 kg bodies; the "power" sets the exact takeoff speed for the chosen height, then gravity, air drag and contact do the rest.
# In the air and after landing a person gets a small balance torque/force (what a trained jumper's muscles and steps do). Gary the dummy gets nothing: he is limp.
import sys; sys.path.insert(0, '/home/user/what-if-shorts/long/no-friction')
from phys import *; from props import *; import time
mj.set_mju_user_warning(lambda s: None) if hasattr(mj, 'set_mju_user_warning') else None
RHO, G = 1.2, 9.81; Rz = lambda a: np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])
def box(c, s, e=(0, 0, 0), extra=''): return f'<geom type="box" pos="{R3(c)}" size="{s[0]/2:.4f} {s[1]/2:.4f} {s[2]/2:.4f}" euler="{e[0]} {e[1]} {e[2]}" {extra}/>'
class Sim:
    def __init__(s, people, geoms='', bodies='', eq='', ts=.002, wind=(0, 0, 0), floor=True, strong=2.4, excl='', fps=120, mult=1):   # people: {prefix: (pos, yaw)}
        B = A = C = ''
        for p, (pos, yaw) in people.items(): b, a = person(p, pos, yaw); B += b; A += a; C += exclude(p)
        s.m = m = mj.MjModel.from_xml_string(world(B + bodies + geoms, A, f'<contact>{C}{excl}</contact><equality>{eq}</equality>', ts=ts, floor=floor)); s.d = mj.MjData(m); s.p = list(people); s.yaw = {p: math.radians(y) for p, (_, y) in people.items()}; s.w = np.array(wind, float); s.r = Rec(m, fps); s.C = {p: [] for p in people}; s.V = {p: [] for p in people}
        s.pel = {p: m.body(p + 'pelvis').id for p in people}; s.dof = {p: m.jnt_dofadr[m.body_jntadr[s.pel[p]]] for p in people}; s.qa = {p: m.jnt_qposadr[m.body_jntadr[s.pel[p]]] for p in people}; s.mass = {p: m.body_subtreemass[s.pel[p]] for p in people}
        s.part = {p: [m.body(p + k).id for k in P] for p in people}; s.limp = set(); s.power(p='', k=strong)
        L = [(m.geom_bodyid[i], m.geom_size[i, 0], 2 * m.geom_size[i, 1]) for i in range(m.ngeom) if m.geom_type[i] == mj.mjtGeom.mjGEOM_CAPSULE]; s.cb = np.array([i for i in range(m.ngeom) if m.geom_type[i] == mj.mjtGeom.mjGEOM_CAPSULE]); s.cr = np.array([x[1] for x in L]); s.cl = np.array([x[2] for x in L]); s.bid = np.array([x[0] for x in L])
    def power(s, p, k):
        ix = [i for i in range(s.m.nu) if s.m.actuator(i).name.startswith(p)]; s.m.actuator_gainprm[ix, 0] *= k; s.m.actuator_biasprm[ix, 1] *= k; s.m.actuator_forcerange[ix] *= k
        for i in ix: j = s.m.actuator_trnid[i, 0]; s.m.dof_damping[s.m.jnt_dofadr[j]] *= k ** .5
    def floppy(s, p):   # crash test dummy: friction joints, no muscles
        s.limp.add(p); s.power(p, 1e-9)
        for i in range(s.m.njnt):
            if s.m.joint(i).name.startswith(p) and s.m.jnt_type[i] == 3: k = s.m.jnt_dofadr[i]; s.m.dof_damping[k] = 1.6; s.m.dof_frictionloss[k] = 2.0
    def drag(s):   # each limb: Cd ~1 on its real projected area, relative to the wind
        d = s.d; ax = d.geom_xmat[s.cb].reshape(-1, 3, 3)[:, :, 2]; V = np.empty((len(s.cb), 6)); f = np.zeros(6)
        for i, b in enumerate(s.bid): mj.mj_objectVelocity(s.m, d, mj.mjtObj.mjOBJ_BODY, b, f, 0); V[i] = f
        v = V[:, 3:] - s.w; sp = np.linalg.norm(v, axis=1) + 1e-9; cs = np.abs((v * ax).sum(1)) / sp; A = 2 * s.cr * s.cl * np.sqrt(np.maximum(0, 1 - cs * cs)) + math.pi * s.cr ** 2 * (.3 + .7 * cs); F = -.5 * RHO * .95 * (A * sp)[:, None] * v; d.xfrc_applied[:] = 0; np.add.at(d.xfrc_applied, (s.bid, slice(0, 3)), F)
    def com(s, p): return s.d.subtree_com[s.pel[p]].copy()
    def vel(s, p): mj.mj_subtreeVel(s.m, s.d); return s.d.subtree_linvel[s.pel[p]].copy()
    def upright(s, p, k=1., lean=0., yaw=None):   # balance torque on the trunk
        for b, g in ((s.pel[p], .5), (s.m.body(p + 'chest').id, .5)):
            Rm = s.d.xmat[b].reshape(3, 3); up = Rm[:, 2]; y = s.yaw[p] if yaw is None else yaw; tu = Rz(y) @ np.array([0, math.sin(lean), math.cos(lean)]); e = np.cross(up, tu) + .5 * np.cross(Rm[:, 0], Rz(y)[:, 0]) * np.array([0, 0, 1]); w = np.zeros(6); mj.mj_objectVelocity(s.m, s.d, mj.mjtObj.mjOBJ_BODY, b, w, 0); s.d.xfrc_applied[b, 3:] += g * k * np.clip(900 * e - 90 * w[:3], -420, 420)
    def hold(s, p, xy, k=1.): c, v = s.com(p), s.vel(p); f = np.clip(900 * (np.array(xy) - c[:2]) - 260 * v[:2], -320, 320) * k; s.d.xfrc_applied[s.pel[p], :2] += f
    def feet(s, p): return min(s.d.xpos[s.m.body(p + 'foot' + k).id][2] for k in 'LR')
    def touching(s, p):
        ids = set(s.part[p]); m, d = s.m, s.d
        return any((m.geom_bodyid[c.geom1] in ids) != (m.geom_bodyid[c.geom2] in ids) for c in d.contact[:d.ncon])
    def run(s, T, step):
        while s.d.time < T:
            s.drag(); step(s.d.time); mj.mj_step(s.m, s.d); s.r(s.d)
            if len(s.C[s.p[0]] if s.p else [0]) < len(s.r.T):
                for p in s.p: s.C[p].append(s.com(p)); s.V[p].append(s.vel(p))
        assert np.isfinite(s.d.qpos).all() and np.abs(s.d.qpos).max() < 1e4, 'blew up'
    def save(s, name, **k): s.r.save(name, **{'com_' + p: np.array(c) for p, c in s.C.items()}, **{'vel_' + p: np.array(c) for p, c in s.V.items()}, **k)
STAND = dict(sh_yL=6, sh_yR=6, elL=-14, elR=-14, bend=2, sh_xL=0, sh_xR=0, hip_xL=0, hip_xR=0, knL=0, knR=0, anL=0, anR=0, neck=0)
CROUCH = dict(STAND, hip_xL=-78, hip_xR=-78, knL=96, knR=96, anL=-28, anR=-28, bend=34, sh_xL=42, sh_xR=42, elL=-20, elR=-20, neck=-22)
FLY = dict(STAND, sh_xL=-165, sh_xR=-165, elL=-8, elR=-8, anL=28, anR=28, hip_xL=6, hip_xR=6, bend=-6, neck=-18)
FLOAT = dict(STAND, sh_yL=-62, sh_yR=-62, sh_xL=-18, sh_xR=-18, elL=-26, elR=-26, hip_xL=-24, hip_xR=-10, knL=44, knR=24, bend=8, neck=10, anL=15, anR=15)
FALLP = dict(STAND, sh_yL=-78, sh_yR=-78, sh_xL=-14, sh_xR=-14, elL=-22, elR=-22, hip_xL=-20, hip_xR=-20, knL=20, knR=20, bend=10, neck=22, anL=0, anR=0)
READY = dict(STAND, sh_yL=-45, sh_yR=-45, sh_xL=-40, sh_xR=-40, elL=-30, elR=-30, hip_xL=-22, hip_xR=-22, knL=28, knR=28, bend=10, neck=20, anL=-6, anR=-6)
DEEP = dict(CROUCH, hip_xL=-98, hip_xR=-98, knL=122, knR=122, sh_xL=-62, sh_xR=-62, bend=46, elL=-20, elR=-20, anL=-28, anR=-28, neck=-10)
STIFF = dict(STAND, sh_yL=-30, sh_yR=-30, bend=0, anL=0, anR=0)
def mixp(a, b, u): u = min(1, max(0, u)); u = u * u * (3 - 2 * u); return {k: a.get(k, 0) * (1 - u) + b.get(k, 0) * u for k in {**a, **b}}
def jump(name, H, at=(0, 0, 0), yaw=0., fwd=0., side=0., geoms='', land='bend', T=None, t0=1.0, wind=(0, 0, 0), fly=FLY, floaty=FLOAT, hook=None, bodies='', excl='', eq='', exact=True, extra=None, after=2.4, save=True, floor=True, stop_z=None, others={}, lean=0., post=None, quiet=False):
    """One jump: stand, crouch, take off so the body rises exactly H metres, land. fwd/side = horizontal speed at takeoff (heading frame), chosen by the jumper."""
    v0 = math.sqrt(2 * G * H); best = None
    for it in range(7 if exact else 1):
        S = Sim({'m_': ((at[0], at[1], at[2] + .012), yaw), **others}, geoms, bodies, eq, wind=wind, excl=excl, floor=floor); m, d = S.m, S.d; st = dict(ph=0, z=None, top=-1, tl=None, ta=None, c0=None); a = S.dof['m_']; acc = v0 * v0 / (2 * .36); tp = v0 / acc; ext = extra(S) if extra else None; h = Rz(math.radians(yaw)) @ np.array([side, fwd, 0])
        def step(t):
            if ext: ext(t, st)
            if st['ph'] == 0:
                if t < .1: st['c0'] = S.com('m_')
                ctl(m, d, 'm_', mixp(STAND, CROUCH, (t - t0 + .55) / .45)); S.upright('m_', 1.4, lean=.42 * min(1, max(0, (t - t0 + .55) / .45))); S.hold('m_', np.array(at[:2]) + (Rz(math.radians(yaw)) @ np.array([0, .0, 0]))[:2])
                if t >= t0: st['ph'] = 1; st['z'] = st['c0'][2]
            if st['ph'] == 1:   # the power: a steady push over 0.36 m, the same for every part of the body
                u = min(1, (t - t0) / tp); ctl(m, d, 'm_', mixp(CROUCH, fly, u * 1.3)); S.upright('m_', 1.); vz = S.vel('m_'); d.qvel[a:a + 2] += h[:2] * u - vz[:2]; vz = vz[2]; d.qvel[a + 2] += acc * (t - t0 + m.opt.timestep) - vz
                if t - t0 >= tp: d.qvel[a + 3:a + 6] = 0; d.qvel[a:a + 3] += [*h[:2], v0] - S.vel('m_'); st['ph'] = 2
            elif st['ph'] == 2:
                c, v = S.com('m_'), S.vel('m_'); st['top'] = max(st['top'], c[2]); left = v[2]; gz = c[2] - st['z']; pose = mixp(floaty, fly, left / 7.) if v[2] > 0 else mixp(floaty, FALLP, -left / 7.)
                if v[2] < 0:
                    low = S.feet('m_') - (stop_z if stop_z is not None else 0); tt = low / max(.1, -v[2])
                    if land == 'bend': pose = mixp(READY, pose, (tt - .12) / .3)
                    if land == 'stiff': pose = mixp(STIFF, pose, (tt - .1) / .3)
                ctl(m, d, 'm_', pose); S.upright('m_', .8, lean=lean * min(1, max(0, -left / 9)))
                if st['ta'] is None and v[2] <= 0: st['ta'] = t
                if v[2] < 1 and S.touching('m_') and t > t0 + .1: st['ph'] = 3; st['tl'] = t; st['vl'] = v.copy(); st['cl'] = S.com('m_')
            elif st['ph'] == 3:
                u = t - st['tl']; e = post or STAND
                if land == 'bend': ctl(m, d, 'm_', mixp(DEEP, e, (u - .55) / .9)); S.upright('m_', 1.6, lean=.45 * max(0, 1 - max(0, u - .55) / .9)); f = [d.xpos[m.body('m_foot' + k).id][:2] for k in 'LR']; S.hold('m_', np.mean(f, 0) + (Rz(math.radians(yaw)) @ np.array([0, .04, 0]))[:2], min(1, u * 3))
                elif land == 'stiff': ctl(m, d, 'm_', mixp(STIFF, dict(STAND, hip_xL=-50, hip_xR=-50, knL=70, knR=60, bend=30, sh_xL=-60, sh_xR=-70, elL=-50, elR=-60), (u - .1) / .5))
                else: ctl(m, d, 'm_', land)
            if hook: hook(S, t, st)
        S.run(T or 60, step) if T else run_until(S, step, st, after)
        rise = st['top'] - st['z']
        if not exact or abs(rise - H) < .004 * max(1, H ** .5): break
        v0 *= math.sqrt(H / max(.05, rise)) if H > 3 else 1; v0 += 0 if H > 3 else (H - rise) * G / max(1, v0)
    i = {k: (round(float(st[k]), 2) if isinstance(st[k], (int, float)) else None) for k in ('ta', 'tl')}
    if not quiet: print(name, 'H', H, 'rise', round(rise, 3), 'v0 km/h', round(v0 * 3.6), 'land km/h', round(-st['vl'][2] * 3.6) if 'vl' in st else None, 'apex/land t', i, 'end com', S.C['m_'][-1].round(2), 'head z', round(float(d.xpos[m.body('m_head').id][2]), 2), flush=True)
    if save: S.save(name, t0=t0, ta=st['ta'] or -1, tl=st['tl'] or -1, v0=v0, H=H)
    return S, st
def run_until(S, step, st, after):
    while st['tl'] is None or S.d.time < st['tl'] + after:
        S.run(S.d.time + .02, step)
        if S.d.time > 70: break
