"""Places of long-form #16: real ground, the simulated city, the simulated landmark, then the wall of dust.   blender-env python gpu/nbview.py PLACE OUT PCT SPP 'T|ex,ey,ez:tx,ty,tz:FOV' ..
Metres from the landmark, x east, y north. T = real seconds, 0 = the front reaches the landmark."""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; os.chdir(R_); sys.path[:0] = [H_, R_ + 'blender']
import numpy as np, cv2, bpy, t2cview as C, nbmap as NM, nbwall as NW; from bkit import *; from bview import solid2, flat, haze; from scipy.spatial.transform import Rotation as Ro, Slerp; import cview as CV, build as B
U = C.U; US = 680.4; UM = 425.3
# sky (sun height, compass, strength), haze, dust colour, wall: lag, height factor, thickness
LOOK = dict(par=dict(sky=(40, 245, .09), hz=((.62, .68, .76), .7, 14000.), col=(.33, .285, .235), wall=dict(lag=230., hk=1.15, k=.024), sun=(1.15, 1.0, .82), amb=(.20, .235, .29)),
 giz=dict(sky=(20, 282, .085), hz=((.74, .66, .52), .7, 11000.), col=(.50, .37, .22), dk=5., wall=dict(lag=480., hk=.9, k=.012), sun=(1.5, 1.15, .78), amb=(.28, .29, .33)),
 chi=dict(sky=(17, 72, .085), hz=((.66, .66, .68), .7, 13000.), col=(.40, .35, .30), wall=dict(lag=260., hk=1.0, k=.020), sun=(1.35, 1.1, .82), amb=(.26, .30, .37)),
 lev=dict(sky=(24, 78, .09), hz=((.62, .68, .76), .8, 9000.), col=(.36, .29, .21), wall=dict(lag=55., hk=.8, k=.022), sun=(1.4, 1.2, .95), amb=(.28, .33, .42)),
 sfo=dict(sky=(8, 62, .075), hz=((.78, .62, .50), .7, 15000.), col=(.60, .58, .57), wall=dict(lag=460., hk=.62, k=.0065), sun=(1.6, 1.0, .62), amb=(.26, .28, .36)),
 dxb=dict(sky=(3.0, 296, .115), lamp=.75, hz=((.50, .34, .28), .6, 13000.), col=(.46, .34, .23), wall=dict(lag=300., hk=1.1, k=.020), sun=(1.45, .74, .40), amb=(.24, .24, .32)),
 per=dict(sky=(26, 330, .08), night=1, lamp=1., hz=((.020, .026, .045), .9, 12000.), col=(.42, .36, .30), wall=dict(lag=260., hk=1.15, k=.02), sun=(.34, .40, .54), amb=(.065, .085, .14)))
LAND = dict(par=[('eiffel', (0, 0), dict(steel=((.20, .115, .06), .55, .3)))], sfo=[('bridge', (0, 0), dict(steel=((.52, .085, .035), .5, .1)))], giz=[('pyramid', (0, 0), dict(slab=None))], dxb=[('burj', (0, 0), dict(steel=((.55, .57, .6), .3, .9)))])
WALLS = dict(par=[((.56, .50, .39), .055, .046), ((.50, .45, .36), .055, .046), ((.60, .54, .43), .055, .046), ((.47, .42, .34), .055, .046), ((.55, .50, .42), .06, .05)],
 giz=[((.42, .30, .20), .06, .05), ((.38, .25, .16), .06, .05), ((.47, .36, .25), .06, .05), ((.36, .22, .14), .06, .05), ((.50, .41, .30), .06, .05)])
