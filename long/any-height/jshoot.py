# python jshoot.py FRAMES|all [pct] [spp] [envs]   or   python jshoot.py test ENV t "ex,ey,ez" "tx,ty,tz" fov
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jsets2 import *
def scene(env, pct, spp):
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); FOLK.clear(); sc, co = wide(pct, spp, bounces=3, blur=.5); sc.render.image_settings.media_type = 'IMAGE'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 97; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = float(os.environ.get('EV', -.55)); sc.view_layers[0].use_pass_z = False; sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; sc.view_settings.exposure += dict(ceil=.55, stairs=.5, y_talk=-.05).get(env, 0); c, a = ENV[env]; E = c(a); E.env = env; return sc, co, E
def hero(E, t, smooth=(-.12, -.06, 0, .06, .12)): i = [E.T.ix[E.hero]]; return np.mean([E.T.at(max(0, t + d), i)[0][0] for d in smooth], 0) + getattr(E, 'off', 0)
def render(sc, co, E, view, sp, fn):
    [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]
    for d, fr in ((-.5, 2), (.5, 4)): t, c = view(d); E.key(t, fr); aim(co, c, fr)
    t, c = view(0); E.put(t, max(1e-5, sp))
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    co.data.clip_start = .03; co.data.clip_end = 6000; sc.frame_set(3); sc.render.filepath = fn + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.jpg', fn)
if __name__ == '__main__' and sys.argv[1] == 'test':
    out = 'out/nf/jt/'; os.makedirs(out, exist_ok=True); last = None
    for spec in sys.argv[2:]:
        env, t, e, g, fov = spec.split('/'); t = float(t); t0 = time.time()
        if env != last: sc, co, E = scene(env, 34, 3); last = env; print(env, 'built', round(time.time() - t0, 1), flush=True)
        H = hero(E, t); pr = lambda s: H + [float(x) for x in s[1:].split(',')] if s[0] == '+' else np.array([float(x) for x in s.split(',')]); t0 = time.time(); render(sc, co, E, lambda d: (t + d / 24, dict(eye=pr(e), tgt=pr(g), fov=float(fov))), 1 / 24, f'{out}{env}_{t:05.2f}_{abs(hash(spec))%1000:03d}.jpg'); print(env, t, round(time.time() - t0, 1), flush=True)
elif __name__ == '__main__':
    from jfilm import *; A = sys.argv; F = range(TOT) if A[1] == 'all' else [int(x) for x in A[1].split(',')]; pct = int(A[2]) if len(A) > 2 else 50; spp = int(A[3]) if len(A) > 3 else 2; only = A[4].split(',') if len(A) > 4 and A[4] else None; out = os.environ.get('OUT', 'out/jf') + '/'; os.makedirs(out, exist_ok=True); last = None; by = {}
    for f in F: by.setdefault(S[FR[f][0]]['env'], []).append(f)
    for env in (only or list(by)):
        for f in by.get(env, []):
            fn = f'{out}{f:05d}.jpg'; lk = fn + '.lock'; i, u, s, dur, first = FR[f]; q = S[i]
            if q.get('two') and not os.environ.get('ST') and (f - first) % 2 and f != first + dur - 1: continue   # slow shots: every second frame, the ones between are interpolated
            if os.path.exists(fn): continue
            try: os.close(os.open(lk, os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            t0 = time.time()
            if env != last: sc, co, E = scene(env, pct, spp); last = env
            E.clock = s
            def view(d, q=q, s=s, dur=dur): ss = max(0, s + d / FPS_); t = max(0, q['tf'](ss)); return t, q['cam'](min(1, max(0, ss * FPS_ / dur)), ss, hero(E, t))
            sp = max(1e-5, abs(q['tf'](s + .02) - q['tf'](max(0, s - .02))) / (.04 if s >= .02 else .02 + s) / FPS_); render(sc, co, E, view, sp, fn); os.remove(lk); print(f, env, round(time.time() - t0, 1), flush=True)
