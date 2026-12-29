# Lettering, colour, sound and MP4 of #12 (monster truck) and #199 (boulder).   python3 gpu/tkpost.py S|R still f,f OUT.jpg | sound | part K N | join      (FD = folder of frames per shot)
import sys, os, re, math, json, subprocess, glob; os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path[:0] = ['blender', 'cine', 'gpu']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import tkfilm as T
K = sys.argv[1]; L = dict(S=T.S, R=T.R)[K]; FPS = 30; W, H = (1920, 1080) if K == 'S' else (1080, 1920); FD = os.environ.get('FD', dict(S='out/bt/fs', R='out/bt/fr')[K]); OUT = dict(S='videos/long-12-monster-truck.mp4', R='videos/199-boulder.mp4')[K]; WD = f'out/bt/post{K}'; os.makedirs(WD, exist_ok=True); DV = 'long/big-truck'
T0, FR, t = {}, [], 0
for s in L: T0[s[0]] = t / FPS; n = round(s[3] * FPS); FR += [(s[0], s[2] + i) for i in range(n)]; t += n
N = t; DUR = {s[0]: s[3] for s in L}; SIZE = dict(s1='3.4 m', s2='14 m', s3='40 m', s4='75 m', s5='130 m', s6='210 m', s7='425 m', s8='1 km', s9='3 km')
YL, WT, INK = (255, 214, 64), (255, 255, 255), (16, 16, 26); FT = lru_cache(None)(lambda z: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', int(z)))
def voice():
    ch = json.load(open(DV + '/timing.json'))[0]; S = ch['scenes']; at = {i: T0[s[0]] + o for s in L for i, o in s[5]}; V, P = [], []
    for k, s in enumerate(S):
        a0 = max(0, s['start'] - .06); a1 = s['end'] + .12 if k == len(S) - 1 else min(s['end'] + .25, (s['end'] + S[k + 1]['start']) / 2 + .05); t = at[s['scene']]; V.append((ch['file'], a0, a1, t, s['scene'])); cur = []; ws = [w for w in ch['words'] if s['start'] - .02 <= w[1] < s['end']]
        for j, w in enumerate(ws):
            cur.append(w)
            if re.search(r'[.?!]$', w[0]) or j == len(ws) - 1: P.append([t + cur[0][1] - a0, t + cur[-1][2] - a0 + .45, ' '.join(x[0] for x in cur)]); cur = []
    for a, b in zip(P, P[1:]): a[1] = min(a[1], b[0])
    return V, P
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .15 * np.clip(np.hypot((xx / W - .5) * 1.05, (yy / H - .5) * .95) * 1.55 - .35, 0, 1) ** 1.6)[..., None]
if K == 'S': VIG = VIG * (1 - np.clip((yy / H - .82) / .18, 0, 1) ** 1.2 * .28)[..., None]
def raw(f): n, k = FR[f]; p = f'{FD}2/{n}/{k:04d}.jpg'; return cv2.imread(p if os.path.exists(p) else f'{FD}/{n}/{k:04d}.jpg')      # FD2: shots drawn again with gable walls
def grade(im):
    if im.shape[1] != W: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
    x = im[..., ::-1].astype('f4') / 255; b = cv2.GaussianBlur(x, (0, 0), 1.6); x = x + .35 * (x - b); g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.22, 0, 1); x = x * 1.10; x = np.clip(x + .30 * (x * x * (3 - 2 * x) - x), 0, 1); return np.clip(x * VIG * 255, 0, 255).astype('u1')
