# Long-form #11: lettering, colour, sound, film.   python3 gpu/nfinish.py still 10,200 OUT.jpg | sound | part K N | join
import sys, os, json, re, subprocess; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import nfilm as F; D = 'long/firenado'; W, H = 1920, 1080; IN = os.environ.get('FD', 'out/nd/f'); T0 = F.T0; DUR = {s[0]: s[3] for s in F.S}; OUT = 'videos/long-11-fire-tornado.mp4'
def voice():
    ch = json.load(open(D + '/timing.json'))[0]; S = ch['scenes']; at = {i: T0[s[0]] + o for s in F.S for i, o in s[5]}; V, P = [], []
    for k, s in enumerate(S):
        a0 = max(0, s['start'] - .06); a1 = s['end'] + .12 if k == len(S) - 1 else min(s['end'] + .25, (s['end'] + S[k + 1]['start']) / 2 + .05); t = at[s['scene']]; V.append((ch['file'], a0, a1, t)); cur = []; ws = [w for w in ch['words'] if s['start'] - .02 <= w[1] < s['end']]
        for j, w in enumerate(ws):
            cur.append(w)
            if re.search(r'[.?!]$', w[0]) or j == len(ws) - 1: P.append([t + cur[0][1] - a0, t + cur[-1][2] - a0 + .45, ' '.join(x[0] for x in cur)]); cur = []
    for a, b in zip(P, P[1:]): a[1] = min(a[1], b[0])
    return V, P
FT = lru_cache(None)(lambda z: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', int(z)))
YL, WT, INK = (255, 214, 64), (255, 255, 255), (16, 16, 26); KMH = {1: 118, 3: 254, 4: 333, 5: 420, 6: 513, 7: 613, 8: 718, 9: 828, 10: 943, 11: 1064, 12: 1189}
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .15 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None] * (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .30)[..., None]
def grade(im):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; x = x[..., ::-1].astype('f4') / 255; b = cv2.GaussianBlur(cv2.resize(np.clip(x - .74, 0, 1), (480, 270)), (0, 0), 9); x = x + cv2.resize(b, (W, H)) * .3; g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.14, 0, 1); x = x + .22 * (x * x * (3 - 2 * x) - x); return np.clip(x * VIG * 255, 0, 255).astype('u1')
def letter(im, n, P):
    t = n / 30; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    def T(x, y, s, z, c=WT, a=1., an='mm', st=.07):
        if a > 0: d.text((x, y), s, font=FT(round(z)), fill=(*c, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, int(235 * a)))
    title = 0 <= t - T0['title'] < DUR['title']; q = F.S[F.FR[min(n, F.N - 1)][0]]; lv = q[6]
    if title: T(W / 2, 128, 'WHAT IF A TORNADO CAUGHT FIRE', 84); T(W / 2, 250, 'AND KEPT GROWING?', 138, YL)
    if lv: s = f'F{lv}'; z = 150; T(76, 62, s, z, YL, 1, 'lt'); T(80, 62 + z * .74 + 40, f'{KMH[lv]:,} km/h', 50, WT, 1, 'lt')
    if not title:
        for a, b, x in P:
            if a <= t < b and not T0['title'] <= a < T0['title'] + DUR['title']: T(W / 2, H - 88, x, 54 if len(x) < 52 else 48, st=.11)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
