# Thumbnail pictures of #15.   python3 (blender) gpu/t2thumb.py PCT SPP NAME=set,day,moment,cam ...   -> out/tt/th/NAME.jpg
import sys, os; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0]
import t2shoot as T
def big(D, n, q, day, f, c, bx, by, R, u):      # the wreck with a giant fireball behind it (R m, at bx, by), u = its age
    import numpy as np, bpy, t2air as A, kview as KV; from tween import between
    s = dict(id=n, set=q, f0=f, rate=.15, n=1, a=c, b=c, o=dict(day=day), crash=1); D.set(q + day, s); e, g, fov = T.F.cam(s, 0.); D.w.frame(f, .15); D.lamps(None); ls = []
    for i in range(3): d = bpy.data.lights.new('glow', 'POINT'); d.color = (1., .45, .14); d.shadow_soft_size = 9.; d.energy = 1.6e5; o = bpy.data.objects.new('glow', d); D.sc.collection.objects.link(o); o.location = (bx * .1 + (i - 1) * 24, 26, 16); ls.append(o)
    D.T.camera(D.co, e, g, fov); D.sc.frame_set(3); L, z = D.blender('out/tt/th/' + n); k = R / 10; o = np.array([bx, by, 0.]); E, G = (np.array(e) - o) / k, (np.array(g) - o) / k; BM, DT = A.boom(25); L = L * np.float32([1.05, .95, .85])
    c_, a, _ = between(lambda j: T.lay(L, np.minimum(z / k, 1e6).astype('f4'), E, G, fov, f'{BM}/{j:04d}.npz', kap=.9, gain=1.3, sund=A.SUN, sun=(1.6, 1.1, .7), sky=(.30, .28, .30), alb=.2, L=16., aT=.2, aS=.5, e0=.03), u / DT, 130); L = T.merge(L, c_, a, None, 1.2)
    n_ = len(os.listdir('out/tt/gas' + q[1:])); fn = f'out/tt/gas{q[1:]}/{int(min(f, n_ - 1)):04d}.npz'; c_, a, cs = T.lay(L, np.minimum(z, 5e4), e, g, fov, fn, kap=.3, gain=1.7, sund=D.sund(), sun=(1.6, 1.15, .75), sky=(.24, .24, .28), L=9., aT=.2, aS=.5); L = T.merge(L, c_, a, cs); D.save(L, 'out/tt/th/' + n); [bpy.data.objects.remove(o) for o in ls]
if __name__ == '__main__':
    os.makedirs('out/tt/th', exist_ok=True); D = T.Draw(int(sys.argv[1]), int(sys.argv[2]))
    for a in sys.argv[3:]:
        n, r = a.split('=', 1); q, day, f, c, *b = r.split(';')
        if b: big(D, n, q, day, float(f), c, *[float(v) for v in b[0].split(',')])
        else: D.frame(dict(id=n, set=q, f0=float(f), rate=.15, n=1, a=c, b=c, o=dict(day=day), crash=1), 0, 'out/tt/th/' + n)
        print(n, flush=True)