class Mark:      # a landmark from gpu/nbsim.py, turned into the direction of the wave
    def __init__(S, run, at, M, dr):
        S.d = 'out/nb/' + run; S.G = dict(np.load(S.d + '/geo.npz')); S.n = len([q for q in os.listdir(S.d) if q[0].isdigit()]); import wview as WV; P = WV.bigpal(); P['glass'] = CV.palette()['glass'] if run != 'burj' else mat('bglass', (.16, .22, .27), .08, .85)[0]
        for k, v in M.items(): P[k] = WV.stonemat((.56, .45, .30)) if v is None else mat('m' + k, *v)[0]
        S.P = CV.Parts(S.G, P, name=run); o = S.P.o; o.scale = (U, U, U); o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, math.atan2(dr[1], dr[0])); o.location = (at[0] * U, at[1] * U, 0); S.off = float(np.dot(at, dr)); S.ca = {}
        if run == 'bridge':      # piers in the water, anchor blocks and the roads that lead up to the bridge
            C_, B_ = [], []
            for q in (-1, 1): C_ += [(0, q * 640, 0), (0, q * 1010, 30)]; B_ += [(46, 30, 14), (34, 54, 86)]; C_ += [(0, q * (1052 + 32 * i), 66) for i in range(24)]; B_ += [(27, 33, 4)] * 24; C_ += [(0, q * (1052 + 32 * i), 30) for i in range(24)]; B_ += [(20, 4, 70)] * 24
            c = boxes('pier', np.array(C_, float), np.array(B_, float), mat('pierm', (.40, .37, .34), .9)[0]); c.scale = o.scale; c.rotation_mode = 'XYZ'; c.rotation_euler = o.rotation_euler
    def ld(S, i):
        if i not in S.ca:
            if len(S.ca) > 3: S.ca.clear()
            z = np.load(f'{S.d}/{i:04d}.npz'); S.ca[i] = (z['x'], z['q'])
        return S.ca[i]
    def at(S, f):
        f = max(0., min(f, S.n - 1.001)); i = int(f); u = f - i; (a, p), (b, q) = S.ld(i), S.ld(i + 1); q = np.where((p * q).sum(1, keepdims=True) < 0, -q, q); r = p * (1 - u) + q * u; return a * (1 - u) + b * u, r / np.linalg.norm(r, axis=1, keepdims=True)
    def frame(S, t, dt): s0, FT = float(S.G['s0']), float(S.G['FT']); f = (t - S.off / US - s0 / US) / FT; g = dt / FT; S.P.set(*S.at(f - g / 2), *S.at(f + g / 2)); S.f = f
def pyramids(dr):      # the two others on the plateau; the wind can't move them either
    import wview as WV; m = WV.stonemat((.56, .45, .30))
    for i, (x, y, w, h) in enumerate(((-334, -357, 215., 136.), (-572, -744, 104., 65.))):
        n = int(h / 4.6); z = h / n; q = np.array([w * (1 - (k + .3) / n) for k in range(n)]); o = boxes(f'pyr{i}', np.c_[0 * q, 0 * q, (np.arange(n) + .5) * z], np.c_[q, q, 0 * q + z], m); o.scale = (U, U, U); o.rotation_euler = (0, 0, math.atan2(dr[1], dr[0])); o.location = (x * U, y * U, 0)
