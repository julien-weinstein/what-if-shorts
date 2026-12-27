# Render.   blender-env python shoot.py all|f0,f1 [pct] [spp]   (DEPTH=1: distance pictures for the dust and fire)
from places import *
try: from places2 import *
except ImportError: pass
ENV = dict(green=lambda: Green(), dusk=lambda: Dusk(), house=lambda: House_(), wheat=lambda: Beds(), airport=lambda: Airport(), jelly=lambda: Jelly(), paris=lambda: Paris(), dock=lambda: Dock(), snow=lambda: Snow(), desert=lambda: Desert(), alps=lambda: Alps(), giza=lambda: Giza())
def scene(env, pct, spp):
    bpy.ops.wm.read_factory_settings(use_empty=True); J.MATS.clear(); J._I.clear() if hasattr(J, '_I') else 0; K.WH = []; sc, co = setup(pct, spp, bounces=3, blur=.5); r = sc.render; r.resolution_x, r.resolution_y = 1920, 1080; r.fps = FPS; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -.1; sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; r.use_persistent_data = False
    if DEPTH: r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '32'; sc.view_layers[0].use_pass_z = True; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; r.use_motion_blur = False
    return sc, co, ENV[env]()
def render(sc, co, S, q, s, fn):
    [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]; sp = abs(q['rate']) / FPS; t = q['t0'] + s * q['rate']; x = q['front'] or hillx; S.put(q, t, sp * (1 if q['rate'] >= 0 else -1) or 1e-6, x)
    sk = [n for n in sc.world.node_tree.nodes if n.type == 'TEX_SKY'][0]; S.sun0 = getattr(S, 'sun0', sk.sun_rotation); sk.sun_rotation = math.radians(q['sun']) if 'sun' in q else S.sun0
    for d, fr in ((-.5, 2), (.5, 4)): ss = s + d / FPS; aim(co, q['cam'](min(1., max(0., ss / q['len'])), ss, x(q['t0'] + ss * q['rate'])), fr)
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    co.data.clip_start = .08; co.data.clip_end = 14000; sc.frame_set(3); tmp = fn + '.tmp' + fn[-4:]; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, fn)
def depth(sc, fn):      # distance to whatever each pixel shows, for laying dust in at the right depth
    import OpenEXR; r = sc.render; vl = sc.view_layers[0]; cy = sc.cycles; old = r.resolution_percentage, cy.samples, r.use_motion_blur, cy.max_bounces, cy.use_denoising; r.resolution_percentage, cy.samples, r.use_motion_blur, cy.max_bounces, cy.use_denoising = 34, 1, False, 0, False; r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '32'; vl.use_pass_z = True; e = fn[:-4] + '.exr'; r.filepath = e; bpy.ops.render.render(write_still=True)
    z = next(v.pixels for p in OpenEXR.File(e).parts for k, v in p.channels.items() if 'Depth' in k); np.savez_compressed(fn[:-4] + '.npz', z=np.minimum(z, 6e4).astype('f2')); os.remove(e); vl.use_pass_z = False; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97; r.resolution_percentage, cy.samples, r.use_motion_blur, cy.max_bounces, cy.use_denoising = old
DEPTH = bool(os.environ.get('DEPTH'))
if __name__ == '__main__':
    FM = __import__(os.environ.get('FILM', 'tfilm')); A = sys.argv; pct = int(A[2]) if len(A) > 2 else 50; spp = int(A[3]) if len(A) > 3 else 3; out = os.environ.get('OUT', 'out/tn/f') + '/'; os.makedirs(out, exist_ok=True); al = A[1] == 'all'; last = None; todo = {}
    for f in range(FM.TOT) if al else range(0, FM.TOT, int(A[1][5:])) if A[1].startswith('every') else [int(x) for x in A[1].split(',')]:
        i, s = FM.FR[f]; q = FM.S[i]
        if al and (DEPTH and not q.get('dust') or q.get('two') and (f - q['a']) % 2 and f != q['a'] + q['n'] - 1): continue
        todo.setdefault(q['env'], []).append((f, q, s))
    for env, L in todo.items():
        for f, q, s in L:
            fn = f'{out}{f:05d}.' + ('exr' if DEPTH else 'jpg')
            if os.path.exists(fn): continue
            try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            if env != last: t0 = time.time(); sc, co, S = scene(env, pct, spp); last = env; print(env, 'built', round(time.time() - t0, 1), flush=True)
            t0 = time.time(); render(sc, co, S, q, s, fn); q.get('dust') and (al or os.environ.get('DP')) and depth(sc, fn); os.remove(fn + '.lock'); print(f, q['sc'], round(time.time() - t0, 1), flush=True)
