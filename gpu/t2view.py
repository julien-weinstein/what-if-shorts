"""Draw the head-on crash (gpu/trains.py).   blender-env python gpu/t2view.py KMH OUTBASE PCT SPP 'f|ex,ey,ez:tx,ty,tz:FOV' ..      (one picture per camera; metres; track along x, crash at x = 0, z up)
Detailed locomotives and cars are carried by the simulated steel: every point follows the nearest simulated triangle and a face is gone when the steel under it has torn."""
import sys, os, math, time; R_ = os.path.dirname(os.path.abspath(__file__)) + '/../'; sys.path[:0] = [R_ + 'long/train', R_ + 'gpu']
from tset import *; import bmesh; SW = lambda X: np.stack([X[..., 1], -X[..., 0], X[..., 2]], -1)      # simulation (across, along, up) -> picture (along, across, up)
LIV = dict(A=((.72, .10, .012), (.86, .80, .62)), B=((.012, .06, .26), (.80, .78, .70)))      # orange = Chicago, blue = New York
KIND = [0, 2, 3, 0, 1, 0, 2, 3, 0, 1, 0, 3, 2, 0]; CC = dict(A=[(.16, .17, .19), (.40, .10, .05), (.02, .16, .40), (.33, .13, .06), (.03, .03, .035), (.16, .17, .19), (.50, .33, .06), (.45, .06, .04), (.33, .13, .06), (.62, .62, .60)], B=[(.33, .13, .06), (.10, .20, .12), (.50, .28, .03), (.16, .17, .19), (.62, .62, .60), (.28, .06, .04), (.12, .16, .30), (.05, .24, .20), (.16, .17, .19), (.03, .03, .035)])
def place(i): return i * 20.1 if i < 3 else 60.3 + (i - 3) * 14.7
def fine(o, L=.42):      # split long edges so that big plates can bend
    b = bmesh.new(); b.from_mesh(o.data)
    for _ in range(6):
        e = [q for q in b.edges if q.calc_length() > L]
        if not e: break
        bmesh.ops.subdivide_edges(b, edges=e, cuts=1, use_grid_fill=True)
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); b.to_mesh(o.data); b.free(); return o
class Skin:      # one vehicle
    def __init__(S, o, X, F, idx):      # idx: triangles of this vehicle
        S.o = o; v = co_(o); S.F = F[idx]; A = X[S.F]; ce = A.mean(1); _, c = cKDTree(ce).query(v, 10); best = np.full(len(v), 1e9); S.t = np.zeros(len(v), int); S.c = np.zeros((len(v), 3)); e1, e2 = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]; n = np.cross(e1, e2); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; Mi = np.linalg.pinv(np.stack([e1, e2, n], -1))
        for j in range(c.shape[1]):
            q = c[:, j]; u = np.einsum('vij,vj->vi', Mi[q], v - A[q, 0]); u[:, :2] = np.clip(u[:, :2], -.6, 1.6); p = A[q, 0] + u[:, :1] * e1[q] + u[:, 1:2] * e2[q] + u[:, 2:] * n[q]; d = np.linalg.norm(p - v, axis=1) + np.maximum(0, -u[:, 0]) + np.maximum(0, -u[:, 1]) + np.maximum(0, u[:, 0] + u[:, 1] - 1) + .5 * abs(u[:, 2]); w = d < best; best[w] = d[w]; S.t[w] = q[w]; S.c[w] = u[w]
        me = o.data; ne = len(me.edges); S.ed = np.empty(ne * 2, 'i4'); me.edges.foreach_get('vertices', S.ed); S.ed = S.ed.reshape(-1, 2); S.el = np.linalg.norm(v[S.ed[:, 0]] - v[S.ed[:, 1]], axis=1); npo = len(me.polygons); nl = len(me.loops); S.le = np.empty(nl, 'i4'); me.loops.foreach_get('edge_index', S.le); S.ls = np.empty(npo, 'i4'); me.polygons.foreach_get('loop_start', S.ls); S.mi = np.empty(npo, 'i4'); me.polygons.foreach_get('material_index', S.mi); md = o.modifiers.new('torn', 'NODES'); md.node_group = cutter(); attr(o, 'rest', v.astype('f4'), 'FLOAT_VECTOR'); g = np.random.default_rng(len(v)); S.jit = g.normal(0, .02, v.shape); S.v = v
    def at(S, X): A = X[S.F[S.t]]; e1, e2 = A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]; n = np.cross(e1, e2); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; return A[:, 0] + S.c[:, :1] * e1 + S.c[:, 1:2] * e2 + S.c[:, 2:] * n
    def put(S, X0, X1, rigid=False):      # positions at the start and the end of the film frame
        p, q = S.at(X0), S.at(X1); v = (p + q) / 2; L = np.linalg.norm(v[S.ed[:, 0]] - v[S.ed[:, 1]], axis=1); st = np.abs(L / np.maximum(S.el, .05) - 1); w = np.zeros(len(v)); np.maximum.at(w, S.ed[:, 0], st); np.maximum.at(w, S.ed[:, 1], st); v = v + S.jit * np.minimum(w, 1.)[:, None]; v[:, 2] = np.maximum(v[:, 2], -.6); setco(S.o, v); attr(S.o, 'velocity', (q - p) * FPS, 'FLOAT_VECTOR'); bad = np.maximum.reduceat((L > 1.7 * S.el + .10)[S.le], S.ls); at_ = S.o.data.attributes.get('hid') or S.o.data.attributes.new('hid', 'BOOLEAN', 'FACE'); at_.data.foreach_set('value', bad); S.o.data.update()
