from js import *
HOUSE = box((13.8, 0, 2.5), (7.2, 9, 5.0))
def s_t1(): jump('j_t1', 1.0, at=(-1.5, 0, 0))
def s_t2(): jump('j_t2', 2.0, at=(-1.5, 0, 0))
def s_t3s(): jump('j_t3s', 3.0, land='stiff', after=3.2)
def s_t3b(): jump('j_t3b', 3.0)
def s_ceil():   # kitchen: he only wants the cereal; the ceiling is at 2.62 m
    cup = box((.55, .62, 1.95), (1.5, .32, .03)) + box((0, 0, 2.70), (6, 6, .16)); jump('j_ceil', 1.3, geoms=cup + box((0, .95, 1.3), (6, .3, 2.6)), bodies='<body name="cereal|cereal" pos=".22 .60 2.115"><freejoint/><geom type="box" size=".095 .035 .145" mass=".4"/></body>', land='stiff', exact=False, after=3.0, fly=dict(FLY, sh_xL=-150, sh_xR=-150))
def onto(name, h, **k):   # aim: try takeoff speeds until he steps onto the ledge at the very top of the jump
    lo, hi = k.pop('F'); good = []
    for f in np.linspace(lo, hi, 9):
        try: S, st = jump(name, h, fwd=f, save=False, quiet=True, exact=True, **{**k, 'after': .4})
        except AssertionError: continue
        ok = st['tl'] and st['ta'] and st['tl'] > st['ta'] and S.d.xpos[S.m.body('m_head').id][2] > k['stop_z'] + .6
        if ok: good.append(f)
    assert good, name; f = good[len(good) // 2]; print(name, 'works for', [round(x, 2) for x in good]); return jump(name, h, fwd=f, **k)
def s_roof(): onto('j_roof', 5.12, F=(1.4, 2.6), at=(8.5, 0, .13), yaw=-90, geoms=HOUSE + box((8.3, 0, .06), (3.6, 60, .14)), stop_z=5.0, after=2.2, t0=1.2)
def s_bus(): jump('j_bus', 3.02, at=(0, 0, 0), yaw=90, fwd=2.6, geoms=box((-3.4, 0, 1.45), (2.5, 11.3, 2.9)), stop_z=2.9, after=2)
def s_over(): jump('j_over', 5.2, at=(2.6, 0, 0), yaw=90, fwd=4.2, geoms=box((-1.2, 0, 1.45), (2.5, 11.3, 2.9)), after=1.8, t0=.9)
def s_sign(): jump('j_sign', 9.05, at=(0, 0, 0), yaw=0, fwd=1.6, geoms=box((0, 3.4, 8.95), (9, 1.8, .1)), stop_z=9.0, after=2)
def s_church(): onto('j_church', 26.25, F=(.9, 1.5), at=(0, 0, 0), yaw=0, geoms=box((0, 4.2, 25.8), (2.6, 2.6, .4)), stop_z=26., after=2.4)
def s_five(): onto('j_five', 15.2, F=(1.4, 2.4), at=(0, 0, 0), yaw=0, geoms=box((0, 8.6, 7.5), (14, 11, 15.)), stop_z=15., after=2)
def s_hoop():
    R_, z = .23, 3.05; rim = ''.join(f'<geom type="capsule" fromto="{R_*math.cos(a):.3f} {1.12+R_*math.sin(a):.3f} {z} {R_*math.cos(a+.42):.3f} {1.12+R_*math.sin(a+.42):.3f} {z}" size=".010"/>' for a in np.arange(0, 6.28, .4)); g = rim + box((0, 1.53, 3.45), (1.8, .04, 1.05))
    def ex(S):
        m, d = S.m, S.d; b = m.body('ball|bball').id; q = m.jnt_qposadr[m.body_jntadr[b]]; v = m.jnt_dofadr[m.body_jntadr[b]]; rel = [False]
        def f(t, st):
            c = (d.xpos[m.body('m_foreL').id] + d.xmat[m.body('m_foreL').id].reshape(3, 3) @ np.array([.01, .02, -.34]) + d.xpos[m.body('m_foreR').id] + d.xmat[m.body('m_foreR').id].reshape(3, 3) @ np.array([-.01, .02, -.34])) / 2
            if not rel[0]:
                p0 = d.qpos[q:q + 3].copy(); d.qpos[q:q + 3] = c + [0, 0, .06]; d.qvel[v:v + 6] = 0
                if st['ta'] and t > st['ta'] + .02: rel[0] = True; g_ = np.array([0, 1.12, 3.35]) - d.qpos[q:q + 3]; tt = .30; d.qvel[v:v + 3] = [g_[0] / tt, g_[1] / tt, g_[2] / tt + 4.9 * tt]
        return f
    hands = dict(FLY, sh_xL=-150, sh_xR=-150, sh_yL=4, sh_yR=4, elL=-20, elR=-20); jump('j_hoop', 2.75, at=(0, .25, 0), geoms=g, bodies='<body name="ball|bball" pos="0 .5 1.3"><freejoint/><geom type="sphere" size=".12" mass=".6" solref="-9000 -12"/></body>', fly=hands, floaty=dict(hands, hip_xL=-30, hip_xR=-30, knL=50, knR=50), extra=ex, excl=''.join(f'<exclude body1="ball|bball" body2="m_{k}"/>' for k in P), after=2.2)
def s_homer(): jump('j_homer', 24., at=(0, 0, 0), yaw=180, after=2.0, fly=FLY, floaty=dict(FLOAT, sh_xL=-170, sh_yL=0, elL=-5), land='bend')
def s_cold(): jump('j_cold', 300., at=(0, 0, 0), after=.2, wind=(1.5, 0, 0), land='stiff', T=16)
XY = [-15., -31.]
def s_go():   # the rescue: roof edge at y=-18, z=233; 22 km/h wind along +x. First a free flight to see where the wind takes him, then the real thing from the corrected spot.
    TW = box((0, 0, 116.5), (36, 36, 233)); fw = 3.6
    S, st = jump('x', 236., fwd=fw, wind=(6, 0, 0), save=False, exact=True, T=10, t0=1.5, quiet=True); C = np.array(S.C['m_']); f = 120; up = C[:, 2] - C[60, 2]; i0 = np.argmax(up > 233.15); i1 = len(up) - np.argmax(up[::-1] > 233.05) - 1; ta = up.argmax()
    y0 = -18.45 - C[i0, 1]; x0 = -C[ta, 0]; print('drift', C[ta, 0], 'crosses edge by', C[i1, 1] - C[i0, 1], 'start', x0, y0); np.save('/home/user/what-if-shorts/out/nf/go_xy.npy', [x0, y0])
    jump('j_go', 236., at=(x0, y0, 0), fwd=fw, wind=(6, 0, 0), geoms=TW, stop_z=233., after=3.4, t0=1.5)
def s_low(): jump('j_low', 229.5, at=(-14.5, -29, 0), fwd=1.8, wind=(6, 0, 0), geoms=box((0, 0, 116.5), (36, 36, 233)), T=11, exact=True, t0=1.0)
if __name__ == '__main__':
    for n in sys.argv[1:]: t = time.time(); globals()['s_' + n](); print(n, 'took', round(time.time() - t, 1), flush=True)
