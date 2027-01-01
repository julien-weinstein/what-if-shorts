"""New recordings for long-form #19 and how bright they are (share of the energy above 2 kHz).   python3 gpu/thsfx.py"""
import sys, os; sys.path[:0] = ['cine']; import numpy as np; from sfxgen import gen; from concurrent.futures import ThreadPoolExecutor as Ex; from realmix import load, SR
Q = 'heavy, dense, deep and close, no metal ringing, no small debris clinks, no music'
L = [('th_table', 4, 'A very heavy solid block drops onto a wooden picnic table which splinters and collapses at once onto stone paving, plates break, thick planks crack, realistic recording, no music'),
 ('th_fall', 3, 'A heavy object falling fast past the microphone from above, deep rushing air getting quickly louder, ends abruptly, no impact, no music'),
 ('th_car', 4, 'An enormous weight slams onto the front of a parked car, steel body crushed flat with one dull violent crunch, windows burst, suspension groans, ' + Q),
 ('th_beam', 3, 'A huge steel girder snaps with one deep bang, then thick steel groans under load, ' + Q),
 ('th_bridge', 8, 'A long steel truss bridge breaks in the middle and crashes down into a canyon, deep groaning steel, then a massive ground shaking impact with long echo off rock walls, ' + Q),
 ('th_floors', 5, 'Something unstoppable punches down through many concrete floors of a skyscraper in rapid succession, a fast series of deep heavy thuds, ' + Q),
 ('th_tower', 9, 'A concrete skyscraper collapses, deep continuous roar of falling concrete and earth shaking rumble, distant perspective, ' + Q),
 ('th_hum', 8, 'A very deep slow pulsating ominous throb, like immense pressure on the ears, air quivering, steady, no music'),
 ('th_side', 7, 'Cars scrape sideways across asphalt and brick walls of houses crumble and slide, heavy dragging and thudding, ' + Q),
 ('th_city', 10, 'Many large buildings tear loose and grind together in the air, huge concrete blocks collide, immense deep roar that keeps growing, ' + Q),
 ('th_throw', 4, 'A very heavy object flies past at tremendous speed, deep powerful whoosh with a low roaring tail, no music'),
 ('th_hole', 4, 'A massive weight punches straight through a street into bedrock, one deep earth shaking blow and rocks falling into a deep shaft, ' + Q),
 ('th_core', 9, 'Deep inside the earth, slow molten rock rumbling and heavy grinding pressure, steady low roar, no music'),
 ('th_earth', 7, 'The ground bursts open, tons of soil and rock are heaved up out of the earth, deep rolling earthquake roar with heavy thuds of falling earth, ' + Q),
 ('th_crack', 6, 'Immense rock under pressure cracks and strains louder and louder, deep booming cracks, about to burst, no music'),
 ('th_bang', 10, 'A cataclysmic explosion, overwhelming deep blast followed by a very long low roar that rolls on and on, no music'),
 ('th_lava', 9, 'A whole landscape of boiling lava heard from far away, deep slow bubbling rumble, steady, no music')]
if __name__ == '__main__':
    list(Ex(4).map(lambda q: gen(*q), L))
    for n, *_ in L: x = load(n).mean(1); f = np.abs(np.fft.rfft(x)) ** 2; h = np.fft.rfftfreq(len(x), 1 / SR); e = np.sqrt(np.convolve(x * x, np.ones(SR // 10) / (SR // 10), 'same')); print(f'{n:10s} {len(x) / SR:4.1f}s  above 2 kHz {f[h > 2000].sum() / f.sum():.0%}  below 150 Hz {f[h < 150].sum() / f.sum():.0%}  loudest at {np.argmax(e) / SR:.1f}s')
