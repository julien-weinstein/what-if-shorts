# Upscale, dust, fireball, on-screen numbers and captions.   python3 finish.py still 10,200,.. out.jpg | seg A B out.mp4
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), '/home/user/what-if-shorts/long/any-height']
from space import *; import subprocess, re; from interp import between
cv2.setNumThreads(1); IN = os.environ.get('IN', 'out/dc/f'); SCH = FM.SC
@lru_cache(6)
def raw(n): p = f'{IN}/{n:05d}.jpg'; return cv2.imread(p) if os.path.exists(p) else None
def source(f):
    im = raw(f)
    if im is not None: return im
    i = FM.FR[f][0]; ok = lambda g: g in FM.FR and FM.FR[g][0] == i; a, b = [raw(g) if ok(g) else None for g in (f - 1, f + 1)]
    if a is not None and b is not None: return between(a, b)
    for k in range(1, 400 if os.environ.get('LOOSE') else 3):
        for g in (f - k, f + k):
            if ok(g) and raw(g) is not None: return raw(g)
    if os.environ.get('LOOSE'): return np.full((540, 960, 3), 60, 'u1')
    raise SystemExit(f'missing frame {f}')
def camp(q, s):   # Blender camera -> pixel projection
    c = q['cam'](min(1, max(0, s / q['len'])), s); e = np.array(c['eye'], float); f = nrm(np.array(c['tgt'], float) - e); r = nrm(np.cross(f, [0, 0, 1])); u = np.cross(r, f); k = H / 2 / math.tan(math.radians(c['fov'] / 2)); return e, f, r, u, k, c['fov']
@lru_cache(None)
def puffs():
    g = np.random.default_rng(2); O = []; y, x = np.mgrid[-1:1:192j, -1:1:192j]
    for _ in range(6):
        n = sum(cv2.resize(g.normal(size=(m, m)).astype('f4'), (192, 192), interpolation=cv2.INTER_CUBIC) / m ** .55 for m in (4, 8, 16, 32, 64)); n = (n - n.mean()) / n.std(); O.append((np.clip(1.15 - np.hypot(x, y) * 1.25 + .22 * n, 0, 1) ** 1.3 * (np.hypot(x, y) < .98)).astype('f4'))
    return O
DUST = {400: (46, .30, 2.4, (118, 104, 96)), 800: (64, .28, 3.0, (112, 102, 96)), 1600: (90, .26, 3.8, (128, 120, 112)), 3200: (110, .16, 4.2, (158, 151, 141)), 6400: (170, .12, 5.6, (164, 157, 146))}
def dust(im, q, s):   # pulverised paint, glass and concrete: small puffs that the air stops within a few metres
    k = q['kmh']; t = q['tf'](s)
    if k not in DUST or t <= 0 or q.get('intact') or q.get('hudoff') and t > 3: return im
    n, fr, D, col = DUST[k]; g = np.random.default_rng(k); v = k / 3.6 * fr * g.uniform(.25, 1., n); a = g.uniform(-.25, math.pi + .25, n); d = np.stack([np.cos(a), -g.uniform(.05, .5, n), np.sin(a) * .8], 1); P0 = np.array([0, -.3, .7]) + g.normal(0, .3, (n, 3))
    if k >= 3200: b = g.random(n) < .5; d[b] = np.stack([g.normal(0, .45, b.sum()), np.ones(b.sum()), g.normal(.15, .3, b.sum())], 1); P0[b, 1] = 2.1; v[b] = g.uniform(6, 24, b.sum()) * (1 if k == 3200 else 1.8)
    r = D * np.log1p(v * t / D); P = P0 + d * r[:, None]; P[:, 2] = np.maximum(.15, P[:, 2] - .35 * t); rad = .22 + .42 * r; op = .40 * np.minimum(1, r / .8) * np.exp(-t / 2.2) / (1 + .10 * r); e, f, rt, u, kk, _ = camp(q, s); c = P - e; z = c @ f; o = np.argsort(-z); pf = puffs(); im = im.astype('f4')
    for i in o:
        if z[i] < .6 or op[i] < .01: continue
        x, y, w = W / 2 + c[i] @ rt / z[i] * kk, H / 2 - c[i] @ u / z[i] * kk, rad[i] / z[i] * kk; w = min(w, 620); x0, y0, x1, y1 = int(x - w), int(y - w), int(x + w), int(y + w); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if X1 - X0 < 3 or Y1 - Y0 < 3 or w < 3: continue
        m = cv2.resize(pf[i % 6], (x1 - x0, y1 - y0))[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None] * op[i]; im[Y0:Y1, X0:X1] = im[Y0:Y1, X0:X1] * (1 - m) + np.float32(col) * (.92 + .2 * (i % 5) / 5) * m
    return im
