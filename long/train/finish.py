# Upscale, simulated dust, speed results, title and captions.   python3 long/train/finish.py still 10,200,.. out.jpg | all
import sys, os, subprocess, re, math; sys.path[:0] = ['long/train', 'blender', 'long/any-height']; os.chdir('/home/user/what-if-shorts')
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import tfilm as FM; from tfilm import W as WD, S, FR, TOT, FPS, TL, hit
from interp import between; import fireview as V, numba; numba.set_num_threads(int(os.environ.get('NT', 1))); cv2.setNumThreads(1); W, H = 1920, 1080; IN = os.environ.get('IN', 'out/tn/f'); LOOSE = os.environ.get('LOOSE')
@lru_cache(6)
def raw(n): p = f'{IN}/{n:05d}.jpg'; return cv2.imread(p) if os.path.exists(p) else None
def source(f):
    im = raw(f)
    if im is not None: return im
    i = FR[f][0]; ok = lambda g: 0 <= g < TOT and FR[g][0] == i; a, b = [raw(g) if ok(g) else None for g in (f - 1, f + 1)]
    if a is not None and b is not None and S[i].get('two'): return between(a, b)
    for k in range(1, 40 if LOOSE else 1):
        for g in (f - k, f + k):
            if ok(g) and raw(g) is not None: return raw(g)
    raise SystemExit(f'missing frame {f}')
# ---- dust.  opacity per metre, colour (sun, sky) per run
SUND = dict(green=(34, 215), dusk=(9, 200), house=(24, 250), airport=(48, 150), paris=(17, -38), dock=(7, 128), snow=(15, 150), giza=(31, 236)); KD = dict(car=.010, jam=.012, house=.010, jet=.05, eiffel=.03, eiffel_drop=.03, ship=.05, train2=.05, pyr100=.05, pyr3000=.02, pyrX=.012)
TINT = dict(house=(1.5, 1.4, 1.25), jet=(1.6, 1.58, 1.5), ship=(1.7, 1.2, .8), train2=(1.9, 1.95, 2.05), eiffel=(1.7, 1.45, 1.15), eiffel_drop=(1.7, 1.45, 1.15), jam=(.7, .5, .35), car=(1.4, 1.35, 1.25)); GZ = (1.75, 1.38, .95)
@lru_cache(1)
def times(): return np.load('out/tn/d/pyrX/times.npy')
def dust(im, f, q, s):
    k = q['sim']; t = q['t0'] + s * q['rate']
    if not q.get('dust') and k != 'pyrX' or t <= 0 or not os.path.isdir(f'out/tn/d/{k}'): return im
    if k == 'pyrX': j = int(np.argmin(abs(times() - t)))
    else: j = min(int(round(t * 15)), len(os.listdir(f'out/tn/d/{k}')) - 1)
    fn = f'out/tn/d/{k}/{j:04d}.npz'
    c = q['cam'](min(1, s / q['len']), s, q['front'](t)); eye, tgt = np.array(c['eye']), np.array(c['tgt']); w, h = 640, 360; vf = math.degrees(2 * math.atan(math.tan(math.radians(c['fov'] / 2)) * 9 / 16)); el, ro = SUND[q['env']]; ro = q.get('sun', ro); a, b = math.radians(el), math.radians(ro); sd = (math.sin(b) * math.cos(a), math.cos(b) * math.cos(a), math.sin(a)); dp = None; e = next((x for x in (f'{IN}/{g:05d}.npz' for g in (f, f - 1, f + 1) if FR[min(g, TOT - 1)][0] == FR[f][0]) if os.path.exists(x)), None); assert e or LOOSE, f
    if e: z = np.load(e)['z'].astype('f4'); dp = cv2.resize(np.minimum(np.where(np.isfinite(z), z, 1e6), 1e6), (w, h), interpolation=cv2.INTER_NEAREST)
    T = np.array(TINT.get(k, GZ)); lo = .55 if el < 10 else 1.; out, al, cs = V.view(fn, eye, tgt, vf, w, h, KD[k], dep=dp, gain=1.3, sund=sd, sun=tuple(T * lo * np.array([1, .93, .82]) * (4.2 if el >= 10 else 3.2)), sky=tuple(T * lo * np.array([.62, .72, .86]) * .95), alb=.13)
    out, al, cs = [cv2.resize(cv2.GaussianBlur(x, (0, 0), .8), (W, H), interpolation=cv2.INTER_CUBIC) for x in (out, al, cs)]; al = np.clip(al, 0, 1)[..., None]; L = (im / 255.).astype('f4') ** 2.2; L = L * (.45 + .55 * cs[..., None]) * (1 - al) + V.film(out); return np.clip(L, 0, 1) ** (1 / 2.2) * 255
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .20 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None]; SHADE = (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .38)[..., None]
def base(f, q, s):
    im = source(f); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.5, cv2.GaussianBlur(im, (0, 0), 1.5), -.5, 0)[..., ::-1]
    im = dust(im, f, q, s); im = np.asarray(im, 'f4') * VIG * SHADE
    return np.clip(im, 0, 255).astype('u1')
