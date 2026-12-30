# Long-form #14: lettering, colour, shake, sound, film.   python3 gpu/jfinish.py still 10,200 OUT.jpg | sound | part K N | join
import sys, os, json, re, subprocess, math; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import jfilm as F; W, H = 1920, 1080; IN = os.environ.get('FD', 'out/jj/f'); OUT = 'videos/long-14-jumbo-jet.mp4'; TOTAL = F.TOT / 30
T0 = {}; END = {}
for q in F.S: T0.setdefault(q['sc'], q['a'] / 30); END[q['sc']] = (q['a'] + q['n']) / 30
SH = {}
for q in F.S: SH.setdefault(q['sc'], []).append(q)
def at(sc, i, m): q = SH[sc][i]; return (q['a'] + max(0., (m - q['f0']) / q['rate'])) / 30      # film time of a moment of the simulation
def phrases():
    P = []
    for v in F.V:
        cur = []; t = v['at'] - v['s']; ws = v['words']
        for j, w in enumerate(ws):
            cur.append(w)
            if re.search(r'[.?!]$', w[0]) or j == len(ws) - 1 or (w[0][-1] in ',' and len(' '.join(x[0] for x in cur)) > 34): P.append([t + cur[0][1], t + cur[-1][2] + .35, ' '.join(x[0] for x in cur)]); cur = []
    for a, b in zip(P, P[1:]): a[1] = min(a[1], b[0])
    return [(a, b, x.replace('T N T', 'TNT')) for a, b, x in P]
FT = lru_cache(None)(lambda z: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', int(z)))
YL, WT, INK = (255, 214, 64), (255, 255, 255), (16, 16, 26)
SIZE = dict(k1=('NORMAL SIZE', '70 m'), k3=('3x', '210 m'), k5=('5x', '350 m'), k10=('10x', '700 m'), k30=('30x', '2.1 km'), k100=('100x', '7 km'), k300=('300x', '21 km'), k1000=('1,000x', '70 km'), orb=('10,000x', '700 km'))
FAST = dict(k30=2, k100=3, k300=5, k1000=10, orb=30)
def pace(q): x = FAST.get(q['env'], 1) * q['rate']; return 'REAL TIME' if x == 1 else f'sped up {x:.0f} times'
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .15 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None] * (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .30)[..., None]
def hits():      # when something big happens, how hard the camera shakes, how long
    return [(0, 8, .6), (T0['one'] + 2.9, 7, .8), (at('one', 2, 205), 9, .5), (at('one', 2, 238), 13, 1.2), (at('three', 0, 58), 8, .7), (at('three', 2, 168), 10, .6), (at('three', 2, 196), 14, 1.4), (at('five', 0, 52), 9, .7), (at('five', 1, 96), 11, .6), (at('five', 1, 126), 11, .6), (at('five', 2, 176), 17, 1.5), (at('ten', 0, 60), 12, 1.), (T0['ten'] + 3.4, 8, 2.4), (T0['tenb'] + .1, 14, 2.4), (SH['tenb'][2]['a'] / 30, 9, 2.), (at('thirty', 0, 44), 13, 1.), (at('thirty', 1, 60), 12, 2.), (SH['thirty'][2]['a'] / 30, 13, 2.4), (SH['thirty'][3]['a'] / 30, 11, 2.), (at('hundred', 1, 66), 14, 2.4), (T0['hundredb'], 11, 2.4), (SH['hundredb'][1]['a'] / 30 + .4, 13, 2.4), (at('mount', 1, 96), 12, 2.), (at('mountb', 0, 250), 17, 2.6), (SH['mountb'][1]['a'] / 30 + 1.2, 15, 2.6), (at('thousand', 1, 38), 17, 2.8), (T0['thousandb'], 11, 2.4), (SH['thousandb'][1]['a'] / 30 + .5, 11, 2.4), (at('lastb', 0, 40), 13, 2.4), (T0['lastc'] + .1, 7, 2.)]
