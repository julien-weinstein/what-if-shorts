# #180 What if all the corn on Earth popped at once?  One unbroken shot: one kernel on a Manhattan street -> the whole city under popcorn -> a year of butter.
# Corn: USDA WASDE Dec 2025, world 2025/26 crop ~1,283 million tonnes. Popped volume ~40 cm3/g (typical home popping 36-40, best ~45). 1.283e12 kg x 0.040 m3/kg = 5.1e10 m3.
# Manhattan land area ~59.1 km2 -> 868 m deep (ignores popcorn crushing under its own weight, and pretends it all stays on the island). Empire State 381 m roof / 443 m tip, One WTC 541 m.
# Butter: USDA FAS 2024/25 world ~11.97 Mt / 911 kg/m3 = 1.31e7 m3 = a cube 236 m on a side. (Really only the popcorn variety pops; most field corn cannot. Said in the description.)
import numpy as np, math
try: from bkit import *; import bpy
except ImportError: pass
FPS, N = 30, 516; SET = dict(bounces=3, blur=0)
def key(t, K, log=False): x, y = zip(*K); y = np.log(np.array(y) + 1e-9) if log else np.array(y, float); k = np.linspace(-.35, .35, 15); w = np.exp(-(k / .18) ** 2); v = sum(np.interp(t + a, x, y) * b for a, b in zip(k, w)) / w.sum(); return float(np.exp(v) if log else v)
def LV(t): return key(t, [(-1, .0005), (0, .0005), (1.6, .004), (2.4, .06), (3.2, .7), (4.2, 4.), (6, 34), (8, 130), (9.6, 290), (11.2, 560), (12.4, 868), (20, 868)], True)
def CH(t): return key(t, [(-1, .105), (0, .105), (1.6, .13), (2.4, .24), (3.2, .9), (4.2, 2.6), (6, 9), (8, 20), (9.6, 38), (11.2, 75), (12.4, 150), (13.6, 330), (20, 420)], True)
BUT, TB, BY = 236., 14.55, 1080.
def camera(f):
    t = f / FPS; L, c = LV(t), CH(t); pit = key(t, [(0, -15), (1.6, -13), (3, -4), (4.4, 2), (6.5, -2), (9, -5), (12, -8), (13.6, -9), (20, -10)]); yaw = key(t, [(0, 0), (4, 1.5), (8, -5), (12, 3), (20, 0)]); sh = 0
    for a, m, q in ((TB, 1.3, 2.2), (2.4, .35, .8)): sh += m * math.exp(-(t - a) * q) if t > a else 0
    p, y = math.radians(pit + .45 * sh * math.sin(t * 47)), math.radians(yaw + .35 * sh * math.sin(t * 39 + 1)); e = np.array([0, 0, L + c]); d = np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)]); g = max(.34, 0) if t < 2 else 1; foc = key(t, [(0, .40), (1.6, .5), (3, 3), (4, 30), (20, 900)]); return dict(eye=e, tgt=e + d * 2 * c, fov=62, ap=.0035 * float(np.clip(1.6 - t * .45, 0, 1)), foc=foc)