class Town(C.City):
    def __init__(S, n): C.MAP = R_ + 'out/nb/map/'; w = C.photo; C.photo = lambda m, half=C.HW, name='ground', **k: w(m, half, name, **{**k, 'gain': GAIN.get(n, 1.)}) if not (name == 'far' and m != n + 'w') else w(n + 'w', 30000., 'far', z=-3., gain=GAIN.get(n, 1.)); super().__init__(n, '../nb/c_' + n); C.photo = w
    def planks(S, i):      # what tears loose breaks up: wooden panels into boards, walls and floors into uneven chunks, never whole square cards
        if len(i): S.big = False; return super().planks(i)
        k = S.kd; i = np.arange(len(k)); S.big = True; r = np.random.default_rng(21); Z = S.Z[i]; m = len(i); th = Z.argmin(1); A, B_ = (th + 1) % 3, (th + 2) % 3; a = np.arange(m); sw = Z[a, A] < Z[a, B_]; L, O = np.where(sw, B_, A), np.where(sw, A, B_); nu, nv = 4, 2; n = nu * nv; S.pi = i; B = np.zeros((m, n, 3)); D = np.zeros((m, n, 3))
        cu = np.sort(np.c_[np.zeros(m), (np.arange(1, nu) + r.uniform(-.38, .38, (m, nu - 1))) / nu, np.ones(m)], 1)
        for u in range(nu):
            v = r.uniform(.25, .75, m)
            for q in range(nv): j = u * nv + q; lo, hi = (0 * v, v) if q == 0 else (v, 0 * v + 1); B[a, j, L], B[a, j, O], B[a, j, th] = Z[a, L] * (cu[:, u + 1] - cu[:, u]), Z[a, O] * (hi - lo), Z[a, th]; D[a, j, L], D[a, j, O] = Z[a, L] * ((cu[:, u + 1] + cu[:, u]) / 2 - .5), Z[a, O] * ((hi + lo) / 2 - .5)
        S.pb, S.pd, S.pq, S.pr = B, D, r.uniform(.22, .85, (m, n, 3)), r.normal(0, 1, (m, n, 3)) * .55; sz = Z.max(1)[:, None, None]; S.pt = r.normal(0, 1, (m, n, 3)) * [.75, .75, .5] * sz; S.pth = th; J = r.uniform(-.62, .10, (m, n, 8, 3)).astype('f4'); np.put_along_axis(J, np.broadcast_to(th[:, None, None, None], (m, n, 8, 1)), 0., 3); fat = Z.min(1) >= 1.5; J[fat] = r.uniform(-.55, .15, (fat.sum(), n, 8, 3)); S.fat = fat; S.pj = J; S.trav = 30.; q = m * n; w = S.o.data; mt = np.zeros(6 * len(k), 'i4'); w.polygons.foreach_get('material_index', mt); c = mt.reshape(-1, 6)[i]; S.pl = mesh('boards', np.zeros((8 * q, 3)), (C.FC[None] + 8 * np.arange(q)[:, None, None]).reshape(-1, 4), w.materials[0]); [S.pl.data.materials.append(x) for x in list(w.materials)[1:]]; S.pl.data.polygons.foreach_set('material_index', np.repeat(c, n, 0).ravel().astype('i4'))
        S.full = (S.pb, S.pd, S.pq, S.pr, S.pt, S.pth, S.fat, S.pj); S.mats = c.astype('i4')
        V = S.pbox(S.A0[i], S.X[i]); S.rest = V.astype('f4') * U; C.attr(S.pl, 'rest', (V * U).reshape(-1, 3).astype('f4'), 'FLOAT_VECTOR'); C.attr(S.pl, 'hit', np.ones(8 * q, 'f4')); ro = np.zeros(8 * len(k) * 4, 'f4'); S.o.data.attributes['roof'].data.foreach_get('color', ro); S.roofc = ro.reshape(-1, 8, 4); C.attr(S.pl, 'roof', np.repeat(ro.reshape(-1, 8, 4)[i][:, None], n, 1).reshape(-1, 4), 'FLOAT_COLOR')
    def boards(S, f, step):      # only what has come loose and is near enough to see is drawn as chunks; everything else stays one box
        if not S.big: return super().boards(f, step)
        a, x = S.x(f + step / 2, 'ang'), S.x(f + step / 2, 'x'); E = np.array(S.eye); loose = (np.linalg.norm(x - S.X, axis=1) > .25) | (np.abs(a - S.A0).max(1) > .02); M = np.flatnonzero(loose & (S.Z.max(1) / np.maximum(np.linalg.norm(x - E, axis=1), 1) > .0065)); M = M if len(M) else np.array([0]); S.pi = M; S.pb, S.pd, S.pq, S.pr, S.pt, S.pth, S.fat, S.pj = [q[M] for q in S.full]
        A = [S.pbox(S.x(f + e, 'ang')[M], S.x(f + e, 'x')[M]) for e in (-step / 2, step / 2)]; V = (A[0] + A[1]) / 2 * U; v = (A[1] - A[0]) * U * 30; v[np.linalg.norm(v, axis=2).max(1) > 500 * U] = 0; n = S.pb.shape[1]; q = len(M) * n; old = S.pl.data; me = bpy.data.meshes.new('boards'); me.vertices.add(8 * q); me.loops.add(24 * q); me.polygons.add(6 * q); me.vertices.foreach_set('co', V.astype('f4').ravel()); me.loops.foreach_set('vertex_index', (C.FC[None] + 8 * np.arange(q)[:, None, None]).ravel().astype('i4')); me.polygons.foreach_set('loop_start', np.arange(0, 24 * q, 4, dtype='i4')); [me.materials.append(m) for m in old.materials]; me.polygons.foreach_set('material_index', np.repeat(S.mats[M], n, 0).ravel()); me.polygons.foreach_set('use_smooth', np.zeros(6 * q, bool)); me.update(calc_edges=False); S.pl.data = me; bpy.data.meshes.remove(old)
        C.attr(S.pl, 'velocity', v.reshape(-1, 3).astype('f4'), 'FLOAT_VECTOR'); C.attr(S.pl, 'rest', S.rest.reshape(-1, n, 8, 3)[M].reshape(-1, 3), 'FLOAT_VECTOR'); C.attr(S.pl, 'roof', np.repeat(S.roofc[M][:, None], n, 1).reshape(-1, 4), 'FLOAT_COLOR'); C.attr(S.pl, 'hit', np.ones(8 * q, 'f4'))
    def pbox(S, a, x):
        if not S.big: return super().pbox(a, x)
        g = np.clip((np.linalg.norm(x - S.X[S.pi], axis=1) - .5) / S.trav, 0, 1)[:, None, None]; m, n = S.pb.shape[:2]; sh = 1 - np.minimum(1, g * 2.2) * (1 - S.pq); np.put_along_axis(sh, np.broadcast_to(S.pth[:, None, None], (m, n, 1)), 1., 2); sh[S.fat] = (1 - np.minimum(1, g * 2.2) * (1 - S.pq))[S.fat]; R = Ro.from_rotvec(np.repeat(a, n, 0)); V = np.einsum('nij,nkj->nki', (R * Ro.from_rotvec((S.pr * g).reshape(-1, 3))).as_matrix(), C.CN[None] * (S.pb * sh).reshape(-1, 1, 3) * (1 + S.pj * np.minimum(1, g * 2.5)[..., None]).reshape(-1, 8, 3)) + (R.apply((S.pd + S.pt * g ** 1.2).reshape(-1, 3)) + np.repeat(x, n, 0))[:, None]; V[..., 2] += np.maximum(0, .05 - V[..., 2].min(1))[:, None]; return V
    def frame(S, f, step):      # trees: snapped at once, then stripped and carried off by the wind
        f = min(f, S.n() - 1.01); S.tfall = np.full(len(S.t), .12); super().frame(f, step); s = f * S.ft - S.tarr; k = s > -.02; d = S.c['dir']; r = np.random.default_rng(5); n = len(S.t); a, b, c, e = r.random((4, n)); tau = .10 + .25 * a; m = np.maximum(0, s - .05 - .10 * b); go = m > 0; run = 400 * (.35 + .6 * c) * (m - tau * (1 - np.exp(-m / tau))); P = S.t.copy(); P[:, 0] += d[0] * run - d[1] * (e - .5) * run * .25; P[:, 1] += d[1] * run + d[0] * (e - .5) * run * .25; P[:, 2] = np.maximum(0, (3 + 16 * a) * np.minimum(1, run / 40) * (1 - m / (1.2 + b)))
        th = np.clip(s / .12, 0, 1) ** 2 * S.tmax + go * run * .02 * (b - .3); ax = np.c_[-d[1] * th, d[0] * th, 0 * th]; rot = S.rot.copy(); w = s > 0
        if w.any(): rot[w] = (Ro.from_rotvec(ax[w]) * Ro.from_rotvec(np.c_[0 * th[w], 0 * th[w], S.rot[w, 2]])).as_euler('xyz')
        pts(S.ti, P * U, rot, S.th * U * (1 - .65 * np.clip(run / 60, 0, 1)) * (run < 900), S.tk)
