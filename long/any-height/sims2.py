from js import *; import re
HOLDF = {}
def bagforce(S, p, cx, cy, half, top, k, c, vent=.22):   # air bag / net: pushes every body part up in proportion to how deep it has sunk; the air escapes, so little bounce
    m, d = S.m, S.d
    for i, b in enumerate(S.bid):
        if b not in S.part[p]: continue
        x = d.geom_xpos[S.cb[i]]; dep = top - (x[2] - S.cr[i])
        if dep > 0 and abs(x[0] - cx) < half and abs(x[1] - cy) < half:
            v = np.zeros(6); mj.mj_objectVelocity(m, d, mj.mjtObj.mjOBJ_BODY, b, v, 0); vz = v[5]; mi = m.geom_bodyid[S.cb[i]] == b and m.body_mass[b] / max(1, (S.bid == b).sum()); f = k * dep - c * vz; f = f if vz < 0 else k * dep * vent + 9.81 * .55 * 0 - 2.5 * vz + (9.81 * min(1, dep / .5) * .8); d.xfrc_applied[b, 2] += mi * max(0, f); d.xfrc_applied[b, :2] -= mi * 1.6 * v[3:5]
def s_g8():
    S = Sim({'g_': ((0, 0, 8.0), 0)}, ts=.001); S.floppy('g_'); a = S.dof['g_']; S.d.qvel[a + 3:a + 6] = (.55, .25, .1); S.d.qpos[S.qa['g_'] + 2] += .3; hold = [True]
    def step(t):
        if t < 1.2: S.d.qvel[:] = 0; S.d.qfrc_applied[:] = S.d.qfrc_bias
        elif hold[0]: hold[0] = False; S.d.qfrc_applied[:] = 0; S.d.qvel[a + 3:a + 6] = (.5, .3, .1)
    S.run(5.2, step); C = np.array(S.C['g_']); V = np.array(S.V['g_']); print('g8 max speed km/h', (np.abs(V[:, 2]).max() * 3.6).round(1), 'end', C[-1].round(2)); S.save('j_g8')
BAG = dict(half=7., top=5.)
def bagjump(name, H, k):
    def hook(S, t, st): bagforce(S, 'm_', 0, 0, BAG['half'], BAG['top'], k, 1.2)
    lie = dict(FLOAT, sh_yL=-80, sh_yR=-80, hip_xL=-40, hip_xR=-40, knL=30, knR=30, neck=-20); f = 13. / (2 * math.sqrt(2 * H / G)) * 1.10; S, st = jump(name, H, at=(0, -13., 0), fwd=f, lean=-1.35, land=lie, hook=hook, T=1 + 2 * math.sqrt(2 * H / G) + 4.0, t0=1.); C = np.array(S.C['m_']); V = np.array(S.V['m_']); i = C[:, 2].argmax(); j = i + C[i:, 2].argmin(); print(name, 'lowest z', C[j].round(2), 'at', j / 120, 'peak g', (np.gradient(V[i:, 2]) * 120 / 9.81).max().round(1), 'end', C[-1].round(2))
def s_bag30(): bagjump('j_bag30', 30., 38.)
def s_bag60(): bagjump('j_bag60', 60., 50.)
def s_strap():
    def ex(S):
        S.floppy('g_'); m, d = S.m, S.d; S.power('m_', 1.6); on = [True]
        def f(t, st):
            if on[0] and S.vel('m_')[2] > 6.5: on[0] = False; d.eq_active[:] = 0; print('straps break at', round(t, 4), 'gary v', S.vel('g_').round(1))
        return f
    eq = ''.join(f'<connect body1="m_{b}" body2="g_{b}" anchor="{x} -.20 {z}" solref=".006 1"/>' for b in ('chest', 'pelvis') for x in (-.12, .12) for z in ((.25,) if b == 'chest' else (0.,)))
    jump('j_strap', 50., others={'g_': ((0, -.40, .20), 0)}, eq=eq, extra=ex, T=6.2, exact=False, t0=1.6, excl=''.join(f'<exclude body1="m_{a}" body2="g_{b}"/>' for a in P for b in P))
