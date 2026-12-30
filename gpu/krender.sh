#!/bin/bash
# full render of Short #202; safe to start again after a stop. This machine draws the frames in out/jj/klocal.txt, helpers (long/full-tanks) the rest
cd "$(dirname "$0")/.."; mkdir -p out/jj/kf out/jj/kc; find out/jj/kf out/jj/kc -name '*.lock' -delete; export OUT=out/jj/kf
for w in 1 2; do (for t in 1 2 3; do nice -n 3 /home/user/blender-env/bin/python gpu/kshoot.py $(cat out/jj/klocal.txt) 60 4 >> out/jj/kf$w.log 2>&1 && break; done) & sleep 25; done; wait; echo LOCAL done
for t in $(seq 400); do for w in 1 2; do NUMBA_NUM_THREADS=2 python3 gpu/kpost.py comp >> out/jj/kc$w.log 2>&1 & done; wait; [ $(ls out/jj/kc/?????.jpg | wc -l) -ge $(python3 gpu/kfilm.py | tail -1 | cut -d' ' -f1) ] && break; sleep 20; done
python3 gpu/kpost.py sound && python3 gpu/kpost.py film; touch out/jj/kf.DONE
