"""Four kilometres of traffic jam lose their roofs (long-form #20, swing 13).   python gpu/sbjam.py sim  -> out/sb/jam.npz      blender-env python gpu/sbjam.py OUT PCT SPP EX 't|ex,ey,ez:tx,ty,tz:FOV' ..
x along the motorway, y across, metres; the blade sweeps level, CUT m above the road, from a car in the middle. A few cm of glass and steel turn to gas in every car: the push throws the roofs 1-5 m up (rigid bodies in MuJoCo, air drag, they land on what stands there). Far away the same flights are used again."""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_)
import numpy as np
CUT, T0, TS, ARC, L = 1.08, .6, 1.5, math.radians(330), 4096.; HILT = np.array([2., 0., CUT]); LANES = [s * (3.6 + 3.6 * k) for s in (-1, 1) for k in range(5)]; X1 = 175.
def when(x, y): a = np.arctan2(y - HILT[1], x - HILT[0]) ; return T0 + (a + ARC / 2) / ARC * TS      # from behind the left shoulder round to the right
def dir_(t): a = -ARC / 2 + ARC * np.clip((t - T0) / TS, 0, 1); return np.array([math.cos(a), math.sin(a), 0.])
def jam():      # every vehicle: x, y, heading, kind (0-7 car colours, 8 truck, 9 bus)
    r = np.random.default_rng(12); V = []
    for ln, y in enumerate(LANES):
        x = -L * .8 + r.uniform(0, 6)
        while x < L * .8:
            k = 8 if r.random() < (.10 if abs(y) > 13 else .015) else 9 if r.random() < .02 else int(r.integers(0, 8)); l = (4.5, 14.5, 11.)[max(0, k - 7)]
            if abs(y) < 8 and -60 < x < 60: k = min(k, 7) ; l = 4.5
            V.append((x + l / 2, y + r.normal(0, .12), 0. if y < 0 else math.pi, k)); x += l + r.uniform(1.3, 3.6)
    V = np.array(V); V[:, 2] += r.normal(0, .012, len(V)); return V
