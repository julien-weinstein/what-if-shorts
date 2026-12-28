# Captions, grade, sound and MP4 of #195.   python3 gpu/sh_post.py still f0,f1 OUT.jpg | part K N | sound      (FD = folder with the Blender frames)
import sys, os, math, subprocess; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'cine', 'gpu']
import numpy as np, cv2, bpost, shfilm as FM; from shfilm import sm, FPS, N, SHOTS, FR
W, H = 1080, 1920; FD = os.environ.get('FD', 'out/sh/f'); WHT, YEL = '#ffffff', '#ffd23c'
def bell(s, a, b, r=.10): return sm((s - a) / r) * sm((b - s) / r)
CAP = dict(hook=[(-1, 2.3, 'CAN A SHREDDER', 190, 112, WHT), (-1, 2.3, 'SHRED A', 312, 112, WHT), (-1, 2.3, 'BIGGER', 1400, 210, YEL), (-1, 2.3, 'SHREDDER?', 1590, 190, YEL), (2.45, 9, 'Car: easy.', 1500, 120, WHT)],
    tank=[(-1, 9, 'TANK', 230, 190, YEL), (1.75, 9, 'Jammed.', 1500, 150, WHT)],
    big1=[(-1, 9, 'BIGGER SHREDDER', 230, 112, YEL), (.3, 9, 'Shred the shredder.', 1540, 92, WHT)], big2=[(1.5, 9, 'And the tank.', 1540, 112, WHT)],
    jet1=[(-1, 9, 'EVEN BIGGER', 230, 150, YEL)], jet2=[(.8, 9, 'Flight cancelled.', 1540, 112, WHT)],
    ship1=[(-1, 9, 'WAY BIGGER', 230, 160, YEL)], ship2=[(.7, 9, 'Your package is delayed.', 1540, 80, WHT)],
    all1=[(-1, 9, 'SKYSCRAPER BIG', 230, 130, YEL)], all2=[(.2, 9, 'Shred ALL the shredders.', 1540, 80, WHT)],
    end=[(1.1, 2.75, 'Uh oh.', 1540, 170, YEL)])
