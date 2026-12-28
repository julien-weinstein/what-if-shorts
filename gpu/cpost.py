# Captions, grade, sound and MP4 of #196.   python3 gpu/cpost.py still f0,f1 OUT.jpg | part K N | sound      (FD = folder with the Blender frames)
import sys, os, math, subprocess; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'cine', 'gpu']
import numpy as np, cv2, bpost, cfilm as FM; from cfilm import sm, FPS, N, S, FR, T0
W, H = 1080, 1920; FD = os.environ.get('FD', 'out/co/f'); WHT, YEL = '#ffffff', '#ffd23c'; DUR = {s[0]: s[3] for s in S}
# shot, from, to (seconds after the shot starts), text, y, size, colour
CAP = [('s1', -1, 1.95, 'WHAT IF A COKE + MENTOS', 200, 90, WHT), ('s1', -1, 1.95, 'ROCKET KEPT GETTING', 310, 100, WHT), ('s1', -1, 1.95, 'BIGGER?', 500, 240, YEL), ('s2', 1.05, 2.2, 'Normal bottle: 28 m up.', 1430, 92, WHT),
 ('p1', 0, 1.3, 'HUMAN SIZE', 230, 160, YEL), ('p2', 1.5, 3.2, '59 m up.', 1390, 130, WHT), ('b1', 0, 1.7, '1 TONNE', 230, 200, YEL), ('b1', 1.8, 3., 'Uh oh.', 1390, 150, WHT), ('b2', .95, 2.3, 'It was a nice shed.', 1430, 104, WHT),
 ('t1', 0, 2.7, 'SKYSCRAPER SIZE', 170, 130, YEL), ('t1', 1., 2.7, '2 million tonnes of cola', 1470, 84, WHT), ('t2', .1, 1.5, 'Any second now...', 1430, 110, WHT), ('t3', .15, 2.1, 'Too heavy. Never moves.', 1470, 92, WHT),
 ('h0', 0, 1.5, '20,000 SMALL ONES', 200, 120, YEL), ('h0', .55, 1.5, 'under a house', 330, 110, WHT), ('h1', .75, 1.7, 'IT FLIES!', 1430, 180, YEL), ('h2', .35, 1.9, 'Nobody planned the landing.', 1470, 80, WHT), ('h3', 1.95, 3.8, 'OPEN HOUSE.', 300, 170, YEL)]
def items(f):
    t = f / FPS; o = []
    for n, a, b, tx, y, z, c in CAP:
        A, B = (T0[n] + a if a >= 0 else -9), T0[n] + b
        if A - .01 <= t < B: d = t - A; o.append((tx, W / 2, y, z, c, sm(d / .07 + .3) * sm((B - t) / .07 + .2), 1 + .12 * math.exp(-max(0, d) * 14)))
    return o