UP = {0: (2.1, 1.44, .36), 8: (12.4, 2.5, 2.9), 9: (10.6, 2.5, 2.05)}      # size of what is above the cut: car, trailer, bus
POLES = [(x, 0.) for x in range(-160, 161, 40) if x not in (0, 40)]; GX = 40.
def sim(T=9., fps=60):
    import mujoco; V = jam(); near = np.flatnonzero((np.abs(V[:, 0]) < X1)); r = np.random.default_rng(3); bo = []
    for i in near:
        x, y, h, k = V[i]; k = int(k); u = UP[max(0, k) if k > 7 else 0]; q = f'euler="0 0 {math.degrees(h):.2f}"'
        if k < 8: bo.append(f'<geom type="box" pos="{x} {y} .55" size="2.15 .9 .42" {q}/><body name="r{i}" pos="{x} {y} {CUT + u[2] / 2 + .02}" {q}><freejoint/><geom type="box" size="{u[0] / 2 * .7} {u[1] / 2} {u[2] / 2}" mass="95"/><geom type="box" size="{u[0] / 2} {u[1] / 2} .03" pos="0 0 {-u[2] / 2 + .03}" mass="25"/></body>')
        else: bo.append(f'<geom type="box" pos="{x} {y} .55" size="{(7. if k == 8 else 5.4)} 1.25 .50" {q}/><body name="r{i}" pos="{x + (-1. if k == 8 else 0) * math.cos(h)} {y} {CUT + u[2] / 2 + .02}" {q}><freejoint/><geom type="box" size="{u[0] / 2} {u[1] / 2} {u[2] / 2}" mass="{2600 if k == 8 else 2200}"/></body>')
    for j, (x, y) in enumerate(POLES): bo.append(f'<body name="p{j}" pos="{x} {y} {CUT + 5.5}"><freejoint/><geom type="cylinder" size=".10 5.45" mass="260"/><geom type="box" pos="0 0 5.4" size=".12 2.6 .06" mass="40"/></body>')
    bo.append(f'<body name="g" pos="{GX} 0 {CUT + 3.}"><freejoint/><geom type="box" pos="0 -20.6 0" size=".18 .18 2.95" mass="700"/><geom type="box" pos="0 20.6 0" size=".18 .18 2.95" mass="700"/><geom type="box" pos="0 0 3.3" size=".35 20.9 .40" mass="2600"/><geom type="box" pos="-.5 -10.5 3.9" size=".10 7.2 1.65" mass="700"/><geom type="box" pos="-.5 10.5 3.9" size=".10 7.2 1.65" mass="700"/></body>')
    m = mujoco.MjModel.from_xml_string(f'<mujoco><option timestep=".0025" integrator="implicitfast" density="1.2" viscosity="0.00002"/><size memory="800M"/><default><geom solref=".012 1" friction=".55 .01 .003" condim="4"/></default><worldbody><geom type="plane" size="900 900 1"/>{"".join(bo)}</worldbody></mujoco>'); d = mujoco.MjData(m); nb = [f'r{i}' for i in near] + [f'p{j}' for j in range(len(POLES))] + ['g']; b = np.array([m.body(n).id for n in nb]); qa = m.jnt_qposadr[m.body_jntadr[b]]; va = m.jnt_dofadr[m.body_jntadr[b]]; x0 = d.qpos.copy(); mujoco.mj_forward(m, d)
    tc = np.r_[when(V[near, 0], V[near, 1]), [when(x, y) for x, y in POLES], when(GX, 20.)]; k = np.r_[V[near, 3], np.full(len(POLES), 20), 21]; kick = np.zeros((len(b), 6))
    for j in range(len(b)):
        if k[j] < 8: kick[j] = [*r.normal(0, 1.0, 2), r.uniform(4.2, 9.8), *(r.normal(0, 1, 3) * [2.6, 2.6, 1.])]
        elif k[j] < 10: s = r.choice([-1, 1]); kick[j] = [r.normal(0, .3), s * r.uniform(.6, 1.4), r.uniform(1.4, 2.4), s * -r.uniform(.5, .9), r.normal(0, .12), r.normal(0, .15)]
        elif k[j] == 20: kick[j] = [0, 0, .3, r.normal(0, .25), r.choice([-1, 1]) * r.uniform(.12, .3), 0]
        else: kick[j] = [0, 0, .2, 0, -.10, .02]
    free = np.zeros(len(b), bool); n = int(T * fps); sub = round(1 / fps / m.opt.timestep); Q = np.zeros((n, len(b), 7), 'f4'); t0 = time.time(); t = 0.
    for f in range(n):
        Q[f] = np.stack([d.qpos[a:a + 7] for a in qa])
        for _ in range(sub):
            go = ~free & (t >= tc)
            for j in np.flatnonzero(go): d.qvel[va[j]:va[j] + 6] = kick[j]
            free |= go; hold = np.flatnonzero(~free)
            for j in hold: d.qpos[qa[j]:qa[j] + 7] = x0[qa[j]:qa[j] + 7]; d.qvel[va[j]:va[j] + 6] = 0
            mujoco.mj_step(m, d); t += m.opt.timestep
        if f % 60 == 0: print(f, f'{time.time() - t0:.0f}s contacts {d.ncon} highest {Q[f, :, 2].max():.1f}', flush=True)
    w = 2 * np.arccos(np.clip(np.abs((Q[1:, :, 3:] * Q[:-1, :, 3:]).sum(2)), 0, 1)) * fps / 6.283; print('turns a second: 95%% %.2f, 99%% %.2f, max %.2f' % (*np.percentile(w, (95, 99)), w.max())); np.savez_compressed('out/sb/jam.npz', Q=Q, near=near, tc=tc, fps=fps)
if __name__ == '__main__' and sys.argv[1] == 'sim': sim(); sys.exit()
import bpy, sbcut as C, sbview as V_, sbblade as SB, oxsets as OS, herocar as HC; from bkit import *; from bview import solid2, flat, trees, haze; from models import M_, bx; from scipy.spatial.transform import Rotation as R3
COLS = ((.02, .10, .42), (.70, .70, .69), (.62, .30, .02), (.45, .02, .02), (.05, .20, .08), (.07, .07, .08), (.42, .40, .36), (.75, .58, .06))
def joined(name, ms, off):      # several meshes -> one object in no collection, moved by off
    import bmesh; b = bmesh.new(); mats = []
    for m in ms:
        k0 = len(b.faces); b.from_mesh(m); b.faces.ensure_lookup_table(); ix = []
        for q in m.materials:
            if q not in mats: mats.append(q)
            ix.append(mats.index(q))
        for f in b.faces[k0:]: f.material_index = ix[f.material_index] if ix else 0
    out = bpy.data.meshes.new(name); [out.materials.append(q) for q in mats]; b.transform(Matrix.Translation(Vector(off))); b.to_mesh(out); b.free(); return out
