"""The space station and the 4,194 km lightsaber (long-form #20).   blender-env python gpu/sbiss.py OUT PCT SPP EX 'KIND,t|ex,ey,ez:tx,ty,tz:FOV' ..   KIND hit: slowed down 1,000 times, t = 0 when the beam reaches the middle; after: real time since then
Metres round the station, z = away from the Earth, x = along the truss. The beam is 61 m thick by now. Without air or weight every piece keeps the speed and the spin it got: straight lines, constant turns."""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_)
import numpy as np, cv2, bpy, sbview as V, sbblade as SB, oxsets as OS, oxlook as O, oxglobe as G; from bkit import *; from bview import solid2; from scipy.spatial.transform import Rotation as R3
G.AT['iss'] = (22., 38.); RB = 30.7; SUN = np.array([-.50, -.52, .69]); SUN /= np.linalg.norm(SUN); BT = np.array([.30, .954, 0.]); BT /= np.linalg.norm(BT)      # the beam comes up across the truss
def station():
    wh = solid2('mwhite', (.72, .72, .70), .6, .3); gr = mat('mgrey', (.42, .43, .44), .45, metal=.5)[0]; go = mat('mfoil', (.62, .40, .12), .35, metal=.8)[0]; dk = mat('mdark', (.06, .06, .07), .5)[0]; tr = mat('mtruss', (.58, .58, .57), .4, metal=.6)[0]
    pv, t, b = mat('pv', rough=.22, spec=.7); a = nd(t, 'ShaderNodeAttribute', attribute_name='uvp'); br = nd(t, 'ShaderNodeTexBrick', i_Scale=1., i_Brick_Width=.52, i_Row_Height=.52, i_Mortar_Size=.022, offset=0.); t.links.new(a.outputs['Vector'], br.inputs['Vector']); br.inputs['Color1'].default_value = (.018, .030, .085, 1); br.inputs['Color2'].default_value = (.026, .040, .105, 1); br.inputs['Mortar'].default_value = (.50, .36, .16, 1); t.links.new(br.outputs[0], b.inputs['Base Color'])
    P = {-1: [], 0: [], 1: []}; put = lambda s, o: (P[s].append(o), o)[1]
    def cyl(s, c, r, l, ax, m, seg=40): o = lathe('mod', [(0, -l / 2), (r * .55, -l / 2), (r * .92, -l / 2 + r * .35), (r, -l / 2 + r * .6), (r, l / 2 - r * .6), (r * .92, l / 2 - r * .35), (r * .55, l / 2), (0, l / 2)], m, seg); o.location = c; o.rotation_euler = {0: (0, math.pi / 2, 0), 1: (math.pi / 2, 0, 0), 2: (0, 0, 0)}[ax]; return put(s, o)
    def rod(s, p, q, w=.16, m=tr): p, q = np.array(p, float), np.array(q, float); d = q - p; o = boxes('rod', [(0, 0, 0)], [(w, w, np.linalg.norm(d))], m); o.location = (p + q) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(d)); return put(s, o)
    sd = lambda x: 0 if abs(x) < RB else int(np.sign(x))
    for i in range(24):      # truss: 108 m of lattice
        x0, x1 = -54 + i * 4.5, -49.5 + i * 4.5; s = sd((x0 + x1) / 2); c = [(1.9, 1.6), (-1.9, 1.6), (-1.9, -1.6), (1.9, -1.6)]
        for k in range(4): a, b = c[k], c[(k + 1) % 4]; rod(s, (x0, *a), (x1, *a), .22); rod(s, (x0, *a), (x0, *b), .14); rod(s, (x0, *a), (x1, *b), .10)
        i % 2 or put(s, boxes('ebox', [(x0 + 2.2, 0, 0)], [(2.6, 2.4, 1.9)], [gr, wh, go][i % 3]))
    for x in (-50, -36.5, 36.5, 50):      # eight wings, each two blankets 35 x 4.6 m with a mast between
        for sy in (-1, 1):
            s = sd(x); cyl(s, (x, sy * 2.6, 0), .55, 2.2, 1, gr); rod(s, (x, sy * 3, 0), (x, sy * 38, 0), .26, go)
            for d in (-2.75, 2.75):
                u = np.linspace(3.6, 37.6, 9); v = []; [v.extend([(x + d - 2.3, sy * y, .25 * math.sin(k * 1.3)), (x + d + 2.3, sy * y, .25 * math.sin(k * 1.3))]) for k, y in enumerate(u)]; f = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(8)]; o = mesh('wing', np.array(v), np.array(f), pv); attr(o, 'uvp', np.array(v)[:, [0, 1, 2]].astype('f4'), 'FLOAT_VECTOR'); put(s, o); rod(s, (x + d - 2.35, sy * 37.7, 0), (x + d + 2.35, sy * 37.7, 0), .22); rod(s, (x + d - 2.35, sy * 3.5, 0), (x + d + 2.35, sy * 3.5, 0), .3, go)
    for x in (-14, 14):
        for k in range(3): o = boxes('rad', [(0, 0, 0)], [(3.1, 20, .12)], wh); o.location = (x + (k - 1) * 3.4, -13, -1.5); put(0, o)
    for c, r, l, ax, m in (((0, -6, -4.3), 2.2, 9, 1, wh), ((0, 3, -4.3), 2.25, 8, 1, wh), ((0, 11.5, -4.3), 2.1, 8, 1, wh), ((0, 19, -4.3), 2.2, 6.5, 1, wh), ((-7, 19, -4.3), 2.25, 7, 0, wh), ((8.5, 19, -4.3), 2.2, 11, 0, wh), ((0, -16, -4.3), 2.05, 12.5, 1, go), ((0, -29, -4.3), 2.05, 13, 1, wh), ((0, 11.5, -9.5), 1.9, 5.5, 2, gr), ((0, -16, -10), 1.4, 7, 2, go), ((0, 25.5, -4.3), 1.9, 5.4, 1, wh), ((0, 3, 1.2), 1.7, 4, 2, gr)): cyl(0, c, r, l, ax, m)
    R = {}
    for s in P:
        e = bpy.data.objects.new(f'part{s}', None); link(e); e.rotation_mode = 'QUATERNION'
        for o in P[s]: o.parent = e
        R[s] = e
    hm, S_now = V.nowmat('issc', (.1, .05, .03), tau=7., e=13.); E = []
    for s in (-1, 1):      # molten end of each half, blown ragged
        r = np.random.default_rng(6 + s); n = 90; v, f = [], []
        for k in range(n): c = np.array([s * (RB + .2 + abs(r.normal(0, .55))), r.uniform(-1.95, 1.95), r.uniform(-1.65, 1.65)]); z = r.uniform(.12, .5); q = len(v); a = R3.random(random_state=k).as_matrix() * z; v += [c + a[0], c + a[1], c + a[2], c - a.sum(0) * .6]; f += [(q, q + 1, q + 2), (q, q + 1, q + 3), (q + 1, q + 2, q + 3), (q, q + 2, q + 3)]
        o = mesh('melt', np.array(v), np.array(f), hm); attr(o, 'tc', np.full(len(v), 0., 'f4')); o.parent = R[s]
    return R, S_now
