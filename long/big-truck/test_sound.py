# Sound of the test clip, from what the simulation does: film second 0 = saved step 75 (1/30 s each). Wheels touch at step ~120 (1.5 s).
# Real distance: the first camera stands 12 km away, so the bang would arrive 35 s late; films don't wait for that, and neither does this one.
import sys; sys.path.insert(0, 'cine'); import numpy as np; from realmix import mix
T = 346 / 30; hit = 1.5; C = []
def both(t, n, db, **o):      # a phone plays nothing below about 150 Hz: the same recording once more, only its upper part, brought up
    C.append((t, n, 1., dict(rms=db, **o))); C.append((t, n, 1., dict(o, hp=220, rms=db - 5)))
both(-.2, 'bt_fall', -17, len=3.0, fade_in=1.2, fade_out=.8)
both(hit, 'bt_blast', -14, fade_out=2.5); both(hit + .05, 'bt_hit', -13, fade_out=3.)
both(hit + 1.0, 'bt_city', -17, flat=1, len=8.8, fade_in=1.2, fade_out=2.)
both(hit + 2.4, 'bt_metal', -16, at=0., len=2.4, fade_in=.2, fade_out=.7); both(hit + 5.0, 'bt_metal', -14, at=4.3, len=2.6, fade_in=.2, fade_out=.8)
both(0, 'bt_after', -25, flat=1, len=T, fade_in=.3, fade_out=.4)
mix(C, T, sys.argv[1])
