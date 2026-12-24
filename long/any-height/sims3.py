from sims2 import *; import sims2
def pair(name, T, spots, pose, bodies=()):   # people standing and talking
    S = Sim({p: (xyz, yaw) for p, (xyz, yaw) in spots.items()}); d = S.d
    def step(t):
        for p, (xyz, yaw) in spots.items(): ctl(S.m, d, p, pose(p, t)); S.upright(p, .9); S.hold(p, xyz[:2])
    S.run(T, step); print(name, [S.com(p).round(2) for p in spots]); S.save(name)
sw = lambda t, a, b, w=.5: min(1, max(0, (t - a) / w)) * min(1, max(0, (b - t) / w))
def s_talk():
    def pose(p, t):
        if p == 'm_': k = sw(t, 1, 3.4) + .8 * sw(t, 4, 5.5); return dict(STAND, sh_xL=-60 * k, sh_xR=-60 * k - 60 * k * abs(math.sin(2 * t)) * .5, elL=-50 * k, elR=-50 * k, neck=2 - 10 * k)
        k = sw(t, 7.2, 10.5, .6); return dict(STAND, sh_xL=-38, sh_xR=-38 - 30 * k, elL=-92, elR=-92 + 20 * k, sh_zL=0, neck=4 - 26 * k * (t > 8.6) + 6 * k) if 'sh_zL' in STAND else dict(STAND, sh_xL=-38, sh_xR=-38 - 30 * k, elL=-92, elR=-92 + 20 * k, neck=4 - 20 * sw(t, 8.2, 10, .5))
    pair('j_talk', 14, {'m_': ((-.62, 0, .012), -90), 'l_': ((.62, 0, .012), 90)}, pose)
def s_no():
    def pose(p, t):
        if p == 'm_': return dict(STAND, turn=32 * math.sin(2 * math.pi * .8 * (t - 2.5)) * sw(t, 2.5, 5.6, .25), neck=14 * sw(t, .5, 2.4, .4))
        return dict(STAND, turn=-40 * sw(t, 1, 9), sh_xL=-20, sh_xR=-20, elL=-70, elR=-70)
    pair('j_no', 9, {'m_': ((8.6, -4.6, .012), 180), 'l_': ((7.7, -4.3, .012), 180)}, pose)
def s_gbench():
    S = Sim({'l_': ((-.45, -.05, -.40), 180), 'g_': ((.42, -.05, -.40), 180)}, geoms=box((0, .12, .24), (1.9, .5, .48)) + box((0, .46, .85), (1.9, .10, .75))); m, d = S.m, S.d; pose = lambda t: dict(STAND, hip_xL=-92, hip_xR=-92, knL=88, knR=88, bend=4, sh_xL=-18 - 40 * sw(t, 3, 6), sh_xR=-18, elL=-40, elR=-40, turn=-38 * sw(t, 5.4, 9), neck=6)
    for p in ('l_', 'g_'):
        for k, v in pose(0).items(): d.qpos[m.joint(p + k).qposadr[0]] = math.radians(v)
        d.qpos[S.qa[p] + 2] = .62
    S.floppy('g_', .3) if S.floppy.__code__.co_argcount > 2 else S.floppy('g_')
    def step(t): ctl(m, d, 'l_', pose(max(0, t - 1.))); S.upright('l_', 1.); S.hold('l_', (-.45, 0.)); S.upright('g_', .75, lean=-.16); S.hold('g_', (.42, 0.), .5) if S.hold.__code__.co_argcount > 3 else S.hold('g_', (.42, 0.))
    S.run(11, step); print('gbench', S.com('l_').round(2), S.com('g_').round(2)); S.save('j_gbench')
if __name__ == '__main__':
    for n in sys.argv[1:]: globals()['s_' + n]()