from mathutils import Matrix, Vector
def coll(name, meshes):
    c = bpy.data.collections.new(name); [c.objects.link(bpy.data.objects.new(f'{name}{k:02d}', m)) for k, m in enumerate(meshes)]; return c
SHELL = ('cabin',)
def opened(m):      # no lid of bodywork over the seats
    import bmesh; b = bmesh.new(); b.from_mesh(m); f = [q for q in b.faces if (lambda c: abs(c.y) < .70 and -1.72 < c.x < .84 and c.z > .84)(q.calc_center_median())]; bmesh.ops.delete(b, geom=f, context='FACES'); b.to_mesh(m); b.free(); return m
def hero(hot):      # the detailed car with seats, cut level
    root, wh = HC.car(COLS[0]); M = HC.mats(COLS[0]); B_ = lambda c, s, m, bev=.02, rot=(0, 0, 0): HC.box(M, root, c, s, m, bev, rot); sea = mat('seatj', (.36, .20, .10), .7)[0]; M['seat'] = sea
    for s in (-1, 1): B_((-.02, s * .40, .46), (.54, .50, .20), 'seat', .06); B_((-.34, s * .40, .78), (.17, .48, .58), 'seat', .06, (0, -.22, 0)); B_((-.45, s * .40, 1.17), (.10, .26, .17), 'seat', .04, (0, -.2, 0))
    B_((-1.02, 0, .48), (.55, 1.32, .20), 'seat', .06); B_((-1.38, 0, .78), (.16, 1.32, .52), 'seat', .06, (0, -.28, 0)); B_((.86, 0, .78), (.34, 1.46, .24), 'dark', .05); B_((.0, 0, .36), (2.4, 1.5, .06), 'dark', .02); bpy.ops.mesh.primitive_torus_add(major_radius=.185, minor_radius=.016, location=(.60, .40, .93), rotation=(0, -1.15, 0)); o = bpy.context.object; o.data.materials.append(M['dark']); o.parent = root; bpy.context.view_layer.update()
    O = [o for o in root.children_recursive if o.type == 'MESH']
    for o in O:
        if o.name.split('.')[0] in SHELL: q = o.modifiers.new('sh', 'SOLIDIFY'); q.thickness = .045; q.offset = -1
    W = [C.split(opened(C.baked(o)) if o.name.startswith('body') else C.baked(o), (0, 0, CUT), (0, 0, 1.), .03, hot) for o in O]; lo = joined('lo', [w[1] for w in W if w[1]], (0, 0, 0)); up = joined('up', [w[0] for w in W if w[0]], (0, 0, -(CUT + UP[0][2] / 2))); [bpy.data.objects.remove(o) for o in O]; return lo, up
def coloured(m, k):
    import shview as SV; d = m.copy(); p = SV.paint(f'jc{k}', COLS[k], 1.); [d.materials.__setitem__(i, p) for i, q in enumerate(d.materials) if q and q.name.startswith('hc_paint')]; return d
