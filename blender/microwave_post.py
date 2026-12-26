# Fire, plasma, captions, sound and the final MP4.   python3 blender/microwave_post.py still f0,f1 OUT.jpg | all | sound | mux      (FD = folder with the Blender frames)
import sys, os, math, subprocess; os.chdir('/home/user/what-if-shorts'); os.environ.setdefault('WH', '1080x1920'); sys.path[:0] = ['blender', 'cine', 'long/double-crash']
import numpy as np, cv2; from space import *; import bpost, microwave_film as FM; from microwave_film import sm, FPS, N
W, H = 1080, 1920; FD = os.environ.get('FD', 'out/mw/f'); WHT_, YEL_ = '#ffffff', '#ffd23c'; CORN = np.load('out/mw/corn.npz'); TPOP = np.sort(CORN['tp']); PX = lambda S, dx=0: -.13 * S + dx
def bell(s, a, b, r=.12): return sm((s - a) / r) * sm((b - s) / r)
#        (from, to, text, y, size, colour)
CAP = dict(hook=[(-1, 9, 'WHAT IF YOUR', 250, 104, WHT_), (-1, 9, 'MICROWAVE', 378, 190, YEL_), (-1, 9, 'KEPT GETTING', 1290, 104, WHT_), (-1, 9, 'BIGGER?', 1430, 220, YEL_)],
    grape=[(0, 9, '50 CM WIDE', 300, 118, YEL_), (.1, 1.15, 'One grape, cut in half.', 1500, 76, WHT_), (1.35, 3.1, 'That’s real plasma.', 1500, 86, WHT_), (3.25, 9, 'Do not eat.', 1500, 100, WHT_)],
    corn=[(0, 9, '1 METRE WIDE', 300, 118, YEL_), (.1, 2.5, '20,000 popcorn kernels.', 1410, 80, WHT_), (4.1, 9, 'Butter sold separately.', 1410, 82, WHT_)],
    car=[(0, 9, '8.5 METRES WIDE', 300, 108, YEL_), (.1, 1.35, 'One family car.', 1410, 88, WHT_), (1.5, 2.7, 'You left the spoon in.', 1410, 84, WHT_), (4.1, 9, 'Still cold in the middle.', 1410, 80, WHT_)],
    rocket=[(0, 3.2, '150 METRES WIDE', 300, 108, YEL_), (.1, 1.7, 'One fully fuelled rocket.', 1410, 80, WHT_), (2.0, 3.0, '…', 1410, 170, WHT_), (6.1, 9, 'Warranty void.', 1410, 104, WHT_)],
    moon=[(0, 6.4, '7,700 KM WIDE', 300, 118, YEL_), (.1, 1.4, 'One Moon.', 1410, 100, WHT_), (1.55, 3.0, 'Plugged into the Sun.', 1410, 84, WHT_), (3.15, 6.4, '6 minutes on high.', 1410, 90, WHT_), (6.75, 8.35, 'Careful. Contents may be hot.', 300, 72, WHT_), (8.5, 99, 'Let stand 150 million years.', 300, 74, WHT_)])
