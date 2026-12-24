from phys import *; from props import *; import time
def go(m, d, T, rec, step): 
    while d.time < T: step(d.time); mj.mj_step(m, d); rec(d)
    assert np.isfinite(d.qpos).all(); assert all(w.number == 0 for w in d.warning if w is not d.warning[int(mj.mjtWarning.mjWARN_CONTACTFULL)]), [w.number for w in d.warning]
LEAD = lambda pre, z: (f'<body name="dolly" mocap="true" pos="0 0 {z}"/>', f'<equality><weld name="lead" body1="dolly" body2="{pre}pelvis" relpose="0 0 0 1 0 0 0" solref=".03 1"/></equality>')
WALLS = '<geom type="box" pos="-3 0 1.3" size=".1 3.4 1.3"/><geom type="box" pos="-1.85 3.1 1.3" size="1.2 .1 1.3"/><geom type="box" pos="1.85 3.1 1.3" size="1.2 .1 1.3"/><geom type="box" pos="0 -3.4 1.3" size="3 .1 1.3"/>'
def stand(name, T, off, targets, y0=0., yaw=0., seed=0, extra_b='', kick=None):
    b, a = person('m_', (0, y0, .012), yaw); db, eq = LEAD('m_', .99); m = mj.MjModel.from_xml_string(world(b + db.replace('0 0 .99', f'0 {y0} .992') + WALLS + extra_b, a, f'<contact>{exclude("m_")}</contact>' + eq)); d = mj.MjData(m); d.mocap_pos[0] = (0, y0, .992); d.mocap_quat[0] = (math.cos(math.radians(yaw) / 2), 0, 0, math.sin(math.radians(yaw) / 2)); r = Rec(m); C = []; g = np.random.default_rng(seed); st = [0]
    def step(t):
        if t >= off and not st[0]: d.eq_active[0] = 0; grip(m, False); st[0] = 1; d.qvel[:] = 0
        ctl(m, d, 'm_', targets(t - off))
        if st[0]: still(m, d, 'm_')
        if len(C) < t * 120: C.append(com(m, d, 'm_'))
    go(m, d, T, r, step); C = np.array(C); i = int(off * 120) + 2; print(name, 'com before', C[i].round(3), 'after', C[-1].round(3), 'max drift m', np.abs(C[i:, :2] - C[i, :2]).max().round(4)); r.save(name, com=C, off=off)
IDLE = dict(sh_yL=6, sh_yR=6, elL=-12, elR=-12, bend=2)
def s_walk(): stand('walk', 9, 1.2, lambda t: IDLE if t < .5 else gait((t - .5) * .95, min(1.25, (t - .5) * 2)))
def s_idle():   # the switch flips and he just tries to stay up: arms out, wobbling
    def f(t):
        if t < 0: return IDLE
        o = dict(IDLE); w = min(1, t * 1.6); o.update(bend=6 + 14 * w * math.sin(5 * t), side=9 * w * math.sin(3.4 * t + 1), sh_yL=-80 * w + 22 * math.sin(6 * t), sh_yR=-80 * w + 22 * math.sin(6.6 * t + 2), hip_xL=-16 * w * (1 + math.sin(4 * t)), hip_xR=-16 * w * (1 + math.sin(4.4 * t + 2)), knL=26 * w, knR=26 * w); return o
    stand('idle', 9, 1.2, f)
