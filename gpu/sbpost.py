# Long-form #20: lettering, swing counter, colour, shake, sound, film.   python3 gpu/sbpost.py still 10,200 OUT.jpg | sheet STEP OUT.jpg A B | sound | part K N | join      env FD = folder of frames
import sys, os, re, subprocess, math; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import sbfilm as F; W, H = 1920, 1080; IN = os.environ.get('FD', 'out/sb/h/g'); OUT = 'videos/long-20-lightsaber.mp4'; PD_ = os.environ.get('PARTS', 'out/sb/h/p'); HITS = {}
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
SH = dict(title_0=(.3, 7, 1.2), knight_0=(2.3, 5, .6), room_0=(.6, 4, .6), car_0=(1.2, 8, .8), wood_1=(1.6, 6, 2.5), ship_1=(2.5, 6, 2.5), fall_0=(.3, 4, 2.5), fall_1=(2.3, 7, 1.5), slide_0=(.3, 5, 4.), lid_0=(.1, 6, 4.), slam_0=(.63, 14, 2.2), gap_1=(3.2, 6, 1.5), roll_1=(.3, 4, 3.), friday_0=(3.5, 9, 1.5), power_0=(3.6, 4, 2.), gate_1=(.1, 4, 1.2), jam_0=(4.6, 5, 1.2), second_0=(.5, 6, 2.), second_1=(.1, 4, 3.), flat_0=(.1, 5, 4.), island_0=(.1, 4, 3.), mars_0=(6., 4, 1.))      # the camera shakes: from second .. of the shot, pixels, how long it takes to fade
GR = (92, 255, 128)
def size(n): v = 2 ** n; return f'{v} METER' + 'S' * (v > 1) if n < 10 else f'{v / 1000:.0f} KM' if n < 14 else f'{round(v / 1000):,} KM' if n < 17 else f'{float(f"{v / 1000:.3g}"):,.0f} KM' if n < 30 else f'{float(f"{v / 1e9:.3g}"):g} MILLION KM'
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .13 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None] * (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .28)[..., None]
@lru_cache(None)
def levels(i):      # black level of a hazy daylight shot: one value for the whole shot, so nothing pumps
    s = S[i]
    if s['set'] not in ('slam', 'fuji', 'ship'): return 0.
    v = [np.percentile(cv2.resize(one(s['i0'] + int(u * (s['n'] - 1))), (320, 180), interpolation=cv2.INTER_AREA).mean(-1), 1.5) / 255 for u in (.02, .25, .5, .75, .98)]; return min(.30, max(0., min(v) - .03)) * .9
