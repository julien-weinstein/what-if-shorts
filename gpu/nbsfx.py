# Sounds of long-form #16: buy, then measure how bright each is (share of energy above 2 kHz)      python3 gpu/nbsfx.py
import os, sys; os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path[:0] = ['cine', 'gpu']
from concurrent.futures import ThreadPoolExecutor as T; from sfxgen import gen; from jsfx import bright, D; import numpy as np
L = dict(nb_bomb=(12, 'Gigantic thermonuclear explosion, instant crushing blow, then an immense deep sustained roar that keeps rolling, heavy and dense, realistic, no music, no riser'),
 nb_front=(8, 'Supersonic shock wave slamming into a city, one violent crack like thunder right overhead, then a ferocious sustained hurricane roar, ' + D),
 nb_wind=(10, 'Extreme sustained supersonic wind roaring, thick deep pressure, debris-laden storm passing around you, realistic, constant, no music'),
 nb_steel=(8, 'Giant steel lattice tower being ripped apart by extreme wind, deep groaning girders bending and snapping, heavy steel beams breaking, ' + D),
 nb_bridge=(8, 'Enormous suspension bridge failing, thick steel cables snapping with deep booming twangs, road deck tearing apart, ' + D),
 nb_forest2=(8, 'Thick heavy tree trunks breaking and falling, deep low wooden cracks and ground-shaking thuds, roaring storm wind, ' + D),
 nb_stone=(8, 'Huge limestone blocks torn loose and tumbling, tonnes of rock grinding and slamming, deep heavy thuds, ' + D),
 nb_plane=(6, 'Airliner fuselage crushed like a can, deep metal hull buckling and tearing apart in the air, roaring wind, ' + D),
 nb_snow=(9, 'Colossal avalanche of snow and ice torn off a mountain, deep thundering roar with howling wind, realistic, no music'))
if __name__ == '__main__':
    with T(3) as e: list(e.map(lambda n: gen(n, *L[n]), L))
    for n in L: a, b, r = bright(n); print(f'{n:10s} above 2 kHz {a * 100:5.1f} %   below 150 Hz {b * 100:5.1f} %   level {20 * np.log10(r + 1e-9):.0f} dB')
