"""Detailed things cut in two (long-form #20): any Blender meshes are split by a plane, the cut is closed with a face of its own, and every half becomes a rigid body in MuJoCo.
Rig(bodies) : bodies = list of dict(name, objs=[blender objects], solid=True|False (one hull | one hull per object), mass, at). `cut(P, n, th, e1, t0, T, arc)` splits; `run()` simulates with joints that let go; `pose(t, dt)` moves the meshes."""
import sys, os, math; import numpy as np, bpy, bmesh, mujoco; from mathutils import Vector, Matrix; from scipy.spatial.transform import Rotation as Ro
from bkit import *
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def baked(o, M=None):      # mesh of an object with its modifiers, in world coordinates
    dg = bpy.context.evaluated_depsgraph_get(); q = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(q, depsgraph=dg); me.transform(o.matrix_world); return me
def split(me, P, n, th, cap, join=1e-5):      # -> [upper, lower], either may be None; the cap has material `cap` (added last)
    R = []
    for s in (1, -1):
        b = bmesh.new(); b.from_mesh(me); q = Vector(np.asarray(P) + np.asarray(n) * s * th / 2); g = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=q, plane_no=Vector(np.asarray(n) * s), clear_inner=True, clear_outer=False, dist=1e-6)
        if not b.verts: b.free(); R.append(None); continue
        e = [x for x in g['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]; m2 = bpy.data.meshes.new(me.name + ('u' if s > 0 else 'l')); [m2.materials.append(m) for m in me.materials]
        if e and cap is not None:
            bmesh.ops.remove_doubles(b, verts=list({v for x in e for v in x.verts}), dist=join); e = [x for x in b.edges if all(abs((np.array(v.co) - np.array(q)) @ np.asarray(n)) < 2e-5 for v in x.verts)]; m2.materials.append(cap); f = bmesh.ops.triangle_fill(b, use_beauty=True, use_dissolve=False, edges=e, normal=Vector(np.asarray(n) * -s)); k = len(m2.materials) - 1
            for x in f['geom']:
                if isinstance(x, bmesh.types.BMFace): x.material_index = k; x.smooth = False
        b.to_mesh(m2); b.free(); R.append(m2)
    return R
def verts(me): a = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(float)
class Rig:
    def __init__(S, B): S.B = B; S.H = []; S.ex = []
    def cut(S, P, n, th, when):      # when(p) -> the moment the blade comes by
        n = unit(n); S.P, S.n, S.th = np.asarray(P, float), n, th; bpy.context.view_layer.update(); H = []
        for i, b in enumerate(S.B):
            M = [baked(o) for o in b['objs']]; W = [split(m, P, n, th, b.get('cap')) for m in M]; c0 = np.concatenate([verts(m) for m in M]).mean(0); tc = when(c0); whole = all(w[0] is None for w in W) or all(w[1] is None for w in W)
            for s in (0, 1):
                ms = [w[s] for w in W if w[s] is not None]
                for m in ms: a = m.attributes.new('loc', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (verts(m) - b.get('org', c0)).astype('f4').ravel())
                if ms: H.append(dict(b, name=f'{b["name"]}{"ul"[s]}', src=i, side=1 - 2 * s, me=ms, cut=not whole, tc=tc))
            for m in M: a = m.attributes.new('loc', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', (verts(m) - b.get('org', c0)).astype('f4').ravel())
            b['whole'] = None if whole else M
            [bpy.data.objects.remove(o) for o in b['objs']]
        for h in H:
            p = np.concatenate([verts(m) for m in h['me']]); h['c'] = (p.min(0) + p.max(0)) / 2
            if not h.get('geoms'): h['hull'] = [verts(m) - h['c'] for m in h['me']] if h.get('each') else [p - h['c']]
        S.H = H; return S
    def xml(S, floor=True, solref='.01 1', extra='', fr=.5, grav=9.81):
        me, bo = [], []
        for h in S.H:
            g = ''
            if h.get('geoms'): g = h['geoms'](h)
            else:
                for k, p in enumerate(h['hull']):
                    if len(p) > 300: p = p[np.random.default_rng(1).choice(len(p), 300, replace=False)] if False else hull_(p)
                    nm = f'{h["name"]}_{k}'; me.append(f'<mesh name="{nm}" vertex="{" ".join(f"{x:.5f}" for x in p.ravel())}"/>'); g += f'<geom type="mesh" mesh="{nm}" density="{h.get("rho", 500)}" friction="{h.get("fr", fr)} .01 .003"/>'
            h['xml'] = g
        ix = {h['name']: h for h in S.H}; par = lambda h: ix[h['parent'] + 'ul'[h['side'] < 0]] if h.get('parent') else None
        for h in S.H:
            if h.get('parent'): continue
            kid = ''.join(f'<body name="{c["name"]}" pos="{" ".join(f"{x:.5f}" for x in c["c"] - h["c"])}"><joint type="hinge" axis="{c.get("axis", "0 1 0")}" damping="{c.get("damp", .1)}"/>{c["xml"]}</body>' for c in S.H if par(c) is h); bo.append(f'<body name="{h["name"]}" pos="{" ".join(f"{x:.5f}" for x in h["c"])}"><freejoint/>{h["xml"]}{kid}</body>')
        return f'<mujoco><option timestep=".0005" gravity="0 0 {-grav}" integrator="implicitfast"/><size memory="400M"/><default><geom solref="{solref}" condim="4"/></default><asset>{"".join(me)}</asset><worldbody>{"<geom type=\'plane\' size=\'200 200 1\' friction=\'.7 .01 .003\'/>" if floor else ""}{extra}{"".join(bo)}</worldbody><contact>{"".join(f"<exclude body1=\'{a}\' body2=\'{b}\'/>" for a, b in S.ex)}</contact></mujoco>'
    def run(S, T, out, v0=None, hold=None, joints=(), kick=None, fps=120, **k):      # hold: seconds during which everything stays where it is; joints (name a, name b, force N, torque N m): glued until torn; v0(h) -> velocity
        m = mujoco.MjModel.from_xml_string(S.xml(**k)); d = mujoco.MjData(m); mujoco.mj_forward(m, d); S.ex = sorted({tuple(sorted((m.body(int(m.geom_bodyid[c.geom1])).name, m.body(int(m.geom_bodyid[c.geom2])).name))) for c in d.contact if c.dist < -.001 and m.geom_bodyid[c.geom1] and m.geom_bodyid[c.geom2]}); m = mujoco.MjModel.from_xml_string(S.xml(**k)); d = mujoco.MjData(m);
        dt = m.opt.timestep; id = {h['name']: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, h['name']) for h in S.H}; J = []
        mujoco.mj_forward(m, d); qa = [m.jnt_qposadr[m.body_jntadr[id[h['name']]]] for h in S.H]; va = [m.jnt_dofadr[m.body_jntadr[id[h['name']]]] for h in S.H]; x0 = d.qpos.copy(); free = np.array([bool(h.get('parent')) for h in S.H]); hold = hold or (lambda h: 0.); Q = []
        for a, b, F, M in joints:
            if a in id and b in id: A, B_ = id[a], id[b]; Ra = d.xmat[A].reshape(3, 3); Rb = d.xmat[B_].reshape(3, 3); w = (d.xpos[A] + d.xpos[B_]) / 2; mu = 1 / (1 / m.body_mass[A] + 1 / m.body_mass[B_]); iu = 1 / (1 / m.body_inertia[A].mean() + 1 / m.body_inertia[B_].mean()); J.append([A, B_, Ra.T @ (w - d.xpos[A]), Rb.T @ (w - d.xpos[B_]), Ra.T @ Rb, F, M, mu, iu, True])
        for h, v in zip(S.H, va):
            if v0 and not h.get("parent"): d.qvel[v:v + 3] = v0(h)
        n = int(T * fps); sub = int(round(1 / fps / dt)); t = 0.
        for f in range(n):
            mujoco.mj_kinematics(m, d); Q.append(np.concatenate([np.r_[d.xpos[id[h['name']]], d.xquat[id[h['name']]]] for h in S.H]))
            for _ in range(sub):
                d.xfrc_applied[:] = 0
                for i, h in enumerate(S.H):
                    if not free[i]:
                        if t >= hold(h): free[i] = True; kick and d.qvel.__setitem__(slice(va[i], va[i] + 6), kick(h)) if kick and kick(h) is not None else None
                        else: d.qpos[qa[i]:qa[i] + 7] = x0[qa[i]:qa[i] + 7]; d.qvel[va[i]:va[i] + 6] = 0
                for j in J:
                    if not j[9]: continue
                    A, B_, pa, pb, R0, F, M, mu, iu, _ = j; Ra, Rb = d.xmat[A].reshape(3, 3), d.xmat[B_].reshape(3, 3); ra, rb = Ra @ pa, Rb @ pb; va_, vb_ = d.cvel[A], d.cvel[B_]; wa, wb = va_[:3], vb_[:3]; ca, cb = d.subtree_com[m.body_rootid[A]], d.subtree_com[m.body_rootid[B_]]; ua = va_[3:] + np.cross(wa, d.xpos[A] + ra - ca); ub = vb_[3:] + np.cross(wb, d.xpos[B_] + rb - cb); k_ = mu * 250. ** 2; f_ = k_ * (d.xpos[B_] + rb - d.xpos[A] - ra) + 2 * .3 * mu * 250. * (ub - ua); E = Rb @ R0.T @ Ra.T; w_ = .5 * np.array([E[2, 1] - E[1, 2], E[0, 2] - E[2, 0], E[1, 0] - E[0, 1]]); tq = iu * 250. ** 2 * w_ + 2 * .3 * iu * 250. * (wb - wa)
                    if np.linalg.norm(f_) > F or np.linalg.norm(tq) > M: j[9] = False; continue
                    d.xfrc_applied[A, :3] += f_; d.xfrc_applied[A, 3:] += tq + np.cross(d.xpos[A] + ra - d.xipos[A], f_); d.xfrc_applied[B_, :3] -= f_; d.xfrc_applied[B_, 3:] -= tq + np.cross(d.xpos[B_] + rb - d.xipos[B_], f_)
                mujoco.mj_step(m, d); t += dt
        Q = np.array(Q, 'f4').reshape(n, len(S.H), 7); os.makedirs(os.path.dirname(out), exist_ok=True); np.savez(out, Q=Q, fps=fps, c=np.array([h['c'] for h in S.H])); v = np.linalg.norm(np.diff(Q[..., :3], axis=0), axis=2) * fps; w = 2 * np.arccos(np.clip(np.abs((Q[1:, :, 3:] * Q[:-1, :, 3:]).sum(2)), 0, 1)) * fps / 6.283; print('bodies', len(S.H), 'glued', sum(j[9] for j in J), 'of', len(J), 'fastest m/s %.1f' % v.max(), 'turns a second: 95%% %.1f max %.1f' % (np.percentile(w, 95), w.max()), flush=True); S.use(out); return S
    def use(S, f): z = np.load(f); S.Q, S.fps = z['Q'], float(z['fps']); return S
    def draw(S):      # the objects that are shown
        S.O, S.W = [], []
        for h in S.H:
            L = []
            for m in h['me']: m.transform(Matrix.Translation(Vector(-h['c']))); o = link(bpy.data.objects.new(h['name'], m)); o.rotation_mode = 'QUATERNION'; L.append(o)
            S.O.append(L)
        for i, b in enumerate(S.B):
            L = []
            if b['whole']:
                j = next(j for j, h in enumerate(S.H) if h['src'] == i)
                for m in b['whole']: m.transform(Matrix.Translation(Vector(-S.H[j]['c']))); o = link(bpy.data.objects.new('w' + b['name'], m)); o.rotation_mode = 'QUATERNION'; L.append((o, j))
            S.W.append(L)
        return S
    def at(S, t): f = min(max(t * S.fps, 0), len(S.Q) - 1.001); i = int(f); u = f - i; a, b = S.Q[i], S.Q[i + 1]; p = a[:, :3] * (1 - u) + b[:, :3] * u; q = a[:, 3:] * (1 - u) + np.where((a[:, 3:] * b[:, 3:]).sum(1, keepdims=True) < 0, -1, 1) * b[:, 3:] * u; return p, q / np.linalg.norm(q, axis=1, keepdims=True)
    def pose(S, t, dt):      # with the way travelled during the exposure
        K = [S.at(u) for u in (t - dt, t, t + dt)]; rise = getattr(S, 'rise', None); K = [rise(u, p, q) for (p, q), u in zip(K, (t - dt, t, t + dt))] if rise else K
        def put(o, j, hide):
            o.hide_render = bool(hide); o.animation_data_clear()
            if hide: return
            for k, (p, q) in enumerate(K): o.location = p[j]; o.rotation_quaternion = q[j]; o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_quaternion', frame=k)
            for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(x, 'interpolation', 'LINEAR') for x in c.keyframe_points]
        for j, h in enumerate(S.H): [put(o, j, h['cut'] and t < h['tc']) for o in S.O[j]]
        for i, L in enumerate(S.W): [put(o, j, t >= S.H[j]['tc']) for o, j in L]
def hull_(p):
    from scipy.spatial import ConvexHull; v = p[ConvexHull(p).vertices]
    if len(v) > 160: r = np.random.default_rng(0); d = r.normal(0, 1, (160, 3)); v = v[np.unique((v @ d.T).argmax(0))]
    return v