def s_crawl():  # face down, trying to get up and crawl
    b, a = person('m_', (0, 0, 0)); m = mj.MjModel.from_xml_string(world(b + WALLS, a, f'<contact>{exclude("m_")}</contact>')); d = mj.MjData(m); d.qpos[:3] = (0, -.05, .42); q = math.radians(-88) / 2; d.qpos[3:7] = (math.cos(q), math.sin(q), 0, 0); r = Rec(m); C = []; r.T = []
    pose = lambda t: dict(sh_xL=-88 + 34 * math.sin(5 * t), sh_xR=-88 - 34 * math.sin(5 * t), elL=-18 - 14 * math.cos(5 * t), elR=-18 + 14 * math.cos(5 * t), hip_xL=-82 + 30 * math.sin(5 * t), hip_xR=-82 - 30 * math.sin(5 * t), knL=82, knR=82, neck=-30, sh_yL=4, sh_yR=4, anL=25, anR=25, bend=5)
    t0 = 1.6
    for i in range(int(t0 * 500)): ctl(m, d, 'm_', pose(0)); d.qvel[:] *= .97; mj.mj_step(m, d)
    d.time = 0; d.qvel[:] = 0; grip(m, False)
    def step(t):
        ctl(m, d, 'm_', pose(min(t, 1) * t if t < 1 else t)); still(m, d, 'm_')
        if len(C) < t * 120: C.append(com(m, d, 'm_'))
    go(m, d, 12, r, step); C = np.array(C); print('crawl start', C[0].round(3), 'end', C[-1].round(3), 'max drift m', np.abs(C[:, :2] - C[0, :2]).max().round(4)); r.save('crawl', com=C, off=0.)
def s_slide():  # already walking when it happens: keeps 1.35 m/s for ever. (Tries a few reaches of his arms; keeps the run where he misses the door frame.)
    best = None
    for y0 in np.arange(-1.6, .3, .15):
        for w in (0, .3, .6, .9, 1.2, 1.5):
            b, a = person('m_', (0, y0, .012)); db, eq = LEAD('m_', .992); m = mj.MjModel.from_xml_string(world(b + db + WALLS, a, f'<contact>{exclude("m_")}</contact>' + eq)); d = mj.MjData(m); r = Rec(m); C = []; st = [0]; V = 1.35; OFF = 1.5; d.mocap_pos[0] = (0, y0, .99)
            def step(t):
                ph = t * .95
                if t < OFF: d.mocap_pos[0] = (0, y0 + V * t, .985 + .015 * math.cos(4 * math.pi * ph))
                elif not st[0]: st[0] = 1; d.eq_active[0] = 0; grip(m, False)
                u = t - OFF; g_ = gait(ph, 1. if u < .7 else max(.0, 1.7 - u))
                if u > 0: k = min(1, u * 2); g_.update(sh_yL=-60 * k * w, sh_yR=-60 * k * w, sh_xL=(-60 * k + 50 * k * math.sin(7 * u)) * max(.3, min(1, 2.2 - u)), sh_xR=(-60 * k + 50 * k * math.sin(6 * u + 1)) * max(.3, min(1, 2.2 - u)))
                ctl(m, d, 'm_', g_)
                if len(C) < t * 120: C.append(com(m, d, 'm_'))
            go(m, d, 13, r, step); A = np.array(C); v = float(np.diff(A[-60:, 1]).mean() * 120)
            if best is None or v > best[0] + .02: best = (v, y0, w, r, A)
    v, y0, w, r, A = best; print('slide: speed at end', round(v, 3), 'start', y0, 'arms', w, 'end y', A[-1].round(2)); r.save('slide', com=A, off=1.5)
