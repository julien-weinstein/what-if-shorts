# Long-form #18: lettering, loudness meter, colour, shake, sound, film.   python3 gpu/lzpost.py still 10,200 OUT.jpg | sheet STEP OUT.jpg A B | sound | part K N | join      env FD = folder of frames
import sys, os, re, subprocess, math; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import lzfilm as F; W, H = 1920, 1080; IN = os.environ.get('FD', 'out/lz/g'); OUT = 'videos/long-18-louder.mp4'; PD_ = os.environ.get('PARTS', 'out/lz/p'); BEAT = F.BEAT
S = F.shots(); TOT = S[-1]['i0'] + S[-1]['n']; TOTAL = TOT / 30; FR = [(s, k) for s in S for k in range(s['n'])]; BY = {s['id']: s for s in S}
def voices(): return [(n, *F.VO[n], next(s['voice'] for s in S if s['scene'] == n)) for n in dict.fromkeys(s['scene'] for s in S)]
def phrases():
    P = []
    for n, ch, a, b, ws, at in voices():
        if n == 'title': continue
        cur = []; t = at - a
        for j, w in enumerate(ws):
            cur.append(w)
            if re.search(r'[.?!]$', w[0]) or j == len(ws) - 1 or (w[0][-1] in ',' and len(' '.join(x[0] for x in cur)) > 34): P.append([t + cur[0][1], t + cur[-1][2] + .35, ' '.join(x[0] for x in cur)]); cur = []
    P.sort()
    for a, b in zip(P, P[1:]): a[1] = min(a[1], b[0])
    return P
FT = lru_cache(None)(lambda z: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', int(z)))
YL, WT, INK, RD = (255, 214, 64), (255, 255, 255), (16, 16, 26), (255, 92, 52)
SH = dict(title=7, normal=1.2, cups=3, glass=5, crowd=6, roof=7, beat=8, saturn=9, block=9, midtown=10, hiro=12, forty=7, island=7, tsar=5, coast=3, dino=5, air=2)      # shake on every beat (pixels)
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .13 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None] * (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .28)[..., None]
@lru_cache(None)
def levels(i):      # black level of a hazy daylight shot: one value for the whole shot, so nothing pumps
    s = S[i]
    if s['set'] not in ('city', 'roof'): return 0.
    v = [np.percentile(cv2.resize(one(s['i0'] + int(u * (s['n'] - 1))), (320, 180), interpolation=cv2.INTER_AREA).mean(-1), 1.5) / 255 for u in (.02, .25, .5, .75, .98)]; return min(.30, max(0., min(v) - .03)) * .9