def items(n, s): return [(t, W / 2, y, z, c, bell(s, a, b) if a >= 0 and b < 9 else (sm((s - a) / .10) if a > 0 else sm((b - s) / .12)), 1 + .10 * math.exp(-max(0, s - a) * 12) * (a > 0)) for a, b, t, y, z, c in CAP.get(n, [])]
YY, XX = np.mgrid[0:H, 0:W].astype('f4'); VG = (1 - .16 * np.clip(np.hypot((XX / W - .5), (YY / H - .5)) * 1.5 - .4, 0, 1) ** 1.5)[..., None]
def shake(n, s): A = dict(tank=.5, big2=1.6, jet2=1., ship2=1.6, all2=2.2).get(n, 0.); return A * np.array([math.sin(s * 47) + .6 * math.sin(s * 31 + 1), math.sin(s * 41 + 2) + .6 * math.sin(s * 67)]) * 2.2
def frame(f):
    i, s, _ = FR[f]; n = SHOTS[i][0]; im = cv2.imread(f'{FD}/{f:04d}.jpg')[..., ::-1]; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; d = shake(n, s); im = cv2.warpAffine(im, np.float32([[1.012, 0, -.006 * W + d[0]], [0, 1.012, -.006 * H + d[1]]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    x = im.astype('f4') / 255; g = x.mean(2, keepdims=True); x = np.clip(g + (x - g) * 1.22, 0, 1); x = np.clip(x * .82 + .30 * x * x * (3 - 2 * x), 0, 1); return bpost.text((x * VG * 255).astype('u1').copy(), items(n, s))
def sound():
    import score; SR = score.SR; A = FM.A0; g = np.random.default_rng(4); old = score.sfx; S_ = {s[0]: s for s in SHOTS}; root = 'out/sh/tear.npz'; Z = dict(np.load(root)) if os.path.exists(root) else {}
    def grind(n, lo):      # metal being torn: rumble of the motor plus crunches where the simulation breaks metal
        s0 = S_[n]; m = int(SR * s0[1]); t = np.arange(m) / SR; sp = FM.SPD.get(s0[2], 1.); q = Z.get(s0[2]); T_ = s0[4] + t[::480] * sp
        r = np.interp(T_, np.arange(len(q)) / FM.RATE.get(s0[2], 60), np.convolve(q, np.ones(5) / 5, 'same')) if q is not None else np.full(len(T_), .5); r = np.clip(r / (np.percentile(q, 92) + 1e-9 if q is not None else 1), 0, 1.3) ** .6; e = np.interp(t, t[::480], r) * (np.clip((1.75 - t) / .15, 0, 1) if n == 'tank' else 1)
        x = np.stack([score.bp(g.standard_normal(m), 28, 110) * 1.6 * (np.clip((1.8 - t) / .3, .15, 1) if n == 'tank' else 1) * (.35 + .3 * np.sin(2 * np.pi * 7 * t) ** 2 + .35 * e) + score.bp(g.standard_normal(m), lo, lo * 9) * e * .8 for _ in (0, 1)], 1); k = int(26 * s0[1])
        for a in g.uniform(0, s0[1] - .25, k):      # single cracks and squeals
            j = int(a * SR); w = int(SR * g.uniform(.05, .22)); u = np.arange(min(w, m - j)) / SR; f0 = g.uniform(lo * .8, lo * 4); z = (score.bp(g.standard_normal(len(u) + 8), lo, lo * 14)[:len(u)] * 3 + .22 * np.sin(2 * np.pi * (f0 * u + g.uniform(-1, 1) * f0 * u * u)) * np.sin(2 * np.pi * f0 * 1.51 * u)) * np.exp(-u * g.uniform(14, 45)) * e[j] * g.uniform(.3, 1.2); p = g.random(); x[j:j + len(u)] += z[:, None] * [p + .3, 1.3 - p]
        x *= np.minimum(1, np.minimum(t / .02, (s0[1] - t) / .05))[:, None]; return score.verb(x / np.abs(x).max() * .9, .12)
    def sfx(n, s=None): return grind(n[6:], dict(hook=420, tank=300, big1=260, big2=260, jet1=200, jet2=230, ship1=130, ship2=130, all1=90, all2=90, end=70)[n[6:]]) if n.startswith('grind:') else old(n, s)
    score.sfx = sfx; a = lambda n, d=0.: A[n] + d; cues = [(a(n), 'grind:' + n, v, S_[n][1]) for n, v in dict(hook=.8, tank=.75, big1=.55, big2=1., jet1=.55, jet2=1., ship1=.6, ship2=1.05, all1=.65, all2=1.15, end=.7).items()]
    cues += [(0, 'hit', .5), (.32, 'hit', .5), (a('tank', .26), 'hit', .9), (a('tank', .26), 'boom', .5), (a('tank', 1.7), 'hit', .6), (a('big1'), 'boom', .6), (a('jet1'), 'boom', .7), (a('ship1'), 'boom', .85), (a('all1'), 'boom', 1.), (a('all1') - 1.2, 'riser', .45, 1.2), (a('big2', .1), 'debris', .5, 2.), (a('jet2', .2), 'debris', .5, 2.), (a('ship2', .2), 'debris', .6, 2.4), (a('all2', .2), 'debris', .7, 3.), (a('all2', 1.4), 'boom', .8), (a('end'), 'whoosh', .7, 1.3), (a('end', 1.1), 'boom', 1.1), (a('end', 1.1), 'rumble', .9, 1.6)]
    score.build(cues, N / FPS, 'out/sh/mix.wav', dict(root=41, bpm=126, gain=.62, silence=[(a('tank', 1.75), a('big1'))]), [0])
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        CW = int(os.environ.get('CW', 270)); R = [cv2.resize(frame(int(f)), (CW, CW * 16 // 9), interpolation=cv2.INTER_AREA) for f in sys.argv[2].split(',')]; c = int(os.environ.get('COL', 8)); R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])[..., ::-1])
    if sys.argv[1] == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = N * k // n, N * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-threads', '1', f'out/sh/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(frame(f).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait()
    if sys.argv[1] == 'sound': sound()
