# #179 What if every domino was 1.5x bigger than the last?  One unbroken shot, 5 mm -> 426 m.
# Physics: a domino can topple one 1.5x its height (Whitehead 1983, Am. J. Phys. 51); van Leeuwen 2013 shows the true limit is nearer 2x.
# Heights: 5 mm x 1.5^(n-1): #10 0.19 m, #15 1.46 m, #20 11 m, #25 84 m, #29 426 m (Empire State Building: 381 m roof, 443 m tip; S. Morris's 29-domino chain).
# Falling time grows with sqrt(height), so each beat is really slower than the last (~36 s in real time); the film plays every beat at a similar speed.
import numpy as np, math
try: from bkit import *; import bpy
except ImportError: pass
ND, Q, H1 = 29, 1.5, .005; H = H1 * Q ** np.arange(ND); TH_, GAP, WD = .13, .36, .52      # thickness, gap to the next, width (x own height)
Xb = np.zeros(ND)                                        # x of each back-bottom edge
for i in range(1, ND): Xb[i] = Xb[i - 1] + H[i - 1] * (TH_ + GAP)
FPS = 30
BEAT = np.array([.80, .60, .50, .46, .42] + [.35] * 7 + [.33] * 9 + [.40, .44, .50, .58, .68, .82, 1.0]); BEAT = np.r_[BEAT, 1.9][:ND]     # seconds from being struck to striking the next (last: to hitting the city)
T0 = 2.25; Z0, Z1 = .35, 1.75; HIT = T0 + np.r_[0, np.cumsum(BEAT)]           # HIT[i] = moment domino i is struck; HIT[29] = the big slam
DUR = HIT[ND] + 2.1; N = int(DUR * FPS)
TC = math.asin(GAP * .985) if GAP < 1 else 0             # angle at which a domino's top front corner meets the next one (still upright)
def lean(phi):   # angle of domino i (height 1) resting on domino i+1 (height Q, tilted by phi about ITS front-bottom edge)
    # its front-top corner (sin a, cos a) from pivot must lie on the next one's back face, which passes through B with direction (sin phi, cos phi)
    piv2 = np.array([GAP + TH_ * Q, 0.]); back = np.array([-TH_ * Q * math.cos(phi), TH_ * Q * math.sin(phi)]); P = piv2 + back; n = np.array([math.cos(phi), -math.sin(phi)]); k = P @ n   # points p on face: p.n = k
    # sin a cos phi - cos a sin phi = k  ->  sin(a - phi) = k
    return phi + math.asin(max(-1, min(1, k)))
def angles(t):
    a = np.zeros(ND); f = int(np.searchsorted(HIT, t, 'right')) - 1
    if f < 0: return a, f
    f2 = min(f, ND - 1); u = (t - HIT[f2]) / BEAT[f2]; end = TC if f2 < ND - 1 else math.radians(83.5)
    if f2 == ND - 1: a[f2] = end * min(1, max(0, .12 * u + .88 * u ** 3.2))
    else: a[f2] = end * (.42 * u + .58 * u ** 2.2)
    for i in range(f2 - 1, -1, -1): a[i] = max(lean(a[i + 1]), TC)
    return a, f
def fidx(t):     # smooth "current domino" number, drives the camera
    x = np.r_[-2, HIT[0] + .15, HIT[1:ND], DUR + 3]; y = np.r_[0, np.arange(ND), ND - 1]; k = np.linspace(-.55, .55, 23); w = np.exp(-(k / .28) ** 2); return float((np.interp(np.clip(t + k, 0, None), x, y) * w).sum() / w.sum())
def verts(i, a):
    h = H[i]; v = np.stack([CUBE[:, 0] * TH_ * h - TH_ * h / 2, CUBE[:, 1] * WD * h, (CUBE[:, 2] + .5) * h], 1); c, s = math.cos(a), math.sin(a); x = v[:, 0] * c + v[:, 2] * s; z = -v[:, 0] * s + v[:, 2] * c; return np.stack([x + Xb[i] + TH_ * h, v[:, 1], z], 1)
