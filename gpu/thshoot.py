"""Draws the frames of long-form #19.   blender-env python gpu/thshoot.py WHICH PCT SPP     WHICH as in oxshoot.py: all | a-b | every15 | id,id@u,.. | plan=NAME   env OUT=folder, HELPER=n. Resumable."""
import sys, os, time, json; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_); os.environ.setdefault('OUT', 'out/th/f')
import numpy as np, cv2, thfilm as F; sys.modules['oxfilm'] = F; import oxshoot as X, oxlook as O; OUT = os.environ['OUT']; ME = os.environ.get('HELPER', '0')
def picks(w, L): return [q for a, b in json.load(open(f'long/hammer/plan_{w[5:]}.json')).get(ME, []) for q in X.picks(f'{a}-{b}', L)] if w.startswith('plan=') else X.picks(w, L)
def called_off():      # helpers stop when their job no longer stands in stage.txt on main
    if ME == '0': return False
    import subprocess as P
    if P.run(['git', 'fetch', '-q', 'origin', 'main'], capture_output=True).returncode: return False
    r = P.run(['git', 'show', 'origin/main:long/hammer/stage.txt'], capture_output=True, text=True); return r.returncode == 0 and f'draw {os.path.basename(OUT)} ' not in r.stdout
SMALL = ('table', 'car', 'bridge', 'tower', 'street'); TOWN = ('star', 'throw', 'drop', 'iowa')
class Draw:
    def __init__(D, pct, spp): D.pct, D.spp, D.now, D.W, D.H = pct, spp, None, 1920 * pct // 100 // 2 * 2, 1080 * pct // 100 // 2 * 2
    def set(D, q):
        if q == D.now: return
        t0 = time.time(); D.now = q; D.S = None
        if q in SMALL: import thview as V; D.sc, D.co = V.begin(D.pct, D.spp); D.S = V.make(q)
        elif q in TOWN: import thtown as T; D.S = T.Out(q, D.pct, D.spp)
        else: import thearth as E; D.S = E
        print('built', q, round(time.time() - t0, 1), flush=True)
    def frame(D, s, k, out):
        u = k / max(1, s['n'] - 1); t = s['f0'] + s['rate'] * k; e, g, fov, rel = F.cam(s, u); q, o = s['set'], s['o']; D.set(q); S = D.S; ex = F.opt(s, 'ex', u, 1.); glow = F.opt(s, 'glow', u, 6.)
        if q in SMALL:
            import bpy; h = S.pose(t, s['rate'], glow); S.cam(D.co, ':'.join((','.join(map(str, e)), ','.join(map(str, g)), str(fov), '1' if rel else '0')), h, (S.at(t + s['rate'])[2] - S.at(t)[2])[2] if rel else None); D.sc.frame_set(1); D.sc.render.filepath = os.path.abspath(out + '.jpg'); D.sc.render.image_settings.quality = 94; bpy.ops.render.render(write_still=True); return
        if q in TOWN: L = S.draw(t, s['rate'], e, g, fov, out, rel=rel, glow=glow if 'glow' in o else None, hot=F.opt(s, 'hot', u))
        elif q == 'cut': L = S.cut(t, (e, g, fov), D.W, D.H, open_=min(1., max(0., (k / 30 - o['open'][0]) / (o['open'][1] - o['open'][0]))) if 'open' in o else 1.)
        else: L = S.bang(t, (e, g, fov), D.W, D.H)
        x = O.film(O.bloom(L * float(ex))); cv2.imwrite(out + '.jpg', (x[..., ::-1] * 255 + .5).clip(0, 255).astype('u1'), [1, 94]); os.path.exists(out + '.exr') and os.remove(out + '.exr')
if __name__ == '__main__':
    L = F.shots(); W = picks(sys.argv[1], L); os.makedirs(OUT, exist_ok=True); D = Draw(int(sys.argv[2]), int(sys.argv[3])); W.sort(key=lambda q: (q[0]['set'], q[0]['i0'], q[1])); n = 0; t0 = time.time(); Q = list(dict.fromkeys(s['set'] for s, _ in W)); one = os.environ.get('ONE')
    if len(Q) > 1 and not one:      # every set in its own process: Blender's materials don't survive a change of set
        import subprocess; r = [subprocess.run([sys.executable, *sys.argv], env={**os.environ, 'ONE': q}).returncode for q in Q]; print('FINISHED all' if not any(r) else 'FAILED'); sys.exit(any(r))
    W = [q for q in W if not one or q[0]['set'] == one]
    for s, k in W:
        p = f"{OUT}/{s['i0'] + k:05d}"
        if os.path.exists(p + '.jpg'): continue
        if n % 6 == 5 and called_off(): print('FINISHED early: job withdrawn', n); break
        t1 = time.time(); D.frame(s, k, p); n += 1; (n % 10 == 1 or len(W) < 90) and print(f"{s['id']} {k} frame {s['i0'] + k} took {time.time() - t1:.1f}, {(time.time() - t0) / n:.1f} s each, {n} done", flush=True)
    print('FINISHED', n)
