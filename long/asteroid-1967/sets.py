"""Blender sets for the opening: classroom (scene 'class') and the asteroid ('rock').  blender-env/bin/python long/asteroid-1967/sets.py class|rock FRAMES|all [pct] [spp]
Run board.py first (it draws the chalkboard frames)."""
import sys, os; R_ = '/home/user/what-if-shorts'; sys.path.insert(0, R_ + '/blender'); os.chdir(R_)
from bkit import *; from mathutils import noise as mn
N = dict([('class', 318), ('rock', 150)]); ST = {}
def box(n, c, s, m): return boxes(n, [c], [s], m)
def flat(n, col, r=.7, **k): return mat(n, col, r, **k)[0]
def smooth(a, n): k = np.ones(n) / n; p = np.pad(a, (n // 2, n - 1 - n // 2), 'edge'); return np.convolve(p, k, 'valid')
def cloth(n, shirt, legs=(.05, .055, .07), head=(.50, .36, .26)): m, t, b = mat(n, rough=.8); q = ramp(t, tone(t), [(0, legs), (.3, shirt), (.8, head)]); q.node.color_ramp.interpolation = 'CONSTANT'; t.links.new(q, b.inputs['Base Color']); return m
def dressed(*a, **k):   # person() with trousers, top and head told apart (capsules come in a fixed order)
    o = person(*a, **k); n = len(o.data.vertices); c = CAP; q = n // c; m = (q - 3) // 2; tn = [.5, 1, 1] + ([.5, .5] + [0] * (m - 2)) * 2; assert n % c == 0 and len(tn) == q, (n, q); attr(o, 'tone', np.repeat(tn, c)); return o
CAP = 140
def classroom():
    wall = flat('wall', (.62, .55, .40)); wood = flat('wood', (.30, .15, .06), .45); trim = flat('trim', (.20, .10, .045), .5); fl, t, b = mat('floor', rough=.35); t.links.new(ramp(t, noise(t, 1.4, 6), [(.3, (.16, .09, .045)), (.7, (.27, .16, .08))]), b.inputs['Base Color'])
    box('back', (0, .1, 1.8), (14, .2, 3.8), wall); box('floor', (0, -5, -.05), (14, 12, .1), fl); box('ceil', (0, -5, 3.65), (14, 12, .1), flat('ceil', (.8, .78, .72))); box('right', (6.6, -5, 1.8), (.2, 12, 3.8), wall)
    for y0, y1 in ((-11, -8.6), (-6.4, -5.2), (-3.0, 0)): box('left', (-5.2, (y0 + y1) / 2, 1.8), (.2, y1 - y0, 3.8), wall)
    for y in (-7.5, -4.1): box('ll', (-5.2, y, .45), (.2, 2.3, .9), wall); box('lu', (-5.2, y, 3.3), (.2, 2.3, .8), wall); [box('mu', (-5.2, y + a, 1.9), (.06, .05, 2.1), trim) for a in (-.55, 0, .55)]; box('mh', (-5.2, y, 1.9), (.06, 2.2, .05), trim)
    m, t, b = mat('board', rough=.85); im = bpy.data.images.load(R_ + '/out/a67/board/0000.jpg'); ST['im'] = im; tx = nd(t, 'ShaderNodeTexImage'); tx.image = im; t.links.new(tx.outputs[0], b.inputs['Base Color']); t.links.new(tx.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .10
    w, h, z = 2.6, .78, 1.45; o = mesh('bd', [(-w, -.05, z - h), (w, -.05, z - h), (w, -.05, z + h), (-w, -.05, z + h)], [(0, 1, 2, 3)], m); uv = o.data.uv_layers.new(name='u'); [setattr(uv.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    for c, s in (((0, -.05, z + h + .05), (2 * w + .2, .1, .1)), ((0, -.09, z - h - .05), (2 * w + .2, .18, .07)), ((-w - .05, -.05, z), (.1, .1, 2 * h)), ((w + .05, -.05, z), (.1, .1, 2 * h))): bev(box('fr', c, s, trim), .012)
    ck = flat('ck', (.9, .9, .86)); [box('chalk', (x, -.13, z - h), (.08, .015, .015), ck) for x in (-1, -.8, .9, 1.9)]; bev(box('eraser', (1.4, -.13, z - h + .01), (.15, .05, .04), trim), .01)
    clk = lathe('clock', [(0, 0), (.17, 0), (.19, .03), (0, .03)], ck, 40); clk.rotation_euler = (math.pi / 2, 0, 0); clk.location = (0, -.02, 2.62); dk = flat('dk', (.03, .03, .03)); box('h1', (.03, -.07, 2.65), (.012, .01, .08), dk); box('h2', (0, -.07, 2.68), (.008, .01, .13), dk)
    bev(box('desk', (-3.7, -1.5, .74), (1.5, .7, .06), wood), .01); bev(box('desk2', (-3.7, -1.5, .37), (1.4, .6, .7), wood), .01)
    cols = [(.10, .28, .50), (.62, .30, .08), (.12, .38, .28), (.50, .14, .22), (.62, .52, .22), (.32, .20, .45)]; g = np.random.default_rng(4); k = 0
    for r, y in enumerate((-3.4, -5.0)):
        for x in (-3.3, -1.75, 1.75, 3.3) if r else (-2.6, -.95, .95, 2.6):
            bev(box('dt', (x, y + .55, .72), (.95, .5, .04), wood), .01); [box('lg', (x + a, y + .55 + c, .36), (.035, .035, .7), dk) for a in (-.43, .43) for c in (-.2, .2)]; bev(box('bk', (x, y - .24, .66), (.50, .03, .44), wood), .01); box('se', (x, y - .02, .45), (.46, .44, .04), wood); [box('cl', (x + a, y - .22, .22), (.03, .03, .44), dk) for a in (-.21, .21)]; box('pp', (x + .1, y + .5, .745), (.22, .3, .006), ck)
            dressed('st', cloth(f'c{k}', cols[(k * 5 + r) % 6]), (x, y, -.44), yaw=float(g.uniform(-6, 6)), arm=(10, 10), leg=2); k += 1
    ST['pm'] = cloth('prof', (.33, .17, .07), (.10, .09, .08)); ST['ck'] = ck; T = np.load(R_ + '/out/a67/tips.npy'); n = N['class']; T = np.concatenate([T, np.repeat(T[-1:], max(0, n + 2 - len(T)), 0)]); s = np.clip((1.42 - T[:, 1]) / .56, -.95, .95); ST['a'] = smooth(np.degrees(np.arccos(s)), 5); ca = np.radians(ST['a']); x = smooth(T[:, 0] - .2 - .56 * np.sin(ca), 13)
    e = 281; u = np.clip((np.arange(len(x)) - e) / 26, 0, 1); u = u * u * (3 - 2 * u); ST['x'] = x * (1 - u) + 2.05 * u; ST['a'] = ST['a'] * (1 - u) + 18 * u; ST['u'] = u; ST['T'] = T
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .87, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.5
    def light(kind, loc, rot, e, col, size=1., sy=None): d = bpy.data.lights.new('l', kind); d.energy = e; d.color = col; o = link(bpy.data.objects.new('l', d)); o.location = loc; o.rotation_euler = rot; (setattr(d, 'shape', 'RECTANGLE'), setattr(d, 'size', size), setattr(d, 'size_y', sy or size)) if kind == 'AREA' else setattr(d, 'angle', .02); return o
    light('SUN', (0, 0, 0), (math.radians(20), math.radians(-58), 0), 5.0, (1, .80, .52)); [light('AREA', (x, y, 3.5), (0, 0, 0), 60, (1, .93, .80), 1.6, .4) for x in (-2.2, 2.2) for y in (-2., -5.5)]; light('AREA', (0, -1.6, 3.4), (math.radians(35), 0, 0), 60, (1, .93, .8), 4, .4)
def class_frame(i):
    im = ST['im']; im.filepath = f'{R_}/out/a67/board/{i:04d}.jpg'; im.reload(); drop(ST.get('p')); drop(ST.get('c')); x, a, u = ST['x'][i], ST['a'][i], ST['u'][i]; wk = abs(ST['x'][min(i + 1, len(ST['x']) - 1)] - ST['x'][max(i - 1, 0)]) * 15
    ST['p'] = dressed('prof', ST['pm'], (x, -.34 - .25 * u, .02 * abs(math.sin(i * .35)) * min(1, wk)), yaw=180 * u, arm=(14, a) if u < .5 else (a, 14), leg=5 + 7 * min(1, wk) * abs(math.sin(i * .35))); T = ST['T'][i]; ST['c'] = box('cc', (T[0], -.10, T[1]), (.015, .07, .015), ST['ck']) if u == 0 and i > 5 else None
def class_cam(i): k = i / N['class']; k = k * k * (3 - 2 * k); return dict(eye=(.35 - .30 * k, -7.3 + 1.9 * k, 1.62 + .10 * k), tgt=(-.10 + .1 * k, 0, 1.38 + .05 * k), fov=33)
def asteroid():
    v, f = ico(7); v = v / np.linalg.norm(v, axis=1)[:, None]; g = np.random.default_rng(7); r = np.array([1 + .30 * mn.noise(p * 1.1 + Vector((3, 1, 7))) + .06 * mn.noise(p * 2.7) + .012 * mn.fractal(p * 6, .8, 2., 4) + .008 * mn.fractal(p * 26, .7, 2., 4) for p in map(Vector, v)])
    for _ in range(150):
        c = g.normal(size=3); c /= np.linalg.norm(c); a = min(.42, .035 * (1 + g.pareto(1.5))); d = np.arccos(np.clip(v @ c, -1, 1)) / a; r += a * np.where(d < 1, .30 * (d ** 2 - 1) + .07, .07 * np.exp(-(d - 1) * 3.2)) * (d < 3)
    P = v * r[:, None] * [1.22, .92, .86]; m, t, b = mat('rk', rough=.95, spec=.1); t.links.new(ramp(t, noise(t, 2.2, 10, .65, 'Position'), [(.3, (.13, .115, .10)), (.7, (.30, .27, .235))]), b.inputs['Base Color']); bump(t, b, noise(t, 30, 8, .7), .35, .02); ST['r'] = mesh('rock', P, f, m, True)
    s = g.normal(size=(2600, 3)); s /= np.linalg.norm(s, axis=1)[:, None]; sm = mat('star', (1, 1, 1), emit=2.4)[0]; points('stars', s * 400, .16 * np.minimum(3.2, .5 + .3 * g.pareto(1.6, 2600)), sm); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0
    for rot, e, c in (((math.radians(62), 0, math.radians(-48)), 9., (1, .95, .87)), ((math.radians(100), 0, math.radians(120)), .55, (.4, .6, 1))): d = bpy.data.lights.new('s', 'SUN'); d.energy = e; d.color = c; d.angle = .009; o = link(bpy.data.objects.new('s', d)); o.rotation_euler = rot
def rock_frame(i):
    o = ST['r']; o.animation_data_clear()
    for fr in (0, 2): a = (i + fr / 2 - .5) / 30; o.rotation_euler = (.3 + .10 * a, .2, .8 + .17 * a); o.keyframe_insert('rotation_euler', frame=i * 2 + fr)
def rock_cam(i): k = i / N['rock']; return dict(eye=(-.95 + .3 * k, -7.2 + 2.6 * k, .55 - .25 * k), tgt=(-.55 + .55 * k, 0, .05), fov=32, roll=4 - 6 * k)
SC = dict([('class', (classroom, class_frame, class_cam, .4)), ('rock', (asteroid, rock_frame, rock_cam, .4))])
if __name__ == '__main__':
    nm, which = sys.argv[1:3]; pct = int(sys.argv[3]); spp = int(sys.argv[4]); bpy.ops.wm.read_factory_settings(use_empty=True); sc, co = setup(pct, spp, bounces=4, exposure=0, blur=.5); r = sc.render; r.resolution_x, r.resolution_y = 1920, 1080; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96; sc.view_layers[0].use_pass_z = False
    bf, ff, cf, ev = SC[nm]; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = ev; bf(); out = f'out/a67/{nm}{"" if which == "all" else "_t"}'; os.makedirs(out, exist_ok=True)
    for i in (sorted(range(N[nm]), key=eval('lambda i: ' + os.environ.get('ORDER', 'i'))) if which == 'all' else map(int, which.split(','))):
        fn = f'{out}/{i:04d}.jpg'
        if which == 'all' and os.path.exists(fn): continue
        t0 = time.time(); co.animation_data_clear(); ff(i); [aim(co, cf(i + o), i * 2 + g) for g, o in ((0, -.5), (1, 0), (2, .5))]; sc.frame_set(i * 2 + 1); r.filepath = fn + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.jpg', fn); print(nm, i, round(time.time() - t0, 1), flush=True)