def s_drop(W=4.2):
    chk = np.array([0., 0.]); 
    for k in range(2):
        bod = '' if k == 0 else f'<body name="cheque|cheque" pos="{chk[0]:.3f} {chk[1]:.3f} 1.12"><freejoint/><geom type="box" size="1.9 .03 .85" mass="9"/><geom type="box" pos="-1.2 .25 -.35" size=".03 .30 .75" euler="18 0 0" mass="2"/><geom type="box" pos="1.2 .25 -.35" size=".03 .30 .75" euler="18 0 0" mass="2"/></body>'
        S = Sim({'g_': ((0, -1.2, 299.0), 20)}, bodies=bod, ts=.001, wind=(W, 0, 0)); S.floppy('g_'); a = S.dof['g_']; S.d.qvel[a + 3:a + 6] = (.35, .1, .2); mj.mj_forward(S.m, S.d); hit = [None]
        def step(t):
            bagforce(S, 'g_', 0, 0, BAG['half'], BAG['top'], 38., 1.2)
            if hit[0] is None and S.com('g_')[2] < 1.7: hit[0] = (t, S.com('g_'), S.vel('g_'))
        S.run(14.2, step); chk = hit[0][1][:2] + np.array([0, .12]); print('drop: hits', hit[0][0], hit[0][1].round(1), 'km/h', (hit[0][2] * 3.6).round(), 'end', S.com('g_').round(1), flush=True)
    S.save('j_drop', hit=hit[0][0], cheque=chk)
def s_net():   # Luke Aikins: at terminal speed, onto his back, into a net 60 m up here (his was ~20 storeys up, 30 x 30 m)
    S = Sim({'m_': ((0, 0, 60 + 260.), 0)}, ts=.002); m, d = S.m, S.d; q = S.qa['m_']; d.qpos[q + 3:q + 7] = (math.cos(.72), -math.sin(.72), 0, 0); d.qvel[S.dof['m_'] + 2] = -50; arch = dict(FLOAT, sh_yL=-95, sh_yR=-95, sh_xL=-10, sh_xR=-10, elL=-70, elR=-70, hip_xL=8, hip_xR=8, hip_yL=-18, hip_yR=-18, knL=50, knR=50, bend=-14, neck=-25)
    def step(t):
        z = S.com('m_')[2]; flip = z < 60 + 95; ctl(m, d, 'm_', mixp(arch, dict(FLOAT, hip_xL=-50, hip_xR=-50, sh_yL=-70, sh_yR=-70, neck=20), (155 - z) / 60)); S.upright('m_', .9 if z > 61 else .15, lean=1.5 if not flip else -1.45); bagforce(S, 'm_', 0, 0, 15, 60., 7.5, .35, vent=.45)
    S.run(12., step); C = np.array(S.C['m_']); V = np.array(S.V['m_']); print('net: speed at net km/h', V[np.argmax(C[:, 2] < 60)][2] * 3.6, 'lowest', C[:, 2].min().round(1), 'peak g', (np.gradient(V[:, 2]) * 120 / 9.81).max().round(1), 't', np.argmax(C[:, 2] < 60) / 120, 'end', C[-1].round(1)); S.save('j_net', hit=np.argmax(C[:, 2] < 60) / 120)
def s_steps():   # twenty steps to the left
    L = 15.; V = 1.5; yaw = 90; S = Sim({'m_': ((0, 0, .012), yaw)}, bodies='<body name="dolly" mocap="true" pos="0 0 .99"/>', eq='<weld name="lead" body1="dolly" body2="m_pelvis" relpose="0 0 0 1 0 0 0" solref=".03 1"/>'); d = S.d; a = math.radians(yaw) / 2; d.mocap_quat[0] = (math.cos(a), 0, 0, math.sin(a))
    def step(t): x = min(L, V * max(0, t - .4)); ph = x / 1.5; d.mocap_pos[0] = (-x, 0, .985 + .012 * math.cos(4 * math.pi * ph)); k = min(1, max(0, t - .4) * 3) * min(1, max(0, (L - x) * 3)); ctl(S.m, d, 'm_', mixp(STAND, gait(ph), k))
    S.run(L / V + 2, step); S.save('j_steps')
