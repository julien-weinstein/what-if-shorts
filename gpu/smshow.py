# Test views of smash.py: python smshow.py brick|wall OUT f0,f1,.. PCT SPP    (runs the simulation, then draws the frames)
import sys, os, time, math; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../blender']; import numpy as np
n, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); from smash import *; from dust import Air
R = Rock(); DF = .035      # share of the stone at a snapped joint that turns to powder
if n == 'brick': R.block([0, -.1075, 0], [.1025, .1075, .065], .0042, rho=1900., b=.0012); A = R.arrays(); S = Sim(A, floor=0.); S.shoot([-.03, 0, .034], 850., .0039, .030, .0095); dt = 1 / 30 / 250; T = 70; cam = ((-.32, -.42, .24), (.09, 0, .05), 40); s = .1; col = (.36, .085, .04)
else:      # concrete wall, 6 x 4 m, 30 cm thick, hit by the 3 m bullet
    R.block([0, -4, 0], [.3, 4, 5], .075, rho=2400., b=.0008); A = R.arrays(); S = Sim(A, floor=0.); S.shoot([-3, 0, 2.6], 850., .39, 3., 9500.); dt = 1 / 30 / 25; T = 90; cam = ((-9, -9, 4.2), (2., 0, 2.4), 50); s = 5.; col = (.42, .41, .39)
print('pieces', len(A['X']), 'glue', len(A['A']), 'dt', S.dt, flush=True); 
if n == 'brick': air = Air([-.10, -.24, 0], [.42, .24, .34], .0035); fine = 2.5e-3
else: air = Air([-6, -6.5, 0], [11, 6.5, 8.5], .1); fine = 2.5e-3 * 5
AA, BB = A['A'], A['B']; vol = wp.array((8 * (np.abs(A['V']).mean((1, 2))) ** 3).astype('f4'), dtype=wp.float32, device=S.d); per = .5 * (A['M'][AA] + A['M'][BB]) / 18 * DF; was = np.ones(len(AA), bool)
pend = np.zeros(len(AA)); size = np.abs(A['V']).mean((1, 2)); D0 = A['X'][BB] - A['X'][AA]
def breathe(dt, k=3):      # powder made in a crack stays there until the crack has opened
    global was, pend
    al = S.bd[8].numpy() > 0; new = was & ~al; was = al; pend[new] += per[new]; j = np.nonzero(pend > 0)[0]; x_ = S.x.numpy(); gap = np.linalg.norm(x_[BB[j]] - x_[AA[j]] - D0[j], axis=1) / size[AA[j]]; out_ = pend[j] * np.clip((gap - .6) / 5, 0, 1); pend[j] -= out_; src = np.bincount(AA[j], out_ / 2, len(x_)) + np.bincount(BB[j], out_ / 2, len(x_))
    for i in range(k): air.step(dt / k, S.x, S.v, vol, wp.array((src / k).astype('f4'), dtype=wp.float32, device=S.d), S.S)
want = [int(f) for f in fr.split(',')]; D = {}; t0 = time.time()
for f in range(max(want) + 1):
    if f:
        for q_ in range(2): S.run(dt / 2); breathe(dt / 2)
    if f in want: D[f] = (*S.state(), S.pb.copy(), air.den.numpy()); print(f, f'dust {air.mass():.3g} kg {time.time() - t0:.0f}s bullet {S.vb[0]:.0f} snapped {(D[f][2] == 0).mean():.2f}', flush=True)
import bpy; from bkit import *; from shview import steel
bpy.ops.wm.read_factory_settings(use_empty=True); sc, co = setup(int(pct), int(spp), bounces=5, blur=0); r = sc.render; r.resolution_x, r.resolution_y = 1920, 1080; co.data.sensor_fit = 'HORIZONTAL'; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sky(38, 200, .09)
def rock(name, col, sc_):
    m, t, b = mat(name, col, .9); a = noise(t, 2.2 / sc_, 12., .7); t.links.new(ramp(t, a, [(.3, tuple(np.array(col) * .62)), (.7, tuple(np.array(col) * 1.25))]), b.inputs['Base Color']); bump(t, b, noise(t, 30 / sc_, 12., .75), .8, .012 * sc_); return m
mo, mi = rock('out', col, s), rock('in', tuple(np.array(col) * 1.15 + .02), s * .6); g = rock('gr', (.20, .19, .18), s * 2); mesh('g', np.array([[-90, -90, 0], [90, -90, 0], [90, 90, 0], [-90, 90, 0]], float) * s, np.array([[0, 1, 2], [0, 2, 3]]), g); Rb, Lb = float(S.S.R), float(S.S.L); u = np.linspace(0, 1, 24); prof = [(Rb * math.sqrt(a * (2 - a)), -a * float(S.S.N)) for a in u] + [(Rb, -Lb), (0, -Lb)]; bl = lathe('bul', prof, mat('cu', (.62, .28, .12), .22, 1.)[0], 64); bl.rotation_euler = (0, math.pi / 2, 0); o = vo = None; bpy.utils.expose_bundled_modules(); import openvdb as vdb
vm = bpy.data.materials.new('dust'); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.clear(); ou = nt.nodes.new('ShaderNodeOutputMaterial'); pv = nt.nodes.new('ShaderNodeVolumePrincipled'); at_ = nt.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'density'; mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 3 / (2 * 2600 * 20e-6) * 2; nt.links.new(at_.outputs['Fac'], mu.inputs[0]); nt.links.new(mu.outputs[0], pv.inputs['Density']); pv.inputs['Density Attribute'].default_value = ''; pv.inputs['Color'].default_value = (*(np.clip(np.array(col) ** .35, 0, .95)), 1); pv.inputs['Anisotropy'].default_value = .35; nt.links.new(pv.outputs[0], ou.inputs['Volume'])      # 20 micron powder: how much light a kilogram blocks
sc.cycles.volume_bounces = 6; sc.cycles.volume_step_rate = 1.
def cloud(den, f):
    g = vdb.FloatGrid(); g.copyFromArray(den.astype('f4'), tolerance=1e-7); g.name = 'density'; g.transform = vdb.createLinearTransform(air.h); g.transform.postTranslate(tuple(air.lo + air.h / 2)); g.gridClass = vdb.GridClass.FOG_VOLUME; p = f'/tmp/d{f}.vdb'; vdb.write(p, grids=[g]); v = bpy.data.volumes.new('d'); v.filepath = p; v.materials.append(vm); return link(bpy.data.objects.new('d', v))
for f, (x, q, al, pb, den) in D.items():
    drop(o); drop(vo); vo = cloud(den, f); Q, c, sk = skin(A, x, q, al); me = bpy.data.meshes.new('r'); k = len(Q); me.vertices.add(4 * k); me.vertices.foreach_set('co', Q.astype('f4').ravel()); me.loops.add(4 * k); me.loops.foreach_set('vertex_index', np.arange(4 * k)); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(k) * 4); me.polygons.foreach_set('material_index', (~sk).astype('i4')); me.materials.append(mo); me.materials.append(mi); me.update(calc_edges=True); o = link(bpy.data.objects.new('r', me)); bl.location = pb; aim(co, dict(eye=cam[0], tgt=cam[1], fov=cam[2]), 1); sc.frame_set(1); r.filepath = f'{out}/{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', f, k, flush=True)
