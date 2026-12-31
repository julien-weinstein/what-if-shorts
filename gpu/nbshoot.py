"""Draws the frames of long-form #16.   blender-env python gpu/nbshoot.py WHICH PCT SPP     WHICH: all | a-b | every15 | id,id@u,.. | plan=NAME (long/blast/plan_NAME.json, first and last frames for each helper)   env OUT=folder, HELPER=n. Resumable; frames that exist are skipped."""
import sys, os, time, json; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender']; os.chdir(R_); os.makedirs('out/tt', exist_ok=True)
import numpy as np, cv2, nbfilm as F, t2shoot as T; OUT = os.environ.get('OUT', 'out/nb/f')
def who():      # which helper this machine is: from the name of the branch it sends its frames to
    if 'HELPER' in os.environ: return os.environ['HELPER']
    import subprocess; b = subprocess.run(['git', '-C', '/home/user/nb-push', 'symbolic-ref', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip(); return b.split('-')[-1] if 'nb-frames-' in b else '0'
def picks(w, L):
    A = [(s, k) for s in L for k in range(s['n'])]; g = lambda a, b: [(s, k) for s, k in A if a <= s['i0'] + k <= b]
    if w == 'all': return A
    if w.startswith('plan='): return [q for a, b in json.load(open(f'long/blast/plan_{w[5:]}.json')).get(who(), []) for q in g(a, b)]
    if w.startswith('every'): e = int(w[5:]); return [(s, k) for s, k in A if (s['i0'] + k) % e == 0]
    if w[0].isdigit(): return g(*map(int, w.split('-')))
    o = []
    for q in w.split(','): i, *u = q.split('@'); M = [s for s in L if s['id'] == i or s['scene'] == i]; o += [(s, int(float(v) * (s['n'] - 1))) for s in M for v in (u or [])] or [(s, k) for s in M for k in range(s['n'])]
    return o
def called_off():      # helpers stop when their job no longer stands in long/blast/stage.txt on main
    if who() == '0': return False
    import subprocess as P
    if P.run(['git', 'fetch', '-q', 'origin', 'main'], capture_output=True).returncode: return False
    t = P.run(['git', 'show', 'FETCH_HEAD:long/blast/stage.txt'], capture_output=True, text=True).stdout; return bool(t) and not any(l.startswith(os.path.basename(OUT) + ' ') and who() in l.split()[-1].split(',') for l in t.splitlines())
class Draw(T.Draw):
    def set(D, q):
        if D.now == q: return
        t0 = time.time(); D.now = q
        if q == 'globe': import nbglobe as G; D.G = G
        elif q == 'air': import nbair as A; D.A = A
        elif q in ('eve', 'tun', 'jet', 'sr', 'ny'): import nbsky as K; D.P = K.MAKE[q](D.pct, D.spp); D.sc = D.P.sc
        else: import nbview as V; D.P = V.Place(q, D.pct, D.spp); D.sc = D.P.sc; [D.P.town and D.P.town.clear(*F.cam(s, .5)[:2], 30 if q != 'lev' else 9) for s in F.shots() if s['set'] == q]
        print('built', q, round(time.time() - t0, 1), flush=True)
    def blender(D, out):      # picture and distances from one rendering
        import bpy, OpenEXR; sc, r = D.sc, D.sc.render; im = r.image_settings; sc.view_layers[0].use_pass_z = True; o_ = (im.media_type, im.file_format, im.quality); r.resolution_percentage = 100; r.resolution_x, r.resolution_y = D.W, D.H
        im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; r.filepath = os.path.abspath(out + '.tmp.exr'); bpy.ops.render.render(write_still=True); im.media_type, im.file_format, im.quality = o_
        bpy.data.images['Render Result'].save_render(os.path.abspath(out + '.b.jpg'), scene=sc); z = next(p.pixels for p in [p for q_ in OpenEXR.File(out + '.tmp.exr').parts for n, p in q_.channels.items() if 'Depth' in n]); a = cv2.imread(out + '.b.jpg')[..., ::-1]; os.remove(out + '.tmp.exr'); os.remove(out + '.b.jpg'); return (a.astype('f4') / 255) ** 2.2, np.asarray(z, 'f4')
    def frame(D, s, k, out):
        u = k / max(1, s['n'] - 1); t = s['f0'] + s['rate'] * k; e, g, fov = F.cam(s, u); q, o = s['set'], s['o']; D.set(q)
        while t > dict(giz=3.4, dxb=1.95, per=1.65).get(q, 1e9) and not os.path.exists(f'out/nb/c_{q}.long'): print('waiting for the longer simulation', flush=True); time.sleep(30)
        if q == 'globe': im = D.G.render(t, (tuple(e), tuple(g), fov), D.W, D.H, s['rate'] * 30); return D.save(im, out)
        if q == 'air': L, _, _ = D.A.render(1, t, (e, g, fov), D.W, D.H, sun=(.78, .14, .46), real=o.get('real', 0)); return D.save(D.A.film(L), out, lin=False)
        w = dict(gap=o['gap'] + .3 * t) if q == 'sr' else o.get('wall', {}); return D.save(D.P.draw(t + F.late(q), s['rate'], e, g, fov, lambda: D.blender(out), **w), out)
if __name__ == '__main__':
    L = F.shots(); W = picks(sys.argv[1], L); os.makedirs(OUT, exist_ok=True); D = Draw(int(sys.argv[2]), int(sys.argv[3])); W.sort(key=lambda q: 0) if ',' in sys.argv[1] else W.sort(key=lambda q: (q[0]['set'], q[0]['i0'], q[1])); n = 0; t0 = time.time()
    for s, k in W:
        p = f"{OUT}/{s['i0'] + k:05d}"
        if os.path.exists(p + '.jpg') or any(os.path.exists(f"out/nb/{q}/{s['i0'] + k:05d}.jpg") for q in (('rd', 'rf') if os.path.basename(OUT) == 'rg' else ())): continue
        if n % 6 == 5 and called_off(): print('FINISHED early: job withdrawn', n); break
        D.frame(s, k, p); n += 1; (n % 10 == 1 or len(W) < 60) and print(f"{s['id']} {k} frame {s['i0'] + k}  {(time.time() - t0) / n:.1f} s each, {n} done", flush=True)
    print('FINISHED', n)
