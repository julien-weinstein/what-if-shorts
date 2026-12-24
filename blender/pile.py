# #182 What if you piled all 8 billion of us in the Grand Canyon?  One unbroken pull-back: a few people -> everyone alive.
# People: UN mid-2026 ~8.3 billion. Average adult 62 kg (Walpole 2012, BMC Public Health) -> about 0.062 m3 each; loose packing ~0.62 -> 0.10 m3 of pile per person.
# A 35 deg heap of volume N x 0.10 m3 has height (0.0468 N)^(1/3): 1,000 = 3.6 m, 1 million = 36 m, 1 billion = 360 m, 8.3 billion = 730 m, 2.1 km across.
# Canyon: ~1 mile (1,600 m) deep, 4.17 trillion m3 (NPS). All of us = 0.83 billion m3 = 0.02% of it. Cheerful tone: a ball pit of people, no harm shown.
import numpy as np, math
try: from bkit import *; import bpy
except ImportError: pass
FPS, N = 30, 490; SET = dict(bounces=3, blur=0); TANR = .70; NT = 8.3e9
def key(t, K, log=False): x, y = zip(*K); y = np.log(np.array(y)) if log else np.array(y, float); k = np.linspace(-.5, .5, 17); w = np.exp(-(k / .26) ** 2); v = sum(np.interp(t + a, x, y) * b for a, b in zip(k, w)) / w.sum(); return float(np.exp(v) if log else v)
def NP(t): return key(t, [(-1, 160), (0, 220), (2.2, 900), (4.4, 3e4), (6.4, 1e6), (8.6, 4e7), (10.6, 1e9), (12.3, NT), (30, NT)], True)
def HT(n): return (.0468 * n) ** (1 / 3)
def camera(f):
    t = f / FPS; h = HT(NP(t)); D = h * key(t, [(0, 3.4), (3, 3.6), (8, 3.9), (12, 4.6), (14, 8.0), (16.3, 11.2), (20, 11.6)]) ; el = math.radians(key(t, [(0, 9), (4, 12), (9, 13), (12, 13), (14.5, 16), (20, 17)])); az = math.radians(key(t, [(0, -30), (6, -12), (12, 2), (16.4, 7), (20, 8)])); tg = np.array([0, 0, h * key(t, [(0, .62), (4, .62), (11, .62), (14, .95), (20, 1.15)])]); e = tg + D * np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]); return dict(eye=e, tgt=tg, fov=56)
