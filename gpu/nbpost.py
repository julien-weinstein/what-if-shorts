# Long-form #16: lettering, colour, shake, sound, film.   python3 gpu/nbpost.py still 10,200 OUT.jpg | sheet STEP OUT.jpg A B | sound | part K N | join      env FD = folder of frames
import sys, os, json, re, subprocess, math; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import nbfilm as F, nbglobe as G; W, H = 1920, 1080; IN = os.environ.get('FD', 'out/nb/g'); OUT = 'videos/long-16-tsar-bomba.mp4';
PD_ = os.environ.get('PARTS', 'out/nb'); S = F.shots(); TOT = S[-1]['i0'] + S[-1]['n']; TOTAL = TOT / 30; FR = [(s, k) for s in S for k in range(s['n'])]; BY = {s['id']: s for s in S}
def voices():
    o = [(n, *F.VO[n], next(s['voice'] for s in S if s['scene'] == n)) for n in dict.fromkeys(s['scene'] for s in S)]
    return o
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
YL, WT, INK, OR, BL = (255, 214, 64), (255, 255, 255), (16, 16, 26), (255, 146, 40), (84, 178, 255)
PLACE = dict(lev=('1 minute', 'Levittown, New York'), jet=('', ''), chi=('28 minutes', 'Chicago'), sr=('', ''), sfo=('1 h 40 min', 'San Francisco'), par=('2 h 22 min', 'Paris'), tun=('3 h 32 min', 'Siberia'), giz=('3 h 39 min', 'Giza'), gizb=('3 h 39 min', 'Giza'), dxb=('4 h 27 min', 'Dubai'), eve=('4 h 55 min', 'Mount Everest'), per=('7 h 34 min', 'Perth, Australia'))
def pace(s):      # how the shot plays
    if s['set'] in ('globe', 'sr'): return ''
    x = 1 / s['slow']; return f'slowed down {1 / x:.0f} times' if x <= .55 else 'slow motion' if x < .9 else 'real time' if x < 1.15 else f'sped up {x:.0f} times' if x >= 1.5 else 'real time'
@lru_cache(None)
def CR_(): import nbair; return nbair.Crash(1)
def hits():      # film time, how hard, how long
    o = []
    for s in S:
        if s['set'] in ('globe', 'air', 'sr'): continue
        u = -s['f0'] / s['rate']; g = 1.6 if s['set'] == 'ny' else .8 if s['set'] in ('jet', 'eve') else 1.
        if 0 <= u < s['n']: o.append((s['t'] + u / 30, 14 * g, 1.5))
        elif s['f0'] > 0: o.append((s['t'], 7 * g, .9))
    return o + [(BY['end_1']['t'] + (G.HALF - BY['end_1']['f0']) / BY['end_1']['rate'] / 30, 9, 1.6)]
