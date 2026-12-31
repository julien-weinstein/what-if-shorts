# Long-form #17: lettering, colour, shake, sound, film.   python3 gpu/oxpost.py still 10,200 OUT.jpg | sheet STEP OUT.jpg A B | sound | part K N | join      env FD = folder of frames
import sys, os, json, re, subprocess, math; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import oxfilm as F; W, H = 1920, 1080; IN = os.environ.get('FD', 'out/ox/g'); OUT = 'videos/long-17-one-more-proton.mp4'; PD_ = os.environ.get('PARTS', 'out/ox/p')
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
YL, WT, INK = (255, 214, 64), (255, 255, 255), (16, 16, 26)
CARD = dict(dropb=('1 drop', '5 million watts'), house=('1 drop', '5 million watts'), glassb=('1 glass of water', '560 tons of TNT'), melonb=('1 watermelon', '19,000 tons of TNT'), youb=('1 person', '110,000 tons of TNT'), poolb=('1 Olympic pool', '5.6 billion tons of TNT'), burjb=('1 skyscraper', '1 trillion tons of TNT'), peakb=('1 mountain', 'over 1,000 dinosaur asteroids'), lakeb=('1 lake', '100,000 dinosaur asteroids'), allb=('All of it', ''))
BLOW = dict(title_0=11, dropb_0=5, glassb_0=15, melonb_0=16, youb_0=17, poolb_0=9, burjb_0=7, peakb_0=8, lakeb_0=9, allb_0=12)
HIT = [(BY[i]['t'] + max(0, -BY[i]['f0'] / BY[i]['rate'] / 30), q, 1.5) for i, q in BLOW.items()] + [(s['t'], 6, .8) for s in S if s['id'][-1] in '12' and s['scene'] in ('glassb', 'melonb', 'youb')]
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .13 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None] * (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .28)[..., None]
def grade(im, n):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; t = n / 30; a = sum(q * math.exp(-(t - h) / L * 2.2) for h, q, L in HIT if 0 <= t - h < 2.5 * L)
    if a > .3: a = min(a, 24); g = lambda f, p: math.sin(t * f * 6.283 + p) + .6 * math.sin(t * f * 1.9 * 6.283 + p * 2.1); k = 1 + 2.4 * a / W; x = cv2.warpAffine(x, np.float32([[k, 0, W / 2 * (1 - k) + a * .7 * g(6.1, 1.)], [0, k, H / 2 * (1 - k) + a * .7 * g(7.3, 4.)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = x[..., ::-1].astype('f4') / 255; g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.10, 0, 1); x = x + .18 * (x * x * (3 - 2 * x) - x); return np.clip(x * VIG * 255, 0, 255).astype('u1')
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def letter(im, n, P):
    t = n / 30; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l); s, k = FR[n]; sc = s['scene']; f = s['f0'] + s['rate'] * k; t0 = min(q['t'] for q in S if q['scene'] == sc)
    def T(x, y, q, z, c=WT, a=1., an='mm', st=.07): d.text((x, y), q, font=FT(round(z)), fill=(*c, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, int(235 * a)))
    if sc == 'title': T(W / 2, 104, 'WHAT IF OXYGEN HAD', 92); T(W / 2, 226, 'ONE MORE PROTON?', 128, YL)
    elif s['set'] == 'atom':      # which atom this is; the count follows the picture
        if s['o'].get('back'): new = f + 6.2 > 11.55; q, z = ('Oxygen', '8 protons, 9 neutrons') if new else ('Fluorine', '9 protons, 8 neutrons'); m = (11.55 - 6.2) / s['rate'] / 30 + BY['twist_0']['t']
        else: new = f > 4.6; q, z = ('Fluorine', '9 protons, 8 neutrons') if new else ('Oxygen', '8 protons, 8 neutrons'); m = s['t'] + (4.6 - s['f0']) / s['rate'] / 30
        T(70, 56, q, 100 * (1 + .22 * max(0, 1 - (t - m) / .22) * (new and t >= m)), YL, 1, 'lt'); T(73, 166, z, 44, WT, .95, 'lt')
    elif sc in CARD and t - t0 > .45 and CARD[sc][0]: v = t - t0 - .45; T(70, 56, CARD[sc][0], 92 * (1 + .22 * max(0, 1 - v / .22)), YL, 1, 'lt'); T(73, 160, CARD[sc][1], 48, WT, .97, 'lt')
    if sc != 'title':
        for a, b, x in P:
            if a <= t < b: T(W / 2, H - 88, x, 54 if len(x) < 52 else 44, st=.11)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
LONG = json.load(open(H0 + '/oxlong.json')) if os.path.exists(H0 + '/oxlong.json') else {}      # shots that flicker -> weights of a longer exposure
def one(n):
    p = f'{IN}/{n:05d}.jpg'; a = cv2.imread(p) if os.path.exists(p) else None
    if a is None and os.environ.get('NEAR'): i = next((n + e for e in sorted(range(-30, 31), key=abs) if os.path.exists(f'{IN}/{n + e:05d}.jpg')), None); a = cv2.imread(f'{IN}/{i:05d}.jpg') if i is not None else None
    if a is None: raise SystemExit(f'frame {n} is missing')
    return a
def get(n):
    s, k = FR[n]; w = LONG.get(s['id'])
    if not w: return one(n)
    return (sum(q * one(min(max(n + e, s['i0']), s['i0'] + s['n'] - 1)).astype('f4') for e, q in zip((-2, -1, 0, 1, 2), w) if q) / sum(w)).astype('u1')
def full(n, P): return letter(grade(get(n), n), n, P)
if __name__ == '__main__':
    m = sys.argv[1]; P = phrases(); os.makedirs(PD_, exist_ok=True)
    if m in ('still', 'sheet'):
        N = [int(v) for v in sys.argv[2].split(',')] if m == 'still' else list(range(int(sys.argv[4]), min(TOT, int(sys.argv[5])), int(sys.argv[2]))); w = 640 if m == 'still' else 384; I = [cv2.resize(full(n, P), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for n in N]; c = 3 if m == 'still' else 5; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)])[..., ::-1], [1, 88])
    if m == 'sound': import oxsound; oxsound.make()
    if m == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = TOT * k // n, TOT * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-threads', '1', f'{PD_}/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(full(f, P).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait(); print('PART', k, b - a)
    if m == 'join':
        import glob; L = sorted(glob.glob(PD_ + '/p??.mp4')); open(PD_ + '/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', PD_ + '/list.txt', '-i', 'out/ox/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
