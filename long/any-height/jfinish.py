# Upscale, grade, on-screen numbers and captions.   python3 jfinish.py still 10,200,.. out.jpg | seg A B out.mp4 | all
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jfilm import *; import cv2, subprocess; from PIL import Image, ImageDraw, ImageFont; from functools import lru_cache; from interp import between
cv2.setNumThreads(1); IN = os.environ.get('IN', 'out/jf'); W, H = 1920, 1080; YL, WH, INK, RD, GR = (255, 210, 60), (255, 255, 255), (16, 20, 30), (255, 92, 70), (120, 225, 130)
@lru_cache(None)
def F(s, w='Black', d='Display'): return ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter{d}-{w}.otf', int(s))
@lru_cache(None)
def take(env): z = np.load(f'out/nf/{Z[env]}.npz', allow_pickle=True); k = [x for x in z.files if x.startswith('com_')]; p = 'g_' if env in ('drop', 'y_g8') else 'm_'; p = p if 'com_' + p in k else k[0][4:]; return z['com_' + p], z['vel_' + p]
@lru_cache(4)
def raw(n): p = f'{IN}/{n:05d}.jpg'; return cv2.imread(p) if os.path.exists(p) else None
def source(f):
    im = raw(f)
    if im is not None: return im
    a, b = raw(f - 1), raw(f + 1)
    if a is not None and b is not None: return between(a, b)
    for k in range(1, 40):
        for g in (f - k, f + k):
            if raw(g) is not None: return raw(g)
    return np.full((648, 1152, 3), 60, 'u1')
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .20 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None]; SHADE = (np.clip((yy / H - .80) / .20, 0, 1) ** 1.2 * .42)[..., None]
_x = np.linspace(0, 1, 256); LUT = np.clip((_x + .085 * np.sin(2 * np.pi * (_x - .5)) * 1.0 * (1 - .15 * _x)) * 255, 0, 255).astype('u1')
def base(f, q, s):
    im = source(f); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.55, cv2.GaussianBlur(im, (0, 0), 1.7), -.55, 0); im = cv2.LUT(im, LUT).astype('f4'); g = im.mean(2, keepdims=True); sat = .30 if q.get('memory') else 1.10; im = g + (im - g) * sat
    if q.get('memory'): im = im * np.array([.90, 1.0, 1.08], 'f4') * .92
    im *= VIG; im = im * (1 - SHADE)
    if q.get('shake'):
        t0 = {'storm': .5, 'go': 3.0, 'throw': .5}[q['sc']]; d = s - t0
        if d > 0: a = q['shake'] * 34 * math.exp(-2.6 * d); M = np.float32([[1.02, 0, -.01 * W + a * math.sin(31 * d)], [0, 1.02, -.01 * H + a * math.sin(37 * d + 1)]]); im = cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return Image.fromarray(np.clip(im[..., ::-1], 0, 255).astype('u1'))
def fade(s, a=0, b=1e9, w=.18): return cl(min((s - a) / w, (b - s) / w))
def T(d, xy, txt, size, col=WH, anchor='la', a=1., w='Black', st=None, dsp='Display'):
    if a <= 0: return
    st = max(3, int(size * .066)) if st is None else st; d.text(xy, txt, font=F(size, w, dsp), fill=(*col, int(255 * a)), anchor=anchor, stroke_width=st, stroke_fill=(*INK, int(235 * a)))
def card(d, box, col=INK, a=.78, r=22): d.rounded_rectangle(box, r, fill=(*col, int(255 * a)))
def pop(s, a): u = cl((s - a) / .22); return 0 if s < a else 1 + .16 * math.sin(math.pi * u) * (1 - u) if u < 1 else 1.
def stamp(d, xy, txt, size, s, a, col=YL, anchor='mm'):
    k = pop(s, a)
    if k: T(d, xy, txt, size * k, col, anchor, cl((s - a) / .08))
