# Rough clip of the five jumps (plain drawing, real time in every shot): python softjump_rough.py draw P  (P = 0..3, a quarter of the shots each) ; still t1,t2.. ; join
import sys, cv2, subprocess, os; sys.path.insert(0, 'blender')
from softcar import *; import softjump_sim as SJ
W, H, FPS, SS = 720, 1280, 30, 2; Y, WT = (60, 210, 255), (255, 255, 255)
@nb.njit
def raster(im, zb, T, C, w, h):   # triangles in screen space + 1/depth, z-buffered
    for t in range(len(T)):
        a, b, c = T[t, 0], T[t, 1], T[t, 2]; ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(ar) < 1e-6: continue
        x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(w - 1, int(max(a[0], b[0], c[0])) + 1); y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(h - 1, int(max(a[1], b[1], c[1])) + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / ar; v = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / ar; q = 1 - u - v
                if u < 0 or v < 0 or q < 0: continue
                z = u * a[2] + v * b[2] + q * c[2]
                if z > zb[y, x]:
                    zb[y, x] = z
                    for k in range(3): im[y, x, k] = C[t, k]
class Scene:
    def __init__(s, eye, tgt, fov=50):
        s.e = np.array(eye, float); f = np.array(tgt, float) - s.e; s.f = f / np.linalg.norm(f); r = np.cross(s.f, [0, 0, 1]); s.r = r / np.linalg.norm(r); s.u = np.cross(s.r, s.f); s.F = H * SS / 2 / math.tan(math.radians(fov / 2)); s.im = np.zeros((H * SS, W * SS, 3), 'u1'); s.zb = np.zeros((H * SS, W * SS)); s.T, s.C = [], []
        g = np.linspace(0, 1, H * SS)[:, None]; s.im[:] = (np.array([215, 165, 110]) * (1 - g) + np.array([245, 225, 200]) * g)[:, None]
    def tri(s, P, col, lit=True, bias=0.):
        P = np.array(P, float); n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n) + 1e-12; k = 1.
        if lit: n = n if n @ (s.e - P[0]) > 0 else -n; k = .72 + .30 * (n @ np.array([.30, -.42, .86]))
        q = P - s.e; d = q @ s.f; near = .3
        if (d < near).all(): return
        L = []
        for a in range(len(P)):
            b = (a + 1) % len(P)
            if d[a] >= near: L.append(q[a])
            if (d[a] >= near) != (d[b] >= near): t = (near - d[a]) / (d[b] - d[a]); L.append(q[a] + (q[b] - q[a]) * t)
        L = np.array(L); d = L @ s.f; S = np.stack([W * SS / 2 + L @ s.r / d * s.F, H * SS / 2 - L @ s.u / d * s.F, (1 + bias) / d], 1); c = np.clip(np.array(col) * k, 0, 255)
        for a in range(1, len(S) - 1): s.T.append([S[0], S[a], S[a + 1]]); s.C.append(c)
    def box(s, b, col):   # a simulation block
        c, k = b[4], b[5]; P = [np.array([b[0] + x * b[2] * c - z * b[3] * k, b[6] + y * b[7], b[1] + x * b[2] * k + z * b[3] * c]) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for f in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)): s.tri([P[a] for a in f], col)
    def b(s, x0, x1, y0, y1, z0, z1, col): s.box(block(x0, x1, z0, z1, (y1 - y0) / 2, (y0 + y1) / 2), col)
    def flat(s, x0, x1, y0, y1, z, col, bias=0.): s.tri([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], col, False, bias)
    def out(s): raster(s.im, s.zb, np.array(s.T), np.array(s.C), W * SS, H * SS); return cv2.resize(s.im, (W, H), interpolation=cv2.INTER_AREA)
