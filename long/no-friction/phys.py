# Physics for "What if friction disappeared?" (long-form #6). MuJoCo. Friction is a real switch: grip(m, False) makes every contact frictionless
# (condim 1 = normal force only). Nothing after the switch is keyframed: people are jointed bodies whose muscles (position servos) keep trying.
import mujoco as mj, numpy as np, math, sys, os
OUT = '/home/user/what-if-shorts/out/nf/'
# ---- a 75 kg, 1.75 m person: name, parent, joint origin (in parent frame, T-less standing pose), capsules (p, q, r), mass, hinges
R3 = lambda s: f'{s[0]:.4f} {s[1]:.4f} {s[2]:.4f}'
P = {}   # part -> (parent, world joint position when standing, [(p, q, r)] in world standing coords, mass, [(joint, axis, lo, hi, kp)])
P['pelvis'] = (None, (0, 0, .98), [((-.07, 0, .97), (.07, 0, .97), .125)], 11, [])
P['chest'] = ('pelvis', (0, 0, 1.08), [((0, 0, 1.12), (0, 0, 1.24), .135), ((-.09, 0, 1.36), (.09, 0, 1.36), .115)], 24, [('bend', (-1, 0, 0), -30, 75, 420), ('side', (0, 1, 0), -30, 30, 380), ('twist', (0, 0, 1), -40, 40, 260)])
P['head'] = ('chest', (0, 0, 1.49), [((0, 0, 1.47), (0, 0, 1.55), .055), ((0, .005, 1.63), (0, .005, 1.67), .105)], 5, [('neck', (-1, 0, 0), -40, 40, 40), ('turn', (0, 0, 1), -70, 70, 25)])
for s, k in ((-1, 'L'), (1, 'R')):
    P['arm' + k] = ('chest', (s * .205, 0, 1.40), [((s * .205, 0, 1.40), (s * .235, 0, 1.13), .053)], 2.1, [('sh_x' + k, (-1, 0, 0), -170, 60, 110), ('sh_y' + k, (0, s, 0), -150, 25, 110), ('sh_z' + k, (0, 0, 1), -80, 80, 50)])
    P['fore' + k] = ('arm' + k, (s * .235, 0, 1.13), [((s * .235, 0, 1.13), (s * .245, .015, .90), .044), ((s * .245, .015, .87), (s * .245, .02, .83), .046)], 1.7, [('el' + k, (-1, 0, 0), -145, 3, 80)])
    P['leg' + k] = ('pelvis', (s * .092, 0, .93), [((s * .092, 0, .90), (s * .095, 0, .53), .078)], 9.0, [('hip_x' + k, (-1, 0, 0), -120, 35, 520), ('hip_y' + k, (0, s, 0), -60, 25, 380), ('hip_z' + k, (0, 0, 1), -40, 40, 120)])
    P['shin' + k] = ('leg' + k, (s * .095, 0, .51), [((s * .095, 0, .51), (s * .095, -.01, .13), .058)], 3.9, [('kn' + k, (-1, 0, 0), -2, 145, 380)])
    P['foot' + k] = ('shin' + k, (s * .095, -.01, .09), [((s * .085, -.045, .045), (s * .085, .16, .038), .038), ((s * .11, -.045, .045), (s * .115, .13, .036), .036)], 1.1, [('an' + k, (-1, 0, 0), -45, 30, 150)])