def big(kind, hot):      # truck or bus, as (below, above) the cut
    O = []; A = lambda c, s, m, b=.02: O.append(bx('bb', c, s, m, b)); dk = M_('bdk', (.02, .02, .022), .6); ty = M_('bty', (.025, .025, .027), .9); gl = mat('bgl', (.02, .03, .04), .08, spec=.8)[0]
    if kind == 8: w = mat('trl', (.74, .75, .76), .4)[0]; c = mat('cab', (.55, .05, .03), .3, coat=.5)[0]; st = mat('trs', (.05, .20, .46), .4)[0]; A((-1., 0, 2.55), (12.4, 2.5, 2.85), w); A((-1., 0, 2.9), (12.44, 2.54, .55), st); A((-1, 0, 1.0), (12.4, 2.4, .2), dk); A((6.35, 0, 1.75), (1.9, 2.45, 2.5), c, .18); A((7.1, 0, 2.15), (.5, 2.2, .85), gl, .1); A((6.5, 0, .55), (2.2, 2.3, .5), dk); X = (-6, -4.8, 4.2, 6.6)
    else: w = mat('busy', (.86, .46, .02), .35, coat=.3)[0]; A((0, 0, 1.75), (10.8, 2.5, 2.7), w, .22); A((-.3, 0, 2.25), (9.8, 2.53, .8), gl, .03); A((5.2, 0, 2.2), (.5, 2.2, 1.0), gl, .1); [A((-.3, s * 1.262, z), (10.4, .012, .09), dk, 0) for s in (-1, 1) for z in (1.28, 1.6)]; X = (-3.6, 3.8)
    for x in X: [O.append(lathe('bw', [(0, -.15), (.5, -.15), (.5, .15), (0, .15)], ty, 24, (x, s * 1.05, .5))) or setattr(O[-1], 'rotation_euler', (math.pi / 2, 0, 0)) for s in (-1, 1)]
    bpy.context.view_layer.update(); W = [C.split(C.baked(o), (0, 0, CUT), (0, 0, 1.), .03, hot) for o in O]; [bpy.data.objects.remove(o) for o in O]; dx = -1. if kind == 8 else 0.; return joined('blo', [w_[1] for w_ in W if w_[1]], (0, 0, 0)), joined('bup', [w_[0] for w_ in W if w_[0]], (-dx, 0, -(CUT + UP[kind][2] / 2)))
