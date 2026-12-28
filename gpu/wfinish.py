# Long-form #10: lettering, colour, sound, film.   python3 gpu/wfinish.py still 10,200 OUT.jpg | sound | part K N | join
import sys, os, json, re, subprocess; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import wfilm as F; D = 'long/wind'; W, H = 1920, 1080; IN = os.environ.get('FD', 'out/wd/f'); T0 = F.T0; DUR = {s[0]: s[3] for s in F.S}; OUT = 'videos/long-10-wind.mp4'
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
YL, WT, INK = (255, 214, 64), (255, 255, 255), (16, 16, 26); BIG = [('w50', 50, 1), ('w100', 100, 1), ('w200', 200, 2), ('w400', 400, 2), ('w800', 800, 2), ('w1600', 1600, 2), ('w3200', 3200, 3), ('w6400', 6400, 2), ('pyr', 6400, 2), ('w12800', 12800, 3), ('w25600', 25600, 2), ('w51200', 51200, 2)]; NAMES = [s[0] for s in F.S]
BIG = [(T0[a], v, T0[NAMES[NAMES.index(a) + n]] if NAMES.index(a) + n < len(NAMES) else F.TOTAL) for a, v, n in BIG]
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .15 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None] * (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .30)[..., None]
def grade(im):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; x = x[..., ::-1].astype('f4') / 255; b = cv2.GaussianBlur(cv2.resize(np.clip(x - .74, 0, 1), (480, 270)), (0, 0), 9); x = x + cv2.resize(b, (W, H)) * .3; g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.14, 0, 1); x = x + .22 * (x * x * (3 - 2 * x) - x); return np.clip(x * VIG * 255, 0, 255).astype('u1')
def letter(im, n, P):
    t = n / 30; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    def T(x, y, s, z, c=WT, a=1., an='mm', st=.07):
        if a > 0: d.text((x, y), s, font=FT(round(z)), fill=(*c, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, int(235 * a)))
    title = 0 <= t - T0['title'] < DUR['title']
    if title: T(W / 2, 140, 'WHAT IF THE WIND', 84); T(W / 2, 265, 'KEPT DOUBLING?', 150, YL)
    for a, v, b in BIG:
        if a <= t < b: s = f'{v:,}'; z = 104; T(80, 70, s, z, YL, 1, 'lt'); T(80 + FT(z).getlength(s) + 22, 70 + z * .74, 'km/h', 52, WT, 1, 'ls')
    if not title:
        for a, b, x in P:
            if a <= t < b and not x.startswith('What if the wind'): T(W / 2, H - 88, x, 54 if len(x) < 52 else 48, st=.11)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
def get(n):      # the two shots full of flying debris flicker (strobe): a longer exposure, three frames, calms them (gpu/flashmap.py)
    a = next((x for x, y in ((T0['w400'], T0['street']), (T0['street'], T0['w800'])) if round(x * 30) <= n < round(y * 30)), None)
    if a is None: return cv2.imread(f'{IN}/{n:05d}.jpg')
    e = round((T0['street'] if a == T0['w400'] else T0['w800']) * 30); return np.mean([cv2.imread(f'{IN}/{k:05d}.jpg').astype('f4') for k in range(max(round(a * 30), n - 1), min(e, n + 2))], 0).round().astype('u1')
