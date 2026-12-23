# Blender test, step 1: rigid-body collapse of a 36-floor tower hit by a wall of water. Writes out/bl/sim.npz
# Run: /home/user/blender-env/bin/python blender/collapse_sim.py
# Units are metres. The wave comes from behind the tower (+y) toward the camera (-y) at 38 m/s, ~60 m deep at the tower.
import bpy, numpy as np, time, sys, os
FL, H, HW = 36, 3.8, 13.2; FPS, N = 30, 136; V, Y0, DEPTH = 38., 32., 58.
def tower():
    P = []   # centre, size, material (0 concrete, 1 glass, 2 steel)
    for f in range(FL):
        z = f * H
        for i in range(4):
            for j in range(4):
                x, y = (-1.5 + i) * 6.6, (-1.5 + j) * 6.6
                P.append((x, y, z + 1.72, .9, .9, 3.42, 0)); P.append((x, y, z + 3.62, 6.56, 6.56, .34, 0))
        for i in range(8):
            q = -HW + 1.65 + i * 3.3
            for s in (-1, 1): P.append((q, s * (HW - .12), z + 1.72, 3.2, .12, 3.40, 1)); P.append((s * (HW - .12), q, z + 1.72, .12, 3.0 if i in (0, 7) else 3.2, 3.40, 1))
    return np.array(P)
def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'out/bl/sim.npz'; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_end = N
    P = tower(); obs = []
    def box(c, s):
        x, y, z = np.array(s) / 2; v = [(a * x, b * y, e * z) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]
        m = bpy.data.meshes.new('b'); m.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = bpy.data.objects.new('b', m); o.location = c; sc.collection.objects.link(o); return o
    for p in P: obs.append(box(p[:3], p[3:6]))
    gr = box((0, 0, -5), (900, 900, 10)); bpy.context.view_layer.update()
    # the water: a wedge (sloped front) that pushes whatever it meets
    wm = bpy.data.meshes.new("w"); X = 60; pr = [(0, 0), (4, DEPTH * .5), (12, DEPTH * .8), (30, 0)]; v = [(s * X, a, b) for s in (-1, 1) for a, b in pr]; n = len(pr)
    wm.from_pydata(v, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); w = bpy.data.objects.new('w', wm); sc.collection.objects.link(w)
    for f in (1, N): w.location = (0, Y0 - V * (f - 1) / FPS, .05); w.keyframe_insert('location', frame=f)
    act = w.animation_data.action
    for fc in act.layers[0].strips[0].channelbags[0].fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.substeps_per_frame = 12; rw.solver_iterations = 12; rw.point_cache.frame_end = N
    def add(L, kind):
        bpy.ops.object.select_all(action='DESELECT')
        for o in L: o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]; bpy.ops.rigidbody.objects_add(type=kind)
    add(obs, 'ACTIVE'); add([gr, w], 'PASSIVE')
    for o, p in zip(obs, P):
        r = o.rigid_body; r.collision_shape = 'BOX'; r.mass = max(20, p[3] * p[4] * p[5] * 2400); r.friction = .7; r.restitution = .05; r.use_margin = True; r.collision_margin = .01; r.linear_damping = .06; r.angular_damping = .15; r.use_deactivation = True; r.use_start_deactivated = True
    gr.rigid_body.collision_shape = 'BOX'; w.rigid_body.collision_shape = 'CONVEX_HULL'; w.rigid_body.kinematic = True; w.rigid_body.friction = .4
    M = np.zeros((N, len(P), 3, 4), 'f4'); print('setup', round(time.time() - t0, 1), len(P), flush=True)
    for f in range(1, N + 1):
        sc.frame_set(f); M[f - 1] = [np.array(o.matrix_world)[:3] for o in obs]
        if f % 10 == 0: print(f, round(time.time() - t0, 1), 'moved', int((np.linalg.norm(M[f - 1, :, :, 3] - P[:, :3], axis=1) > .5).sum()), 'top z', round(float(M[f - 1, -60:, 2, 3].mean()), 1), flush=True)
    np.savez_compressed(out, M=M, P=P)
if __name__ == '__main__': main()