def grade(im, n):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; t = n / 30; a = SH.get(FR[n][0]['scene'], 0) * math.exp(-(t % BEAT) / .16) * (FR[n][0]['set'] not in ('wave', 'knob'))
    if a > .3: b = int(t / BEAT); g = lambda p: math.sin(b * 2.4 + p + (t % BEAT) * 46); k = 1 + 2.4 * a / W; x = cv2.warpAffine(x, np.float32([[k, 0, W / 2 * (1 - k) + a * .7 * g(1.)], [0, k, H / 2 * (1 - k) + a * .7 * g(4.)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = x[..., ::-1].astype('f4') / 255; lo = levels(S.index(FR[n][0])); x = np.clip((x - lo) / (1 - lo), 0, 1) ** (1 - .5 * lo); g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.12, 0, 1); x = x + .22 * (x * x * (3 - 2 * x) - x); return np.clip(x * VIG * 255, 0, 255).astype('u1')
def db(n):      # the meter climbs to the new value in the first third of a second of a scene
    s, k = FR[n]; v = F.opt(s, 'db', k / max(1, s['n'] - 1)); i = S.index(s)
    if i and S[i - 1]['scene'] != s['scene'] and s['scene'] not in ('normal', 'title'): p = F.opt(S[i - 1], 'db', 1.); u = min(1, k / 11); u = u * u * (3 - 2 * u); v = p + (v - p) * u if s['scene'] != 'silence' else v
    return v
def letter(im, n, P):
    t = n / 30; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l); s, k = FR[n]; sc = s['scene']
    def T(x, y, q, z, c=WT, a=1., an='mm', st=.07): d.text((x, y), q, font=FT(round(z)), fill=(*c, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, int(235 * a)))
    if sc == 'title': T(W / 2, 100, 'WHAT IF A LED ZEPPELIN CONCERT', 82); T(W / 2, 222, 'KEPT GETTING LOUDER?', 124, YL)
    else:
        v = db(n); b = math.exp(-(t % BEAT) / .18) if v > 1 else 0.; c = WT if v < 191 and v > 1 else YL if 1 < v < 229 else RD if v > 1 else (150, 170, 200); z = 128 * (1 + .05 * b * min(1, v / 200)); w = d.textlength(str(round(v)), font=FT(128)); T(66, 48, str(round(v)), z, c, 1, 'lt'); T(66 + w + 22, 98, 'dB', 62, c, 1, 'lt')
    if sc in ('tsar', 'coast', 'dino', 'air', 'stairway'): T(W - 60, 66, 'sped up', 38, WT, .8, 'rt')
    if s['id'] == 'coast_1':      # where London is: 5,570 km from the Garden
        from lzfilm import cam; e, g, fv = cam(s, k / max(1, s['n'] - 1)); e, g = np.array(e), np.array(g); f_ = (g - e) / np.linalg.norm(g - e); r_ = np.cross(f_, [0, 0, 1.]); r_ /= np.linalg.norm(r_); u_ = np.cross(r_, f_); p = np.array([3797., 3075., -2280.]) - e; q_ = W / 2 / math.tan(math.radians(fv) / 2) / (p @ f_); x_, y_ = W / 2 + p @ r_ * q_, H / 2 - p @ u_ * q_; d.ellipse((x_ - 9, y_ - 9, x_ + 9, y_ + 9), fill=(*YL, 255), outline=(*INK, 255), width=3); T(x_ + 20, y_, 'London', 46, WT, 1, 'lm')
    if sc != 'title':
        for a, b, x in P:
            if a <= t < b: T(W / 2, H - 88, x, 54 if len(x) < 52 else 44, st=.11)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
def one(n):
    p = f'{IN}/{n:05d}.jpg'; a = cv2.imread(p) if os.path.exists(p) else None
    if a is None and os.environ.get('NEAR'): s, k = FR[n]; i = next((n + e for e in sorted(range(-30, 31), key=abs) if os.path.exists(f'{IN}/{n + e:05d}.jpg') and s['i0'] <= n + e < s['i0'] + s['n']), None); a = cv2.imread(f'{IN}/{i:05d}.jpg') if i is not None else np.zeros((540, 960, 3), 'u1')
    if a is None: raise SystemExit(f'frame {n} is missing')
    return a
def calm(n):      # a front sweeping over the camera whitens single frames: soften them
    a = one(n)
    if FR[n][0]['id'] != 'saturn_0': return a
    s = FR[n][0]; q = [m for m in (n - 4, n + 4) if s['i0'] <= m < s['i0'] + s['n']]; b = sum(one(m).astype('f4') for m in q) / len(q); return a if a.mean() < b.mean() + 6 else (a * .3 + one(min(max(n + (2 if FR[n][1] < 4 else -1), s['i0']), s['i0'] + s['n'] - 1)) * .2 + b * .5).astype('u1')
def full(n, P): return letter(grade(calm(n), n), n, P)
if __name__ == '__main__':
    m = sys.argv[1]; P = phrases(); os.makedirs(PD_, exist_ok=True)
    if m in ('still', 'sheet'):
        N = [int(v) for v in sys.argv[2].split(',')] if m == 'still' else list(range(int(sys.argv[4]), min(TOT, int(sys.argv[5])), int(sys.argv[2]))); w = 640 if m == 'still' else 384; I = [cv2.resize(full(n, P), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for n in N]; c = 3 if m == 'still' else 5; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)])[..., ::-1], [1, 88])
    if m == 'sound': import lzsound; lzsound.make()
    if m == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = TOT * k // n, TOT * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-threads', '1', f'{PD_}/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(full(f, P).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait(); print('PART', k, b - a)
    if m == 'join':
        import glob; L = sorted(glob.glob(PD_ + '/p??.mp4')); open(PD_ + '/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', PD_ + '/list.txt', '-i', 'out/lz/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
