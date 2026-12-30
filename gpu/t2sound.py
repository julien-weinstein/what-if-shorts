# Sound of long-form #15: recordings only, each blow starts where the picture shows it.   (python3 gpu/t2post.py sound)
import t2post as P, t2film as F; from realmix import mix
def make():
    o = dict; C = []; S = P.S; BY = P.BY; Z = lambda i: BY[i]['t'] + BY[i]['n'] / 30; B = lambda i: BY[i]['t']; end = lambda sc: max(Z(s['id']) for s in S if s['scene'] == sc)
    for n, ch, a, b, ws, at in P.voices(): C.append((at - .04, f'long/two-trains/vo/{ch}.mp3', 1, o(at=max(0, a - .04), len=b - a + .16, fade_in=.02, fade_out=.06, rms=-16.5, voice=1)))
    def bed(n, a, b, db, **k): C.append((a, n, 1, o(len=b - a + .15, rms=db, flat=1, fade_in=k.pop('fi', .1), fade_out=k.pop('fo', .15), **k)))
    def ev(n, t, db, L, **k):      # an event, and once more without its lowest part, so that a phone plays it too
        q = {a: v for a, v in k.items() if a not in ('fi', 'fo')}; e = o(fade_in=k.get('fi', .005), fade_out=k.get('fo', .8)); C.append((t, n, 1, o(len=L, rms=db, **e, **q))); C.append((t, n, 1, o(len=L, rms=db - 3, hp=220, **e, **q)))
    def run(n, a, b, db, **k):      # a long event without a gap
        t = a; q = k.pop('step', 5.5)
        while t < b - .3: ev(n, t, db, min(q + .9, b - t + .25), fi=.02 if t == a else .7, fo=.7, **k); t += q
    hit = lambda i: BY[i]['t'] - BY[i]['f0'] / BY[i]['rate'] / 30      # the trains touch
    arr = lambda i: BY[i]['t'] + max(0., (P.ARR[BY[i]['set']] - BY[i]['f0']) / BY[i]['rate'] / 30)      # the front arrives
    # title and map
    ev('tr_crash1', hit('title_0') - .45, -12, 1.8, fo=.2); ev('tr_towers', B('title_1'), -12, 1.6, at=1.8, fo=.12); ev('tr_boom', B('title_2'), -12, 1.9, fo=.3); bed('tr_far', B('title_2'), B('map_0'), -20); bed('fc_drive', B('map_0'), B('a50_0'), -27, hp=60); ev('tr_horn', B('map_0') + .2, -24, 3.2, fo=.6); ev('tr_horn', B('map_0') + 2.1, -25, 3.2, rate=.88, fo=.6)
    # the trains: horn and wheels, blow, wreck. Bigger recordings and lower playback as the speed doubles
    for k, (sc, n, on, db, rt, L) in enumerate((('a50', 'tr_crash1', .45, -13, 1., 7.), ('a100', 'tr_crash1', .4, -12, .9, 7.), ('a200', 'tr_crash2', 2.5, -12, 1., 5.), ('a400', 'tr_crash3', 0., -11, 1., 5.), ('a800', 'tr_crash3', .9, -11, .85, 6.5), ('a1600', 'tr_boom', 0., -10, 1.1, 5.), ('a3200', 'tr_boom', 0., -9, .9, 6.))):
        t = hit(sc + '_0'); bed('tr_field', B(sc + '_0'), end(sc), -36); ev('tr_pass', B(sc + '_0'), -15 if k < 5 else -20, t - B(sc + '_0') + .12, at=.6, fo=.08); k < 4 and ev('tr_horn', B(sc + '_0'), -19, t - B(sc + '_0') + .1, at=.3, fo=.06)
        ev(n, t, db, L, at=on, rate=rt); ev('jj_crash', t, db - 3, 4., at=.25, rate=1 - .04 * k); e = end(sc)
        c = [s for s in S if s['scene'] == sc][2:]
        if k < 5: run('jj_scrape', t + .6, min(e, t + 4.5), -21 + k * .4, rate=.9); [ev(('tr_crash1', 'tr_crash2', 'jj_metal', 'tr_crash3')[(j + k) % 4], s['t'], -15, s['n'] / 30 + .1, at=(1.2, 2.6, .8, .9)[(j + k) % 4], rate=.95, fo=.3) for j, s in enumerate(c)]
        else: run('jj_plough', t + .5, e, -18); [ev('jj_metal' if j else 'tr_crash3', s['t'], -15, s['n'] / 30 + .1, at=.8, rate=.85, fo=.3) for j, s in enumerate(c) if s['set'][0] == 't']
        if k in (2, 3, 4): run('kf_roar', t + .8, e, -21)
    ev('tr_far', B('a3200_2') + .05, -13, 3.8, fo=.4)
    # blasts seen from the air: a blow, then a long roll; lower and longer each time
    for k, i in enumerate(('b6400_0', 'b12800_0', 'b25600_0', 'b51200_0', 'b102400_0', 'b409600_0', 'c819_0', 'c6553_0', 'd26_0', 'e419_0')):
        t = hit(i); e = end(i[:-2]) if i not in ('b6400_0', 'b51200_0', 'b409600_0', 'c819_0') else Z(i); r = 1 - .035 * k; ev(('tr_boom', 'bt_blast', 'kf_huge', 'fc_boom')[k % 4], t, -10, e - t + .1, rate=r, fo=.4); run('tr_far', t + .25, e, -14, rate=r); k > 5 and run('tr_planet', t + .3, e, -17, step=8)
    # what the front does where people live
    for sc, i, L in (('b6400', 'b6400_1', (('tr_wind', -11, 1.0, 1.), ('jj_town', -14, .5, 1.))), ('b204800', 'b204800_0', (('tr_wind', -11, 1.0, .92), ('jj_town', -12, .5, .95))), ('c3276', 'c3276_0', (('jj_town', -10, .5, .85), ('tr_wind', -13, 1.1, .85))), ('c13107', 'c13107_0', (('tr_towers', -10, 1.6, 1.), ('jj_down', -12, .4, .9))), ('d104', 'd104_1', (('jj_down', -10, .4, .85), ('tr_towers', -11, 1.6, .9), ('jj_metal', -17, .7, .85))), ('d209', 'd209_0', (('tr_towers', -9, 1.6, .82), ('jj_down', -10, .4, .78), ('jj_metal', -15, .7, .75)))):
        t = arr(i); e = end(sc); bed('co_wind', B(i), t + .2, -24, hp=60)
        t - B(i) > .3 and ev('tr_wind', B(i), -19, t - B(i) + .15, fo=.1)
        for n, db, at, r in L: ev(n, t, db, min(8 / r - at, e - t + .1), at=at, rate=r, fo=.3); run(n, t + 5.5, e, db - 1, at=at + .6, rate=r)
        ev('bt_hit', t, -13, 1.6); run('tr_far', t, e, -20)
        for s in [s for s in S if s['scene'] == sc and s['t'] > t + 1.]: ev('jj_crash', s['t'] + .1, -15, 2.4, at=.25, rate=.85)
    t = arr('c819_1'); bed('co_city', B('c819_1'), Z('c819_1'), -27); ev('bt_hit', t, -13, 1.6); ev('tr_glass', t + .05, -14, Z('c819_1') - t + .1, lp=5200, fo=.4); ev('fc_windows', t + 1.3, -18, Z('c819_1') - t - 1.2, lp=5200, fo=.4)
    bed('co_city', B('c1638_0'), Z('c1638_0'), -25); ev('tr_far', B('c1638_0') + .8, -17, Z('c1638_0') - B('c1638_0') - .7, rate=.8, fi=.9, fo=.3)
    run('tr_far', B('d52_0'), end('d52'), -13, rate=.8); run('jj_plough', B('d52_0'), end('d52'), -15); run('tr_far', B('d104_0'), Z('d104_0'), -15, rate=.8); run('jj_plough', B('d104_0'), Z('d104_0'), -17); run('jj_mount', B('b102400_1'), Z('b102400_1'), -17)
    for i in ('b51200_1', 'b409600_1'): bed('fc_drive', B(i), Z(i), -25, hp=60); ev('fc_pass', B(i) + .3, -18, 2.2)
    # the last one: everything goes quiet, then the blow
    bed('tr_field', B('e838_0'), B('e838_1') + .05, -27, fo=.05); ev('tr_horn', B('e838_0') + .3, -27, 3., rate=.9, fo=1.)
    t = B('e838_1') + .02; ev('jj_impact', t, -7, 7., rate=.7); ev('tr_boom', t, -8, 6.5, rate=.6); run('tr_planet', t + .3, Z('e838c_1'), -13, step=8); run('tr_far', t + 1.5, Z('e838b_1'), -15, rate=.7); run('jj_mount', B('e838b_1'), Z('e838c_0'), -16, rate=.75); bed('tr_sky', B('e838c_0'), TT(), -21, hp=60, fo=2.); bed('fc_sky', B('e838c_1') - .1, TT(), -24, hp=60, fo=2.); run('tr_far', B('e838c_0'), Z('e838c_1'), -17, rate=.6)
    bed('co_wind', 0, TT(), -30, hp=450, at=2.7, rate=.83)      # always something a phone can play
    mix(C, TT(), 'out/tt/mix.wav')
TT = lambda: P.TOTAL
