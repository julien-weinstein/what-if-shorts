"""Thumbnail of long-form #18: the band plays on, full size in front; the city goes up behind it.   blender-env python gpu/lzthumb.py BACKDROP.jpg OUT.png PCT SPP 'eye' 'aim' FOV [zoom,x,y of the backdrop]"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import lzview as V, bpy, bmesh, numpy as np, cv2, math; from mathutils import Vector; import oxsets as OS, t2cview as C
back, out, pct, spp, eye, aim, fov = sys.argv[1:8]; zm, bx_, by_ = eval(sys.argv[8]) if len(sys.argv) > 8 else (1., .5, .5); out = os.path.abspath(out); sc, co = C.begin(int(pct), int(spp)); sc.use_nodes = False; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.render.film_transparent = True; sc.cycles.use_denoising = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.35, .5, .9, 1); b.inputs[1].default_value = .10; g, hot = V.stage((0, 0, 0), 1.)
for o in list(bpy.data.objects):      # only the outer stacks stay, so that the city can be seen between them
    if o.name.split('.')[0] in ('amps', 'gr', 'cn', 'rg'): m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.delete(m, geom=[v for v in m.verts if abs(v.co.x) < 8.7 or v.co.y > 6.1], context='VERTS'); m.to_mesh(o.data); m.free()
    if o.name.split('.')[0] in ('tr', 'lm', 'gong'): o.hide_render = True
for o in list(bpy.data.objects):      # the guitarist steps up next to the singer
    n = o.name.split('.')[0]
    if n in ('m0', 'hr0'): o.location.x += 4.9; o.location.y -= 2.4
    elif n in ('gb', 'nk', 'hd', 'pk') and np.mean([v.co.x for v in o.data.vertices]) < 0: o.location.x += 4.9; o.location.y -= 2.4
def lamp(p, q, col, e, r): d = bpy.data.lights.new('l', 'AREA'); d.energy = e; d.color = col; d.size = r; o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
lamp((0, 24, 14), (0, -6, 3), (1, .42, .10), 42000, 16); lamp((-9, -20, 10), (0, -6, 4), (1, .90, .78), 1500, 3); lamp((12, -16, 7), (2, -6, 4), (.50, .22, 1), 900, 4)      # the fire behind, a spotlight from the left, a violet one from the right
OS.look(co, eval(eye), eval(aim), float(fov)); sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = out; sc.frame_set(1); bpy.ops.render.render(write_still=True)
f = cv2.imread(out, -1).astype('f4') / 255; h, w_ = f.shape[:2]; B = cv2.imread(back); H, W = B.shape[:2]; ch, cw = int(H / zm), int(W / zm); y0, x0 = int((H - ch) * by_), int((W - cw) * bx_); B = cv2.resize(B[y0:y0 + ch, x0:x0 + cw], (w_, h), interpolation=cv2.INTER_CUBIC).astype('f4') / 255; a = f[..., 3:]; s = cv2.GaussianBlur(a[..., 0], (0, 0), w_ / 70)[..., None]; B = B ** 1.25 * .84 * (1 - .35 * s); r = B * (1 - a) + f[..., :3] * a
cv2.imwrite(out, (r * 255 + .5).clip(0, 255).astype('u1')); print('SAVED', w_, h)