def text(s, size, at, rot, m):
    c = bpy.data.curves.new('tx', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .012; c.space_line = .95; c.materials.append(m); o = link(bpy.data.objects.new('tx', c)); o.location = at; o.rotation_euler = rot; return o
class Jam:
    def __init__(S, pct, spp):
        import thview as TV; S.sc, S.co = TV.begin(pct, spp); sky(40, 236, .085, turb=1.9); S.V = jam(); z = np.load('out/sb/jam.npz'); S.Q, S.near, S.tc, S.fps = z['Q'], z['near'], z['tc'], float(z['fps']); r = np.random.default_rng(2); S.cen = HILT
        hot, S.now = V_.nowmat('hotj', (.05, .035, .03), tau=3.5, e=13.); hot2 = mat('hotr', (.06, .04, .035), .6, emit=3.5)[0]; hot2.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1., .18, .02, 1); lo, up = hero(hot2); los = [coloured(lo, k) for k in range(8)]; ups = [coloured(up, k) for k in range(8)]; t, b = big(8, hot2), big(9, hot2); los += [t[0], b[0]]; ups += [t[1], b[1]]; S.hot = hot2.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        S.iu = instancer('iu', coll('cu', ups)); V = S.V; il = instancer('il', coll('cl', los)); pts(il, np.c_[V[:, :2], 0 * V[:, 0]], np.c_[0 * V[:, 0], 0 * V[:, 0], V[:, 2]], np.ones(len(V)), V[:, 3].astype(int)); S.tv = when(V[:, 0], V[:, 1]); nk = np.array([max(0, k - 7) for k in V[S.near, 3].astype(int)]); S.src = np.zeros(len(V), int)      # whose flight each one uses
        for c in range(3): m = np.flatnonzero(np.clip(V[:, 3] - 7, 0, 9).astype(int) == c); pool = np.flatnonzero(nk == c); S.src[m] = r.choice(pool, len(m))
        S.src[S.near] = np.arange(len(S.near)); S.far = np.ones(len(V), bool); S.far[S.near] = False
        rd = solid2('tarj', (.070, .070, .073), 1.2); flat('road', rd, -9000, -21.5, 9000, 21.5, 0.); w = M_('whj', (.66, .66, .62), .7); dash = np.arange(-900, 900, 12.); [boxes(f'ln{y}', np.c_[dash, np.full(len(dash), y), np.full(len(dash), .004)], [(3., .14, .006)] * len(dash), w) for y in [s * (5.4 + 3.6 * k) for s in (-1, 1) for k in range(4)]]; [flat(f'ed{y}', w, -9000, y - .08, 9000, y + .08, .004) for y in (-19.9, -1.6, 1.6, 19.9)]; con = solid2('barr', (.42, .41, .38), .8); boxes('bar', [(0, 0, .40), (0, -21.8, .40), (0, 21.8, .40)], [(18000, .45, .80), (18000, .4, .8), (18000, .4, .8)], con)
        g, t_, b_ = mat('landj', rough=.95, spec=.1); t_.links.new(ramp(t_, noise(t_, .02, 12., .7), [(.3, (.16, .13, .06)), (.5, (.24, .19, .09)), (.7, (.13, .14, .05))]), b_.inputs['Base Color']); flat('land', g, -30000, -30000, 30000, 30000, -.06)
        n = 110; X, Y = np.meshgrid(np.linspace(-9000, 9000, 2 * n), np.linspace(150, 7000, n)); hl = lambda x, y: np.clip((y - 250) / 2200, 0, 1) ** 1.3 * (210 + 120 * np.sin(x / 830 + y / 1500) + 75 * np.sin(x / 310 - y / 420) + 30 * np.sin(x / 120 + y / 170)); i = np.arange(2 * n * n).reshape(n, 2 * n); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        for s in (-1, 1): mesh(f'hill{s}', np.c_[X.ravel(), s * Y.ravel(), hl(X.ravel(), Y.ravel()) - .1], F if s > 0 else F[:, ::-1], g, True)
        trees([(r.uniform(-500, 500), r.choice([-1, 1]) * r.uniform(30, 150), r.uniform(5, 10)) for _ in range(150)], r); n = 420; P = np.c_[r.uniform(-2600, 2600, n), r.choice([-1, 1], n) * r.uniform(60, 420, n)]; h = r.uniform(5, 15, n); boxes('shops', np.c_[P, h / 2], np.c_[r.uniform(14, 50, n), r.uniform(12, 32, n), h], solid2('shopm', (.50, .45, .38), 6.))
        ga = mat('galv', (.50, .52, .53), .4, metal=.8)[0]; gn = mat('signg', (.0, .17, .075), .45)[0]; wt = mat('signw', (.85, .85, .82), .5)[0]; S.E = []
        boxes('pst', [(x, y, CUT / 2) for x, y in POLES] + [(GX, s * 20.6, CUT / 2) for s in (-1, 1)], [(.2, .2, CUT)] * len(POLES) + [(.36, .36, CUT)] * 2, ga)
        for x, y in POLES: e = bpy.data.objects.new('pole', None); link(e); q = [lathe('pl', [(0, -5.45), (.11, -5.45), (.07, 5.4), (0, 5.4)], ga, 16), bx('arm', (0, 0, 5.4), (.12, 5.2, .10), ga, 0), bx('lh', (0, 2.5, 5.36), (.3, .8, .12), ga, .03), bx('lh', (0, -2.5, 5.36), (.3, .8, .12), ga, .03)]; [setattr(o, 'parent', e) for o in q]; S.E.append(e)
        e = bpy.data.objects.new('gantry', None); link(e); q = [bx('gp', (0, s * 20.6, 0), (.36, .36, 5.9), ga, .02) for s in (-1, 1)] + [bx('gb', (0, 0, z), (.16, 41.8, .14), ga, 0) for z in (2.95, 3.65)] + [bx('gd', (0, y, 3.3), (.08, .08, .78), ga, 0) for y in np.arange(-20, 20.1, 1.25)]
        for y, s1 in ((-10.5, 'EXPECT\nDELAYS'), (10.5, 'EXPECT\nDELAYS')): q += [bx('sb', (-.5, y, 3.9), (.14, 14.4, 3.3), gn, .03), bx('se', (-.49, y, 3.9), (.14, 14.6, 3.5), wt, .03), text(s1, 1.72, (-.59, y, 3.9), (math.pi / 2, 0, -math.pi / 2), wt), bx('se2', (.1, y, 3.9), (.04, 14.4, 3.3), ga, .02)]
        for o in q: o.parent = e
        S.E.append(e); [setattr(e, 'rotation_mode', 'QUATERNION') for e in S.E]; S.tb, S.te = V_.tube(1., .08, 400., 26.); haze(3600.); S.sc.render.motion_blur_shutter = .5; import sbhilt as HI; S.hi = HI.Hilt(gloves=True); S.nr = len(S.near)
        r = np.random.default_rng(7); nn = S.near[V[S.near, 3] < 8]; n = 9000; i = r.choice(nn, n); u = r.random(n); side = r.choice([-1, 1], n); S.sp = np.c_[V[i, 0] + r.uniform(-1.1, .9, n), V[i, 1] + side * r.uniform(.5, .8, n), np.full(n, CUT)]; S.st = when(S.sp[:, 0], S.sp[:, 1]); S.sv = np.c_[r.normal(0, 2.4, (n, 2)), r.gamma(2., 1.5, n)]; S.sl = r.uniform(.3, 1., n); S.sr = r.uniform(.3, 1, n) * .016
    def at(S, t): f = np.clip(np.asarray(t) * S.fps, 0, len(S.Q) - 1.001); return f
    def draw(S, t, dt, e, g, fov, out, on=1.):
        V = S.V; i = S.src; f = S.at(np.where(S.far, t - S.tv + S.tc[i], t)); a = f.astype(int); u = (f - a)[:, None]; A, B = S.Q[a, i], S.Q[np.minimum(a + 1, len(S.Q) - 1), i]; p = A[:, :3] * (1 - u) + B[:, :3] * u; sg = np.where((A[:, 3:] * B[:, 3:]).sum(1, keepdims=True) < 0, -1, 1); q = A[:, 3:] * (1 - u) + sg * B[:, 3:] * u; o0 = V[S.near][i]; base = S.Q[0, i, :2]; p[:, :2] += np.where(S.far[:, None], V[:, :2] - o0[:, :2], 0); flip = S.far & (np.cos(V[:, 2] - o0[:, 2]) < 0); R = R3.from_quat(q[:, [1, 2, 3, 0]]); R = R * R3.from_rotvec(np.c_[0 * p[:, :2], np.where(flip, math.pi, 0)]); pts(S.iu, p, R.as_euler('xyz'), np.ones(len(V)), V[:, 3].astype(int)); S.hot.default_value = 7. * math.exp(-max(0, t - T0) / 3.5) if t > T0 else 0.
        for k, E in enumerate(S.E):
            E.animation_data_clear()
            for fr, tt in enumerate((t - dt, t, t + dt)): f = float(S.at(tt)); a = int(f); w = S.Q[a, S.nr + k] * (1 - f + a) + S.Q[a + 1, S.nr + k] * (f - a); E.location = w[:3]; E.rotation_quaternion = w[3:] / np.linalg.norm(w[3:]); E.keyframe_insert('location', frame=fr); E.keyframe_insert('rotation_quaternion', frame=fr)
        d = dir_(t); V_.point(S.tb, 1., HILT, d); S.tb.hide_render = on <= 0; S.hi.put(HILT, d, np.array([0, 0, 1.]), e); [setattr(o, 'hide_render', on <= 0) for o in S.hi.o]; OS.look(S.co, e, g, fov); S.co.data.clip_end = 40000; S.sc.frame_set(1); I, z = OS.shoot(S.sc, out); s = t - S.st; k = (s > 0) & (s < S.sl); s = s[k][:, None]
        if k.any(): I = SB.sparks(I, z, e, g, fov, S.sp[k] + S.sv[k] * s - np.array([0, 0, 4.905]) * s * s, (S.sv[k] - [0, 0, 9.81] * s) * dt * .5, np.float32([9., 3.6, .9]) * (.25 + (1 - s / S.sl[k][:, None])) ** 1.5, S.sr[k])
        if on <= 0: return I
        n = 1 if t + dt < T0 or t - dt > T0 + TS else 24; return SB.blade(I, z, e, g, fov, [(HILT, dir_(t + dt * .5 * s), L, .04) for s in (np.linspace(-.5, .5, n) if n > 1 else (0.,))], gain=on, rmin=1.4)
if __name__ == '__main__':
    out, pct, spp, ex = sys.argv[1:5]; t0 = time.time(); S = Jam(int(pct), int(spp)); print('built', round(time.time() - t0), flush=True)
    for j, a in enumerate(sys.argv[5:]): t, c = a.split('|'); e, g, v = c.split(':'); t0 = time.time(); V_.save(S.draw(float(t), 1 / 60, eval(e), eval(g), float(v), out, on=float(os.environ.get('ON', 1))), float(ex), f'{out}{j}'); print('SAVED', j, round(time.time() - t0, 1), flush=True)
