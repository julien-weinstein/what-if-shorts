# Cut-outs and still sets: the car from several sides, the judges on the Moon, the 10 km crater.   blender python stills.py car|moon|crater
import sys
from dblender import *
w = sys.argv[1]; OUT = 'out/dc/spr/'
def go(sc, co, cam, name, res, spp, alpha=True, stars=None):
    r = sc.render; r.resolution_x, r.resolution_y = res; r.resolution_percentage = 100; sc.cycles.samples = spp; r.film_transparent = alpha; r.use_motion_blur = False; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if alpha else 'RGB'; co.animation_data_clear(); aim(co, cam, 1); co.data.clip_start = .05; co.data.clip_end = 90000; sc.frame_set(1); r.filepath = OUT + name + '.png'; bpy.ops.render.render(write_still=True); print(name, flush=True)
if w == 'car':
    sc, co, S = scene('site', 100, 24); q = dict(kmh=50); S.put(q, -9., 1e-6, 0); keep = {o.name for o, *_ in K.DV} | {c.name for e, *_ in K.WH for c in e.children}
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE', 'FONT') and o.name not in keep: o.hide_render = True
    c = np.array([0, -127., .75])
    for n, d, f in (('side', (30, 0, 1.0), 9.4), ('q34', (17, 21, 6), 10.5), ('rear', (14, -24, 7), 10.5), ('top', (.01, -3, 30), 9.8), ('front', (3, 28, 4.5), 8)): go(sc, co, dict(eye=c + d, tgt=c, fov=f), n, (1600, 900), 24)
def terrain(fn, x, y, m, name='terr'):
    X, Y = np.meshgrid(x, y); Z = fn(X, Y); n, k = X.shape; i = np.arange(n * k).reshape(n, k); mesh(name, np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m, True)
def fract(X, Y, seed=3, beta=2.1, cut=0):   # smooth fractal noise, about -2 .. 2
    n, k = X.shape; g = np.random.default_rng(seed); fy, fx = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(k) * k, indexing='ij'); r = np.hypot(fx, fy); r[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(g.normal(size=(n, k))) * r ** (-beta / 1.) * (r > cut)).real; return a / a.std()
def world(k): t = bpy.context.scene.world.node_tree; [setattr(n.inputs[1], 'default_value', k) for n in t.nodes if n.type == 'BACKGROUND']
def sun(e, d, col=(1, 1, 1), ang=.5): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; l.angle = math.radians(ang); o = link(bpy.data.objects.new('s', l)); o.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler()
def base():
    bpy.ops.wm.read_factory_settings(use_empty=True); getattr(J, 'MATS', {}).clear(); sc, co = setup(100, 24, bounces=3, blur=0); r = sc.render; r.image_settings.media_type = 'IMAGE'; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .5 if w == 'crater' else 0; return sc, co