def cradle(name, T, rope=False, t_snap=2.0, t_clip=None, t_snap2=None, hero=False):
    X, Y, Z = 0., -18.72, 210.; bar = lambda c, s: f'<geom type="box" pos="{R3(c)}" size="{s[0]/2} {s[1]/2} {s[2]/2}" mass="{4 + 40*s[0]*s[1]*s[2]:.2f}"/>'
    pl = f'<body name="cradle|cradle" pos="{X} {Y} {Z}"><freejoint/>' + bar((0, 0, 0), (3.6, .8, .08)) + ''.join(bar((0, sy * .38, z), (3.6, .04, .04)) for sy in (-1, 1) for z in (.55, 1.05)) + ''.join(bar((sx * 1.78, 0, .55), (.05, .8, 1.1)) for sx in (-1, 1)) + ''.join(f'<site name="s{i}" pos="{sx*1.7} 0 1.1"/>' for i, sx in enumerate((-1, 1))) + '</body>'
    geo = box((0, 0, 116.5), (36, 36, 233)) + box((0, 0, 233.55), (35.2, 35.2, .0001)) + ''.join(f'<site name="d{i}" pos="{X+sx*1.7} {Y} 234.6"/>' for i, sx in enumerate((-1, 1))); L0 = 234.6 - Z - 1.1
    ten = '<tendon>' + ''.join(f'<spatial name="c{i}" range="0 {L0}" solreflimit=".02 1" damping="6"><site site="d{i}"/><site site="s{i}"/></spatial>' for i in (0, 1)) + (f'<spatial name="life" range="0 1000" solreflimit=".05 1" damping="60"><site site="ra"/><site site="leo"/></spatial>' if rope else '') + '</tendon>'; bod = pl; N = 30; seg = .88
    if rope:
        x0, y0 = X - 1.7, -18.35; z0 = 233.3; r = ''; 
        for i in range(N):
            sx = 1 if i % 2 == 0 else -1; pos = f'{x0} {y0} {z0}' if i == 0 else f'{-sx*seg*.92:.3f} 0 -.02'; pos = pos if i else pos; r += f'<body name="r{i}" pos="{pos}"><joint type="ball" damping=".02"/><geom type="capsule" fromto="0 0 0 {sx*seg*.92:.3f} 0 -.02" size=".011" mass="{.16 if i < N - 1 else 1.6}" contype="0" conaffinity="0"/>'
        bod += r + '</body>' * N
    ppl = {'l_': ((X + .9, Y, Z + .06), 180)}; 
    if hero: ppl['m_'] = ((X - .35, -17.75, 233.02), 180)
    x = world  # keep
    S = Sim.__new__(Sim); B = A = Cx = ''
    eq = ''.join(f'<connect name="h{k}" body1="l_fore{k}" body2="cradle|cradle" anchor="{.0} .02 -.30" solref=".02 1" active="false"/>' for k in 'LR') + (''.join(f'<connect name="clip{i}" body1="r{i}" body2="l_chest" anchor="0 0 0" solref=".25 1" active="false"/>' for i in range(N)) if rope else '')
    import js; W0 = js.world; js.world = lambda b, a='', extra='', opt='', ts=.002, floor=True: W0(re.sub(r'(<body name="l_chest"[^>]*>)', r'\1<site name="leo" pos="0 .02 .30"/>', b) + (f'<site name="ra" pos="{X - 1.7} -18.35 233.3"/>' if rope else ''), a, extra + ten, opt, ts, floor)
    try: S.__init__(ppl, geo, bod, eq, wind=(7, 0, 0), ts=.002, floor=True, excl=''.join(f'<exclude body1="l_fore{k}" body2="cradle|cradle"/>' for k in 'LR'))
    finally: js.world = W0
    m, d = S.m, S.d; cb = m.body('cradle|cradle').id; on = [False]; st = dict(s1=False, s2=False, clip=False)
    def grab():   # both hands take the top rail
        mj.mj_forward(m, d)
        for k in 'LR':
            i = m.equality('h' + k).id; b = m.body('l_fore' + k).id; w = d.xpos[b] + d.xmat[b].reshape(3, 3) @ np.array([0, .02, -.30]); loc = d.xmat[cb].reshape(3, 3).T @ (w - d.xpos[cb]); m.eq_data[i, 3:6] = [loc[0], -.38, 1.05]; d.eq_active[i] = 1
    def step(t):
        w = .5 + .5 * math.sin(t * 1.1); calm = dict(STAND, sh_xL=-55, sh_xR=-55, elL=-30, elR=-30); hang = dict(STAND, sh_xL=-150, sh_xR=-150, elL=-25, elR=-25, hip_xL=-20 - 25 * math.sin(3 * t), hip_xR=-20 + 25 * math.sin(3 * t), knL=30, knR=30, neck=-25)
        if not on[0] and t > .15: grab(); on[0] = True
        if t < t_snap: ctl(m, d, 'l_', calm); S.upright('l_', 1.2); S.hold('l_', d.xpos[cb][:2] + [.9, 0]); 
        else: ctl(m, d, 'l_', hang)
        if t < 1.: d.qvel[m.jnt_dofadr[m.body_jntadr[cb]]:][:6] *= .98
        if t >= t_snap and not st['s1']: st['s1'] = True; m.tendon_range[0, 1] = 1e3
        if hero: ctl(m, d, 'm_', dict(READY, hip_xL=-50, hip_xR=-50, knL=60, knR=60, bend=38, neck=15, sh_xL=-60, sh_xR=-50)); S.upright('m_', 1.5, lean=.5); S.hold('m_', (X - .35, -17.72))
        if rope:
            if st['s2'] and t > t_snap2 + 4: q_ = m.tendon('life').id; m.tendon_range[q_, 1] = max(1.0, m.tendon_range[q_, 1] - 1.15 * m.opt.timestep)
            if t < 1.2: 
                for i in range(N):
                    b = m.body(f'r{i}').id; q = m.jnt_dofadr[m.body_jntadr[b]]; d.qvel[q:q + 3] = 0; d.xfrc_applied[b, 2] = m.body_mass[b] * 9.81
            if t_clip and t > t_clip and not st['clip']:
                ch = d.xpos[m.body('l_chest').id]; z = [np.linalg.norm(d.xpos[m.body(f'r{i}').id] - ch - [0, 0, .3]) for i in range(N)]; i = int(np.argmin(z)); st['clip'] = i; e = m.equality(f'clip{i}').id; m.eq_data[e, :3] = 0; m.eq_data[e, 3:6] = (0, .0, .32); d.eq_active[e] = 1; print('clip link', i, 'dist', round(z[i], 2))
            if t_snap2 and t > t_snap2 and not st['s2']: st['s2'] = True; m.tendon_range[1, 1] = 1e3; d.eq_active[m.equality('hL').id] = 0; d.eq_active[m.equality('hR').id] = 0; m.tendon_range[m.tendon('life').id, 1] = np.linalg.norm(d.site('leo').xpos - d.site('ra').xpos) + .5; d.eq_active[:] = 0
    S.run(T, step); C = np.array(S.C['l_']); print(name, 'leo z', C[::120, 2].round(1), 'leo x', C[::120, 0].round(1), 'cradle z', np.array(S.r.X)[::120, cb, 2].round(1)); S.save(name, N=N, t_snap=t_snap, t_clip=t_clip or -1, t_snap2=t_snap2 or -1)