class Iss:
    def __init__(S, pct, spp):
        import thview as TV; S.sc, S.co = TV.begin(pct, spp); S.co.data.clip_end = 5000; S.sc.render.film_transparent = True; w = bpy.data.worlds.new('sp'); S.sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; g = nd(t, 'ShaderNodeTexCoord'); s = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Generated'], s.inputs[0]); t.links.new(ramp(t, M01(t, s.outputs[2]), [(0, (.26, .36, .52)), (.38, (.20, .30, .46)), (.47, (.0, .0, .0)), (1, (0, 0, 0))]), bg.inputs[0]); bg.inputs[1].default_value = 1.; l = bpy.data.lights.new('sun', 'SUN'); l.energy = 5.2; l.angle = .0093; o = link(bpy.data.objects.new('sun', l)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(SUN)); S.R, S.now = station(); S.tb, S.te = V.tube(1., RB, 900., 30.); r = np.random.default_rng(9); n = 2600; S.n = n; q = np.c_[r.uniform(-RB - 3, RB + 3, n), r.normal(0, 9, n), r.normal(-2, 3, n)]; sg = np.sign(q[:, 0]); S.q0 = q; S.v = np.c_[sg * r.gamma(1.6, 5.5, n) * (.4 + .6 * np.abs(q[:, 0]) / RB), q[:, 1] * .5 + r.normal(0, 3.5, n), q[:, 2] * .7 + r.normal(0, 3.5, n)]; S.w = r.normal(0, 2.6, (n, 3)); S.sz = .09 * (1 + r.pareto(1.7, n)).clip(1, 11); c = bpy.data.collections.new('chips')
        for k in range(5): a = r.normal(0, 1, (5, 3)) * [1, .8, .18]; h = mesh(f'chip{k}', a, np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (1, 2, 4), (2, 3, 4)]), [solid2('cw', (.6, .6, .58), 1.), mat('cg', (.55, .36, .12), .3, metal=.9)[0], mat('cd', (.12, .13, .18), .3, metal=.6)[0]][k % 3]); [u.objects.unlink(h) for u in list(h.users_collection)]; c.objects.link(h)
        S.ch = instancer('chipi', c); S.ck = r.integers(0, 5, n); S.bg = {}
    def pose(S, kind, t):
        for s in (-1, 1):      # thrown outwards by its own boiling end: about 3 m/s, turning
            e = S.R[s]; u = t if kind == 'after' else max(0., t / 1000.); c = np.array([s * 44., 0, 0]); q = R3.from_rotvec(np.array([.03 * s, .075, .16 * s + .03]) * u); p = c + np.array([3.1 * s, .5 * s, -.5]) * u - q.apply(c); e.location = tuple(p); x = q.as_quat(); e.rotation_quaternion = (x[3], *x[:3])
        gone = kind == 'after' or t > -.02; [setattr(o, 'hide_render', gone) for o in S.R[0].children]; [setattr(o, 'hide_render', not gone) for s in (-1, 1) for o in S.R[s].children if o.name.startswith('melt')]
        u = t if kind == 'after' else 0.; k = 1. if kind == 'after' else 0.; pts(S.ch, S.q0 + S.v * u, S.w * u, S.sz * k, S.ck); S.now.default_value = u + .01
    def draw(S, kt, dt, e, g, fov, out, on=1.):
        kind, t = kt; S.pose(kind, t); y = BT * (t * 210.) if kind == 'hit' else None; S.tb.hide_render = y is None
        if y is not None: V.point(S.tb, 1., np.array([*y[:2], -450.]), np.array([0, 0, 1.]))
        OS.look(S.co, e, g, fov); S.sc.frame_set(1); L, z = OS.shoot(S.sc, out); H, W = L.shape[:2]; h = z < 1e5; A = ALPHA(S.sc, out, H, W, h); E = np.array(e) / 1000 + [0, 0, 420.]; T = E + (np.array(g, float) - e) * 3; key = (tuple(np.round(E, 4)), tuple(np.round(T, 4)), fov, W)
        if key not in S.bg: S.bg = {key: G.render('iss', 0, (E, T, fov), W, H, sun=SUN, fire=False)}
        I = S.bg[key] * .8 * (1 - A[..., None]) + L; zz = np.where(h, z, 1e9)
        if y is not None: I = SB.blade(I, zz, e, g, fov, [(np.array([*(y + BT * 210 * dt * .5 * s)[:2], -4.2e5]), np.array([0, 0, 1.]), 4.19e6, RB) for s in np.linspace(-.4, .4, 5)])
        return I
def M01(t, x): n = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); t.links.new(x, n.inputs[0]); n.inputs[1].default_value = .5; n.inputs[2].default_value = .5; return n.outputs[0]
def ALPHA(sc, out, H, W, h): a = SHOT.get('a'); return a if a is not None and a.shape == (H, W) else cv2.GaussianBlur(h.astype('f4'), (0, 0), .6)
SHOT = {}
if __name__ == '__main__':
    out, pct, spp, ex = sys.argv[1:5]; t0 = time.time(); S = Iss(pct, spp); print('built', round(time.time() - t0), flush=True)
    for j, a in enumerate(sys.argv[5:]): t, c = a.split('|'); k, t = t.split(','); e, g, v = c.split(':'); t0 = time.time(); V.save(S.draw((k, float(t)), 1 / 30, eval(e), eval(g), float(v), out), float(ex), f'{out}{j}'); print('SAVED', j, round(time.time() - t0, 1), flush=True)
