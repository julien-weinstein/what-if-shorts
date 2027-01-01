"""Draws the frames of long-form #18.   blender-env python gpu/lzshoot.py WHICH PCT SPP     WHICH as in oxshoot.py: all | a-b | every15 | id,id@u,.. | plan=NAME   env OUT=folder, HELPER=n. Resumable."""
import sys, os, time, json; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_); os.environ.setdefault('OUT', 'out/lz/f')
import numpy as np, cv2, lzfilm as F; sys.modules['oxfilm'] = F; import oxshoot as X, oxlook as O; OUT = os.environ['OUT']; ME = os.environ.get('HELPER', '0')
def picks(w, L): return [q for a, b in json.load(open(f'long/loud/plan_{w[5:]}.json')).get(ME, []) for q in X.picks(f'{a}-{b}', L)] if w.startswith('plan=') else X.picks(w, L)
def called_off():      # helpers stop when their job no longer stands in stage.txt on main
    if ME == '0': return False
    import subprocess as P
    if P.run(['git', 'fetch', '-q', 'origin', 'main'], capture_output=True).returncode: return False
    r = P.run(['git', 'show', 'origin/main:long/loud/stage.txt'], capture_output=True, text=True); return r.returncode == 0 and f'draw {os.path.basename(OUT)} ' not in r.stdout
class Draw:
    def __init__(D, pct, spp): D.pct, D.spp, D.now, D.W, D.H = pct, spp, None, 1920 * pct // 100 // 2 * 2, 1080 * pct // 100 // 2 * 2
    def set(D, q):
        if q == D.now: return
        t0 = time.time(); D.now = q; D.S = None; a = (D.pct, D.spp)
        if q in ('normal', 'crowd', 'dead'): import lzhall as M; D.S = M.Hall(q, *a)
        elif q in ('knob', 'cups', 'lobby', 'wave'): import lzprops as M; D.S = M.SETS[dict(wave='air').get(q, q)](*a)
        elif q in ('roof', 'city'): import lzview as M; D.S = M.Out(q, *a)
        else: import lzspace as M; D.S = M
        print('built', q, round(time.time() - t0, 1), flush=True)
    def frame(D, s, k, out):
        u = k / max(1, s['n'] - 1); t = s['f0'] + s['rate'] * k; e, g, fov = F.cam(s, u); q, o = s['set'], s['o']; D.set(q); S = D.S; ex = F.opt(s, 'ex', u, 1.)
        if q in ('forty', 'isle', 'tsar', 'coast', 'dino', 'air', 'bare'): L = S.render(q, t, (e, g, fov), D.W, D.H)
        elif q == 'knob': L = S.draw(t, 1 / 30, e, g, fov, out, turn=o['turn'])
        elif q == 'wave': L = S.draw(t, 1 / 30, e, g, fov, out, amp=F.opt(s, 'amp', u), shock=min(1., F.opt(s, 'shock', u)))
        else: L = S.draw(t, s['rate'], e, g, fov, out)
        if s['set'] == 'city' and t > 10.6: y = (L @ np.float32([.2126, .7152, .0722])) * ex; ex = ex * max(.42, min(1., 1.1 / max(1e-3, float(np.percentile(y, 82)))) ** .85)      # the lens closes when the glowing air fills the picture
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