def s_cr1(): cradle('j_cr1', 11., t_snap=3.0)
def s_cr2(): cradle('j_cr2', 36., rope=True, t_snap=.5, t_clip=7.5, t_snap2=11.0, hero=True)
def s_sit():
    S = Sim({'m_': ((-.42, -17.95, 232.62), 180), 'l_': ((.42, -17.95, 232.62), 180)}, geoms=box((0, 0, 116.5), (36, 36, 233))); m, d = S.m, S.d
    pose = lambda p, t: dict(STAND, hip_xL=-86, hip_xR=-86, knL=84 + 7 * math.sin(1.7 * t + (p == 'l_')), knR=84 + 7 * math.sin(1.7 * t + 2 + (p == 'l_')), bend=8, sh_yL=-16, sh_yR=-16, sh_xL=22, sh_xR=22, elL=-6, elR=-6, neck=(24 * min(1, max(0, (t - 5) / 1.2)) if p == 'l_' else 6), turn=(0 if t < 3 else (-46 if p == 'm_' else (46 if t > 7.2 else 0))))
    for p in ('m_', 'l_'):
        for k, v in pose(p, 0).items():
            d.qpos[m.joint(p + k).qposadr[0]] = math.radians(v)
    def step(t):
        for p in ('m_', 'l_'): ctl(m, d, p, pose(p, max(0, t - 1.5))); S.upright(p, 1.1, lean=-.05); S.hold(p, (-.42 if p == 'm_' else .42, -17.78), 1.)
    S.run(16, step); print('sit', S.com('m_').round(2), S.com('l_').round(2)); S.save('j_sit')
