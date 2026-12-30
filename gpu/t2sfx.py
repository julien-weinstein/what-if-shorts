# Sounds of long-form #15: buy, then measure how bright each is (share of energy above 2 kHz)
import os, sys; os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path[:0] = ['cine', 'gpu']
from concurrent.futures import ThreadPoolExecutor as T; from sfxgen import gen; from jsfx import bright, D; import numpy as np
L = dict(tr_pass=(5, 'Heavy freight train with diesel locomotive rushing closer at speed, deep rumble of engine and wheels on rails, horn blaring, realistic recording, no music'),
 tr_horn=(4, 'Two freight train horns blaring at the same time, long desperate blast, outdoors, realistic, no music'),
 tr_crash1=(7, 'Two freight trains colliding head-on at moderate speed, one massive heavy steel crunch, then freight cars slamming into each other one after another, ' + D),
 tr_crash2=(8, 'High speed train collision, colossal steel impact, wagons crumpling, tumbling and thudding into the ground, ' + D),
 tr_crash3=(8, 'Gigantic violent train crash with a fuel fireball, thick deep explosion and heavy steel wreckage slamming down, ' + D),
 tr_boom=(8, 'Enormous explosion close by, extremely heavy blow followed by deep long rolling thunder and falling earth, realistic, no music'),
 tr_far=(10, 'Gigantic nuclear explosion heard from many kilometers away, deep sustained rolling roar, realistic field recording, no music'),
 tr_wind=(8, 'Shock wave hitting a farmhouse, sudden violent blast of air, timber walls splintering and roof torn away, ' + D),
 tr_towers=(9, 'Blast wave hitting a downtown, skyscrapers breaking apart, deep concrete crushing and steel tearing, roaring wind, ' + D),
 tr_glass=(6, 'Hundreds of office tower windows shattering at once from a pressure wave, dull heavy thump first, then a wide cascade of breaking glass far below, city street, realistic, no music'),
 tr_planet=(12, 'Deep planetary roar, endless extremely low rumbling firestorm and grinding earth, immense, realistic, no music, no riser'),
 tr_field=(8, 'Quiet Ohio farm field in summer, light wind in grass, crickets and a few distant birds, no music'),
 tr_sky=(8, 'Vast firestorm sky, hot wind roaring steadily over an open field, faint distant thunder, realistic, no music'))
if __name__ == '__main__':
    with T(4) as e: list(e.map(lambda n: gen(n, *L[n]), L))
    for n in L: a, b, r = bright(n); print(f'{n:10s} above 2 kHz {a * 100:5.1f} %   below 150 Hz {b * 100:5.1f} %   level {20 * np.log10(r + 1e-9):.0f} dB')
