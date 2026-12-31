# Sound of long-form #16: recordings only, each blow starts where the picture shows it.   (python3 gpu/nbpost.py sound)
import numpy as np, nbpost as P, nbfilm as F, nbglobe as G; from realmix import mix, pause
def make():
    o = dict; C = []; S = P.S; BY = P.BY; TT = P.TOTAL; Z = lambda i: BY[i]['t'] + BY[i]['n'] / 30; B = lambda i: BY[i]['t']; end = lambda sc: max(Z(s['id']) for s in S if s['scene'] == sc); beg = lambda sc: min(s['t'] for s in S if s['scene'] == sc)
    VV = P.voices()
    for i, (n, ch, a, b, ws, at) in enumerate(VV):      # cut the narration only where it is silent
        p = f'long/blast/vo/{ch}.mp3'; q = [v for v in VV if v[1] == ch]; j = q.index(VV[i]); A = pause(p, q[j - 1][3] - .02, a + .2) if j else 0.; E = pause(p, b - .02, q[j + 1][2] + .2) if j + 1 < len(q) else b + .4; C.append((at - a + A, p, 1, o(at=A, len=E - A, fade_in=.012, fade_out=.03, rms=-16.5, voice=1)))
    def bed(n, a, b, db, **k): C.append((a, n, 1, o(len=b - a + .15, rms=db, flat=1, fade_in=k.pop('fi', .1), fade_out=k.pop('fo', .15), **k)))
    def ev(n, t, db, L, **k):      # an event, and once more without its lowest part, so that a phone plays it too
        q = {a: v for a, v in k.items() if a not in ('fi', 'fo')}; e = o(fade_in=k.get('fi', .005), fade_out=k.get('fo', .8)); C.append((t, n, 1, o(len=L, rms=db, **e, **q))); C.append((t, n, 1, o(len=L, rms=db - 2, hp=220, **e, **q)))
    def run(n, a, b, db, **k):      # a long event without a gap
        t = a; q = k.pop('step', 6.)
        while t < b - .3: ev(n, t, db, min(q + 1.2, b - t + .25), fi=.02 if t == a else 1.2, fo=1.2 if t + q < b - .3 else .25, flat=1, soft=1, **k); t += q      # even and overlapping, so that a repeat is not heard as a jump
    hit = lambda i: BY[i]['t'] - BY[i]['f0'] / BY[i]['rate'] / 30      # the front reaches the middle
    # title
    ev('nb_front', 0, -11, 1.35, fo=.15); ev('nb_steel', B('title_1'), -11, 1.3, at=1., fo=.15); ev('nb_bomb', B('title_2'), -13, 1.5, at=.3, rate=.8, fo=.3)
    # the bomb: a city morning, the flash without a sound of its own, then the blow
    bed('co_city', B('ny_0'), hit('ny_0') + .1, -24); t = hit('ny_0'); ev('nb_bomb', t, -8, 9.5, rate=1., fo=1.5); ev('bt_blast', t + .05, -11, 5.); run('tr_far', t + 2., end('ny'), -15); 
    a, e = B('real_0'), Z('real_0'); fade = lambda x: 10 ** (-1.0 * np.clip(x / (e - a), 0, 1)); [bed(n, a, e, db, env=fade, fi=.3, fo=.3, **k) for n, db, k in (('tr_far', -15, {}), ('nb_bomb', -18, dict(at=3., rate=.8)), ('nb_wind', -19, dict(rate=.8)))]      # a real blast: louder at first, then almost nothing
    a, e = B('rule_0'), end('rule'); ev('nb_front', a, -13, 4., rate=.9, fo=1.5); run('tr_far', a, e, -16); run('nb_bomb', a, e, -19, at=3., rate=.8, step=7.); bed('nb_wind', a, e, -19, rate=.8)      # this one: loud, and it stays loud
    # where the front arrives: the place itself, the front rushing closer, the blow, then what breaks
    T = dict(lev=('fc_suburb', 'lev_1', (('tr_wind', -11, 1.0, 1.), ('fc_house', -12, .3, .9), ('jj_town', -14, .5, 1.))),
             chi=('co_city', 'chi_1', (('tr_towers', -10, 1.6, .95), ('jj_down', -11, .4, .9), ('fc_glasstower', -17, .2, .85))),
             sfo=('co_wind', 'sfo_1', (('nb_bridge', -9, .2, 1.), ('nb_steel', -13, .6, .85), ('jj_metal', -17, .7, .8))),
             par=('co_city', 'par_1', (('nb_steel', -10, .3, 1.), ('jj_town', -13, .5, .9), ('jj_metal', -17, .7, .85))),
             tun=('tr_field', 'tun_1', (('nb_forest2', -9, .2, .95), ('co_plank', -18, .2, .7))),
             giz=('co_wind', 'giz_1', (('nb_stone', -9, .2, .9), ('fc_stone', -14, .2, .8))),
             dxb=('co_city', 'dxb_1', (('tr_towers', -10, 1.6, .85), ('jj_down', -11, .4, .8), ('nb_steel', -14, 1., .8))),
             eve=('co_wind', 'eve_1', (('nb_snow', -9, .3, .95), ('jj_mount', -14, .5, .85))),
             per=('co_city', 'per_1', (('jj_down', -9, .4, .78), ('tr_towers', -11, 1.6, .8), ('nb_stone', -16, .5, .7))))
    for k, (sc, (amb, i, L)) in enumerate(T.items()):
        a, t, e = beg(sc), hit(i), end(sc); bed(amb, a, t + .15, -27 if amb != 'tr_field' else -30, hp=60); ev('nb_wind', a, -21, min(t - a, 9.) + .2, fi=min(1.6, t - a), fo=.08, rate=.8); ev('nb_front', t, -8, min(7.5, e - t + .1), rate=1 - .02 * k, fo=.4); ev('bt_hit', t, -12, 1.6); bed('nb_wind', t, e, -19, rate=.95 - .02 * k)
        for n, db, at, r in L: ev(n, t + .12, db, min(8 / r - at, e - t + .1), at=at, rate=r, fo=.3); run(n, t + 5.6, e, db - 1, at=at + .6, rate=r)
        for s in [s for s in S if s['scene'] == sc and s['t'] > t + 1.]: ev(L[0][0], s['t'] + .05, -13, 2.6, at=L[0][2] + 1.1, rate=L[0][3] * .92, fo=.6)
    t, e = beg('gizb'), end('gizb'); bed('nb_wind', t, e, -19, rate=.86, fi=.05); ev('nb_stone', t, -11, e - t + .1, at=1.6, rate=.85, fi=.05, fo=.4); ev('fc_stone', t + 1.1, -14, 2.8, at=.4, rate=.75)      # the pyramid afterwards
    # the airliner and the fastest jet
    t = hit('jet_1'); bed('fc_jet', beg('jet'), t + .1, -21); ev('nb_wind', beg('jet'), -21, t - beg('jet') + .1, fi=2.2, fo=.08); ev('nb_front', t, -9, 5., rate=1.1); run('nb_plane', t + .05, end('jet'), -10, step=4.6); ev('jj_metal', t + .5, -14, 5., rate=.95); ev('jj_crash', B('jet_2'), -15, 3., at=.25, rate=.9); bed('nb_wind', t, end('jet'), -19)
    ev('fc_pass', beg('sr') + .1, -13, 3., rate=.9); bed('fc_jet', beg('sr'), end('sr'), -20, rate=.8); bed('nb_bomb', beg('sr'), end('sr'), -25, at=3., rate=.8, lp=900)
    # from space: the roll of the wave, slow and low
    for sc in ('sea', 'ring', 'back'): run('tr_far', beg(sc), end(sc), -17, rate=.75); bed('nb_wind', beg(sc), end(sc), -23, rate=.7)
    run('tr_far', B('end_0'), B('end_1'), -17, rate=.75); m = B('end_1') + (G.HALF - BY['end_1']['f0']) / BY['end_1']['rate'] / 30; bed('nb_wind', B('end_0'), m, -20, rate=.8, fo=.06); ev('nb_bomb', m, -8, 7., rate=.8, fo=2.); ev('bt_blast', m, -10, 5., rate=.8); run('tr_planet', m + .4, end('end') + .5, -17, step=8)
    m = B('back_2') + (2 * G.HALF - BY['back_2']['f0']) / BY['back_2']['rate'] / 30; ev('nb_bomb', m, -8, TT - m + .1, rate=.75, fo=.5); ev('bt_blast', m, -10, TT - m, rate=.75, fo=.5)
    bed('co_wind', 0, TT, -27, hp=450, at=2.7, rate=.83)      # always something a phone can play
    mix(C, TT, 'out/nb/mix.wav')
