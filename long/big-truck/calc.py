# What a scaled-up monster truck does. Real one: 5,400 kg, 3.5 m tall, 1.7 m tyres; same shape and materials, so mass grows with size cubed.
import math
H0, M0, FOOT, g, HIRO, MT = 3.5, 5400., 6. * 3.7, 9.81, 15e3 * 4.184e9, 4.184e15
print('tall m   mass t     drop m  speed m/s  energy J   Mt TNT  Hiroshimas  ground pressure MPa (tyres)  quake M  air pushed out m/s')
for H in (3.5, 12, 40, 150, 500, 1000, 3000):
    k = H / H0; M = M0 * k ** 3; h = H; v = math.sqrt(2 * g * h); E = M * g * h
    P = M * g / (4 * .25 * k * k) / 1e6                       # four contact patches of 0.25 m2 on the real truck
    mag = (math.log10(E * 1e-3) - 4.8) / 1.5                  # 0.1 % of the energy into seismic waves (assumed), Gutenberg-Richter
    A, per = FOOT * k * k, 2 * (6 + 3.7) * k; gap = .1 * H; u = v * A / (per * gap)   # air squeezed out sideways when the belly is a tenth of its height above ground
    print(f'{H:6} {M/1e3:10.3g} {h:8} {v:8.0f} {E:11.2e} {E/MT:8.3g} {E/HIRO:9.3g} {P:12.2f} {mag:14.1f} {u:12.0f}')
