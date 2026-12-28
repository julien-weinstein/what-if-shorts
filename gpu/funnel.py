"""What a tornado looks like, from nado.py's wind. Cloud where the air is thin enough for water to condense (same rule as the height of the cloud base; fire warms and dries the air, which lifts that base: about 125 m per degree),
   dirt lifted near the strongest wind, burning gas riding round and up, soot where it has burnt out. All of it carried by the flow itself.
   STAGE[k] = (F, R, base, fire 0..1); TOPS = how high the column is drawn: burning ones carry on as smoke above the cloud base   python funnel.py shape | test OUT stage ..   (stage number, optionally :time)"""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, warp as wp
fuj = lambda F: 14.1 * (F + 2) ** 1.5 * .44704; TOP = math.sqrt(1.25); Hs = 8400.
STAGE = {1: (1, 25., 500., 0.), 3: (3, 45., 650., 0.), 4: (3.5, 60., 750., .45), 5: (5, 120., 1500., .6), 7: (7, 260., 2300., .8), 9: (9, 650., 3000., .95), 12: (12, 2500., 4000., 1.)}
TOPS = {9: 4500., 12: 13000.}; LOOK = {7: dict(fine=1.3, flare=.3), 9: dict(fine=1.8, flare=.6), 12: dict(fine=3., flare=1.1)}
def cond_r(F, R, z, base): V = fuj(F) / TOP; need = np.maximum(base - np.asarray(z, float), 1e-3) / Hs; return R * np.sqrt(np.maximum(2 * V * V / 82656. / need - 1, 0))
_N = {}
def cnoise(dev, n=(128, 32, 128), seed=0, beta=3.3):      # tiling cloud noise, about -1..1; the short side goes round the funnel, so the pattern is drawn out along the spin
    if (dev, seed) not in _N: r = np.random.default_rng(seed); k = [np.fft.fftfreq(m) * m * 128 / m if 0 else np.fft.fftfreq(m) * 128 for m in n]; q = np.sqrt(k[0][:, None, None] ** 2 + k[1][None, :, None] ** 2 + k[2][None, None, :] ** 2); q[0, 0, 0] = 1; a = np.fft.ifftn(np.fft.fftn(r.normal(size=n)) * np.where(q < 3, 0, q ** (-beta / 2))).real; _N[(dev, seed)] = wp.array((a / a.std() / 2).astype('f4'), dtype=wp.float32, device=dev)
    return _N[(dev, seed)]
A3 = wp.array3d(dtype=wp.float32)
@wp.func
def look(N: A3, p: wp.vec3):
    n = N.shape[0]; m = N.shape[1]; o = N.shape[2]; fx = wp.floor(p[0]); fy = wp.floor(p[1]); fz = wp.floor(p[2]); a = p[0] - fx; b = p[1] - fy; c = p[2] - fz; i = ((int(fx) % n) + n) % n; j = ((int(fy) % m) + m) % m; k = ((int(fz) % o) + o) % o; I = (i + 1) % n; J = (j + 1) % m; K = (k + 1) % o
    return (1.0 - c) * ((1.0 - b) * (N[i, j, k] * (1.0 - a) + N[I, j, k] * a) + b * (N[i, J, k] * (1.0 - a) + N[I, J, k] * a)) + c * ((1.0 - b) * (N[i, j, K] * (1.0 - a) + N[I, j, K] * a) + b * (N[i, J, K] * (1.0 - a) + N[I, J, K] * a))
@wp.func
def swirl(N: A3, r: wp.float32, th: wp.float32, z: wp.float32, V: wp.float32, R: wp.float32, t: wp.float32, cell: wp.float32):      # two copies that take turns, so the shear never winds the pattern up into threads
    x = r / R; om = 2.0 * V / (1.0 + x * x) / R; w = V / ((1.0 + x * x) * (1.0 + x * x)); T = 5.0 * R / V; s = float(0.0); m = wp.max(1.0, wp.floor(R / cell * 6.2831853 / (2.6 * 32.0) + .5))
    for k in range(2):
        q = t / T + .5 * float(k); c = wp.floor(q); f = q - c; a = (f - .5) * T; h = th - om * a; s = s + look(N, wp.vec3(r / cell + 37.0 * float(k) + 17.0 * c, h * 32.0 * m / 6.2831853 - .45 * (z - w * a) / cell + 11.0 * c, (z - w * a) / (1.15 * cell) + 23.0 * float(k))) * (1.0 - wp.abs(2.0 * f - 1.0))
    return s * 1.25
