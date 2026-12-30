#!/bin/bash
# Extra cloud machine: draws one share of the jumbo jet film and pushes the frames as it goes. Safe to run again after a stop.   bash long/big-jet/helper.sh a|b|..
set -u; R=/home/user/what-if-shorts; HERE=$(cd "$(dirname "$0")/../.." && pwd); [ -e $R ] || ln -s "$HERE" $R; cd $R; n=$1; B=claude/jj-frames-$n; DRAW=gpu/jshoot.py; FD=out/jj/f; case $n in t*) export PORT=1 FILM=tfilm; FD=out/jj/tf;; r*) FD=out/jj/redo;; esac; W=/home/user/jj-push-$n; PY=/home/user/blender-env/bin/python; U=$(git remote get-url origin); S=long/big-jet/share_$n.txt
if ! $PY -c "import bpy, cv2, scipy, numba, OpenEXR, PIL, mujoco, skimage, warp" 2>/dev/null; then
  command -v uv >/dev/null || pip install -q uv
  uv venv -q --clear --python 3.13 /home/user/blender-env && uv pip install -q --python $PY bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 numba==0.68.1 opencv-python-headless==5.1.0.95 OpenEXR==3.5.5 pillow==13.0.0 mujoco==4.2.0 scikit-image==0.26.0 warp-lang==1.20.1 || { echo FAILED installing; exit 1; }
  $PY -c "import bpy" || { apt-get update -qq; apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 libice6; $PY -c "import bpy" || { echo FAILED bpy; exit 1; }; }
fi; echo "python ready"
mkdir -p $FD out/mw out/jj/pk
for e in $(head -1 $S | tr ',' ' ') base; do [ -f out/jj/.ready_$e ] && continue
  D=/home/user/jj-data; rm -rf $D; git clone -q --depth 1 --single-branch -b claude/jj-data-$e $U $D || { echo FAILED data $e; exit 1; }
  (cd $D && sha256sum -c --quiet sums && cat data.tar.* | tar x -C $R/out/$([ $e = base ] && echo . || echo jj/pk)) || { echo FAILED unpack $e; exit 1; }; rm -rf $D; [ $e = base ] || { $PY gpu/jpack.py unpack $e && rm -f out/jj/pk/$e.tar.xz; } || { echo FAILED unpack; exit 1; }; touch out/jj/.ready_$e; echo "data $e ready"; done
[ -d $W/.git ] || { rm -rf $W; git clone -q --depth 1 --single-branch -b $B $U $W 2>/dev/null || { mkdir -p $W; git -C $W init -q -b $B; git -C $W remote add origin $U; }; }
git -C $W config user.name "$(git config user.name || echo render)"; git -C $W config user.email "$(git config user.email || echo render@localhost)"; git -C $W config commit.gpgsign false; cp -n $W/*.jpg $FD/ 2>/dev/null
rm -f $FD/*.lock $FD/*.tmp.jpg out/jj/h*.end; F=$(tail -1 $S); T=$(echo $F | tr ',' '\n' | wc -l); NW=$(sed -n 2p $S)
for w in $(seq $NW); do (for t in 1 2 3; do OUT=$FD nice -n 5 $PY $DRAW $F 66 6 >> out/jj/h$w.log 2>&1 && break; done; touch out/jj/h$w.end) & sleep 4; done
while :; do
  last=0; [ $(ls out/jj/h*.end 2>/dev/null | wc -l) = $NW ] && last=1
  for j in $FD/?????.jpg; do b=$(basename $j); [ -f $j ] && [ ! -f $W/$b ] && cp $j $W/; done
  c=$(ls $W/*.jpg 2>/dev/null | wc -l); git -C $W add -A; git -C $W commit -qm "Jumbo jet frames $n: $c of $T"; git -C $W push -q origin $B 2>&1 | tail -2; echo "$(date +%H:%M) $c of $T"; [ $last = 1 ] && break; sleep 90
done; [ $c -ge $T ] && echo ALLDONE || echo "STOPPED at $c of $T: see out/jj/h1.log"