def grade(im, n):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; t = n / 30; s, k_ = FR[n]; t0, am, fa = SH.get(s['id'], (0, 0, 1)); u = k_ / 30 - t0; a = am * min(1, max(0, u) / .07) * math.exp(-max(0, u) / fa) if u > 0 else 0
    if a > .3: g = lambda p: .6 * math.sin(u * 47 + p) + .4 * math.sin(u * 29 + 2.3 * p); k = 1 + 2.4 * a / W; x = cv2.warpAffine(x, np.float32([[k, 0, W / 2 * (1 - k) + a * .7 * g(1.)], [0, k, H / 2 * (1 - k) + a * .7 * g(4.)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    x = x[..., ::-1].astype('f4') / 255; lo = levels(S.index(FR[n][0])); x = np.clip((x - lo) / (1 - lo), 0, 1) ** ((1 - .5 * lo) * {'fall': .74}.get(s['scene'], 1)); g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.12, 0, 1); x = x + .22 * (x * x * (3 - 2 * x) - x); w_ = s['o'].get('white'); x = x * VIG; q_ = 0. if not w_ else min(1, max(0, 1 - (s['n'] - 1 - k_) / 30 / w_)) ** 2; x = x + (1 - x) * q_; return np.clip(x * 255, 0, 255).astype('u1')
def letter(im, n, P):
    t = n / 30; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l); s, k = FR[n]; sc = s['scene']
    def T(x, y, q, z, c=WT, a=1., an='mm', st=.07): d.text((x, y), q, font=FT(round(z)), fill=(*c, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, int(235 * a)))
    if sc == 'title': T(W / 2, 92, 'WHAT IF EVERY SWING MADE', 82); T(W / 2, 196, 'YOUR LIGHTSABER TWICE AS LONG?', 98, GR)
    elif 'n' in s['o']:      # the counter climbs through the swings that are skipped
        m = s['o']['n']; L = [x for x in S if 'n' in x['o']]; i0 = next(x['i0'] for x in L if x['o']['n'] == m); p = max([x['o']['n'] for x in L if x['o']['n'] < m], default=m - 1); st = m - p; u = (n - i0) / 30; sk = st > 1; d_ = min(1.9, .42 * (st + 1)) if sk else .16; q = min(m, p + int(u / d_ * (st + 1))) if sk and u < d_ else m; w = u - d_ if u > d_ else (u % (d_ / (st + 1))); z = 1 + .16 * math.exp(-max(0, w) / .10); T(64, 44, f'SWING {q + 1}', 50, WT, 1, 'lt'); T(62, 102, size(q), 104 * z, GR if m < 20 else YL if m < 24 else RD, 1, 'lt')
        if sk and u < 2.3: T(64, 232, f'{st} SWINGS LATER', 66, WT, min(1, u / .12 + .3, (2.3 - u) / .25), 'lt')
    sl = s['o'].get('lab')
    if sl: T(W - 60, 60, sl, 38, WT, .85, 'rt')
    if sc != 'title':
        for a, b, x in P:
            if a <= t < b: T(W / 2, H - 88, x, 54 if len(x) < 52 else 44, st=.11)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
def one(n):
    p = f'{IN}/{n:05d}.jpg'; a = cv2.imread(p) if os.path.exists(p) else None
    if a is None and os.environ.get('NEAR'): s, k = FR[n]; i = next((n + e for e in sorted(range(-30, 31), key=abs) if os.path.exists(f'{IN}/{n + e:05d}.jpg') and s['i0'] <= n + e < s['i0'] + s['n']), None); a = cv2.imread(f'{IN}/{i:05d}.jpg') if i is not None else np.zeros((540, 960, 3), 'u1')
    if a is None: raise SystemExit(f'frame {n} is missing')
    return a
LONG = dict()      # shots with debris right past the lens: average of so many frames, never across a cut, or they flicker
def soft(n):
    s, k = FR[n]; m = LONG.get(s['id'], 1) // 2
    if not m: return one(n)
    return np.mean([one(s['i0'] + min(s['n'] - 1, max(0, k + e))).astype('f4') for e in range(-m, m + 1)], axis=0).astype('u1')
def full(n, P): return letter(grade(soft(n), n), n, P)
if __name__ == '__main__':
    m = sys.argv[1]; P = phrases(); os.makedirs(PD_, exist_ok=True)
    if m in ('still', 'sheet'):
        N = [int(v) for v in sys.argv[2].split(',')] if m == 'still' else list(range(int(sys.argv[4]), min(TOT, int(sys.argv[5])), int(sys.argv[2]))); w = 640 if m == 'still' else 384; I = [cv2.resize(full(n, P), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for n in N]; c = 3 if m == 'still' else 5; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)])[..., ::-1], [1, 88])
    if m == 'sound': import sbsound; sbsound.make()
    if m == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = TOT * k // n, TOT * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-threads', '1', f'{PD_}/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(full(f, P).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait(); print('PART', k, b - a)
    if m == 'join':
        import glob; L = sorted(glob.glob(PD_ + '/p??.mp4')); open(PD_ + '/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', PD_ + '/list.txt', '-i', 'out/sb/h/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