def boom(im, q, s, f):   # 2 tons of TNT at the steel wall
    if not q.get('boom'): return im
    e, fw, r, u, k, fov = camp(q, s); c = lambda P: v3(P[0], P[2], -P[1]); hf = math.degrees(2 * math.atan(math.tan(math.radians(fov / 2)) * W / H)); L = (np.clip(im / 255, 0, 1) ** 2.2).astype('f4'); t = s
    def sky(z): z.cam(c(e), c(e + fw), hf); z.set(starI=0, sunDisc=0); z.sun = nrm([.7, .5, .3]); mush(z, (0, .5, 1.5), 7.6, t * .34)
    L = over(L * (1 + 1.2 * math.exp(-t * 3)), sky, f, t, None, 1.15) + 2.2 * math.exp(-t * 7); return np.clip(L, 0, 1) ** (1 / 2.2) * 255
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .22 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None]; SHADE = (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .40)[..., None]
def base(f, q, s):
    im = source(f); up = im.shape[0] < H
    if up: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.5, cv2.GaussianBlur(im, (0, 0), 1.5), -.5, 0)
    im = im[..., ::-1]
    if q['kind'] == 'c': return np.clip(im * SHADE, 0, 255).astype('u1')
    im = dust(im, q, s); im = boom(im, q, s, f); im = np.asarray(im, 'f4') * VIG * SHADE
    if q.get('count') and s > q['len'] - .22: im = im + 255 * (s - q['len'] + .22) / .22
    return np.clip(im, 0, 255).astype('u1')
NUM = dict(fifty=1, hundred=2, twohundred=3, four=4, slow=4, eight=5, sixteen=6, seven=7, eightb=8, nine=9, ten=10, eleven=11, twelve=12, sixteenb=16, twentytwo=22, white=25, hole=25)
def crash_no(q, s):
    w = lambda x, k=0: tw(q['sc'], x, k, q)
    if q['sc'] == 'fifteen': return 15 - (s < w('fifteen')) - (s < w('fourteen'))
    if q['sc'] == 'twenty': return 16 + sum(s > x for x in (w('seventeen'), w('eighteen'), w('nineteen'), w('crash')))
    if q['sc'] == 'twentyfour': return 24 - (s < w('twenty', 1))
    return NUM.get(q['sc'])