def s_throw():  # sitting on the floor, back to the door, throws a 4 kg melon away from it
    b, a = person('m_', (0, 0, 0), 180); m = mj.MjModel.from_xml_string(world(b + WALLS + prop('melon', 'melon', (0, -.5, .5), (0, 0, 90)), a, f'<contact>{exclude("m_")}<exclude body1="m_foreL" body2="melon|melon"/><exclude body1="m_foreR" body2="melon|melon"/></contact><equality><weld name="hl" body1="m_foreL" body2="melon|melon" active="false" solref=".01 1"/><connect name="hr" body1="m_foreR" body2="melon|melon" anchor="0 0 0" active="false" solref=".01 1"/></equality>')); m.actuator_gainprm[:, 0] *= 1.0; ar = [i for i in range(m.nu) if m.actuator(i).name[2:4] in ('sh', 'el')]; m.actuator_gainprm[ar, 0] *= 4.7; m.actuator_biasprm[ar, 1] *= 4.7; m.actuator_forcerange[ar] *= 3.6; d = mj.MjData(m); r = Rec(m); C = []; Me = []
    sit = dict(hip_xL=-92, hip_xR=-92, knL=30, knR=30, hip_yL=-14, hip_yR=-14, bend=14, sh_xL=-38, sh_xR=-38, sh_zL=-22, sh_zR=22, elL=-95, elR=-95, anL=5, anR=5, neck=-5)
    d.qpos[:3] = (0, .15, .16); d.qpos[3:7] = (0, 0, 0, 1)
    for k, v in sit.items(): d.qpos[m.joint('m_' + k).qposadr[0]] = math.radians(v)
    mb = m.body('melon|melon').id; ma = m.jnt_qposadr[m.body_jntadr[mb]]; mj.mj_kinematics(m, d); hand = lambda k: d.xpos[m.body('m_fore' + k).id] + d.xmat[m.body('m_fore' + k).id].reshape(3, 3) @ (np.array([.01, .02, -.27]))
    d.qpos[ma:ma + 3] = (hand('L') + hand('R')) / 2; mj.mj_kinematics(m, d)
    for e, k in (('hl', 'L'), ('hr', 'R')):
        i = m.equality(e).id; bh = m.body('m_fore' + k).id; Rh = d.xmat[bh].reshape(3, 3); rel = Rh.T @ (d.xpos[mb] - d.xpos[bh])
        if e == 'hl': q = np.zeros(4); qi = np.zeros(4); mj.mju_negQuat(qi, d.xquat[bh]); mj.mju_mulQuat(q, qi, d.xquat[mb]); m.eq_data[i, :3] = 0; m.eq_data[i, 3:6] = rel; m.eq_data[i, 6:10] = q
        else: m.eq_data[i, :3] = rel; m.eq_data[i, 3:6] = d.xmat[mb].reshape(3, 3).T @ (d.xpos[bh] + Rh @ rel - d.xpos[mb])
        d.eq_active[i] = 1
    for i in range(700): ctl(m, d, 'm_', sit); d.qvel[:] *= .96; mj.mj_step(m, d)
    d.time = 0; d.qvel[:] = 0; grip(m, False); rel_ = [None]
    def step(t):
        o = dict(sit)
        if 1.0 < t < 1.8: o.update(bend=-6, elL=-125, elR=-125, sh_xL=-20, sh_xR=-20)
        if t >= 1.8: o.update(bend=38, elL=-5, elR=-5, sh_xL=-105, sh_xR=-105)
        if rel_[0] is None and t > 1.8:
            v = d.cvel[mb][3:]; ext = d.qpos[m.joint('m_elL').qposadr[0]]
            if ext > math.radians(-26) or t > 2.3: d.eq_active[:] = 0; rel_[0] = t; print('release', round(t, 3), 'elbow', round(math.degrees(ext)))
        if rel_[0] and t > rel_[0] + .5: k = min(1, (t - rel_[0] - .5)); o.update(bend=38 - 34 * k, sh_xL=-105 + 95 * k, sh_xR=-105 + 95 * k, hip_xL=-92 + 78 * k, hip_xR=-92 + 78 * k, sh_yL=-35 * k, sh_yR=-35 * k, elL=-20, elR=-20, neck=-5 + 25 * k)
        ctl(m, d, 'm_', o)
        if len(C) < t * 120: C.append(com(m, d, 'm_')); Me.append(d.xpos[mb].copy())
    go(m, d, 24, r, step); C, Me = np.array(C), np.array(Me); v = lambda A, a: ((A[int((a + .3) * 120)] - A[int(a * 120)]) / .3).round(3); print('throw: man v', v(C, 4), v(C, 12), 'melon v', v(Me, rel_[0] + .05), 'ratio', 'man y at 10,15,20,24:', [round(float(C[min(len(C) - 1, int(t * 120))][1]), 2) for t in (0, 10, 15, 20, 24)]); r.save('throw', com=C, off=0., rel=rel_[0])