def s_bench():
    S = Sim({'m_': ((0, -.05, -.40), 180)}, geoms=box((0, .12, .24), (1.8, .5, .48))); m, d = S.m, S.d; pose = lambda t: dict(STAND, hip_xL=-92, hip_xR=-92, knL=88, knR=88, bend=36, sh_xL=-30, sh_xR=-30, elL=-78, elR=-78, neck=28 - 44 * min(1, max(0, (t - 4) / 1.5)))
    for k, v in pose(0).items(): d.qpos[m.joint('m_' + k).qposadr[0]] = math.radians(v)
    d.qpos[S.qa['m_'] + 2] = .62
    def step(t): ctl(m, d, 'm_', pose(max(0, t - 1.5))); S.upright('m_', 1., lean=.1); S.hold('m_', (0, .0))
    S.run(12, step); print('bench', S.com('m_').round(2)); S.save('j_bench')
def s_jet():
    S = Sim({'m_': ((0, 0, .012), 0)}); m, d = S.m, S.d; c = m.body('m_chest').id
    def step(t):
        z, v = S.com('m_')[2], S.vel('m_'); tgt = 1 + 5.5 * max(0, t - 1.) if t < 8 else 60; th = 75 * 9.81 * (1 + np.clip(.5 * (min(5.5, 2 * max(0, t - 1)) - v[2]), -.6, 1.2)) if t > 1 else 0; d.xfrc_applied[c, 2] += th; S.upright('m_', .9, lean=.10 * math.sin(1.7 * t)); ctl(m, d, 'm_', dict(STAND, sh_yL=-24, sh_yR=-24, elL=-70, elR=-70, hip_xL=-10 + 8 * math.sin(3 * t), hip_xR=-10 - 8 * math.sin(3 * t), knL=22, knR=22) if t > 1 else STAND); 
        if t < 1: S.hold('m_', (0, 0))
    S.run(9, step); print('jet', S.com('m_').round(2)); S.save('j_jet')
def s_water():
    S = Sim({'m_': ((0, 0, 57.8), 0)}, floor=False, geoms='<geom type="plane" pos="0 0 -8" size="40 40 1"/>', ts=.001); m, d = S.m, S.d; hit = [None]
    def step(t):
        ctl(m, d, 'm_', dict(STAND, sh_yL=-10, sh_yR=-10, anL=25, anR=25)); S.upright('m_', .8 if S.com('m_')[2] > 0 else .3, lean=-.05)
        if hit[0] is None and S.feet('m_') < 0: hit[0] = (t, S.vel('m_')[2] * 3.6)
        for i, b in enumerate(S.bid):
            if d.geom_xpos[S.cb[i]][2] < 0: v = np.zeros(6); mj.mj_objectVelocity(m, d, mj.mjtObj.mjOBJ_BODY, b, v, 0); vv = v[3:]; f = -.5 * 550 * 2 * S.cr[i] * (S.cl[i] + .1) * np.linalg.norm(vv) * vv * .55; lim = m.body_mass[b] * np.linalg.norm(vv) / .012; nf = np.linalg.norm(f); f *= min(1, lim / (nf + 1e-9)); d.xfrc_applied[b, :3] += f + [0, 0, m.body_mass[b] * 10.0]
    S.run(8, step); print('water hit', hit[0], 'end', S.com('m_').round(2)); S.save('j_water', hit=hit[0][0])
def s_stairs():   # two people walking down a round stairwell (4 m per turn)
    bod = ''.join(f'<body name="dolly{p}" mocap="true" pos="0 0 0"/>' for p in 'ml'); eq = ''.join(f'<weld name="lead{p}" body1="dolly{p}" body2="{p}_pelvis" relpose="0 0 0 1 0 0 0" solref=".02 1"/>' for p in 'ml'); RR = 1.75
    pos = lambda s: (RR * math.cos(-s / RR), RR * math.sin(-s / RR), 60 - 4 * s / (2 * math.pi * RR)); S = Sim({p + '_': (pos(0.), 0) for p in 'ml'}, bodies=bod, eq=eq, floor=False); d = S.d
    def step(t):
        for i, p in enumerate('ml'): s = 1.05 * t + (1.3 if p == 'm' else 0); a = -s / RR - math.pi; j = S.m.body('dolly' + p).mocapid[0]; x = pos(s); d.mocap_pos[j] = (x[0], x[1], x[2] + .97 + .015 * math.cos(4 * math.pi * s / 1.15)); d.mocap_quat[j] = (math.cos(a / 2), 0, 0, math.sin(a / 2)); ctl(S.m, d, p + '_', dict(gait(s / 1.15, .85), neck=14))
    S.run(14, step); S.save('j_stairs')
if __name__ == '__main__':
    for n in sys.argv[1:]: t = time.time(); globals()['s_' + n](); print(n, 'took', round(time.time() - t, 1), flush=True)
