#!/bin/bash
# all five water balloons at full detail, one after the other (resumable: finished ones are skipped)
cd /home/user/what-if-shorts; for a in "head 56" "car 60" "house 72" "bowl 72" "city 80"; do set -- $a; [ -e out/wb/$1.ok ] || { python3 blender/balloon_sim.py $1 $2 > out/wb/$1.log 2>&1 && touch out/wb/$1.ok; }; done; touch out/wb/SIMS
