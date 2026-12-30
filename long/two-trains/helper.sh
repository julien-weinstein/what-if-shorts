#!/bin/bash
# Extra cloud machine: draws its share of the film. It follows long/two-trains/stage.txt on main ("NAME WHICH PERCENT SAMPLES", one line a job; "wait" = nothing yet; "end" = finished), so new jobs need no message.   bash long/two-trains/helper.sh 3
set -u; R=/home/user/what-if-shorts; HERE=$(cd "$(dirname "$0")/../.." && pwd); [ -e $R ] || ln -s "$HERE" $R; cd $R; n=$1; PY=/home/user/blender-env/bin/python; U=$(git remote get-url origin); L=$(grep "^$n " long/two-trains/share.txt); DATA=$(echo "${L%%|*}" | cut -d' ' -f2-); SETS=$(echo "${L##*|}" | tr -d ' ')
if ! $PY -c "import bpy, cv2, scipy, numba, OpenEXR, PIL" 2>/dev/null; then
  command -v uv >/dev/null || pip install -q uv
  uv venv -q --clear --python 3.13 /home/user/blender-env && uv pip install -q --python $PY bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 numba==0.68.1 opencv-python-headless==5.1.0.95 OpenEXR==3.5.5 pillow==13.0.0 mujoco==4.2.0 scikit-image==0.26.0 warp-lang==1.20.1 || { echo FAILED installing; exit 1; }
  $PY -c "import bpy" || { apt-get update -qq; apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 libice6; $PY -c "import bpy" || { echo FAILED bpy; exit 1; }; }
fi; echo "python ready"; mkdir -p out/tt
for e in base $DATA; do while [ ! -f out/tt/$e.got ]; do bash long/two-trains/simget.sh $e; [ -f out/tt/$e.got ] || sleep 60; done; echo "data $e ready"; done
W=/home/user/tt-push; B=claude/tt-frames-$n; [ -d $W/.git ] || { git clone -q --depth 1 --single-branch -b $B $U $W 2>/dev/null || { mkdir -p $W; git -C $W init -q -b $B; git -C $W remote add origin $U; }; }
git -C $W config user.name "$(git config user.name || echo render)"; git -C $W config user.email "$(git config user.email || echo render@localhost)"; git -C $W config commit.gpgsign false
put() { mkdir -p $W/$1; for j in out/tt/$1/?????.jpg; do [ -f $j ] && [ ! -f $W/$1/$(basename $j) ] && cp $j $W/$1/; done; git -C $W add -A; git -C $W commit -qm "Frames $1 share $n" 2>/dev/null; git -C $W push -q origin $B 2>&1 | tail -1; echo "$(date +%H:%M) $1: $(ls $W/$1 | wc -l) frames pushed"; }
while :; do
  git pull -q --ff-only origin main 2>/dev/null || { git fetch -q origin main; git checkout -q FETCH_HEAD -- gpu long/two-trains blender long/train; }
  grep -q '^end' long/two-trains/stage.txt && { echo ALLDONE; break; }
  J=""; while read -r a b c d; do [ -n "${d:-}" ] && [ ! -f out/tt/$a.fin ] && { J="$a $b $c $d"; break; }; done < long/two-trains/stage.txt
  if [ -z "$J" ]; then echo "$(date +%H:%M) waiting for the next job"; sleep 60; continue; fi
  set -- $J; mkdir -p out/tt/$1; cp -n $W/$1/*.jpg out/tt/$1/ 2>/dev/null; echo "$(date +%H:%M) job $J"; rm -f out/tt/$1.end
  (for t in 1 2 3 4; do SETS=$SETS OUT=out/tt/$1 $PY gpu/t2shoot.py $2 $3 $4 >> out/tt/$1.log 2>&1 && touch out/tt/$1.fin && break; done; touch out/tt/$1.end) &
  while [ ! -f out/tt/$1.end ]; do sleep 45; put $1; done; put $1; [ -f out/tt/$1.fin ] && echo "$1 finished" || { echo "FAILED $1: $(grep -v '|' out/tt/$1.log | tail -3)"; touch out/tt/$1.fin; }
done