# ---- things that rest, hook and hang
def s_shelf():   # a wall shelf tips a few degrees: board hinged at the wall
    it = [('b%d' % i, ('bookA', 'bookB', 'bookC')[i % 3], (-.62 + .056 * i, .11, 0), (0, 0, 0)) for i in range(9)] + [('vase', 'vase', (.02, .12, 0), (0, 0, 0)), ('clock', 'clock', (.22, .12, 0), (0, 0, 8)), ('plant', 'plant', (.42, .12, 0), (0, 0, 0)), ('ball', 'ball', (.63, .12, 0), (0, 0, 0))]
    h = dict(bookA=.12, bookB=.105, bookC=.13, vase=.12, clock=.10, plant=.13, ball=.11); x = '<body name="board" pos="0 0 1.5"><joint name="tip" type="hinge" axis="-1 0 0" damping="8"/><geom type="box" pos="0 .13 -.0125" size=".76 .13 .0125" mass="3"/></body><geom type="box" pos="0 -.05 1.3" size="3 .05 1.3"/>' + ''.join(prop(n, k, (p[0], p[1], 1.5 + h[k] + .001), e) for n, k, p, e in it)
    m = mj.MjModel.from_xml_string(world(x, '<position name="tip" joint="tip" kp="9000" dampratio="1"/>')); d = mj.MjData(m); r = Rec(m); st = [0]
    def step(t):
        if t > 1.0 and not st[0]: st[0] = 1; grip(m, False)
        d.ctrl[0] = math.radians(np.interp(t, [1.4, 6], [0, 9]))
    go(m, d, 7, r, step); print('shelf: first item off board at', next((round(i / 120, 2) for i, X in enumerate(r.X) if (X[2:, 2] < 1.45).any()), None), 's; tilt there', None); r.save('shelf', off=1.0)
def s_hang():    # mug on a peg, oranges in a bowl: no friction, but they stay, because of shape
    peg = '<geom type="capsule" fromto="0 .0 1.62 0 .055 1.615" size=".006"/><geom type="capsule" fromto="0 .055 1.615 0 .062 1.645" size=".006"/><geom type="box" pos="0 -.02 1.4" size="1 .01 .6"/>'
    x = peg + prop('mug', 'mug', (0, .028, 1.548), (0, 90, 0)).replace('euler="0 90 0"', 'quat="0.5 0.5 0.5 0.5"', 1) if False else peg
    # handle ring round the peg: mug turned so its handle points up
    x += '<body name="mug|mug" pos="0 .03 1.553" quat="0.70711 0 -0.70711 0"><freejoint/>' + geoms('mug') + '</body>'
    x += '<geom type="box" pos=".55 .25 1.17" size=".45 .28 .02"/>' + '<body name="bowl|bowl" pos=".55 .2 1.192"><freejoint/>' + geoms('bowl') + '</body>'
    g = np.random.default_rng(2); x += ''.join(prop(f'o{i}', 'orange', (.55 + .05 * math.cos(i * 2.1), .2 + .05 * math.sin(i * 2.1), 1.26 + .05 * i)) for i in range(9))
    m = mj.MjModel.from_xml_string(world(x, ts=.001)); d = mj.MjData(m); r = Rec(m); st = [0]
    for i in range(1500): mj.mj_step(m, d); d.qvel[:] *= .99
    d.time = 0
    def step(t):
        if t > 1.5 and not st[0]: st[0] = 1; grip(m, False); d.qvel[m.jnt_dofadr[m.body_jntadr[m.body('mug|mug').id]] + 3:][:3] += (0, 0, 0); d.qvel[0:3] += (.10, .02, 0)
    go(m, d, 13, r, step); print('hang: mug z', d.xpos[m.body('mug|mug').id].round(3), 'oranges inside', sum(np.linalg.norm(d.xpos[m.body(f'o{i}|orange').id][:2] - d.xpos[m.body('bowl|bowl').id][:2]) < .17 for i in range(9)), 'bowl', d.xpos[m.body('bowl|bowl').id].round(3)); r.save('hang', off=1.5)