R0 = np.random.default_rng(3); KM = 90000; PQ = np.sqrt((np.arange(KM) + .5) / KM); PA = R0.uniform(0, 6.283, KM); ORD = R0.permutation(KM); PR = R0.uniform(0, 6.28, (KM, 3)); PI = R0.integers(0, 48, KM); PJ = R0.uniform(-1, 1, (KM, 3)); PS = R0.uniform(.86, 1.08, KM); PW = R0.uniform(-1, 1, KM)
FN = 1500; FA = R0.uniform(0, 6.283, FN); FR = np.sqrt(R0.random(FN)); FP = R0.random(FN); FI = R0.integers(0, 48, FN); FT = R0.uniform(-1, 1, (FN, 3)); F0 = R0.uniform(0, 6.28, (FN, 3))
HX = lambda s: tuple((int(s[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)); PAL = [HX(c) for c in ('#e8483f', '#f2a33c', '#f5d547', '#58b368', '#3f8fd6', '#7a5cc9', '#e77fb3', '#f0ede4')]
def lump(x, y, h): r = np.hypot(x, y) / h; a = np.arctan2(y, x); k = np.clip(r * 2.2, 0, 1); return 1 + k * (.022 * np.sin(3 * a + 1) + .012 * np.sin(8 * a + r * 5) + .008 * np.sin(17 * a - r * 9 + np.sin(5 * a)) + .006 * np.sin(31 * a + r * 14) + .003 * np.sin(r * 38 + 4 * np.sin(6 * a)))
def cone(r, a, h):     # r = 0..1 of the base radius; rounded top, soft toe
    R = h / TANR; x, y = r * R * np.cos(a), r * R * np.sin(a); z = h * (1.035 - np.sqrt(r * r * 1.0 + .0045) * 1.0) * lump(x, y, h); return x * lump(x, y, h), y * lump(x, y, h), np.maximum(z, -.02 * h)
def build():
    global PO, FO, CO, FALL
    rng = np.random.default_rng(6); sky(24, 62, .115, True); L = []; o = []
    poses = [((150, 145), 24), ((95, 120), 18), ((60, 150), 28), ((130, 80), 14), ((100, 95), 30), ((25, 20), 8)]; ms = [mat(f'c{k}', c, .75)[0] for k, c in enumerate(PAL)]
    for k in range(48): q = person(f'z{k}', ms[k % 8], arm=poses[k // 8][0], leg=poses[k // 8][1]); L.append((np.array([v.co for v in q.data.vertices]) - [0, 0, .95], np.array([p.vertices[:] for p in q.data.polygons]), ms[k % 8], None)); o.append(q)
    [drop(q) for q in o]; C = hidden(L, 'pp'); PO = instancer('pile', C); FO = instancer('fall', C)
    cm, ct, cb = mat('crowd', rough=.9); g = nd(ct, 'ShaderNodeNewGeometry'); vo = nd(ct, 'ShaderNodeTexVoronoi', i_Scale=1.5); ct.links.new(g.outputs['Position'], vo.inputs['Vector']); sp = nd(ct, 'ShaderNodeSeparateColor'); ct.links.new(vo.outputs['Color'], sp.inputs[0]); rp = nd(ct, 'ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'; e = rp.color_ramp.elements
    while len(e) < 8: e.new(.5)
    for k, x in enumerate(e): x.position = k / 8; x.color = (*PAL[k], 1)
    ct.links.new(sp.outputs[0], rp.inputs[0]); rs = nd(ct, 'ShaderNodeAttribute', attribute_name='rest'); v2 = nd(ct, 'ShaderNodeTexVoronoi', i_Scale=1.); ct.links.new(rs.outputs['Vector'], v2.inputs['Vector']); s2 = nd(ct, 'ShaderNodeSeparateColor'); ct.links.new(v2.outputs['Color'], s2.inputs[0]); r2 = nd(ct, 'ShaderNodeValToRGB'); r2.color_ramp.interpolation = 'CONSTANT'; e = r2.color_ramp.elements
    while len(e) < 8: e.new(.5)
    for k, x in enumerate(e): x.position = k / 8; x.color = (*PAL[k], 1)
    ct.links.new(s2.outputs[1], r2.inputs[0]); mm = nd(ct, 'ShaderNodeMix', data_type='RGBA'); far = nd(ct, 'ShaderNodeAttribute', attribute_name='far'); ct.links.new(far.outputs['Fac'], mm.inputs[0]); ct.links.new(rp.outputs[0], mm.inputs[6]); ct.links.new(r2.outputs[0], mm.inputs[7]); hs = nd(ct, 'ShaderNodeHueSaturation', i_Value=.72); ct.links.new(mm.outputs[2], hs.inputs['Color']); ct.links.new(hs.outputs[0], cb.inputs['Base Color']); iv = nd(ct, 'ShaderNodeMath', operation='SUBTRACT'); iv.inputs[0].default_value = 1; ct.links.new(vo.outputs['Distance'], iv.inputs[1]); bump(ct, cb, iv.outputs[0], .9, .35)
    global CR, CA, CF; CR = np.linspace(0, 1, 120) ** 1.0; CA = np.linspace(0, 2 * np.pi, 241); i = (np.arange(119)[:, None] * 241 + np.arange(240)[None]).ravel(); CF = np.stack([i, i + 1, i + 242, i + 241], 1); CO = mesh('cone', np.zeros((120 * 241, 3)), CF, cm, True)
    # ---- the canyon, running along y: stepped cliffs in red, buff and cream, a green river, the far rim
    def fb(x, y, s, o=5, sd=0):
        z = 0; g_ = np.random.default_rng(sd)
        for k in range(o): a = g_.uniform(0, 6.28, 5); ph = g_.uniform(0, 6.28, 5); f = 2 ** k / s; z = z + .5 ** k * sum(np.sin((x * np.cos(q) + y * np.sin(q)) * f * 6.28 * u + p) for q, p, u in zip(a, ph, (1, .83, 1.21, .67, 1.4))) / 2.6
        return z
    xs = np.r_[-np.geomspace(20000, 260, 330), np.linspace(-250, 250, 60), np.geomspace(260, 20000, 330)]; ys = np.r_[np.linspace(-9000, 7000, 420), np.linspace(7100, 30000, 170)]; X, Y = np.meshgrid(xs, ys); bend = 900 * np.sin(Y * .00021 + .3) * np.clip((np.abs(Y) - 1500) / 3000, 0, 1); d = np.abs(X - bend); al = fb(X, Y, 5200, 5, 1); rg = np.abs(fb(X, Y, 2600, 5, 2)); d2 = d - 1420 + 420 * al - 700 * (rg - .35) * np.clip((d - 1250) / 900, 0, 1); u = np.clip(d2 / 1900, 0, 1.4); lev = np.array([0, .10, .22, .30, .42, .55, .70, .82, 1.0, 1.4]); hh = np.array([0, .10, .34, .37, .55, .60, .82, .86, 1.0, 1.0]); Z = 1600 * np.interp(u, lev, hh) + 26 * fb(X, Y, 700, 4, 3) * np.clip(u * 8, 0, 1) + 9 * fb(X, Y, 160, 3, 4) * np.clip(u * 9, 0, 1); flat = np.hypot(X, Y) < 1500; Z = np.where(flat, np.minimum(Z, 0) * 0, Z) if False else Z
    m, t, b = mat('rock', rough=.95); g = nd(t, 'ShaderNodeNewGeometry'); sx = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], sx.inputs[0]); n = noise(t, .0016, 8., .6); mu = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); t.links.new(n, mu.inputs[0]); mu.inputs[1].default_value = 190; t.links.new(sx.outputs[2], mu.inputs[2]); mr = nd(t, 'ShaderNodeMath', operation='DIVIDE'); t.links.new(mu.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 1720
    st = [(0, (.36, .22, .13)), (.06, (.30, .19, .13)), (.14, (.23, .13, .10)), (.24, (.42, .24, .13)), (.31, (.33, .27, .16)), (.40, (.52, .19, .09)), (.50, (.62, .25, .12)), (.58, (.47, .15, .07)), (.68, (.60, .29, .15)), (.76, (.45, .14, .07)), (.84, (.74, .56, .36)), (.90, (.52, .36, .22)), (.97, (.66, .55, .40)), (1, (.20, .22, .10))]; col = ramp(t, mr.outputs[0], st); mx = nd(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = .35; t.links.new(col, mx.inputs[6]); w = nd(t, 'ShaderNodeTexWave', i_Scale=.0035, i_Distortion=2.5, i_Detail=4.); w.bands_direction = 'Z'; t.links.new(g.outputs['Position'], w.inputs['Vector']); t.links.new(ramp(t, w.outputs[0], [(.2, (.62, .58, .55)), (.8, (1, 1, 1))]), mx.inputs[7]); sa = nd(t, 'ShaderNodeMix', data_type='RGBA'); lo = nd(t, 'ShaderNodeMapRange'); t.links.new(sx.outputs[2], lo.inputs[0]); lo.inputs[1].default_value = 12; lo.inputs[2].default_value = 90; t.links.new(lo.outputs[0], sa.inputs[0]); t.links.new(ramp(t, noise(t, .25, 14., .72), [(.3, (.30, .18, .10)), (.7, (.50, .33, .20))]), sa.inputs[6]); t.links.new(mx.outputs[2], sa.inputs[7]); t.links.new(sa.outputs[2], b.inputs['Base Color']); bump(t, b, noise(t, .02, 9., .65), .7, 9.)
    i = (np.arange(len(ys) - 1)[:, None] * len(xs) + np.arange(len(xs) - 1)[None]).ravel(); k = len(xs); mesh('canyon', np.stack([X, Y, Z - .15], -1).reshape(-1, 3), np.stack([i, i + 1, i + k + 1, i + k], 1), m, False)
    # the river slips past on the right
    yy = np.linspace(-9000, 9000, 300); rx = 1230 + 70 * np.sin(yy * .0012) + 900 * np.sin(yy * .00021 + .3) * np.clip((np.abs(yy) - 1500) / 3000, 0, 1); rm, rt, rb = mat('river', (.05, .17, .13), .12); bump(rt, rb, noise(rt, .05, 6.), .3, 1.); v = np.concatenate([np.stack([rx + s * 62, yy, np.full(300, 1.2)], 1) for s in (-1, 1)]); j = np.arange(299); mesh('river', v, np.stack([j, j + 300, j + 301, j + 1], 1), rm)
    # small desert bushes near the start for scale
    P, Rr = [], []; bm, bt, bb = mat('bush', (.10, .13, .05), .95)
    for _ in range(170): a, r = rng.uniform(0, 6.28), rng.uniform(16, 420) ; c = np.array([r * math.cos(a), r * math.sin(a), .4]); q = rng.normal(0, 1, (260, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; P.append(c + q * [.9, .9, .6] * rng.uniform(.5, 1.05, (260, 1))); Rr.append(rng.uniform(.03, .09, 260))
    points('bush', np.concatenate(P), np.concatenate(Rr), bm)
def frame(i):
    t = i / FPS; n = NP(t); h = HT(n); R = h / TANR; cam = camera(i); D = np.linalg.norm(np.array(cam['eye']) - cam['tgt'])
    r, a = np.meshgrid(CR, CA, indexing='ij'); x, y, z = cone(r, a, h); setco(CO, np.stack([x, y, z - (.35 + .75 * math.exp(-h / 5))], -1).reshape(-1, 3)); q = np.stack([r * R, 0 * r, z], -1); cell = .0068 * D; attr(CO, 'rest', np.stack([x, y, z], -1).reshape(-1, 3) / cell, 'FLOAT_VECTOR'); attr(CO, 'far', np.full(r.size, float(np.clip((D - 130) / 500, 0, .62)))); CO.data.update()
    need = 1.22 * math.pi * R * R / (.55 - .30 * math.exp(-h / 6)); K = int(min(KM, need)); PO.hide_render = bool(D > 1500)
    if D <= 1500:
        s = ORD[:K]; rr = np.sqrt((np.arange(K) + .5) / K) if K < KM else PQ; rr = PQ[ORD[:K]]; dr = (t * .035 * PW[s]) if t < 12.3 else .43 * PW[s] * 0 + 12.3 * .035 * PW[s]; x, y, z = cone(rr, PA[s] + dr, h); j = PJ[s]; tw = min(t, 12.5); pts(PO, np.stack([x + j[:, 0] * .2, y + j[:, 1] * .2, z + .02 + .30 * np.abs(j[:, 2])], 1), PR[s] + np.stack([j[:, 0] * tw * .5, 0 * j[:, 0], 0 * j[:, 0]], 1), PS[s], PI[s])
    # everyone still arriving: a column of falling people
    FO.hide_render = bool(t > 13.4)
    if t <= 13.4:
        T = .62 + .25 * math.log10(max(1, h)); ph = (FP + t / (T * 2.2)) % 1; top = 2.4 * h + 6; zz = np.where(True, top * (1 - ph ** 1.55), 0); rad = (.34 * h + .6) * FR * (.35 + .65 * ph); x, y = rad * np.cos(FA), rad * np.sin(FA); rq = np.hypot(x, y) / R; zs_ = h * (1.035 - np.sqrt(rq ** 2 + .0045)); ok = (zz > zs_) & (ph < .985) & ((12.6 - t) > ph * 0 + (1 - ph) * 0 - .0 if t < 12.3 else ph > (t - 12.3) * 1.1); scl = max(1., D * .0042) ; ok &= np.arange(FN) < 260 + 1240 * min(1, h / 60); pts(FO, np.stack([x, y, zz], 1)[ok], (F0 + FT * t * 2.4)[ok], np.full(ok.sum(), scl), FI[ok])
# ---- finishing
HAZE = (38000., (.95, 1.0, 1.12), 'horizon'); EXPO = .56; SAT = .26
def cnt(n): return f'{int(round(n, -max(0, int(math.log10(max(n, 1))) - 2))):,}' if n < 1e6 else f'{n / 1e6:.0f} MILLION' if n < 9.95e8 else f'{n / 1e9:.1f} BILLION'
def hud(i):
    t = i / FPS; L = []; a = min(1, max(0, (2.9 - t) * 6)); L += [('What if you piled up', 540, 240, 66, '#ffffff', a, 1), ('ALL 8 BILLION', 540, 345, 146, '#ffd23c', a, 1), ('of us?', 540, 450, 80, '#ffffff', a, 1)]; n = NP(t)
    if 2.9 < t < 13.2:
        k = min(1, (t - 2.9) * 6); L += [(cnt(n), 540, 265, 128, '#ffd23c', k, 1), ('people', 540, 370, 66, '#ffffff', k, 1)]
        for n0, tx in ((1.0e4, 'a small town'), (1.0e6, 'a whole city'), (3.4e8, 'more than the entire United States'), (4.2e9, 'more than half of everyone alive')):
            tt = next(u for u in np.arange(2, 13, .02) if NP(u) > n0); q = t - tt
            if 0 < q < .85: L.append((tx, 540, 465, 60, '#a9e4ff', min(1, q * 8) * min(1, (.85 - q) * 8), 1))
    if 13.2 <= t: k = min(1, (t - 13.2) * 5); L += [('EVERYONE ALIVE', 540, 255, 124, '#ffd23c', k, 1 + .14 * math.exp(-(t - 13.2) * 9)), ('fills just 0.02%', 540, 368, 84, '#ffffff', k, 1), ('of the Grand Canyon', 540, 455, 66, '#ffffff', k, 1)]
    return L
def cues(): return [(0, 'whoosh', .9), (0, 'wind', .7, 6), (.2, 'rumble', .5, 8), (2.9, 'hit', .4), (4.6, 'whoosh', .6), (5, 'roar', .5, 7.5), (6.4, 'hit', .5), (8.6, 'rumble', .9, 4.6), (9.8, 'hit', .6), (13.1, 'riser', .9, 3.2), (13.2, 'boom', 1.5), (13.3, 'wind', 1.0, 3)]
MUSIC = dict(root=36, bpm=108, gain=1.25)
