"""Sets of long-form #20 with the things cut by gpu/sbsim.py.   blender-env python gpu/sbview.py SET OUT PCT SPP EX 't|ex,ey,ez:tx,ty,tz:FOV' ..   metres, seconds of the simulation"""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_)
import numpy as np, cv2, bpy, oxlook as O, oxsets as OS, cview as CV, build as B, fview as FV, sbblade as SB; from bkit import *; from bview import solid2, flat, trees, haze, vdb; from models import M_, bx; from scipy.spatial.transform import Rotation as R3
def nowmat(name, base, col=(1., .24, .035), e=14., tau=5.):      # faces the blade has made: white-orange at once, then cooling; attribute 'tc' = moment of the cut
    m, t, b = mat(name, base, .55, emit=1.); a = nd(t, 'ShaderNodeAttribute', attribute_name='tc'); v = nd(t, 'ShaderNodeValue'); v.outputs[0].default_value = -1.; M = lambda op, x, y: (lambda n: ([t.links.new(q, n.inputs[i]) if hasattr(q, 'links') else setattr(n.inputs[i], 'default_value', q) for i, q in enumerate((x, y))], n.outputs[0])[1])(nd(t, 'ShaderNodeMath', operation=op))
    s = M('SUBTRACT', v.outputs[0], a.outputs['Fac']); on = M('GREATER_THAN', s, 0.); h = M('POWER', 2.718, M('MULTIPLY', M('MAXIMUM', s, 0.), -1. / tau)); n = ramp(t, noise(t, 1.2, 8., .7), [(.3, (.25,) * 3), (.7, (1.3,) * 3)]); k = M('MULTIPLY', M('MULTIPLY', on, M('MULTIPLY', h, h)), M('MULTIPLY', n, e)); c = nd(t, 'ShaderNodeMix', data_type='RGBA'); t.links.new(h, c.inputs[0]); c.inputs[6].default_value = (1., .06, .006, 1); c.inputs[7].default_value = (*col, 1); t.links.new(c.outputs[2], b.inputs['Emission Color']); t.links.new(k, b.inputs['Emission Strength']); return m, v.outputs[0]