def cutter():      # torn plates are really taken out (see-through ones turn black where many overlap)
    g = bpy.data.node_groups.get('cutter')
    if g: return g
    g = bpy.data.node_groups.new('cutter', 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); i, o, d, a = [g.nodes.new(n) for n in ('NodeGroupInput', 'NodeGroupOutput', 'GeometryNodeDeleteGeometry', 'GeometryNodeInputNamedAttribute')]
    d.domain = 'FACE'; a.data_type = 'BOOLEAN'; a.inputs['Name'].default_value = 'hid'; g.links.new(i.outputs[0], d.inputs['Geometry']); g.links.new(a.outputs['Attribute'], d.inputs['Selection']); g.links.new(d.outputs[0], o.inputs[0]); return g
def used():      # dirt and scratches on every painted plate, stuck to the metal
    for m in bpy.data.materials:
        if not m.name.startswith(('lp', 'lq', 'wp', 'ct', 'rfs')) or m.get('used'): continue
        m['used'] = 1; t = m.node_tree; b = [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'][0]; i = b.inputs['Base Color']; at = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); n = nd(t, 'ShaderNodeTexNoise', i_Scale=1.3, i_Detail=11., i_Roughness=.68); t.links.new(at.outputs['Vector'], n.inputs['Vector']); x = nd(t, 'ShaderNodeMix', data_type='RGBA'); x.inputs[6].default_value = i.default_value; x.inputs[7].default_value = (.10, .062, .04, 1); t.links.new(ramp(t, n.outputs[0], [(.50, (0,) * 3), (.74, (.62,) * 3)]), x.inputs[0]); t.links.new(x.outputs[2], i); bump(t, b, n.outputs[0], .25, .02); b.inputs['Roughness'].default_value = max(.38, b.inputs['Roughness'].default_value)
class Wreck:
    def __init__(S, k, root=None):
        S.d = f'{root or R_ + "out/tt"}/{k}'; M = np.load(S.d + '/mesh.npz'); S.M = {q: M[q] for q in M.files}; S.X0 = SW(M['X'].astype(float)); S.FT = float(M['FT']); S.v0 = float(M['v0']); S.n = len([f for f in os.listdir(S.d) if f[0].isdigit()]); S.C = {}; S.sk = []; S.nv = int(M['veh'].max()) + 1; F = M['F']; fv, fs = M['veh'][F[:, 0]], M['side'][F[:, 0]]; S.front = [S.X0[M['side'] == s, 0].max() if s == 0 else S.X0[M['side'] == s, 0].min() for s in (0, 1)]; S.base = {}
        for s, nm in ((0, 'A'), (1, 'B')):
            for i in range(S.nv):
                key = (nm, 'l' if i < 3 else (i - 3) % 10)
                if key not in S.base: S.base[key] = fine(loco(*LIV[nm], 'loco' + nm) if i < 3 else wagon(KIND[(i - 3) % 10], CC[nm][(i - 3) % 10], f'w{nm}{i}')); S.base[key].hide_render = True
                o = link(bpy.data.objects.new(f'v{nm}{i}', S.base[key].data.copy())); T = Matrix.Translation((S.front[s] + (-place(i) if s == 0 else place(i)), 0, 0)) @ (Matrix.Rotation(math.pi, 4, 'Z') if s else Matrix.Identity(4)); o.data.transform(T); S.sk.append(Skin(o, S.X0, F, np.where((fv == i) & (fs == s))[0]))
        S.tail = []      # cars behind the simulated ones: they are still whole
        for s, nm in ((0, 'A'), (1, 'B')):
            for i in range(S.nv, S.nv + 60): q = link(bpy.data.objects.new(f't{nm}{i}', S.base[nm, (i - 3) % min(10, S.nv - 3)].data)); q.rotation_euler = (0, 0, math.pi * s); S.tail.append((q, s, i))
        S.coal = np.where(M['part'] == 7)[0]; r = np.random.default_rng(2); n = 10; S.co = r.normal(0, .20, (len(S.coal), n, 3)); S.cs = r.uniform(.05, .19, len(S.coal) * n); S.cr = r.uniform(0, 6.28, (len(S.coal) * n, 3)); c = bpy.data.collections.new('coalc'); m = M_('coal', (.035, .035, .038), .38)
        for k_ in range(4): a = r.normal(0, 1, (26, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; from scipy.spatial import ConvexHull; h = ConvexHull(a * r.uniform(.4, .6, (26, 1))); o = mesh(f'cl{k_}', h.points, h.simplices, m, False); [u.objects.unlink(o) for u in list(o.users_collection)]; c.objects.link(o)
        S.ci = instancer('coali', c); S.gm = ground_mat(); S.go = None; used()
    def x(S, f):      # any moment, f in saved steps; before 0 the trains roll undamaged
        if f <= 0: X = S.X0.copy(); X[:, 0] += np.where(S.M['side'] == 0, 1, -1) * S.v0 * f * S.FT; return X
        f = min(f, S.n - 1.001); a = int(f); X = []
        for q in (a, a + 1):
            if q not in S.C:
                if len(S.C) > 6: S.C.clear()
                z = np.load(f'{S.d}/{q:04d}.npz'); S.C[q] = SW(z['x'] * .003 + z['c'][S.M['side'] * 100 + S.M['veh']])
            X.append(S.C[q])
        return X[0] * (1 - f + a) + X[1] * (f - a)
    def frame(S, f, step):      # step = saved steps per film frame
        A, B = S.x(f - step / 2), S.x(f + step / 2); [s.put(A, B) for s in S.sk]; last = S.M['veh'] == S.nv - 1; d = []
        for s in (0, 1): i = last & (S.M['side'] == s) & (S.M['part'] == 3); d.append((np.median(A[i, 0] - S.X0[i, 0]), np.median(B[i, 0] - S.X0[i, 0])))
        for o, s, i in S.tail:
            o.animation_data_clear(); b = S.front[s] + (-place(i) if s == 0 else place(i))
            for fr, e in ((2, d[s][0]), (4, d[s][1])): o.location = (b + e, 0, 0); o.keyframe_insert('location', frame=fr)
        X, Y = A[S.coal], B[S.coal]; mv = np.linalg.norm((X + Y) / 2 - S.X0[S.coal], axis=1); u = np.clip(mv / 14, 0, 1)[:, None, None]; P = ((X + Y) / 2)[:, None] + S.co * (1 + 2.2 * u); P[..., 2] = np.maximum(P[..., 2], -.40 + .08); pts(S.ci, P.reshape(-1, 3), S.cr, S.cs, np.arange(len(S.cs)) % 4); attr(S.ci, 'velocity', np.repeat((Y - X) * FPS, S.co.shape[1], 0), 'FLOAT_VECTOR'); S.ground(max(0, int(f)))
    def ground(S, f):      # ballast and soil as deep as the wreck has ploughed them; rails and sleepers only where nothing has gone through
        z = np.load(f'{S.d}/{min(f, S.n - 1):04d}.npz'); G = z['G'].astype(float); gx, gy, G0 = S.M['gx'], S.M['gy'], S.M['G0']; sc = np.unpackbits(z['SC'])[:G.size].reshape(G.shape); from scipy.ndimage import gaussian_filter as gf; X, Y = np.meshgrid(gx, gy, indexing='ij'); H = G0 - .02 + gf(G, .8); rim = gf((G < -.1) * 1., 1.6) - (G < -.1) * .7; H += np.maximum(0, rim) * .35; V = SW(np.stack([X, Y, H], -1)); I = np.arange(X.size).reshape(X.shape); q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)[:, ::-1]; S.go and drop(S.go); S.go = mesh('groundw', V.reshape(-1, 3), q[:, ::-1], S.gm, True); attr(S.go, 'torn', np.clip(gf(sc * 1., .7) * .8 + np.minimum(1, -G * 4), 0, 1).ravel().astype('f4'), 'FLOAT')
        t = (sc | (G < -.03)); mid = t[(abs(gx) < 1.4)].any(0); s = np.arange(gy[0], gy[-1], .65); bad = np.interp(s, gy, gf(mid * 1., 1.)) > .15; [drop(o) for o in getattr(S, 'rl', [])]; S.rl = []; k = s[~bad]; n = len(k); st = M_('railst', (.42, .40, .38), .22, metal=1.)
        if n: S.rl = [boxes('slp', np.c_[k, 0 * k, 0 * k + .02], [(.24, 2.55, .13)] * n, M_('sleeper', (.40, .38, .35), .9)), boxes('railb', np.r_[np.c_[k, 0 * k + .75, 0 * k + .13], np.c_[k, 0 * k - .75, 0 * k + .13]], [(.66, .07, .16)] * (2 * n), st)]
GC = [(.040, .070, .016), (.085, .125, .03), (.17, .17, .06)]
def ground_mat(day=None):      # gravel on the track bed, grass beside it, brown soil where it has been torn up
    m, t, b = mat('groundw', rough=.95); p = nd(t, 'ShaderNodeNewGeometry').outputs['Position']; sp = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(p, sp.inputs[0]); ay = mth(t, 'ABSOLUTE', sp.outputs[1]); vo = nd(t, 'ShaderNodeTexVoronoi', i_Scale=9.); t.links.new(p, vo.inputs['Vector']); gr = mixc(t, .5, ramp(t, vo.outputs['Color'], [(.15, (.15, .14, .125)), (.85, (.34, .32, .29))]), (.24, .21, .18)); n2 = noise(t, 1.6, 7., .65); gs = ramp(t, n2, [(.30, GC[0]), (.55, GC[1]), (.75, GC[2])]); e = mth(t, 'GREATER_THAN', mth(t, 'ADD', ay, mth(t, 'MULTIPLY', noise(t, .9, 5.), 1.2)), 3.3); c = mixc(t, e, gr, gs); at = nd(t, 'ShaderNodeAttribute', attribute_name='torn'); soil = ramp(t, noise(t, 2.6, 9., .7), [(.3, (.050, .032, .020)), (.7, (.155, .105, .066))]); t.links.new(mixc(t, at.outputs['Fac'], c, soil), b.inputs['Base Color']); bump(t, b, vo.outputs['Distance'], .8, .05); return m
LOOK = dict(      # one place, other days: sun height and direction, haze, exposure, grass (3), leaves (3), crop
    summer=dict(sun=(38, 215), hz=.10, ex=-.1, g=((.045, .080, .016), (.11, .145, .032), (.20, .19, .06)), l=((.020, .050, .010), (.045, .095, .018), (.10, .145, .035)), c=((.028, .062, .012), (.07, .125, .022), (.20, .19, .05)), h=2.1),
    autumn=dict(sun=(17, 232), hz=.12, ex=.05, g=((.075, .070, .018), (.17, .14, .035), (.27, .20, .07)), l=((.11, .030, .008), (.30, .095, .014), (.42, .21, .025)), c=((.16, .11, .035), (.30, .21, .075), (.42, .31, .13)), h=2.3),
    winter=dict(sun=(20, 205), hz=.12, ex=-.55, g=((.62, .65, .70), (.78, .80, .84), (.50, .46, .40)), l=None, c=((.55, .57, .60), (.78, .80, .84), (.36, .27, .16)), h=.35),
    dusk=dict(sun=(9, 236), hz=.12, ex=.95, g=((.045, .070, .016), (.10, .125, .03), (.19, .16, .05)), l=((.020, .045, .010), (.045, .085, .018), (.09, .12, .03)), c=((.05, .07, .02), (.12, .14, .03), (.24, .20, .06)), h=1.2),
    spring=dict(sun=(48, 160), hz=.10, ex=-.15, g=((.045, .100, .016), (.095, .175, .030), (.22, .23, .05)), l=((.04, .08, .012), (.09, .16, .025), (.17, .24, .05)), c=((.09, .062, .040), (.16, .115, .075), (.21, .16, .11)), h=.12))
def tufts(col, h=.22):      # clumps of grass blades
    r = np.random.default_rng(8); m, t, bs = mat('tuftm', col[1], .8, spec=.1); t.links.new(ramp(t, tone(t), [(0, col[0]), (.6, col[1]), (1, col[2])]), bs.inputs['Base Color']); c = bpy.data.collections.new('tufts')
    for q in range(4):
        n = 46; a = r.uniform(0, 6.283, n); d = r.random(n) ** .5 * .34; p = np.c_[np.cos(a) * d, np.sin(a) * d, 0 * a]; L = r.uniform(.5, 1.3, n) * h; e = r.normal(0, .45, (n, 2)) * L[:, None]; w = np.c_[-np.sin(a), np.cos(a), 0 * a] * .011; mid = p + np.c_[e * .35, L * .62]; top = p + np.c_[e, L]; V = np.stack([p - w, p + w, mid + w * .7, mid - w * .7, top], 1).reshape(-1, 3); F = [[5 * i, 5 * i + 1, 5 * i + 2, 5 * i + 3] for i in range(n)]; T = [[5 * i + 3, 5 * i + 2, 5 * i + 4, 5 * i + 4] for i in range(n)]
        me = bpy.data.meshes.new(f'tf{q}'); me.from_pydata(V.tolist(), [], F + [x[:3] for x in T]); o = bpy.data.objects.new(f'tf{q}', me); me.materials.append(m); attr(o, 'tone', np.repeat(r.random(n), 5).astype('f4')); c.objects.link(o)
    return instancer('tufti', c)
def setting(day='summer'):      # farmland in north-east Ohio
    from places import scat; from t2cview import crowns; Q = LOOK[day]; GC[:] = Q['g']; g = np.random.default_rng(5); J.sky(*Q['sun'], Q['hz']); bpy.context.scene.view_settings.exposure = Q['ex']; land('grass', *Q['g'], z=-.79); tracks(-9000, -290); tracks(290, 9000)
    clr = lambda X, Y: (abs(Y) < 48) | ((abs(X) < 430) & (Y > -200) & (Y < 152)); wood = lambda X, Y: np.sin(X * .0061 + 1.3) + np.sin(Y * .0083 + .4) + np.sin((X + Y) * .0043) < .55; P = np.concatenate([scat(g, 26000, (-2200, 2200), (-1500, 1500), lambda X, Y: clr(X, Y) | wood(X, Y), -.8), scat(g, 520, (-1500, 1500), (152, 186), lambda X, Y: abs(Y) < 5, -.8), scat(g, 420, (-1500, 1500), (-235, -200), lambda X, Y: abs(Y) < 5, -.8)]); n = len(P); H = g.uniform(9, 19, n)
    ti = crowns(col=Q['l'] or ((.10, .085, .07), (.17, .15, .13), (.30, .28, .27)), dens=.55 if Q['l'] else .07); pts(ti, P, np.c_[0 * H, 0 * H, g.uniform(0, 6.28, n)], np.c_[H * g.uniform(.8, 1.15, n), H * g.uniform(.8, 1.15, n), H], g.integers(0, 4, n)); ridge('hillA', tuple(.6 * c for c in Q['g'][0]) if Q['l'] else (.45, .47, .52), 3200, 50, 3, n=110, col2=Q['g'][1])
    corn, t, b = mat('corn', rough=.9); n_ = noise(t, 1.1, 8., .7); t.links.new(ramp(t, n_, [(.3, Q['c'][0]), (.55, Q['c'][1]), (.75, Q['c'][2])]), b.inputs['Base Color']); bump(t, b, n_, .9, .25)
    for y0, y1, x0, x1 in ((58, 146, -400, 60), (-186, -62, -30, 400)): ys = np.arange(y0, y1, .76); boxes('corn', np.c_[0 * ys + (x0 + x1) / 2, ys, 0 * ys - .8 + Q['h'] / 2], [(x1 - x0, .42, Q['h'])] * len(ys), corn)
    m = 52000; X = g.normal(0, 62, m); Y = g.uniform(3.4, 46, m) * g.choice([-1, 1], m); Y = np.where(np.abs(Y) < 7.5, Y, Y); z = np.interp(np.abs(Y), [3.4, 6.5, 9], [-.42, -.78, -.80]); tu = tufts(Q['g'] if day != 'winter' else ((.20, .16, .10), (.30, .25, .16), (.40, .34, .24))); keep = np.ones(m, bool) if day != 'winter' else g.random(m) < .25; pts(tu, np.c_[X, Y, z][keep], np.c_[0 * X, 0 * X, g.uniform(0, 6.28, m)][keep], g.uniform(.7, 1.9, m)[keep], g.integers(0, 4, m)[keep]); return tu
def camera(co, e, g, fov): e, g = Vector(e), Vector(g); z = (e - g).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); co.location = e; co.rotation_mode = 'XYZ'; co.rotation_euler = Matrix((x, z.cross(x), z)).transposed().to_euler('XYZ', co.rotation_euler); co.data.sensor_fit = 'HORIZONTAL'; co.data.angle = math.radians(fov)
def begin(pct, spp):
    bpy.ops.wm.read_factory_settings(use_empty=True); J.MATS.clear(); sc, co = setup(pct, spp, bounces=3, blur=.5); r = sc.render; r.resolution_x, r.resolution_y = 1920, 1080; r.fps = FPS; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -.1; sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; r.use_persistent_data = False; co.data.clip_start = .1; co.data.clip_end = 20000; return sc, co
if __name__ == '__main__':
    k, out, pct, spp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); t0 = time.time(); sc, co = begin(pct, spp); setting(os.environ.get('DAY', 'summer')); W_ = Wreck(k); print('built', round(time.time() - t0, 1), flush=True)
    for j, c in enumerate(sys.argv[5:]): f, c = c.split('|'); e, g, v = c.split(':'); t0 = time.time(); W_.frame(float(f), 1.); camera(co, eval(e), eval(g), float(v)); sc.frame_set(3); sc.render.filepath = os.path.abspath(f'{out}{j}.jpg'); bpy.ops.render.render(write_still=True); print('SAVED', j, round(time.time() - t0, 1), flush=True)
