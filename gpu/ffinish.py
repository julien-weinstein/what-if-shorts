# Long-form #13: lettering, colour, shake, sound, film.   python3 gpu/ffinish.py still 10,200 OUT.jpg | sound | part K N | join
import sys, os, json, re, subprocess, math; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import ffilm as F; W, H = 1920, 1080; IN = os.environ.get('FD', 'out/fc/f'); OUT = 'videos/long-13-fast-car.mp4'; TOTAL = F.TOT / 30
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
KM = dict(hundred='100', twohundred='200', fourhundred='400', sixhundred='600', eighthundred='800', sound='1,500', wall='3,000', tower='10,000', suburb='20,000', towers='28,000', pyramid='50,000', city='100,000', cityafter='100,000', cooling='300,000', million='1,000,000')
LS = dict(one='1 %', ten='10 %', tencity='10 %', fifty='50 %', ninety='90 %', ninetynine='99 %', closer='99.99 %', burn='99.99 %', moon='99.99 %', end='99.99 %')
@lru_cache(None)
def plan(env):
    p = f'out/fc/{env}/geo.npz'
    if os.path.exists(p): return np.load(p)['plan'].astype(float)
    p = f'out/fc/{env}/mesh.npz'; return np.full(400, float(np.load(p)['slow'])) if os.path.exists(p) else None
def pace(n):      # what the screen says about time
    i, s = F.FR[n]; q = F.S[i]; e = q['env']
    if e[:2] == 'ct': return 'REAL TIME'
    if e[0] == 'p' and e[1:].isdigit(): return 'flash: real time  ·  fires: sped up'
    p = plan(e)
    if p is None or q['sc'] == 'title' or q['sc'] == 'tower' and i > 0 and F.S[i - 1]['sc'] == 'tower' and F.S[i]['f0'] == 140 and s < 24: return ''      # the voice is still saying how much the shot before was slowed
    x = p[int(min(max(q['f0'] + s * q['rate'], 0), len(p) - 1))] / q['rate']; return 'REAL TIME' if x < 1.15 else f'slowed {x:.0f} times' if x >= 2.5 or abs(x - round(x)) < .06 else f'slowed {x:.1f} times'
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .15 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None] * (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .30)[..., None]
def hits():      # when something big happens, how hard the camera shakes, how long
    return [(at('title', 1, 9), 10, .5), (at('hundred', 1, 13), 9, .4), (at('hundred', 1, 30), 9, .4), (at('hundred', 1, 48), 9, .4), (at('twohundred', 1, 5), 12, .5), (at('fourhundred', 0, 11), 12, .8), (at('sixhundred', 1, 3), 12, 1.), (at('sixhundred', 2, 66), 10, .8), (at('eighthundred', 0, 6), 14, .8), (at('sound', 0, 24), 9, .5), (at('sound', 2, 66), 9, .5), (at('wall', 0, 27), 18, .6), (at('tower', 0, 27), 12, 1.), (at('tower', 1, 150), 14, 1.), (at('suburb', 0, 0), 14, .8), (at('towers', 1, 111), 16, 1.2), (at('towers', 1, 300), 10, 2.), (at('pyramid', 1, 66), 20, 1.6), (T0['city'] + .03, 20, 1.2), (T0['cooling'] + .1, 18, 1.4), (T0['million'] + .03, 24, 1.6), (T0['tencity'] + .8, 20, 2.)]
