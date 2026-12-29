"""New recordings for Short #200 (steel ball), measured like fsfx.py."""
import sys; sys.path[:0] = ['cine', 'gpu']
import numpy as np; from sfxgen import gen; from realmix import load; from concurrent.futures import ThreadPoolExecutor
N = 'heavy, dense, deep, realistic field recording, no metal ringing, no small debris clinks, no music'
L = [('ba_roll', 7, 'A gigantic solid steel ball weighing thousands of tonnes rolls over the ground close by: steady deep grinding ground rumble, continuous, ' + N),
 ('ba_brick', 6, 'A brick house is crushed by a gigantic wrecking ball: deep thud, brick walls burst and collapse, roof beams snap, bricks pour down in a heavy pile, ' + N),
 ('ba_bunk', 7, 'A massive concrete bunker is smashed by a huge projectile: one enormous deep crack, then very heavy concrete slabs slam onto sand, ' + N)]
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as P: list(P.map(lambda q: gen(*q), L))
    for n in [q[0] for q in L]: x = load(n).mean(1); P = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / 48000); e = np.sqrt((x[:len(x) // 4800 * 4800].reshape(-1, 4800) ** 2).mean(1)); print(f'{n:14s} above 2 kHz {100 * P[f > 2000].sum() / P.sum():5.1f} %   below 150 Hz {100 * P[f < 150].sum() / P.sum():5.1f} %   loudest at {e.argmax() / 10:.1f} s')