GAIN = dict(giz=.62, dxb=.7, per=.8)
class Place:
    def __init__(S, n, pct, spp, look=None):
        S.n = n; S.K = LOOK[look or n]; S.dr = NM.way(n)[2]; NM.use(n); S.sc, S.co = C.begin(pct, spp); el, rot, st = S.K['sky']; sky(el, 0, st, turb=1.6); C.haze(S.K['hz'][2], S.K['hz'][0], S.K['hz'][1]); S.sun(el, rot); S.town = None
        if os.path.exists(f'out/nb/c_{n}/city.npz'): S.town = Town(n); S.walls(); z = S.town.c; S.s0, S.U, S.FT = float(z['s0']), float(z['front']), float(z['FT']); S.K.get('lamp') and S.lights()
        else: C.MAP = R_ + 'out/nb/map/'; h = NM.HALF.get(n, (6000, 5))[0]; C.photo(n, h, gain=GAIN.get(n, 1.)); C.photo(n + 'w', 30000., 'far', z=-3., gain=GAIN.get(n, 1.))
        if n == 'giz': pyramids(S.dr)
        S.marks = [Mark(r, a, m, S.dr) for r, a, m in LAND.get(n, []) if os.path.exists(f'out/nb/{r}/geo.npz')]
    def lights(S):      # a city at night: street lamps, lit windows, warm light on the streets; all of it goes out where the front has passed
        from scipy.ndimage import gaussian_filter as gf; r = np.random.default_rng(4); q = np.load(f'out/nb/map/{S.n}_r.npz')['S'].astype(float); q = q[(q[:, 5] < 1) & (q[:, 4] > 4)]; d = q[:, 2:4] - q[:, :2]; l = np.linalg.norm(d, axis=1); n = r.poisson(l / 34.); u = r.random(n.sum()); i = np.repeat(np.arange(len(q)), n); P = q[i, :2] + d[i] * u[:, None]; h = 4500.; P = P[np.abs(P).max(1) < h]; S.lp = np.c_[P, 0 * P[:, 0] + 8.5]; S.la = P @ S.dr / US; S.lc = np.where(r.random(len(P))[:, None] < .72, [[1., .60, .26]], [[.92, .95, 1.]]).astype('f4') * r.uniform(.6, 1.3, len(P))[:, None]
        N = 1800; g = np.zeros((N, N), 'f4'); a, b = ((P + h) / (2 * h) * N).astype(int).T; np.add.at(g, (b.clip(0, N - 1), a.clip(0, N - 1)), 1.); g = gf(g, 1.6) * 16 + gf(g, 5.) * 30; p = np.ones((N, N, 4), 'f4'); p[..., :3] = np.minimum(g, 5)[..., None] * [1., .62, .30]; im = bpy.data.images.new('lampmap', N, N, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(p.ravel()); im.update(); S.fr = []; M = {m for o in bpy.data.objects if o.type == 'MESH' for m in o.data.materials if m and m.use_nodes}
        for m in M:
            t = m.node_tree; o = next((n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'), None); bs = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not o or not bs: continue
            M_ = lambda op, a, b, c=None: (lambda n: ([t.links.new(v, n.inputs[k]) if hasattr(v, 'links') else setattr(n.inputs[k], 'default_value', v) for k, v in enumerate((a, b, c)) if v is not None], n.outputs[0])[1])(nd(t, 'ShaderNodeMath', operation=op)); co = nd(t, 'ShaderNodeNewGeometry'); v = nd(t, 'ShaderNodeMapping'); v.inputs['Location'].default_value = (.5, .5, 0); v.inputs['Scale'].default_value = (1 / (2 * h * U), 1 / (2 * h * U), 1); t.links.new(co.outputs['Position'], v.inputs[0]); x = nd(t, 'ShaderNodeTexImage'); x.image = im; x.extension = 'CLIP'; t.links.new(v.outputs[0], x.inputs[0]); sp = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(co.outputs['Position'], sp.inputs[0])
            fr = nd(t, 'ShaderNodeValue'); S.fr.append(fr.outputs[0]); al = M_('ADD', M_('MULTIPLY', sp.outputs[0], float(S.dr[0])), M_('MULTIPLY', sp.outputs[1], float(S.dr[1]))); on = M_('GREATER_THAN', al, fr.outputs[0]); up = M_('POWER', 2.718, M_('MULTIPLY', M_('MAXIMUM', sp.outputs[2], 0.), -1 / (11. * U))); k = M_('MULTIPLY', M_('MULTIPLY', on, up), .75 * S.K['lamp']); mx = nd(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1.; bc = bs.inputs['Base Color']; t.links.new(bc.links[0].from_socket, mx.inputs[6]) if bc.links else setattr(mx.inputs[6], 'default_value', bc.default_value); t.links.new(x.outputs[0], mx.inputs[7]); e = nd(t, 'ShaderNodeEmission'); t.links.new(mx.outputs[2], e.inputs[0]); t.links.new(k, e.inputs[1]); ad = nd(t, 'ShaderNodeAddShader'); src = o.inputs['Surface'].links[0].from_socket; t.links.new(src, ad.inputs[0]); t.links.new(e.outputs[0], ad.inputs[1]); t.links.new(ad.outputs[0], o.inputs['Surface'])
        import nview; T = S.town; k = .20 if S.K.get('night') else .15; em = .8 if S.K.get('night') else .50
        for i, (c, w, hh, g_) in enumerate((((.30, .29, .27), .09, .08, (.02, .03, .045)), ((.10, .11, .12), .05, .06, (.015, .03, .05)), ((.24, .17, .13), .10, .09, (.02, .03, .045)), ((.36, .35, .33), .12, .08, (.02, .03, .045)), ((.07, .10, .13), .04, .05, (.015, .035, .055)))):
            m = nview.wins(f'nl{i}', c, k, g_, w=w, h=hh, em=em); q = next(n for n in m.node_tree.nodes if n.type == 'TEX_BRICK'); q.inputs['Mortar Size'].default_value = .022; N_ = m.node_tree; ev = next(n for n in N_.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY' and not n.inputs[1].is_linked and abs(n.inputs[1].default_value - em) < 1e-4)
            mr = nd(N_, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 1 - k; mr.inputs['To Min'].default_value = .12 * em; mr.inputs['To Max'].default_value = 1.9 * em; N_.links.new(q.outputs[0], mr.inputs[0]); N_.links.new(mr.outputs[0], ev.inputs[1])      # no two rooms equally bright
            for o in (T.o, T.pl): o.data.materials[i] = m
        S.ta = T.X[:, :2] @ S.dr / US; S.pa = None
        if S.K.get('night'):
            w = bpy.data.worlds.new('night'); S.sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.022, .036, .080, 1); b.inputs[1].default_value = 2.1
            for o in bpy.data.objects:
                if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy = 1.15; o.data.color = (.75, .85, 1.)
            d = r.normal(0, 1, (4000, 3)); S.st = d / np.linalg.norm(d, axis=1, keepdims=True), r.pareto(1.5, 4000).clip(0, 12) * .030 + .015
    def glow(S, L, z, t, e, g, fov):      # lamps and stars, drawn as points of light with a soft halo
        H, W = L.shape[:2]; f, x, y = NW.basis(e, g); q = math.tan(math.radians(fov) / 2); G = np.zeros_like(L)
        def put(d, c, dep):
            v = d @ f; k = v > 1; px, py = W / 2 + d[k] @ x / v[k] / q * W / 2, H / 2 - d[k] @ y / v[k] / q * W / 2; ok = (px > 2) & (py > 2) & (px < W - 3) & (py < H - 3); px, py, c, dd = px[ok], py[ok], c[k][ok], np.linalg.norm(d[k][ok], axis=1); i, j = px.astype(int), py.astype(int); Zm = cv2.erode(z.astype('f4'), np.ones((3, 3))) if dep else z; vis = z[j, i] > (dd * .985 if dep else 5e5 * dd); i, j, px, py, c = i[vis], j[vis], px[vis], py[vis], c[vis]; a, b = (px - .5) - np.floor(px - .5), (py - .5) - np.floor(py - .5); i, j = np.floor(px - .5).astype(int), np.floor(py - .5).astype(int)
            for u, v_, w in ((0, 0, (1 - a) * (1 - b)), (1, 0, a * (1 - b)), (0, 1, (1 - a) * b), (1, 1, a * b)): np.add.at(G, (j + v_, i + u), c * w[:, None])
        if hasattr(S, 'st'): put(S.st[0] * 10, S.st[1][:, None] * np.float32([.9, .95, 1.]), False)
        d = S.lp - np.asarray(e, float); r_ = np.linalg.norm(d, axis=1); k = t < S.la; pw = S.K['lamp'] * 1.9 * (W / 1920) ** 2 * np.minimum((420. / np.maximum(r_, 30)) ** 1.35, 5.) * np.exp(-r_ / 9000); put(d[k], (S.lc * pw[:, None])[k], True); s = W / 1920; return L + cv2.GaussianBlur(G, (0, 0), 1.1 * s + .3) * 1.4 + cv2.GaussianBlur(G, (0, 0), 6 * s) * 2.2 + cv2.GaussianBlur(G, (0, 0), 30 * s) * 5.
    def walls(S):
        for i, a in enumerate(WALLS.get(S.n, [])):
            m = C.LV.win(f'nw{i}', *a[:1], w=a[1], h=a[2], **({'glass': a[3]} if len(a) > 3 else {}))
            for o in (S.town.o, S.town.pl): o.data.materials[i] = m
    def sun(S, el, az):      # sun at compass bearing az
        a, e = math.radians(90 - az), math.radians(el); S.sd = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); from mathutils import Vector
        for o in bpy.data.objects:
            if o.type == 'LIGHT' and o.data.type == 'SUN': o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(S.sd).to_track_quat('Z', 'Y')
        for q in bpy.context.scene.world.node_tree.nodes:
            if q.type == 'TEX_SKY': q.sun_rotation = math.radians(az)
    def frame(S, t, dt):
        if S.town: f = (t * S.U - S.s0) / S.U / S.FT; S.town.fog.put = lambda *a: None; S.town.frame(f, max(.3, dt / S.FT)); d = S.town.x(max(0., f), 'den'); S.den = (np.clip(d * S.K.get('dk', 9.), 0, 1), S.town.c['lo'], float(S.town.c['h']))
        if hasattr(S, 'lp'):
            for v in S.fr: v.default_value = US * t * U
            C.attr(S.town.o, 'hit', np.repeat((t > S.ta).astype('f4'), 8)); C.attr(S.town.pl, 'hit', np.repeat(np.repeat((t > S.ta[S.town.pi]).astype('f4'), S.town.pb.shape[1]), 8))
        [m.frame(t, dt) for m in S.marks]
    def draw(S, t, dt, e, g, fov, blender, **w):
        if S.town: S.town.eye = tuple(e)
        S.frame(t, dt); C.look(S.co, e, g, fov); S.sc.frame_set(1); L, z = blender(); K = S.K; L = S.glow(L, z / U, t, e, g, fov) if hasattr(S, 'lp') else L; w = {**K['wall'], **w}; return NW.wall(L, z / U, e, g, fov, S.dr, US * t, t, sund=S.sd, sun=K['sun'], sky=K['amb'], col=K['col'], um=UM, den=getattr(S, 'den', None), **w)
if __name__ == '__main__':
    n, out, pct, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); import t2shoot as T; D = T.Draw(pct, spp); t0 = time.time(); P = Place(n, pct, spp); D.sc = P.sc; print('built', round(time.time() - t0), flush=True)
    for j, a in enumerate(sys.argv[5:]): f, c = a.split('|'); e, g, v = c.split(':'); t0 = time.time(); im = P.draw(float(f), 1 / 150, eval(e), eval(g), float(v), lambda: D.blender(f'{out}{j}')); D.save(im, f'{out}{j}'); print('SAVED', j, round(time.time() - t0, 1), flush=True)
