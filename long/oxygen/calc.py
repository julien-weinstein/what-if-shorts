"""Numbers of long-form #17: every oxygen nucleus suddenly has one more proton.   python3 long/oxygen/calc.py
O-16 + p (+ an electron) = fluorine-17. It decays back to oxygen-17 (stable) by giving off a positron: half-life 64.5 s, Q = 2.76 MeV, of which about 1 MeV leaves as a neutrino."""
import math
MEV = 1.602e-13; NA = 6.022e23; E1 = 1.76 * MEV; LAM = math.log(2) / 64.5; KT = 4.184e12; EARTH = 2.24e32
def out(name, kgO):
    n = kgO / .015995 * NA; E = n * E1; P = E * LAM; print(f'{name:34s} O {kgO:9.3g} kg   total {E:8.3g} J = {E / KT:9.3g} kt   first second {P:8.3g} J = {P / KT:9.3g} kt   {E / KT / 15:9.3g} Hiroshimas   {E / KT / 5e4:9.3g} Tsar tests   {E / EARTH:8.2g} of what it takes to blow up the Earth')
W = 16 / 18.015
if __name__ == '__main__':
    out('drop of water, 0.05 g', 5e-5 * W); out('glass of water, 250 g', .25 * W); out('person, 70 kg (43 kg oxygen)', 43); out('swimming pool, 2,500 t', 2.5e6 * W); out('skyscraper, 100,000 t concrete', 1e8 * .5); out('one storm cloud, 500,000 t water', 5e8 * W); out('Lake Michigan, 4,920 km3', 4.92e15 * W); out('all oxygen in the air', 1.19e18); out('all water in the oceans', 1.37e21 * W); out('one breath, 0.5 l (0.15 g)', 1.5e-4)
    for t in (10, 60, 300, 600, 1200): print(f'after {t} s: {100 * (1 - .5 ** (t / 64.5)):.3f} % has turned back into oxygen')
