"""Draws the frames of long-form #15.   blender-env python gpu/t2shoot.py WHICH PCT SPP [JOB/JOBS]     WHICH: all | a-b | every15 | id,id@u,..   env OUT=folder. Resumable; frames that exist are skipped.
Trains and cities are drawn by Blender, then dust, fire and the far-off fireball are laid in at their distance (gpu/kview.py); views from the air are drawn by gpu/t2air.py."""
import sys, os, math, time, json; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/train']; os.chdir(R_)
import numpy as np, cv2; import t2film as F; from tween import between; OUT = os.environ.get('OUT', 'out/tt/f'); PL = json.load(open(H_ + '/t2places.json')); SUN_T = dict()
def share(P, S):
    o = []
    for q in S.split(','): a, _, b = q.partition(':'); i, m = [int(v) for v in b.split('/')] if b else (0, 1); X = [p for p in P if p[0]['set'] == a or a == 'air' and (p[0]['set'] == 'map' or p[0]['set'][0] == 'z')]; o += X[len(X) * i // m:len(X) * (i + 1) // m]
    return o
key = lambda q: (q[0]['set'] + q[0]['o'].get('day', ''), q[0]['i0'], q[1])
def picks(w, L):
    if w.startswith('tail='):      # tail=.35:5-9@0-4   the last 35 % of what helpers 5-9 draw, shared by helpers 1-4 and the main machine (0)
        f, r = w[5:].split(':'); r, m = r.split('@'); a, b = map(int, m.split('-')); c, d = map(int, r.split('-')); T = {int(l.split()[0]): l.split('|')[-1].strip().replace(' ', '') for l in open('long/two-trains/share.txt')}; me = next((k for k, v in T.items() if v == os.environ.get('SETS')), 0); os.environ['SETS'] = ''; A = sorted([(s, k) for s in L for k in range(s['n'])], key=key); X = []
        for h in range(c, d + 1): Y = sorted(share(A, T[h]), key=key); X += Y[int(len(Y) * (1 - float(f))):]
        return X[len(X) * (me - a) // (b - a + 1):len(X) * (me - a + 1) // (b - a + 1)] if a <= me <= b else []
    if w == 'all': return [(s, k) for s in L for k in range(s['n'])]
    if w.startswith('sets='):      # a job shared by all helpers whatever their own sets are: sets=air:FIRST-LAST helper numbers
        import subprocess; q, _, r = w[5:].partition('@'); a, b = map(int, r.split('-')); me = next((int(l.split()[0]) for l in open('long/two-trains/share.txt') if l.split('|')[-1].strip().replace(' ', '') == os.environ.get('SETS')), 0); os.environ['SETS'] = ''; X = [(s, k) for s in L for k in range(s['n']) if s['set'] in q.split('+') or q == 'air' and (s['set'] == 'map' or s['set'][0] == 'z')]
        if (q[0] == 'z' or q == 'air') and not os.path.exists('out/tt/map/air.json'): subprocess.run(['bash', 'long/two-trains/simget.sh', 'airmap'])
        return X[len(X) * (me - a) // (b - a + 1):len(X) * (me - a + 1) // (b - a + 1)] if a <= me <= b else []
    if w == 'trains': return [(s, k) for s in L for k in range(s['n']) if s['set'][0] == 't' or s['set'] == 'sky']
    if w.startswith('every'): e = int(w[5:]); return [(s, k) for s in L for k in range(s['n']) if (s['i0'] + k) % e == 0]
    if w[0].isdigit(): a, b = map(int, w.split('-')); return [(s, k) for s in L for k in range(s['n']) if a <= s['i0'] + k <= b]
    o = []
    for q in w.split(','): i, *u = q.split('@'); s = next(s for s in L if s['id'] == i); o += [(s, int(float(u[0]) * (s['n'] - 1)))] if u else [(s, k) for k in range(s['n'])]
    return o
def lay(pic, dep, eye, tgt, fov, fn, **k):      # a gas simulation over a linear picture
    import kview as KV; H, W = pic.shape[:2]
    if 'd0' not in np.load(fn).files: return np.zeros((H, W, 3), 'f4'), np.zeros((H, W), 'f4'), np.ones((H, W), 'f4')      # nothing burns yet
    vf = math.degrees(2 * math.atan(math.tan(math.radians(fov) / 2) * H / W)); kap, gain = k.pop('kap', .5), k.pop('gain', 1.6); return KV.view(fn, eye, tgt, vf, W, H, kap, dep=dep, gain=gain, **k)
def merge(L, f, a, cs, glow=1.):
    import fireview as FV; H, W = L.shape[:2]; a = cv2.GaussianBlur(np.clip(a, 0, 1), (0, 0), .7)[..., None]; f = cv2.GaussianBlur(f, (0, 0), .7); s = W / 1920; hot = cv2.resize(np.minimum(np.maximum(f - .6, 0), 2.5), (W // 4, H // 4), interpolation=cv2.INTER_AREA); g = cv2.resize(cv2.GaussianBlur(hot, (0, 0), 5 * s) * .06 + cv2.GaussianBlur(hot, (0, 0), 34 * s) * .06, (W, H)) * glow; X = FV.film(f); sh = 1 if cs is None else .45 + .55 * cs[..., None]; return L * sh * (1 - a) + X + g * np.float32([1, .72, .45]) * (1 - .6 * np.minimum(X, 1))
class Draw:
    def __init__(D, pct, spp): D.pct, D.spp, D.now = pct, spp, None; D.W, D.H = 1920 * pct // 100 // 2 * 2, 1080 * pct // 100 // 2 * 2
    def save(D, L, out, lin=True): im = np.clip(L, 0, 1) ** (1 / 2.2) if lin else L; im = cv2.resize(im.astype('f4'), (D.W, D.H)) if im.shape[1] != D.W else im; cv2.imwrite(out + '.tmp.jpg', (np.clip(im, 0, 1)[..., ::-1] * 255 + .5).astype('u1'), [1, 95]); os.replace(out + '.tmp.jpg', out + '.jpg')
    def set(D, key, s):
        if D.now == key: return
        import bpy; D.now = key; D.L_ = []; k = s['set']; t0 = time.time()
        if k[0] == 't' or k == 'sky':
            import t2view as T; D.sc, D.co = T.begin(D.pct, D.spp); T.setting(s['o']['day']); D.T = T; D.w = T.Wreck(k[1:]) if k != 'sky' else None; k == 'sky' and T.tracks(-290, 290)
        else:
            import subprocess; os.path.isdir('out/tt/' + k) or subprocess.run(['bash', 'long/two-trains/simget.sh', k])
            import t2cview as C; n = dict(c='cle', h='chi', n='nyc').get(k[0], k) if k not in ('farm', 'orw', 'sub') else k; D.sc, D.co = C.begin(D.pct, D.spp); C.sky(*s['o'].get('sky', (33, 235 if n in ('cle', 'sub') else 215)), .09, turb=1.4); D.w = C.City(n, k); C.haze(14000., (.60, .66, .74), .8); D.C = C
            z = np.load(f'out/tt/{k}/city.npz'); 'near' in s['o'] and C.near(*s['o']['near']); [D.w.clear(*F.cam(q, .5)[:2], 34) for q in F.shots() if q['set'] == k and n in ('farm', 'orw', 'sub')]; D.at = np.array(PL[dict(cle='cleveland', orw='orwell', sub='cleveland').get(n, n)] if n != 'farm' else [0., 0.])      # km from the crash
        if k[0] == 't' and not os.path.isdir(f'out/tt/gas{k[1:]}'): import subprocess; subprocess.run(['bash', 'long/two-trains/simget.sh', 'gas' + k[1:]])      # helpers fetch the fire here
        print('built', key, round(time.time() - t0, 1), flush=True)
    def blender(D, out):      # picture and distances
        import bpy, OpenEXR; sc, r = D.sc, D.sc.render; r.filepath = os.path.abspath(out + '.b.jpg'); r.resolution_percentage = 100; r.resolution_x, r.resolution_y = D.W, D.H; bpy.ops.render.render(write_still=True); c = (r.use_motion_blur, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.use_adaptive_sampling); im = r.image_settings; o_ = (im.media_type, im.file_format, im.quality); v = [o for o in bpy.data.objects if o.type == 'VOLUME' and not o.hide_render]; [setattr(o, 'hide_render', True) for o in v]; sc.view_layers[0].use_pass_z = True; r.use_motion_blur = False; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.use_adaptive_sampling = False; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; r.filepath = os.path.abspath(out + '.tmp.exr'); bpy.ops.render.render(write_still=True)
        r.use_motion_blur, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.use_adaptive_sampling = c; im.media_type, im.file_format, im.quality = o_; sc.view_layers[0].use_pass_z = False; [setattr(o, 'hide_render', False) for o in v]; z = next(p.pixels for p in [p for q_ in OpenEXR.File(out + '.tmp.exr').parts for n, p in q_.channels.items() if 'Depth' in n]); a = cv2.imread(out + '.b.jpg')[..., ::-1]; os.remove(out + '.tmp.exr'); os.remove(out + '.b.jpg'); return (a.astype('f4') / 255) ** 2.2, np.asarray(z, 'f4')
    def frame(D, s, k, out):
        u = k / max(1, s['n'] - 1); f = s['f0'] + s['rate'] * k; e, g, fov = F.cam(s, u); q, o = s['set'], s['o']
        if o.get('rel'): f *= F.unit(s)[1]
        if q[0] == 'z' or q == 'map': return D.air(s, f, (e, g, fov), out)
        import fireview as FV; D.set(q + o.get('day', ''), s)
        if q[0] == 't' or q == 'sky':
            fn = f"out/tt/gas{q[1:]}/{int(max(0, min(f, 9999))):04d}.npz"
            if q != 'sky': D.w.frame(f, min(s['rate'], 1.2)); n = len(os.listdir(os.path.dirname(fn))) if os.path.isdir(os.path.dirname(fn)) else 0; fn = os.path.dirname(fn) + f'/{int(max(0, min(f, n - 1))):04d}.npz'; D.lamps(fn if n and f > 0 else None)
            D.T.camera(D.co, e, g, fov); D.sc.frame_set(3); L, z = D.blender(out)
            if q == 'sky': return D.save(D.redsky(L, z, e, g, fov, k), out)
            if n and f > 0: sd = D.T.LOOK[o['day']]['sun']; az = math.radians(sd[1]); el = math.radians(sd[0]); c, a, cs = between(lambda j: lay(L, np.minimum(z, 5e4), e, g, fov, f'{os.path.dirname(fn)}/{j:04d}.npz', kap=.55, gain=1.7, sund=D.sund(), sun=(1.5, 1.35, 1.15) if sd[0] > 10 else (1.5, .85, .45), sky=(.22, .27, .35), L=9., aT=.2, aS=.5), f, n); L = merge(L, c, a, cs)
            return D.save(L, out)
        C = D.C; t = o.get('t0', 1.) + (k * o['tr'] if 'tr' in o else f / 30); D.w.frame(max(f, 0.), max(.5, s['rate'])); o.get('glass') and D.w.glass(f); C.look(D.co, e, g, fov); D.sc.frame_set(1); L, z = D.blender(out); z = z / C.U / 1e3; z[z > 40] = 1e5      # km
        import t2air as A; cr = A.Crash(o.get('crash', s['crash'] or 19)); k_ = cr.Rf / 10; BM, DT = A.boom(cr.i); n = len(os.listdir(BM)) if os.path.isdir(BM) else 0
        if n:
            c_ = np.r_[D.at, 0.]; E, G = c_ + np.array(e) / 1e3, c_ + np.array(g) / 1e3; dk = np.linalg.norm(E); w = t / math.sqrt(k_ * 1e3); c, a, _ = between(lambda j: lay(L, np.minimum(z / k_, 1e6).astype('f4'), E / k_, G / k_, fov, f'{BM}/{j:04d}.npz', kap=.9, gain=1.1 * (1 + 2.0 * math.exp(-w * 2.2)), sund=A.SUN, sun=(2.1, 1.85, 1.55), sky=(.30, .34, .42), alb=.22 + .22 * min(1., w / 5), L=16., aT=.2, aS=.5, e0=.03), w / DT, n); T = math.exp(-dk / 160.); hz = np.float32([.50, .56, .64]); L = merge(L, c * T + hz * (1 - T) * a[..., None] * .8, a, None, .8)
        D.save(L, out)
    def sund(D):      # towards the sun, read from the scene
        import bpy
        for o in bpy.data.objects:
            if o.type == 'LIGHT' and o.data.type == 'SUN': m = np.array(o.matrix_world)[:3, 2]; return m / np.linalg.norm(m)
        return np.array([-.4, -.5, .7])
    def lamps(D, fn):      # the fire lights the wreck
        import bpy; [bpy.data.objects.remove(o) for o in getattr(D, 'L_', [])]; D.L_ = []
        if not fn: return
        import fireview as FV; z = np.load(fn); T, so, h, lo = z['T'], z['so'], float(z['h']), z['lo']; n = 4; q = tuple(slice(0, a // n * n) for a in T.shape)
        if min(T.shape) < 8: return
        E = np.interp(T[q].astype('f4'), FV._T, FV.BB[:, 0]) * np.minimum(1, so[q].astype('f4') * h * .5); E = E.reshape(T.shape[0] // n, n, T.shape[1] // n, n, T.shape[2] // n, n).sum((1, 3, 5)); i = np.argwhere(E > .02 * E.max()); w = E[tuple(i.T)]
        if E.max() < .2: return
        X = lo + (i + .5) * n * h; r = np.random.default_rng(0); m = min(8, len(X)); c = X[r.choice(len(X), m, False, w / w.sum())]
        for _ in range(10): a = ((X[:, None] - c[None]) ** 2).sum(-1).argmin(1); S = np.bincount(a, w, m); c = np.stack([np.bincount(a, w * X[:, j], m) for j in range(3)], 1) / np.maximum(S, 1e-9)[:, None]
        for j in range(m):
            if S[j] <= 0: continue
            d = bpy.data.lights.new('fire', 'POINT'); d.color = (1., .42, .12); d.shadow_soft_size = 2.5; d.energy = 9. * float(S[j] * h ** 3 / 2.5); ob = bpy.data.objects.new('fire', d); D.sc.collection.objects.link(ob); ob.location = c[j] + [0, 0, 1.]; ob.visible_camera = False; D.L_.append(ob)
    def redsky(D, L, z, e, g, fov, k):      # thrown rock falling back through the air all over the world: the sky glows and streaks
        import t2air as A; W, H = D.W, D.H; e, g = np.array(e), np.array(g); Fw, X, Y = A.basis(e, g); q = math.tan(math.radians(fov) / 2); sky = cv2.GaussianBlur((z > 3000).astype('f4'), (0, 0), .8)[..., None]; u = min(1., .35 + k / 90); y, x = np.mgrid[0:H, 0:W]; el = np.clip(((1 - 2 * (y + .5) / H) * q * H / W + Fw[2]), 0, 1)[..., None]; col = (np.float32([1.0, .20, .035]) * (1 - el) + np.float32([.55, .075, .02]) * el) * u; r = np.random.default_rng(5); ln = np.zeros((H, W, 3), 'f4'); sc = W / 1920
        for j in range(1100):      # each one: a moment, a place on the sky, one common heading
            t = (k / 30 - r.uniform(-.8, 3.4)) / r.uniform(.5, 1.3); az, h0, b = r.uniform(-.85, .85), r.uniform(.05, 1.0), r.uniform(.3, 1.)
            if not 0 < t < 1: continue
            p = lambda s_: (W / 2 + (math.tan(az) * (.9 + .5 * s_) + .10 * s_) / q * W / 2, H / 2 - (h0 * (1.15 - .55 * s_) + .02 - Fw[2]) / q * W / 2); a, c = p(t), p(max(0, t - .13)); m = math.sin(math.pi * t) * b; [cv2.line(ln, tuple(int(v * 16) for v in (c[0] + (a[0] - c[0]) * i / 5, c[1] + (a[1] - c[1]) * i / 5)), tuple(int(v * 16) for v in (c[0] + (a[0] - c[0]) * (i + 1) / 5, c[1] + (a[1] - c[1]) * (i + 1) / 5)), tuple(v * m * ((i + 1) / 5) ** 2.2 * 1.6 for v in (1., .60, .28)), 1, cv2.LINE_AA, 4) for i in range(5)]
        ln = ln + cv2.GaussianBlur(ln, (0, 0), 7 * sc) * 1.3; gr = L * (np.float32([1.5, .42, .20]) * u + (1 - u)); n = L.mean(-1, keepdims=True); return gr * (1 - sky) + sky * (col * (.75 + .9 * n) + ln)
    def air(D, s, f, c, out):
        import t2air as A; o = s['o']; p = {k: o[k] for k in ('dust', 'cloud', 'night', 'sun') if k in o}
        if s['set'] == 'map': im, d, _ = A.render(25, 9e4, c, D.W, D.H, dust=0., cloud=False, white=0., glow=.15) if o.get('hole') else A.render(8, -1, c, D.W, D.H)
        else:
            if o.get('rain'): p['rain'] = f * 7.
            if o.get('clean'): p['glow'] = 1.6
            im, d, _ = A.render(int(s['set'][1:]), f, c, D.W, D.H, **p)
        D.save(A.film(im), out, False)
if __name__ == '__main__':
    pct, spp = int(sys.argv[2]), int(sys.argv[3]); job = [int(v) for v in sys.argv[4].split('/')] if len(sys.argv) > 4 else [0, 1]; P = picks(sys.argv[1], F.shots()); os.makedirs(OUT, exist_ok=True); D = Draw(pct, spp); P.sort(key=key); P = P[len(P) * job[0] // job[1]:len(P) * (job[0] + 1) // job[1]]; n, t0 = 0, time.time()
    for s, k in P:
        out = f"{OUT}/{s['i0'] + k:05d}"
        if os.path.exists(out + '.jpg'): continue
        t1 = time.time(); D.frame(s, k, out); n += 1; (n % 10 == 1 or len(P) < 20) and print(s['id'], s['i0'] + k, '%.1f s' % (time.time() - t1), n, 'of', len(P), flush=True)
    print('DONE', n, round(time.time() - t0), 's')