def hw(sc, w, k=0): return W_(sc, w, k)
def ws(q, w, k=0): return W_(q['sc'], w, k) - (q['a'] - SC[q['sc']][0]) / FPS_
W_ = word; ONE = ['0 m']
def hud(d, q, s, a):
    C, V = take(q['env']); t = max(0, q['tf'](s)); i = min(len(C) - 1, int(t * 120)); g0 = C[0][2] if q['env'] not in ('drop', 'y_g8', 'net', 'water') else (.30 if q['env'] != 'water' else 1.0); h = max(0, C[i][2] - g0); vz = V[i][2]; v = abs(float(vz)) * 3.6; h *= {'cold': 300 / 299.3}.get(q['env'], 1)
    if q['env'] == 'drop' and t <= .02 or q['env'] == 'y_g8' and t < 1.2: v = 0
    z = np.linalg.norm(V, axis=1) * 3.6; top = 0 if q['env'] not in ('five', 'roof', 'sign', 'church', 'bus', 'go') else 1
    dv = np.diff(V[:, 2]) * 120; imp = next((j for j in range(12, len(dv)) if V[j][2] > V[j - 1][2] and dv[max(0, j - 2):j + 3].mean() > 18 and V[max(0, j - 8)][2] < -.8 and (j > int(np.argmax(C[:, 2])) or q['env'] in ('drop', 'y_g8', 'net', 'water'))), None); landed = imp is not None and i >= imp; lv = -V[max(0, imp - 8):imp + 1, 2].min() * 3.6 if imp else 0
    card(d, (56, 52, 56 + 400, 52 + 206), a=.70 * a); T(d, (84, 70), 'HEIGHT', 26, (190, 205, 225), a=a, st=0, w='Bold'); T(d, (84, 96), (f'{h:.0f} m' if q['env'] in ('cold', 'go', 'low', 'drop', 'net') else f'{h:.1f} m'), 78, WH, a=a, st=0)
    if landed: T(d, (84, 188), f'LANDED AT {lv:.0f} km/h', 34, RD if lv > 30 else YL, a=a, st=0, w='ExtraBold')
    else: T(d, (84, 186), f'{v:.0f} km/h', 38, GR if v < 4 else YL, a=a, st=0, w='ExtraBold'); (abs(vz) > .6 and T(d, (300, 186), '▲ UP' if vz > 0 else '▼ DOWN', 30, (190, 205, 225), a=a, st=0, w='Bold', dsp=''))
@lru_cache(None)
def paper():
    r = np.random.default_rng(1); a = np.full((620, 900, 3), 246, 'f4'); a += cv2.GaussianBlur(r.normal(0, 26, a.shape[:2]).astype('f4'), (0, 0), 2)[..., None]; a[:, :, 2] -= 8; im = Image.fromarray(np.clip(a, 0, 255).astype('u1')).convert('RGBA'); d = ImageDraw.Draw(im)
    for k in (300, 600): d.line((k, 0, k, 620), fill=(214, 211, 202, 255), width=3)
    d.line((0, 310, 900, 310), fill=(214, 211, 202, 255), width=3); return im
def curve():   # landing speed after falling from a height, belly-down (75 kg, 195 km/h terminal, from the simulated body)
    h = np.linspace(0, 1000, 300); vt = 195 / 3.6; return h, 3.6 * vt * np.sqrt(1 - np.exp(-2 * 9.81 * h / vt ** 2))