def xform(o, i, a): o.location = (Xb[i] + TH_ * H[i], 0, 0); o.rotation_euler = (0, a, 0)
def camera(f):
    t = f / FPS; k = fidx(t); zq = float(np.clip((t - Z0) / (Z1 - Z0), 0, 1)); zq = zq * zq * zq * (zq * (6 * zq - 15) + 10); zz = 1 - zq; k = k * zq + (27.6 + .25 * t) * zz; h = H1 * Q ** k; x = .98 * h; e = np.clip((k - 24.5) / 4, 0, 1); e = e * e * (3 - 2 * e); d0 = np.array([-.62 + .10 * math.sin(k * .35), -1.0, .30 + .10 * math.sin(k * .5 + 1)]); d1 = np.array([-1.05, -1.0, .62]); e *= zq; d = d0 * (1 - e) + d1 * e; d = d * zq + np.array([-.10, -1.0, .16]) * zz; d /= np.linalg.norm(d); R = (2.75 - .35 * e + 1.15 * math.exp(-max(0, t - T0) * 1.3) + .35 * zz) * h; tg = np.array([x + (.10 + .45 * e - 1.0 * math.exp(-max(0, t - T0) * 2.2) * zq - .10 * zz) * h, .05 * h, (.60 - .14 * e) * h]); sh = 0
    if t > HIT[ND]: q = t - HIT[ND]; sh = math.exp(-q * 2.) * 7
    for j in range(20, ND): q = t - HIT[j]; sh += (.006 * h * math.exp(-q * 7) if q > 0 else 0)
    s = sh * np.array([math.sin(t * 41), 0, math.sin(t * 53 + 1)]); ap = h * .020 * float(np.clip(1.15 - k / 13, 0, 1)) ; return dict(eye=tg + d * R + s, tgt=tg + s, fov=48, ap=ap, foc=R * .98)