YY, XX = np.mgrid[0:H, 0:W].astype('f4'); VG = (1 - .14 * np.clip(np.hypot((XX / W - .5), (YY / H - .5)) * 1.5 - .4, 0, 1) ** 1.5)[..., None]
def grade(im): x = im.astype('f4') / 255; g = x.mean(2, keepdims=True); x = np.clip(g + (x - g) * 1.28, 0, 1); x = np.clip(x * .76 + .30 * x * x * (3 - 2 * x), 0, 1); return x * VG
def frame(f): im = cv2.imread(f'{FD}/{f:04d}.jpg')[..., ::-1]; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; return bpost.text((np.clip(grade(im), 0, 1) * 255).astype('u1').copy(), items(f))
def sound():
    from realmix import mix; at = lambda n, sim: T0[n] + (sim - next(s[2] for s in S if s[0] == n)) / FPS; e = lambda n: T0[n] + DUR[n]; o = dict
    BED = -28      # the place itself is always heard: no holes that sound like the audio stopped
    C = [(0, 'co_garden', 1, o(len=T0['t1'] + .1, rms=BED, hp=150, fade_out=.15)), (T0['t1'], 'co_city', 1, o(len=T0['h0'] - T0['t1'], rms=BED + 1, hp=120, fade_in=.05, fade_out=.1)), (T0['h0'], 'co_garden', 1, o(at=3, len=N / FPS - T0['h0'], rms=BED, hp=150, fade_in=.1)),
      (at('s2', 45), 'co_rain', 1, o(len=1.7, rms=-27, fade_in=.3, fade_out=.5)), (T0['p2'] + .2, 'co_air', 1, o(len=3., rms=-21, fade_in=.4, fade_out=.3)), (T0['p2'] + .8, 'co_rain', 1, o(len=2.4, rms=-25, fade_in=.4, fade_out=.4)), (T0['b1'] + 1.4, 'co_air', 1, o(len=2., rms=-24, fade_in=.6, fade_out=.1)),
      (at('b2', 118), 'co_debris', 1, o(len=T0['t1'] - at('b2', 118) + .1, rms=-22, fade_in=.1, fade_out=.2)), (T0['t1'], 'co_fizz', 1, o(at=.2, len=2.4, rms=-26, fade_in=.05, fade_out=.8)), (T0['t3'], 'co_rain', 1, o(len=DUR['t3'], rms=-24, fade_in=.1, fade_out=.2)),
      (T0['h0'], 'co_creak', 1, o(len=2., rms=-22, fade_in=.05, fade_out=.3)), (T0['h2'] - .2, 'co_rain', 1, o(len=2.6, rms=-23, fade_in=.3, fade_out=.3)), (T0['h2'], 'co_air', 1, o(at=.6, len=2.6, rms=-22, fade_in=.3, fade_out=.1)), (at('h3', 145), 'co_debris', 1, o(len=2.4, rms=-23, fade_in=.3, fade_out=.9)),
      (at('s1', 15) - .25, 'co_small', .75, o(len=1.9, fade_out=.5)), (T0['s2'] + .5, 'co_wind', .10, o(at=2., len=1.5, hp=250, fade_in=.3, fade_out=.3)),
      (at('p1', 15) - .15, 'co_person', .85, o(fade_out=.4)), (T0['p2'] + 1.2, 'co_wind', .16, o(at=1.9, len=2., hp=200, fade_in=.5, fade_out=.1)),
      (at('b1', 12) - .15, 'co_big', .8, o(len=3.5, fade_out=.4, env=lambda t: 1 - .45 * sm_(t, 1.6, 3.)), ), (at('b2', 110) - .75, 'co_big', .30, o(at=.4, len=.8, fade_in=.6, pan=-.4)), (at('b2', 112) - .06, 'co_shed', 1., o()), (at('b2', 135), 'co_fizz', .10, o(at=.5, len=1.6, fade_out=.1)),
      (at('t1', 10), 'co_stadium', .62, o(len=e('t1') - at('t1', 10), fade_in=1.4, lp=2500, fade_out=.03)), (T0['t2'], 'co_stadium', .95, o(at=2, len=DUR['t2'], fade_in=.03, fade_out=.03)), (T0['t3'], 'co_stadium', .42, o(at=4, len=DUR['t3'], fade_in=.03, fade_out=.2, lp=1800)),
      (at('h1', 15) - .25, 'co_house', .95, o(len=2.1, at=.1, fade_out=.45)), (T0['h2'], 'co_wind', .30, o(at=1.9, len=1.9, hp=160, fade_in=.15, fade_out=.05)), (T0['h3'], 'co_wind', .45, o(at=2.2, len=.8, hp=200, fade_in=.05, fade_out=.1)),
      (at('h3', 127) - .03, 'co_crash', 1., o()), (at('h3', 131), 'co_big', .28, o(at=.5, len=1.6, fade_out=1.)), (at('h3', 165), 'co_fizz', .12, o(at=.5, len=3., fade_in=.6)), (at('h3', 198), 'co_plank', .22, o())]
    mix(C, N / FPS, 'out/co/mix.wav')
def sm_(t, a, b): x = np.clip((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        CW = int(os.environ.get('CW', 270)); R = [cv2.resize(frame(int(f)), (CW, CW * 16 // 9), interpolation=cv2.INTER_AREA) for f in sys.argv[2].split(',')]; c = int(os.environ.get('COL', 8)); R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])[..., ::-1])
    if sys.argv[1] == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = N * k // n, N * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '1', f'out/co/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(frame(f).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait()
    if sys.argv[1] == 'sound': sound()
