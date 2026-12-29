"""New recordings for long-form #13 and how much of each lies above 2 kHz (concrete, stone, earth: under 10 %; wood and sheet metal: under 30 %; glass may be bright)."""
import sys; sys.path[:0] = ['cine']
import numpy as np; from sfxgen import gen; from realmix import load
from concurrent.futures import ThreadPoolExecutor
N = 'heavy, dense, deep, realistic field recording, no metal ringing, no small debris clinks, no music'
L = [('fc_drive', 8, 'Family car driving fast on an asphalt road, recorded from just behind the car: low tyre roar, engine and wind, steady, no music'),
 ('fc_fast', 8, 'Car at racing speed close by, very loud steady low wind roar and tyre rumble, continuous, no music'),
 ('fc_cars', 7, 'A car ploughs through a row of parked cars one after another: six heavy body thuds, car bodies crumpling, tyres scraping, ' + N),
 ('fc_house', 6, 'A car crashes straight through a wooden house: big timber beams snap, walls burst, roof boards crash down, ' + N),
 ('fc_market', 6, 'A car crashes through supermarket shelves at high speed: rows of heavy shelving toppling, boxes thudding, roof rattling, ' + N),
 ('fc_jet', 7, 'The hull of a jumbo jet is ripped open from nose to tail: one long deep tearing of thick sheet metal with low groaning, ' + N),
 ('fc_train', 7, 'Freight train wagons smashed apart by an enormous impact: five deep steel slams in a row, then wagons grinding and falling over, ' + N),
 ('fc_boom', 5, 'Sonic boom of a very low fast jet in a city street: one hard double crack, then deep rolling echo between buildings, no music'),
 ('fc_windows', 6, 'All the shop windows of a street burst at the same moment, large panes of glass crash onto the pavement, realistic field recording, no music'),
 ('fc_wall', 6, 'A thick concrete wall is punched through by a giant projectile: one massive deep crack and thud, then heavy concrete blocks tumbling down, ' + N),
 ('fc_glasstower', 7, 'Deep explosion at the foot of a skyscraper, its whole glass front bursts and falls, heard from two streets away, low and heavy, no music'),
 ('fc_collapse', 11, 'A forty floor concrete skyscraper collapses: deep continuous roar growing louder, floors slamming down one after another, the ground shaking, ' + N),
 ('fc_suburb', 7, 'A shock wave flattens a whole street of wooden houses: one sharp deep blast, then many timber walls and roofs breaking and crashing down, ' + N),
 ('fc_stone', 9, 'A mountain of huge stone blocks explodes from the inside: gigantic deep blast, low thunder, then very heavy boulders slam into sand, ' + N),
 ('fc_pass', 9, 'One enormous thunder crack directly overhead, then very long deep rolling thunder and collapsing buildings far away, ' + N),
 ('fc_shock', 9, 'The blast wave of a huge distant bomb arrives in a city: a second of rushing air, then an overwhelming deep roar, buildings breaking, ' + N),
 ('fc_sky', 11, 'The whole sky is burning: very deep low roaring fire and distant endless thunder, continuous, no crackle, no music'),
 ('fc_cabin', 9, 'Inside a quiet modern car at steady speed: soft low cabin hum, almost silent, no voices, no music')]
if __name__ == '__main__':
    with ThreadPoolExecutor(4) as P: list(P.map(lambda q: gen(*q), L))
    for n in [q[0] for q in L] + sys.argv[1:]:
        x = load(n).mean(1); P = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / 48000); e = np.sqrt((x[:len(x) // 4800 * 4800].reshape(-1, 4800) ** 2).mean(1)); print(f'{n:14s} above 2 kHz {100 * P[f > 2000].sum() / P.sum():5.1f} %   below 150 Hz {100 * P[f < 150].sum() / P.sum():5.1f} %   loudest at {e.argmax() / 10:.1f} s of {len(x) / 48000:.1f}')
