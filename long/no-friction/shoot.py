# Renders film frames.  python shoot.py FRAMES|all [pct] [spp] [envs]    frames: 10,200 or all; finished frames are skipped, several copies can run at once
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets2 import *; import film as F
def main():
    which = sys.argv[1]; pct = int(sys.argv[2]) if len(sys.argv) > 2 else 67; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 6; envs = sys.argv[4].split(',') if len(sys.argv) > 4 else list(dict.fromkeys(s['env'] for s in F.S)); out = os.environ.get('OUT', 'out/nf/frames'); os.makedirs(out, exist_ok=True); want = None if which == 'all' else [int(x) for x in which.split(',')]
    for env in envs:
        todo = [(s, n) for s in F.S if s['env'] == env for n in range(s['a'], s['b']) if (want is None or n in want) and not os.path.exists(f'{out}/{n:05d}.jpg')]
        if not todo: continue
        t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); sc, co = wide(pct, spp, bounces=3, blur=.5); sc.render.image_settings.media_type = 'IMAGE'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 97; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = float(os.environ.get('EV', -.55)); sc.view_layers[0].use_pass_z = False; sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; E = ENV[env](env); print(env, 'built', round(time.time() - t0, 1), flush=True)
        for s, n in todo:
            fn = f'{out}/{n:05d}.jpg'
            if want is None:
                if os.path.exists(fn): continue
                try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
            t0 = time.time(); L = s['b'] - s['a']; sec = lambda q: (q - s['a']) / 24; [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]
            def view(q): t = s['tf'](max(0, sec(q))); X = E.T and hero(E, t); return t, s['cam'](max(0, min(1, (q - s['a']) / L)), t, X)
            for q, fr in ((n - .5, 2), (n + .5, 4)): t, c = view(q); E.key(t, fr); aim(co, c, fr)
            t, c = view(n); E.put(t, max(1e-5, abs(s['tf'](sec(n) + 1 / 24) - s['tf'](sec(n))))); 
            for o in bpy.data.objects:
                if o.animation_data and o.animation_data.action:
                    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
            cam_ = co.data; cam_.clip_start = .02; cam_.clip_end = 3000; sc.frame_set(3); sc.render.filepath = fn + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.jpg', fn); print('FRAME', n, env, round(time.time() - t0, 1), flush=True)
def hero(E, t):
    nm = 'm_pelvis' if 'm_pelvis' in E.T.ix else 'p0_pelvis' if 'p0_pelvis' in E.T.ix else None
    if not nm: return None
    X = [E.T.at(max(0, t + d), [E.T.ix[nm]])[0][0] for d in (-.3, -.15, 0, .15, .3)]; return np.mean(X, 0)
main()