RG = np.random.default_rng(7)
def lobes(r, vi):   # union of balls seen from the middle: a proper blown-open flake
    k = r.integers(9, 14); d = r.normal(0, 1, (k, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; C = d * r.uniform(.34, .74, k)[:, None] * [1, 1, .8]; R = r.uniform(.24, .46, k); dc = vi @ C.T; q = R ** 2 - (C ** 2).sum(1) + dc ** 2; rad = np.where(q > 0, dc + np.sqrt(np.maximum(q, 0)), .22).max(1); rad += .022 * np.sin(vi @ r.normal(0, 9, 3) + 1) * np.sin(vi @ r.normal(0, 9, 3)); hull = np.exp(-((1 - vi @ np.array([0, 0, -1.])) / .10) ** 2); return vi * rad[:, None], np.clip((rad - .30) / .55, 0, 1) * (1 - hull) - .5 * hull
NA = 15000; r_ = RG.uniform(0, 1, NA); AR = .16 + 5.2 * r_ ** 1.7; AT = RG.uniform(-.62, .62, NA); AX, AY = AR * np.sin(AT), AR * np.cos(AT); nn = 2600; AX[-nn:], AY[-nn:] = RG.uniform(-.24, .24, nn), RG.uniform(-.02, .30, nn); ATP = np.clip(.9 + 1.75 * RG.random(NA) ** .6, 0, 9); _e = RG.random(NA) < .02; ATP[_e] = RG.uniform(.05, 1.2, _e.sum()); AZ = RG.random(NA); AR0 = RG.uniform(0, 6.28, (NA, 3)); AV = np.stack([RG.normal(0, .30, NA), RG.normal(-.05, .30, NA), RG.uniform(.9, 2.6, NA)], 1); AI = RG.integers(0, 6, NA); AS = RG.uniform(.80, 1.2, NA)
HERO = [(0, .34, -.05), (.10, .46, -.12), (-.12, .55, -.09), (.06, .36, .42), (-.07, .40, .80), (.02, .52, 1.10)]
for k, (x, y, tp) in enumerate(HERO): AX[k], AY[k], ATP[k], AZ[k], AS[k] = x, y, tp, .9, 1.25; AV[k] = [.0, -.02, .62] if k == 0 else [.05 * (-1) ** k, 0, 1.1]
NB = 70000; bu = RG.random(NB); BR = .55 * (90 / .55) ** bu; BT = RG.uniform(-.75, .75, NB); BX, BY_ = BR * np.sin(BT), BR * np.cos(BT); BP = RG.random(NB) * 6.28; BI = RG.integers(0, 6, NB); BQ = RG.random(NB); BRT = RG.uniform(0, 6.28, (NB, 3))
def dune(x, y, c): return c * (.10 * np.sin(x / c * .9 + 1) * np.sin(y / c * .5 + 2) + .05 * np.sin(x / c * 2.3 + y / c * 1.1) + .12 * np.sin(y / c * .23 + x / c * .31))
def build():
    global KI, PO, SU, BB
    rng = np.random.default_rng(11); sky(27, -128, .115, True); vi, fi = ico(4)
    pm, pt, pb = mat('pop', rough=.75); pt.links.new(ramp(pt, tone(pt), [(0, (.30, .11, .025)), (.08, (.62, .33, .07)), (.30, (.86, .66, .30)), (.55, (.93, .84, .64)), (1, (.95, .91, .80))]), pb.inputs['Base Color']); pb.inputs['Subsurface Weight'].default_value = .0; L = []
    for k in range(6): v, tn = lobes(rng, vi); v = v / np.abs(v).max() / 2; L.append((v, fi, pm, tn))
    km, kt, kb = mat('kern', rough=.22, coat=.6); kt.links.new(ramp(kt, tone(kt), [(0, (.80, .62, .34)), (.25, (.86, .40, .035)), (1, (.72, .25, .012))]), kb.inputs['Base Color']); vk = vi * [1, .72, 1]; tp = (vi[:, 2] + 1) / 2; vk = vk * (.55 + .45 * np.sin(np.clip(tp * 1.75, 0, 1.75)))[:, None]; L.append((vk / 2, fi, km, tp)); C = hidden(L, 'pc'); KI = instancer('near', C); PO = instancer('far', C)
    am, at_, ab = mat('asph', rough=.8); n1 = noise(at_, 260., 8., .6); at_.links.new(ramp(at_, n1, [(.35, (.030, .030, .033)), (.65, (.10, .098, .095))]), ab.inputs['Base Color']); bump(at_, ab, n1, .4, .002); mesh('road', np.array([(-3000, -500, 0), (3000, -500, 0), (3000, 6000, 0), (-3000, 6000, 0)], 'f4'), np.array([[0, 1, 2, 3]]), am); ln = mat('line', (.75, .52, .04), .6)[0]; boxes('lines', [(-.16, 60, .001), (.16, 60, .001)], [(.12, 200, .002)] * 2, ln); wl = mat('wl', (.75, .75, .72), .6)[0]; q = np.arange(2, 400, 9.); boxes('dash', [(s * 4.2, y, .001) for y in q for s in (-1, 1)], [(.14, 3, .002)] * (2 * len(q)), wl); boxes('walk', [(s * 12.5, 250, .08) for s in (-1, 1)], [(8, 560, .16)] * 2, mat('wk', (.36, .35, .33), .9)[0])
    # yellow cabs
    cm = mat('cab', (.85, .47, .02), .25, coat=.8)[0]; gl = mat('cgl', (.02, .025, .03), .08)[0]; bk = mat('ty', (.015, .015, .015), .7)[0]; C1, S1, C2, S2, C3, S3 = [], [], [], [], [], []
    for i in range(34):
        x, y = rng.choice([-6.3, -2.2, 2.2, 6.3]), 5 + i * 5.7 + rng.uniform(-1, 1)
        if abs(x) < 3 and y < 9: x = 6.3 * np.sign(x)
        C1 += [(x, y, .62), (x, y + .1, 1.42), (x, y, 1.55)]; S1 += [(1.85, 4.6, .62), (1.5, 1.9, .06), (.5, .25, .18)]; C2.append((x, y + .1, 1.14)); S2.append((1.6, 2.4, .52)); [(C3.append((x + a * .86, y + b * 1.4, .33)), S3.append((.2, .64, .64))) for a in (-1, 1) for b in (-1, 1)]
    bev(boxes('cab', C1, S1, cm), .12); bev(boxes('cabg', C2, S2, gl), .16); bev(boxes('caby', C3, S3, bk), .2, 4)
    T = []
    for iy in range(0, 34):
        for ix in range(-13, 14):
            if ix == 0: continue
            x = (ix - .5 * np.sign(ix)) * 62 + np.sign(ix) * 17 - np.sign(ix) * 31 + np.sign(ix) * 29; y = 20 + iy * 58; w, dp = rng.uniform(40, 52), rng.uniform(40, 50); h = rng.uniform(26, 95) + (rng.uniform(40, 190) if rng.random() < .30 else 0)
            if abs(x - 100) < 60 and abs(y - 560) < 60 or abs(x + 200) < 60 and abs(y - 1000) < 60: continue
            T.append((x, y, w, dp, h, rng.random() < .45, 0))
            if h > 130: T.append((x, y, w * .6, dp * .6, h * .22, rng.random() < .5, h))
    T += [(100, 560, 60, 60, 90, 0, 0), (100, 560, 46, 48, 160, 0, 90), (100, 560, 36, 38, 80, 0, 250), (100, 560, 20, 20, 51, 0, 330), (-200, 1000, 60, 60, 210, 1, 0), (-200, 1000, 52, 52, 207, 1, 210)]; skyline(T, rng); st = mat('steel', (.55, .56, .58), .35, .8)[0]; boxes('spires', [(100, 560, 412), (-200, 1000, 479)], [(4, 4, 62), (5, 5, 124)], st)
    # the popcorn surface under the flakes (polar grid that rides with the camera)
    global GR, GT, GF; GR = np.r_[0, .3 * (300 / .3) ** np.linspace(0, 1, 230)]; GT = np.linspace(-1.0, 1.0, 220); a = (np.arange(len(GR) - 1)[:, None] * len(GT) + np.arange(len(GT) - 1)[None]).ravel(); GF = np.stack([a, a + 1, a + len(GT) + 1, a + len(GT)], 1)
    sm, sst, sb = mat('surf', rough=.85); rs = nd(sst, 'ShaderNodeAttribute', attribute_name='rest'); vo = nd(sst, 'ShaderNodeTexVoronoi', i_Scale=1.); sst.links.new(rs.outputs['Vector'], vo.inputs['Vector']); sst.links.new(ramp(sst, vo.outputs['Distance'], [(0, (.95, .90, .78)), (.45, (.90, .78, .55)), (.8, (.60, .42, .18))]), sb.inputs['Base Color']); iv = nd(sst, 'ShaderNodeMath', operation='SUBTRACT'); iv.inputs[0].default_value = 1; sst.links.new(vo.outputs['Distance'], iv.inputs[1]); bump(sst, sb, iv.outputs[0], .8, 1.); SU = mesh('surf', np.zeros((len(GR) * len(GT), 3)), GF, sm, True)
    bm, _, bb = mat('butter', (.95, .55, .035), .38, coat=.3); bb.inputs['Subsurface Weight'].default_value = .0; BB = bev(boxes('butter', [(0, 0, 0)], [(BUT,) * 3], bm), 9, 5)
def frame(i):
    t = i / FPS; L, c = LV(t), CH(t)
    # surface
    R, A = np.meshgrid(GR * c, GT, indexing='ij'); x, y = R * np.sin(A), R * np.cos(A) - .05 * c; z = L + dune(x, y, c) * min(1, L * 6) - .02 * c * (t > 2.6) - .006; pit = crater(x, y, t); setco(SU, np.stack([x, y, z + pit], -1).reshape(-1, 3)); s = .5 * (.014 * c + .008 * np.maximum(R, 1e-6)) + .010; attr(SU, 'rest', np.stack([np.log(R + c * .3).ravel() * 60, A.ravel() * 60, 0 * A.ravel()], 1), 'FLOAT_VECTOR'); SU.hide_render = L < .02
    if t < 3.75:
        a = t - ATP; pop = a > 0; h0 = .006 + .016 * AZ; q = np.maximum(a, 0); zb = AV[:, 2] * q - 4.9 * q * q; fl = L + .012 + .025 * AZ; z = np.where(pop, np.maximum(h0 + zb, fl), h0); air = pop & (h0 + zb > fl); land = AV[:, 2] / 4.9; u = np.where(pop, np.minimum(q, land), 0); X = AX + AV[:, 0] * u; Y = AY + AV[:, 1] * u; k = 1 - np.exp(-q * 26); S = np.where(pop, (.012 + .030 * k) * AS, .0105 * AS); ro = AR0 + np.stack([u * 9, u * 7, u * 3], 1); ro = np.where(pop[:, None], ro, np.stack([1.45 + .25 * np.sin(AR0[:, 0]), .2 * np.sin(AR0[:, 1]), AR0[:, 2]], 1))
        # flakes from below keep the pile full
        g = np.random.default_rng(3); m = 16000; ph = 2.0 + 1.6 * g.random(m); on = t > ph; r2 = .22 + 9 * g.random(m) ** 1.5; th = g.uniform(-.62, .62, m); vz = g.uniform(1., 5.5, m); b = np.maximum(t - ph, 0) % .75; zz = L + .02 * g.random(m) + np.maximum(vz * b - 4.9 * b * b, 0); P2 = np.stack([r2 * np.sin(th) + g.normal(0, .4, m) * b, r2 * np.cos(th) + g.normal(0, .4, m) * b, zz], 1)[on]; PP = np.concatenate([np.stack([X, Y, z], 1), P2]); near = np.linalg.norm(PP - np.array([0, 0, L + c]), axis=1) < min(.22, .085 + .10 * max(0, t - 2)); PP[near] = [0, -5, -5]; pts(KI, PP, np.concatenate([ro, g.uniform(0, 6.28, (m, 3))[on] + 8 * b[on, None]]), np.concatenate([S, (.036 * g.uniform(.8, 1.25, m))[on]]), np.concatenate([np.where(pop, AI, 6), g.integers(0, 6, m)[on]]))
    KI.hide_render = t >= 3.75; PO.hide_render = t < 3.3
    if t >= 3.3:
        x, y = BX * c, BY_ * c; sz = np.maximum(.036, c * (.013 + .0072 * BR)) * (.75 + .6 * BQ); boil = np.sin(t * (2 + 3 * BQ) + BP); hop = (BQ < .13) * (t < 12.8) * np.abs(np.sin(t * (2.2 + BQ * 9) + BP)) * c * (.05 + 1.1 * (BQ * 7.7 % 1) ** 2) * .55 * float(np.clip((13 - t) / 1.5, 0, 1)); z = L + dune(x, y, c) + sz * (.05 + .18 * boil * (t < 13)) + hop + crater(x, y, t); far = BR * c > 1.; pts(PO, np.stack([x, y, z], 1), BRT + (t * (1 + 2 * BQ) * .6 * (1 + 3 * (hop > 0)) * min(1, max(0, 13.2 - t)))[:, None] if t < 13.2 else BRT + ((13.2 * (1 + 2 * BQ) * .6 * 0))[:, None], sz, BI)
    q = t - TB; zc = 868 + BUT / 2 - 62 * (1 - math.exp(-max(0, q) * 9)) + (0 if q > 0 else 520 * (-q) + 60 * q * q); BB.location = (30, BY, zc); BB.rotation_euler = (.0, .05 * (1 - math.exp(-max(0, q) * 9)), .55); BB.hide_render = t < TB - 1.9
def crater(x, y, t):
    q = t - TB
    if q <= 0: return 0 * x
    r = np.hypot(x - 30, y - BY); w = 180 + 260 * q; return 46 * math.exp(-q * 1.1) * np.exp(-((r - w) / 60) ** 2)
# ---- finishing
HAZE = (5200., (.92, 1.02, 1.12), 'horizon'); EXPO = .50; SAT = .24
def hud(i):
    t = i / FPS; L = []; a = min(1, max(0, (2.75 - t) * 6)); L += [('What if all the corn on Earth', 540, 250, 64, '#ffffff', a, 1), ('POPPED AT ONCE?', 540, 352, 132, '#ffd23c', a, 1)]
    if 2.75 < t < 12.75:
        k = min(1, (t - 2.75) * 6); d = LV(t); s = f'{d:.1f} m' if d < 10 else f'{d:.0f} m'; L += [(s, 540, 265, 165, '#ffffff', k, 1), ('of popcorn on Manhattan', 540, 385, 58, '#ffd23c', k, 1)]
        for h0, tx in ((443, 'Empire State Building: gone'), (541, 'One World Trade: gone')):
            tt = next(u for u in np.arange(3, 13, .02) if LV(u) > h0); q = t - tt
            if 0 < q < (1.0 if h0 == 443 else 1.2): L.append((tx, 540, 480, 54, '#a9e4ff', min(1, q * 8) * min(1, ((1.0 if h0 == 443 else 1.2) - q) * 8), 1))
    if 12.75 <= t < TB - .55: k = min(1, (t - 12.75) * 6); L += [('870 m DEEP', 540, 265, 160, '#ffffff', k, 1 + .15 * math.exp(-(t - 12.75) * 10)), ('twice the Empire State Building', 540, 385, 58, '#ffd23c', k, 1)]
    if t >= TB - .5: k = min(1, (t - TB + .5) * 6); L += [('and a whole year of', 540, 235, 60, '#ffffff', k, 1), ("THE WORLD'S BUTTER", 540, 335, 118, '#ffd23c', k, 1)]
    if t > TB + 1.1: L.append(('a cube 236 m tall. Still not enough.', 540, 440, 56, '#a9e4ff', min(1, (t - TB - 1.1) * 7), 1))
    return L
cg = np.random.default_rng(5); CN = 170; cth = cg.uniform(0, 6.28, CN); cs = cg.random(CN)
def cards(i):
    t = i / FPS; q = t - TB
    if q <= 0: return None
    r = 150 + (90 + 260 * cs) * (1 - math.exp(-q * 1.7)); return np.stack([30 + r * np.cos(cth), BY + r * np.sin(cth), 868 + 20 + (90 * cs) * (1 - math.exp(-q * 2.4))], 1), 45 + 90 * cs * (1 - math.exp(-q * 2)), .28 * min(1, q * 8) * np.exp(-q * .9) * np.ones(CN), np.tile([.95, .90, .78], (CN, 1)) * 1.3, np.arange(CN)
def audio(out):       # real-sounding pops: single, then a crackling storm, then a roar; one huge soft butter thud
    import score, subprocess, os; SR = score.SR; D = N / FPS; n = int(D * SR); mix = np.zeros((n + 8 * SR, 2)); r = np.random.default_rng(6); T = [(max(0, x[2]), .9) for x in HERO] + [(t, .5) for t in np.sort(r.uniform(.5, 1.6, 9))]; t = 1.4
    while t < 13.2: t += r.exponential(1 / (8 + 95 * min(1, max(0, t - 1.4) / 1.8) * min(1, max(.12, (13.4 - t) / 3)))); T.append((t, r.uniform(.06, .34)))
    for a0, g in T:
        m = int(.11 * SR); t_ = np.arange(m) / SR; f = r.uniform(190, 620); x = np.sin(2 * np.pi * f * t_ * (1 + .9 * np.exp(-t_ * 60))) * np.exp(-t_ / r.uniform(.008, .022)) + score.bp(r.standard_normal(m), 700, 4200) * 3 * np.exp(-t_ / .005); p = r.random(); a = int(a0 * SR); mix[a:a + m, 0] += x * g * (1 - p * .7); mix[a:a + m, 1] += x * g * (.3 + p * .7)
    for a, k, g, s in ((0, 'hit', .5, None), (2.3, 'boom', .8, None), (2.4, 'roar', .8, 5), (6, 'roar', .7, 6.5), (3, 'rumble', .6, 9.5), (12.6, 'wind', .7, 2.2), (TB - 1.7, 'whoosh', .6, 1.9), (TB, 'boom', 2.0, None), (TB + .05, 'debris', .5, 2.5)): z = score.sfx(k, s) * g; j = int(a * SR); mix[j:j + len(z)] += z[:len(mix) - j]
    mix = score.verb(mix, .15)[:n]; x = np.tanh((mix + score.bed(D, 36, [0], 116)[:n] * .4) * 1.1); x[-int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR))[:, None]; x.astype('f4').tofile(out + '.f32'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', out + '.f32', '-af', 'loudnorm=I=-14:TP=-2.5:LRA=14,alimiter=limit=0.76:level=false', '-ar', str(SR), out], check=True); os.unlink(out + '.f32')