LONG = {}      # shots that flicker get a longer exposure: name -> half width (gpu/flashmap.py)
POPS = {139: 10, 745: 3, 755: 3, 1422: 8, 1455: 8, 1599: 4, 1616: 2, 1565: 4, 1572: 4, 1587: 4, 1592: 4, 1623: 6, 1630: 6, 1637: 3, 1650: 7, 1657: 3, 1803: 12}      # frames where the pattern of a fireball jumps (its noise grid changed size): the flames, and only they, cross over in a few frames
raw = lambda n: cv2.imread(f'{IN}/{n:05d}.jpg').astype('f4')
@lru_cache(4)
def popmask(p): d = np.abs(cv2.GaussianBlur(raw(p) - raw(p - 1), (0, 0), 14)).max(2); return cv2.GaussianBlur(np.clip((d - 3) / 9, 0, 1), (0, 0), 22)[..., None]
BURST = {647: (690, 660, 760), 665: (840, 820, 520)}      # the tanker: first frame with the fireball, middle and reach in a 1920 wide picture; it opens from the middle in 5 frames
near = lambda n, p, w: p - w <= n < p + w and F.FR[n][0] == F.FR[p][0]
def smooth(n, x):
    for p, w in POPS.items():
        if near(n, p, w): o = p if n < p else p - 1; q = .5 * (1 - ((p - n) if n < p else (n - p + 1)) / (w + 1)) / (1 - 1 / (w + 1)); m = popmask(p) * q; x = x * (1 - m) + raw(o) * m
    for p, (cx, cy, R) in BURST.items():
        if p <= n < p + 5 and F.FR[n][0] == F.FR[p][0]:
            h, w = x.shape[:2]; k = w / 1920; Y, X = np.mgrid[0:h, 0:w].astype('f4'); an = np.arctan2(Y - cy * k, X - cx * k); r = np.hypot(X - cx * k, Y - cy * k) * (1 + .10 * np.sin(5 * an + 1) + .07 * np.sin(11 * an) + .04 * np.sin(23 * an + 2)); c = R * k * (.24, .46, .66, .84, 1.05)[n - p]; m = np.clip((c - r) / (.10 * R * k) + .5, 0, 1)[..., None]; x = x * m + raw(p - 1) * (1 - m)
    return x
def get(n):
    if any(near(n, p, w) for p, w in POPS.items()) or any(p <= n < p + 5 for p in BURST): return smooth(n, raw(n)).round().astype('u1')
    i, k = F.FR[n]; h = LONG.get(F.S[i][0], 0); e = round(F.S[i][3] * 30)
    if not h: return cv2.imread(f'{IN}/{n:05d}.jpg')
    return np.mean([cv2.imread(f'{IN}/{n - k + j:05d}.jpg').astype('f4') for j in range(max(0, k - h), min(e, k + h + 1))], 0).round().astype('u1')
