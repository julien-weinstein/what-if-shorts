#!/bin/bash
# full render of Short #202; safe to start again after a stop
cd "$(dirname "$0")/.."; mkdir -p out/jj/kf out/jj/kc; find out/jj/kf out/jj/kc -name '*.lock' -delete; export OUT=out/jj/kf
for w in 1 2 3; do (for t in 1 2 3; do nice -n 3 /home/user/blender-env/bin/python gpu/kshoot.py all 60 4 >> out/jj/kf$w.log 2>&1 && break; done) & sleep 5; done; wait
for w in 1 2; do NUMBA_NUM_THREADS=2 python3 gpu/kpost.py comp >> out/jj/kc$w.log 2>&1 & done; wait
python3 gpu/kpost.py sound && python3 gpu/kpost.py film; touch out/jj/kf.DONE