def pole_run(p, T=11, rec=False):
    th = 7.; b, a = person('m_', (0, 0, 0)); m = mj.MjModel.from_xml_string(world('<geom name="post" type="cylinder" pos="0 0 2" size=".075 2.5"/>' + b, a, f'<contact>{exclude("m_")}</contact>')); s_, c_ = math.sin(math.radians(th)), math.cos(math.radians(th)); m.opt.gravity[:] = (0, 9.81 * s_, -9.81 * c_); d = mj.MjData(m); r = Rec(m); C = []; hit = None
    d.qpos[:3] = (p[0], -p[1], .17); q = math.radians(92) / 2; d.qpos[3:7] = (math.cos(q), math.sin(q), 0, 0)
    lie = dict(hip_xL=-20, hip_xR=-20, hip_yL=-24, hip_yR=-24, knL=18, knR=18, neck=28, bend=18, sh_yL=-55, sh_yR=-55, elL=-15, elR=-15)
    for k, v in lie.items(): d.qpos[m.joint('m_' + k).qposadr[0]] = math.radians(v)
    grip(m, False); d.qvel[1] = 1.2; pg = m.geom('post').id
    while d.time < T:
        t = d.time; o = dict(lie); o.update(sh_yL=-55 + 18 * math.sin(7 * t), sh_yR=-55 + 18 * math.sin(8 * t + 1))
        if hit is None and d.ncon and (d.contact.geom == pg).any(): hit = t
        if hit is not None: k = min(1, (t - hit) * p[2]); o.update(bend=18 + p[3] * k, neck=10, side=p[4] * k, sh_xL=p[5] * k, sh_xR=p[6] * k, sh_yL=-55 + 55 * k, sh_yR=-55 + 55 * k, sh_zL=-p[7] * k, sh_zR=p[7] * k, elL=-15 - p[8] * k, elR=-15 - p[8] * k, knL=18 + p[9] * k, knR=18 + p[10] * k, hip_xL=-20 - p[11] * k, hip_xR=-20 - p[12] * k, hip_yL=-24 + p[13] * k, hip_yR=-24 + p[13] * k)
        ctl(m, d, 'm_', o); mj.mj_step(m, d); r(d) if rec else 0
        if rec and len(C) < t * 120: C.append(com(m, d, 'm_'))
        if hit is None and t > 5 or com(m, d, 'm_')[1] > 2.2: break
    c = com(m, d, 'm_'); return (d.time, -float(np.linalg.norm(c[:2])), hit, r, np.array(C))
def pole_try(sd):
    g = np.random.default_rng(sd); U = g.uniform; best = (0,)
    for i in range(110):
        p = (U(-.05, .05), U(3.5, 6), U(3, 9), U(0, 60), U(-25, 25), U(-140, -40), U(-140, -40), U(0, 60), U(40, 120), U(20, 125), U(20, 125), U(0, 80), U(0, 80), U(0, 28)); x = pole_run(p)
        if x[:2] > best[:1] + best[1:2]: best = (x[0], x[1], p)
    return best
def s_pole():
    import multiprocessing as mp
    with mp.Pool(4) as P_: B_ = sorted(P_.map(pole_try, range(8)), key=lambda x: x[:2])[::-1]
    print([(round(b[0], 2), round(b[1], 2)) for b in B_]); t, dd, hit, r, A = pole_run(B_[0][2], 14, True); print('held until', round(t, 2), 'hit', hit, 'end', A[-1].round(2), 'moved in last 4 s', np.abs(A[-1] - A[-480:]).max().round(3)); r.save('pole', com=A, off=0., hit=hit, slope=7.)
