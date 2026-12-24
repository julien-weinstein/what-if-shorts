# Rough 2D preview of the tall speed bump idea, straight from tallbump_sim.py. No styling.
import sys, cv2, subprocess; sys.path.insert(0, 'blender')
from tallbump_sim import *
W, H, FPS = 720, 1280, 30; p = outline(); V = 100 / 3.6
RUN = [(.15, .75, 1.7, 1.3), (.25, .9, 3.6, 2.9), (.5, .9, 3.7, 3.1), (1., .9, 3.7, 3.1), (3., .9, 3.9, 3.3), (12., 1.15, 6.0, 5.6)]   # height, sim speed-up, film seconds, unused end
def fr(O, L, h, t, vw):
    im = np.full((H, W, 3), (235, 205, 165), 'u1'); f = lambda c: float(np.interp(t, O[:, 0], O[:, c])); lead = t < 0
    x, z, th = (O[0, 1] + V * t, f(2), f(3)) if lead else (f(1), f(2), f(3)); wh = [(O[0, 6] + V * t, O[0, 7], V * t / WR), (O[0, 8] + V * t, O[0, 9], V * t / WR)] if lead else [(f(6), f(7), f(10)), (f(8), f(9), f(11))]
    sc = W / vw; cx = x + vw * .06; gy = int(H * .74); P = lambda a, b: (int((a - cx) * sc + W / 2), int(gy - b * sc)); Q = lambda A_: np.array([P(a, b) for a, b in A_], 'i4')
    cv2.rectangle(im, (0, gy), (W, H), (95, 95, 98), -1); a0 = int((cx - vw) // 4) * 4
    for a in range(a0, a0 + int(2 * vw) + 8, 4): cv2.line(im, P(a, -.35), P(a + 2, -.35), (225, 225, 225), max(1, int(.12 * sc)))
    for a in range(a0 - a0 % 20, a0 + int(2 * vw) + 40, 20): cv2.line(im, P(a, 0), P(a, 6), (150, 150, 150), max(1, int(.1 * sc)))
    xs = np.linspace(-L / 2, L / 2, 80); cv2.fillPoly(im, [Q([(a, h * math.cos(math.pi * a / L)) for a in xs])], (40, 190, 245), cv2.LINE_AA)
    px = -L / 2 - 1.2; cv2.line(im, P(px, .1), P(px, 1.45), (90, 60, 40), max(2, int(.35 * sc)), cv2.LINE_AA); cv2.circle(im, P(px, 1.62), max(2, int(.15 * sc)), (120, 160, 210), -1, cv2.LINE_AA)
    c, s = math.cos(th), math.sin(th); T = lambda a, b: (x + a * c - (b - CG) * s, z + a * s + (b - CG) * c)
    cv2.fillPoly(im, [Q([T(*q) for q in POLY])], (45, 40, 215), cv2.LINE_AA); cv2.fillPoly(im, [Q([T(*q) for q in [(-1.35, .97), (.85, .97), (.22, 1.34), (-1.2, 1.34)]])], (90, 60, 40), cv2.LINE_AA)
    for a, b, r in wh:
        cv2.circle(im, P(a, b), max(2, int(WR * sc)), (25, 25, 25), -1, cv2.LINE_AA); cv2.circle(im, P(a, b), max(1, int(.19 * sc)), (200, 200, 200), -1, cv2.LINE_AA); cv2.line(im, P(a - .19 * math.cos(r), b + .19 * math.sin(r)), P(a + .19 * math.cos(r), b - .19 * math.sin(r)), (60, 60, 60), max(1, int(.05 * sc)), cv2.LINE_AA)
    return im
def txt(im, s, y, k, col):
    (w, h_), _ = cv2.getTextSize(s, cv2.FONT_HERSHEY_DUPLEX, k, 4)
    if w > W - 40: k *= (W - 40) / w; (w, h_), _ = cv2.getTextSize(s, cv2.FONT_HERSHEY_DUPLEX, k, 4)
    for c, t in (((25, 25, 25), 16), (col, 4)): cv2.putText(im, s, ((W - w) // 2, y), cv2.FONT_HERSHEY_DUPLEX, k, c, t, cv2.LINE_AA)
P_ = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart out/rough/tallbump.mp4'.split(), stdin=subprocess.PIPE); film = 0.
for h, k, sec, _ in RUN:
    O, _p, _h = run(h, 4 * h, V, 8., 1e-5, 100, p, FT); n = int(sec * FPS); print(h, 'final', O[-1, 1:4].round(2))
    for i in range(n):
        t = i / FPS * k - (.35 if h < 5 else .6); zz = float(np.interp(max(t, 0), O[:, 0], O[:, 2])); vw = 9. if h < .2 else 13. if h < 5 else 26.
        im = fr(O, 4 * h, h, t, vw); txt(im, 'What if speed bumps' if film < 1.7 else f'{h * 100:.0f} cm' if h < 1 else f'{h:.0f} m', 150, 1.6 if film < 1.7 else 3.2, (255, 255, 255) if film < 1.7 else (60, 210, 255))
        if film < 1.7: txt(im, 'kept getting TALLER?', 240, 2., (60, 210, 255))
        P_.stdin.write(im.tobytes()); film += 1 / FPS
P_.stdin.close(); P_.wait(); print('film', film)
