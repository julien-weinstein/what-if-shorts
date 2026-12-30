# Long-form #15: lettering, map lines, colour, shake, sound, film.   python3 gpu/t2post.py still 10,200 OUT.jpg | sheet STEP OUT.jpg A B | sound | part K N | join      env FD = folder of frames
import sys, os, json, re, subprocess, math; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import t2film as F, t2air as A; W, H = 1920, 1080; IN = os.environ.get('FD', 'out/tt/f'); OUT = 'videos/long-15-two-trains.mp4'; PL = json.load(open(H0 + '/t2places.json'))
S = F.shots(); TOT = S[-1]['i0'] + S[-1]['n']; TOTAL = TOT / 30; FR = [(s, k) for s in S for k in range(s['n'])]; BY = {s['id']: s for s in S}
def voices():
    o = [(n, *F.VO[n], next(s['voice'] for s in S if s['scene'] == n)) for n in dict.fromkeys(s['scene'] for s in S)]
    return o + [(w, *F.VO[w], next(s['voice'] for s in S if s['scene'] == n) + d) for n, w, d in F.EXTRA]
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
def trip(k): s = 1145e3 / 2 / (k / 3.6) * 1.; return f'{s * 1000:.0f} thousandths of a second' if s < .1 else f'{s:.1f} seconds' if s < 10 else f'{s:.0f} seconds' if s < 100 else f'{s / 60:.0f} minutes' if s < 5400 else f'{int(s / 3600)} h {round(s % 3600 / 60)} min'
def pace(s):      # how the shot plays
    q, r = s['set'], s['rate']
    if q == 'map' or q == 'sky' or r == 0: return ''
    if q[0] == 't': x = r * 30 * float(MF(q[1:]))
    elif q[0] == 'z': x = r * 30 * (F.unit(s)[1] if s['o'].get('rel') else 1)
    else: x = s['o'].get('tr', r / 30) * 30
    return 'real time' if .85 < x < 1.15 else f'slowed down {1 / x:.0f} times' if x < .67 else 'slow motion' if x < .85 else f'sped up {x:.0f} times' if x >= 1.5 else 'real time'
MF = lru_cache(None)(lambda k: np.load(f'out/tt/{k}/mesh.npz')['FT'])
def hits():      # film time, how hard, how long
    o = []
    for i, s in enumerate(S):
        t, q = s['t'], s['set']; f0, r = s['f0'], s['rate']
        if q[0] in 'tz' and s['crash']:
            g = min(1.6, .5 + .07 * s['crash'])
            if r and f0 < 0 <= f0 + r * s['n']: o.append((t - f0 / r / 30, 13 * g, 1. + .06 * s['crash']))
            elif s['id'][-2:] != '_0' and q[0] == 't': o.append((t, 6 * g, .8))
        elif q[0] in 'chnfos' and q != 'sky' and s['o'].get('t0') and 'tr' not in s['o']:
            a = ARR.get(q, 45); u = (a - f0) / r / 30; o.append((t + max(0, u), 14 if u >= 0 else 9, 1.6)) if u * 30 < s['n'] else None
    return o + [(0, 9, .7), (1.5, 9, .8), (3., 8, 1.)]
