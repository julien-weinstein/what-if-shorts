# Long-form #9: lettering, colour, sound, film.   python3 gpu/bfinish.py check | still 10,200 OUT.jpg | sound | video [FOLDER] [OUT.mp4]
import sys, os, json, math, subprocess, re; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import bfilm as B; D = 'long/bullet'; W, H = 1920, 1080; IN = 'out/bf/f'
def lines():      # id -> (second it starts, shot)
    return {i: (B.T0[s[0]] + o, s[0]) for s in B.S for i, o in s[5]}
def voice():
    ch = json.load(open(D + '/timing.json'))[0]; S = ch['scenes']; L = lines(); V, P = [], []
    for k, s in enumerate(S):
        a0 = max(0, s['start'] - .06); a1 = s['end'] + .12 if k == len(S) - 1 else min(s['end'] + .25, (s['end'] + S[k + 1]['start']) / 2 + .05); at = L[s['scene']][0]; V.append((ch['file'], a0, a1, at)); ws = [w for w in ch['words'] if s['start'] - .02 <= w[1] < s['end']]; cur = []
        for j, w in enumerate(ws):
            cur.append(w)
            if re.search(r'[.?!]$', w[0]) or j == len(ws) - 1: P.append([at + cur[0][1] - a0, at + cur[-1][2] - a0 + .45, ' '.join(x[0] for x in cur)]); cur = []
    for a, b in zip(P, P[1:]): a[1] = min(a[1], b[0])
    return V, P
F = lru_cache(None)(lambda z, w='Black': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{w}.otf', int(z)))
YL, WT, INK = (255, 214, 64), (255, 255, 255), (16, 16, 26); BIG = [('brick', '3 CM'), ('bunker', '30 CM'), ('house', '3 METRES'), ('tower', '30 METRES'), ('city', '300 METRES'), ('ever', '3 KILOMETRES')]
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .17 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None] * (1 - np.clip((yy / H - .80) / .2, 0, 1) ** 1.2 * .34)[..., None]
def grade(im):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; x = x[..., ::-1].astype('f4') / 255; b = cv2.GaussianBlur(cv2.resize(np.clip(x - .72, 0, 1), (480, 270)), (0, 0), 9); x = x + cv2.resize(b, (W, H)) * .35      # a little glow
    g = x.mean(-1, keepdims=True); x = g + (x - g) * 1.14; x = np.clip(x, 0, 1); x = x + .10 * (x * x * (3 - 2 * x) - x) * 2; return np.clip(x * VIG * 255, 0, 255).astype('u1')
def letter(im, n, P):
    t = n / 30; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    def T(x, y, s, z, c=WT, a=1., an='mm', st=.07):
        if a > 0: d.text((x, y), s, font=F(round(z)), fill=(*c, int(255 * a)), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, int(235 * a)))
    u = t - B.T0['title']; title = 0 <= u < B.S[1][3]
    if title: T(W / 2, 150, 'WHAT IF A BULLET KEPT GETTING', 74); T(W / 2, 275, '10 TIMES BIGGER?', 148, YL)
    for s, x in BIG:
        u = t - B.T0[s]
        if 0 <= u < 2.6: k = min(1, u / .16); T(90, 78, x, 108 * (1 + .22 * math.sin(k * math.pi)) if k < 1 else 108, YL, min(1, u / .06) * min(1, (2.6 - u) / .3), 'lt')
    if not title:
        for a, b, x in P:
            if a <= t < b and not x.startswith('What if a bullet'): T(W / 2, H - 92, x, 54 if len(x) < 52 else 48, st=.11)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
def get(n, d=IN):
    p = f'{d}/{n:05d}.jpg'; k = 0
    while not os.path.exists(p) and os.environ.get('LOOSE') and k < 90: k += 1; p = f'{d}/{n - k:05d}.jpg'
    return cv2.imread(p)
