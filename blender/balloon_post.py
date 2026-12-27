# Mist, captions, sound and the final MP4 of #191.   python3 blender/balloon_post.py still f0,f1 OUT.jpg | part K N | sound      (FD = folder with the Blender frames)
import sys, os, math, subprocess; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'cine']
import numpy as np, cv2, bpost, balloon_film as FM; from balloon_film import sm, FPS, N
W, H = 1080, 1920; FD = os.environ.get('FD', 'out/wb/f'); WBD = os.environ.get('WB', 'out/wb'); WHT, YEL = '#ffffff', '#ffd23c'
def bell(s, a, b, r=.10): return sm((s - a) / r) * sm((b - s) / r)
#        (from, to, text, y, size, colour)
CAP = dict(hook=[(-1, 9, 'WHAT IF A', 250, 104, WHT), (-1, 9, 'WATER BALLOON', 376, 136, YEL), (-1, 9, 'KEPT GETTING', 1290, 104, WHT), (-1, 9, 'BIGGER?', 1430, 220, YEL)],
    head=[(0, 9, '10 CM WIDE', 300, 118, YEL), (.1, 1.0, 'Half a litre.', 1500, 92, WHT), (2.1, 9, 'Refreshing.', 1500, 100, WHT)],
    car=[(0, 9, '1 METRE WIDE', 300, 118, YEL), (.1, 1.3, 'Half a tonne.', 1470, 92, WHT), (2.6, 9, 'It needed a wash.', 1470, 92, WHT)],
    house=[(0, 9, '10 METRES WIDE', 300, 108, YEL), (.1, 1.2, '500 tonnes.', 1470, 96, WHT), (3.0, 9, 'Spring cleaning.', 1470, 96, WHT)],
    bowl=[(0, 9, '100 METRES WIDE', 300, 104, YEL), (.1, 1.7, 'Half a million tonnes.', 1470, 84, WHT), (3.9, 9, 'Match postponed.', 1470, 96, WHT)],
    roof=[(0, 9, '1 KM WIDE', 210, 124, YEL), (.1, 1.9, 'Half a billion tonnes.', 1560, 84, WHT)],
    city=[(2.2, 9, 'Bring a towel.', 1470, 112, WHT)])
