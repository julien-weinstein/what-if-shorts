"""Short #201: lettering, colour, shake, sound.   python3 gpu/tpost.py still 10,200 OUT.jpg | sound | film"""
import sys, os, subprocess, math; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import tfilm as F; W, H = 1080, 1920; IN = os.environ.get('FD', 'out/jj/tf'); OUT = 'videos/201-falling-skyscraper.mp4'
FT = lru_cache(None)(lambda z: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', int(z))); YL, WT, INK = (255, 214, 64), (255, 255, 255), (16, 16, 26); TOTAL = F.TOT / 30
T = lambda i: F.S[i]['a'] / 30      # start of shot i
# text on screen: from, to, line, size, colour, height
TX = [(0, T(1), 'WHAT IF A FALLING SKYSCRAPER', 62, WT, 235), (0, T(1), 'KEPT GETTING', 118, YL, 330), (0, T(1), 'TALLER?', 160, YL, 465),
      (T(1), T(2), '200 METRES', 116, YL, 260), (T(1), T(2), 'a normal skyscraper', 56, WT, 362), (T(1) + .7, T(2), '10 buildings gone', 76, WT, 1420),
      (T(2), T(4), '828 METRES', 116, YL, 260), (T(2), T(4), "the world's tallest", 56, WT, 362), (T(3) + .8, T(4), '86 buildings gone', 76, WT, 1420),
      (T(4), T(6), '3 KILOMETRES', 112, YL, 260), (T(4), T(6), 'top hits at 900 km/h', 56, WT, 362), (T(5) + .9, T(6), '1,451 buildings gone', 76, WT, 1420),
      (T(6), T(8), '10 KILOMETRES', 112, YL, 260), (T(6), T(8), 'taller than Everest', 56, WT, 362), (T(8) + .1, TOTAL, '17,956', 190, YL, 300), (T(8) + .1, TOTAL, 'buildings gone', 84, WT, 430)]
SLOW = [(T(1), T(2), 'real time'), (T(2), T(4), 'sped up 2 times'), (T(4), T(6), 'sped up 4 times'), (T(6), T(8), 'sped up 6 times')]
HIT = [(T(1) + .15, 11, .9), (T(3) + .15, 15, 1.2), (T(5) + .2, 19, 1.5), (T(7) + .5, 28, 2.2)]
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
    def fall(a, b, r): ev('tp_groan', a, -29, b - a + .1, rate=r, lp=1500, fo=.2); ev('tp_fall', a, -27, b - a + .15, rate=r, at=.6, lp=2200, fi=.15, fo=.15); ev('jj_metal', a, -30, b - a + .1, rate=r, at=1., fo=.2)
    def land(t, b, db, r): ev('tp_land', t, db, b - t, rate=r, lp=2400, fo=.25); ev('jj_down', t + .15, db - 6, b - t - .15, rate=r, at=1., lp=2200, fi=.05, fo=.25); ev('bt_hit', t, db + 1, 2., rate=r)
    fall(0, T(1), 1.); land(T(1), T(2), -17, 1.); fall(T(2), T(3), .85); land(T(3) + .08, T(4), -16, .85); fall(T(4), T(5), .7); land(T(5) + .1, T(6), -14.5, .72); fall(T(6), T(7) + .4, .6); land(T(7) + .45, TOTAL, -13, .62); ev('jj_impact', T(7) + .45, -11, TOTAL - T(7) - .45, rate=.9); ev('jj_impact', T(5) + .1, -14, T(6) - T(5) - .1)
    bed('co_city', 0, T(4), -27, hp=300); bed('co_wind', T(4), TOTAL, -26, hp=300); bed('co_wind', 0, TOTAL, -28, hp=450)
    mix(C, TOTAL, 'out/jj/tmix.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'sound': sound()
    if m == 'still': I = [cv2.resize(letter(grade(get(int(n)), int(n)), int(n)), (360, 640), interpolation=cv2.INTER_AREA) for n in sys.argv[2].split(',')]; I += [I[0] * 0] * (-len(I) % 5); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + 5]) for k in range(0, len(I), 5)])[..., ::-1], [1, 88])
    if m == 'film': p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', 'out/jj/tmix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE); [p.stdin.write(letter(grade(get(f), f), f).tobytes()) for f in range(F.TOT)]; p.stdin.close(); p.wait(); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