CITY = [(40.75, -73.98, ('New York', 'rule', 'back'), 1), (41.88, -87.63, ('Chicago', 'rule'), 1), (45.50, -73.57, ('Montreal', 'rule'), 1), (51.51, -.13, ('London', 'sea'), 1), (48.86, 2.35, ('Paris', 'sea'), 1), (40.42, -3.70, ('Madrid', 'sea'), 1), (41.9, 12.5, ('Rome', 'ring'), 1), (30.04, 31.24, ('Cairo', 'ring'), 1), (6.52, 3.38, ('Lagos', 'ring'), 1), (25.2, 55.27, ('Dubai', 'ring'), 1), (28.61, 77.21, ('Delhi', 'ring'), 1), (19.08, 72.88, ('Mumbai', 'ring'), 1), (-1.29, 36.82, ('Nairobi', 'ring'), 1), (13.76, 100.5, ('Bangkok', 'ring'), 1), (-31.95, 115.86, ('Perth', 'end'), 1)]
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .13 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None] * (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .28)[..., None]
HIT = hits()
def grade(im, n):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; t = n / 30; a = sum(q * math.exp(-(t - h) / L * 2.2) for h, q, L in HIT if 0 <= t - h < 2.5 * L); s, _ = FR[n]
    if a > .3: a = min(a, 24); g = lambda f, p: math.sin(t * f * 6.283 + p) + .6 * math.sin(t * f * 1.9 * 6.283 + p * 2.1); k = 1 + 2.4 * a / W; x = cv2.warpAffine(x, np.float32([[k, 0, W / 2 * (1 - k) + a * .7 * g(6.1, 1.)], [0, k, H / 2 * (1 - k) + a * .7 * g(7.3, 4.)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = x[..., ::-1].astype('f4') / 255; b = cv2.GaussianBlur(cv2.resize(np.clip(x - .78, 0, 1), (480, 270)), (0, 0), 9); x = x + cv2.resize(b, (W, H)) * .25; g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.14, 0, 1); x = x + .22 * (x * x * (3 - 2 * x) - x); return np.clip(x * VIG * 255, 0, 255).astype('u1')
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def letter(im, n, P):
    t = n / 30; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l); s, k = FR[n]; c = F.cam(s, k / max(1, s['n'] - 1)); w = k / 30; sc, o = s['scene'], s['o']; f = s['f0'] + s['rate'] * k
    def T(x, y, q, z, c=WT, a=1., an='mm', st=.07): d.text((x, y), q, font=FT(round(z)), fill=(*c, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, int(235 * a)))
    if sc == 'title': T(W / 2, 104, "WHAT IF THE TSAR BOMBA'S BLAST", 92); T(W / 2, 226, 'NEVER STOPPED?', 128, YL)
    elif s['set'] == 'globe':
        z = f'{int(f)} h {int(f % 1 * 60):02d} min'; T(70, 56, z, 84, YL, 1, 'lt'); T(73, 150, 'after the bomb', 34, WT, .9, 'lt')
        for la, lo, q, h in CITY:
            if h is not None and sc not in q[1:]: continue
            p = G.project(la, lo, (tuple(c[0]), tuple(c[1]), c[2]), W, H); gone = G.dist(la, lo) < (f if f < G.HALF else 99) * G.V
            if p and 60 < p[0] < W - 120 and 210 < p[1] < H - 150: d.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill=(*((255, 120, 90) if gone else WT), 255), outline=(*INK, 255), width=3); T(p[0], p[1] - 34, q[0], 34, (255, 120, 90) if gone else WT, ease(w / .3) * (.75 if gone else 1))
    elif s['set'] in ('ny', 'air'):
        if sc == 'ny' and w + s['t'] > BY['ny_0']['t'] + 1.6: T(70, 56, '100 megatons', 92, YL, 1, 'lt'); T(73, 158, 'New York, 7:30 am' if s['set'] == 'ny' else f'{f:.0f} seconds', 40, WT, .95, 'lt')
        if sc in ('real', 'rule'):      # the fading blast and the one that doesn't, told apart by their labels
            CR = CR_(); km, p = CR.real(f) if sc == 'real' else (CR.front(f), 354.6); z = 5 * p / 7 / 101.325 * 343 / math.sqrt(1 + 6 * p / 7 / 101.325) * 3.6; T(70, 56, 'A REAL BLAST' if sc == 'real' else 'THIS BLAST', 84, WT if sc == 'real' else YL, 1, 'lt'); T(73, 154, f'{km:.0f} km from the bomb', 40, WT, .95, 'lt')
            T(W - 70, 56, f'{round(z, -1):,.0f} km/h' if sc == 'rule' else f'{z:.0f} km/h', 84, WT if sc == 'real' else YL, 1, 'rt'); T(W - 73, 154, 'wind behind the blast', 40, WT, .95, 'rt'); T(W - 73, 208, f'{round(z * .621371, -1 if z > 999 else 0):,.0f} mph', 34, WT, .9, 'rt')
        q = pace(s); s['set'] == 'air' and T(73, 208, q, 30, (205, 215, 225), .9, 'lt')
    elif sc in PLACE and PLACE[sc][0]:
        v = t - next(q['t'] for q in S if q['scene'] == sc); T(70, 56, PLACE[sc][0], 100 * (1 + .22 * max(0, 1 - v / .22)), YL, 1, 'lt'); T(73, 166, PLACE[sc][1], 44, WT, .95, 'lt'); q = pace(s); T(73, 224, q, 30, (205, 215, 225), .9, 'lt')
    elif sc == 'jet': T(73, 60, pace(s), 34, (205, 215, 225), .9, 'lt')
    elif sc == 'sr': T(70, 56, '3,530 km/h', 84, YL, 1, 'lt'); T(73, 150, 'the blast: 2,470 km/h', 38, WT, .95, 'lt')
    if sc == 'rule' and s['set'] == 'globe': T(W - 70, 56, '2,470 km/h', 76, WT, ease((w - 2.2) / .4), 'rt'); T(W - 73, 142, '1,535 mph', 36, WT, .9 * ease((w - 2.2) / .4), 'rt')
    if sc != 'title':
        for a, b, x in P:
            if a <= t < b: T(W / 2, H - 88, x, 54 if len(x) < 52 else 44, st=.11)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
LONG = {}      # first frame of a shot that flickers -> weights of a longer exposure
LONG.update(json.load(open(H0 + '/nblong.json'))) if os.path.exists(H0 + '/nblong.json') else None
def one(n):
    p = f'{IN}/{n:05d}.jpg'; a = cv2.imread(p) if os.path.exists(p) else None
    if a is None and os.environ.get('NEAR'):
        i = next((n + e for e in sorted(range(-30, 31), key=abs) if os.path.exists(f'{IN}/{n + e:05d}.jpg')), None); a = cv2.imread(f'{IN}/{i:05d}.jpg') if i is not None else None
    if a is None: raise SystemExit(f'frame {n} is missing')
    return a
POPS = {BY[i]['i0'] + k: 14 for i, k in json.load(open(H0 + '/nbpops.json'))}; PD = {}      # the front passes the camera there and its thin veil is gone in one frame: let it go over this many frames
def veil(p):
    if p not in PD: g = lambda i: cv2.GaussianBlur(cv2.resize(one(i).astype('f4'), (180, 101), interpolation=cv2.INTER_AREA), (0, 0), 3.5); a = one(p); PD[p] = cv2.resize(g(p - 1) - g(p), a.shape[1::-1], interpolation=cv2.INTER_CUBIC)
    return PD[p]
def get(n):
    s, k = FR[n]; w = LONG.get(s['id'])
    if not w:
        for p, L in POPS.items():
            if p <= n < p + L and n < s['i0'] + s['n']: u = (n - p + 1) / (L + 1); return np.clip(one(n) + veil(p) * (1 - u * u * (3 - 2 * u)) + .5, 0, 255).astype('u1')
        return one(n)
    return (sum(q * one(min(max(n + e, s['i0']), s['i0'] + s['n'] - 1)).astype('f4') for e, q in zip((-2, -1, 0, 1, 2), w) if q) / sum(w)).astype('u1')
def full(n, P): return letter(grade(get(n), n), n, P)
if __name__ == '__main__':
    m = sys.argv[1]; P = phrases()
    if m in ('still', 'sheet'):
        N = [int(v) for v in sys.argv[2].split(',')] if m == 'still' else list(range(int(sys.argv[4]), min(TOT, int(sys.argv[5])), int(sys.argv[2]))); w = 640 if m == 'still' else 384; I = [cv2.resize(full(n, P), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for n in N]; c = 3 if m == 'still' else 5; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)])[..., ::-1], [1, 88])
    if m == 'sound': import nbsound; nbsound.make()
    if m == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = TOT * k // n, TOT * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '11M', '-bufsize', '22M', '-pix_fmt', 'yuv420p', '-threads', '1', f'{PD_}/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(full(f, P).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait(); print('PART', k, b - a)
    if m == 'join':
        import glob; L = sorted(glob.glob(PD_ + '/p??.mp4')); open('out/nb/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/nb/list.txt', '-i', 'out/nb/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
