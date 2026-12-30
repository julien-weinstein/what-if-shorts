#!/bin/bash
# all fuel fires of Short #202 (about 25 min on 4 cores)
cd "$(dirname "$0")/.."; mkdir -p out/jj/fire; export VOL=2.7e4 EX=4.6 TAU=.32 COOL=.95 SY=4.5 AMP=100 EPS=.22 SPREAD=2.8 BURST=.6
python3 gpu/jfire.py k100 80 2 170 1.8 > out/jj/fs100.log 2>&1
VOL=5.5e4 SPREAD=2.0 python3 gpu/jfire.py k300 180 2 135 1.8 > out/jj/fs300.log 2>&1
python3 gpu/jfire.py k30 60 2 160 1.7 > out/jj/fs30.log 2>&1
python3 gpu/jfire.py k10 70 2 130 1.7 > out/jj/fs10.log 2>&1
VOL=1.9e4 SPREAD=2.4 python3 gpu/jfire.py k1 258 1 74 1.6 > out/jj/fs1.log 2>&1
touch out/jj/fire/DONE
