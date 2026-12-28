# Test views of smash.py: python smshow.py brick|wall OUT f0,f1,.. PCT SPP    (runs the simulation, then draws the frames)
import sys, os, time, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../blender']; import numpy as np
n, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); from smash import *
R = Rock()
if n == 'brick': R.block([0, -.1075, 0], [.1025, .1075, .065], .0042, rho=1900., b=.0012); A = R.arrays(); S = Sim(A, floor=0.); S.shoot([-.03, 0, .034], 850., .0039, .030, .0095); dt = 1 / 30 / 250; T = 70; cam = ((-.32, -.42, .24), (.09, 0, .05), 40); s = .1; col = (.42, .10, .05)
else:      # concrete wall, 6 x 4 m, 30 cm thick, hit by the 3 m bullet
    R.block([0, -4, 0], [.3, 4, 5], .075, rho=2400., b=.0008); A = R.arrays(); S = Sim(A, floor=0.); S.shoot([-3, 0, 2.6], 850., .39, 3., 9500.); dt = 1 / 30 / 25; T = 90; cam = ((-9, -9, 4.2), (2., 0, 2.4), 50); s = 5.; col = (.42, .41, .39)
print('pieces', len(A['X']), 'glue', len(A['A']), 'dt', S.dt, flush=True); want = [int(f) for f in fr.split(',')]; D = {}; t0 = time.time()
for f in range(max(want) + 1):
    if f: S.run(dt)
    if f in want: D[f] = (*S.state(), S.pb.copy()); print(f, f'{time.time() - t0:.0f}s bullet {S.vb[0]:.0f} snapped {(D[f][2] == 0).mean():.2f}', flush=True)
import bpy; from bkit import *; from shview import steel
bpy.ops.wm.read_factory_settings(use_empty=True); sc, co = setup(int(pct), int(spp), bounces=5, blur=0); r = sc.render; r.resolution_x, r.resolution_y = 1920, 1080; co.data.sensor_fit = 'HORIZONTAL'; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sky(38, 200, .09)
def rock(name, col, sc_):
    m, t, b = mat(name, col, .9); a = noise(t, 2.2 / sc_, 12., .7); t.links.new(ramp(t, a, [(.3, tuple(np.array(col) * .62)), (.7, tuple(np.array(col) * 1.25))]), b.inputs['Base Color']); bump(t, b, noise(t, 30 / sc_, 12., .75), .8, .012 * sc_); return m
mo, mi = rock('out', col, s), rock('in', tuple(np.array(col) * 1.15 + .02), s * .6); g = rock('gr', (.20, .19, .18), s * 2); mesh('g', np.array([[-90, -90, 0], [90, -90, 0], [90, 90, 0], [-90, 90, 0]], float) * s, np.array([[0, 1, 2], [0, 2, 3]]), g); Rb, Lb = float(S.S.R), float(S.S.L); u = np.linspace(0, 1, 24); prof = [(Rb * math.sqrt(a * (2 - a)), -a * float(S.S.N)) for a in u] + [(Rb, -Lb), (0, -Lb)]; bl = lathe('bul', prof, mat('cu', (.62, .28, .12), .22, 1.)[0], 64); bl.rotation_euler = (0, math.pi / 2, 0); o = None
for f, (x, q, al, pb) in D.items():
    drop(o); Q, c, sk = skin(A, x, q, al); me = bpy.data.meshes.new('r'); k = len(Q); me.vertices.add(4 * k); me.vertices.foreach_set('co', Q.astype('f4').ravel()); me.loops.add(4 * k); me.loops.foreach_set('vertex_index', np.arange(4 * k)); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(k) * 4); me.polygons.foreach_set('material_index', (~sk).astype('i4')); me.materials.append(mo); me.materials.append(mi); me.update(calc_edges=True); o = link(bpy.data.objects.new('r', me)); bl.location = pb; aim(co, dict(eye=cam[0], tgt=cam[1], fov=cam[2]), 1); sc.frame_set(1); r.filepath = f'{out}/{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', f, k, flush=True)