CAP = {'r1': ['2 METRES'], 'r2': ['14 METRES'], 'r3': ['60 METRES'], 'r4': ['150 METRES'], 'r5': ['360 METRES'], 'r6': ['900 METRES', '1 billion tonnes']}
def letter(im, f, P):
    t = f / FPS; n = FR[f][0]; im = Image.fromarray(im).convert('RGBA'); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(l); u = t - T0[n]
    def X(x, y, s, z, c=WT, an='mm', st=.075): d.text((x, y), s, font=FT(round(z)), fill=(*c, 255), anchor=an, stroke_width=max(1, int(z * st)), stroke_fill=(*INK, 240))
    if K == 'S':
        if n == 'title': X(W / 2, 852, 'WHAT IF A MONSTER TRUCK', 96); X(W / 2, 972, 'KEPT GETTING BIGGER?', 128, YL)
        elif n[:2] in SIZE and n != 'end': a = 1 + .16 * math.exp(-u * 12) * (n[-1] == 'a'); X(70, 58, SIZE[n[:2]], 150 * a, YL, 'lt')
        for a, b, x in P:
            if a <= t < b and n != 'title': X(W / 2, H - 84, x, 54 if len(x) < 52 else 46, st=.12)
    else:
        if n == 'r0': X(W / 2, 250, 'WHAT IF A BOULDER', 98); X(W / 2, 368, 'KEPT GETTING', 118, YL); X(W / 2, 505, 'BIGGER?', 178, YL)
        elif n in CAP: a = 1 + .14 * math.exp(-u * 12); X(W / 2, 270, CAP[n][0], 150 * a if len(CAP[n][0]) < 10 else 138 * a, YL); [X(W / 2, 400, q, 88) for q in CAP[n][1:] if u > .9]
        elif n == 'r7' and u > .8: X(W / 2, 1290, 'There was a', 100); X(W / 2, 1410, 'downtown here.', 112, YL)
    im.alpha_composite(l); return np.asarray(im.convert('RGB'))
def act():
    z = np.load('out/bt/act.npz'); from scipy.ndimage import gaussian_filter1d as gf
    def env(shot, floor=.45):      # loudness follows how much breaks at that moment
        s = T.ALL[shot]; a = z[dict(land='g4').get(s[1], s[1])]; a = gf(a ** .5, 2.5); q = a[s[2]:s[2] + round(s[3] * FPS)]; q = q / max(1e-9, np.percentile(q, 90)); return lambda t: floor + (1 - floor) * np.clip(np.interp(t * FPS, np.arange(len(q)), q), 0, 1.25)
    return env