class Cut:      # one simulation: its parts, the molten faces, the swing
    def __init__(S, name, pal, U=1., at=(0, 0, 0), yaw=0., tau=5., e=14.):
        S.d = 'out/sb/' + name; S.G = G = dict(np.load(S.d + '/geo.npz')); S.n = len([q for q in os.listdir(S.d) if q[:4].isdigit()]); S.ft = 1 / 30 / float(G['slow']); S.U = U; S.yaw = math.radians(yaw); c, s = math.cos(S.yaw), math.sin(S.yaw); S.M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]); S.at = np.asarray(at, float); S.cars = G['cars']; S.P = CV.Parts(G, pal, skip=tuple(S.cars), name='p' + name); S.O = CV.Parts({k: G['o_' + k] for k in ('poly', 'po', 'T', 'X', 'R', 'mat', 'mem', 'uv0')}, pal, name='w' + name) if 'o_X' in G else None; o = S.P.o;
        if S.O: q = S.O.o; q.scale = (U,) * 3; q.rotation_euler = (0, 0, S.yaw); q.location = S.at * U
        o.scale = (U,) * 3; o.rotation_euler = (0, 0, S.yaw); o.location = S.at * U
        p = G['plane']; S.piv, S.e1, S.e2, S.nn, (S.a, S.t0, S.T, S.th, S.L) = p[:3], p[3:6], p[6:9], p[9:12], p[12:]; po = G['po']; keep = np.array([i for i in range(len(G['T'])) if i not in set(S.cars)]); k_ = np.diff(po)[keep]; off = np.r_[0, np.cumsum(k_ + 2)]
        S.hm, S.now = nowmat('hot' + name, (.05, .035, .03), tau=tau, e=e); me = o.data; me.materials.append(S.hm); hi = len(me.materials) - 1; mi = np.zeros(len(me.polygons), 'i4'); me.polygons.foreach_get('material_index', mi); vo = np.r_[0, np.cumsum(6 * k_)]; X, R, T = G['X'], G['R'], G['T']; side = G['side']; co = S.P.V; dV = np.zeros_like(co); tc = np.full(len(co), 1e6, 'f4'); H = []
        f = lambda w: (w - S.piv) @ S.nn; when = lambda w: S.t0 + np.clip((np.arctan2((w - S.piv) @ S.e2, (w - S.piv) @ S.e1) + S.a / 2) / S.a, 0, 1) * S.T
        for j, i in enumerate(keep):
            h = G['hot'][po[i]:po[i + 1]]
            if not h.any(): continue
            mi[off[j] + 2 + np.flatnonzero(h)] = hi; v = slice(vo[j], vo[j + 1]); loc = co[v]; w = X[i] + loc @ R[i].T; gl = R[i].T @ S.nn; gl[2] = 0; g2 = gl @ gl; d = (X[i] + np.c_[loc[:, :2], 0 * loc[:, 2]] @ R[i].T - S.piv) @ S.nn; on = np.abs(np.abs(d) - S.th / 2) < 2e-3 * max(1, S.th); dV[v] = np.where(on[:, None], -gl / max(g2, 1e-4) * d[:, None], 0); tc[v] = when(w)
            pw = X[i] + np.c_[G['poly'][po[i]:po[i + 1]], np.zeros(k_[j])] @ R[i].T
            for q in np.flatnonzero(h): H.append((pw[q], pw[(q + 1) % k_[j]], R[i][:, 2] * T[i] / 2))
        me.polygons.foreach_set('material_index', mi); CV.attr(o, 'tc', tc); S.dV, S.tc, S.V0 = dV.astype('f4'), tc, co.copy(); S.ca = {}; S.tw = when
        r = np.random.default_rng(5); H = np.array(H); l = np.linalg.norm(H[:, 1] - H[:, 0], axis=1) * np.minimum(1, np.linalg.norm(H[:, 2], axis=1) * 8 / max(1e-6, S.th)); n = 5000; i = r.choice(len(H), n, True, l / l.sum()); u = r.random((n, 1)); S.sp = H[i, 0] * (1 - u) + H[i, 1] * u + H[i, 2] * r.uniform(-1, 1, (n, 1)); S.st = when(S.sp); sc = max(1., S.th / .05); m = np.sign(S.a) * np.cross(S.nn, S.sp - S.piv); m /= np.linalg.norm(m, axis=1, keepdims=True); d = r.normal(0, 1, (n, 3)); S.sv = (m * r.uniform(-.2, 1.4, (n, 1)) + d * .55 + [0, 0, .5]) * r.gamma(2., 1., (n, 1)) * 1.9 * sc ** .5; S.sl = r.uniform(.25, 1.1, n) * sc ** .5; S.sr = r.uniform(.25, 1., n) * .008 * sc; S.b = None
    def w(S, p): return np.asarray(p) @ S.M.T + S.at
    def ld(S, i):
        i = min(max(i, 0), S.n - 1)
        if i not in S.ca: len(S.ca) > 4 and S.ca.clear(); z = np.load(f'{S.d}/{i:04d}.npz'); S.ca[i] = (z['x'], z['q'])
        return S.ca[i]
    def state(S, t): f = min(max(t / S.ft, 0.), S.n - 1.001); i = int(f); u = f - i; (a, p), (b, q) = S.ld(i), S.ld(i + 1); r = p * (1 - u) + np.where((p * q).sum(1, keepdims=True) < 0, -q, q) * u; return a * (1 - u) + b * u, r / np.linalg.norm(r, axis=1, keepdims=True)
    def pose(S, t, dt, t_sp=None):      # dt = seconds a picture lasts
        S.P.set(*S.state(t - dt / 2), *S.state(t + dt / 2)); S.now.default_value = t
        if S.O:      # parts the blade has not reached yet are drawn whole, moving with their upper half
            G = S.G; c = G['o_ch']; tm = S.tw(G['o_X']); gone = tm <= t; Rt = G['R'][c].transpose(0, 2, 1); d = np.einsum('nij,nj->ni', Rt, G['o_X'] - G['X'][c]); q0 = R3.from_matrix(Rt @ G['o_R']); o = []
            for x, q in (S.state(t - dt / 2), S.state(t + dt / 2)): r = R3.from_quat(q[c]); p = x[c] + r.apply(d); p[gone] = [0, 0, -1e4]; o += [p, (r * q0).as_quat()]
            S.O.set(*o); wait = np.zeros(len(G['X']), bool); tp = np.full(len(G['X']), -1e9); tp[c] = tm; tp[G['o_lo']] = tm; wait = tp > t; w = S.hide = wait[S.P.own]; n = len(w); v = np.empty(3 * n, 'f4'); S.P.o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[w] = [0, 0, -1e4]; CV.setco(S.P.o, v)
    def dir(S, t): a = -S.a / 2 + S.a * min(1., max(0., (t - S.t0) / S.T)); return S.M @ (math.cos(a) * S.e1 + math.sin(a) * S.e2)
    def blades(S, t, dt, L=None, pad=0.): k = 1 if t + dt < S.t0 or t - dt > S.t0 + S.T else 14; return [(S.w(S.piv), S.dir(t + dt * .5 * s), S.L if L is None else L, S.th / 2) for s in (np.linspace(-.5, .5, k) if k > 1 else (0.,))]
    def spark(S, t, dt): s = t - S.st; k = (s > 0) & (s < S.sl); s = s[k][:, None]; v = S.sv[k] - [0, 0, 9.81] * s; h = (1 - s[:, 0] / S.sl[k])[:, None]; return S.w(S.sp[k] + S.sv[k] * s - np.array([0, 0, 4.905]) * s * s), (v * dt * .5) @ S.M.T, np.float32([9., 3.6, .9]) * (.25 + h) ** 1.5, S.sr[k]
