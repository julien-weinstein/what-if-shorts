# Mist, captions, sound and the final MP4 of #194.   python3 blender/whale_post.py still f0,f1 OUT.jpg | part K N | sound      (FD = folder with the Blender frames)
import sys, os, math, subprocess; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'cine']
import numpy as np, cv2, bpost, whale_film as FM; from whale_film import sm, FPS, N, SHOTS, FR
W, H = 1080, 1920; FD = os.environ.get('FD', 'out/wh/f'); WBD = os.environ.get('WB', 'out/wh'); WHT, YEL = '#ffffff', '#ffd23c'
def bell(s, a, b, r=.10): return sm((s - a) / r) * sm((b - s) / r)
#        (from, to, text, y, size, colour)
CAP = dict(hook=[(-1, 9, 'CAN A WATER SLIDE', 230, 96, WHT), (-1, 9, 'LAUNCH A', 345, 96, WHT), (-1, 9, 'WHALE', 1330, 250, YEL), (-1, 9, 'INTO THE OCEAN?', 1500, 104, WHT)],
    small=[(-1, 9, 'NORMAL SLIDE', 300, 118, YEL), (.1, 1.1, '100-tonne whale.', 1450, 96, WHT), (1.9, 9, 'Nope.', 1450, 130, WHT)],
    pool1=[(-1, 9, 'WHALE-SIZED SLIDE', 300, 100, YEL)], pool2=[(2.1, 9, "Pool's closed.", 1560, 104, WHT)],
    ramp1=[(-1, 9, 'ADD A RAMP', 300, 128, YEL)], ramp3=[(.2, 9, 'Ocean view.', 1420, 120, WHT), (.85, 9, 'Wrong end.', 1560, 120, WHT)],
    beach1=[(-1, 9, 'MAKE IT TALLER', 300, 112, YEL), (.2, 9, '350 metres.', 1500, 100, WHT)], beach3=[(.2, 9, 'SO close.', 1500, 128, WHT)],
    sea1=[(-1, 9, '1 KM TALL', 300, 150, YEL)], sea2=[(-1, 9, '485 km/h', 1500, 124, WHT)], sea4=[(2.3, 9, 'Finally.', 1560, 140, WHT)],
    end=[(.25, 9, 'It wants to go again.', 1470, 92, WHT)])