def over(img, sky, fr, u, pool, gain=1.3):   # space.over with more samples and the speckles taken out
    z = Shot(); sky(z); h, w = img.shape[:2]; b, _ = trace(z, z, fr, 4, u, w // 2, h // 2, pool); b = cv2.GaussianBlur(cv2.medianBlur(b.astype('f4').copy(), 5), (0, 0), .8); b = np.maximum(cv2.resize(b, (w, h), interpolation=cv2.INTER_CUBIC), 0) * gain; m = b.max(2, keepdims=True); a = 1 - np.exp(-m * 9); return img * (1 - a) + b + np.float32([.16, .13, .115]) * a * np.clip(1 - m * 2, 0, 1)
def items(n, s): return [(t, W / 2, y, z, c, bell(s, a, b, .10) if a >= 0 and b < 9 else (sm((s - a) / .10) if a > 0 else 1.), 1 + .10 * math.exp(-max(0, s - a) * 12) * (a > 0)) for a, b, t, y, z, c in CAP[n]]
def cam(f, k=1.):      # Blender camera -> cine camera; k = view units per metre
    n, _, s, d, c = FM.FR[f]; q = c(s, d); c3 = lambda P: v3(P[0], P[2], -P[1]) * k; return c3(q['eye']), c3(q['tgt']), math.degrees(2 * math.atan(math.tan(math.radians(float(q['fov']) / 2)) * W / H))
def proj(f, P): e, t, fv = cam(f); g = nrm(t - e); r = nrm(np.cross(g, [0, 1, 0])); u = np.cross(r, g); d = v3(P[0], P[2], -P[1]) - e; z = d @ g; F_ = W / 2 / math.tan(math.radians(fv / 2)); return W / 2 + F_ * (d @ r) / z, H / 2 - F_ * (d @ u) / z, F_ / z
YY, XX = np.mgrid[0:H, 0:W].astype('f4')
KAP = dict(rocket=.30, car=4.)
def fire(L, f, t, name):      # the simulated fireball (firesim.py) seen through the shot's camera, at the right depth among the debris
    import fireview as V, OpenEXR
    _, _, s, d, c = FM.FR[f]; q = c(s, d); z = next(v.pixels for p in OpenEXR.File(os.environ.get('DD', 'out/mw/dep') + f'/{f:04d}.exr').parts for k, v in p.channels.items() if 'Depth' in k); z = cv2.resize(np.minimum(z.astype('f4'), 1e6), (W, H), interpolation=cv2.INTER_NEAREST)
    im, a, cs = V.view(os.environ.get('FIRE_' + name, f'out/mw/fire_{name}') + f'/{int(t * FPS + .01):04d}.npz', q['eye'], q['tgt'], float(q['fov']), W, H, KAP[name], dep=z, gain=dict(rocket=1.0, car=1.35)[name]); cs = cv2.GaussianBlur(cs, (0, 0), 6); im = cv2.GaussianBlur(im, (0, 0), .7); a = cv2.GaussianBlur(a, (0, 0), .7)[..., None]; hot = np.maximum(im - .5, 0); hot = cv2.resize(hot, (W // 4, H // 4), interpolation=cv2.INTER_AREA); gl = cv2.resize(cv2.GaussianBlur(hot, (0, 0), 5) * .05 + cv2.GaussianBlur(hot, (0, 0), 28) * .045, (W, H))
    return (L * (.42 + .58 * cs[..., None]) * (1 - a) + V.film(im) * np.clip(a / np.maximum(a, .02), 0, 1)) + gl * np.float32([1, .8, .6]) + .55 * math.exp(-t * 16) * np.float32([1, .92, .78])
def frame(f, pool=None):
    n, env, s, d, _ = FM.FR[f]; im = cv2.imread(f'{FD}/{f:04d}.jpg')[..., ::-1]; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = np.clip(cv2.addWeighted(im, 1.4, cv2.GaussianBlur(im, (0, 0), 1.4), -.4, 0), 0, 255); L = (im / 255.).astype('f4') ** 2.2
    if n == 'grape':
        p = bell(s, 1.15, 3.15) * (.85 + .10 * math.sin(s * 9) + .05 * math.sin(s * 13.7 + 1)); c = (PX(.5), 0, .0305)
        if p > .01:
            k = 100.; e, tg, fv = cam(f, k); up = np.array([0, 1., 0]); h = 1 + .25 * math.sin(s * 5.1)
            def sky(z): z.cam(e, tg, fv); z.set(starI=0, sunDisc=0); z.sun = nrm([.7, .5, .3]); z.vol(v3(c[0] * k, 3.55 + .7 * h, 0), up, 1, len=.85 + .3 * h, dens=2.4, temp=2.0, t=s * 1.6, seed=3)
            b = over(L * 0, sky, f, s, pool, 1.5); x, y, q = proj(f, c); r = np.hypot(XX - x, (YY - y + q * .012)) / q; g = .7 * np.exp(-(r / .006) ** 2) + .30 * np.exp(-r / .030); L = L + (b * 1.2 + g[..., None] * np.float32([1.25, .72, .30])) * p
    if env == 'car':
        t = s - FM.CAR_T
        if n == 'car' and t > 0: L = fire(L, f, t, 'car')
        else: L = L + cv2.GaussianBlur(np.clip(L - .82, 0, 1), (0, 0), 14) * np.float32([1.2, 1.6, 3.0])
    if n == 'rocket':
        t = s - FM.ROCK_T
        if t >= 0: L = fire(L, f, t, 'rocket')
        elif t > -.34: L = L + cv2.GaussianBlur(np.clip(L - .85, 0, 1), (0, 0), 12) * np.float32([1.2, 1.6, 3.0])
    if n == 'moon': L = L + cv2.GaussianBlur(np.clip(L - .55, 0, 1), (0, 0), 38) * np.float32([.9, .6, .4])
    im = np.clip(L, 0, 1) ** (1 / 2.2) * 255; vg = 1 - .20 * np.clip(np.hypot((XX / W - .5), (YY / H - .5)) * 1.5 - .4, 0, 1) ** 1.5; return bpost.text((im * vg[..., None]).astype('u1').copy(), items(n, s))
def sound():
    import score; SR = score.SR; A = FM.A0; g = np.random.default_rng(9); old = score.sfx
    def sfx(n, s=None):
        if n == 'ding': t = np.arange(int(SR * 2.4)) / SR; x = sum(a * np.sin(2 * np.pi * h * t) * np.exp(-t * q) for h, a, q in ((1180, .5, 2.6), (2360 * 1.003, .22, 4.5), (3190, .12, 7))) * np.minimum(1, t / .002); return score.verb(np.stack([x, x], 1) * .55, .3)
        if n == 'hum': t = np.arange(int(SR * s)) / SR; x = sum(np.sin(2 * np.pi * 60 * h * t + h) / h for h in (1, 2, 3, 4)) + score.bp(score.N(s), 200, 900) * 3; return np.stack([x, x], 1) * .12 * score.fade(len(x), .15, .1)[:, None]
        if n in ('pops', 'zap'):
            x = np.zeros((int(SR * (s + .2)), 2)); T_ = g.choice(TPOP - FM.CORN0, 700, False) if n == 'pops' else np.sort(g.uniform(0, s, int(s * 34)))
            for a in T_[(T_ > 0) & (T_ < s)]: m = int(SR * (.045 if n == 'pops' else g.uniform(.006, .05))); z = score.bp(g.standard_normal(m + 64), *((250, 2200) if n == 'pops' else (1200, 9000)))[:m] * np.exp(-np.arange(m) / SR / (.009 if n == 'pops' else .010)); z /= np.abs(z).max() + 1e-9; i = int(a * SR); p = g.random(); x[i:i + m] += (z * g.uniform(.15, .6) ** (1 if n == 'pops' else 1.6))[:, None] * [1 - .5 * p, .5 + .5 * p]
            return score.verb(x, .15)
        return old(n, s)
    score.sfx = sfx; c, r, m, k, o = A['car'] + FM.CAR_T, A['rocket'] + FM.ROCK_T, A['moon'], A['corn'], A['grape']; w = r + 430 / 340. / FM.SLOW
    cues = [(0, 'hit', .55), (0, 'zap', 1.0, 1.9), (0, 'hum', .5, 1.9), (o, 'hum', .5, 3.15), (o + 1.15, 'zap', .55, 1.9), (o + 1.15, 'roar', .5, 2.0), (o + 3.2, 'ding', .75), (k, 'hum', .5, 3.2), (k, 'pops', .8, 6.4), (k + 3.2, 'ding', .75), (k + 3.2, 'hit', .5), (k + 3.4, 'debris', .55, 3.0), (A['car'], 'hum', .6, 2.7), (A['car'] + .45, 'zap', .9, 2.25), (c, 'suck', .5, 1.2), (c, 'boom', 1.0), (c + .1, 'debris', .7, 2.6), (c + 1.2, 'hit', .5), (c + 1.75, 'ding', .7),
            (A['rocket'], 'wind', .30, 3.3), (r - .33, 'zap', .55, .33), (w, 'boom', 1.35), (w, 'hit', 1.1), (w + .05, 'rumble', .9, 3.2), (w + .5, 'debris', .7, 2.8), (m, 'hum', .45, FM.COOK1), (m + FM.COOK1, 'riser', .75, 3.6), (m + 1.2, 'rumble', .5, 5.2), (m + FM.COOK1 + .02, 'ding', 1.0), (m + 8.4, 'wind', .3, 1.7)]
    score.build(cues, N / FPS, 'out/mw/mix.wav', dict(root=40, bpm=120, gain=.8, silence=[(A['rocket'], w), (m + FM.COOK1, N / FPS)]), [0])
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    if sys.argv[1] == 'still':
        CW = int(os.environ.get("CW", 270)); F = [int(x) for x in sys.argv[2].split(',')]; pool = ThreadPoolExecutor(2); R = [cv2.resize(frame(f, pool), (CW, CW * 16 // 9), interpolation=cv2.INTER_AREA) for f in F]; c = 8; R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])[..., ::-1])
    if sys.argv[1] == 'part':        # part k of n -> silent piece
        k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = N * k // n, N * (k + 1) // n; out = f'out/mw/p{k}.mp4'; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '1', out], stdin=subprocess.PIPE)
        with ThreadPoolExecutor(1) as pool: [p.stdin.write(frame(f, pool).tobytes()) for f in range(a, b)]
        p.stdin.close(); p.wait()
    if sys.argv[1] == 'sound': sound()
