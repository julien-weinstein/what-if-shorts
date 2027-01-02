"""Draws the frames of long-form #20.   blender-env python gpu/sbshoot.py WHICH PCT SPP     WHICH: all | a-b | every15 | id,id@u,.. | plan=NAME   env OUT=folder, HELPER=n. Resumable."""
import sys, os, time, json; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_); os.environ.setdefault('OUT', 'out/sb/f')
import numpy as np, cv2, sbfilm as F; sys.modules['oxfilm'] = F; import oxshoot as X, oxlook as O; OUT = os.environ['OUT']; ME = os.environ.get('HELPER', '0')
def picks(w, L): return [q for a, b in json.load(open(f'long/saber/plan_{w[5:]}.json')).get(ME, []) for q in X.picks(f'{a}-{b}', L)] if w.startswith('plan=') else X.picks(w, L)
def called_off():      # helpers stop when their job no longer stands in stage.txt on main
    if ME == '0': return False
    import subprocess as P
    if P.run(['git', 'fetch', '-q', 'origin', 'main'], capture_output=True).returncode: return False
    r = P.run(['git', 'show', 'origin/main:long/saber/stage.txt'], capture_output=True, text=True); return r.returncode == 0 and f'draw {os.path.basename(OUT)} ' not in r.stdout
def group(q): return q.split(':')[0]
class Draw:
    def __init__(D, pct, spp): D.pct, D.spp, D.now, D.W, D.H = pct, spp, None, 1920 * pct // 100 // 2 * 2, 1080 * pct // 100 // 2 * 2
    def set(D, q):
        if q == D.now: return
        t0 = time.time(); D.now = q; D.S = None; a = (D.pct, D.spp)
        if q in ('fruit', 'knight', 'car', 'street'): import sbrigs; D.S = sbrigs.Small(q, *a)
        elif q in ('room', 'ship', 'site', 'power'): import sbview; D.S = sbview.Small(q, *a)
        elif q == 'wood': import sbforest; D.S = sbforest.Forest(*a)
        elif q == 'hk': import sbcity; D.S = sbcity.City(*a, 'hk')
        elif q == 'fuji': import sbmount; D.S = sbmount.Mount(*a)
        elif q == 'iss': import sbiss; D.S = sbiss.Iss(*a)
        elif q == 'slam': import sbslam; D.S = sbslam.Slam(*a)
        elif q == 'jam': import sbjam; D.S = sbjam.Jam(*a)
        elif q == 'port': import sbport; D.S = sbport.Port(*a)
        elif q == 'fair': import sbfair; D.S = sbfair.Fair(*a)
        elif q in ('canyon', 'alps', 'florida'): import sbland; D.S = sbland.K[q]()
        elif q in ('sats', 'mars'): import sbmore; D.S = sbmore
        elif q == 'italy': import sbitaly; D.S = sbitaly
        else: import sbplanet; D.S = sbplanet
        print('built', q, round(time.time() - t0, 1), flush=True)
    def frame(D, s, k, out):
        u = k / max(1, s['n'] - 1); dt = s['rate']; t = s['f0'] + dt * k; e, g, fov, _ = F.cam(s, u); q, kind = (s['set'].split(':') + [''])[:2]; o = s['o']; D.set(q); S = D.S; ex = F.opt(s, 'ex', u, 1.); on = o.get('on', 1)
        if q == 'italy': L = S.render(t, (e, g, fov), D.W, D.H, dt=dt)
        elif q in ('canyon', 'alps', 'florida'): L = S.render(t, (e, g, fov), D.W, D.H, on=on > 0, dt=dt)
        elif q in ('sats', 'mars'): L = S.render(q, t, (e, g, fov), D.W, D.H, dt=dt)
        elif q == 'earth': L = S.render(kind, t, (e, g, fov), D.W, D.H, dt=dt)
        elif q == 'iss': L = S.draw((kind, t), 1 / 30, e, g, fov, out)
        else: L = S.draw(t, dt, e, g, fov, out, on=on)
        x = O.film(O.bloom(L.astype('f4') * float(ex))); cv2.imwrite(out + '.jpg', (x[..., ::-1] * 255 + .5).clip(0, 255).astype('u1'), [1, 94]); os.path.exists(out + '.exr') and os.remove(out + '.exr')
if __name__ == '__main__':
    L = F.shots(); W = picks(sys.argv[1], L); os.makedirs(OUT, exist_ok=True); D = Draw(int(sys.argv[2]), int(sys.argv[3])); W.sort(key=lambda q: (group(q[0]['set']), q[0]['i0'], q[1])); n = 0; t0 = time.time(); Q = list(dict.fromkeys(group(s['set']) for s, _ in W)); one = os.environ.get('ONE')
    if len(Q) > 1 and not one:      # every set in its own process: Blender's materials don't survive a change of set
        import subprocess; r = [subprocess.run([sys.executable, *sys.argv], env={**os.environ, 'ONE': q}).returncode for q in Q]; print('FINISHED all' if not any(r) else f'FAILED {dict(zip(Q, r))}'); sys.exit(any(r))
    W = [q for q in W if not one or group(q[0]['set']) == one]
    for s, k in W:
        p = f"{OUT}/{s['id']}-{k:04d}" if os.environ.get('NAMED') else f"{OUT}/{s['i0'] + k:05d}"
        if os.path.exists(p + '.jpg'): continue
        if n % 6 == 5 and called_off(): print('FINISHED early: job withdrawn', n); break
        t1 = time.time(); D.frame(s, k, p); n += 1; (n % 10 == 1 or len(W) < 90) and print(f"{s['id']} {k} frame {s['i0'] + k} took {time.time() - t1:.1f}, {(time.time() - t0) / n:.1f} s each, {n} done", flush=True)
    print('FINISHED', n)
