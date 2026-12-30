"""Short #202: lettering, colour, shake, sound.   python3 gpu/kpost.py comp (fire into every drawn frame; many at once) | still 10,200 OUT.jpg | sound | film"""
import sys, os, subprocess, math; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import kfilm as F; W, H = 1080, 1920; IN = os.environ.get('FD', 'out/jj/kc'); OUT = 'videos/202-jumbo-full-tanks.mp4'
FT = lru_cache(None)(lambda z: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', int(z))); YL, WT, INK = (255, 214, 64), (255, 255, 255), (16, 16, 26); TOTAL = F.TOT / 30
T = lambda i: F.S[i]['a'] / 30      # start of shot i
# text on screen: from, to, line, size, colour, height
TX = [(0, T(1), 'WHAT IF A JUMBO JET', 74, WT, 225), (0, T(1), 'CRASHED WITH', 104, WT, 318), (0, T(1), 'FULL TANKS?', 146, YL, 440),
      (T(1), T(2), 'NORMAL SIZE', 112, YL, 250), (T(1), T(2), '180 tonnes of fuel', 60, WT, 350), (T(1) + 1., T(2), 'would fill up 4,500 cars', 62, WT, 1420),
      (T(2), T(3), '10x BIGGER', 124, YL, 250), (T(2), T(3), '180,000 tonnes of fuel', 60, WT, 350), (T(2) + 1.3, T(3), 'nearly a day of US jet fuel', 62, WT, 1420),
      (T(3), T(4), '30x BIGGER', 124, YL, 250), (T(3), T(4), '4.9 million tonnes of fuel', 60, WT, 350), (T(3) + 1.3, T(4), "9 hours of the world's oil", 62, WT, 1420),
      (T(4), T(5), '100x BIGGER', 124, YL, 250), (T(4), T(5), '180 million tonnes of fuel', 60, WT, 350), (T(4) + 1.3, T(5), "2 weeks of the world's oil", 62, WT, 1420),
      (T(5), TOTAL, '300x BIGGER', 124, YL, 250), (T(5), TOTAL, '4.9 billion tonnes of fuel', 60, WT, 350), (T(5) + 1.3, TOTAL, "A WHOLE YEAR", 112, YL, 1310), (T(5) + 1.3, TOTAL, "of the world's oil", 70, WT, 1405)]
SLOW = [(T(1), T(2), 'real time'), (T(2), T(3), 'sped up 2 times'), (T(3), T(4), 'sped up 4 times'), (T(4), T(5), 'sped up 6 times'), (T(5), TOTAL, 'sped up 10 times')]
HIT = [(T(1) + .9, 8, .8), (T(2) + .6, 10, 1.), (T(3) + .5, 13, 1.3), (T(4) + .5, 17, 1.6), (T(5) + .5, 22, 2.)]
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VIG = (1 - .14 * np.clip(np.hypot((xx / W - .5) * .95, (yy / H - .5) * 1.05) * 1.55 - .35, 0, 1) ** 1.6)[..., None]
def grade(im, n):
    x = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); t = n / 30; a = min(26, sum(A * math.exp(-(t - h) / L * 2.2) for h, A, L in HIT if 0 <= t - h < 2.5 * L))
    if a > .3: g = lambda f, p: math.sin(t * f * 6.283 + p) + .6 * math.sin(t * f * 1.9 * 6.283 + p * 2.1); k = 1 + 2.4 * a / W; x = cv2.warpAffine(x, np.float32([[k, 0, W / 2 * (1 - k) + a * .7 * g(6.1, 1.)], [0, k, H / 2 * (1 - k) + a * .7 * g(7.3, 4.)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    x = x[..., ::-1].astype('f4') / 255; b = cv2.GaussianBlur(cv2.resize(np.clip(x - .74, 0, 1), (270, 480)), (0, 0), 9); x = x + cv2.resize(b, (W, H)) * .3; g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * 1.12, 0, 1); x = x + .20 * (x * x * (3 - 2 * x) - x); return np.clip(x * VIG * 255, 0, 255).astype('u1')
def letter(im, n):
    t = n / 30; im = Image.fromarray(im); d = ImageDraw.Draw(im); D = lambda y, s, z, c, st=.08: d.text((W / 2, y), s, font=FT(z), fill=c, anchor='mm', stroke_width=max(2, round(z * st)), stroke_fill=INK)
    for a, b, s, z, c, y in TX:
        if a <= t < b: D(y, s, z, c)
    for a, b, s in SLOW:
        if a <= t < b: D(428, s, 38, WT)
    return np.asarray(im)
def get(n): return cv2.imread(f'{IN}/{n:05d}.jpg')
def sound():
    from realmix import mix; o = dict; C = []
    def bed(n, a, b, db, **k): C.append((a, n, 1, o(len=b - a + .15, rms=db, flat=1, fade_in=k.pop('fi', .1), fade_out=k.pop('fo', .15), **k)))
    def ev(n, t, db, L, **k):
        q = {a: v for a, v in k.items() if a not in ('fi', 'fo')}; e = o(len=L, fade_in=k.get('fi', .005), fade_out=k.get('fo', .7)); C.append((t, n, 1, o(rms=db, **e, **q))); C.append((t, n, 1, o(rms=db - 3, hp=220, **e, **q)))
    def boom(t, b, n, db, r, m='kf_burst2'): ev(n, t, db, b - t, rate=r, fo=.25); ev(m, t + .45, db - 4, b - t - .45, rate=r * .95, fi=.1, fo=.25); ev('kf_roar', t + .3, db - 5, b - t - .3, rate=max(.75, r + .1), fi=.4, fo=.25)
    def slide(a, b, n, db, r): ev(n, a, db, b - a, rate=r, lp=2400, fi=.08, fo=.25)
    ev('kf_big', 0, -14, T(1), at=.1, fo=.25); ev('kf_roar', 0, -18, T(1), fo=.25); slide(0, T(1), 'jj_plough', -22, 1.)
    slide(T(1), T(1) + 1., 'jj_scrape', -22, 1.); slide(T(1) + .75, T(2), 'jj_crash', -20, 1.); boom(T(1) + .85, T(2), 'kf_burst', -16, 1.1)
    slide(T(2), T(3), 'jj_town', -21, .9); boom(T(2) + .55, T(3), 'kf_burst', -15, .9)
    slide(T(3), T(4), 'jj_down', -20, .9); slide(T(3), T(4), 'jj_metal', -25, .85); boom(T(3) + .5, T(4), 'kf_burst2', -14.5, .85, 'kf_burst')
    slide(T(4), T(5), 'jj_plough', -20, .85); slide(T(4), T(5), 'jj_down', -23, .7); boom(T(4) + .5, T(5), 'kf_big', -13, .85)
    slide(T(5), TOTAL, 'jj_mount', -19, .8); boom(T(5) + .5, TOTAL, 'kf_huge', -12, 1.); ev('jj_impact', T(5) + .5, -13, TOTAL - T(5) - .5, rate=.9, fo=.3)
    for a, n, db, r in ((T(4) + 2.1, 'kf_burst', -13, .8), (T(4) + 2.7, 'kf_burst2', -12, .8), (T(4) + 3.5, 'kf_big', -13, .95), (T(5) + 1.5, 'kf_burst2', -12, .75), (T(5) + 2.3, 'kf_big', -12, .8)):      # where the fire grows fastest
        b = T(5) if a < T(5) else TOTAL; ev(n, a, db, b - a, rate=r, fo=.25); C.append((a, n, 1, o(rms=db - 2, len=b - a, hp=450, rate=r, fade_in=.005, fade_out=.25)))
    bed('co_wind', 0, TOTAL, -28, hp=300); bed('co_city', 0, T(4), -31, hp=400)
    mix(C, TOTAL, 'out/jj/kmix.wav')
def comp(src='out/jj/kf'):      # lays the simulated fire into the drawn frames
    import kfire, time; os.makedirs(IN, exist_ok=True)
    for n in range(F.TOT):
        o, s = f'{IN}/{n:05d}.jpg', f'{src}/{n:05d}'
        if os.path.exists(o) or not os.path.exists(s + '.jpg'): continue
        try: os.close(os.open(o + '.lock', os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        i, k = F.FR[n]; q = F.S[i]; im = cv2.resize(cv2.imread(s + '.jpg')[..., ::-1], (W, H), interpolation=cv2.INTER_LANCZOS4); x = kfire.fire(im, np.load(s + '.npz'), F.firefile(q['env'], q['f0'] + k * q['rate'])); cv2.imwrite(o + '.t.jpg', x[..., ::-1], [1, 95]); os.replace(o + '.t.jpg', o); os.remove(o + '.lock')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'comp': comp(*sys.argv[2:])
    if m == 'sound': sound()
    if m == 'still': I = [cv2.resize(letter(grade(get(int(n)), int(n)), int(n)), (360, 640), interpolation=cv2.INTER_AREA) for n in sys.argv[2].split(',')]; I += [I[0] * 0] * (-len(I) % 5); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + 5]) for k in range(0, len(I), 5)])[..., ::-1], [1, 88])
    if m == 'film': p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', 'out/jj/kmix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '14M', '-g', '60', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE); [p.stdin.write(letter(grade(get(f), f), f).tobytes()) for f in range(F.TOT)]; p.stdin.close(); p.wait(); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