HIT = hits()
def grade(im, n):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; t = n / 30; a = sum(A * math.exp(-(t - h) / L * 2.2) for h, A, L in HIT if 0 <= t - h < 2.5 * L)
    if a > .3: a = min(a, 24); r = np.random.default_rng(n); g = lambda f, p: math.sin(t * f * 6.283 + p) + .6 * math.sin(t * f * 1.9 * 6.283 + p * 2.1); k = 1 + 2.4 * a / W; x = cv2.warpAffine(x, np.float32([[k, 0, W / 2 * (1 - k) + a * .7 * g(6.1, 1.)], [0, k, H / 2 * (1 - k) + a * .7 * g(7.3, 4.)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = x[..., ::-1].astype('f4') / 255; b = cv2.GaussianBlur(cv2.resize(np.clip(x - .74, 0, 1), (480, 270)), (0, 0), 9); x = x + cv2.resize(b, (W, H)) * .3; g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.12, 0, 1); x = x + .20 * (x * x * (3 - 2 * x) - x); return np.clip(x * VIG * 255, 0, 255).astype('u1')
def letter(im, n, P):
    t = n / 30; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l); sc = F.S[F.FR[n][0]]['sc']
    def T(x, y, s, z, c=WT, a=1., an='mm', st=.07): d.text((x, y), s, font=FT(round(z)), fill=(*c, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, int(235 * a)))
    if sc == 'title': T(W / 2, 92, 'WHAT IF A JUMBO JET KEPT GETTING BIGGER', 70); T(W / 2, 192, 'AND HAD TO CRASH-LAND?', 98, YL)
    else:
        q = F.S[F.FR[n][0]]; s, m = SIZE[q['env']]; kmh = f"{ {241: 240, 418: 420, 539: 540, 763: 760, 1321: 1300, 2412: 2400, 4178: 4200, 7627: 7600, 24120: 24000}[F.KMH[q['env']]]:,}"; z = 104 if s[0] != 'N' else 72; T(80, 66 if z > 80 else 84, s, z, YL, 1, 'lt'); T(82, 186, f'{m} long  ·  landing at {kmh} km/h', 38, WT, .95, 'lt'); T(82, 236, pace(q), 32, (205, 215, 225), .9, 'lt')
    if sc != 'title':
        for a, b, x in P:
            if a <= t < b: T(W / 2, H - 88, x, 54 if len(x) < 52 else 46, st=.11)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
def one(n): a = cv2.imread(f'{IN}/{n:05d}.jpg'); return a if a.shape[1] == 1267 else cv2.resize(a, (1267, 712), interpolation=cv2.INTER_CUBIC)      # frames came in two sizes
LONG = {F.S[i]['a']: (.4, 1, 1, 1, .4) if i in (5, 15, 19, 22) else (0, 1, 1, 1, 0) for i in (0, 1, 5, 14, 15, 16, 19, 21, 22, 24, 26, 27, 28)}      # shots that flicker (gpu/jscan.py): longer exposure
def get(n):
    q = F.S[F.FR[n][0]]
    if q['a'] not in LONG: return one(n)
    w = LONG[q['a']]; return (sum(k * one(min(max(n + d, q['a']), q['a'] + q['n'] - 1)).astype('f4') for d, k in zip((-2, -1, 0, 1, 2), w) if k) / sum(w)).astype('u1')
def sound():
    from realmix import mix; o = dict; C = []
    for v in F.V: C.append((v['at'] - .04, 'long/big-jet/' + v['file'], 1, o(at=max(0, v['s'] - .04), len=v['e'] - v['s'] + .16, fade_in=.02, fade_out=.06, rms=-16.5, voice=1)))
    def bed(n, a, b, db, **k): C.append((a, n, 1, o(len=b - a + .15, rms=db, flat=1, fade_in=k.pop('fi', .1), fade_out=k.pop('fo', .15), **k)))
    def ev(n, t, db, L, **k):      # an event, and once more without its lowest part, so that a phone plays it too
        C.append((t, n, 1, o(len=L, rms=db, fade_in=k.get('fi', .005), fade_out=k.get('fo', .8), **{q: v for q, v in k.items() if q not in ('fi', 'fo')}))); C.append((t, n, 1, o(len=L, rms=db - 3, hp=220, fade_in=k.get('fi', .005), fade_out=k.get('fo', .8), **{q: v for q, v in k.items() if q not in ('fi', 'fo')})))
    E = lambda s: END[s]; S = lambda s, i: SH[s][i]['a'] / 30; Z = lambda s, i: (SH[s][i]['a'] + SH[s][i]['n']) / 30
    def run(n, a, b, db, **k):      # a long event without a gap
        t = a; q = k.pop('step', 6.5)
        while t < b - .3: ev(n, t, db, min(q + .9, b - t + .25), fi=.02 if t == a else .7, fo=.7, **k); t += q
    ev('jj_town', 0, -13, 1.6, at=1., fo=.1); ev('jj_down', S('title', 1), -13, 1.6, at=1., fo=.1, lp=2600); ev('jj_plough', S('title', 2), -13, 2.3, fo=.15); ev('jj_metal', S('title', 2), -16, 2.3, at=1., fo=.15)
    t = at('one', 0, 58); bed('jj_glide', T0['one'], t + .2, -20); ev('jj_touch', t, -13, 3.); run('jj_scrape', t + .4, at('one', 2, 236), -19); ev('jj_crash', at('one', 2, 204), -17, 1.4, at=.4); ev('jj_crash', at('one', 2, 236), -13, Z('one', 2) - at('one', 2, 236) + .1)
    t = at('three', 0, 60); bed('jj_glide', T0['three'], t + .2, -19); ev('jj_touch', t, -12, 3., rate=.85); run('jj_scrape', t + .4, at('three', 2, 176), -18, rate=.85); ev('jj_crash', at('three', 2, 164), -14, 2.5, rate=.85); run('jj_crash', at('three', 2, 192), E('three'), -12, rate=.8, step=4.5)
    t = at('five', 0, 54); bed('jj_glide', T0['five'], t + .2, -19); ev('jj_touch', t, -12, 3., rate=.8); run('jj_scrape', t + .4, at('five', 2, 176), -17, rate=.8); ev('bt_hit', at('five', 1, 96), -13, 2.); ev('bt_hit', at('five', 1, 126), -13, 2., rate=.9); run('jj_down', at('five', 2, 172), E('five'), -12, at=1., lp=2600)
    t = at('ten', 0, 62); bed('jj_glide', T0['ten'], t + .3, -18, rate=.9); ev('jj_touch', t, -12, 3., rate=.7); run('jj_town', t + .2, E('tenb'), -14); run('jj_scrape', t + .5, E('tenb'), -22, rate=.7)
    t = at('thirty', 0, 44); bed('jj_glide', T0['thirty'], t + .3, -18, rate=.8); ev('jj_impact', t, -11, 6.); run('jj_down', t + .3, E('thirty'), -13, lp=2600); run('jj_metal', S('thirty', 1), E('thirty'), -18)
    t = at('hundred', 1, 62); bed('jj_glide', T0['hundred'], t + .3, -18, rate=.7); ev('jj_impact', t, -10, 7., rate=.9); run('jj_down', t + .3, E('hundredb'), -14, rate=.85, lp=2600); run('jj_metal', t + 1., E('hundredb'), -15, rate=.9)
    t = at('mount', 1, 92); bed('jj_glide', T0['mount'], t + .3, -18, rate=.7); run('jj_plough', t, at('mountb', 0, 236), -13); ev('jj_metal', t + .3, -17, 5., rate=.8); run('jj_mount', at('mountb', 0, 232), E('mountb'), -11); run('jj_metal', at('mountb', 0, 240), E('mountb'), -16, rate=.8, at=1.)
    t = at('thousand', 1, 36); bed('jj_glide', T0['thousand'], t + .3, -18, rate=.6); ev('jj_impact', t, -9, 7.5, rate=.8); run('jj_plough', t + .4, E('thousandb'), -13); run('jj_metal', t + 1.2, E('thousandb'), -16, rate=.7); run('jj_mount', t + 1., E('thousandb'), -19, rate=.8, lp=900)
    t = at('lastb', 0, 38); bed('fc_cabin', T0['last'], t + .3, -23, hp=60); bed('jj_glide', T0['last'], t + .3, -27, rate=.6, lp=700); ev('jj_impact', t, -9, 7.5, rate=.7); run('jj_plough', t + .4, T0['end'] + 4., -14); run('jj_metal', t + 1., E('lastc'), -19, rate=.6); bed('jj_impact', T0['sky'], TOTAL, -23, rate=.6, fo=2.); bed('fc_sky', T0['lastc'], TOTAL, -24, hp=60, fo=2.)
    bed('co_wind', 0, T0['last'], -25, hp=450); bed('co_wind', 0, TOTAL, -29, hp=450, at=2.7, rate=.83); bed('fc_sky', T0['last'] - .1, TOTAL, -23, hp=450)      # always something a phone can play
    mix(C, TOTAL, 'out/jj/mix.wav')
if __name__ == '__main__':
    m = sys.argv[1]; P = phrases()
    if m == 'sound': sound()
    if m == 'still': I = [cv2.resize(letter(grade(get(int(n)), int(n)), int(n), P), (640, 360), interpolation=cv2.INTER_AREA) for n in sys.argv[2].split(',')]; I += [I[0] * 0] * (-len(I) % 3); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + 3]) for k in range(0, len(I), 3)])[..., ::-1], [1, 88])
    if m == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = F.TOT * k // n, F.TOT * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-threads', '1', f'out/jj/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(letter(grade(get(f), f), f, P).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait()
    if m == 'join':
        import glob; L = sorted(glob.glob('out/jj/p??.mp4')); open('out/jj/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/jj/list.txt', '-i', 'out/jj/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
