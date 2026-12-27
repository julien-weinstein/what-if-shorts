# #192 washing machine with a brick: rigid machine + spinning drum (MuJoCo).   python3 blender/washer_sim.py test
# Casing .60 x .60 x .85 m, 65 kg with motor and concrete weight; steel drum radius .25 m, 6 kg + 3 kg brick at .22 m.  Hop threshold: m w^2 r = M g -> ~310 rpm; drum steel (600 MPa) bursts at v = sqrt(600e6/7900) = 275 m/s = 10,500 rpm.
import numpy as np, math, sys, mujoco
def xml(wall=None): return f'''<mujoco><option timestep="0.0001" integrator="implicitfast" cone="elliptic" impratio="5"/><default><geom solref="-60000 -900" solimp=".95 .99 .002" friction=".45 .01 .001"/></default><worldbody>
<geom name="floor" type="plane" size="60 60 1"/><geom name="back" type="box" size="4 .1 2.6" pos="0 .55 1.3"/>
<body name="case" pos="0 0 .4351"><freejoint name="free"/><inertial pos="0 .03 -.05" mass="65" diaginertia="4.6 4.6 3.6"/><geom type="box" size=".28 .28 .415"/>{''.join(f'<geom type="sphere" size=".025" pos="{x} {y} -.41"/>' for x in (-.25,.25) for y in (-.25,.25))}
<body name="drum" pos="0 0 .02"><joint name="spin" type="hinge" axis="0 1 0"/><inertial pos=".0733 0 0" mass="9" diaginertia=".30 .42 .30"/><geom type="sphere" size=".001" contype="0" conaffinity="0" mass="0"/></body></body></worldbody></mujoco>'''
def run(rpm, T, fps=240, seed=0):      # rpm(t) -> dict of motion
    m = mujoco.MjModel.from_xml_string(xml()); d = mujoco.MjData(m); P, Q, A = [], [], []; n = int(round(1 / fps / m.opt.timestep)); j = m.joint('spin').id; da = m.jnt_dofadr[j]
    for i in range(int(T / m.opt.timestep)):
        w = rpm(d.time) * math.pi / 30; d.qfrc_applied[da] = np.clip(60 * (w - d.qvel[da]), -400, 400)      # the motor turns the drum and pushes the casing back the other way
        mujoco.mj_step(m, d)
        if i % n == 0: P.append(d.qpos[:3].copy()); Q.append(d.qpos[3:7].copy()); A.append(d.qpos[7])
    return np.array(P), np.array(Q), np.array(A)
if __name__ == '__main__':
    for a in (200, 300, 400, 600, 1000, 1400, 2000, 3000, 4000):
        P, Q, A = run(lambda t: min(a, a * t / 1.), 4.); up = 1 - 2 * (Q[:, 1] ** 2 + Q[:, 2] ** 2); V = np.linalg.norm(np.diff(P, axis=0), axis=1) * 240
        print(a, 'rpm  top height', round(P[:, 2].max() - .435, 3), 'walked', P[-1, :2].round(2), 'max speed', round(V.max(), 1), 'upright', round(up.min(), 2), 'spin reached', round((A[-1] - A[-24]) * 240 / 23 * 9.549))