def items(n, s): return [(t, W / 2, y, z, c, bell(s, a, b) if a >= 0 and b < 9 else (sm((s - a) / .10) if a > 0 else 1.), 1 + .10 * math.exp(-max(0, s - a) * 12) * (a > 0)) for a, b, t, y, z, c in CAP.get(n, [])]
N_W = dict(pool=115, sea=109); MIST = dict(pool2=(.5, .03, 3.), sea4=(2.6, .055, 9.))      # radius of a puff (m), strength, slowest drop that counts
def splats(L, f, P, R, a, col, top=.62):      # soft round puffs: position (m), radius (m), strength
    if not len(P): return L
    R = np.broadcast_to(R, len(P)); a = np.broadcast_to(a, len(P)); c = FM.cam(f); e, t = np.array(c['eye']), np.array(c['tgt']); g = t - e; g /= np.linalg.norm(g); r = np.cross(g, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, g); D = P - e; z = D @ g; F = H / 2 / math.tan(math.radians(c['fov'] / 2)); ok = z > np.maximum(R * 1.5, 1.); D, z, R, a = D[ok], z[ok], R[ok], a[ok]; q = 4; w, h = W // q, H // q; pad = 60; x, y, rad = (W / 2 + F * (D @ r) / z) / q + pad, (H / 2 - F * (D @ u) / z) / q + pad, F * R / z / q; w2, h2 = w + 2 * pad, h + 2 * pad; A = np.zeros((h2, w2), 'f4')
    for lo, hi in ((0, 1.5), (1.5, 3), (3, 6), (6, 12), (12, 20), (20, 32), (32, 60)):
        m = (rad >= lo) & (rad < hi) & (x >= 0) & (x < w2) & (y >= 0) & (y < h2)
        if m.any(): B = np.bincount(y[m].astype(int) * w2 + x[m].astype(int), a[m], w2 * h2).reshape(h2, w2).astype('f4'); sg = float(np.median(rad[m])) + .6; A += cv2.GaussianBlur(B, (0, 0), sg) * sg ** 2 * 6.28 * .35
    A = A[pad:-pad, pad:-pad]; A = cv2.resize(1 - np.exp(-A), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * top; return L * (1 - A) + np.float32(col) * A
def dust(L, f, t):      # concrete dust: puffs leave every moving broken piece, are dragged to a stop and spread
    q = FM.R('ramp'); i = slice(*q.meta['hotel']['i']); g = np.random.default_rng(3); X0 = q.X[0, i]; P, R, a = [], [], []
    for k in range(max(0, int(t * 60) - 200), int(t * 60), 3):
        X, V = q.X[k, i], (q.X[k + 1, i] - q.X[k, i]) * 60.; v = np.linalg.norm(V, axis=1); m = np.flatnonzero((v > 2.5) & (np.linalg.norm(X - X0, axis=1) > .25))
        if not len(m): continue
        rg = np.random.default_rng(k); m = rg.choice(m, min(len(m), 110)); d = t - k / 60.; P.append(X[m] + V[m] * .30 * (1 - math.exp(-d * 3.3)) + rg.normal(0, .5 + .5 * d, (len(m), 3)) + [0, 0, .3 * d]); R.append(rg.uniform(.7, 1.6, len(m)) * (1 + 1.3 * d ** .6)); a.append(.055 * np.minimum(1, d / .08) * math.exp(-d / 1.6) / (1 + 1.3 * d ** .6) ** 1.2 * np.ones(len(m)))
    return splats(L, f, np.concatenate(P), np.concatenate(R), np.concatenate(a), (.56, .51, .44), .85) if P else L
def mist(L, f):      # fine spray hangs round the drops as a soft white haze
    i, s_, t = FR[f]; n, k = SHOTS[i][0], SHOTS[i][2]
    if n in ('ramp2', 'ramp3'): return dust(L, f, t)
    if n not in MIST: return L
    j = int(round((t - FM.TW[k]) * FPS))
    if j < 2: return L
    Z = np.load(f'{WBD}/w_{k}/{min(j, N_W[k]):04d}.npz'); P = Z['D'] + (np.array([0, 0, FM.S0 + .5]) if k == 'sea' else 0.); R, a, vm = MIST[n]; P = P[(FM.seadrops(Z['D'], Z['Dv'], t) if k == 'sea' else True) & (P[:, 2] > R * .3) & (np.linalg.norm(Z['Dv'], axis=1) > vm)]; 
    if k == 'sea' and len(P):      # mist behind a wave is hidden by it: walk from each drop to the camera over the water's height map
        Q = Z['P'][Z['P'][:, 2] > -9] + [0, 0, FM.S0 + .5]; o = Q[:, :2].min(0); g = 2.; ij = ((Q[:, :2] - o) / g).astype(int); Hm = np.full(ij.max(0) + 1, -9.); np.maximum.at(Hm, (ij[:, 0], ij[:, 1]), Q[:, 2]); e = np.array(FM.cam(f)['eye']); ok = np.ones(len(P), bool)
        for u in np.linspace(0, .9, 40): q = P + (e - P) * u; c = ((q[:, :2] - o) / g).astype(int); m = (c >= 0).all(1) & (c < Hm.shape).all(1); ok[m] &= q[m, 2] > Hm[c[m, 0], c[m, 1]] - .5
        P = P[ok]
    return splats(L, f, P, R, a, (.70, .75, .78))
YY, XX = np.mgrid[0:H, 0:W].astype('f4')
def frame(f):
    i, s, _ = FR[f]; n = SHOTS[i][0]; im = cv2.imread(f'{FD}/{f:04d}.jpg')[..., ::-1]; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = np.clip(cv2.addWeighted(im, 1.4, cv2.GaussianBlur(im, (0, 0), 1.4), -.4, 0), 0, 255); L = mist((im / 255.).astype('f4') ** 2.2, f)
    im = np.clip(L, 0, 1) ** (1 / 2.2) * 255; vg = 1 - .18 * np.clip(np.hypot((XX / W - .5), (YY / H - .5)) * 1.5 - .4, 0, 1) ** 1.5; return bpost.text((im * vg[..., None]).astype('u1').copy(), items(n, s))
def sound():
    import score; SR = score.SR; A = FM.A0; g = np.random.default_rng(9); old = score.sfx
    def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / d)
    def st(f): return np.stack([f(), f()], 1)
    def sfx(n, s=None):
        if n == 'pop': m = int(SR * .35); x = st(lambda: score.bp(g.standard_normal(m), 300, 7000)) * env(m, .0006, .022)[:, None]; return score.verb(x / np.abs(x).max() * .8, .25)
        if n == 'splash':      # slap, then a hiss of falling drops with little bubble notes in it
            m = int(SR * (s + .4)); x = st(lambda: score.bp(g.standard_normal(m), 250, 1800)) * env(m, .004, .10)[:, None] * 1.3 + st(lambda: score.bp(g.standard_normal(m), 900, 7500)) * env(m, .05, s * .32)[:, None] * .55
            for a in g.exponential(s * .3, int(50 * s)):
                q = int(SR * .05); i = int((a + .04) * SR)
                if i + q < m: t = np.arange(q) / SR; f0 = g.uniform(500, 2300); x[i:i + q] += (np.sin(2 * np.pi * (f0 * t + f0 * 4 * t * t)) * np.exp(-t * 90) * g.uniform(.02, .10))[:, None] * [g.random(), g.random()]
            return score.verb(x / np.abs(x).max() * .8, .2)
        if n == 'gush':      # big moving water
            m = int(SR * s); t = np.arange(m) / SR; w = 1 + .35 * np.sin(2 * np.pi * .7 * t + 1) + .2 * np.sin(2 * np.pi * 1.9 * t); x = st(lambda: score.bp(g.standard_normal(m), 60, 500)) * 1.6 + st(lambda: score.bp(g.standard_normal(m), 400, 3800)) * .6; x *= (w * np.minimum(1, t / .35) * np.minimum(1, (s - t) / .5))[:, None]; return x / np.abs(x).max() * .7
        if n == 'fall': m = int(SR * s); t = np.arange(m) / SR; x = st(lambda: score.bp(g.standard_normal(m), 200, 1500)) * ((t / s) ** 2.2)[:, None]; return x / np.abs(x).max() * .6      # air rushing past something coming down
        return old(n, s)
    score.sfx = sfx; a = lambda n, d=0.: A[n] + d; T = {S[0]: S[4] for S in SHOTS}; at = lambda n, clock: A[n] + clock - T[n]; R = FM.R
    sm_ = a('small', .28); po = at('pool2', R('pool').when(6.)); lr = at('ramp1', FM.tr); ho = at('ramp2', 18.93); be = at('beach2', 27.08); sp = at('sea4', FM.ts + .03)
    cues = [(0, 'hit', .55), (0, 'wind', .7, 2.3), (0, 'rumble', .35, 2.2), (a('small'), 'fall', .4, .22), (sm_, 'hit', .9), (sm_, 'boom', .6), (sm_, 'debris', .8, 1.8), (sm_ + .5, 'boom', .6), (sm_ + .5, 'debris', .5, 1.6),
            (a('pool1'), 'gush', .55, 2.6), (a('pool1'), 'wind', .5, 2.2), (po, 'boom', .8), (po, 'splash', 1.0, 3.0), (po, 'gush', .7, 3.2), (a('ramp1'), 'gush', .5, lr - a('ramp1') + .2), (a('ramp1'), 'riser', .4, 1.0), (lr, 'wind', .8, 2.6), (a('ramp2'), 'fall', .5, ho - a('ramp2')), (ho, 'boom', 1.0), (ho, 'hit', .9), (ho, 'debris', 1.0, 2.6), (ho + .15, 'rumble', .7, 1.6), (a('ramp3'), 'debris', .22, 1.4),
            (a('beach1'), 'wind', .8, 1.9), (a('beach2'), 'fall', .5, max(.1, be - a('beach2'))), (be, 'boom', .8), (be, 'hit', .6), (be, 'rumble', .7, 2.6), (be, 'gush', .35, 2.4), (a('beach3'), 'surf' if 0 else 'gush', .22, 1.9),
            (a('sea1'), 'wind', .45, 2.1), (a('sea1'), 'heart', .6, 2.0), (a('sea2'), 'gush', .9, 1.4), (a('sea2'), 'rumble', .8, 1.4), (a('sea2'), 'wind', .9, 1.4), (a('sea3'), 'wind', .7, 2.0), (a('sea4'), 'fall', .8, .95), (sp, 'boom', 1.1), (sp, 'hit', 1.0), (sp, 'splash', 1.0, 3.6), (sp + .1, 'gush', 1.0, 3.6), (sp, 'rumble', .9, 3.2), (a('end'), 'wind', .5, 1.9)]
    score.build(cues, N / FPS, 'out/wh/mix.wav', dict(root=43, bpm=124, gain=.8, silence=[(a('ramp3'), a('beach1')), (a('beach3'), a('sea1')), (a('sea3'), sp)]), [0])
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        CW = int(os.environ.get("CW", 270)); R = [cv2.resize(frame(int(f)), (CW, CW * 16 // 9), interpolation=cv2.INTER_AREA) for f in sys.argv[2].split(',')]; c = int(os.environ.get('COL', 7)); R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])[..., ::-1])
    if sys.argv[1] == 'part':        # part k of n -> silent piece
        k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = N * k // n, N * (k + 1) // n; out = f'out/wh/p{k:02d}.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE); [p.stdin.write(frame(f).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait()
    if sys.argv[1] == 'sound': sound()
