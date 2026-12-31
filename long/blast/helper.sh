#!/bin/bash
# Extra cloud machine for long-form #16. Follows long/blast/stage.txt on main ("NAME PLACES WHICH PERCENT SAMPLES HELPERS"; "end" = finished): simulates what the places need, draws its share, pushes the frames.   bash long/blast/helper.sh 3
set -u; R=/home/user/what-if-shorts; HERE=$(cd "$(dirname "$0")/../.." && pwd); [ -e $R ] || ln -s "$HERE" $R; cd $R; n=$1; PY=/home/user/blender-env/bin/python; U=$(git remote get-url origin)
if ! $PY -c "import bpy, cv2, scipy, numba, OpenEXR, PIL, pyproj, shapely, warp" 2>/dev/null; then
  command -v uv >/dev/null || pip install -q uv
  uv venv -q --clear --python 3.13 /home/user/blender-env && uv pip install -q --python $PY bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 numba==0.68.1 opencv-python-headless==5.1.0.95 OpenEXR==3.5.5 pillow==13.0.0 mujoco==4.2.0 scikit-image==0.26.0 warp-lang==1.20.1 pyproj shapely || { echo FAILED installing; exit 1; }
  $PY -c "import bpy" || { apt-get update -qq; apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 libice6; $PY -c "import bpy" || { echo FAILED bpy; exit 1; }; }
fi; echo "python ready"; mkdir -p out/nb
while [ ! -f out/nb/map.ok ]; do rm -rf /home/user/nb-in; git clone -q --depth 1 --single-branch -b claude/nb-maps $U /home/user/nb-in && $PY long/blast/maps.py unpack /home/user/nb-in && touch out/nb/map.ok || sleep 30; done; echo "maps ready"
[ -f cine/tex/earth2.raw ] || bash cine/setup.sh > out/nb/cine.log 2>&1
W=/home/user/nb-push; B=claude/nb-frames-$n; [ -d $W/.git ] || { git clone -q --depth 1 --single-branch -b $B $U $W 2>/dev/null || { mkdir -p $W; git -C $W init -q -b $B; git -C $W remote add origin $U; }; }
git -C $W config user.name "$(git config user.name || echo render)"; git -C $W config user.email "$(git config user.email || echo render@localhost)"; git -C $W config commit.gpgsign false
put() { mkdir -p $W/$1 $W/logs; grep -v 'cycles\|render  ' out/nb/$1.log 2>/dev/null | tail -25 | cut -c1-400 > $W/logs/$1.txt; for j in out/nb/$1/?????.jpg; do [ -f $j ] && [ ! -f $W/$1/$(basename $j) ] && cp $j $W/$1/; done; git -C $W add -A; git -C $W commit -qm "Frames $1 share $n" 2>/dev/null; git -C $W push -q origin $B 2>&1 | tail -1; echo "$(date +%H:%M) $1: $(ls $W/$1 | wc -l) frames pushed"; }
while :; do
  git pull -q --ff-only origin main 2>/dev/null || { git fetch -q origin main; git checkout -q FETCH_HEAD -- gpu long/blast blender; }
  grep -q '^end' long/blast/stage.txt && { echo ALLDONE; break; }
  J=""; while read -r a p w c s h; do case ",${h:-}," in *,$n,*) [ ! -f out/nb/$a.fin ] && { J="$a $p $w $c $s"; break; };; esac; done < long/blast/stage.txt
  if [ -z "$J" ]; then echo "$(date +%H:%M) waiting for the next job"; sleep 45; continue; fi
  set -- $J; mkdir -p out/nb/$1; cp -n $W/$1/*.jpg out/nb/$1/ 2>/dev/null; echo "$(date +%H:%M) job $J"; bash long/blast/sims.sh ${2//,/ }; rm -f out/nb/$1.end
  if [ "$3" != "-" ]; then
  (for t in 1 2 3 4; do HELPER=$n OUT=out/nb/$1 $PY gpu/nbshoot.py $3 $4 $5 >> out/nb/$1.log 2>&1 && break; done; touch out/nb/$1.end) &
  while [ ! -f out/nb/$1.end ]; do sleep 40; put $1; done; put $1; fi; touch out/nb/$1.fin; tail -1 out/nb/$1.log 2>/dev/null | cut -c1-200
done
