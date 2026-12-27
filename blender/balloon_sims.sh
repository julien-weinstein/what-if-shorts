#!/bin/bash
# all five water balloons at full detail, two queues side by side (resumable: finished ones are skipped)
cd /home/user/what-if-shorts; export NUMBA_NUM_THREADS=2; one() { [ -e out/wb/$1.ok ] || { python3 blender/balloon_sim.py $1 $2 > out/wb/$1.log 2>&1 && touch out/wb/$1.ok; }; }
(one head 56; one car 60; one house 72) & (one city 80; one bowl 72) & wait; [ $(ls out/wb/*.ok | wc -l) = 5 ] && touch out/wb/SIMS