@wp.kernel
def fill(N: A3, M: A3, V: wp.float32, R: wp.float32, base: wp.float32, fire: wp.float32, t: wp.float32, h: wp.float32, half: wp.float32, top: wp.float32, F: wp.float32, cap: wp.float32, fine: wp.float32, flare: wp.float32, cl: A3, du: A3, fi: A3, te: A3, so: A3):
    i, j, k = wp.tid(); z = (float(k) + .5) * h; X = (float(i) + .5) * h - half; y = (float(j) + .5) * h - half; g = wp.min(1.0, z / (2.0 * R)); lx = g * R * (.22 * wp.sin(z / (2.6 * R) - .35 * t * V / R / 6.0) + .10 * wp.sin(z / (1.1 * R) + t * .2 * V / R / 6.0)); ly = g * R * .18 * wp.cos(z / (2.1 * R) - .3 * t * V / R / 6.0)
    x = X - lx; yy = y - ly; r = wp.sqrt(x * x + yy * yy) / (1.0 + flare * (z / top) * (z / top)); th = wp.atan2(yy, x); s1 = swirl(N, r, th, z, V, R, t, wp.max(h * 1.2, R / (11.0 * fine))); s2 = swirl(M, r, th, z, V, R, t, wp.max(h * .8, R / (32.0 * fine))); q = s1 + .5 * s2
    edge = wp.clamp((half - wp.max(wp.abs(X), wp.abs(y))) / (.10 * half), 0.0, 1.0); u = r / R; need = wp.max(base - z, .02 * base) / 8400.0; rc = wp.min(R * wp.sqrt(wp.max(2.0 * V * V / 82656.0 / need - 1.0, 0.0)), cap)
    e = wp.clamp((rc * (1.0 + .20 * q) - r) / (.05 * R + .05 * rc), 0.0, 1.0) * wp.clamp((rc - .05 * R) / (.1 * R), 0.0, 1.0); hd = R * (.45 + .12 * wp.sqrt(F)); du[i, j, k] = edge * wp.exp(-((u - 1.0) / .38) * ((u - 1.0) / .38)) * wp.exp(-z / hd) * wp.clamp(.5 + 1.3 * q, 0.0, 2.0)
    hf = top * (.10 + .85 * fire * fire) ; b = wp.clamp(1.1 - z / hf, 0.0, 1.0); f = float(0.0)
    if fire > 0.0: rf = .66 + .30 * z / hf; a = (u - rf) / (.30 + .2 * z / hf); f = wp.exp(-a * a) * wp.clamp((q + .55 * fire * wp.sqrt(b) + .15 - .9 * (1.0 - b)) * 1.9, 0.0, 1.0)
    burn = fire * wp.clamp(z / hf, 0.0, 1.0); fi[i, j, k] = f * edge; te[i, j, k] = 1050.0 + 1150.0 * wp.clamp(f * (.55 + .9 * s2 + .3 * s1), 0.0, 1.0)
    so[i, j, k] = wp.clamp((top - z) / (.12 * top), 0.0, 1.0) * edge * fire * wp.exp(-((u - .9) / .42) * ((u - .9) / .42)) * wp.clamp(.35 + 1.2 * q, 0.0, 1.5) * (1.0 - .8 * f) * (.25 + .75 * burn); cl[i, j, k] = wp.clamp((top - z) / (.12 * top), 0.0, 1.0) * edge * e * e * (3.0 - 2.0 * e) * (1.0 - .75 * f)
def volumes(F, R, t, fire=0., base=700., n=220, top=None, half=None, dev=None, fine=1., flare=0.):
    dev = dev or ('cuda:0' if wp.is_cuda_available() else 'cpu'); V = fuj(F) / TOP; top = top or base; half = half or (2.35 * R * (1 + .8 * flare) if fire > .7 else max(3.4 * R * (1 + .75 * flare), 1.35 * min(4.5 * R, float(cond_r(F, R, .8 * base, base))))); h = 2 * half / n; nz = max(24, int(top / h)); s = (n, n, nz); G = [wp.zeros(s, dtype=wp.float32, device=dev) for _ in range(5)]
    wp.launch(fill, s, [cnoise(dev), cnoise(dev, seed=1), V, R, base, fire, t, h, half, top, F, min(.85 * half, (9. - 8.1 * fire) * R), fine, flare, *G], device=dev); G = dict(zip(('cloud', 'dust', 'fire', 'temp', 'soot'), [g.numpy() for g in G])); return G, h, np.array([-half, -half, 0.])
