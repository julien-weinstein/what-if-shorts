# "What if a car tried to jump over BIGGER and BIGGER things?"  Same car, same straight 45 degree ramp (lip 3 m up), bigger speed. python softjump_sim.py K [km/h x-shift tag]
# kmh = speed when leaving the ramp. Things are solid blocks (a real tail fin or roof would give way more). Air drag: pressure on each panel facing the wind.
import sys; sys.path.insert(0, 'blender'); from softcar import *
def fin(): t = math.radians(-38); return [block(67.5, 76, 8, 9.5, .35), [71.5, 13.8, 5.6, 2.2, math.sin(math.radians(35)), math.cos(math.radians(35)), 0., .3, 0.]]
def tailplane():   # both rear wings, swept back and slightly up, as strips 2 m wide
    L = []
    for s in (-1, 1):
        for k in range(5): u = (2 * k + 1) / 10; L.append(block(66 + 9 * u, 74 + 4 * u, 7.25 + u, 7.6 + u, 1., s * (2 + 2 * k)))
    return L
THINGS = {
 'bus': [block(3.2, 15.2, .35, 3.2, 1.28)],
 'house': [block(4.5, 14.5, 0, 5., 6.), [9.5, 5., 5 / math.sqrt(2) * .82, 5 / math.sqrt(2) * .82, math.sqrt(.5), math.sqrt(.5), 0., 6.2, 0.]],     # ridge ~7.9 m
 'jumbo': [block(6, 74, 2.3, 8.3, 3.2), block(9, 26, 8.3, 10., 2.6)] + fin() + tailplane(),       # 747: 70 m long, tail 19.4 m
 'stadium': [block(25, 60, 0, 40, 90.), block(190, 225, 0, 40, 90.)],
 'tower': [block(-45, 45, 0, 150, 45.), block(-32, 32, 150, 320, 32.), block(-22, 22, 320, 470, 22.), block(-13, 13, 470, 585, 13.), block(-6, 6, 585, 690, 6.), block(-1.5, 1.5, 690, 828, 1.5)]}   # Burj Khalifa: 828 m
RUNS = [('bus', 50, 5., 0), ('house', 66, 6., 0), ('jumbo', 108, 9., 0), ('stadium', 222, 11., 22), ('tower', 910, 33., 1137)]   # tower also needs y-shift 113: python softjump_sim.py 4 910 1137 '' 113
def things(n, sh): B = [list(b) for b in THINGS[n]]; [b.__setitem__(0, b[0] + sh) for b in B]; return B
if __name__ == '__main__':
    n, v, T, sh = RUNS[int(sys.argv[1])]; a = sys.argv[2:]; v = float(a[0]) if a else v; sh = float(a[1]) if len(a) > 1 else sh; sy = float(a[3]) if len(a) > 3 else 0.; tag = a[2] if len(a) > 2 else ''
    B = things(n, sh); [b.__setitem__(6, b[6] + sy) for b in B]; c, X, A, E, AW, dt = jump(math.radians(45), 3., v, T, B, yaw=.01, roll=.0); cm, fw, up = pose(c, X); np.savez(f'out/bl/jump/{n}{tag}.npz', X=X.astype('f4'), A=A, W=AW, dt=dt, cm=cm, fw=fw, up=up, v=v, sh=sh, sy=sy); vel = np.gradient(cm, dt, axis=0); sp = np.linalg.norm(vel, axis=1); k = cm[:, 2].argmax(); e = E[:, 0] + E[:, 1]
    g = np.where((X[:, :, 2].min(1) < .1) & (np.arange(len(cm)) > k))[0]; g = g[0] if len(g) else -1; m = min(max(boxd(*map(float, X[t, a_]), np.array(b))[0] * -1 for b in B for a_ in range(0, c['n'], 5)) * -1 for t in range(0, len(X), 12)); st = np.arange(0, T, T / 14)
    print(n, tag, v, f'apex {cm[k, 2]:.1f} at x {cm[k, 0]:.0f} t {k * dt:.1f}; closest to it {m:.2f} m; touches down x {cm[g, 0]:.0f} t {g * dt:.1f} at {sp[g - 3] * 3.6:.0f} km/h; end x {cm[-1, 0]:.0f} y {cm[-1, 1]:.1f} v {sp[-2]:.1f} up.z {up[-1, 2]:.2f} wheels {AW[-1, :, 3]} E {e.max() / e[0]:.3f} snapped {int(E[0, 2] - E[-1, 2])}'); print('  ', ' '.join(f'{t:.1f}:({cm[i, 0]:.0f},{cm[i, 1]:.0f},{cm[i, 2]:.1f}|{sp[i]:.0f}|{up[i, 2]:.1f})' for t in st for i in [int(t / dt)]))