def over(im, q, s, L, f):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a = fade(s, 0, L - .02, .12) if s > .12 or q.get('title') else fade(s, 0)
    if q.get('napkin') or q.get('chart'): im = Image.fromarray(cv2.convertScaleAbs(cv2.GaussianBlur(np.array(im), (0, 0), 16 * cl(s / .5) + .01), alpha=1 - .28 * cl(s / .5)))
    if q.get('title'):
        o = fade(s, -1, 5.6, .5); T(d, (W / 2, 92), 'WHAT IF YOU COULD JUMP', 80, WH, 'mm', o); T(d, (W / 2, 226), 'ANY HEIGHT', 196, YL, 'mm', o); T(d, (W / 2, 906), '…but still had to land?', 88, WH, 'mm', o)
    if q.get('hud'): hud(d, q, s, 1. if q.get('two') or 1 else a)
    if q.get('tag'):
        x, an = (W - 70, 'ra') if q.get('hud') else (70, 'la'); T(d, (x, 60), q['tag'], 74, RD if 'TOO' in q['tag'] else YL, an, fade(s, .05, 99 if 'TOO' in q['tag'] else 3.4))
    if q.get('name'):
        sub = {'LEO': 'cleans skyscraper windows · worries for a living', 'GARY': 'crash test dummy · goes first'}[q['name']]; T(d, (90, 690), q['name'], 110, YL, a=fade(s, .3)); T(d, (94, 804), sub, 40, WH, a=fade(s, .45), w='Bold')
    if q.get('line'):
        T(d, (W - 80, 64), f"{q['line']:.0f} m", 150, YL, 'ra', fade(s, .1))
    if q.get('napkin'):
        u = e3(cl(s / .55)); n = paper().copy(); nd = ImageDraw.Draw(n); ink = (28, 52, 130, 255); fi = F(66, 'BlackItalic'); fs = F(42, 'BoldItalic'); t1, t2, t3 = ws(q, 'height'), ws(q, 'distance'), ws(q, 'hard')
        if s > t1: nd.text((450, 120), 'height you fell', font=fi, fill=ink, anchor='mm')
        if s > t2 - .4: k = cl((s - t2 + .4) / .3); nd.line((130, 200, 130 + 640 * k, 196), fill=ink, width=8)
        if s > t2: nd.text((450, 275), 'distance you stop in', font=fi, fill=ink, anchor='mm')
        if s > t3 - .3: nd.text((450, 425), '= how hard the', font=fi, fill=(200, 40, 30, 255), anchor='mm'); nd.text((450, 505), 'ground hits you', font=fi, fill=(200, 40, 30, 255), anchor='mm')
        n = n.rotate(-3, expand=True, resample=Image.BICUBIC); sh = Image.new('RGBA', n.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 110), mask=n.split()[3]); y = int(120 + (1 - u) * 1000); lay.alpha_composite(sh, (520, min(H - 1, y + 16))) if y + 16 < H else 0; lay.alpha_composite(n.crop((0, 0, n.width, max(1, min(n.height, H - y)))), (505, y)) if y < H else 0
    if q.get('force') and q['force']:
        n, e = q['force']; c = RD if n > 20 else GR; t1 = .5 if q['sc'] != 'force' else ws(q, 'sixty') - .1; t1 = ws(q, 'hundred', -1) - .8 if q['sc'] == 'sensor' else t1; t1 = max(.4, min(t1, L - 1.6)); T(d, (W - 90, 250), e, 58, WH, 'ra', fade(s, .15), w='ExtraBold'); k = cl((s - t1) / .7)
        if k > 0: T(d, (W - 90, 320), f'{n * e3(k):.0f}×', 230, c, 'ra'); T(d, (W - 90, 580), 'YOUR OWN WEIGHT' if q['sc'] != 'sensor' else 'HIS OWN WEIGHT', 50, WH, 'ra', cl((s - t1) / .2))
    if q.get('split'):
        d.line((W / 2, 40, W / 2, 890), fill=(255, 255, 255, 120), width=4); T(d, (W * .25, 90), 'STRAIGHT LEGS', 64, RD, 'mm', fade(s, .1)); T(d, (W * .75, 90), 'KNEES BENT', 64, GR, 'mm', fade(s, .1))
        if q['split'] == 2:
            t1 = ws(q, 'half') - .3; t2 = ws(q, 'seven') - .05; T(d, (W * .25, 170), 'stops in 5 cm', 46, WH, 'mm', fade(s, .3), w='Bold'); T(d, (W * .75, 170), 'stops in 50 cm', 46, WH, 'mm', fade(s, t1), w='Bold'); stamp(d, (W * .25, 300), '60×', 170, s, .5, RD); stamp(d, (W * .75, 300), '7×', 170, s, t2, GR)
    if q.get('zero'): t0 = ws(q, 'zero') - .1; stamp(d, (W - 480, 160), 'SPEED: 0', 130, s, t0, GR)
    if q.get('big'): stamp(d, (W - 460, 190), q['big'], 150, s, .1, RD)
    if q.get('half'): stamp(d, (W / 2, 170), 'HALF DID NOT SURVIVE', 110, s, .15, RD); T(d, (W / 2, 262), 'hospital patients who fell about 15 m · Smith et al., 2017', 38, WH, 'mm', fade(s, .4), w='Bold')
    if 'phone' in q:
        px = (610, 34, 1310, 1046); im = Image.fromarray(np.where(np.pad(np.zeros((1012, 700, 1), bool), ((34, 34), (610, 610), (0, 0)), constant_values=True), cv2.convertScaleAbs(cv2.GaussianBlur(np.array(im), (0, 0), 14), alpha=.42), np.array(im))); d.rounded_rectangle((px[0] - 14, px[1] - 14, px[2] + 14, px[3] + 14), 60, outline=(14, 15, 20, 255), width=30)
        if q['phone'] == 0: d.ellipse((650, 76, 678, 104), fill=(255, 60, 50, 255)); T(d, (692, 70), 'REC', 34, WH, st=2, w='Bold')
        else:
            u = cl((s - .2) / 4.2); n = 40e6 ** (e3(u) * .55 + .45) if u < 1 else 40e6; T(d, (660, 800), f'{n:,.0f}', 64, WH); T(d, (662, 872), 'views', 38, (220, 226, 236), w='Bold')
            for k in range(9): r = (s * .42 + k * .37) % 1; x = 1236 + 22 * math.sin(7 * r + k); y = 860 - 460 * r; z = 15 + 7 * (k % 3); al = int(255 * min(1, 4 * r, 2.5 * (1 - r))); d.ellipse((x - z, y - z * .8, x, y + z * .2), fill=(255, 80, 100, al)); d.ellipse((x, y - z * .8, x + z, y + z * .2), fill=(255, 80, 100, al)); d.polygon([(x - z * .97, y - z * .1), (x + z * .97, y - z * .1), (x, y + z)], fill=(255, 80, 100, al))
    if q.get('ban'):
        for k, (tx, x, y) in enumerate((('BASKETBALL', 420, 200), ('BASEBALL', 1500, 200), ('HIGH JUMP', 420, 420), ('CHESS', 1500, 420))): t0 = .35 + .6 * k; stamp(d, (x, y), tx, 78, s, t0, WH); stamp(d, (x, y + 78), 'BANNED', 84, s, t0 + .15, RD)
    if q.get('stopd'): stamp(d, (W / 2, 120), 'THE BAG = STOPPING DISTANCE', 84, s, .15, WH); T(d, (W / 2, 214), 'about 3 meters of it, instead of 5 centimeters', 46, YL, 'mm', fade(s, .7), w='Bold')
    if q.get('ladder'):
        k = e3(cl((s - .4) / 1.4)); x, y0 = 1560, 880; y1 = y0 - 230 * k; d.line((x, y0, x, y0 - 700), fill=(255, 255, 255, 70), width=10); d.line((x, y0, x, y1), fill=(*YL, 255), width=26); T(d, (x - 40, y1), '104.5 m', 78, YL, 'rm', cl(s * 2 - 1)); T(d, (x - 40, y1 + 62), 'highest drop onto an air bag', 34, WH, 'rm', cl(s * 2 - 1), w='Bold')
    if q.get('chant'):
        t0 = ws(q, 'three') - .1
        x, y0 = 1700, 880; k = e3(cl((s - t0 + .3) / .8)); d.line((x, y0, x, y0 - 700 * max(.329, k)), fill=(*RD, 255), width=26); d.line((x, y0, x, y0 - 230), fill=(*YL, 255), width=26); T(d, (x - 40, y0 - 230), '104.5 m', 50, YL, 'rm')
        if s > t0: b = 1 + .05 * math.sin(2 * math.pi * 1.4 * (s - t0)); T(d, (860, 330), '300! 300!', 230 * b, RD, 'mm')
    if q.get('wind'): T(d, (W / 2, 120), 'LIGHT WIND: 15 km/h', 80, WH, 'mm', fade(s, .2)); u = (s * .7) % 1; [d.line((700 + 200 * k + 60 * u, 196, 800 + 200 * k + 60 * u, 196), fill=(255, 255, 255, 190), width=8) for k in range(3)]
    if q.get('off'):
        C, V = take('drop'); x = C[min(len(C) - 1, int(q['tf'](s) * 120))][0]; T(d, (W - 80, 70), 'PUSHED SIDEWAYS', 44, WH, 'ra', w='Bold'); T(d, (W - 80, 118), f'{x:.1f} m', 130, RD if x > 7 else YL, 'ra'); T(d, (W - 80, 262), 'edge of the bag: 7 m', 40, WH, 'ra', w='Bold')
    if q.get('fake'):
        for k, (tx, x, y) in enumerate((('fake', 1180, 130), ('the bus is CGI', 1240, 250), ('wires. obviously', 1130, 370), ('my cousin can do this', 1200, 490), ('FAKE FAKE FAKE', 1260, 610))):
            t0 = .25 + .62 * k; u = e3(cl((s - t0) / .22)); tw = F(52, 'Bold').getlength(tx)
            if u > 0: yy_ = y + 40 * (1 - u); d.rounded_rectangle((x, yy_, x + tw + 128, yy_ + 92), 46, fill=(255, 255, 255, int(242 * u))); d.ellipse((x + 16, yy_ + 16, x + 76, yy_ + 76), fill=((90, 140, 230), (230, 120, 90), (110, 190, 120), (200, 120, 210), (240, 180, 60))[k] + (int(255 * u),)); d.text((x + 94, yy_ + 46), tx, font=F(52, 'Bold'), fill=(24, 28, 40, int(255 * u)), anchor='lm')
    if q.get('chart'):
        h, v = curve(); X0, X1, Y0, Y1 = 330, 1640, 790, 210; px = lambda a: X0 + (X1 - X0) * a / 1000; py = lambda b: Y0 - (Y0 - Y1) * b / 220; T(d, (X0, 92), 'HOW FAST YOU LAND', 72, WH, a=fade(s, .1)); aa = fade(s, .2)
        for b in (50, 100, 150, 200): d.line((X0, py(b), X1, py(b)), fill=(255, 255, 255, int(46 * aa)), width=2); T(d, (X0 - 22, py(b)), f'{b}', 36, (205, 215, 230), 'rm', aa, 'Bold', 0)
        T(d, (X0 - 22, py(222)), 'km/h', 32, (205, 215, 230), 'rm', aa, 'Bold', 0); d.line((X0, Y0, X1, Y0), fill=(255, 255, 255, int(190 * aa)), width=4)
        for b in (0, 200, 400, 600, 800, 1000): T(d, (px(b), Y0 + 32), f'{b} m', 36, (205, 215, 230), 'mm', aa, 'Bold', 0)
        k = e3(cl((s - .5) / 3.6)); n = max(2, int(300 * k)); d.line([(px(a), py(b)) for a, b in zip(h[:n], v[:n])], fill=(*YL, 255), width=12, joint='curve'); t1, t2 = ws(q, 'three') - .1, ws(q, 'eight') - .1
        for t0, m, dy in ((t1, 300, 92), (t2, 800, 92)):
            if s > t0: vv = float(np.interp(m, h, v)); r = 17 * pop(s, t0); x, y = px(m), py(vv); d.line((x, y, x, Y0), fill=(255, 255, 255, 110), width=3); d.ellipse((x - r, y - r, x + r, y + r), fill=(*RD, 255), outline=(255, 255, 255, 255), width=5); T(d, (x, y + dy), f'{vv:.0f} km/h', 70, WH, 'mm', cl((s - t0) / .15)); T(d, (x, y + dy + 62), f'from {m} m', 40, YL, 'mm', cl((s - t0) / .15), 'Bold')
    if q.get('alt'): T(d, (W - 80, 64), q['alt'], 170, YL, 'ra', fade(s, .1))
    if q.get('climb') == 1:
        fl = 1 + min(6, int(s * .95)); T(d, (W - 80, 70), 'FIREFIGHTERS', 44, WH, 'ra', fade(s, .3), 'Bold'); T(d, (W - 80, 116), f'FLOOR {max(0, fl)} of 58', 104, YL, 'ra', fade(s, .3)); T(d, (90, 70), 'ELEVATORS: OUT', 64, RD, 'la', fade(s, ws(q, 'elevators') if s >= 0 else 0))
    if q.get('climb') == 2: fl = max(1, int(round(58 * (1 - cl((s - 1.2) / (L - 2.0)))))); T(d, (W / 2, 130), f'FLOOR {fl}', 140, YL, 'mm', fade(s, .1))
    if q.get('number'): t0 = ws(q, 'two') - .05; stamp(d, (W / 2 + 60, 230), '236 m', 250, s, max(.05, t0)); T(d, (W / 2 + 60, 380), 'roof: 233 m', 56, WH, 'mm', fade(s, t0 + .9), 'Bold')
    if q.get('steps'):
        z = np.load('out/nf/j_steps.npz', allow_pickle=True); C = take('steps')[0]; x = abs(C[min(len(C) - 1, int(q['tf'](s) * 120))][0] - C[0][0]); n = min(20, int(15 + x / .75)); T(d, (W - 80, 64), f'STEP {n}', 130, YL, 'ra')
    if q.get('left'):
        C, V = take('go'); r = 233 - (C[min(len(C) - 1, int(q['tf'](s) * 120))][2] - C[0][2]); T(d, (W - 80, 64), 'TO THE ROOF', 44, WH, 'ra', w='Bold'); T(d, (W - 80, 108), f'{r:.0f} m' if r > .5 else 'ABOVE IT', 140, YL if r > .5 else GR, 'ra')
    if q.get('end'): o = fade(s, L - 3.6, 99, .4); T(d, (W / 2, 150), 'JUMP ANY HEIGHT.', 100, WH, 'mm', o); T(d, (W / 2, 268), 'PICK WHERE YOU LAND.', 124, YL, 'mm', o)
    t = f / FPS_
    if not (q.get('title') and s < 5.6):
        for a0, b0, tx in TL['phrases']:
            if a0 - .04 <= t < b0:
                ls = [tx]; ft = F(54, 'ExtraBold')
                if ft.getlength(tx) > 1500: w = tx.split(); n = min(range(1, len(w)), key=lambda n: abs(ft.getlength(' '.join(w[:n])) - ft.getlength(' '.join(w[n:])))); ls = [' '.join(w[:n]), ' '.join(w[n:])]
                for i, l in enumerate(ls): d.text((W / 2, 985 - 66 * (len(ls) - 1 - i)), l, font=ft, fill=(255, 255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(*INK, 240))
                break
    im = im.convert('RGBA'); im.alpha_composite(lay); im = im.convert('RGB')
    if f > TOT - 20: im = Image.eval(im, lambda v: int(v * (TOT - f) / 20))
    return im
def frame(f): i, u, s, n, first = FR[f]; q = S[i]; return over(base(f, q, s), q, s, n / FPS_, f)
def seg(a, b, out):
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS_), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-threads', '1', out], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait()
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        fs = [int(x) for x in sys.argv[2].split(',')]; ims = [frame(f).resize((800, 450), Image.LANCZOS) for f in fs]; c = 3; sh = Image.new('RGB', (800 * c, 450 * -(-len(ims) // c))); [sh.paste(m, ((i % c) * 800, (i // c) * 450)) for i, m in enumerate(ims)]; sh.save(sys.argv[3], quality=88)
    if sys.argv[1] == 'seg': seg(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    if sys.argv[1] == 'all':
        os.makedirs('out/jseg', exist_ok=True); n = 24; e = [round(TOT * i / n) for i in range(n + 1)]; run = []
        for i in range(n):
            while len([p for p in run if p.poll() is None]) >= 4: import time; time.sleep(.5)
            run.append(subprocess.Popen([sys.executable, __file__, 'seg', str(e[i]), str(e[i + 1]), f'out/jseg/{i:02d}.mp4']))
        assert all(p.wait() == 0 for p in run); open('out/jseg/l.txt', 'w').write(''.join(f"file '{i:02d}.mp4'\n" for i in range(n))); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/jseg/l.txt', '-c', 'copy', 'out/jump-silent.mp4'], check=True)