OFF = ('rule', 'dash', 'number', 'light', 'dots', 'again', 'limit', 'curve', 'recap', 'moonrace', 'moon', 'tsar')
SUB = [(r'\bT N T\b', 'TNT'), (r'\bmegatons\b', 'megatons')]
@lru_cache(None)
def phrases(): return [(a, b, re.sub(r'\bT N T\b', 'TNT', x)) for a, b, x in FM.TL['phrases']]
def dress(im, f, q, s):
    p = Pen(im); w = lambda x, k=0: tw(q['sc'], x, k, q); n = crash_no(q, s)
    BIG = {'hiro': lambda: tw('sixteenb', 'two', q=q), 'twenty': lambda: w('hydrogen'), 'pair': lambda: tw('twentyfour', 'megatons', q=q) - .9, 'last': lambda: .75}   # the speed card leaves when the big energy label arrives
    if n and not q.get('hudoff') and q.get('fn') not in OFF and not (q.get('fn') in BIG and s >= BIG[q['fn']]()):
        v = f'{50 * 2 ** (n - 1):,}'; ww = max(300, F(80, 'Black').getlength(v) + 60 + 115); p.R(52, 48, 52 + ww, 206, (14, 18, 30), .74, 20); p.T(80, 80, f'CRASH {n}', 30, (255, 216, 74), an='lm', st=0); p.T(80, 146, v, 80, an='lm', st=0); p.T(80 + F(80, 'Black').getlength(v) + 14, 160, 'km/h', 34, GY, an='lm', st=0)
    if q['kind'] == 'b' and not (q.get('hudoff') and q['sc'] != 'newwall') and q['kmh'] >= 50:
        rate = (q['tf'](s + .05) - q['tf'](s - .05)) / .1
        if 0 < rate < .45 and q['sc'] != 'flash': p.T(1868, 80, f'slowed {int(round(1 / rate, 0 if 1 / rate < 100 else -1)):,}×', 36, WT, an='rm', a=.9)
    if q.get('title'): a = 1 - cl((s - 3.5) * 4); p.T(960, 130, 'What if a car crashed', 74, WT, a=a); p.T(960, 262, 'TWICE AS FAST, 24 TIMES?', 118, YL, a=a)
    if q['sc'] == 'rules' and q['a'] + 5 > 0 and s > w('nobody') > 0: p.T(960, 170, 'PASSENGERS: 0', 84 * min(1.1, pop(s, w('nobody'))), YL)
    def st(word, k, x, y, t, size, col=YL, sub=None):
        z = w(word, k); a = pop(s, z)
        if a > 0: p.T(x, y, t, size * a, col, a=(s - z) * 10); sub and p.T(x, y + size * .82, sub, size * .36, WT, a=(s - z) * 6)
    if q.get('energy'): st('four', 0, 1450, 300, '4×', 230, sub='the damage')
    if q.get('ruler'): st('four', 0, 1330, 210, '4.0 m long', 78, WT) if s < w('now') else st('under', 0, 1330, 210, '1.8 m long', 92)
    if q.get('sandia'): st('nineteen', 0, 1370, 215, 'REAL TEST, 1988', 72, YL, None); p.T(1370, 285, 'F-4 jet, 770 km/h, concrete block', 38, WT, a=(s - w('fired')) * 5)
    if q.get('score'): p.R(620, 90, 1300, 330, (14, 18, 30), .78, 26); p.T(790, 150, 'WALL', 52, GY, st=0); p.T(1130, 150, 'CAR', 52, GY, st=0); p.T(790, 250, '6', 130 * min(1.15, max(.01, pop(s, w('six')))), WT, a=pop(s, w('six')), st=0); p.T(1130, 250, '0', 130 * min(1.15, max(.01, pop(s, w('nothing')))), RD, a=pop(s, w('nothing')), st=0); p.T(960, 250, '-', 90, GY, st=0)
    if q.get('steel'): st('solid', 0, 560, 190, 'SOLID STEEL', 84, WT); st('ten', 0, 560, 290, '10 m thick', 72)
    if q.get('tnt'): st('two', 0, 960, 200, '= 2 TONS OF TNT', 104)
    if q.get('kilo'): st('weighs', 0, 960, 190, '1,350 kg', 110)
    if q.get('count'):
        for x, t in (('three', '3'), ('two', '2'), ('one', '1')):
            z = w(x); nx = {'three': w('two'), 'two': w('one'), 'one': 99}[x]
            if z < s < nx: p.T(1330, 330, t, 330 * pop(s, z), WT, a=1 if x != 'one' else 1 - (s - z - 1) * 2)
    T_ = f / FPS
    for a, b, x in phrases():
        if a - .05 <= T_ < b:
            L = [x]
            if F(52, 'ExtraBold').getlength(x) > 1500: ws = x.split(); m = len(ws) // 2; L = [' '.join(ws[:m]), ' '.join(ws[m:])]
            for i, l in enumerate(L): p.T(960, 1000 - (len(L) - 1 - i) * 62, l, 52, WT, wt='ExtraBold', st=.085)
            break
    im = p.done()
    if f >= FM.TOT - 24: im = (im * ((FM.TOT - f) / 24)).astype('u1')
    return im
def frame(f): i, s = FM.FR[f]; q = FM.S[i]; return dress(base(f, q, s), f, q, s)
if __name__ == '__main__':
    A = sys.argv
    if A[1] == 'still':
        fr = [int(x) for x in A[2].split(',')]; T = (634, 357); n = int(os.environ.get('COLS', 3)); im = Image.new('RGB', (T[0] * n, T[1] * ((len(fr) + n - 1) // n)))
        for k, f in enumerate(fr): x = Image.fromarray(frame(f)).resize(T, Image.LANCZOS); ImageDraw.Draw(x).text((5, 340), str(f), fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0)); im.paste(x, (k % n * T[0], k // n * T[1]))
        im.save(A[3], quality=90)
    else:
        a, b = int(A[2]), min(int(A[3]), FM.TOT); ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', os.environ.get('CRF', '15'), '-pix_fmt', 'yuv420p', A[4]], stdin=subprocess.PIPE)
        for f in range(a, b): ff.stdin.write(frame(f).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())
