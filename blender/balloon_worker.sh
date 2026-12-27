#!/bin/bash
# one render worker: each shot as soon as its simulation is finished.   setsid nohup bash blender/balloon_worker.sh K &
cd /home/user/what-if-shorts; export OUT=out/wb/f TH=1; mkdir -p $OUT
R() { python3 - "$@" <<'P'
import sys; sys.path.insert(0,'blender'); import balloon_film as F
print(','.join(str(i) for i, x in enumerate(F.FR) if x[0] in sys.argv[1:]))
P
}
for j in "head head" "house house" "city hook roof city" "car car" "bowl bowl"; do set -- $j; k=$1; shift; while [ ! -e out/wb/$k.ok ]; do sleep 10; done; /home/user/blender-env/bin/python blender/balloon.py $(R $*) 60 12 >> out/wb/r_$WK$k.log 2>&1; done
