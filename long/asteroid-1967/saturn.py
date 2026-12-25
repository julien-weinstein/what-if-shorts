"""Saturn V (110.6 m; first stage 42 m x 10.1 m, second 25 m x 10.1 m, third 17.8 m x 6.6 m) and the thumbnail scene.   blender-env/bin/python long/asteroid-1967/saturn.py [pct] [spp]"""
import sets; from sets import *
def saturn():   # base at z = 0, as one mesh with a tone per face (0 white, 1 black, .5 metal)
    V, F, TN = [], [], []; n = 48
    def ring(prof, tn):
        z0 = len(V); a = np.arange(n) * 2 * np.pi / n
        for r, z in prof: V.extend(zip(r * np.cos(a), r * np.sin(a), [z] * n))
        for k in range(len(prof) - 1):
            for i in range(n): j = (i + 1) % n; o = z0 + k * n; F.append((o + i, o + j, o + n + j, o + n + i)); TN.append(tn(i / n, (prof[k][1] + prof[k + 1][1]) / 2))
    q = lambda f, k=4: int(f * k * 2) % 2
    ring([(5.4, 0), (5.05, 6), (5.05, 14), (5.05, 27), (5.05, 38), (5.05, 42)], lambda f, z: q(f) if z < 10 or 27 < z < 38 else 0)
    ring([(5.05, 42), (5.05, 48), (5.05, 61), (5.05, 67)], lambda f, z: 1. * (z < 48) * q(f) if z < 61 else 0)
    ring([(5.05, 67), (3.3, 73), (3.3, 77), (3.3, 86), (3.3, 87.5)], lambda f, z: q(f) if 73 < z < 77 else 0); ring([(3.3, 87.5), (1.95, 95.5)], lambda f, z: 0); ring([(1.95, 95.5), (1.95, 102.5)], lambda f, z: .5); ring([(1.95, 102.5), (.35, 105.5)], lambda f, z: 0); ring([(.33, 105.5), (.33, 109.5), (.0, 110.6)], lambda f, z: 0)
    m, t, b = mat('sat', rough=.42); t.links.new(ramp(t, tone(t), [(0, (.86, .86, .84)), (.5, (.45, .46, .48)), (1, (.02, .02, .025))]), b.inputs['Base Color']); o = mesh('saturn', V, F, m, False); attr(o, 'tone', TN, 'FLOAT', 'FACE'); L = [o]; w = flat('fin', (.8, .8, .78), .5)
    for k in range(4): a = math.pi / 4 + k * math.pi / 2; c, s_ = math.cos(a), math.sin(a); L.append(mesh('fin', [(c * r - s_ * d, s_ * r + c * d, z) for d in (-.2, .2) for r, z in ((5, 0), (9, -1), (8.6, 2.5), (5, 8))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], w))
    bell = flat('bell', (.08, .075, .07), .5, metal=.6); L += [lathe('f1', [(1.0, 0), (1.3, -2.), (1.8, -4.2), (1.75, -4.2), (.9, 0)], bell, 24, at=(x, y, 0)) for x, y in ((0, 0), (3.2, 0), (-3.2, 0), (0, 3.2), (0, -3.2))]
    return L
def flame(L=95.):
    out = []
    for r, l, col, e in ((4.4, L * .55, (1., .93, .72), 30), (6.4, L, (1., .42, .08), 7)): m, t, b = mat('fl', col, emit=e); out.append(lathe('fl', [(r * .8, -4), (r, -14), (r * .82, -l * .5), (r * .4, -l * .85), (0, -l - 4)], m, 32)); out[-1].visible_shadow = False
    return out
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sc, co = setup(int(sys.argv[1]), int(sys.argv[2]), bounces=4, blur=0); r = sc.render; r.resolution_x, r.resolution_y = 1920, 1080; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'PNG'; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .75
    asteroid(); R = ST['r']; R.scale = (215, 215, 215); R.location = (-70, 420, 200); R.rotation_euler = (.3, .2, 1.15); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('stars')]
    for o in bpy.data.objects:   # sun from the front left, warm light from the flame
        if o.type == 'LIGHT' and o.data.energy > 1: o.rotation_euler = (math.radians(62), 0, math.radians(-58)); o.data.energy = 8.5; o.data.color = (1, .86, .68)
    w = sc.world; t = w.node_tree; tc = nd(t, 'ShaderNodeTexCoord'); sp = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'], sp.inputs[0]); t.links.new(ramp(t, sp.outputs[2], [(0, (.30, .66, .88)), (.10, (.12, .42, .72)), (.24, (.03, .14, .38)), (.45, (.006, .03, .12))]), t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = .75
    e = link(bpy.data.objects.new('rk', None)); P = np.array([118, 0, 20.]); [setattr(o, 'parent', e) for o in saturn() + flame()]; e.location = P; e.rotation_euler = (0, math.radians(-24), 0); e.scale = (.62,) * 3
    ax = np.array([math.sin(math.radians(-24)), 0, math.cos(math.radians(-24))]); g = np.random.default_rng(2); n = 1500; s = g.random(n) ** .8; sm = mat('smoke', (.93, .90, .87), 1.)[0]; sm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0
    C = P - ax * (44 + 120 * s)[:, None] + g.normal(size=(n, 3)) * (1.5 + 15 * s)[:, None]; points('smoke', C, 2 + 9 * s * g.uniform(.6, 1.3, n), sm); d = bpy.data.lights.new('f', 'POINT'); d.energy = 1.2e6; d.color = (1, .5, .18); d.shadow_soft_size = 6; o = link(bpy.data.objects.new('f', d)); o.location = P - ax * 40 + [0, -14, 0]
    aim(co, dict(eye=(20, -330, 40), tgt=(22, 0, 58), fov=33), 1); sc.frame_set(1); r.filepath = R_ + '/out/a67/thumb.png'; bpy.ops.render.render(write_still=True)
