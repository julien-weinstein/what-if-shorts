# Sound of long-form #17: recordings only; every blow starts where the picture shows it.   (python3 gpu/oxpost.py sound)
import numpy as np, oxpost as P; from realmix import mix, pause
def make():
    o = dict; C = []; S = P.S; BY = P.BY; TT = P.TOTAL; Z = lambda i: BY[i]['t'] + BY[i]['n'] / 30; B = lambda i: BY[i]['t']; end = lambda sc: max(Z(s['id']) for s in S if s['scene'] == sc); beg = lambda sc: min(s['t'] for s in S if s['scene'] == sc); VV = P.voices()
    for i, (n, ch, a, b, ws, at) in enumerate(VV):      # cut the narration only where it is silent
        p = f'long/oxygen/vo/{ch}.mp3'; q = [v for v in VV if v[1] == ch]; j = q.index(VV[i]); A = pause(p, q[j - 1][3] - .02, a + .2) if j else 0.; E = pause(p, b - .02, q[j + 1][2] + .2) if j + 1 < len(q) else b + .4; C.append((at - a + A, p, 1, o(at=A, len=E - A, fade_in=.012, fade_out=.03, rms=-16.5, voice=1)))
    def bed(n, a, b, db, **k): C.append((a, n, 1, o(len=b - a + .15, rms=db, flat=1, fade_in=k.pop('fi', .1), fade_out=k.pop('fo', .15), **k)))
    def ev(n, t, db, L, **k):      # an event, and once more without its lowest part, so that a phone plays it too
        q = {a: v for a, v in k.items() if a not in ('fi', 'fo')}; e = o(fade_in=k.get('fi', .005), fade_out=k.get('fo', .8)); C.append((t, n, 1, o(len=L, rms=db, **e, **q))); C.append((t, n, 1, o(len=L, rms=db - 2, hp=220, **e, **q)))
    def run(n, a, b, db, **k):
        t = a; q = k.pop('step', 6.)
        while t < b - .3: ev(n, t, db, min(q + 1.2, b - t + .25), fi=.02 if t == a else 1.2, fo=1.2 if t + q < b - .3 else .25, flat=1, soft=1, **k); t += q
    def flare(a, b, db=-15, rate=1.): ev('ox_flare', a, db, b - a, fi=max(.05, (b - a) * .7), fo=.03, rate=rate)      # the thing starts to burn white; cut dead by the blow
    # title: downtown goes
    t = B('title_0') + .35 / .8; bed('co_city', 0, t, -21, fo=.02, fi=.01); ev('nb_bomb', t, -10, Z('title_0') - t + .1, fo=.12); ev('ox_blast', t, -12, Z('title_0') - t + .1, fo=.12)
    # the atom: almost nothing, a soft room, one knock when the ninth proton lands, then it lets go
    r = BY['rule_0']; at = lambda x: r['t'] + (x - r['f0']) / r['rate'] / 30; bed('co_air', B('rule_0'), Z('rule_0'), -30); ev('bt_hit', at(4.6), -17, 1.4, rate=1.1); ev('ox_flare', at(9.9), -15, Z('rule_0') - at(9.9) + .05, fi=.25, fo=.03)
    # kitchen
    bed('ox_kitchen', B('rule_1'), Z('drop_0'), -29, hp=70); flare(Z('drop_0') - .55, Z('drop_0'), -17); t = B('dropb_0'); ev('kf_burst', t, -10, 2.4, fo=.6); run('ox_flare', t, end('dropb'), -14, rate=.92); run('wd_fire', t + .3, end('dropb'), -16, rate=.9); run('ox_roar', t + .5, end('dropb'), -17); bed('ox_house', B('dropb_1'), end('dropb'), -20)
    run('ox_house', beg('house'), end('house'), -11); bed('kf_roar', beg('house'), end('house'), -20, hp=60)
    def blast(sc, amb, prop, L, db=-9, rate=1., tail='ox_roar'):      # quiet place, white glare, blow, wreckage, fire
        a, m, e = beg(sc), beg(sc + 'b'), end(sc + 'b'); bed(amb, a, m, -27, hp=60, fo=.02); flare(m - prop, m, -15, .9)
        ev('nb_front', m, db, min(6., e - m + .1), rate=rate, fo=.4); ev('nb_bomb', m, db - 1, min(9., e - m + .1), rate=rate, fo=.4); ev('bt_blast', m, db - 3, min(5., e - m), rate=rate)
        for n, d, q, r_, x in L: ev(n, m + d, q, min(8 / r_ - x, e - m - d + .1), at=x, rate=r_, fo=.35)
        run(tail, m + 1.2, e, -15, rate=rate); [ev(L[0][0], s['t'] + .04, -13, 2.8, at=1.2 + L[0][4], rate=L[0][3] * .93, fo=.7) for s in S if s['scene'] == sc + 'b' and s['t'] > m + 1]
    blast('glass', 'co_garden', .3, (('ox_blast', .1, -10, 1., 0.), ('fc_house', .5, -13, .9, .3)))
    blast('melon', 'co_birds', .3, (('fc_stone', .15, -12, .9, .2), ('nb_steel', 1.1, -10, .95, .3), ('jj_town', .6, -14, .95, .5)), rate=.96)
    blast('you', 'ox_street', .75, (('tr_towers', .25, -10, .95, 1.6), ('jj_down', .5, -11, .85, .4), ('ox_blast', .1, -14, .8, .4)), rate=.92)
    blast('pool', 'ox_pool', .4, (('sp_blast', .1, -12, .8, 0.), ('tr_far', .6, -13, .85, 0.)), rate=.86, tail='tr_far')
    blast('burj', 'co_city', 2.2, (('nb_stone', .1, -12, .8, .2), ('tr_far', .6, -13, .8, 0.)), rate=.82, tail='tr_far')
    blast('peak', 'co_wind', 1.6, (('ox_ice', .0, -10, .85, 0.), ('jj_mount' if P.os.path.exists('out/sfx/jj_mount.mp3') else 'nb_stone', .8, -13, .8, .4)), rate=.80, tail='tr_planet'); ev('ox_ice', beg('peak') + 1.4, -16, beg('peakb') - beg('peak') - 1.4, fi=.6, fo=.05, rate=.9)
    blast('lake', 'co_wind', 1.1, (('tr_planet', .1, -11, .9, 0.), ('nb_stone', .5, -14, .75, .4)), rate=.78, tail='tr_planet')
    # everything: the glow spreads for seven seconds, then the planet goes
    a, m, e = beg('all'), beg('allb'), end('allb'); bed('co_air', a, m, -28, fo=.02); run('ox_ice', a + 1.6, m, -18, rate=.8); ev('ox_flare', a + 2., -16, m - a - 2., fi=3.5, fo=.02, rate=.8, flat=1); ev('nb_front', m, -7, 6., rate=.72, fo=1.); ev('nb_bomb', m, -8, e - m + .1, rate=.72, fo=.4); ev('bt_blast', m, -10, 5., rate=.72); run('tr_planet', m + .3, e, -11, rate=.9); run('ox_roar', m + 1., e, -13, rate=.75)
    # afterwards: quiet; one soft knock when it turns back into oxygen
    x = beg('twist'); r = BY['twist_0']; bed('co_air', x, B('twist_2'), -26, fi=.1); ev('bt_hit', r['t'] + (11.55 - 6.2) / r['rate'] / 30, -18, 1.4, rate=1.2); run('tr_planet', B('twist_2'), TT, -17, rate=.75); run('ox_roar', B('twist_2'), TT, -20, rate=.7)
    bed('co_wind', 0, TT, -29, hp=450, at=2.7, rate=.83)      # always something a phone can play
    mix(C, TT, 'out/ox/mix.wav')
