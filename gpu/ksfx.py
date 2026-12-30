# Fire sounds of Short #202: buy, then measure how bright each is
import jsfx as J; from concurrent.futures import ThreadPoolExecutor as T
D = 'deep, heavy, realistic recording, no music, no metal ringing, no crackling twigs, no small debris clinks'
L = dict(kf_burst=(5, 'Aviation fuel tank bursting into a big fireball, one soft heavy whoomph of igniting fuel then a deep roaring rush of flame, ' + D),
 kf_burst2=(6, 'Several huge fuel tanks igniting one after another, overlapping deep whoomph explosions of petrol, massive rolling fireballs, ' + D),
 kf_roar=(10, 'Enormous kerosene fire burning, constant deep roaring rushing flames like a giant furnace, close, steady, ' + D),
 kf_big=(8, 'Refinery sized fuel explosion heard from a kilometre away, one massive low blast followed by long rolling thunder and a deep roar of fire, ' + D),
 kf_huge=(10, 'Gigantic distant explosion the size of a city, immensely deep blast, long rumbling echo rolling across mountains, roaring wind of the firestorm, ' + D))
if __name__ == '__main__':
    with T(3) as e: list(e.map(lambda n: J.gen(n, *L[n]), L))
    for n in L: a, b, r = J.bright(n); print(f'{n:10s} above 2 kHz {a * 100:5.1f} %   below 150 Hz {b * 100:5.1f} %   level {20 * J.np.log10(r + 1e-9):.0f} dB')