def sound():
    from realmix import mix; o = dict; C = []; V, P = voice()
    for f, a, b, t in V: C.append((t, D + '/vo/' + os.path.basename(f), 1, o(at=a, len=b - a, fade_in=.02, fade_out=.05, rms=-16.5, voice=1)))
    at = lambda n, sim: T0[n] + max(0, sim - next(s[2] for s in F.S if s[0] == n)) / 30
    def bed(n, a, b, db, **k): C.append((T0[a], n, 1, o(len=T0[b] - T0[a] + .12 if b else F.TOTAL - T0[a], rms=db, fade_in=k.pop('fi', .08), fade_out=k.pop('fo', .12), **k)))
    def ev(n, t, db, L, **k): C.append((t, n, 1, o(len=L, rms=db, fade_in=k.pop('fi', .01), fade_out=k.pop('fo', .6), **k)))
    sim = lambda n, f: T0[n] + (f - next(q[2] for q in F.S if q[0] == n)) / 30; I = json.load(open('out/nd/when.json'))
    bed('nd_f12', 'cold', 'title', -15, fi=.005); ev('nd_tower', .1, -15, 3.4)
    bed('nd_calm', 'title', 'f1', -21, fi=.02); ev('nd_f12', T0['title'], -16, 2.4, fo=2.); bed('nd_f1', 'title', 'f1b', -19, fi=1.2); bed('nd_f3', 'f1b', 'gas', -17, fi=.3); ev('nd_barn', sim('f1', 125), -20, 1.9, fi=.2); ev('nd_barn', sim('f1b', 158), -12, 4.2); ev('nd_barn', T0['f3'], -18, 3.1, rate=.85, fi=.1)
    bed('nd_f3', 'gas', 'lit', -18, at=6); ev('nd_gas', sim('gas', 34), -13, 2.4); bed('nd_f3', 'lit', 'f6', -21, at=3); bed('nd_fire', 'lit', 'f6', -17, fi=1.2)
    bed('nd_fire', 'f6', 'f7', -17, at=4); ev('nd_houses', sim('f6', 22), -13, 4.4); ev('nd_houses', T0['f6b'] + .8, -14, 5.4, rate=.88, fi=.1); ev('nd_cars', T0['f6b'] + .5, -15, 3.); ev('nd_cars', T0['f6c'] + .3, -16, 2.8, rate=.9)
    bed('nd_fire', 'f7', 'f8', -16, rate=.92); ev('nd_train', sim('f7', 20), -13, 3.4); ev('nd_train', T0['f7b'] + .6, -14, 5., rate=.88); ev('nd_train', T0['f7c'] + .8, -14, 3.2, rate=.8)
    bed('nd_fire', 'f8', 'f10', -16, rate=.85); ev('nd_tank', T0['f8'] + .2, -13, 7.); ev('nd_tank', T0['f8b'] + 2., -14, 5.6, rate=.85, fi=.2); ev('nd_col', T0['f8b'] + .6, -16, 5.4); ev('nd_col', T0['f9'] + .2, -17, 3., rate=.8)
    bed('nd_f12', 'f10', 'f12', -15, fi=.02, fo=.4); ev('nd_blast', T0['f10'], -17, 3., rate=.8); ev('nd_tower', T0['f11b'] + .8, -14, 3.4, rate=.75); ev('nd_tower', sim('f10', 45), -13, 5.6); ev('nd_tower', T0['f10b'] + .5, -12, 6.4, rate=.9); ev('nd_tower', T0['f11'] + .3, -13, 6., rate=.8)
    bed('nd_f12', 'f12', 'f12c', -14, rate=.9, fi=.2); bed('nd_f12', 'f12c', 'space', -13, rate=.82, fi=.4, fo=.03); [ev('nd_tower', T0[k] + .4, d, 5., rate=r, fi=.2) for k, d, r in (('f12', -15, .85), ('f12b', -14, .75), ('f12c', -13, .8), ('f12d', -12, .7), ('f12e', -13, .65))]
    bed('nd_f3', 'space', None, -20, fi=.02, fo=.25); bed('nd_orbit', 'space', None, -22, fi=.02, fo=.3); ev('nd_f12', T0['space'], -18, F.TOTAL - T0['space'], lp=5200, fi=.02, fo=.3)
    for n, f, w in I: ev('nd_blast', sim(n, f), -11 - 2.5 * w, 3.6 - .5 * w, rate=(1., .92, .84, 1.07)[f % 4])
    BED = ('nd_calm', 'nd_f1', 'nd_f3', 'nd_fire', 'nd_f12', 'nd_orbit'); [c[3].update(flat=1) for c in C if c[1] in BED]
    mix(C, F.TOTAL, 'out/nd/mix.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'sound': sound()
    if m == 'still': V, P = voice(); I = [cv2.resize(letter(grade(get(int(n))), int(n), P), (640, 360), interpolation=cv2.INTER_AREA) for n in sys.argv[2].split(',')]; I += [I[0] * 0] * (-len(I) % 3); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + 3]) for k in range(0, len(I), 3)])[..., ::-1], [1, 88])
    if m == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); V, P = voice(); a, b = F.N * k // n, F.N * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '18M', '-bufsize', '30M', '-pix_fmt', 'yuv420p', '-threads', '1', f'out/nd/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(letter(grade(get(f)), f, P).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait()
    if m == 'join':
        import glob; L = sorted(glob.glob('out/nd/p??.mp4')); open('out/nd/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/nd/list.txt', '-i', 'out/nd/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