# ---- lettering
@lru_cache(None)
def F(z, w='Black'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{w}.otf', max(4, int(z)))
YL, WT, INK = (255, 214, 64), (255, 255, 255), (16, 16, 26); cl = FM.cl
def pop(s, t): x = (s - t) / .22; return 0 if x <= 0 else 1 + .16 * math.sin(min(1, x) * math.pi) if x < 1 else 1.
class Pen:
    def __init__(p, im): p.im = Image.fromarray(im).convert('RGBA'); p.l = Image.new('RGBA', p.im.size, (0, 0, 0, 0)); p.d = ImageDraw.Draw(p.l)
    def T(p, x, y, t, z, col=WT, an='mm', a=1., st=.075, wt='Black'):
        a = cl(a)
        if a > 0 and z > 4: p.d.text((x, y), t, font=F(round(z), wt), fill=(*col, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)) if st else 0, stroke_fill=(*INK, int(240 * a)))
    def done(p): p.im.alpha_composite(p.l); return np.asarray(p.im.convert('RGB'))
@lru_cache(None)
def results():      # (first second, last second, text): the speed after each try, shown when it is spoken, until the scene ends
    O = []
    for n in ('car', 'jam', 'house', 'beds', 'jethit', 'jellyend', 'stand', 'drop', 'shipend', 'twoend', 'nethit', 'netback', 'hill', 'pyrhit'):
        for q in [q for q in S if q['sc'] == n]:
            for key in ('res', 'res2'):
                if key in q:
                    w, v, *k = q[key]; a, b = [x / FPS for x in FM.SC[n]]; O.append([a + max(0, WD(n, w, *(k or [0]))), b - .15, v])
    O.sort(); [x.__setitem__(1, min(x[1], y[0])) for x, y in zip(O, O[1:])]; return O
def card(p, T_):
    for a, b, v in results():
        if a <= T_ < b: k = pop(T_, a); al = cl((b - T_) * 5); w = F(120).getlength(v); p.T(1868 - 150, 118, v, 120 * k, YL, 'rm', al); p.T(1868, 134, 'km/h', 50, WT, 'rm', al)