def tube(U, r, L, e=60.):      # the light the blade throws; the camera does not see it
    m, t, b = mat('tube', (0, 0, 0), .5, emit=1.); b.inputs['Emission Color'].default_value = (*SB.COL, 1); b.inputs['Emission Strength'].default_value = e; o = lathe('tube', [(0, 0), (r * U, 0), (r * U, L * U), (0, L * U)], m, 12); o.visible_camera = False; o.visible_shadow = False; o.rotation_mode = 'QUATERNION'; return o, b.inputs['Emission Strength']
def point(o, U, p, u): o.location = tuple(np.asarray(p) * U); o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(u))
# ---- sets made of metres
import sbsets
class Dust:      # the powder carried by the air (gpu/fdust.py), drawn k times as thick as it was worked out
    def __init__(S, d, k, col, name='dv'):
        S.d, S.k, S.nk, S.vo = d, name, 0, None; v = S.dm = bpy.data.materials.new(name); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); p = nd(t, 'ShaderNodeVolumePrincipled'); a = nd(t, 'ShaderNodeAttribute', attribute_name='density'); q = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); q.inputs[1].default_value = 57. * k; t.links.new(a.outputs['Fac'], q.inputs[0]); t.links.new(q.outputs[0], p.inputs['Density']); p.inputs['Density Attribute'].default_value = ''; p.inputs['Color'].default_value = (*np.clip(np.array(col) ** .35, 0, .95), 1); p.inputs['Anisotropy'].default_value = .3; t.links.new(p.outputs[0], o.inputs['Volume'])
    dust = FV.Show.dust
class Follow:      # drawn things that ride on parts of a simulation
    def __init__(S, c, L): S.c, S.L = c, L; [setattr(o, 'rotation_mode', 'QUATERNION') for o, *_ in L]; S.i = np.array([i for _, i in L])
    def pose(S, t, dt):
        Z = [S.c.state(u) for u in (t - dt, t, t + dt)]
        for o, i in S.L:
            o.animation_data_clear()
            for k, (x, q) in enumerate(Z): o.location = S.c.w(x[i]); o.rotation_quaternion = (float(q[i][3]), *map(float, q[i][:3])); o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_quaternion', frame=k)
class Small:
    U = 1.
    def __init__(S, name, pct, spp, runs=None):
        import thview as TV; S.sc, S.co = TV.begin(pct, spp); K = S.K = sbsets.SETS[name](); K.get('haze') and haze(K['haze']); S.C = [Cut(r, K['pal'], 1., *a) for r, *a in (runs or K.get('runs') or [(name,)])]; c = S.C[0]; S.tb, S.te = tube(1., max(c.th, .05) * 1.5, c.L if c.L < 500 else 500, K.get('light', 40.)); S.cars = TV.carcopies(len(c.cars)) if len(c.cars) else []; S.sc.render.motion_blur_shutter = .5; S.fo = Follow(c, K['after'](c)) if K.get('after') else None; S.du = Dust(c.d, *K['dust']) if K.get('dust') else None
    def draw(S, t, dt, e, g, fov, out, on=1., **o):
        for c in S.C: c.pose(t, dt)
        c = S.C[0]
        if S.cars: x, q = c.state(t); [(setattr(a, 'location', tuple(c.w(x[i]))), setattr(a, 'rotation_quaternion', (q[i][3], *q[i][:3]))) for a, i in zip(S.cars, c.cars)]
        if S.fo: S.fo.pose(t, dt)
        if S.du: f = min(max(t / c.ft, 0), c.n - 1.001); S.du.dust(int(f), f - int(f))
        S.K.get('tick') and S.K['tick'](t)
        point(S.tb, S.U, c.w(c.piv), c.dir(t)); S.tb.hide_render = on <= 0; OS.look(S.co, e, g, fov); S.sc.frame_set(1); L, z = OS.shoot(S.sc, out); return S.light(L, z / S.U, t, dt, e, g, fov, on)
    def light(S, L, z, t, dt, e, g, fov, on=1.):
        for c in S.C: p, v, col, r = c.spark(t, dt); L = SB.sparks(L, z, e, g, fov, p, v, col, r) if len(p) else L
        return SB.blade(L, z, e, g, fov, S.C[0].blades(t, dt), gain=on) if on > 0 else L
def save(L, ex, out): x = O.film(O.bloom(L * ex)); cv2.imwrite(out + '.jpg', (x[..., ::-1] * 255 + .5).clip(0, 255).astype('u1'), [1, 94])
if __name__ == '__main__':
    n, out, pct, spp, ex = sys.argv[1:6]; t0 = time.time(); S = Small(n, pct, spp); print('built', round(time.time() - t0), flush=True)
    for j, a in enumerate(sys.argv[6:]): t, c = a.split('|'); e, g, v = c.split(':'); t0 = time.time(); save(S.draw(float(t), 1 / 30, eval(e), eval(g), float(v), out), float(ex), f'{out}{j}'); print('SAVED', j, round(time.time() - t0, 1), flush=True)
