# Sounds of long-form #14 and Short #201: buy, then measure how bright each is (share of energy above 2 kHz)
import os, sys, subprocess; os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path[:0] = ['cine']
import numpy as np; from concurrent.futures import ThreadPoolExecutor as T; from sfxgen import gen
D = 'heavy, dense, deep, realistic recording, no music, no metal ringing, no small debris clinks'
L = dict(jj_glide=(8, 'Huge jet airliner gliding low overhead with engines off, deep rushing air, wide low wind roar, no engine whine, realistic, no music'),
 jj_touch=(3, 'Airliner belly landing without wheels, one massive heavy thump of the fuselage hitting the runway, then deep grinding, ' + D),
 jj_scrape=(10, 'Airliner fuselage sliding on concrete runway, continuous deep heavy metal grinding and rumbling, low pitched, constant, ' + D),
 jj_crash=(6, 'Airliner sliding into warehouses, big sheet steel walls crumpling and tearing, heavy structural crash, deep, ' + D),
 jj_town=(9, 'Enormous object ploughing through rows of houses, continuous splintering timber and collapsing brick walls, deep and heavy, close, ' + D),
 jj_metal=(8, 'Gigantic steel hull buckling and tearing apart, very deep low metal groans and slow heavy tearing, like a ship breaking in two, ' + D),
 jj_down=(10, 'Skyscrapers being smashed and collapsing one after another, deep concrete crushing, continuous avalanche of rubble, ' + D),
 jj_mount=(9, 'Mountain rock face shattering, giant landslide, huge boulders cracking and tumbling, very deep, ' + D),
 jj_plough=(10, 'Ground being torn open by something kilometers wide, deep continuous earth-shaking grinding roar, distant and immense, ' + D),
 jj_impact=(8, 'Immense distant impact, single extremely deep thunderous blow followed by long rolling low thunder, realistic, no music, no riser'),
 tp_groan=(7, 'Skyscraper steel frame slowly bending and groaning before falling, deep creaks and snapping beams, ' + D),
 tp_fall=(6, 'Whole skyscraper falling over through the air, deep growing rush of air and breaking structure, ' + D),
 tp_land=(9, 'A skyscraper falling flat onto city buildings, one enormous heavy crash and long concrete collapse, very deep, ' + D))
def bright(n): x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'out/sfx/{n}.mp3', '-ac', '1', '-ar', '44100', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4'); P = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / 44100); return P[f > 2000].sum() / P.sum(), P[f < 150].sum() / P.sum(), np.sqrt((x * x).mean())
if __name__ == '__main__':
    with T(4) as e: list(e.map(lambda n: gen(n, *L[n]), L))
    for n in L: a, b, r = bright(n); print(f'{n:10s} above 2 kHz {a * 100:5.1f} %   below 150 Hz {b * 100:5.1f} %   level {20 * np.log10(r + 1e-9):.0f} dB')