HIT = hits()
def grade(im, n):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; t = n / 30; a = sum(A * math.exp(-(t - h) / L * 2.2) for h, A, L in HIT if 0 <= t - h < 2.5 * L)
    if a > .3: a = min(a, 24); r = np.random.default_rng(n); g = lambda f, p: math.sin(t * f * 6.283 + p) + .6 * math.sin(t * f * 1.9 * 6.283 + p * 2.1); k = 1 + 2.4 * a / W; x = cv2.warpAffine(x, np.float32([[k, 0, W / 2 * (1 - k) + a * .7 * g(6.1, 1.)], [0, k, H / 2 * (1 - k) + a * .7 * g(7.3, 4.)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = x[..., ::-1].astype('f4') / 255; b = cv2.GaussianBlur(cv2.resize(np.clip(x - .74, 0, 1), (480, 270)), (0, 0), 9); x = x + cv2.resize(b, (W, H)) * .3; g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.12, 0, 1); x = x + .20 * (x * x * (3 - 2 * x) - x); return np.clip(x * VIG * 255, 0, 255).astype('u1')
def letter(im, n, P):
    t = n / 30; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l); sc = F.S[F.FR[n][0]]['sc']
    def T(x, y, s, z, c=WT, a=1., an='mm', st=.07): d.text((x, y), s, font=FT(round(z)), fill=(*c, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, int(235 * a)))
    if sc == 'title': T(W / 2, 96, 'WHAT IF A CAR COULD NEVER BREAK', 76); T(W / 2, 200, 'AND NEVER STOPPED SPEEDING UP?', 92, YL)
    elif sc in KM or sc in LS:
        s, u = (KM[sc], 'km/h') if sc in KM else (LS[sc], 'of light speed'); X = 80 if sc not in ('moon', 'end') else W - 102 - FT(104).getlength(s) - FT(52).getlength(u); T(X, 66, s, 104, YL, 1, 'lt'); T(X + FT(104).getlength(s) + 22, 66 + 104 * .74, u, 52, WT, 1, 'ls'); p = pace(n); p and T(82, 182, p, 36, WT, .92, 'lt')
    if sc != 'title':
        for a, b, x in P:
            if a <= t < b: T(W / 2, H - 88, x, 54 if len(x) < 52 else 46, st=.11)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
GAIN = {686: .82, 705: 1.62, 707: 1.6}      # single frames in the supermarket that the ceiling lamps left too dark or too bright
def one(n): i = cv2.imread(f'{IN}/{n:05d}.jpg'); return i if n not in GAIN else np.clip(255 * np.clip(i / 255., 0, 1) ** (1 / 1.0) * GAIN[n], 0, 255).astype('u1')
LONG = {q['a'] for q in F.S} & {0, 42, 198, 648, 4656}      # shots that flickered (gpu/flashmap.py): exposure three times as long, never across a cut
def get(n):
    q = F.S[F.FR[n][0]]
    if q['a'] not in LONG: return one(n)
    return np.mean([one(min(max(n + d, q['a']), q['a'] + q['n'] - 1)).astype('f4') for d in (-1, 0, 1)], 0).astype('u1')
def sound():
    from realmix import mix; o = dict; C = []
    for v in F.V: C.append((v['at'] - .04, 'long/fast-car/' + v['file'], 1, o(at=max(0, v['s'] - .04), len=v['e'] - v['s'] + .16, fade_in=.02, fade_out=.06, rms=-16.5, voice=1)))
    def bed(n, a, b, db, **k): C.append((a, n, 1, o(len=b - a + .15, rms=db, flat=1, fade_in=k.pop('fi', .1), fade_out=k.pop('fo', .15), **k)))
    def ev(n, t, db, L, **k):      # an event, and once more without its lowest part, so that a phone plays it too
        C.append((t, n, 1, o(len=L, rms=db, fade_in=k.get('fi', .005), fade_out=k.get('fo', .8), **{q: v for q, v in k.items() if q not in ('fi', 'fo')}))); C.append((t, n, 1, o(len=L, rms=db - 3, hp=220, fade_in=k.get('fi', .005), fade_out=k.get('fo', .8), **{q: v for q, v in k.items() if q not in ('fi', 'fo')})))
    E = lambda s: END[s]; S = lambda s, i: SH[s][i]['a'] / 30
    ev('fc_glasstower', 0, -14, 1.5, at=.3, fo=.1); ev('fc_train', S('title', 1), -14, 1.4, fo=.1); ev('fc_cars', S('title', 2), -15, 1.75, fo=.1)
    bed('fc_drive', T0['hundred'], at('hundred', 1, 98), -19); ev('fc_cars', at('hundred', 1, 12), -14, 3.2); ev('fc_cars', at('hundred', 2, 14), -15, 4.4, rate=.8, at=1.); bed('fc_drive', S('hundred', 2), E('hundred'), -27)
    bed('fc_drive', T0['twohundred'], at('twohundred', 1, 6), -17); ev('fc_house', at('twohundred', 1, 4.5), -13, 2.3); bed('bg_dust', at('twohundred', 1, 6), E('twohundred'), -26); ev('fc_house', at('twohundred', 2, 9), -14, 4., rate=.8)
    bed('fc_fast', T0['fourhundred'], S('fourhundred', 1), -19); ev('fc_market', at('fourhundred', 0, 11), -13, 2.9); bed('fc_fast', S('fourhundred', 1), E('fourhundred'), -26); ev('fc_market', S('fourhundred', 1) + .3, -14, 3.6, rate=.85, fi=.2)
    bed('fc_fast', T0['sixhundred'], S('sixhundred', 1), -17); ev('fc_jet', at('sixhundred', 1, 4), -13, 4.3, at=.6); bed('co_wind', S('sixhundred', 1), E('sixhundred'), -27); ev('fc_jet', S('sixhundred', 2), -14, 3.6, rate=.8, fi=.1, at=1.)
    bed('fc_fast', T0['eighthundred'], at('eighthundred', 0, 6), -16); ev('fc_train', at('eighthundred', 0, 5.5), -12, 3.4); bed('co_wind', at('eighthundred', 0, 6), E('eighthundred'), -27); ev('fc_train', at('eighthundred', 1, 6), -14, 4.2, rate=.8)
    bed('fc_fast', T0['sound'], S('sound', 1), -20); ev('fc_boom', at('sound', 0, 26), -12, 3.); ev('fc_windows', at('sound', 0, 30), -19, 3.4); bed('co_city', S('sound', 1), E('sound'), -26); ev('fc_windows', S('sound', 1) + .5, -18, 4.2, rate=.85); ev('fc_boom', S('sound', 2), -13, 4.); ev('fc_windows', S('sound', 2) + .4, -20, 3.8)
    bed('co_wind', T0['wall'], E('wall'), -25); ev('fc_wall', at('wall', 0, 26), -11, 3.); ev('fc_wall', at('wall', 1, 30), -12, 4.6, rate=.85)
    bed('co_city', T0['tower'], E('tower'), -25); ev('fc_wall', at('tower', 0, 26), -13, 3.6, rate=.6); ev('fc_glasstower', S('tower', 1), -12, 4.8); ev('fc_windows', S('tower', 1) + .8, -23, 5., rate=.8); ev('fc_glasstower', S('tower', 2), -15, 4.2, rate=.8, at=.8, fi=.2)
    bed('co_birds', T0['suburb'], T0['suburb'] + .15, -26); ev('fc_suburb', T0['suburb'], -11, 4.4, at=1.4); ev('fc_suburb', S('suburb', 1), -13, 4., rate=.85, at=1.2)
    bed('co_city', T0['towers'], E('towers') - 4., -25); ev('fc_wall', at('towers', 0, 91), -12, 3.4, rate=.55); ev('fc_collapse', S('towers', 1), -12, 8.8, at=1.5); ev('fc_windows', S('towers', 1) + .2, -22, 4., rate=.8); bed('fc_fast', S('towers', 2), E('towers'), -24, lp=500, fo=1.2)
    bed('co_wind', T0['pyramid'], E('pyramid'), -25); ev('fc_wall', at('pyramid', 0, 7), -13, 2.2, rate=.6); ev('fc_stone', S('pyramid', 1), -10, 7.6); ev('fc_collapse', S('pyramid', 1) + 1.2, -17, 6.3, at=3.)
    ev('fc_pass', T0['city'], -10, S('city', 1) - T0['city'] + .2, at=3.2); ev('fc_shock', T0['city'] + .4, -14, 4.4, at=1.); ev('fc_collapse', S('city', 1), -14, E('cityafter') - S('city', 1) + .1, at=2.); ev('fc_shock', S('cityafter', 0), -14, 4.8, at=1.)
    ev('fc_pass', T0['cooling'], -10, 6., at=3.3); ev('fc_collapse', T0['cooling'] + .6, -13, 5.4, at=3.)
    ev('fc_pass', T0['million'], -9, 4.6, at=3.3, rate=.8); ev('fc_shock', T0['million'] + .3, -12, 4.3, at=1.); ev('fc_shock', S('million', 1), -11, 4.4, at=.9, rate=.8); ev('fc_collapse', S('million', 1), -15, 4.4, at=3.)
    for s, r, db in (('one', .8, -13), ('ten', .75, -12), ('fifty', .7, -11), ('ninety', .65, -11), ('ninetynine', .6, -10)): ev('fc_pass', T0[s] + .2, db, E(s) - T0[s] - .2, rate=r, at=3.35, fo=1.2); bed('fc_sky', T0[s], E(s), -22, hp=60); bed('fc_shock', T0[s] + .5, E(s), -24, rate=.6)
    bed('co_wind', T0['tencity'], T0['tencity'] + 1., -24); ev('fc_shock', T0['tencity'] + .5, -10, 6.9, at=.6); ev('fc_collapse', T0['tencity'] + 1.4, -13, 6., at=3.)
    bed('fc_cabin', T0['closer'], S('closer', 1), -24, hp=60); bed('co_wind', T0['closer'], S('closer', 1), -30, lp=900); ev('fc_pass', S('closer', 1) + .2, -8, 5., rate=.55, at=3.35); bed('fc_sky', S('closer', 1), E('burn'), -18, hp=60); bed('fc_shock', S('closer', 1) + .6, E('burn'), -20, rate=.55, fo=.8)
    bed('fc_cabin', T0['moon'], TOTAL, -23, hp=60, fo=1.5); bed('co_wind', T0['moon'], TOTAL, -31, lp=900, fo=1.5)
    bed('co_wind', 0, T0['one'], -28, hp=450); bed('fc_sky', T0['one'] - .1, TOTAL, -26, hp=450)      # always something a phone can play
    mix(C, TOTAL, 'out/fc/mix.wav')
if __name__ == '__main__':
    m = sys.argv[1]; P = phrases()
    if m == 'sound': sound()
    if m == 'still': I = [cv2.resize(letter(grade(get(int(n)), int(n)), int(n), P), (640, 360), interpolation=cv2.INTER_AREA) for n in sys.argv[2].split(',')]; I += [I[0] * 0] * (-len(I) % 3); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + 3]) for k in range(0, len(I), 3)])[..., ::-1], [1, 88])
    if m == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = F.TOT * k // n, F.TOT * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-threads', '1', f'out/fc/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(letter(grade(get(f), f), f, P).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait()
    if m == 'join':
        import glob; L = sorted(glob.glob('out/fc/p??.mp4')); open('out/fc/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/fc/list.txt', '-i', 'out/fc/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