def sound():
    from realmix import mix; o = dict; C = []; env = act(); E = N / FPS
    def both(t, n, db, ln, **k): k.setdefault('fade_in', .02); k.setdefault('fade_out', .1); C.append((t, n, 1., o(rms=db, len=ln, **k))); C.append((t, n, 1., o(k, hp=220, rms=db - 4, len=ln)))      # phones play nothing under 150 Hz: the upper part once more
    def shot(n, snd, db, **k): both(T0[n], snd, db, DUR[n] + .08, env=env(n), **k)
    def bed(a, b, snd, db, **k): both(T0[a], snd, db, (T0[b] if b else E) - T0[a] + .1, flat=1, **k)
    if K == 'S':
        V, P = voice(); [C.append((t, DV + '/vo/' + os.path.basename(f), 1, o(at=a, len=b - a, fade_in=.02, fade_out=.05, rms=-16.5, voice=1))) for f, a, b, t, _ in V]
        C.append((0, 'bg_engine', 1., o(hp=300, rms=-29, len=T0['s9a'], flat=1, fade_out=.5)))      # keeps the place audible on a phone between two collapses
        bed('title', 's1a', 'bg_engine2', -21, rate=.8); shot('title', 'bg_tower', -14, at=.6)
        bed('s1a', 's2a', 'bg_engine', -19); both(T0['s1a'] + .42, 'bg_cars', -11, 2.6, fade_out=.8); both(T0['s1a'] + .40, 'bg_step', -13, 2., fade_out=.8); both(T0['s1b'] + .55, 'bg_cars', -14, 1.6, rate=.9, fade_out=.3)
        bed('s2a', 's3a', 'bg_engine', -21, rate=.80); shot('s2a', 'bg_house', -13); shot('s2b', 'bg_street', -13); shot('s2c', 'bg_house', -13, at=2.2, rate=.92)
        bed('s3a', 's4a', 'bg_engine2', -20, rate=1.25); shot('s3a', 'bg_street', -13, rate=.85); shot('s3b', 'bg_street', -12, at=4., rate=.8); shot('s3c', 'bg_house', -13, rate=.75, at=1.)
        bed('s4a', 's5a', 'bg_engine2', -20, rate=1.05); shot('s4a', 'bg_block', -13); shot('s4b', 'bg_block', -12, at=3.6, rate=.92); shot('s4c', 'bg_block', -13, at=1.5, rate=.85)
        bed('s5a', 's6a', 'bg_engine2', -21, rate=.95); shot('s5a', 'bg_stadium', -12); shot('s5b', 'bg_stadium', -12, at=3.8, rate=.95)
        bed('s6a', 's7a', 'bg_engine2', -21, rate=.85); shot('s6a', 'bg_tower', -13, at=.2); shot('s6b', 'bg_tower', -12, at=2.5, rate=1.08); shot('s6c', 'bg_tower', -13, at=5., rate=.95)
        bed('s7a', 's8a', 'bg_engine2', -22, rate=.75); shot('s7a', 'bg_sky', -12); shot('s7b', 'bg_sky', -12, at=4., rate=.95); shot('s7c', 'bg_sky', -11, at=7.2, rate=.9)
        bed('s8a', 's9a', 'bg_engine2', -22, rate=.65); shot('s8a', 'bg_sky', -12, rate=.8, at=1.); shot('s8b', 'bg_block', -13, rate=.65); shot('s8b', 'bg_sky', -13, rate=.75, at=5.); shot('s8c', 'bg_sky', -12, rate=.72, at=2.)
        hit = T0['s9c'] + (270 - 246) / FPS; both(T0['s9a'], 'bt_fall', -18, hit - T0['s9a'], flat=1, fade_in=.6, fade_out=.05); both(T0['s9b'], 'bt_fall', -16, hit - T0['s9b'], at=1.0, rate=.85, fade_in=.8, fade_out=.1)
        both(hit, 'bt_blast', -12, 6., fade_out=2.); both(hit + .8, 'bt_hit', -11, 6., fade_out=2.); both(hit + 1.3, 'bg_sky', -13, 9., rate=.7, fade_in=1., fade_out=2.); both(T0['s9d'] + .3, 'bt_metal', -14, 2.4, fade_in=.2, fade_out=.7); both(T0['s9d'] + 3.0, 'bt_metal', -13, 2.6, at=4.3, fade_in=.2, fade_out=.8); both(T0['s9d'] + 1., 'bt_city', -16, 6.5, flat=1, fade_in=1., fade_out=1.5)
        bed('end', None, 'bg_dust', -21, fade_in=.8, fade_out=.3); both(T0['end'], 'bt_after', -21, DUR['end'], flat=1, fade_out=.3)
    else:
        def roll(a, db, r): both(T0[a], 'bg_rock', db, DUR[a] + .08, flat=1, rate=r)
        shot('r0', 'bg_sky', -12, at=2., fade_in=.005); roll('r0', -16, .8)
        both(T0['r1'] - .05, 'bt_fall', -22, .5, at=1.); both(T0['r1'] + .42, 'bg_step', -11, 1.9, fade_out=.2); both(T0['r1'] + .42, 'bg_cars', -11, 1.95, fade_out=.1); both(T0['r1'] + 1.15, 'bg_cars', -14, 1.2, rate=1.1, fade_out=.1); bed('r1', 'r2', 'co_garden', -31)
        shot('r2', 'bg_house', -12, rate=1.05); shot('r2', 'bg_street', -15, at=2.); roll('r2', -19, 1.25); shot('r3', 'bg_street', -12, rate=.85); roll('r3', -16, 1.05)
        shot('r4', 'bg_stadium', -12); shot('r4', 'bg_block', -16, at=2.); roll('r4', -16, .92); shot('r5', 'bg_sky', -11, at=5.); roll('r5', -16, .82); shot('r6', 'bg_sky', -11, rate=.78, at=.5); roll('r6', -14, .7); shot('r7', 'bg_sky', -14, rate=.72, at=4.); both(T0['r7'], 'bg_dust', -20, DUR['r7'], flat=1, fade_in=.8, fade_out=.1); roll('r7', -18, .65)
    mix(C, E, WD + '/mix.wav')
if __name__ == '__main__':
    m = sys.argv[2]
    if m == 'sound': sound()
    if m in ('still', 'part'): P = voice()[1] if K == 'S' else []
    if m == 'still': w, h, c = (640, 360, 3) if K == 'S' else (270, 480, 8); I = [cv2.resize(letter(grade(raw(int(q))), int(q), P), (w, h), interpolation=cv2.INTER_AREA) for q in sys.argv[3].split(',')]; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[4], np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)])[..., ::-1])
    if m == 'part':
        k, n = int(sys.argv[3]), int(sys.argv[4]); a, b = N * k // n, N * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-maxrate', '22M', '-bufsize', '40M', '-pix_fmt', 'yuv420p', '-threads', '1', f'{WD}/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(letter(grade(raw(q)), q, P).tobytes()) for q in range(a, b)]; p.stdin.close(); p.wait()
    if m == 'join': open(WD + '/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in sorted(glob.glob(WD + '/p??.mp4')))); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', WD + '/list.txt', '-i', WD + '/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT, os.path.getsize(OUT) / 1e6, 'MB', N / FPS, 's')