if w == 'moon':
    sc, co = base(); J.sky(30, 200, .1); K.build_car(J, 'X'); [setattr(o, 'hide_render', True) for o in K.BITS]; [setattr(o, 'hide_render', True) for o, *_ in K.DV]; [setattr(c, 'hide_render', True) for e, *_ in K.WH for c in e.children]; world(.0); sun(5., (.75, -.45, .42)); g = np.random.default_rng(4); n = 420; cx, cy = g.uniform(-60, 60, n), np.concatenate([g.uniform(-14, 60, n // 2), g.uniform(60, 420, n - n // 2)]); cx[n // 2:] *= 4; R = np.clip(.5 * (g.pareto(1.5, n) + .5), .25, 9) * np.where(cy > 60, 3, 1); ok = np.hypot(cx, cy) > R * 1.6 + 3.2; cx, cy, R = cx[ok], cy[ok], R[ok]
    from mathutils import noise as mn
    def fn(X, Y):
        Z = np.zeros_like(X)
        for a, b_, r in zip(cx, cy, R): d = np.hypot(X - a, Y - b_) / r; Z += r * np.where(d < 1, .22 * (d * d - 1) + .055, .055 * np.exp(-(np.maximum(d, 1) - 1) * 3.2)) * (d < 3)
        far = np.clip((Y - 90) / 300, 0, 1); return Z + .10 * np.sin(X * .21 + 1) * np.cos(Y * .17) + far * far * 0 - .02
    reg, t, b = mat('reg', rough=1., spec=.1); t.links.new(ramp(t, noise(t, .9, 6., .65), [(.3, (.16, .158, .15)), (.7, (.27, .265, .255))]), b.inputs['Base Color']); bump(t, b, noise(t, 3.5, 6., .7), .75, .09)
    terrain(fn, np.linspace(-22, 22, 700), np.linspace(-14, 40, 860), reg); terrain(fn, np.linspace(-260, 260, 520), np.linspace(40, 420, 380), reg, 'far')
    hm = J.M_('mh', (.24, .235, .225), 1.); H_ = lambda X, Y: np.maximum(0, sum(a * np.exp(-((X - x) / w) ** 2 - ((Y - y) / 190) ** 2) for x, y, w, a in ((-330, 860, 150, 34), (-120, 960, 130, 21), (90, 900, 120, 17), (330, 880, 170, 27), (560, 960, 160, 38), (-600, 960, 200, 40)))) * (1 + .14 * fract(X, Y)) - 1.; terrain(H_, np.linspace(-560, 560, 900), np.linspace(420, 1150, 420), hm, 'mnt')
    Rz = Matrix.Rotation(math.radians(-90), 3, 'Z')
    def pl(o, x, y, z, ex=None): o.location = Rz @ Vector((x, y, z)); o.rotation_euler = ex or (0, 0, math.radians(-90))
    for up in (0, 1):
        for j in range(3):
            for m in (0, 1): o = K.JD[j][m]; pl(o, 0, (j - 1) * 1.12, 0); o.hide_render = m != up
            b, t_ = K.CARD['X', j]; b.hide_render = t_.hide_render = not up; pl(b, .15, (j - 1) * 1.12, 2.45); pl(t_, .18, (j - 1) * 1.12, 2.45, (Rz.to_4x4() @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')).to_euler())
        for o in K.JD[3]: pl(o, .7, 0, 0)
        go(sc, co, dict(eye=(0, -46, 2.7), tgt=(0, 0, 3.0), fov=8.6), f'moon{up}', (1920, 1080), 20)
if w == 'crater':   # 1 unit = 100 m: 10 km wide, about 1 km deep, a raised rim, ray-shaped blanket
    sc, co = base(); J.sky(24, 250, .11); g = np.random.default_rng(7); ang = lambda X, Y: np.arctan2(Y, X)
    def fn(X, Y):
        a = ang(X, Y); r = np.hypot(X, Y) / 50 / (1 + .030 * np.sin(3 * a + 1) + .022 * np.sin(7 * a) + .012 * np.sin(17 * a + 2)); ter = .28 * np.sin(r * 34 + 1.4 * np.sin(5 * a)) * ((r > .62) & (r < .98)); Z = np.where(r < 1, -10.5 + 12.6 * np.clip((r - .42) / .58, 0, 1) ** 1.35 + ter, 2.1 * np.exp(-(np.maximum(r, 1) - 1) * 4.2)); rg = fract(X, Y, 5, 1.7, 3); return Z + rg * (.10 + .55 * np.exp(-np.abs(r - .9) * 2.2)) + 1.3 * np.exp(-(r / .10) ** 2) + np.exp(-(np.maximum(r, 1) - 1) * 1.1) * .22 * np.sin(23 * a + 3 * np.sin(5 * a))
    m, t, b = mat('cr', rough=.97); P = nd(t, 'ShaderNodeSeparateXYZ'); gm = nd(t, 'ShaderNodeNewGeometry'); t.links.new(gm.outputs['Position'], P.inputs[0]); d = J.mth(t, 'DIVIDE', J.mth(t, 'SQRT', J.mth(t, 'ADD', J.mth(t, 'POWER', P.outputs[0], 2.), J.mth(t, 'POWER', P.outputs[1], 2.))), 50.); n1 = noise(t, .06, 6., .62); n2 = noise(t, .5, 6., .7); dd = J.mth(t, 'ADD', d, J.mth(t, 'MULTIPLY', J.mth(t, 'SUBTRACT', n1, .5), 1.3)); bu = J.mth(t, 'MINIMUM', J.mth(t, 'MAXIMUM', J.mth(t, 'MULTIPLY', J.mth(t, 'SUBTRACT', 3.6, dd), .8), 0.), 1.)
    grn = ramp(t, noise(t, .16, 9., .6), [(.3, (.060, .085, .030)), (.5, (.12, .13, .055)), (.7, (.075, .10, .04))]); roc = ramp(t, n2, [(.3, (.055, .045, .038)), (.7, (.17, .135, .105))]); t.links.new(J.mixc(t, bu, grn, roc), b.inputs['Base Color']); bump(t, b, n2, .9, .8)
    hot = J.mth(t, 'MULTIPLY', J.mth(t, 'MAXIMUM', J.mth(t, 'SUBTRACT', .50, d), 0.), J.mth(t, 'MAXIMUM', J.mth(t, 'SUBTRACT', noise(t, .10, 6., .6), .50), 0.)); b.inputs['Emission Color'].default_value = (1., .24, .035, 1); t.links.new(J.mth(t, 'MULTIPLY', hot, 60.), b.inputs['Emission Strength'])
    terrain(fn, np.linspace(-130, 130, 1100), np.linspace(-130, 130, 1100), m); terrain(lambda X, Y: X * 0 - .15, np.linspace(-3000, 3000, 30), np.linspace(-3000, 3000, 30), m, 'plain')
    for k in range(2): go(sc, co, dict(eye=(20, -128, 66), tgt=(0, -8, -6), fov=46), 'crater', (1920, 1080), 8, False); break
