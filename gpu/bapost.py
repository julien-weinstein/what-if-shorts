"""Short #200: lettering, colour, shake, sound.   python3 gpu/bapost.py still 10,200 OUT.jpg | sound | film"""
import sys, os, subprocess, math; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0, 'cine', 'blender']
import numpy as np, cv2; from functools import lru_cache; from PIL import Image, ImageDraw, ImageFont; import bafilm as F; W, H = 1080, 1920; IN = os.environ.get('FD', 'out/fc/bf'); OUT = 'videos/200-steel-ball.mp4'
FT = lru_cache(None)(lambda z: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', int(z))); YL, WT, INK = (255, 214, 64), (255, 255, 255), (16, 16, 26); TOTAL = F.TOT / 30
T = lambda i: F.S[i]['a'] / 30      # start of shot i
# text on screen: from, to, line, size, colour, height
TX = [(0, T(1), 'CAN ANYTHING STOP', 88, WT, 250), (0, T(1), 'THIS STEEL BALL?', 104, YL, 360), (0, T(1), '10 metres wide  ·  4,100 tonnes', 50, WT, 450),
      (T(1), T(3), 'BRICK HOUSE', 104, WT, 250), (T(1), T(3), '100 km/h', 96, YL, 360), (T(2) + .9, T(3), "It didn't notice.", 62, WT, 1440),
      (T(3), T(5), 'CONCRETE BUNKER', 96, WT, 250), (T(3), T(5), '1,000 km/h', 96, YL, 360), (T(3), T(4), 'walls 3 metres thick', 56, WT, 1440), (T(4) + 1.2, T(5), 'Were 3 metres thick.', 60, WT, 1440),
      (T(5), T(7), 'THREE SKYSCRAPERS', 88, WT, 250), (T(5), T(7), '5,000 km/h', 96, YL, 360), (T(6) + 1.5, T(7) - .2, 'Zero for three.', 62, WT, 1440),
      (T(7), T(9), 'A WHOLE CITY', 104, WT, 250), (T(7), T(9), '40,000 km/h', 96, YL, 360), (T(9) + .3, TOTAL, 'NOPE.', 170, YL, 330)]
SLOW = [(T(1), T(3), 'slowed 1.5 times'), (T(3), T(5), 'slowed 10 times'), (T(5), T(6), 'slowed 40 times'), (T(7), T(8), 'slowed 80 times'), (T(8) + 36 / 30, TOTAL, 'real time')]
SLOW += [(T(6), T(7), 'real time')]
HIT = [(9 / 30, 14, .7), (T(1) + .7, 16, .6), (T(3) + .8, 18, .6), (T(5) + .55, 12, 1.), (T(6) + .1, 12, 3.), (T(8) + 1.25, 26, 1.8)]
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
        if a <= t < b and t < T(9): D(446, s, 40, WT)
    return np.asarray(im)
def get(n): return cv2.imread(f'{IN}/{n:05d}.jpg')
def sound():
    from realmix import mix; o = dict; C = []
    def bed(n, a, b, db, **k): C.append((a, n, 1, o(len=b - a + .15, rms=db, flat=1, fade_in=k.pop('fi', .1), fade_out=k.pop('fo', .15), **k)))
    def ev(n, t, db, L, **k):
        q = {a: v for a, v in k.items() if a not in ('fi', 'fo')}; e = o(len=L, fade_in=k.get('fi', .005), fade_out=k.get('fo', .7)); C.append((t, n, 1, o(rms=db, **e, **q))); C.append((t, n, 1, o(rms=db - 3, hp=220, **e, **q)))
    ev('fc_glasstower', 0, -13, T(1) - .02, at=.3, fo=.1)
    for a, b, db in ((T(1), T(1) + .7, -16), (T(1) + .7, T(3), -24), (T(3), T(3) + .8, -16), (T(3) + .8, T(5), -26)): bed('ba_roll', a, b, db); C.append((a, 'ba_roll', 1, o(len=b - a, rms=db - 5, hp=180, flat=1, fade_in=.05, fade_out=.1)))
    bed('bg_dust', T(1) + .7, T(3), -27); ev('ba_brick', T(1) + .65, -12, 1.8); ev('ba_brick', T(2), -13, T(3) - T(2), rate=.85, at=.5, fi=.05)
    bed('co_wind', T(3), T(5), -27); ev('ba_bunk', T(3) + .78, -11, 2.2); ev('ba_bunk', T(4), -12, T(5) - T(4), rate=.8, at=.7, fi=.05)
    bed('co_city', T(5), T(7), -26); ev('fc_wall', T(5) + .5, -12, 2.4, rate=.6); ev('fc_windows', T(5) + .7, -23, 2.2, rate=.8); ev('fc_collapse', T(6), -11, 6.1, at=1.8); ev('fc_windows', T(6), -23, 3., rate=.8); ev('fc_glasstower', T(6) + 1.6, -15, 4., rate=.8)
    bed('co_wind', T(7), T(8), -22); bed('fc_fast', T(7), T(8) + 1.2, -17, lp=1800); ev('fc_pass', T(8) + 1.15, -9, 4.9, at=3.3, rate=.85); ev('fc_shock', T(8) + 1.6, -12, 4.4, at=1.); ev('fc_collapse', T(8) + 2.2, -14, TOTAL - T(8) - 2.2, at=3.); bed('co_wind', T(9), TOTAL, -26)
    bed('co_wind', 0, TOTAL, -27, hp=450)
    mix(C, TOTAL, 'out/fc/bmix.wav')
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'sound': sound()
    if m == 'still': I = [cv2.resize(letter(grade(get(int(n)), int(n)), int(n)), (360, 640), interpolation=cv2.INTER_AREA) for n in sys.argv[2].split(',')]; I += [I[0] * 0] * (-len(I) % 5); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(I[k:k + 5]) for k in range(0, len(I), 5)])[..., ::-1], [1, 88])
    if m == 'film': p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', 'out/fc/bmix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE); [p.stdin.write(letter(grade(get(f), f), f).tobytes()) for f in range(F.TOT)]; p.stdin.close(); p.wait(); print(OUT, os.path.getsize(OUT) / 1e6, 'MB')