def cues():
    w = B.when; C = [(0, 'boom', 1.2, 5.), (.1, 'debris', .9, 3.4), (0, 'rumble', .7, 3.6)]; ev = lambda s, f, *c: [C.append((w(s, f) + o, k, g, d)) for o, k, g, d in c]; T = B.T0
    ev('brick', -3, (-.0, 'suck', .5, 1.1), (.06, 'hit', .8, 2.4), (.12, 'debris', .5, 3.)); ev('bricks', 1, (0, 'suck', .4, .6), (0, 'hit', .85, 2.2), (.10, 'debris', .7, 4.)); ev('bunker', 2, (0, 'riser', .5, 2.2), (0, 'hit', 1.1, 3.4), (.1, 'debris', .7, 3.)); ev('bunker2', 8, (0, 'boom', .7, 3.2), (.1, 'debris', .7, 3.4))
    ev('house', 1, (0, 'riser', .5, 2.2), (0, 'boom', 1.1, 4.), (.1, 'debris', .9, 4.)); ev('house2', 60, (0, 'debris', .6, 3.5), (1.0, 'rumble', .7, 5.), (2.2, 'boom', .7, 3.5), (2.3, 'debris', 1., 4.)); ev('temple', 1, (0, 'riser', .5, .9), (0, 'boom', 1.2, 4.5), (.1, 'debris', 1., 5.)); ev('temple2', 60, (0, 'rumble', .8, 6.4), (.5, 'debris', 1., 5.8)); ev('street', 1, (0, 'suck', .6, .6), *[(x * .16, 'hit' if x else 'boom', 1.1 - .1 * x, 3.4) for x in range(4)], (.2, 'debris', 1., 5.5)); ev('street2', 120, (0, 'rumble', .8, 6.6), (.3, 'debris', .9, 6.))
    ev('tower', 3, (0, 'riser', .7, 2.), (0, 'boom', 1.4, 5.5), (.15, 'debris', .9, 4.)); ev('tower2', 118, (0, 'rumble', 1., 11.6), (2.4, 'debris', .7, 5.), (4.6, 'boom', 1., 5.5), (5., 'debris', 1., 6.), (7.4, 'boom', .8, 5.)); ev('towers', 3, *[(x * .20, 'boom' if x % 2 == 0 else 'hit', 1.3 - .08 * x, 4.) for x in range(6)], (.3, 'debris', 1., 5.8), (.4, 'rumble', .9, 6.)); ev('towers2', 180, (0, 'rumble', 1.1, 6.6), (1., 'boom', .8, 4.), (1.2, 'debris', .9, 5.))
    ev('pyr', 5, (0, 'riser', .8, 3.2), (0, 'boom', 1.5, 6.), (.15, 'debris', .9, 3.4)); ev('pyr2', 110, (0, 'wind', .5, 7.4), (0, 'debris', .55, 4.), (0, 'rumble', .5, 4.)); ev('city', 20, (0, 'suck', .8, .7), (0, 'boom', 1.7, 6.), (.2, 'rumble', 1.2, 8.6), (.4, 'roar', .8, 5.), (1.4, 'boom', 1.3, 6.), (1.5, 'debris', 1., 6.)); ev('city2', 40, (0, 'rumble', 1.2, 5.2), (.5, 'roar', 1., 5.), (1., 'debris', 1.1, 5.), (4.3, 'boom', 1.7, 6.), (4.6, 'whoosh', 1., 1.4)); ev('city3', 130, (0, 'rumble', 1., 5.8), (.2, 'debris', .6, 5.))
    ev('again', 14, (0, 'riser', .8, 1.9), (0, 'boom', 1.8, 7.), (.1, 'debris', 1.1, 5.), (.1, 'rumble', 1.1, 5.)); ev('again2', 60, (0, 'rumble', 1.1, 7.4), (.2, 'debris', .9, 6.4)); ev('ever', 0, (0, 'wind', .6, 4.8), (1.2, 'whoosh', .9, 3.6), (0, 'rumble', .7, 5.)); ev('ever2', 126, (0, 'suck', .8, .3), (0, 'boom', 2., 9.), (.2, 'rumble', 1.4, 7.2), (.3, 'roar', 1.2, 6.), (1., 'debris', 1., 6.)); ev('ever3', 175, (0, 'rumble', 1.1, 5.8), (0, 'debris', .5, 5.)); C += [(T['end'], 'wind', .4, 5.), (T['end'] + .3, 'rumble', 1.1, 5.2), (B.TOTAL, 'riser', 1.1, 4.4)]
    return sorted((max(0, a), k, g, d) for a, k, g, d in C)
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'sound':
        import narrated; V, P = voice(); T = B.T0; ch = [('a', 0.), ('b', T['bunker']), ('c', T['house']), ('d', T['tower']), ('e', T['city']), ('f', T['ever'])]; roots = dict(a=(38, 100, True, .6), b=(40, 104, True, .55), c=(41, 108, True, .6), d=(43, 112, True, .65), e=(38, 118, True, .75), f=(36, 122, True, .85)); narrated.mix(D, dict(total=B.TOTAL, voice=V, phrases=P, chapters=ch), cues(), 'out/bf/film.wav', roots, [(B.when('pyr2', 110), B.when('pyr2', 110) + 3.)])
    else:
        V, P = voice() if os.path.exists(D + '/timing.json') else ([], [])
        if m == 'check':
            prev = 0
            for (f, a, b, at), (i, (t, s)) in zip(V, lines().items()): e = at + b - a; end = B.T0[s] + [x[3] for x in B.S if x[0] == s][0]; print(f'{i:9s} {at:6.1f}-{e:6.1f}  room after {end - e:5.2f}', 'OVERLAPS' if at < prev else ''); prev = e
        if m == 'still':
            I = [letter(grade(get(int(n), IN)), int(n), P) for n in sys.argv[2].split(',')]; I = [cv2.resize(x, (960, 540), interpolation=cv2.INTER_AREA) for x in I]; I += [I[0] * 0] * (-len(I) % 3); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + 3]) for k in range(0, len(I), 3)])[..., ::-1], [1, 88])
        if m == 'video':
            from multiprocessing import Pool; d = sys.argv[2] if len(sys.argv) > 2 else IN; out = sys.argv[3] if len(sys.argv) > 3 else 'videos/long-9-bullet.mp4'; cv2.setNumThreads(1); global job
            def job(n): return letter(grade(get(n, d)), n, P).tobytes()
            p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', 'out/bf/film.wav', '-c:v', 'libx264', '-preset', os.environ.get('PRE', 'medium'), '-crf', '17', '-maxrate', '16M', '-bufsize', '30M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-t', f'{B.TOTAL:.3f}', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
            with Pool(4) as q: [p.stdin.write(x) for x in q.imap(job, range(B.N), chunksize=4)]
            p.stdin.close(); p.wait()
