"""Indoor sets of long-form #17: the kitchen with one drop of water on the table.   blender-env python gpu/oxsets.py kitchen f,f.. OUT PCT SPP 'ex,ey,ez:tx,ty,tz:FOV' EX     1 unit = 1 m
Blender draws the room in linear light, lit by the simulated fire (lamps() below); oxlook.view() draws the fire itself between camera and room."""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_)
import numpy as np, cv2, bpy, oxlook as O; from bkit import *; from models import M_, bx, wood, ball; from bview import start; from mathutils import Vector, Matrix
def look(co, e, g, fov): e, g = Vector(e), Vector(g); z = (e - g).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); co.location = e; co.rotation_mode = 'XYZ'; co.rotation_euler = Matrix((x, z.cross(x), z)).transposed().to_euler(); co.data.sensor_fit = 'HORIZONTAL'; co.data.angle = math.radians(fov)
def blobs(q, k, m=8):      # the fire as soft lamps: centre, radius, strength (radiance x cross-section), all in the units of oxlook
    if q is None: return []
    T, so, h, lo = q['T'], q['so'], float(q['h']), q['lo']; n = 4; s = tuple(slice(0, a // n * n) for a in T.shape)
    if min(T.shape) < 8: return []
    e = np.stack([np.interp(T[s], O.TT, O.BB[:, c]) for c in range(3)], -1) * (k * so[s] * h ** 3 * np.clip((T[s] - 650) / 550, .05, 1))[..., None]; d = T[s].shape; e = e.reshape(d[0] // n, n, d[1] // n, n, d[2] // n, n, 3).sum((1, 3, 5)); w = e[..., 0]
    if w.max() <= 0: return []
    i = np.argwhere(w > .01 * w.max()); v = w[tuple(i.T)]; C = e[tuple(i.T)]; X = lo + (i + .5) * n * h; r = np.random.default_rng(0); m = min(m, len(X)); c = X[r.choice(len(X), m, False, v / v.sum())]
    for _ in range(12): a = ((X[:, None] - c[None]) ** 2).sum(-1).argmin(1); s_ = np.bincount(a, v, m); c = np.stack([np.bincount(a, v * X[:, j], m) for j in range(3)], 1) / np.maximum(s_, 1e-9)[:, None]
    o = []
    for j in range(m):
        if s_[j] <= 0: continue
        z = a == j; R = max(1.5 * h, math.sqrt((v[z] * ((X[z] - c[j]) ** 2).sum(1)).sum() / s_[j])); col = C[z].sum(0); o.append((c[j], R, col * min(1., 14. * math.pi * R * R / max(col[0], 1e-9))))      # never brighter than its surface could be
    return o
LA = []
def drop_():      # the old lamps; after a change of set they are gone already
    for o in LA:
        try: bpy.data.objects.remove(o)
        except ReferenceError: pass
def lamps(B, gain=1.):
    drop_(); LA.clear()
    for c, R, col in B: d = bpy.data.lights.new('fire', 'POINT'); d.color = tuple(col / col.max()); d.shadow_soft_size = R; d.energy = 4 * math.pi * float(col.max()) * gain; o = bpy.data.objects.new('fire', d); bpy.context.scene.collection.objects.link(o); o.location = c; o.visible_camera = False; o.visible_glossy = False; LA.append(o)
def shoot(sc, out):      # linear picture and distances (metres along the view axis) from one rendering
    import OpenEXR; r = sc.render; im = r.image_settings; sc.view_layers[0].use_pass_z = True; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; r.filepath = os.path.abspath(out + '.tmp.exr'); bpy.ops.render.render(write_still=True); L = z = None
    for p in OpenEXR.File(out + '.tmp.exr').parts:
        for n, q in p.channels.items():
            if 'Combined' in n: L = np.asarray(q.pixels)[..., :3].astype('f4')
            if 'Depth' in n: z = np.asarray(q.pixels).astype('f4')
    os.remove(out + '.tmp.exr'); return L, z
class Room:
    def __init__(S, pct, spp):
        S.sc, S.co = start(pct, spp); S.sc.render.resolution_x, S.sc.render.resolution_y = 1920, 1080; S.co.data.clip_start = .01; S.co.data.clip_end = 200; S.sc.render.use_motion_blur = False; S.sc.cycles.max_bounces = 5
        w = M_('wall', (.74, .71, .64), .9); wd = wood('tbl', (.30, .17, .08), (.47, .28, .14), 7., .32); fl = wood('flo', (.33, .22, .13), (.46, .32, .20), 3., .4, planks=.14); cb = M_('cab', (.78, .79, .76), .4); ct = M_('ctr', (.10, .10, .11), .22, coat=.4); st = M_('steel', (.62, .62, .64), .25, metal=1.); wh = M_('whi', (.86, .86, .84), .5)
        t_, t, b = mat('tile', rough=.15, coat=.4); br = nd(t, 'ShaderNodeTexBrick', i_Scale=6.5, i_Mortar_Size=.012); br.inputs['Color1'].default_value = (.60, .74, .72, 1); br.inputs['Color2'].default_value = (.52, .68, .67, 1); br.inputs['Mortar'].default_value = (.84, .84, .80, 1); ge = nd(t, 'ShaderNodeNewGeometry'); mp = nd(t, 'ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); t.links.new(ge.outputs['Position'], mp.inputs[0]); t.links.new(mp.outputs[0], br.inputs['Vector']); t.links.new(br.outputs['Color'], b.inputs['Base Color'])
        X, Y, Z = 2.4, 1.9, 2.55; bx('fl', (0, -1.6, -.05), (5.2, 7.4, .1), fl); bx('ce', (0, -1.6, Z + .05), (5.2, 7.4, .1), wh); [bx('sw', (s * (X + .05), -1.6, Z / 2), (.1, 7.4, Z), w) for s in (-1, 1)]; bx('fw', (0, -5.3, Z / 2), (5, .1, Z), w)
        for c, s in (((-1.55, Y + .05, Z / 2), (1.9, .1, Z)), ((1.55, Y + .05, Z / 2), (1.9, .1, Z)), ((0, Y + .05, .52), (1.2, .1, 1.04)), ((0, Y + .05, 2.38), (1.2, .1, .5))): bx('bw', c, s, t_)
        [bx('wf', c, s, wh, .008) for c, s in (((0, Y, 1.05), (1.32, .16, .05)), ((0, Y, 2.13), (1.28, .10, .06)), ((-.61, Y, 1.59), (.06, .10, 1.08)), ((.61, Y, 1.59), (.06, .10, 1.08)), ((0, Y + .02, 1.59), (.035, .05, 1.08)), ((0, Y + .02, 1.62), (1.2, .05, .03)))]
        bx('cb', (0, Y - .30, .44), (4.8, .58, .86), cb); bx('ct', (0, Y - .31, .90), (4.8, .64, .04), ct, .006); bx('bk', (0, Y - .28, .04), (4.8, .52, .08), M_('kick', (.05, .05, .05), .8))
        for i in range(6): x = -2.0 + .8 * i; bx('dr', (x, Y - .60, .47), (.77, .02, .74), cb, .006); bx('hd', (x + .28, Y - .625, .70), (.02, .022, .16), st, .005)
        for s in (-1, 1):
            bx('uc', (s * 1.575, Y - .18, 1.875), (1.65, .36, .75), cb)
            for i in range(2): x = s * (1.16 + .82 * i); bx('ud', (x, Y - .37, 1.875), (.79, .02, .73), cb, .006); bx('uh', (x - s * .32, Y - .39, 1.62), (.02, .022, .14), st, .005)
        o = lathe('kett', [(0, 0), (.085, 0), (.095, .03), (.080, .14), (.05, .18), (0, .19)], st, 40, (-1.2, 1.55, .92)); [p.__setattr__('use_smooth', True) for p in o.data.polygons]; bx('toast', (1.25, 1.55, 1.01), (.28, .17, .18), M_('red', (.55, .07, .04), .3, coat=.5), .03); bx('board', (.55, 1.72, 1.10), (.26, .02, .36), wd, .01)
        [lathe('jar', [(0, 0), (.045, 0), (.045, .13), (.03, .15), (0, .15)], M_(f'jar{i}', c, .3), 24, (1.75 + .13 * i, 1.6, .92)) for i, c in enumerate(((.70, .60, .40), (.25, .32, .18), (.62, .28, .12)))]
        cx, cy, cz, tw, td = 0, -.35, .75, 1.5, .85; bx('tt', (cx, cy, cz - .02), (tw, td, .04), wd, .008); [bx('tl', (cx + a * (tw / 2 - .07), cy + b_ * (td / 2 - .07), .355), (.06, .06, .71), wd, .006) for a in (-1, 1) for b_ in (-1, 1)]
        for x, y, a in ((-.38, .42, 0), (.45, .45, .15), (-1.10, -.40, 1.5)): S.chair(x, y, a, wd)
        lathe('bowl', [(0, 0), (.05, 0), (.13, .06), (.125, .065), (.045, .012), (0, .012)], wh, 48, (-.42, -.22, cz))
        for i, (x, y, c) in enumerate(((-.46, -.24, (.62, .06, .03)), (-.38, -.20, (.75, .30, .03)), (-.42, -.15, (.55, .52, .06)), (-.42, -.28, (.62, .10, .04)))): o = ball(.038, M_(f'fr{i}', c, .35, coat=.3)); o.location = (x, y, cz + .062)
        wa = bpy.data.materials.new('water'); wa.use_nodes = True; g = nd(wa.node_tree, 'ShaderNodeBsdfGlass', i_IOR=1.33, i_Roughness=0.); em = nd(wa.node_tree, 'ShaderNodeEmission'); em.inputs[0].default_value = (1., .90, .72, 1); em.inputs[1].default_value = 0.; S.de = em.inputs[1]; ad = nd(wa.node_tree, 'ShaderNodeAddShader'); wa.node_tree.links.new(g.outputs[0], ad.inputs[0]); wa.node_tree.links.new(em.outputs[0], ad.inputs[1]); wa.node_tree.links.new(ad.outputs[0], wa.node_tree.nodes['Material Output'].inputs['Surface']); a = np.linspace(0, 1, 26); S.drop = lathe('dropw', [(0, 0)] + [(.0040 * math.cos(u * math.pi / 2) ** .62, .0026 * math.sin(u * math.pi / 2)) for u in a], wa, 64, (.12, -.45, cz + .0002)); [p.__setattr__('use_smooth', True) for p in S.drop.data.polygons]
        W = S.sc.world or bpy.data.worlds.new('w'); S.sc.world = W; W.use_nodes = True; B = W.node_tree.nodes.get('Background') or nd(W.node_tree, 'ShaderNodeBackground'); S.w = B; [W.node_tree.links.remove(l) for l in list(B.inputs[0].links)]; B.inputs[0].default_value = (.75, .87, 1., 1); B.inputs[1].default_value = 1.8
        for o in list(bpy.data.objects):
            if o.type == 'LIGHT': bpy.data.objects.remove(o)
        S.L = []
        for loc, rot, sz, en, col in (((0, 1.75, 1.6), (math.radians(-90), 0, 0), 1.1, 42, (.85, .93, 1.)), ((0, -.6, 2.5), (0, 0, 0), .5, 38, (1., .84, .62)), ((-.8, -4.4, 2.2), (math.radians(60), 0, 0), 1.2, 22, (1., .9, .78))): l = bpy.data.lights.new('room', 'AREA'); l.energy = en; l.size = sz; l.color = col; o = link(bpy.data.objects.new('room', l)); o.location = loc; o.rotation_euler = rot; o.visible_camera = False; S.L.append((l, en))
    def chair(S, x, y, a, m):
        e = link(bpy.data.objects.new('ch', None)); e.location = (x, y, 0); e.rotation_euler = (0, 0, a)
        for c, s in (((0, 0, .45), (.42, .42, .03)), *(((u * .18, v * .18, .22), (.035, .035, .44)) for u in (-1, 1) for v in (-1, 1)), ((-.18, .19, .70), (.035, .03, .50)), ((.18, .19, .70), (.035, .03, .50)), ((0, .19, .90), (.40, .02, .09)), ((0, .19, .74), (.36, .02, .06))): o = bx('cp', c, s, m, .006); o.parent = e
    def draw(S, q, e, g, fov, out, ex=1., k=14., glow=0., room=1.):      # q: loaded fire or None; ex: lens opening
        look(S.co, e, g, fov); B = blobs(q, k) if q is not None else []
        if glow: B = B + [(np.array([.12, -.45, .754]), .004, np.float32([1, .93, .80]) * glow)]
        S.de.default_value = 40 * glow; lamps(B); [setattr(l, 'energy', en * room) for l, en in S.L]; S.sc.frame_set(1); L, z = shoot(S.sc, out); H, W = L.shape[:2]
        if q is not None and min(q['T'].shape) >= 8: F, a = O.view(q, e, g, fov, W, H, k, dep=z, alb=.10, L=2.4, cold=.07, sky=(.05 * room, .05 * room, .05 * room)); L = L * (1 - a[..., None]) + F
        return L
class House:      # the same house from the street in the evening; openings where gpu/oxfire.py house() lets the flames out
    k = 1.6
    def __init__(S, pct, spp):
        import nbview as NV, t2cview as C, t2view as T2; S.sc, S.co = start(pct, spp); S.sc.render.resolution_x, S.sc.render.resolution_y = 1920, 1080; S.co.data.clip_start = .05; S.co.data.clip_end = 3000; S.sc.render.use_motion_blur = False; NV.sky(7, 0, .055, turb=2.2); NV.Place.sun(S, 7, 300); r = np.random.default_rng(3)
        for o in bpy.data.objects:
            if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy *= .35
        si = M_('siding', (.62, .60, .54), .7); tr = M_('trim', (.75, .74, .70), .6); ch = M_('char', (.018, .016, .015), .95); br = M_('brick', (.30, .13, .09), .9); dk = M_('inside', (.012, .010, .009), 1.); gm, gt, gb = mat('lawn', rough=.95); gt.links.new(ramp(gt, noise(gt, 1.3, 6., .6), [(.3, (.030, .050, .012)), (.7, (.060, .085, .022))]), gb.inputs['Base Color']); boxes('lawnp', [(0, 0, -.05)], [(900, 900, .1)], gm); bx('drive', (9.6, -14, .01), (3.4, 22, .04), M_('conc', (.30, .29, .27), .9)); bx('road', (0, -30, .01), (400, 8, .05), M_('road', (.05, .05, .052), .9)); bx('walk', (0, -24.6, .02), (400, 1.6, .06), M_('conc2', (.34, .33, .31), .9))
        W_, D_, H1 = 6.4, 4.4, 5.4; ox = [-4.4, -1.6, 1.6, 4.4]
        def wall(y0, L_, xs, zs, w, hh, turn):      # boards between the openings
            C_, S_ = [], []; n = 27; z = H1 / n
            for i in range(n):
                zz = (i + .5) * z; cut = [x for x in xs if any(abs(zz - q) < hh for q in zs)]; e = -L_; seg = []
                for x in cut: seg.append((e, x - w)); e = x + w
                seg.append((e, L_))
                for a, b in seg: C_.append(((a + b) / 2, y0 + r.normal(0, .004), zz)); S_.append((b - a, .06, z * .94))
            C_, S_ = np.array(C_), np.array(S_)
            if turn: C_, S_ = C_[:, [1, 0, 2]], S_[:, [1, 0, 2]]
            boxes('side', C_, S_, si)
            for x in xs:
                for q in zs:
                    for a, b, c, d in ((0, hh + .05, w + .1, .06), (0, -hh - .05, w + .14, .06), (-w - .04, 0, .05, hh + .08), (w + .04, 0, .05, hh + .08), (0, 0, .02, hh), (0, 0, w, .02)): p = (x + a, y0 + (-.05 if y0 < 0 else .05), q + b); s_ = (2 * c, .06, 2 * d) if c > d or c < .06 else (2 * c, .06, 2 * d); bx('tr', (p[1], p[0], p[2]) if turn else p, (s_[1], s_[0], s_[2]) if turn else s_, tr if abs(a) + abs(b) > 0 else ch)
        for s in (-1, 1): wall(s * D_, W_, ox, (1.7, 4.3), .55, .62, False); wall(s * W_, D_, (-2, 2), (3.0,), .55, .7, True)
        bx('in', (0, 0, 2.6), (2 * W_ - .5, 2 * D_ - .5, 5.1), dk); bx('door', (0, -D_ - .02, 1.05), (.95, .08, 2.1), M_('doorm', (.25, .04, .03), .5)); bx('chim', (3.4, .6, 5.2), (.9, .9, 7.4), br); [bx('st', (0, -D_ - .5 - .3 * i, .32 - .13 * i), (1.6, .34, .14), br) for i in range(3)]
        for x in np.arange(-W_, W_ + .1, .61):      # what is left of the roof: black rafters, some gone
            for s in (-1, 1):
                l = r.uniform(.35, 1.) if r.random() < .55 else 1.; a = np.array([x, s * (D_ + .35), H1 - .1]); b = np.array([x, 0, H1 + 2.6]); b = a + (b - a) * l; d = b - a; o = bx('raf', (0, 0, 0), (.06, float(np.linalg.norm(d)), .16), ch); o.location = (a + b) / 2; o.rotation_euler = (math.atan2(d[2], d[1]), 0, 0)
        C.U = 1.; ti = C.crowns(); P = np.array([(-15, 3), (-19, -9), (17, 9), (24, -4), (-9, 17), (5, 19), (14, 22), (-24, 14), (-34, 2), (33, 12), (-14, -19), (30, -18)] + [(x + r.uniform(-3, 3), r.uniform(26, 60)) for x in np.arange(-90, 90, 5)], float); h = r.uniform(7, 13, len(P)); pts(ti, np.c_[P, 0 * h], np.c_[0 * h, 0 * h, r.uniform(0, 6.28, len(h))], h, np.arange(len(h)) % 4)
        for x, y in ((-27, 1), (28, 3), (-55, 4), (56, 2)): bx('nb', (x, y, 2.4), (12, 9, 4.8), M_('nbh', (.42, .36, .30), .8)); o = mesh('nbr', np.array([(x - 6.5, y - 5, 4.8), (x + 6.5, y - 5, 4.8), (x + 6.5, y + 5, 4.8), (x - 6.5, y + 5, 4.8), (x - 6.5, y, 7.4), (x + 6.5, y, 7.4)]), np.array([(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3, 0), (1, 2, 5, 1)]), M_('nbrf', (.10, .09, .085), .9))
        r2 = T2.tufts(((.030, .055, .012), (.06, .09, .02), (.10, .10, .04)), h=.30) if hasattr(T2, 'tufts') else None
        if r2: n = 50000; a = np.c_[r.uniform(-26, 26, n), r.uniform(-24, 14, n)]; a = a[(np.abs(a[:, 0]) > W_ + .4) | (np.abs(a[:, 1]) > D_ + 1.4)]; a = a[np.abs(a[:, 0] - 9.6) > 1.9]; pts(r2, np.c_[a, 0 * a[:, 0]], np.c_[0 * a, r.uniform(0, 6.28, len(a))], r.uniform(.5, 1.1, len(a)), np.arange(len(a)) % 4)
    def draw(S, q, e, g, fov, out, **k):
        look(S.co, e, g, fov); B = blobs(q, S.k); lamps(B, 1.); S.sc.frame_set(1); L, z = shoot(S.sc, out); H, W = L.shape[:2]
        if q is None: return L
        F, a = O.view(q, e, g, fov, W, H, S.k, dep=np.minimum(z, 1e6), alb=.10, L=7., cold=.5, sund=S.sd, sun=(.16, .10, .07), sky=(.07, .085, .11), gself=.22); return L * (1 - a[..., None]) + F
def save(L, ex, out): x = O.film(O.bloom(L * ex)); cv2.imwrite(out + '.jpg', (x[..., ::-1] * 255 + .5).clip(0, 255).astype('u1'), [1, 94])
if __name__ == '__main__':
    F, out, pct, spp, cam, ex = sys.argv[2:8]; w = sys.argv[1]; S = dict(kitchen=Room, house=House)[w](int(pct), int(spp)); e, g, f = cam.split(':'); X = [float(v) for v in ex.split(',')]
    for i, n in enumerate(F.split(',')): t0 = time.time(); p = f'out/ox/{w}/{int(n):04d}.npz'; q = O.load(p) if int(n) >= 0 else None; save(S.draw(q, eval(e), eval(g), float(f), out), X[min(i, len(X) - 1)], f'{out}{i}'); print('SAVED', n, round(time.time() - t0, 1), flush=True)