def person(pre, pos=(0, 0, 0), yaw=0., free=True):
    """MJCF for one person facing +y; returns (body xml, actuator xml). Capsules are the same shapes the renderer draws."""
    kids = {}; [kids.setdefault(v[0], []).append(k) for k, v in P.items()]; act = []
    def rec(k, org):
        par, j, caps, m, H = P[k]; j = np.array(j); q = np.array([0, 0, math.radians(yaw)])
        x = f'<body name="{pre}{k}" pos="{R3(j - org) if par else R3(np.array(pos) + j)}"' + (f' euler="0 0 {yaw}"' if not par else '') + '>'
        if not par: x += f'<freejoint name="{pre}root"/>'
        for n, a, lo, hi, kp in H: x += f'<joint name="{pre}{n}" axis="{R3(a)}" range="{lo} {hi}" damping="{kp * .045:.2f}" armature=".012"/>'; act.append(f'<position name="{pre}{n}" joint="{pre}{n}" kp="{kp}" forcerange="{-kp * .55:.0f} {kp * .55:.0f}"/>')
        for p, c, r in caps: x += f'<geom class="skin" fromto="{R3(np.array(p) - j)} {R3(np.array(c) - j)}" size="{r}" mass="{m / len(caps)}"/>'
        return x + ''.join(rec(c, j) for c in kids.get(k, [])) + '</body>'
    return rec('pelvis', None), ''.join(act)
def world(bodies, acts='', extra='', opt='', ts=.002, floor=True):
    return f'''<mujoco><compiler angle="degree" autolimits="true"/><option timestep="{ts}" integrator="implicitfast" cone="elliptic" impratio="5" {opt}/><size memory="600M"/>
<default><geom condim="4" friction=".85 .01 .002" solref=".006 1" solimp=".95 .99 .001"/><default class="skin"><geom type="capsule" contype="1" conaffinity="1"/></default></default>
<worldbody>{'<geom name="floor" type="plane" size="60 60 1"/>' if floor else ''}{bodies}</worldbody><actuator>{acts}</actuator>{extra}</mujoco>'''
def exclude(pre): pr = [(k, v[0]) for k, v in P.items() if v[0]] + [('head', 'armL'), ('head', 'armR'), ('legL', 'legR'), ('legL', 'chest'), ('legR', 'chest')]; return ''.join(f'<exclude body1="{pre}{a}" body2="{pre}{b}"/>' for a, b in pr)
def grip(m, on):
    if not hasattr(grip, 'c') or grip.m is not m: grip.c, grip.m = m.geom_condim.copy(), m
    m.geom_condim[:] = grip.c if on else 1
class Rec:
    """Records every body's pose at a fixed rate, for the renderer."""
    def __init__(s, m, fps=120): s.m, s.fps, s.X, s.Q, s.T = m, fps, [], [], []
    def __call__(s, d):
        if d.time * s.fps >= len(s.T) - 1e-6: s.X.append(d.xpos.astype('f4').copy()); s.Q.append(d.xquat.astype('f4').copy()); s.T.append(d.time)
    def save(s, name, **k): np.savez_compressed(OUT + name + '.npz', X=np.array(s.X), Q=np.array(s.Q), names=np.array([s.m.body(i).name for i in range(s.m.nbody)]), fps=s.fps, **k)
def ctl(m, d, pre, pose):   # pose in degrees
    for k, v in pose.items(): d.ctrl[m.actuator(pre + k).id] = math.radians(v)
def gait(ph, a=1.):   # joint targets for a walk; ph in cycles
    w = 2 * math.pi; o = {}
    for k, q in (('L', ph), ('R', ph + .5)):
        s = math.sin(w * q); o['hip_x' + k] = -a * (24 * s + 6); o['kn' + k] = a * (8 + 48 * max(0, math.sin(w * q + 1.35)) ** 2 * (1 if math.cos(w * q) > -.35 else .3)); o['an' + k] = -a * 6 * s; o['sh_x' + k] = a * 26 * s; o['el' + k] = -22; o['sh_y' + k] = 0
    o['bend'] = 3; return o
def com(m, d, pre): return d.subtree_com[m.body(pre + 'pelvis').id].copy()

def still(m, d, pre, v=(0., 0.)):   # no horizontal force can act, so horizontal momentum is exact: remove the solver's rounding drift
    b = m.body(pre + 'pelvis').id; mj.mj_subtreeVel(m, d); a = m.jnt_dofadr[m.body_jntadr[b]]; d.qvel[a] -= d.subtree_linvel[b][0] - v[0]; d.qvel[a + 1] -= d.subtree_linvel[b][1] - v[1]