SET = dict(exposure=0, bounces=3)
def build():
    global DO, CB, D0
    rng = np.random.default_rng(5); sky(38, -62, .115, True)
    import colorsys
    DO = []; white, _, _ = mat('pip', (.93, .92, .88), .35, coat=.4)
    for i in range(ND):
        c = colorsys.hsv_to_rgb((.985 + .90 * i / ND) % 1, .84, .66); c = tuple(x ** 2.2 for x in c); m, _, _ = mat(f'd{i}', c, .32, coat=.7); h = H[i]; v = np.stack([CUBE[:, 0] * TH_ * h - TH_ * h / 2, CUBE[:, 1] * WD * h, (CUBE[:, 2] + .5) * h], 1); o = mesh(f'd{i}', v, FACES, m); bev(o, h * .018); L = []
        bar = boxes(f'b{i}', [(-TH_ * h - .001 * h, 0, h * .5), (.001 * h, 0, h * .5)], [(h * .006, WD * h * .80, h * .014)] * 2, white); bar.parent = o
        # pips on both faces: top half and bottom half show a number
        P = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}; V, F = [], []; n = 20; th = np.linspace(0, 2 * np.pi, n, endpoint=False)
        for half, num in ((.26, i % 6 + 1), (.74, (i * 5 + 2) % 6 + 1)):
            for py, pz in P[num]:
                for xs in (-TH_ * h - .0022 * h, .0022 * h): V.append(np.stack([np.full(n, xs), py * .135 * h + np.cos(th) * .043 * h, (half + pz * .135) * h + np.sin(th) * .043 * h], 1)); F.append(np.arange(n) + n * len(F))
        p = mesh(f'p{i}', np.concatenate(V), np.array(F), white); p.parent = o; DO.append(o)
    # ground: pale stone that keeps detail at every scale
    m, t, b = mat('ground', rough=.8); n1 = noise(t, 180., 12., .6); n2 = noise(t, 1.3, 14., .62); mx = nd(t, 'ShaderNodeMix', data_type='FLOAT'); mx.inputs[0].default_value = .5; t.links.new(n1, mx.inputs[2]); t.links.new(n2, mx.inputs[3]); t.links.new(ramp(t, mx.outputs[0], [(.32, (.20, .185, .165)), (.5, (.36, .34, .31)), (.68, (.50, .475, .43))]), b.inputs['Base Color']); bump(t, b, n1, .25, .0012); sq = lambda n_, x0, x1, y0, y1, z, mm: mesh(n_, np.array([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'f4'), np.array([[0, 1, 2, 3]]), mm); sq('ground', -9, 9, -9, 9, 0, m)
    gm_, gt_g, gbb = mat('grass', rough=.95); gt_g.links.new(ramp(gt_g, noise(gt_g, .05, 14., .72), [(.3, (.045, .085, .018)), (.5, (.085, .14, .032)), (.72, (.15, .19, .055))]), gbb.inputs['Base Color']); sq('grass', -150000, 150000, -150000, 150000, -.06, gm_); am, at_, ab = mat('asph', rough=.85); at_.links.new(ramp(at_, noise(at_, .3, 12., .6), [(.3, (.045, .045, .048)), (.7, (.085, .083, .08))]), ab.inputs['Base Color']); sq('cityb', 462, 1420, -540, 540, -.03, am); LN = mat('line', (.7, .68, .6), .7)[0]
    for yy, w_ in ((62, 9), (-62, 9), (192, 9), (-192, 9), (15, 7.5)): x0_, x1_ = ((-400, 470) if abs(yy) > 20 else (12, 70)); sq('road', x0_, x1_, yy - w_ / 2, yy + w_ / 2, -.045, am); q = np.arange(x0_, x1_, 9.); boxes('dash', np.stack([q, q * 0 + yy, q * 0 - .04], 1), [(3.6, .18, .01)] * len(q), LN)
    sk, _, sb_ = mat('skin', (.62, .33, .22), .5); sb_.inputs['Subsurface Weight'].default_value = .15; global FIN
    pr = [(.0001, .0), (.0028, .0004), (.0052, .0018), (.0069, .0042), (.0077, .0075), (.0080, .012), (.0079, .020), (.0083, .027), (.0088, .032), (.0085, .045), (.0095, .07), (.010, .12)]; FIN = lathe('finger', pr, sk, 48)
    # ---- things to give scale, standing beside the domino of their own size
    y = lambda k: Xb[k]; brass, _, _ = mat('coin', (.72, .36, .16), .28, 1.); lathe('coin', [(0, .00155), (.0082, .00155), (.0084, .0018), (.0094, .0018), (.0095, .0016), (.0095, 0), (0, 0)], brass, 64, (.017, .0125, 0))
    cer, _, _ = mat('mug', (.86, .84, .80), .25, coat=.5); mg = (y(7) + .03, .115, 0); lathe('mug', [(0, .001), (.036, 0), (.040, .004), (.041, .094), (.0385, .096), (.037, .092), (.036, .012), (0, .010)], cer, 64, mg); bpy.ops.mesh.primitive_torus_add(major_radius=.026, minor_radius=.0055, location=(mg[0] - .046, mg[1], .05), rotation=(1.5708, 0, 0), major_segments=40, minor_segments=14); bpy.context.object.data.materials.append(cer); bpy.ops.object.shade_smooth()
    cof, _, _ = mat('coffee', (.03, .012, .005), .1); lathe('cof', [(0, .078), (.0378, .078)], cof, 48, mg)
    sb, st, sbb = mat('ball', rough=.4, coat=.2); v = nd(st, 'ShaderNodeTexVoronoi', i_Scale=9.); g_ = nd(st, 'ShaderNodeNewGeometry'); st.links.new(g_.outputs['Position'], v.inputs['Vector']); st.links.new(ramp(st, v.outputs['Distance'], [(.40, (.02, .02, .02)), (.42, (.85, .85, .85))]), sbb.inputs['Base Color']); bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, segments=48, ring_count=32, location=(y(10) + .02, .33, .11)); bpy.context.object.data.materials.append(sb); bpy.ops.object.shade_smooth()
    for k, (px, py, yaw, col, arm) in enumerate([(y(15) + .0, 1.5, 200, (.75, .30, .05), (25, 18)), (y(15) + .75, 1.9, 160, (.05, .25, .5), (150, 20)), (y(16) + 2.6, 3.4, 190, (.45, .05, .10), (20, 30)), (y(17) + 1, 4.2, 170, (.1, .35, .15), (15, 160)), (y(18) - 1.5, 6.5, 200, (.6, .5, .1), (160, 155)), (y(18) + 2.5, 7.5, 200, (.25, .1, .4), (20, 20))]): person(f'pp{k}', mat(f'pm{k}', col, .8)[0], (px, py, 0), yaw, arm)
    # cars, trees, small houses round the middle of the chain
    C, S, tn = [], [], []; gl, _, _ = mat('cgl', (.02, .025, .03), .08); cm, ct, cb = mat('car', rough=.25, coat=.8); ct.links.new(ramp(ct, tone(ct), [(0, (.65, .65, .65)), (.25, (.03, .03, .035)), (.45, (.55, .03, .02)), (.65, (.75, .45, .03)), (.85, (.04, .16, .42)), (1, (.5, .52, .55))]), cb.inputs['Base Color']); W = []; Wh = []
    def car(x, yy, c): C.append((x, yy, .62)); S.append((4.4, 1.8, .62)); W.append(((x - .2, yy, 1.12), (2.3, 1.55, .52))); C.append((x - .2, yy, 1.40)); S.append((1.9, 1.5, .06)); tn.extend([c, c]); [Wh.append(((x + a, yy + s * .85, .33), (.62, .2, .62))) for a in (-1.35, 1.35) for s in (-1, 1)]
    for a, b_, c in [(y(17) + 3.5, 6, .55), (y(18) + 5, 9.5, .85), (y(19) + 3, 12.5, .1), (y(19) + 9, 12.5, .6), (y(20) + 4, 17, .45), (y(20) + 11, 17, .3), (y(20) - 3, 17, .9)]: car(a, b_, c)
    for _ in range(150): car(rng.uniform(-60, 420), rng.choice([-1, 1]) * rng.choice([60, 64, 190, 194]) + 0, rng.random())
    bev(boxes('cars', C, S, cm, np.array(tn)), .16); bev(boxes('cgl', [a for a, _ in W], [b for _, b in W], gl), .2); blk, _, _ = mat('tyre', (.015, .015, .015), .7); bev(boxes('wh', [a for a, _ in Wh], [b for _, b in Wh], blk), .2, 4)
    # houses
    hw, ht, hb = mat('house', rough=.8); ht.links.new(ramp(ht, tone(ht), [(0, (.62, .56, .46)), (.5, (.50, .22, .14)), (1, (.70, .70, .66))]), hb.inputs['Base Color']); rf, _, _ = mat('roof', (.16, .07, .05), .8); HC, HS, RV, RF, WC, WS = [], [], [], [], [], []
    def house(x, yy, s=1.):
        a, b_, h = 9 * s, 7 * s, 5.4 * s; HC.append((x, yy, h / 2)); HS.append((a, b_, h)); o = len(RV); e = .5; RV.extend([(x - a / 2 - e, yy - b_ / 2 - e, h), (x + a / 2 + e, yy - b_ / 2 - e, h), (x + a / 2 + e, yy + b_ / 2 + e, h), (x - a / 2 - e, yy + b_ / 2 + e, h), (x - a / 2 - e, yy, h + 3 * s), (x + a / 2 + e, yy, h + 3 * s)]); RF.extend([(o, o + 1, o + 5, o + 4), (o + 2, o + 3, o + 4, o + 5), (o, o + 4, o + 3, o + 3), (o + 1, o + 2, o + 5, o + 5)])
        for k in (-.3, 0, .3):
            for z in (.27, .72): WC.append((x + k * a, yy - b_ / 2, z * h)); WS.append((1.2 * s, .12, 1.3 * s))
    for a, b_ in [(y(20) - 2, 27), (y(20) + 13, 29), (y(21) + 14, 31), (y(21) - 18, 30), (y(22) + 24, 38)]: house(a, b_)
    for r in range(4):
        for q in range(16): house(-150 + q * 17 + rng.uniform(-2, 2), 74 + r * 32 + rng.uniform(-2, 2)); house(-150 + q * 17, -(74 + r * 32))
    boxes('house', HC, HS, hw); mesh('roofs', np.array(RV), np.array(RF), rf); boxes('win', WC, WS, gl)
    tm, tt, tb = mat('tree', rough=.9); tt.links.new(ramp(tt, noise(tt, .8, 5.), [(.35, (.022, .05, .012)), (.65, (.085, .15, .035))]), tb.inputs['Base Color']); A, R_ = [], []; tr = [(y(19) - 4, 14), (y(20) + 20, 23), (y(20) + 6, 24), (y(21) + 5, 28), (y(21) + 26, 34), (y(22) - 8, 44), (y(22) + 9, 40)] + [(rng.uniform(-170, 330), s * rng.uniform(52, 240)) for s in (-1, 1) for _ in range(120)]; TK = []
    for a, b_ in tr:
        s = rng.uniform(.8, 1.4); cl = rng.normal(0, 1, (12, 3)); cl /= np.linalg.norm(cl, axis=1)[:, None]; e = rng.normal(0, 1, (1300, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; A.append(np.array([a, b_, 5.6 * s]) + (cl[rng.integers(0, 12, 1300)] * [2.1, 2.1, 1.8] + e * 1.4 * rng.uniform(.6, 1.1, (1300, 1))) * s); R_.append(rng.uniform(.12, .30, 1300) * s); TK.append((a, b_, 1.7 * s))
    points('trees', np.concatenate(A), np.concatenate(R_), tm); boxes('trunks', TK, [(.35, .35, 2 * z) for *_, z in TK], mat('bark', (.10, .06, .035), .9)[0])
    # ---- downtown, straight ahead of the chain
    gm, gt, gb = mat('tglass', rough=.08); gb.inputs['IOR'].default_value = 1.8; gt.links.new(ramp(gt, tone(gt), [(0, (.02, .05, .08)), (.5, (.04, .10, .13)), (1, (.10, .13, .15))]), gb.inputs['Base Color']); km, kt, kb = mat('conc', rough=.8); kt.links.new(ramp(kt, tone(kt), [(0, (.42, .36, .29)), (.5, (.52, .49, .44)), (1, (.30, .20, .15))]), kb.inputs['Base Color']); GC, GS, KC, KS, kt_, gt_ = [], [], [], [], [], []
    def tower(cx, cy, wx, wy, h, st, z0=0):
        c = rng.random(); GC.append((cx, cy, z0 + h / 2)); GS.append((wx - 1, wy - 1, h)); gt_.append(rng.random()); fh = 4.; n = int(h / fh)
        for f in range(0, n + 1): KC.append((cx, cy, z0 + f * fh)); KS.append((wx, wy, .7 if st else 1.5)); kt_.append(c)
        for a, b_, ax in ((wx, wy, 0), (wy, wx, 1)):
            k = max(2, int(a / (3.6 if st else 5.5)))
            for i in range(k + 1):
                q = -a / 2 + i * a / k
                for s in (-1, 1): KC.append((cx + q, cy + s * (b_ / 2 - .1), z0 + h / 2) if ax == 0 else (cx + s * (b_ / 2 - .1), cy + q, z0 + h / 2)); KS.append((.5 if st else 1.7, .7, h) if ax == 0 else (.7, .5 if st else 1.7, h)); kt_.append(c)
        KC.append((cx, cy, z0 + h + 1.5)); KS.append((wx, wy, 3)); kt_.append(c)
    esb = (Xb[28] + 260, 0)
    for ix in range(0, 15):
        for iy in range(-8, 9):
            cx, cy = 500 + ix * 62, iy * 62
            if abs(cx - esb[0]) < 40 and iy == 0: continue
            r = math.hypot((cx - 760) / 260, cy / 230); h = rng.uniform(50, 105) + 210 * math.exp(-r * r) * rng.uniform(.25, 1.15); w = rng.uniform(36, 48); st = rng.random() < .5; tower(cx, cy, w, rng.uniform(36, 48), h, st)
            if h > 150: tower(cx, cy, w * .62, w * .62, h * .22, st, h)
    ex, ey = esb; tower(ex, ey, 58, 58, 90, 0); tower(ex, ey, 44, 46, 150, 0, 90); tower(ex, ey, 34, 36, 80, 0, 240); tower(ex, ey, 20, 20, 50, 0, 320); GC.append((ex, ey, 400)); GS.append((5, 5, 86)); gt_.append(.5)
    DO.append(boxes('tg', GC, GS, gm, np.array(gt_))); DO.append(boxes('tc', KC, KS, km, np.array(kt_))); CB = DO[-2:]; del DO[-2:]; D0 = [np.array([v.co for v in o.data.vertices]) for o in CB]
    global DB; DB = None
PLANE_X = Xb[28] + TH_ * H[28]
def under(v, a):   # city vertices squashed under the falling giant
    d = v[:, 0] - PLANE_X; r = d / max(1e-6, math.sin(a)) if a > 0 else d; top = np.where((d > 0) & (np.abs(v[:, 1]) < WD * H[28] / 2 + 6) & (d < H[28] * math.sin(a) + 4), d / max(1e-4, math.tan(a)), 1e9); return top
g_ = np.random.default_rng(9); ne = 5200; DX = g_.uniform(20, H[28] * 1.02, ne); DY = g_.uniform(-1, 1, ne) * WD * H[28] * .52; DV = np.stack([g_.normal(12, 24, ne), np.sign(DY) * np.abs(g_.normal(0, 42, ne)), np.abs(g_.normal(0, 40, ne)) + 8], 1); DS = 1.0 + 3.4 * g_.random(ne) ** 4; DA = g_.normal(0, 1, (ne, 3)); DA /= np.linalg.norm(DA, axis=1)[:, None]; DW = g_.uniform(-5, 5, ne)
def tcrush():      # moment the giant's face reaches each debris start point (first contact with ~120 m roofs)
    ts = np.linspace(HIT[28], HIT[29], 200); an = np.array([angles(t)[0][28] for t in ts]); zz = DX[:, None] / np.maximum(1e-4, np.tan(an))[None]; hit = zz < g_.uniform(30, 130, ne)[:, None]; k = np.where(hit.any(1), hit.argmax(1), 199); return ts[k], zz[np.arange(ne), k]
DT, DZ = tcrush()
def frame(i):
    global DB
    t = i / FPS
    for f_, dt in ((i * 2, -.5 / FPS), (i * 2 + 2, .5 / FPS), (i * 2 + 1, 0)): q = t + dt - T0; dx = -.0065 * min(1, max(0, -q) / .7) * (1 if q < 0 else 0) + (.0012 * math.sin(min(q, .15) / .15 * 1.57) if q > 0 else 0) - (.030 * max(0, q - .15) ** 1.3 if q > .15 else 0); FIN.location = (dx - .0050, .0012, .0034 + max(0, q - .15) * .03); FIN.rotation_euler = (.25, -.62, 0); FIN.keyframe_insert('location', frame=f_)
    for f_, dt in ((i * 2, -.5 / FPS), (i * 2 + 2, .5 / FPS), (i * 2 + 1, 0)):
        a, f = angles(t + dt)
        for k in range(ND): xform(DO[k], k, a[k]); DO[k].keyframe_insert('rotation_euler', frame=f_)
    a = angles(t)[0][28]
    if a > .02:
        for o, v in zip(CB, D0): w = v.copy(); w[:, 2] = np.minimum(w[:, 2], np.maximum(under(v, a) - .5, .2)); setco(o, w)
    if t > DT.min():
        q = t - DT; ok = q > 0; p = np.stack([PLANE_X + DX, DY, DZ], 1) + DV * q[:, None]; p[:, 2] = np.maximum(p[:, 2] - 4.9 * q ** 2, .5); p, s, an, ax = p[ok], DS[ok], (DW * q)[ok], DA[ok]; K = np.zeros((len(p), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -ax[:, 2], ax[:, 1], ax[:, 2], -ax[:, 0], -ax[:, 1], ax[:, 0]; R = np.eye(3) + np.sin(an)[:, None, None] * K + (1 - np.cos(an))[:, None, None] * (K @ K); c = CUBE[None] * (s[:, None] * np.array([1, .75, .35]))[:, None]; v = np.einsum('nij,nkj->nki', R, c) + p[:, None]; fc = (FACES[None] + (np.arange(len(p)) * 8)[:, None, None]).reshape(-1, 4); drop(DB); DB = mesh('deb', v.reshape(-1, 3), fc, bpy.data.materials['conc']); attr(DB, 'tone', np.repeat(DS[ok] % 1, 8))
# ---- finishing
HAZE = (6500., (.95, 1.12, 1.30), 'horizon'); EXPO = .50; SAT = .28
LAB = {9: 'taller than a coffee mug', 11: 'taller than a soccer ball', 16: 'taller than a person', 18: 'taller than a truck', 20: 'taller than a house', 25: 'as tall as a 25-story building', 27: 'taller than the Washington Monument', 28: 'almost as tall as the Eiffel Tower', 29: 'as tall as the Empire State Building'}   # 9.6 cm, 22 cm, ~1.7 m, ~4 m, ~9 m, ~84 m, 169 m, 330 m, 381 m roof / 443 m tip
def size(h): return f'{h * 1000:.0f} mm' if h < .02 else f'{h * 100:.0f} cm' if h < 1 else f'{h:.1f} m' if h < 10 else f'{h:.0f} m'
def hud(i):
    t = i / FPS; L = []; n = int(np.clip(np.searchsorted(HIT[:ND], t - .02, 'right'), 1, ND)); a0 = min(1, max(0, (3.3 - t) * 5))
    L += [('What if every domino was', 540, 250, 66, '#ffffff', a0, 1), ('1.5× BIGGER?', 540, 352, 140, '#ffd23c', a0, 1)]
    if t > 3.3 and t < HIT[ND] + .1:
        tn = HIT[n - 1]; p = 1 + .16 * math.exp(-max(0, t - tn) * 12); k = min(1, (t - 3.3) * 6); L += [(f'#{n}', 540, 255, 150, '#ffd23c', k, p), (size(H[n - 1]), 540, 385, 92, '#ffffff', k, 1)]
        for q in LAB:
            if n >= q and (n < q + (2 if q < 25 else 1) or n == ND): pass
        q = max([q for q in LAB if q <= n], default=None)
        if q and (n == q or (n == q + 1 and n not in LAB and q < 20)): L.append((LAB[q], 540, 480, 52, '#a9e4ff', k * min(1, (t - HIT[q - 1]) * 8), 1))
    if t > HIT[ND] + .25: k = min(1, (t - HIT[ND] - .25) * 6); L += [('29 DOMINOES', 540, 270, 132, '#ffd23c', k, 1 + .2 * math.exp(-(t - HIT[ND] - .25) * 11)), ('to flatten a downtown', 540, 385, 74, '#ffffff', k, 1)]
    return L
cg = np.random.default_rng(4); CN = 520; CX = cg.uniform(0, 1.02, CN) * H[28]; CY = cg.uniform(-.62, .62, CN) * WD * H[28]; edge = cg.random(CN) < .5; CS = cg.random(CN); CJ = cg.integers(0, 12, CN)
_ts = np.linspace(HIT[28], HIT[29], 200); _an = np.array([angles(t)[0][28] for t in _ts]); _z = CX[:, None] / np.maximum(1e-4, np.tan(_an))[None]; _k = np.where((_z < 95).any(1), (_z < 95).argmax(1), 199); CT = _ts[_k] + .25 * cg.random(CN)
def cards(i):
    t = i / FPS; P, R, A, C, I = [], [], [], [], []
    a = t - CT; k = (a > 0)
    if k.any():
        a = a[k]; out = np.sign(CY[k]) * (WD * H[28] * .5) ; g = 1 - np.exp(-a * 1.6); y = np.where(edge[k], out, CY[k]) + np.sign(CY[k]) * g * (60 + 150 * CS[k]); x = PLANE_X + CX[k] + g * 60 * (CS[k] - .2); z = 12 + g * (40 + 95 * CS[k]); P.append(np.stack([x, y, z], 1)); R.append(22 + g * (55 + 55 * CS[k])); A.append(.55 * np.clip(a * 5, 0, 1) * np.exp(-a * .15)); C.append(np.array([.60, .53, .45]) * (.75 + .4 * CS[k, None])); I.append(CJ[k])
    for j in range(17, ND):      # puffs of dust where the big ones land on the next
        q = t - HIT[j]
        if 0 < q < 1.6: r = np.random.default_rng(j); n = 26; h = H[j - 1]; P.append(np.stack([Xb[j] - .1 * h + r.normal(0, .12, n) * h - q * .1 * h, r.choice([-1, 1], n) * (WD * .5 + q * .35 * r.random(n)) * h, h * (.03 + .06 * r.random(n) + .05 * q)], 1)); R.append(h * (.05 + .16 * q * r.uniform(.6, 1.2, n))); A.append(np.full(n, .42 * math.exp(-q * 2.2) * min(1, q * 9))); C.append(np.tile([.55, .50, .44], (n, 1))); I.append(np.arange(n) + j)
    return tuple(np.concatenate(v) for v in (P, R, A, C, I)) if P else None
def audio(out):          # wooden clacks that drop in pitch and grow into building-sized booms, over a rising drone
    import score, subprocess; SR = score.SR; D = N / FPS; n = int(D * SR); mix = np.zeros((n + 8 * SR, 2)); r = np.random.default_rng(2)
    for j in range(1, ND + 1):
        k = j / ND; f = 2300 * (.86 ** j) + 34; s = .12 + 1.9 * k ** 2.2; m = int(s * SR); t = np.arange(m) / SR; e = np.exp(-t / (.018 + .42 * k ** 2.4)); x = np.sin(2 * np.pi * f * t * (1 - .12 * t / s)) * e + .55 * np.sin(2 * np.pi * f * 2.71 * t) * np.exp(-t / (.010 + .08 * k)) + .3 * np.sin(2 * np.pi * f * 5.1 * t) * np.exp(-t / .008); nb = score.bp(r.standard_normal(m), 60 + 500 * (1 - k), 900 + 5000 * (1 - k)); nb /= np.abs(nb).max(); x = np.tanh((x + nb * np.exp(-t / (.012 + .30 * k ** 2)) * (.5 + .5 * k)) * 1.3) * (.42 + .55 * k); a = int(HIT[j] * SR); mix[a:a + m] += np.stack([x, x], 1)
        if j >= 20: z = score.sfx('hit' if j < 27 else 'boom') * (.12 + .09 * (j - 20)); mix[a:a + len(z)] += z[:len(mix) - a]
    for c in ((0, 'boom', .9, None), (Z0 - .1, 'whoosh', 1.3, 1.9), (HIT[29], 'boom', 1.9, None), (HIT[29], 'debris', 1.2, 2.1), (HIT[29], 'roar', .9, 2.1), (HIT[28] + .3, 'rumble', .9, 2.6), (HIT[28], 'roar', .55, 2.4)): z = score.sfx(c[1], c[3]) * c[2]; a = int(c[0] * SR); mix[a:a + len(z)] += z[:len(mix) - a]
    mix = score.verb(mix, .18)[:n]; bd = score.bed(D, 33, [0], 100)[:n]; x = np.tanh((mix + bd * .45) * 1.1); x[-int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR))[:, None]; x.astype('f4').tofile(out + '.f32'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', out + '.f32', '-af', 'loudnorm=I=-14:TP=-2.5:LRA=14,alimiter=limit=0.76:level=false', '-ar', str(SR), out], check=True); os.unlink(out + '.f32')
import os
if __name__ == '__main__':
    print('dur', DUR, 'N', N, 'slam', HIT[ND], [round(h, 3) for h in H]); print([round(math.degrees(x)) for x in angles(HIT[ND])[0]])
