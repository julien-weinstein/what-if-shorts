# Shared kit for Blender "One-Shot" shorts (one unbroken camera move, one climbing number). Used by blender/NAME.py.
# A short module defines N (frames), build(), frame(i) -> dict(eye, tgt, fov, ap, foc, roll), hud(i, u) -> list of text items, cues().
#   render:  /home/user/blender-env/bin/python blender/bkit.py NAME all|f0,f1 [pct] [spp]     (frames that exist are skipped; run 2 with TH=2)
import bpy, numpy as np, sys, os, math, time, importlib
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CUBE = np.array([(a, b, e) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]) / 2.; FACES = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name, v, f, mat, smooth=False):
    m = bpy.data.meshes.new(name); f = np.asarray(f); nf, k = f.shape; m.vertices.add(len(v)); m.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); m.loops.add(nf * k); m.loops.foreach_set('vertex_index', f.astype('i4').ravel()); m.polygons.add(nf); m.polygons.foreach_set('loop_start', np.arange(nf, dtype='i4') * k); m.polygons.foreach_set('use_smooth', np.full(nf, smooth)); m.update(calc_edges=True); m.materials.append(mat); return link(bpy.data.objects.new(name, m))
def attr(o, name, val, kind='FLOAT', dom='POINT'):
    m = o.data; a = m.attributes.get(name) or m.attributes.new(name, kind, dom); a.data.foreach_set({'FLOAT_VECTOR': 'vector', 'FLOAT_COLOR': 'color'}.get(kind, 'value'), np.asarray(val, 'f4').ravel())
def setco(o, v): o.data.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); o.data.update()
def boxes(name, C, S, mat, tone=None, rng=np.random.default_rng(0)):
    n = len(C); v = (np.asarray(C)[:, None] + CUBE[None] * np.asarray(S)[:, None]).reshape(-1, 3); f = (FACES[None] + (np.arange(n) * 8)[:, None, None]).reshape(-1, 4); o = mesh(name, v, f, mat); attr(o, 'tone', np.repeat(rng.random(n) if tone is None else tone, 8)); return o
def bev(o, w, seg=3): m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
def lathe(name, prof, mat, n=48, at=(0, 0, 0), s=1.):   # prof = [(radius, z)]
    p = np.array(prof, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:2], n, 1)], -1).reshape(-1, 3) * s + at; k = len(p); i = np.arange((k - 1) * n).reshape(k - 1, n); j = np.roll(i, -1, 1); return mesh(name, v, np.stack([i, j, j + n, i + n], -1).reshape(-1, 4), mat, True)
def points(name, co, rad, mat, vel=None, tone=None):
    d = bpy.data.pointclouds.new(name); d.resize(len(co)); d.points.foreach_set('co', np.asarray(co, 'f4').ravel()); d.attributes.new('radius', 'FLOAT', 'POINT') if 'radius' not in d.attributes else 0; d.attributes['radius'].data.foreach_set('value', np.asarray(rad, 'f4'))
    if vel is not None: d.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(vel, 'f4').ravel())
    if tone is not None: d.attributes.new('tone', 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(tone, 'f4'))
    d.materials.append(mat); return link(bpy.data.objects.new(name, d))
def drop(o):
    if o is None: return
    d = o.data; k = type(d).__name__; bpy.data.objects.remove(o); (bpy.data.meshes if k == 'Mesh' else bpy.data.volumes if k == 'Volume' else bpy.data.pointclouds).remove(d)