def dress(im, f, q, s):
    p = Pen(im); T_ = f / FPS; card(p, T_)
    if q.get('title'): t1 = next(x for x in S if x['sc'] == 'title'); e = (t1['a'] + t1['n']) / FPS - .3; a = cl((e - T_) * 4); p.T(960, 118, 'What would it take to stop a', 74, WT, a=a); p.T(960, 236, 'RUNAWAY TRAIN?', 150, YL, a=a)
    if q['sc'] == 'train':
        tw = lambda w, k=0: WD('train', w, k); t = T_ - FM.SC['train'][0] / FPS; L = [(tw('mile'), '1.5 km LONG'), (tw('ten'), '10,000 TONS'), (tw('hundred'), '100 km/h'), (tw('almost'), '= 0.9 TONS OF TNT')]
        for i, (a, x) in enumerate(L):
            b = L[i + 1][0] if i < 3 else L[i][0] + 3.2
            if a <= t < b: p.T(960, 140, x, 112 * pop(t, a), YL, a=(b - t) * 6)
    elif q.get('big'): p.T(960, 140, q['big'], 124 * min(1., .8 + s), YL, a=min(s * 6, (q['len'] - s) * 6 if q['sc'] != 'max' else 1))
    if q.get('slow') and q['slow'] < .6 and q['sc'] not in ('max',): p.T(56, 70, f"slow motion, {round(1 / q['slow'])}× slower" if q['slow'] < .45 else 'slow motion', 34, WT, 'lm', .9)
    if q['sc'] == 'max' and q['rate'] < 1: n = round(1 / q['rate'], -1 if q['rate'] > .005 else -1); p.T(56, 70, f'slowed {int(n):,}×', 40, WT, 'lm', .9)
    if q['sc'] == 'hill' and q['rate'] > 4: p.T(56, 70, 'sped up 19×', 40, WT, 'lm', .9)
    if q['sc'] == 'roll' and q['rate'] > 1.5: p.T(56, 70, f"sped up {int(q['rate'])}×", 40, WT, 'lm', .9)
    for a, b, x in TL['phrases']:
        if a - .05 <= T_ < b:
            x = re.sub(r'\bT N T\b', 'TNT', x); L = [x]
            if F(52, 'ExtraBold').getlength(x) > 1500: ws = x.split(); m = len(ws) // 2; L = [' '.join(ws[:m]), ' '.join(ws[m:])]
            for i, l in enumerate(L): p.T(960, 1000 - (len(L) - 1 - i) * 62, l, 52, WT, wt='ExtraBold', st=.085)
            break
    im = p.done()
    if f >= TOT - 24: im = (im * ((TOT - f) / 24)).astype('u1')
    return im
def frame(f): i, s = FR[f]; q = S[i]; return dress(base(f, q, s), f, q, s)
def seg(a, b, out):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-threads', '1', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', out + '.part.mp4'], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(out + '.part.mp4', out)
if __name__ == '__main__':
    A = sys.argv
    if A[1] == 'still':
        fs = [int(x) for x in A[2].split(',')]; c = int(os.environ.get('COLS', 3)); w = int(os.environ.get('CW', 640)); h = w * 9 // 16; M = Image.new('RGB', (w * c, h * -(-len(fs) // c)))
        for i, f in enumerate(fs): x = Image.fromarray(frame(f)).resize((w, h), Image.LANCZOS); ImageDraw.Draw(x).text((5, h - 16), str(f), fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0)); M.paste(x, (i % c * w, i // c * h))
        M.save(A[3], quality=88)
    elif A[1] == 'seg': seg(int(A[2]), int(A[3]), A[4])
    else:
        import time; os.makedirs('out/tn/seg', exist_ok=True); n = 48; e = [round(TOT * i / n) for i in range(n + 1)]; run = []
        for i in range(n):
            if os.path.exists(f'out/tn/seg/{i:02d}.mp4'): continue
            while len([p for p in run if p.poll() is None]) >= 4: time.sleep(.5)
            run.append(subprocess.Popen([sys.executable, __file__, 'seg', str(e[i]), str(e[i + 1]), f'out/tn/seg/{i:02d}.mp4']))
        assert all(p.wait() == 0 for p in run); open('out/tn/seg/l.txt', 'w').write(''.join(f"file '{i:02d}.mp4'\n" for i in range(n))); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/tn/seg/l.txt', '-c', 'copy', 'out/tn/silent.mp4'], check=True)