def sound():
    from realmix import mix; o = dict; C = []; V, P = voice()
    for f, a, b, t in V: C.append((t, D + '/vo/' + os.path.basename(f), 1, o(at=a, len=b - a, fade_in=.02, fade_out=.05, rms=-16.5, voice=1)))
    at = lambda n, sim: T0[n] + max(0, sim - next(s[2] for s in F.S if s[0] == n)) / 30
    def bed(n, a, b, db, **k): C.append((T0[a], n, 1, o(len=T0[b] - T0[a] + .12 if b else F.TOTAL - T0[a], rms=db, fade_in=k.pop('fi', .08), fade_out=k.pop('fo', .12), **k)))
    def ev(n, t, db, L, **k): C.append((t, n, 1, o(len=L, rms=db, fade_in=k.pop('fi', .01), fade_out=k.pop('fo', .6), **k)))
    bed('wd_1600', 'cold', 'title', -21, fi=.005); ev('wd_crack', 0, -13, 2.5); ev('wd_steel', .2, -18, 4.1); ev('wd_glass', .1, -20, 3.5)
    bed('wd_050', 'title', 'w50', -22); bed('wd_050', 'w50', 'w100', -20); ev('co_plank', T0['w50'] + 1.2, -26, 1.2)
    ev('wd_050', T0['w100'], -21, 1.3, fo=.4); ev('wd_100', at('w100', 0) - .1, -22, T0['w200'] - at('w100', 0) + .15, fi=.4); ev('wd_glass', at('w100', 10), -23, 2.)
    ev('wd_100', T0['w200'], -21, 1.4, fi=.05); ev('wd_200', at('w200', 0) - .1, -20, T0['w400'] - at('w200', 0) + .15, fi=.4); ev('wd_fence', at('w200', 38), -19, 3.); ev('wd_glass', at('w200', 8), -24, 2.); ev('wd_fence', T0['w200b'] + .3, -23, 3.)
    ev('wd_200', T0['w400'], -21, 1.7, fi=.05); ev('wd_400', at('w400', 0) - .1, -18, T0['street'] - at('w400', 0) + .15, fi=.4); ev('wd_roof', at('w400', 9), -16, 1.6); ev('wd_house', at('w400', 14), -14, 3.)
    bed('wd_400', 'street', 'w800', -18); ev('wd_house', at('street', 12), -14, 4.); ev('wd_house', at('street', 24), -17, 3.4, rate=.8); ev('co_debris', at('street', 60), -20, 2.2, fi=.4)
    ev('co_city', T0['w800'], -21, 1.3); ev('wd_800', at('w800', 0) - .1, -19, T0['w1600'] - at('w800', 0) + .15, fi=.4); ev('wd_glass', at('w800', 6), -15, 3.8); ev('wd_glass', at('w800', 45), -19, 3.6, rate=.85); ev('wd_steel', at('glass', 60), -15, 5.6); ev('wd_steel', at('glass', 130), -17, 3.6, rate=.8)
    bed('wd_1600', 'w1600', 'w3200', -20, fi=.3); ev('wd_crack', at('w1600', 9), -12, 2.8); ev('wd_glass', at('w1600', 14), -17, 3.); ev('wd_steel', at('w1600', 40), -15, 5.8)
    ev('wd_100', T0['w3200'], -21, 2.5, fi=.05); ev('wd_1600', at('w3200', 0) - .1, -19, T0['w3200b'] - at('w3200', 0) + .1, fi=.4); ev('wd_crack', at('w3200', 8), -13, 2.5); ev('wd_iron', at('w3200', 14), -14, 2.6)
    bed('wd_1600', 'w3200b', 'w6400', -21); ev('wd_iron', at('w3200b', 10), -14, 2.6); ev('wd_iron', at('w3200c', 10), -15, 2.2, rate=.88)
    bed('wd_1600', 'w6400', 'pyr', -21); bed('wd_fire', 'w6400', 'pyr', -18, fi=.5); ev('wd_crack', at('w6400', 8), -12, 3.); ev('wd_steel', at('w6400', 16), -15, 4.4); ev('wd_glass', at('w6400', 10), -18, 3.); ev('wd_steel', at('w6400b', 12), -16, 4.4, rate=.85)
    ev('wd_050', T0['pyr'], -21, 2.3, fi=.02); ev('wd_1600', at('pyr', 0) - .1, -20, T0['w12800'] - at('pyr', 0) + .15, fi=.4); ev('wd_crack', at('pyr', 9), -14, 2.6); ev('wd_stone', at('pyr', 90), -19, 4.8); ev('wd_stone', T0['tip'] + .2, -17, 4.6, fi=.2)
    bed('wd_plasma', 'w12800', 'w25600', -18, fi=.03); ev('wd_crack', at('w12800', 8), -11, 3.); ev('wd_fire', at('w12800', 10), -19, T0['w25600'] - at('w12800', 10), fi=.3); ev('wd_stone', T0['peel'], -16, 4.9, fi=.2); ev('wd_stone', T0['peel2'], -17, 3.9, fi=.1, rate=.85)
    bed('wd_plasma', 'w25600', 'orbit', -17, fi=.2); ev('wd_plasma', at('w25600', 5), -17, 6., rate=.7); ev('wd_crack', at('w25600', 7), -10, 3., rate=.8); ev('wd_stone', at('w25600', 50), -18, 4.8, rate=.75)
    bed('wd_fire', 'orbit', 'w51200', -25, lp=700, fi=.2, fo=.5); bed('wd_1600', 'orbit', 'w51200', -29, lp=500)
    ev('wd_vent', T0['w51200'], -21, 5., fi=.05, fo=2.5); ev('wd_1600', T0['w51200'], -26, T0['leave'] - T0['w51200'] + 3., lp=900, fo=6.)      # then true silence: no air, no sound
    WIND = ('wd_050', 'wd_100', 'wd_200', 'wd_400', 'wd_800', 'wd_1600', 'wd_fire', 'wd_plasma', 'co_city'); [c[3].update(flat=1, rms=c[3]['rms'] + (6 if c[3]['rms'] < -18 else 3)) for c in C if c[1] in WIND]
    mix(C, F.TOTAL, 'out/wd/mix.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'sound': sound()
    if m == 'still': V, P = voice(); I = [cv2.resize(letter(grade(get(int(n))), int(n), P), (640, 360), interpolation=cv2.INTER_AREA) for n in sys.argv[2].split(',')]; I += [I[0] * 0] * (-len(I) % 3); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + 3]) for k in range(0, len(I), 3)])[..., ::-1], [1, 88])
    if m == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); V, P = voice(); a, b = F.N * k // n, F.N * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '18M', '-bufsize', '30M', '-pix_fmt', 'yuv420p', '-threads', '1', f'out/wd/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(letter(grade(get(f)), f, P).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait()
    if m == 'join':
        import glob; L = sorted(glob.glob('out/wd/p??.mp4')); open('out/wd/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L)); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/wd/list.txt', '-i', 'out/wd/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
