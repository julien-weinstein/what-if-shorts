"""Numbers for long-form #18: a concert that keeps getting louder.   python3 long/loud/calc.py
dB = sound pressure level at the front row, 10 m from the speakers; I = 10^(dB/10) pW/m2 through a half sphere of 10 m radius."""
import math
W = lambda L: 10 ** (L / 10 - 12) * 2 * math.pi * 100; TNT = 4.184e9; AIR = 5.15e18; ESC = 11186 ** 2 / 2
if __name__ == '__main__':
    for L in (130, 140, 150, 160, 170, 180, 190, 194, 200, 210, 220, 230, 240, 250, 260, 270, 280, 300, 320, 330):
        w = W(L); print(f'{L} dB  {20e-6 * 10 ** (L / 20) / 1000:10.3g} kPa  {w:9.3g} W = {w / TNT:9.3g} t TNT a second = {w / TNT / 15000:9.3g} Hiroshimas = {w / TNT / 50e6:9.3g} Tsar Bombas = {w / 3e23:8.2g} dinosaur asteroids a second   whole air into space: {AIR * ESC / w:9.3g} s')
    L = 330; t = AIR * ESC / W(L); print('energy to lift all the air off the Earth', f'{AIR * ESC:.3g} J; at 330 dB {t:.0f} s = {t / 60:.1f} min; exactly 8:02 (Stairway to Heaven) at {330 + 10 * math.log10(t / 482):.2f} dB')
    print('130 -> 230 dB: times', f'{W(230) / W(130):.0e}')