# ---- shaders
def mat(name, col=(.5, .5, .5), rough=.5, metal=0., spec=.5, coat=0., emit=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m, t, b
def nd(t, kind, **k):
    n = t.nodes.new(kind)
    for a, b in k.items():
        if a.startswith('i_'): n.inputs[a[2:].replace('_', ' ')].default_value = b
        else: setattr(n, a, b)
    return n
def ramp(t, src, stops):
    r = nd(t, 'ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1)
    t.links.new(src, r.inputs[0]); return r.outputs[0]
def noise(t, scale, detail=8., rough=.55, vec='Position'):
    g = nd(t, 'ShaderNodeNewGeometry'); n = nd(t, 'ShaderNodeTexNoise', i_Scale=scale, i_Detail=detail, i_Roughness=rough); t.links.new(g.outputs[vec], n.inputs['Vector']); return n.outputs[0]
def tone(t, name='tone', out='Fac'): return nd(t, 'ShaderNodeAttribute', attribute_name=name).outputs[out]
def bump(t, b, src, strength, dist): u = nd(t, 'ShaderNodeBump', i_Strength=strength, i_Distance=dist); t.links.new(src, u.inputs['Height']); t.links.new(u.outputs[0], b.inputs['Normal'])
def sky(elev=35, rot=120, strength=.12, sun=True, turb=None):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; s = nd(t, 'ShaderNodeTexSky'); s.sky_type = 'MULTIPLE_SCATTERING'; s.sun_disc = sun; s.sun_elevation = math.radians(elev); s.sun_rotation = math.radians(rot); s.sun_size = math.radians(1.2); s.altitude = 50
    if turb: s.aerosol_density = turb
    t.links.new(s.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = strength; return s
# ---- faceless person, 1.75 m, as one smooth mesh of capsules; pose = dict(arms=deg, lean=deg)
def person(name, m, at=(0, 0, 0), yaw=0., arm=(20, 20), leg=6, h=1.75):
    V, F = [], []; n = 14
    def cap(p, q, r0, r1):
        p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d /= L; a = np.cross(d, [.3, 1, .2]); a /= np.linalg.norm(a); b = np.cross(d, a); rows = [(p - d * r0 * math.sin(x), r0 * math.cos(x)) for x in np.linspace(1.5, 0, 5)] + [(q + d * r1 * math.sin(x), r1 * math.cos(x)) for x in np.linspace(0, 1.5, 5)]; o = sum(len(z) for z in V); th = np.linspace(0, 2 * np.pi, n, endpoint=False); V.append(np.concatenate([c + r * (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b) for c, r in rows])); i = np.arange(9 * n).reshape(9, n); j = np.roll(i, -1, 1); F.append(np.stack([i, j, j + n, i + n], -1).reshape(-1, 4) + o)
    s = lambda x: math.sin(math.radians(x)); c = lambda x: math.cos(math.radians(x))
    cap((0, 0, 1.0), (0, 0, 1.36), .135, .165); cap((0, 0, 1.63), (0, 0, 1.67), .10, .105); cap((0, 0, 1.45), (0, 0, 1.55), .055, .055)
    for k, sd in ((0, -1), (1, 1)):
        a = arm[k]; e = np.array([sd * (.2 + .29 * s(a)), 0, 1.42 - .29 * c(a)]); cap((sd * .2, 0, 1.42), e, .058, .05); cap(e, e + [sd * .27 * s(a + 8 * (a > 60)), .05, -.27 * c(a + 8 * (a > 60))], .048, .042); cap((sd * .09, 0, .95), (sd * (.09 + .45 * s(leg)), 0, .5), .085, .065); cap((sd * (.09 + .45 * s(leg)), 0, .5), (sd * (.09 + .85 * s(leg)), 0, .06), .062, .05)
    V = np.concatenate(V) * h / 1.775; y = math.radians(yaw); V = V @ np.array([[math.cos(y), math.sin(y), 0], [-math.sin(y), math.cos(y), 0], [0, 0, 1]]) + at; return mesh(name, V, np.concatenate(F), m, True)
# ---- instancing: thousands of copies of a few meshes, placed fresh each frame by pts(...)
def ico(sub=4): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object; v = np.array([x.co for x in o.data.vertices]); f = np.array([p.vertices[:] for p in o.data.polygons]); drop(o); return v, f
def hidden(meshes, name):   # meshes = [(verts, faces, material, tone or None)] -> collection used as the instance source
    c = bpy.data.collections.new(name)
    for k, (v, f, m, tn) in enumerate(meshes):
        o = mesh(f'{name}{k:02d}', v, f, m, True); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
        if tn is not None: attr(o, 'tone', tn)
    return c
def instancer(name, coll):
    m = bpy.data.meshes.new(name); o = link(bpy.data.objects.new(name, m)); g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); a = g.nodes.new('NodeGroupInput'); b = g.nodes.new('NodeGroupOutput'); i = g.nodes.new('GeometryNodeInstanceOnPoints'); c = g.nodes.new('GeometryNodeCollectionInfo'); c.inputs['Collection'].default_value = coll; c.inputs['Separate Children'].default_value = True; c.inputs['Reset Children'].default_value = True; i.inputs['Pick Instance'].default_value = True
    def na(n, ty): x = g.nodes.new('GeometryNodeInputNamedAttribute'); x.data_type = ty; x.inputs['Name'].default_value = n; return x.outputs['Attribute']
    L = g.links.new; L(a.outputs[0], i.inputs['Points']); L(c.outputs[0], i.inputs['Instance']); L(na('idx', 'INT'), i.inputs['Instance Index']); L(na('rot', 'FLOAT_VECTOR'), i.inputs['Rotation']); L(na('scl', 'FLOAT_VECTOR'), i.inputs['Scale']); L(i.outputs[0], b.inputs[0]); o.modifiers.new('g', 'NODES').node_group = g; return o
def pts(o, co, rot, scl, idx):
    old = o.data; m = bpy.data.meshes.new('pts'); n = len(co); m.vertices.add(n); m.vertices.foreach_set('co', np.asarray(co, 'f4').ravel()); scl = np.asarray(scl, 'f4'); scl = np.repeat(scl[:, None], 3, 1) if scl.ndim == 1 else scl
    for nm, v, k, f in (('rot', rot, 'FLOAT_VECTOR', 'vector'), ('scl', scl, 'FLOAT_VECTOR', 'vector'), ('idx', idx, 'INT', 'value')): m.attributes.new(nm, k, 'POINT').data.foreach_set(f, np.asarray(v, 'i4' if k == 'INT' else 'f4').ravel())
    m.update(); o.data = m; bpy.data.meshes.remove(old)
# ---- buildings: list of (x, y, wx, wy, h, style, z0) -> glass cores with floor plates and piers
def skyline(T, rng, fh=4.):
    gm, gt, gb = mat('tglass', rough=.08); gb.inputs['IOR'].default_value = 1.8; gt.links.new(ramp(gt, tone(gt), [(0, (.02, .05, .08)), (.5, (.04, .10, .13)), (1, (.10, .13, .15))]), gb.inputs['Base Color']); km, kt, kb = mat('conc', rough=.8); kt.links.new(ramp(kt, tone(kt), [(0, (.42, .33, .25)), (.3, (.52, .49, .44)), (.6, (.34, .17, .11)), (1, (.27, .27, .28))]), kb.inputs['Base Color']); GC, GS, KC, KS, a_, b_ = [], [], [], [], [], []
    for cx, cy, wx, wy, h, st, z0 in T:
        c = rng.random(); GC.append((cx, cy, z0 + h / 2)); GS.append((wx - 1, wy - 1, h)); b_.append(rng.random())
        for f in range(int(h / fh) + 1): KC.append((cx, cy, z0 + f * fh)); KS.append((wx, wy, .7 if st else 1.5)); a_.append(c)
        for a, b, ax in ((wx, wy, 0), (wy, wx, 1)):
            k = max(2, int(a / (3.6 if st else 5.5)))
            for i in range(k + 1):
                q = -a / 2 + i * a / k
                for s in (-1, 1): KC.append((cx + q, cy + s * (b / 2 - .1), z0 + h / 2) if ax == 0 else (cx + s * (b / 2 - .1), cy + q, z0 + h / 2)); KS.append((.5 if st else 1.7, .7, h) if ax == 0 else (.7, .5 if st else 1.7, h)); a_.append(c)
        KC.append((cx, cy, z0 + h + 1.2)); KS.append((wx, wy, 2.4)); a_.append(c)
    return boxes('tg', GC, GS, gm, np.array(b_)), boxes('tc', KC, KS, km, np.array(a_))
# ---- render
def setup(pct, spp, thr=.05, bounces=4, exposure=0., blur=.5):
    sc = bpy.context.scene; cam = bpy.data.cameras.new('c'); cam.sensor_fit = 'VERTICAL'; co = link(bpy.data.objects.new('c', cam)); sc.camera = co; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct; r.fps = 30; r.use_motion_blur = blur > 0; r.motion_blur_shutter = blur; c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = thr; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = bounces; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6; r.use_persistent_data = not os.environ.get('NOPD')
    if os.environ.get('TH'): r.threads_mode = 'FIXED'; r.threads = int(os.environ['TH'])
    if os.environ.get('GPU'):      # rented card (gpu/gpu.py): GPU=1
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        sc.cycles.device = 'GPU'; r.use_persistent_data = True
    sc.view_layers[0].use_pass_z = True; r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'; return sc, co
def aim(co, c, fr):
    e, tg = Vector(c['eye']), Vector(c['tgt']); cam = co.data; cam.angle = math.radians(c.get('fov', 50)); d = (tg - e).length; cam.clip_start = d * .004; cam.clip_end = max(20000, d * 100); q = (tg - e).to_track_quat('-Z', 'Y').to_euler(); q.rotate_axis('Z', math.radians(c.get('roll', 0))); q.make_compatible(co.rotation_euler); co.location = e; co.rotation_euler = q; co.keyframe_insert('location', frame=fr); co.keyframe_insert('rotation_euler', frame=fr); ap = c.get('ap', 0); cam.dof.use_dof = ap > 0
    if ap > 0: cam.dof.focus_distance = c.get('foc', d); cam.dof.aperture_fstop = cam.lens * 1e-3 / (2 * ap)
def main():
    name, which = sys.argv[1:3]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 67; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 16
    bpy.ops.wm.read_factory_settings(use_empty=True); M = importlib.import_module(name); sc, co = setup(pct, spp, **getattr(M, 'SET', {})); M.build(); out = os.environ.get('OUT', f'out/{name}.f'); os.makedirs(out, exist_ok=True)
    for i in (range(M.N) if which == 'all' else [int(x) for x in which.split(',')]):
        fn = f'{out}/{i:04d}.exr'
        if which == 'all':
            if os.path.exists(fn): continue
            try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
        t0 = time.time(); co.animation_data_clear(); M.frame(i)
        for g, o in ((0, -.5), (1, 0), (2, .5)): aim(co, M.camera(i + o), i * 2 + g)
        aim(co, M.camera(i), i * 2 + 1); [setattr(kp, 'interpolation', 'LINEAR') for fc in co.animation_data.action.layers[0].strips[0].channelbags[0].fcurves for kp in fc.keyframe_points]; sc.frame_set(i * 2 + 1); sc.render.filepath = fn + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.exr', fn); print('FRAME', i, round(time.time() - t0, 1), flush=True)
if __name__ == '__main__': main()