ARR = dict(farm=22, orw=48, sub=45, c5=45, c103=92, h32=70, n79=70)      # moment the front reaches the middle of the picture
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .13 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None] * (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .28)[..., None]
HIT = hits()
def grade(im, n):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; t = n / 30; a = sum(q * math.exp(-(t - h) / L * 2.2) for h, q, L in HIT if 0 <= t - h < 2.5 * L); s, _ = FR[n]
    if a > .3 and s['set'] != 'map': a = min(a, 24); g = lambda f, p: math.sin(t * f * 6.283 + p) + .6 * math.sin(t * f * 1.9 * 6.283 + p * 2.1); k = 1 + 2.4 * a / W; x = cv2.warpAffine(x, np.float32([[k, 0, W / 2 * (1 - k) + a * .7 * g(6.1, 1.)], [0, k, H / 2 * (1 - k) + a * .7 * g(7.3, 4.)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = x[..., ::-1].astype('f4') / 255; b = cv2.GaussianBlur(cv2.resize(np.clip(x - .78, 0, 1), (480, 270)), (0, 0), 9); x = x + cv2.resize(b, (W, H)) * .25; g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.14, 0, 1); x = x + .22 * (x * x * (3 - 2 * x) - x); return np.clip(x * VIG * 255, 0, 255).astype('u1')
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def letter(im, n, P):
    t = n / 30; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l); s, k = FR[n]; c = F.cam(s, k / max(1, s['n'] - 1)); w = k / 30; sc, o = s['scene'], s['o']; f = s['f0'] + s['rate'] * k
    def T(x, y, q, z, c=WT, a=1., an='mm', st=.07): d.text((x, y), q, font=FT(round(z)), fill=(*c, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, int(235 * a)))
    px = lambda p: A.project(p, c, W, H)
    def dot(p, r, c_, a=1.): x, y, z = px(p); z > 0 and d.ellipse([x - r, y - r, x + r, y + r], fill=(*c_, int(255 * a)), outline=(*INK, int(255 * a)), width=max(2, int(r / 6)))
    def name(p, q, z=44, c_=WT, dy=-46, r=10, a=1.): x, y, _ = px(p); dot(p, r, c_, a); T(min(W - 180, max(180, x)), y + dy, q, z, c_, a)
    if s['set'] == 'map':
        hole = o.get('hole'); u = f if s['rate'] else (1. if hole else 0.); CH, NY = PL['chicago'], PL['newyork']; line = lambda a, b, c_, wd, al=255: d.line([v for q in np.linspace(0, 1, 60) for v in px([a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q])[:2]], fill=(*c_, al), width=wd, joint='curve')
        ap = 1. if sc != 'map' else ease((w - .1) / .35); e = min(1., max(0., u)); line(CH, NY, INK, 13, 150); line(CH, NY, (235, 235, 235), 5, 190); P1 = [CH[0] * (1 - e), CH[1] * (1 - e)]; P2 = [NY[0] * (1 - e), NY[1] * (1 - e)]
        if e > 0: line(CH, P1, OR, 11); line(NY, P2, BL, 11)
        name(CH, 'CHICAGO', 54, OR, -52, 13); name(NY, 'NEW YORK', 54, BL, -52, 13)
        if e < 1: dot(P1, 19, OR); dot(P2, 19, BL)
        if u >= 1 and not hole: q = min(1, (u - 1) / .06); dot([0, 0], 20 + 26 * (1 - q), YL); T(*[v + dv for v, dv in zip(px([0, 0])[:2], (0, 74))], 'OHIO', 62, YL)
        if sc == 'lastb': T(W / 2, px([0, 0])[1] - 40, '', 60)
        if o.get('clock') and s['rate']: v = min(1, e) * o['clock']; T(W / 2, 214, f'{v:.0f} s' if o['clock'] > 9 else f'{v:.1f} s', 96, YL)
        if o.get('wait'):
            T(W / 2, 214, '0.0000 s', 96, YL)
    if o.get('names'):
        for q, z in (('chicago', 'CHICAGO'), ('cleveland', 'CLEVELAND'), ('newyork', 'NEW YORK')):
            x, y, zc = px(PL[q]); zc > 0 and -50 < x < W + 50 and 60 < y < H - 160 and name(PL[q], z, 44, OR if q == 'chicago' else WT, -44, 9)
    if s['set'] in ('z15', 'z18', 'z20', 'z21'):
        L = dict(z15=(('cleveland', 'Cleveland'),), z18=(('cleveland', 'Cleveland'), ('pittsburgh', 'Pittsburgh'), ('columbus', 'Columbus')), z20=(('cleveland', 'Cleveland'), ('columbus', 'Columbus'), ('detroit', 'Detroit'), ('pittsburgh', 'Pittsburgh'))).get(s['set'], (('cleveland', 'Cleveland'), ('columbus', 'Columbus'), ('cincinnati', 'Cincinnati'), ('toledo', 'Toledo'), ('pittsburgh', 'Pittsburgh'), ('detroit', 'Detroit')))
        cr = A.Crash(int(s['set'][1:])); fs = f * (F.unit(s)[1] if o.get('rel') else 1); fr = cr.front(fs) if fs > 0 else 0
        for q, z in L:
            x, y, zc = px(PL[q]); gone = math.hypot(*PL[q]) < fr
            if zc > 0 and 60 < x < W - 60 and (y > 330 or x > 760) and 50 < y < H - 170: name(PL[q], z, 34, (255, 120, 90) if gone else WT, -32, 7, ease(w / .3) * (.75 if gone else 1.))
    if sc == 'title': T(W / 2, 96, 'WHAT IF TWO TRAINS CRASHED', 84); T(W / 2, 212, 'TWICE AS FAST... 24 TIMES?', 112, YL)
    elif s['crash']:
        v = F.KMH[s['crash']]; z = 104 if v < 1e6 else 92; pop = 1 + .22 * max(0, 1 - (t - next(q['t'] for q in S if q['scene'] == sc)) / .22) if sc not in ('e838b', 'e838c') else 1; T(70, 56, f'{v:,} km/h', z * pop, YL, 1, 'lt'); T(73, 170, f'{v * .621371:,.0f} mph' + (f'   ·   {v / 1.0792528e9 * 100:.0f} % of the speed of light' if s['crash'] >= 23 else ''), 40, WT, .95, 'lt'); q = pace(s); q and T(73, 224, q, 30, (205, 215, 225), .9, 'lt')
    if sc != 'title':
        for a, b, x in P:
            if a <= t < b: T(W / 2, H - 88, x, 54 if len(x) < 52 else 44, st=.11)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
LONG = {}      # first frame of a shot that flickers -> weights of a longer exposure
LONG.update(json.load(open(H0 + '/t2long.json'))) if os.path.exists(H0 + '/t2long.json') else None
def one(n):
    p = f'{IN}/{n:05d}.jpg'; a = cv2.imread(p) if os.path.exists(p) else None
    if a is None and os.environ.get('NEAR'):
        i = next((n + e for e in sorted(range(-30, 31), key=abs) if os.path.exists(f'{IN}/{n + e:05d}.jpg')), None); a = cv2.imread(f'{IN}/{i:05d}.jpg') if i is not None else None
    if a is None: raise SystemExit(f'frame {n} is missing')
    return a
def get(n):
    s, k = FR[n]; w = LONG.get(s['id'])
    if not w: return one(n)
    return (sum(q * one(min(max(n + e, s['i0']), s['i0'] + s['n'] - 1)).astype('f4') for e, q in zip((-2, -1, 0, 1, 2), w) if q) / sum(w)).astype('u1')
def full(n, P): return letter(grade(get(n), n), n, P)
if __name__ == '__main__':
    m = sys.argv[1]; P = phrases()
    if m in ('still', 'sheet'):
        N = [int(v) for v in sys.argv[2].split(',')] if m == 'still' else list(range(int(sys.argv[4]), min(TOT, int(sys.argv[5])), int(sys.argv[2]))); w = 640 if m == 'still' else 384; I = [cv2.resize(full(n, P), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for n in N]; c = 3 if m == 'still' else 5; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)])[..., ::-1], [1, 88])
    if m == 'sound': import t2sound; t2sound.make()
    if m == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = TOT * k // n, TOT * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '11M', '-bufsize', '22M', '-pix_fmt', 'yuv420p', '-threads', '1', f'out/tt/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(full(f, P).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait(); print('PART', k, b - a)
    if m == 'join':
        import glob; L = sorted(glob.glob('out/tt/p??.mp4')); open('out/tt/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/tt/list.txt', '-i', 'out/tt/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
