# Captions, grade, sound and MP4 of #197.   python3 gpu/rpost.py still f0,f1 OUT.jpg | part K N | sound      (FD = folder with the Blender frames)
import sys, os, math, subprocess; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'cine', 'gpu']
import numpy as np, cv2, bpost, rfilm as FM; from rfilm import sm, FPS, N, S, FR, T0
W, H = 1080, 1920; FD = os.environ.get('FD', 'out/rc/ft'); WHT, YEL = '#ffffff', '#ffd23c'; DUR = {s[0]: s[3] for s in S}
# shot, from, to (seconds after the shot starts), text, y, size, colour, [x]
CAP = [('cold', -1, 1.7, 'HOW TALL CAN A', 200, 120, WHT), ('cold', -1, 1.7, 'ROLLER COASTER', 330, 120, WHT), ('cold', -1, 1.7, 'GET?', 520, 260, YEL),
 ('a1', 0, 1.5, '25 m HILL', 170, 170, YEL), ('a1', 1.4, 2.4, 'Too slow.', 1450, 140, WHT), ('a2', .3, 1.6, 'Ride it again!', 1450, 130, WHT),
 ('b1', 0, 1.4, '100 m HILL', 170, 170, YEL), ('b1', 1.5, 2.4, 'Perfect.', 1450, 150, WHT), ('c0', 0, 1.3, '400 m HILL', 170, 170, YEL), ('c1', .95, 2.3, 'Less perfect.', 1450, 140, WHT),
 ('d0', 0, 1.7, '8,849 m HILL', 170, 160, YEL), ('d0', .5, 1.7, 'As tall as Everest', 320, 100, WHT), ('d1', .8, 2.4, 'It took a shortcut.', 1450, 115, WHT),
 ('e0', 0, 2.4, 'FROM SPACE', 170, 155, YEL), ('e0', .9, 2.4, 'Top speed: 4,041 km/h', 1440, 96, WHT), ('f0', 0, 1.2, '2 km LOOP', 170, 170, YEL), ('f0', .2, 1.2, 'old loop', 1370, 62, WHT, 290),
 ('f1', .5, 2.3, 'IT MADE IT!', 1400, 180, YEL), ('g0', .1, 1.1, 'Now the brakes...', 1300, 120, WHT), ('g2', .75, 3.1, 'EXIT THROUGH', 200, 130, WHT), ('g2', .75, 3.1, 'THE GIFT SHOP.', 340, 150, YEL)]
def items(f):
    t = f / FPS; o = []
    for n, a, b, tx, y, z, c, *x in CAP:
        A, B = (T0[n] + a if a >= 0 else -9), T0[n] + b
        if A - .01 <= t < B: d = t - A; o.append((tx, x[0] if x else W / 2, y, z, c, sm(d / .07 + .3) * sm((B - t) / .07 + .2), 1 + .12 * math.exp(-max(0, d) * 14)))
    return o
YY, XX = np.mgrid[0:H, 0:W].astype('f4'); VG = (1 - .14 * np.clip(np.hypot((XX / W - .5), (YY / H - .5)) * 1.5 - .4, 0, 1) ** 1.5)[..., None]
def grade(im): x = im.astype('f4') / 255; g = x.mean(2, keepdims=True); x = np.clip(g + (x - g) * 1.28, 0, 1); x = np.clip(x * .76 + .30 * x * x * (3 - 2 * x), 0, 1); return x * VG
def push(im, t):      # slow push-in on the still view of the big loop, around the 'old loop' label
    if not 0 <= t < 1.2: return im
    h, w = im.shape[:2]; z = 1 + .09 * t; cx, cy = .27 * w, .74 * h; return cv2.warpAffine(im.copy(), np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]]), (w, h), flags=cv2.INTER_CUBIC)
def load(f):      # on top of the 2 km loop the white beams flash past the camera (strobe): a longer exposure, five frames, turns them into streaks
    a, b = round(T0['f1'] * FPS), round(T0['g0'] * FPS); L = range(max(a, f - 2), min(b, f + 3)) if a <= f < b else [f]; I = [cv2.imread(f'{FD}/{n:04d}.jpg') for n in L if os.path.exists(f'{FD}/{n:04d}.jpg')]
    return (I[0] if len(I) == 1 else np.mean([i.astype('f4') for i in I], 0).round().astype('u1'))[..., ::-1]
def frame(f): im = load(f); im = push(im, f / FPS - T0['f0']); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; return bpost.text((np.clip(grade(im), 0, 1) * 255).astype('u1').copy(), items(f))
def sound():
    from realmix import mix; at = lambda n, sim: T0[n] + (sim - next(s[2] for s in S if s[0] == n)) / FPS; o = dict; E = N / FPS; C = []
    def bed(n, a, b, rms, **k): C.append((T0[a], n, 1, o(len=(T0[b] if b else E) - T0[a] + .05, rms=rms, flat=1, fade_in=.02, fade_out=.06, **k)))
    def ev(n, t, rms, ln, fi=.02, fo=.3, **k): C.append((t, n, 1, o(len=ln, rms=rms, fade_in=fi, fade_out=fo, **k)))
    bed('ro_park', 'a1', 'c0', -25, hp=150); bed('ro_park', 'c1', 'd0', -25, hp=150); bed('ro_park', 'd1', 'e0', -25, hp=150); bed('ro_park', 'f0', 'f1', -25, hp=150); bed('ro_park', 'g0', None, -25, hp=150)
    bed('ro_high', 'cold', 'a1', -22); bed('ro_high', 'c0', 'c1', -23); bed('ro_high', 'd0', 'd1', -19); bed('ro_hum', 'e0', 'f0', -20, hp=90); bed('ro_high', 'f1', 'g0', -20)
    ev('ro_dive', 0, -15, 1.75, at=.8); ev('ro_climb', T0['a1'], -16, 2.45); ev('ro_back', T0['a2'], -16, 1.65, at=.4); ev('ro_loop', T0['b1'], -15, 2.45, at=.3); ev('ro_dive', T0['c0'], -14, 1.35, at=1.6, fo=.08)
    ev('ro_loop', T0['c1'], -15, .75, at=.5); ev('ro_rip', at('c1', 27), -13, 2.0); ev('ro_back', T0['d0'], -21, 1.7, at=.2); ev('ro_smash', at('d1', 7), -12, 2.35, fo=.3); ev('ro_rip', T0['d1'] + .7, -18, 1.7, at=.8)
    ev('ro_climb', T0['e0'], -24, 2.4, lp=900); ev('ro_loop', T0['f0'] + .1, -20, 1.15, lp=3000, fi=.3); ev('ro_loop', T0['f1'], -18, 2.3, at=.6); ev('ro_dive', T0['g0'], -14, 1.15, at=1.9, fo=.05); ev('ro_shop', at('g1', 7), -12, 1.45, fo=.2); ev('ro_shop', T0['g2'], -15, 1.6, at=.9, fo=.6); ev('ro_toys', T0['g2'] + .5, -17, 2.6, fo=.4); ev('ro_bell', E - .95, -20, .95, fo=.3)
    mix(C, E, 'out/rc/mix.wav')
def sm_(t, a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        CW = int(os.environ.get('CW', 270)); R = [cv2.resize(frame(int(f)), (CW, CW * 16 // 9), interpolation=cv2.INTER_AREA) for f in sys.argv[2].split(',')]; c = int(os.environ.get('COL', 8)); R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])[..., ::-1])
    if sys.argv[1] == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = N * k // n, N * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '1', f'out/rc/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(frame(f).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait()
    if sys.argv[1] == 'sound': sound()