@wp.kernel
def ceil_(N: A3, V: wp.float32, R: wp.float32, t: wp.float32, h: wp.float32, half: wp.float32, z0: wp.float32, thick: wp.float32, d: A3):
    i, j, k = wp.tid(); x = (float(i) + .5) * h - half; y = (float(j) + .5) * h - half; z = (float(k) + .5) * h; r = wp.sqrt(x * x + y * y); th = wp.atan2(y, x); sp = th - .55 * wp.log(wp.max(r, .3 * R) / R) * 2.0 + t * V * .25 / (r + 3.0 * R); m = 2.0
    q = look(N, wp.vec3(r / (1.1 * R) + 5.0, sp * 32.0 * m / 6.2831853, z / (.8 * R))) + .5 * look(N, wp.vec3(r / (.35 * R), sp * 32.0 * 5.0 / 6.2831853, z / (.3 * R))); low = thick * (.42 - .30 * wp.exp(-r * r / (9.0 * R * R)) + .20 * q); e = wp.clamp((z - low) / (.12 * thick), 0.0, 1.0); d[i, j, k] = e * wp.clamp((thick - z) / (.2 * thick), 0.0, 1.0) * wp.clamp((half - r) / (.35 * half), 0.0, 1.0)
def deck(F, R, t, n=260, wide=16., thick=1.6, dev=None):
    dev = dev or ('cuda:0' if wp.is_cuda_available() else 'cpu'); half = wide * R; h = 2 * half / n; nz = max(10, int(thick * R / h)); d = wp.zeros((n, n, nz), dtype=wp.float32, device=dev); wp.launch(ceil_, d.shape, [cnoise(dev), fuj(F) / TOP, R, t, h, half, 0., thick * R, d], device=dev); return d.numpy(), h, np.array([-half, -half, 0.])
class Funnel:      # draws volumes() at a place
    def __init__(S, WV, dust=(.30, .22, .15)):
        import bpy; from bkit import nd; S.fog = WV.Fog(1., dust); m = S.fog.m; m['cloud'] = m['fog']
        # one material and one volume for everything: Blender forgets volumes when the camera stands inside more than a few at once
        v = bpy.data.materials.new('dustall'); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); A = lambda n: nd(t, 'ShaderNodeAttribute', attribute_name=n).outputs['Fac']; out = None
        def add(x):
            nonlocal out
            if out is None: out = x
            else: q = nd(t, 'ShaderNodeAddShader'); t.links.new(out, q.inputs[0]); t.links.new(x, q.inputs[1]); out = q.outputs[0]
        for n, c, an in (('cloud', (.95, .96, .98), .5), ('dust', tuple(np.array(dust) ** .4), .3), ('soot', (.16, .13, .11), .3)): p = nd(t, 'ShaderNodeVolumePrincipled'); p.inputs['Color'].default_value = (*c, 1); p.inputs['Density'].default_value = 1.; p.inputs['Density Attribute'].default_value = n; p.inputs['Anisotropy'].default_value = an; add(p.outputs[0])
        mr = nd(t, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 1050.; mr.inputs['From Max'].default_value = 2200.; 
        # flames finer than the grid can hold: eddies turning and rising with the funnel
        gm = nd(t, 'ShaderNodeNewGeometry'); vr = nd(t, 'ShaderNodeVectorRotate'); vr.rotation_type = 'Z_AXIS'; t.links.new(gm.outputs['Position'], vr.inputs['Vector']); va = nd(t, 'ShaderNodeVectorMath', operation='ADD'); t.links.new(vr.outputs[0], va.inputs[0]); nt = nd(t, 'ShaderNodeTexNoise', i_Detail=5., i_Roughness=.62, i_Distortion=.6); t.links.new(va.outputs[0], nt.inputs['Vector']); S.det = (vr, nt, va)
        k1 = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); k1.inputs[1].default_value = 2600.; k1.inputs[2].default_value = -1300.; t.links.new(nt.outputs[0], k1.inputs[0]); k2 = nd(t, 'ShaderNodeMath', operation='ADD'); t.links.new(k1.outputs[0], k2.inputs[0]); t.links.new(A('temperature'), k2.inputs[1]); t.links.new(k2.outputs[0], mr.inputs[0]); c = nd(t, 'ShaderNodeValToRGB'); E = c.color_ramp.elements; E[0].color = (.16, .012, .0008, 1); E[1].color = (1., .52, .13, 1)
        for x, k in ((.25, (.42, .055, .004)), (.55, (.85, .20, .02))): E.new(x).color = (*k, 1)
        t.links.new(mr.outputs[0], c.inputs[0]); e = nd(t, 'ShaderNodeEmission'); t.links.new(c.outputs[0], e.inputs['Color']); S.pw = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); S.pw.inputs[1].default_value = 1.5; t.links.new(A('fire'), S.pw.inputs[0]); t.links.new(S.pw.outputs[0], e.inputs['Strength']); add(e.outputs[0])
        ab = nd(t, 'ShaderNodeVolumeAbsorption'); ab.inputs['Color'].default_value = (.1, .1, .1, 1); t.links.new(A('fire'), ab.inputs['Density']); add(ab.outputs[0]); t.links.new(out, o.inputs['Volume']); m['all'] = v
        v = bpy.data.materials.new('dustdeck'); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); p = nd(t, 'ShaderNodeVolumePrincipled'); p.inputs['Color'].default_value = (.42, .42, .45, 1); p.inputs['Density'].default_value = 1.; p.inputs['Density Attribute'].default_value = 'density'; p.inputs['Anisotropy'].default_value = .3; t.links.new(p.outputs[0], o.inputs['Volume']); m['deck'] = v
    def put(S, F, R, t, fire, base, at=(0, 0, 0), n=220, keep=False, scale=1., only=None, roof=0., **k):      # one volume per kind, thickness per funnel radius
        if not keep: S.fog.clear()
        G, h, lo = volumes(F, R, t, fire, base, n, **k); h *= scale; lo = lo * scale + np.asarray(at, float); R = R * scale
        if roof: d, h2, lo2 = deck(F, R / scale, t); S.fog.put(dict(density=d * 3.5 / R), 'deck', h2 * scale, lo2 * scale + np.asarray(at, float) + [0, 0, roof * scale])
        D = dict(cloud=10. * (1 - .88 * fire), dust=2.6 * (1 - .85 * fire), soot=4. * (1 - .7 * fire), fire=11.); any_ = (G['cloud'] + G['dust'] + G['soot'] + G['fire']) * 1e-7 / R; g = {n: G[n] * (k / R) + any_ for n, k in D.items()}      # every grid must exist: Blender takes a missing one as solid smoke
        g['temperature'] = np.where(G['fire'] > 0, G['temp'], 0); u = 1 / R; S.det[0].inputs['Center'].default_value = tuple(np.asarray(at, float)); S.det[0].inputs['Angle'].default_value = -t * fuj(F) / TOP / (R / scale) * 1.1; S.det[1].inputs['Scale'].default_value = 9. * u; S.det[2].inputs[1].default_value = tuple(-np.asarray(at, float) + [0, 0, -t * fuj(F) * .35 * scale])
        S.fog.put(g, 'all', h, lo)