def items(n, s): return [(t, W / 2, y, z, c, bell(s, a, b) if a >= 0 and b < 9 else (sm((s - a) / .10) if a > 0 else 1.), 1 + .10 * math.exp(-max(0, s - a) * 12) * (a > 0)) for a, b, t, y, z, c in CAP[n]]
MIST = dict(house=(.45, .05), bowl=(4., .05), roof=(22., .03), city=(26., .045))      # radius of a puff (m), strength
def mist(L, f):      # fine spray hangs round the drops as a soft white haze
    n, _, k, s, d, sf, _ = FM.FR[f]
    if n not in MIST or sf < 3: return L
    Z = np.load(f'{WBD}/{k}/{min(sf, FM.SIM[k]["n"] - 1):04d}.npz'); P = Z['D']; R, a = MIST[n]; P = P[(P[:, 2] > R * .3) & (np.linalg.norm(Z['Dv'], axis=1) > dict(house=6., bowl=14., city=45.)[k])]
    if not len(P): return L
    c = FM.cam(f); e, t = np.array(c['eye']), np.array(c['tgt']); g = t - e; g /= np.linalg.norm(g); r = np.cross(g, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, g); D = FM.W(k, P) - e; z = D @ g; F = H / 2 / math.tan(math.radians(c['fov'] / 2)); ok = z > R * 3; D, z = D[ok], z[ok]; q = 4; w, h = W // q, H // q; x, y, rad = (W / 2 + F * (D @ r) / z) / q, (H / 2 - F * (D @ u) / z) / q, F * R / z / q; A = np.zeros((h, w), 'f4')
    for lo, hi in ((0, 1.5), (1.5, 3), (3, 6), (6, 12), (12, 24), (24, 60)):
        m = (rad >= lo) & (rad < hi) & (x >= 0) & (x < w) & (y >= 0) & (y < h)
        if m.any(): B = np.bincount(y[m].astype(int) * w + x[m].astype(int), minlength=w * h).reshape(h, w).astype('f4'); sg = float(np.median(rad[m])) + .6; A += cv2.GaussianBlur(B, (0, 0), sg) * sg ** 2 * 6.28 * a * .35
    A = cv2.resize(1 - np.exp(-A), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * .62; return L * (1 - A) + np.float32([.70, .75, .78]) * A
YY, XX = np.mgrid[0:H, 0:W].astype('f4')
def frame(f):
    n, _, k, s, d, sf, _ = FM.FR[f]; im = cv2.imread(f'{FD}/{f:04d}.jpg')[..., ::-1]; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = np.clip(cv2.addWeighted(im, 1.4, cv2.GaussianBlur(im, (0, 0), 1.4), -.4, 0), 0, 255); L = mist((im / 255.).astype('f4') ** 2.2, f)
    im = np.clip(L, 0, 1) ** (1 / 2.2) * 255; vg = 1 - .18 * np.clip(np.hypot((XX / W - .5), (YY / H - .5)) * 1.5 - .4, 0, 1) ** 1.5; return bpost.text((im * vg[..., None]).astype('u1').copy(), items(n, s))
HIT = dict(head=14, car=15, house=20, bowl=14)      # film frames from the cut to the first touch, plus a little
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
    score.sfx = sfx; h, c, o, b, r, y = [A[k] for k in ('head', 'car', 'house', 'bowl', 'roof', 'city')]; q = 1 / FPS
    tr = r + (56 - 8) * q; tw = r + 4.3      # the big one touches the towers; the wave reaches the roof
    cues = [(0, 'hit', .6), (0, 'wind', .5, 1.9), (0, 'rumble', .5, 1.9), (h, 'fall', .4, 14 * q), (h + 14 * q, 'pop', .7), (h + 14 * q, 'splash', .8, 2.4), (c, 'fall', .5, 15 * q), (c + 15 * q, 'pop', .6), (c + 15 * q, 'hit', .75), (c + 15 * q, 'splash', .95, 3.2), (c + 15 * q + .05, 'debris', .35, 1.5),
            (o, 'fall', .6, 20 * q), (o + 20 * q, 'hit', .8), (o + 20 * q, 'debris', .8, 3.0), (o + 26 * q, 'boom', .7), (o + 26 * q, 'gush', .8, 4.0), (o + 26 * q, 'splash', .6, 3.0), (b, 'fall', .7, 14 * q), (b + 14 * q, 'boom', .9), (b + 14 * q, 'gush', .9, 5.6), (b + 26 * q, 'debris', .8, 4.0), (b + 26 * q, 'rumble', .8, 4.2), (b + 28 * q, 'hit', .7),
            (r, 'wind', .5, 1.7), (tw, 'riser', .6, 3.6), (tr, 'boom', 1.1), (tr, 'rumble', 1.0, 4.0), (tr + .3, 'debris', .7, 2.3), (tr + .8, 'gush', 1.0, 2.2), (tw, 'hit', 1.0), (tw, 'splash', 1.0, 2.5), (y, 'gush', .7, 5.0), (y, 'rumble', .6, 3.6), (y + 2.2, 'hit', .35)]
    score.build(cues, N / FPS, 'out/wb/mix.wav', dict(root=40, bpm=120, gain=.8, silence=[(r, tr), (y + .3, N / FPS)]), [0])
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        CW = int(os.environ.get("CW", 270)); R = [cv2.resize(frame(int(f)), (CW, CW * 16 // 9), interpolation=cv2.INTER_AREA) for f in sys.argv[2].split(',')]; c = int(os.environ.get('COL', 7)); R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])[..., ::-1])
    if sys.argv[1] == 'part':        # part k of n -> silent piece
        k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = N * k // n, N * (k + 1) // n; out = f'out/wb/p{k}.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE); [p.stdin.write(frame(f).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait()
    if sys.argv[1] == 'sound': sound()
