# First look at the growing microwave.   TH=1 nice blender python blender/microwave.py S name   (S = oven width in metres)
import sys, math; sys.path[:0] = ['long/double-crash']; from dblender import *
S, name = float(sys.argv[1]), sys.argv[2]; bpy.ops.wm.read_factory_settings(use_empty=True); getattr(J, 'MATS', {}).clear(); sc, co = setup(50, 16, bounces=5, blur=0); r = sc.render; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; J.sky(40, 215, .10)
m, t, b = mat('fl', rough=.35); t.links.new(ramp(t, noise(t, 1.5, 6., .55), [(.3, (.42, .40, .37)), (.7, (.56, .54, .50))]), b.inputs['Base Color']); boxes('floor', [(0, 0, -.05)], [(900, 900, .1)], m)
W_, H_, D_ = S, S * .58, S * .72; sh = J.M_('shell', (.72, .73, .74), .28, metal=.6); dk = J.M_('dark', (.015, .016, .02), .15, coat=1.); inn = J.M_('inn', (.78, .77, .72), .4); th = S * .025; cw = W_ * .74; x0 = -W_ / 2
A = lambda n, c, s, mm, bv=0.: J.bx(n, c, s, mm, bv, 3)
A('back', (0, D_ / 2 - th / 2, H_ / 2), (W_, th, H_), sh); A('top', (0, 0, H_ - th / 2), (W_, D_, th), sh, th * .4); A('bot', (0, 0, th / 2), (W_, D_, th), sh, th * .4); A('L', (x0 + th / 2, 0, H_ / 2), (th, D_, H_), sh, th * .4); A('R', (x0 + cw + (W_ - cw) / 2, 0, H_ / 2), (W_ - cw, D_, H_ - 2 * th), sh)
for c, s in (((x0 + cw / 2, D_ / 2 - th * 1.2, H_ / 2), (cw, th * .3, H_ - 2 * th)), ((x0 + th * 1.2, 0, H_ / 2), (th * .3, D_ * .96, H_ - 2 * th)), ((x0 + cw - th * .2, 0, H_ / 2), (th * .3, D_ * .96, H_ - 2 * th)), ((x0 + cw / 2, 0, th * 1.2), (cw, D_ * .96, th * .3))): A('in', c, s, inn)
A('panel', (x0 + cw + (W_ - cw) / 2, -D_ / 2 - th * .3, H_ / 2), ((W_ - cw) * .94, th * .6, H_ * .97), dk, th * .3); px = x0 + cw + (W_ - cw) / 2; g_ = mat('dig', (.15, 1., .75), emit=5.)[0]; J.text3('6:00', S * .075, (px, -D_ / 2 - th * .7, H_ * .82), (math.pi / 2, 0, 0), g_)
btn = J.M_('btn', (.34, .35, .37), .5)
for i in range(12): A('b', (px + (i % 3 - 1) * S * .062, -D_ / 2 - th * .7, H_ * (.64 - .11 * (i // 3))), (S * .048, th * .3, H_ * .075), btn, th * .1)
A('start', (px, -D_ / 2 - th * .7, H_ * .16), (S * .17, th * .3, H_ * .09), J.M_('go', (.08, .55, .16), .4), th * .1)
R = min(cw, D_) * .43; cx = x0 + cw / 2; gl = mat('plate', (.75, .88, .92), rough=.05, spec=1., coat=1.)[0]; pl = lathe('plate', [(0, 0), (R * .9, 0), (R, R * .05), (R * 1.0, R * .07), (R * .88, R * .025), (0, R * .025)], gl, 96, (cx, 0, th * 1.6))
dr = [A('d%d' % i, c, s, dk, th * .3) for i, (c, s) in enumerate((((cw / 2, 0, H_ * .94), (cw, th, H_ * .10)), ((cw / 2, 0, H_ * .06), (cw, th, H_ * .10)), ((cw * .05, 0, H_ / 2), (cw * .10, th, H_ * .97)), ((cw * .95, 0, H_ / 2), (cw * .10, th, H_ * .97))))] + [A('hd', (cw * .93, -th * 1.6, H_ / 2), (th * .9, th * .9, H_ * .6), sh, th * .3)]
e = link(bpy.data.objects.new('hinge', None)); e.location = (x0, -D_ / 2 - th * .5, 0); e.rotation_euler = (0, 0, math.radians(-112))
for o in dr: o.parent = e
l = bpy.data.lights.new('l', 'AREA'); l.energy = 32 * S * S; l.size = S * .3; l.color = (1, .82, .55); lo = link(bpy.data.objects.new('l', l)); lo.location = (cx, 0, H_ - th * 2.2)
z0 = th * 1.6 + R * .03
if 5 < S < 12:
    for o in J.model('car'): o.location = (cx, 0, z0 + .72); o.rotation_euler = (0, 0, math.radians(62))
K.person(f'p', J.M_('jm', (.05, .30, .55), .7), yaw=150, arm=(22, 22)).location = (S * .62, -S * .62, 0)
aim(co, dict(eye=(S * .55, -S * 2.7, max(1.5, S * .55)), tgt=(-S * .02, 0, S * .30), fov=54), 1); co.data.clip_start = .02; sc.frame_set(1); r.filepath = f'out/mw/{name}.jpg'; bpy.ops.render.render(write_still=True)