def s_yarn():    # one cotton thread: short fibres twisted together side by side, pulled from both ends. Nothing holds them but friction.
    g = np.random.default_rng(4); seg, L, rf, gap = 7, .84, .0105, .0245; x = ''; ends = []; lanes = [(0., 0.)] + [(gap, k * 60.) for k in range(6)] + [(2 * gap * (1 if k % 2 == 0 else .8660), k * 30.) for k in range(12)]; tw = 2 * math.pi / .62; i = 0
    for ro, a0 in lanes:
        x0 = -1.75 + g.uniform(-.8, 0)
        while x0 < 1.7:
            pt = lambda s: np.array([s, ro * math.cos(math.radians(a0) + tw * s), ro * math.sin(math.radians(a0) + tw * s) + 1.0]); Q = [pt(s) for s in np.linspace(x0, x0 + L, seg + 1)]; body = ''
            for j in range(seg):
                a, b = Q[j], Q[j + 1]; o = a if j == 0 else a - Q[j - 1]; jt = '<freejoint/>' if j == 0 else '<joint type="ball" stiffness=".003" damping=".0002"/>'; body += f'<body name="f{i}_{j}" pos="{R3(o)}">{jt}<geom type="capsule" fromto="0 0 0 {R3(b - a)}" size="{rf}" density="60" solref=".004 1"/>'
            x += body + '</body>' * seg; ends.append(x0 + L / 2); x0 += L + .03; i += 1
    n = i; m = mj.MjModel.from_xml_string(world(x, ts=.001, opt='gravity="0 0 -.22"')); d = mj.MjData(m); r = Rec(m); grip(m, False); mass = m.body_mass.copy()
    def step(t):
        for i in range(n):
            s = float(np.clip(ends[i] / .9 + g0[i], -1, 1))
            for j in range(seg): b_ = m.body(f'f{i}_{j}').id; d.xfrc_applied[b_, 0] = s * mass[b_] * .42 * min(1, t * 2)
    g0 = g.uniform(-.3, .3, n); go(m, d, 5, r, step); print('yarn fibres', n, 'spread', [round(float(np.ptp(X[1:, 0])), 2) for X in r.X[::60]], 'thickness', [round(float(X[1:, 2].std()), 3) for X in r.X[::60]]); r.save('yarn')
def s_house():   # dry-stone cottage with loose roof tiles: weight and grip only
    x = ''; W_, D_, H_, t_ = 3.6, 3.0, 8, .30; bh = .25; n = 0; inst = []
    for c in range(H_):
        z = bh * (c + .5); o = (c % 2) * .3
        for s in (-1, 1):
            xs = np.arange(-W_ / 2 + (.3 if not c % 2 else 0) + 1e-6, W_ / 2 + .01, .6)
            for u in xs:
                a, b = max(-W_ / 2, u - .3), min(W_ / 2, u + .3)
                if b - a < .1 or (s == 1 and c == 7 and abs((a + b) / 2) < .8): continue
                for a_, b_ in ([(a, min(b, -.45)), (max(a, .45), b)] if s == 1 and c < 7 else [(a, b)]):    # the doorway
                    if b_ - a_ > .1: inst.append(((a_ + b_) / 2, s * (D_ / 2 - t_ / 2), z, b_ - a_ - .004, t_, bh - .001))
            for u in np.arange(-(D_ / 2 - t_) + (.3 if c % 2 else 0) + 1e-6, D_ / 2 - t_ + .01, .6):
                a, b = max(-(D_ / 2 - t_), u - .3), min(D_ / 2 - t_, u + .3)
                if b - a < .1: continue
                inst.append((s * (W_ / 2 - t_ / 2), (a + b) / 2, z, t_, b - a - .004, bh - .001))
    inst.append((0, D_ / 2 - t_ / 2, bh * 7.5, 1.79 if False else 1.496, t_, bh - .001)); zt = bh * H_
    for s in (-1, 1):      # stepped gables on the short sides
        for c, w in enumerate((2.3, 1.55, .8)): inst.append((s * (W_ / 2 - t_ / 2), 0, zt + bh * (c + .5), t_, w, bh - .001))
    for i, (a, b, c, u, v, w) in enumerate(inst): x += f'<body name="s{i}" pos="{a:.4f} {b:.4f} {c:.4f}"><freejoint/><geom type="box" size="{u/2:.4f} {v/2:.4f} {w/2:.4f}" density="2300"/></body>'
    P_ = 28.; ca, sa = math.cos(math.radians(P_)), math.sin(math.radians(P_)); Ls = 1.92; zr = zt + .98
    for s in (-1, 1):
        cy, cz = s * (Ls / 2 * ca + .01), zr - Ls / 2 * sa; x += f'<body name="roof{s}" pos="0 {cy:.4f} {cz:.4f}" euler="{-s * P_} 0 0"><freejoint/><geom type="box" size="2.05 {Ls/2} .03" density="600"/></body>'
        for i in range(10):
            for j in range(6):
                q = -Ls / 2 + .17 + j * .317; ly, lz = s * (q), .03 + .016 + .002; x += f'<body name="t{s}_{i}_{j}" pos="{-1.84 + i * .409:.4f} {cy + ly * ca + s * lz * sa:.4f} {cz - s * ly * sa + lz * ca:.4f}" euler="{-s * P_} 0 0"><freejoint/><geom type="box" size=".2 .155 .014" density="2000"/></body>'
    x += prop('ball', 'ball', (-6, -.4, .9)); m = mj.MjModel.from_xml_string(world(x, ts=.0025)); d = mj.MjData(m); r = Rec(m, 60); st = [0]; print('house bodies', m.nbody)
    for i in range(400): d.qvel[:] *= .9; mj.mj_step(m, d)
    d.time = 0; X0 = d.xpos.copy(); np.savez(OUT + 'house_sizes.npz', s=np.array(inst))
    def step(t):
        if t > 1.5 and not st[0]: st[0] = 1; mv = np.abs(d.xpos - X0)[:-1].max(1); print('moved before the switch >1 cm:', [(m.body(i).name, mv[i].round(2)) for i in np.where(mv > .01)[0]][:9]); grip(m, False)
        if t > 1.5 and st[0] == 1 and t > 3.2: st[0] = 2; a = m.jnt_dofadr[m.body_jntadr[m.body('ball|ball').id]]; d.qvel[a:a + 3] = (11, 0, 2.2)
    go(m, d, 9, r, step); print('house: mean height', [round(float(X[1:, 2].mean()), 2) for X in r.X[::60]]); r.save('house', off=1.5)