CAR = build(); SK = skin(CAR); NN = CAR['n']; G = CAR['G']; fc = CAR['P'][SK].mean(1); fn = np.cross(CAR['P'][SK[:, 2]] - CAR['P'][SK[:, 0]], CAR['P'][SK[:, 3]] - CAR['P'][SK[:, 1]]); fn /= np.linalg.norm(fn, axis=1)[:, None]; GL = (fc[:, 2] > .93) & (fn[:, 2] < .8) & (fc[:, 0] < .95) & ~((abs(fn[:, 0]) > .8) & (fc[:, 2] < 1.))
DATA = {}
def load(n):
    if n not in DATA: Z = np.load(f'out/bl/jump/{n}.npz'); DATA[n] = {k: Z[k] for k in Z.files}; D = DATA[n]; D['W'][0] = D['W'][1]
    D = DATA[n]
    if n == 'jumbo' and not D.get('flip'): D['flip'] = 1; D['X'] = D['X'] * np.float32([1, -1, 1]); D['cm'] = D['cm'] * [1, -1, 1]; D['W'] = D['W'] * np.float32([-1, 1, -1, 1])   # mirror image (left-right symmetric), so the fall is on the camera's side of the tail
    return DATA[n]
def state(n, t):
    D = load(n); dt = float(D['dt']); s = min(max(t, 0) / dt, len(D['X']) - 1.001); i = int(s); g = s - i; f = lambda k: D[k][i] * (1 - g) + D[k][i + 1] * g; X, A, Wx, cm = f('X').astype(float), f('A'), f('W'), f('cm').astype(float)
    if t < 0: v = math.hypot(float(D['v']) / 3.6, 9); o = np.array([v * t * .7071, 0, v * t * .7071]); X = X + o; cm = cm + o; A = A + v * t / WR
    return X, A, Wx, cm
def car(S, X, A, Wx, ground=True):
    for q, gl in zip(SK, GL): S.tri(X[q], (70, 50, 38) if gl else (45, 40, 215))
    for w in range(4):
        ax = Wx[w, :3] / np.linalg.norm(Wx[w, :3]); e1 = np.cross(ax, [0, 0, 1.]); e1 = e1 / np.linalg.norm(e1) if np.linalg.norm(e1) > .05 else np.array([1., 0, 0]); e2 = np.cross(ax, e1); th = np.linspace(0, 2 * np.pi, 17); c = X[NN + w]; R = lambda r, o: c + ax * o + r * (np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * e2); a, b_ = R(WR, -.11), R(WR, .11)
        for k in range(16): S.tri([a[k], a[k + 1], b_[k + 1], b_[k]], (45, 45, 45))
        for o in (-.112, .112): S.tri(R(WR, o)[:-1], (35, 35, 35)); S.tri(R(.2, o * 1.05)[:-1], (190, 190, 190)); u = math.cos(A[w]) * e1 + math.sin(A[w]) * e2; v = np.cross(ax, u) * .03; p = c + ax * o * 1.1; S.tri([p - .19 * u - v, p + .19 * u - v, p + .19 * u + v, p - .19 * u + v], (80, 80, 80))
    if ground and X[:, 2].min() < 70: P = X[:NN]; h = cv2.convexHull((P[:, :2] + P[:, 2:] * [-.25, .35]).astype('f4'))[:, 0]; S.tri(np.c_[h, np.full(len(h), .03)], (62, 64, 62), False, 2e-3)
def person(S, x, y, col, up=0., run=0.):
    S.b(x - .16, x + .16, y - .22, y + .22, .85, 1.5, col); S.b(x - .13, x + .13, y - .13, y + .13, 1.55, 1.85, col)
    for s in (-1, 1): k = .35 * math.sin(run) * s; S.tri([(x + k - .08, y + s * .12 - .07, 0), (x + k + .08, y + s * .12 + .07, 0), (x + .07, y + s * .12 + .07, .9), (x - .07, y + s * .12 - .07, .9)], col); S.b(x - .07, x + .07, y + s * .29 - .06, y + s * .29 + .06, 1.4 if up else .9, 2.1 if up else 1.45, col)
