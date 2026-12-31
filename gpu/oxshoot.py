"""Draws the frames of long-form #17.   blender-env python gpu/oxshoot.py WHICH PCT SPP     WHICH: all | a-b | every15 | id,id@u,.. | plan=NAME (long/oxygen/plan_NAME.json: first and last frames for each helper)   env OUT=folder, HELPER=n. Resumable."""
import sys, os, time, json; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_)
import numpy as np, cv2, oxfilm as F; OUT = os.environ.get('OUT', 'out/ox/f'); ME = os.environ.get('HELPER', '0')
def picks(w, L):
    A = [(s, k) for s in L for k in range(s['n'])]; g = lambda a, b: [(s, k) for s, k in A if a <= s['i0'] + k <= b]
    if w == 'all': return A
    if w.startswith('plan='): return [q for a, b in json.load(open(f'long/oxygen/plan_{w[5:]}.json')).get(ME, []) for q in g(a, b)]
    if w.startswith("thin="): i, e = w[5:].split("/"); return [q for a, b in json.load(open(f"long/oxygen/plan_{i}.json")).get(ME, []) for q in g(a, b) if (q[0]["i0"] + q[1]) % int(e) == 0]
    if w.startswith('every'): e = int(w[5:]); return [(s, k) for s, k in A if (s['i0'] + k) % e == 0]
    if w[0].isdigit(): return g(*map(int, w.split('-')))
    o = []
    for q in w.split(','): i, *u = q.split('@'); M = [s for s in L if s['id'] == i or s['scene'] == i or s['set'] == i]; o += [(s, int(float(v) * (s['n'] - 1))) for s in M for v in u] or [(s, k) for s in M for k in range(s['n'])]
    return o
def called_off():      # helpers stop when their job no longer stands in stage.txt on main
    if ME == '0': return False
    import subprocess as P
    if P.run(['git', 'fetch', '-q', 'origin', 'main'], capture_output=True).returncode: return False
    r = P.run(['git', 'show', 'origin/main:long/oxygen/stage.txt'], capture_output=True, text=True); return r.returncode == 0 and f'draw {os.path.basename(OUT)} ' not in r.stdout
class Draw:
    def __init__(D, pct, spp): D.pct, D.spp, D.now, D.W, D.H = pct, spp, None, 1920 * pct // 100 // 2 * 2, 1080 * pct // 100 // 2 * 2
    def set(D, q):
        if q == D.now: return
        t0 = time.time(); D.now = q; D.S = None; a = (D.pct, D.spp)
        if q[0] == 'g' and q != 'glass': import oxglobe as G; D.S = G
        elif q == 'air': import oxair as A; D.S = A
        elif q == 'atom': import oxmore as M; D.S = M.Nucleus(*a)
        elif q == 'peak': import oxmore as M; D.S = M.Peak(*a)
        elif q == 'pool': import oxprops as P; D.S = P.Pool(*a)
        elif q == 'tower': import oxprops as P; D.S = P.Tower(*a)
        elif q in ('kitchen', 'house'): import oxsets as O; D.S = (O.Room if q == 'kitchen' else O.House)(*a)
        else: import oxout as T; D.S = T.Out(q, *a)
        print('built', q, round(time.time() - t0, 1), flush=True)
    def fire(D, q, t):      # indoor and house fires are played frame by frame
        import oxlook as O; d = 'out/ox/' + q; n = len([x for x in os.listdir(d) if x[0].isdigit()]); return O.load(f'{d}/{min(n - 1, max(0, round(t * 30))):04d}.npz') if t >= 0 else None
    def frame(D, s, k, out):
        import oxlook as O; u = k / max(1, s['n'] - 1); t = s['f0'] + s['rate'] * k; e, g, fov = F.cam(s, u); q, o = s['set'], s['o']; D.set(q); S = D.S; gl = F.opt(s, 'g', u, 0.); ex = F.opt(s, 'ex', u, 1.)
        if q[0] == 'g' and q != 'glass': kd = q[1:]; fr = max(0., t) ** .8 * 330 * o['front'] if o.get('front') and t > 0 else 0.; L = S.render(kd, t, (e, g, fov), D.W, D.H, glow=float(gl), front=float(fr), heat=1.2 * float(np.exp(-max(0, t) / 2.5)), clear=float(o.get('clear', .8)) * min(1., float(gl)), fire=t >= 0)
        elif q == 'air': L = S.render(t, (e, g, fov), D.W, D.H)
        elif q == 'atom': L = S.draw(t, e, g, fov, out, back=o.get('back', False))
        elif q == 'peak' or q == 'pool' or q == 'tower': L = S.draw(t, gl, e, g, fov, out)
        elif q == 'kitchen': L = S.draw(D.fire(q, t), e, g, fov, out, glow=float(gl) ** 2 * 3000)
        elif q == 'house': L = S.draw(D.fire(q, t), e, g, fov, out)
        else: L = S.draw(t, s['rate'], e, g, fov, out, glow=float(gl))
        x = O.film(O.bloom(L * float(ex))); cv2.imwrite(out + '.jpg', (x[..., ::-1] * 255 + .5).clip(0, 255).astype('u1'), [1, 94])
if __name__ == '__main__':
    L = F.shots(); W = picks(sys.argv[1], L); os.makedirs(OUT, exist_ok=True); D = Draw(int(sys.argv[2]), int(sys.argv[3])); W.sort(key=lambda q: (q[0]['set'], q[0]['i0'], q[1])); n = 0; t0 = time.time()
    for s, k in W:
        p = f"{OUT}/{s['i0'] + k:05d}"
        if os.path.exists(p + '.jpg') or (s['set'] == 'air' and not os.path.exists('out/mw/earth4k.jpg')): continue
        if n % 6 == 5 and called_off(): print('FINISHED early: job withdrawn', n); break
        t1 = time.time(); D.frame(s, k, p); n += 1; (n % 10 == 1 or len(W) < 90) and print(f"{s['id']} {k} frame {s['i0'] + k} took {time.time() - t1:.1f}, {(time.time() - t0) / n:.1f} s each, {n} done", flush=True)
    print('FINISHED', n)