VAL = lambda y: (lambda a: np.where(a < 9, 0, np.where(a < 25, math.tan(math.radians(10)) * (a - 9) ** 2 / 32, math.tan(math.radians(10)) * (a - 17))))(np.abs(y))
def s_street():  # one street down into a valley and up the other side; everything lets go at once
    g = np.random.default_rng(11); L = 150.; nr = 601; ys = np.linspace(-L, L, nr); hz = VAL(ys); x = f'<geom name="road" type="hfield" hfield="h"/>'; pr = []; act = ''; ex = ''
    x += ''.join(f'<geom type="box" pos="{s * 9.6} 0 20" size=".5 {L} 40"/>' for s in (-1, 1)) + ''.join(f'<geom type="box" pos="0 {s * L} 20" size="10 .5 40"/>' for s in (-1, 1))
    def put(n, k, px, y, h, yaw=0): sl = math.degrees(math.atan((VAL(y + .5) - VAL(y - .5)))); return f'<body name="{n}|{k}" pos="{px:.3f} {y:.3f} {float(VAL(y)) + h / math.cos(math.radians(sl)) + .02:.3f}" quat="{math.cos(math.radians(sl)/2)*math.cos(math.radians(yaw)/2):.5f} {math.sin(math.radians(sl)/2)*math.cos(math.radians(yaw)/2):.5f} {-math.sin(math.radians(sl)/2)*math.sin(math.radians(yaw)/2):.5f} {math.cos(math.radians(sl)/2)*math.sin(math.radians(yaw)/2):.5f}"><freejoint/>{geoms(k)}</body>'
    n = 0
    for s in (-1, 1):
        for y in np.r_[np.arange(-118, -22, 6.4), np.arange(26, 110, 6.8)]:
            if g.random() < .16: continue
            x += put(f'c{n}', 'car', s * 7.4, y + g.uniform(-.4, .4), .72, 180 * (s < 0)); n += 1
    for i, (px, y) in enumerate(((2.2, -78), (-2.4, -52), (2.4, 62), (-2.2, 90))): x += put(f'd{i}', 'car', px, y, .72, 180 * (px < 0))
    x += put('bus', 'bus', -2.2, -104, 1.6); x += put('orange', 'bigorange', .9, -98.4, .09)
    for i, (k, px, y, h) in enumerate((('sofa', 4.6, -96, .30), ('fridge', -5., -84, .875), ('bed', 4.4, -66, .275), ('tub', -4.8, -60, .28), ('piano', 4.5, -40, .6), ('sofa', -4.6, 70, .3), ('bed', 4.6, 50, .275), ('fridge', 4.8, 84, .875))): x += put(f'h{i}', k, px, y, h, g.uniform(-25, 25))
    for i in range(12): x += put(f'b{i}', 'bin', (-1) ** i * 5.4, -110 + 8.3 * i if i < 9 else 40 + 12 * (i - 9), .5)
    for i in range(26): x += put(f'o{i}', 'bigorange', g.uniform(-4, 4), g.uniform(-94, -88), .09)
    pp = [(0., -100., 0)] + [(g.uniform(-4.8, 4.8), y, 180 * (g.random() < .5)) for y in (-92, -83, -73, -64, -55, -46, -33, 34, 46, 58, 76)]
    for i, (px, y, yaw) in enumerate(pp): b, a = person(f'p{i}_', (px, y, float(VAL(y)) + .03), yaw); x += b; act += a; ex += exclude(f'p{i}_')
    xml = world(x, act, f'<contact>{ex}</contact><asset><hfield name="h" nrow="{nr}" ncol="3" size="10 {L} {hz.max():.4f} 3"/></asset>', ts=.004, floor=False).replace('<geom condim="4"', '<geom condim="4" margin="0"'); m = mj.MjModel.from_xml_string(xml); m.hfield_data[:] = np.repeat((hz / hz.max())[:, None], 3, 1).ravel(); d = mj.MjData(m); r = Rec(m, 40); st = [0]; print('street bodies', m.nbody)
    for i in range(150): d.qvel[:] *= .8; [ctl(m, d, f'p{q}_', IDLE) for q in range(len(pp))] if i == 0 else 0; mj.mj_step(m, d)
    d.time = 0; d.qvel[:] = 0; grip(m, False); hb = m.body('p0_pelvis').id; t0 = time.time(); bb, oo = m.body('bus|bus').id, m.body('orange|bigorange').id; log = []; OFF2 = 62.
    phs = g.uniform(0, 6, len(pp))
    def step(t):
        if int(t * 250) % 10 == 0:
            for i in range(len(pp)): k = min(1, t * 1.2); q = phs[i]; ctl(m, d, f'p{i}_', dict(IDLE, sh_yL=-70 * k + 35 * math.sin(5 * t + q), sh_yR=-70 * k + 35 * math.sin(5.7 * t + q * 2), hip_xL=-22 * k + 20 * math.sin(4 * t + q), hip_xR=-22 * k - 20 * math.sin(4.4 * t + q), knL=30 * k, knR=30 * k, bend=16 * k, neck=14 * k))
        if t > OFF2 and st[0] == 0: st[0] = 1; grip(m, True)
        if len(log) < t: log.append((round(t), d.xpos[hb][1].round(1), round(float(np.linalg.norm(d.cvel[hb][3:])), 1), d.xpos[bb][1].round(1), d.xpos[oo][1].round(1))); (print(log[-1], 'nc', d.ncon, round(time.time() - t0), flush=True) if len(log) % 5 == 1 else 0)
    go(m, d, 70, r, step); r.save('street', off=0., on=OFF2)
def s_final():   # friction is back: he stands, then walks out of the door
    b, a = person('m_', (0, 0, .012)); db, eq = LEAD('m_', .992); m = mj.MjModel.from_xml_string(world(b + db + WALLS, a, f'<contact>{exclude("m_")}</contact>' + eq)); d = mj.MjData(m); r = Rec(m); C = []; V = 1.3
    def step(t):
        u = max(0, t - 1.6); k = min(1, u / .8); y = V * (u - .4 * (1 - math.exp(-u / .4))); ph = y / V * .95; d.mocap_pos[0] = (0, y, .985 + .013 * k * math.cos(4 * math.pi * ph)); ctl(m, d, 'm_', {**IDLE, **gait(ph, k)} if u > 0 else IDLE)
        if len(C) < t * 120: C.append(com(m, d, 'm_'))
    d.mocap_pos[0] = (0, 0, .99); go(m, d, 12, r, step); print('final end', C[-1].round(2)); r.save('final', com=np.array(C), off=99.)
if __name__ == '__main__':
    for n in sys.argv[1:]: t = time.time(); globals()['s_' + n](); print(n, 'took', round(time.time() - t, 1), 's', flush=True)
