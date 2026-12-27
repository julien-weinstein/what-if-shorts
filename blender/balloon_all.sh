#!/bin/bash
# everything for #191: remaining simulations (two at a time), rendering as each one finishes, then the film.  Safe to start again after a restart.
cd /home/user/what-if-shorts; export NUMBA_NUM_THREADS=2; rm -f out/wb/f/*.lock out/wb/f/*.tmp.jpg
one() { [ -e out/wb/$1.ok ] || { python3 blender/balloon_sim.py $1 $2 >> out/wb/$1.log 2>&1 && touch out/wb/$1.ok; }; }
one car 60 & A=$!; one bowl 72 & B=$!; for w in a b; do WK=$w bash blender/balloon_worker.sh & done; wait $A $B
for w in c d; do WK=$w bash blender/balloon_worker.sh & done; wait; ls out/wb/f/*.jpg | wc -l