def world(S, n, D, cm):
    B = SJ.things(n, float(D['sh'])); sy = float(D['sy']); [b.__setitem__(6, b[6] + sy) for b in B]; x0 = round(cm[0] / 40) * 40; big = n == 'tower'
    S.flat(x0 - 4000, x0 + 4000, -4000, 4000, -.05, (95, 165, 118), -1e-3); gr = (112, 110, 108)
    if n == 'jumbo': S.flat(x0 - 600, x0 + 600, -30, 30, 0, gr)
    else: S.flat(-8, x0 + 1200, -7, 7, 0, gr); S.flat(-600, -8, -7, 7, 0, gr) if not big else None
    for k in range(-20, 24): x = x0 + k * 12; (S.flat(x, x + 5, -.12, .12, .01, (230, 230, 230), 1e-4) if x > 0 else None)
    g = np.random.default_rng(4); LP = state(n, LAND(n))[3] if big else None
    for k in range(-14, 22):   # a row of buildings behind
        for r in range(2 if not big else 6): i = int(x0 // 40) * 1 + k; q = np.random.default_rng(abs(i) * 7 + r + 3); y = (95 if n != 'stadium' else 170) + r * 50; h = q.uniform(8, 20) * (1 + .6 * r); (S.b(i * 40, i * 40 + 32, y, y + 26, 0, h, q.uniform(150, 225, 3)) if not big or math.hypot(i * 40 + 16 - LP[0], y + 13 - LP[1]) > 75 else None)
        if big: q = np.random.default_rng(abs(int(x0 // 40) + k) + 900); i = int(x0 // 40) + k; [S.b(i * 40, i * 40 + 30, -60 - r * 50, -34 - r * 50, 0, q.uniform(8, 40), q.uniform(150, 225, 3)) for r in range(4) if r or abs(i * 40 - x0) > 700]
    t = math.radians(45); L = 14; c, s = math.cos(t), math.sin(t)         # ramp: straight track coming up out of a tunnel
    if cm[0] < 900:
        for k in range(L): p = [(-(k + e) * c, 3 - (k + e) * s) for e in (0, 1)]; S.tri([(p[0][0], -2.2, p[0][1]), (p[1][0], -2.2, p[1][1]), (p[1][0], 2.2, p[1][1]), (p[0][0], 2.2, p[0][1])], (30, 185, 245) if k % 2 else (45, 45, 50))
        for y in (-2.2, 2.2): S.tri([(0, y, 3), (0, y, 0), (-3, y, 0)], (25, 165, 225))
        S.flat(-9, -3, -2.6, 2.6, .02, (40, 40, 44), 1e-3)
    if n == 'bus':
        b = B[0]; S.box(b, (40, 170, 245)); x, l = b[0], b[2]
        for k in range(7): a = x - l + .5 + k * 1.65; S.b(a, a + 1.3, sy - 1.32, sy + 1.32, 1.7, 2.6, (75, 55, 42))
        for a in (x - l + 2.2, x + l - 2.5): S.b(a - .5, a + .5, sy - 1.34, sy + 1.34, 0, 1., (40, 40, 40))
    if n == 'house':
        S.box(B[0], (190, 215, 235)); a, z, l = B[0][0], 5., 5.5
        for s_ in (-1, 1): S.tri([(a - s_ * l, -6.4, z - .3), (a, -6.4, 7.9 + .15), (a, 6.4, 8.05), (a - s_ * l, 6.4, z - .3)], (70, 75, 185)); S.tri([(a - 5, s_ * 6.02, z), (a + 5, s_ * 6.02, z), (a, s_ * 6.02, 7.9)], (180, 205, 228))
        for q in (-3, 3): S.b(a + q - .7, a + q + .7, -6.06, -5.9, 1.8, 3.4, (120, 85, 60))
        S.b(a - .6, a + .6, -6.06, -5.9, 0, 2.3, (60, 90, 150))
    if n == 'jumbo':
        x = float(D['sh']); wh = (242, 240, 238); th = np.linspace(0, 2 * np.pi, 15); st = [(0, .3, 4.6), (2, 1.8, 5.0), (6, 3., 5.3), (52, 3., 5.3), (64, 2., 6.3), (72, .5, 7.4)]
        for (a, ra, za), (b_, rb, zb) in zip(st[:-1], st[1:]):
            for k in range(14): S.tri([(x + 5 + a, ra * math.cos(th[k]), za + ra * math.sin(th[k])), (x + 5 + a, ra * math.cos(th[k + 1]), za + ra * math.sin(th[k + 1])), (x + 5 + b_, rb * math.cos(th[k + 1]), zb + rb * math.sin(th[k + 1])), (x + 5 + b_, rb * math.cos(th[k]), zb + rb * math.sin(th[k]))], (190, 110, 50) if .9 < math.sin(th[k]) + .55 < 1.1 and False else wh)
        S.b(x + 9, x + 26, -2.4, 2.4, 7.4, 9.7, wh)
        for s_ in (-1, 1):
            S.tri([(x + 25, s_ * 2.5, 4), (x + 39, s_ * 2.5, 4), (x + 57, s_ * 31, 5.6), (x + 53, s_ * 31, 5.6)], (215, 212, 208)); S.tri([(x + 66, s_ * 1, 7.4), (x + 74, s_ * 1, 7.4), (x + 78, s_ * 11, 8.4), (x + 75, s_ * 11, 8.4)], (215, 212, 208)); [S.b(x + a, x + a + 5, s_ * y - 1.2, s_ * y + 1.2, 1.4, 3.6, (170, 165, 160)) for a, y in ((30, 12), (39, 21))]; S.b(x + 34, x + 36.5, s_ * 3 - .5, s_ * 3 + .5, 0, 3, (60, 60, 60))
            for k in range(26): S.b(x + 12 + 1.9 * k, x + 12.8 + 1.9 * k, s_ * 3.02 - .03, s_ * 3.02 + .03, 5.6, 6.3, (110, 80, 60))
        S.b(x + 11, x + 12.5, -.5, .5, 0, 3, (60, 60, 60)); S.box(B[3], (200, 120, 40)); S.box(B[2], (200, 120, 40))
    if n == 'stadium':
        cx = 125 + float(D['sh']); th = np.linspace(0, 2 * np.pi, 41); S.flat(cx - 52, cx + 52, -34, 34, .03, (70, 190, 90), 3e-4)
        for k in range(8): S.flat(cx - 52 + 13 * k, cx - 45.5 + 13 * k, -34, 34, .04, (80, 205, 105), 5e-4)
        for k in range(40):
            for r in range(6): q = lambda e, a: ((65 + e * 35 / 6), (52 + e * 38 / 6), 3 + 37 * e / 6); P = [(cx + q(e, 0)[0] * math.cos(a), q(e, 0)[1] * math.sin(a), q(e, 0)[2]) for e, a in ((r, th[k]), (r + 1, th[k]), (r + 1, th[k + 1]), (r, th[k + 1]))]; S.tri(P, [(90, 90, 225), (225, 190, 90), (235, 235, 235), (80, 200, 245)][(k * 3 + r * 5 + (k * r) % 3) % 4])
            S.tri([(cx + 100 * math.cos(a), 90 * math.sin(a), z) for a, z in ((th[k], 0), (th[k], 40), (th[k + 1], 40), (th[k + 1], 0))], (205, 200, 195) if k % 2 else (185, 180, 175))
        for k in range(14):
            for r in (-1, 1): q = np.random.default_rng(k * 3 + r + 5); a = cx + 112 + k * 9; (S.b(a, a + 4.4, r * 12 - 1, r * 12 + 1, .3, 1.4, q.uniform(60, 230, 3)))
    if n == 'tower':
        for j, b in enumerate(B): S.box(b, (205, 190, 175) if j % 2 else (190, 172, 155)); [S.box(block(b[0] - b[2] - .3, b[0] + b[2] + .3, z, z + 2., b[7] + .3, b[6]), (150, 125, 100)) for z in np.arange(b[1] - b[3] + 6, b[1] + b[3], 15.)] if j < 5 else None
def txt(im, s, y, k, col, x=None):
    F = cv2.FONT_HERSHEY_DUPLEX; (w, _), _ = cv2.getTextSize(s, F, k, 4); k *= min(1, (W - 40) / w); (w, _), _ = cv2.getTextSize(s, F, k, 4); x = (W - w) // 2 if x is None else x
    for c_, t in (((25, 25, 25), int(10 + 3 * k)), (col, 4)): cv2.putText(im, s, (x, y), F, k, c_, t, cv2.LINE_AA)
LAND = lambda n: next(i for i in range(int(load(n)['cm'][:, 2].argmax()), len(load(n)['X'])) if load(n)['X'][i, :NN, 2].min() < .1) * float(load(n)['dt'])
# shots: thing, start, end, camera(t, car centre) -> eye, target, fov
def sm(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def follow(side, D, h, lead=.3, D1=None, T=9., k=.6): return lambda t, c: (lambda d: (c * [1, 1, k] + [d * lead, side * d, h * d / D + 1.], c * [1, 1, k] + [1, 0, .6], 50))(D + ((D1 or D) - D) * sm((t - T + 1) / 2))
def cam_tip(t, c): D = load('tower'); x = float(D['sh']); y = float(D['sy']); return np.array([x + 40, y - 34, 817]), np.array([c[0], c[1], c[2]]) * .5 + np.array([x, y, 824]) * .5, 62
def cam_down(t, c): return c + [-7, -5, 8], c + [2, 1.2, -4], 62
def cam_judge(t, c):
    D = load('tower'); L = LAND('tower'); p = state('tower', L)[3] * [1, 1, 0]; k = 1 - sm((t - L + 3.5) / .7) * (1 - sm((t - L + 1.9) / .5)); e = p + [13, -15, 2.2]; near = p + [2, 2, 2.]; return e, (c * (1 - k) + near * k) if t < L else (near if t < L + .3 else near * (1 - sm((t - L - .3) / .8)) + (c + [0, 0, .5]) * sm((t - L - .3) / .8)), 58
def cam_wide(t, c): return np.array([900., -1500, 260]), np.array([760., 0, 470]), 52
def shots():
    L = LAND('tower'); return [('bus', .2, 4.3, follow(-1, 15, 2.6)), ('house', -.5, 4.9, follow(-1, 24, 4.5, .3, 15, 3.4)), ('jumbo', -.45, 7.0, follow(-1, 50, 10., .15, 24, 5.4)), ('stadium', -.35, 10.6, follow(-1, 125, 40., .1, 24, 8.6, .74)), ('tower', -.3, 1.5, follow(-1, 34, 5., .1, k=1.)), ('tower', 3.2, 5.6, cam_wide), ('tower', 9.9, 11.9, cam_tip), ('tower', 15.5, 17.5, cam_down), ('tower', L - 4.3, L + 3.4, cam_judge)]
NAME = dict(bus=('A BUS', 3), house=('A HOUSE', 8), jumbo=('A JUMBO JET', 19), stadium=('A STADIUM', 40), tower=('THE TALLEST BUILDING ON EARTH', 828))
def render(sh, t):
    n, a, b, cam = SHOTS[sh]; D = load(n); X, A, Wx, cm = state(n, t); dt = float(D['dt']); cs = np.mean([state(n, t + d)[3] for d in (-.1, -.05, 0, .05, .1)], 0); e, g, fov = cam(t, cs); e = np.array(e, float); e[2] = max(e[2], 1.); S = Scene(e, g, fov); world(S, n, D, cs); car(S, X, A, Wx)
    if n == 'tower' and cam is cam_judge:
        L = LAND(n); p = state(n, L)[3] * [1, 1, 0]; q = t - L; run = sm((q + 1.35) / .3); rr = np.random.default_rng(3)
        for j, col in enumerate(((230, 170, 60), (60, 210, 240), (200, 80, 200))): d = max(0, q + 1.35) * 5.5; person(S, p[0] - 1.3 + run * d * (.15 + .3 * j), p[1] + (j - 1) * 1.3 + run * d * (.95 - .15 * j), col, up=run > 0, run=t * 16)
        if q < 0: S.b(p[0] - .4, p[0] + .4, p[1] - 2.2, p[1] + 2.2, 0, 1.05, (225, 175, 90)); [S.b(p[0] - .45, p[0] - .41, p[1] + (j - 1) * 1.3 - .3, p[1] + (j - 1) * 1.3 + .3, 1.05, 1.6, (245, 245, 245)) for j in range(3)]
        else:
            for j in range(70): v = np.array([rr.normal(4, 7), rr.normal(0, 7), rr.uniform(4, 19)]); s_ = rr.uniform(.08, .4); z = v[2] * q - 4.905 * q * q; r = p + [v[0] * min(q, v[2] / 4.905) * .8, v[1] * min(q, v[2] / 4.905) * .8, max(.05, z + .5)]; o = j + q * 9 * (z > 0); u, w = np.array([math.cos(o), math.sin(o * .7), math.sin(o)]) * s_, np.array([-math.sin(o), math.cos(o), .4]) * s_ * .6; S.tri([r - u - w, r + u - w, r + u + w, r - u + w], [(225, 175, 90), (45, 40, 215), (120, 115, 110)][j % 3])
            f = max(0, q - .9); z = max(1.5, 7.5 - 2.4 * f); r = e + (np.array(g) - e) / np.linalg.norm(np.array(g) - e) * 7 + S.r * (.9 * math.sin(f * 3.2)) * (z > 1.5) + S.u * (3.0 - 1.35 * f if f < 1.7 else .7); a_ = .5 * math.sin(f * 3.2 + 1) * (f < 1.7)
            if q > .9: u = S.r * math.cos(a_) + S.u * math.sin(a_); w = np.cross(u, S.f); S.tri([r - u * .75 - w * .6, r + u * .75 - w * .6, r + u * .75 + w * .6, r - u * .75 + w * .6], (248, 248, 248), False); S.card = (r - S.e)
    im = S.out()
    if hasattr(S, 'card'): d = S.card @ S.f; x, y = W / 2 + S.card @ S.r / d * S.F / SS, H / 2 - S.card @ S.u / d * S.F / SS; cv2.putText(im, '10', (int(x - 58), int(y + 32)), cv2.FONT_HERSHEY_DUPLEX, 3, (40, 40, 45), 9, cv2.LINE_AA)
    if sh == 0: txt(im, 'What if a car tried to jump over', 120, 1.3, WT); txt(im, 'BIGGER and BIGGER', 200, 2., Y); txt(im, 'things?', 262, 1.4, WT)
    elif not (cam is cam_judge and t > LAND(n)): txt(im, NAME[n][0], 130, 2.2, Y); txt(im, f"{NAME[n][1]} m tall   {float(D['v']):.0f} km/h", 195, 1.2, WT)
    if n in ('stadium', 'tower') and t > 0 and (n == 'stadium' or t < LAND(n)): txt(im, f'{max(0, cm[2] - .5):.0f} m up', 280, 1.8, WT)
    if cam is cam_wide:
        P = load(n)['cm'][:int(t / dt)][::24]; d = (P - S.e) @ S.f; q = np.stack([W / 2 + (P - S.e) @ S.r / d * S.F / SS, H / 2 - (P - S.e) @ S.u / d * S.F / SS], 1); cv2.polylines(im, [q.astype('i4')], False, (60, 60, 230), 4, cv2.LINE_AA); cv2.circle(im, tuple(int(v) for v in q[-1]), 11, (40, 40, 225), -1, cv2.LINE_AA)
    return im
if __name__ == '__main__':
    SHOTS = shots(); m = sys.argv[1]; T0 = np.concatenate([[0], np.cumsum([b - a for _, a, b, _ in SHOTS])])
    if m == 'still':
        for i, f in enumerate(float(v) for v in sys.argv[2].split(',')): k = int(np.searchsorted(T0, f, 'right') - 1); cv2.imwrite(f'{sys.argv[3]}/s{i:02d}.png', render(k, SHOTS[k][1] + f - T0[k]))
    if m == 'draw':
        for k in ([int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(len(SHOTS))):
            for i in range(int(round((SHOTS[k][2] - SHOTS[k][1]) * FPS))):
                if i % 4 == int(sys.argv[2]): cv2.imwrite(f'out/bl/jump/f/{k}_{i:04d}.jpg', render(k, SHOTS[k][1] + i / FPS), [1, 94])
    if m == 'join':
        L = [f'out/bl/jump/f/{k}_{i:04d}.jpg' for k in range(len(SHOTS)) for i in range(int(round((SHOTS[k][2] - SHOTS[k][1]) * FPS)))]; p = subprocess.Popen(f'ffmpeg -v error -y -f image2pipe -c:v mjpeg -r {FPS} -i - -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart out/rough/softjump.mp4'.split(), stdin=subprocess.PIPE); [p.stdin.write(open(f, 'rb').read()) for f in L]; p.stdin.close(); p.wait(); print(len(L) / FPS, 's', T0.round(1))
