# Renders the vertical frames.   python vshoot.py FRAMES|all pct spp
import jshoot; from jshoot import *; from vfilm import *
A = sys.argv; F = NEED if A[1] == 'all' else [int(x) for x in A[1].split(',')]; pct, spp = int(A[2]), int(A[3]); out = os.environ.get('OUT', 'out/jv') + '/'; os.makedirs(out, exist_ok=True); last = None; by = {}
for f in F: by.setdefault(S[FR[f][0]]['env'], []).append(f)
for env in by:
    for f in by[env]:
        fn = f'{out}{f:05d}.jpg'; lk = fn + '.lock'; i, u, s, dur, first = FR[f]; q = S[i]
        if A[1] == 'all' and q['two'] and (f - first) % 2 and f not in EDGE and f != first + dur - 1: continue
        if os.path.exists(fn): continue
        try: os.close(os.open(lk, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        t0 = time.time()
        if env != last: sc, co, E = scene(env, pct, spp); last = env; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
        E.clock = s
        def view(d, q=q, s=s, dur=dur): ss = max(0, s + d / FPS_); t = max(0, q['tf'](ss)); return t, q['cam'](min(1, max(0, ss * FPS_ / dur)), ss, hero(E, t))
        sp = max(1e-5, abs(q['tf'](s + .02) - q['tf'](max(0, s - .02))) / (.04 if s >= .02 else .02 + s) / FPS_); render(sc, co, E, view, sp, fn); os.remove(lk); print(f, env, round(time.time() - t0, 1), flush=True)