if __name__ == '__main__':
    if sys.argv[1] == 'shape':
        for F, R, b, f in STAGE.values(): print(f'F{F} fastest wind at {R:.0f} m, cloud base {b:.0f} m: cloud radius ' + ', '.join(f'{int(b * u)} m up {float(cond_r(F, R, b * u, b)):.0f} m' for u in (0, .25, .5, .75)))
    else:
        from bkit import *; import bpy, time; from bview import start; import wview as WV
        out = sys.argv[2]; os.makedirs(out, exist_ok=True); sc, co = start(os.environ.get('PCT', '40'), '10'); sc.cycles.volume_biased = os.environ.get('BIAS', '1') == '1'; sky(4, 250, .035, turb=2.5); WV.flat('g', WV.solid2('field', (.09, .10, .035), 30.), -90000, -90000, 90000, 90000); fu = Funnel(WV); n = int(os.environ.get('VN', 220))
        for a in sys.argv[3:]:
            k, _, T = a.partition(':'); F, R, b, fi = STAGE[int(k)]; sf = float(os.environ.get('SF', 1)) * 60 / R if 'SF' in os.environ else 1.; t0 = time.time(); tp = TOPS.get(int(k), b); fu.put(F, R, float(T or 0) + 40, fi, b, n=n, top=tp, scale=sf, only=os.environ.get('ONLY'), **LOOK.get(int(k), {})); t1 = time.time(); half = max(3.4 * R, 1.35 * min(4.5 * R, float(cond_r(F, R, .8 * b, b)))); d = max(1.5 * half, 1.15 * tp); e = dict(eye=(-.5 * d, -.87 * d, .02 * d), tgt=(0, 0, .42 * tp), fov=66); e = dict(e, eye=tuple(sf * c for c in e['eye']), tgt=tuple(sf * c for c in e['tgt'])); aim(co, e, 1); aim(co, e, 2)
            sc.frame_set(1); sc.render.filepath = f'{out}/F{int(k):02d}_{float(T or 0):.2f}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', a, 'biased', sc.cycles.volume_biased, 'volume', round(t1 - t0, 1), 'all', round(time.time() - t0, 1), flush=True)
