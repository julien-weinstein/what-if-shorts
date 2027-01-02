#!/bin/bash
# Extra cloud machine for long-form #20. Follows long/saber/stage.txt on main, by itself, until it says "end".   bash long/saber/helper.sh 3
#   sim NAME HELPERS COMMAND ..            runs the command, then puts the folder NAME (under out/) on branch claude/sb-data-<name>
#   draw JOB HELPERS WHICH PCT SPP A,B ..  fetches the data A,B.., draws its share, pushes the frames
set -u; R=/home/user/what-if-shorts; HERE=$(cd "$(dirname "$0")/../.." && pwd); [ -e $R ] || ln -s "$HERE" $R; cd $R; n=$1; PY=/home/user/blender-env/bin/python; U=$(git remote get-url origin)
if ! $PY -c "import bpy, cv2, scipy, numba, OpenEXR, PIL, pyproj, shapely, warp" 2>/dev/null; then
  command -v uv >/dev/null || pip install -q uv
  uv venv -q --clear --python 3.13 /home/user/blender-env && uv pip install -q --python $PY bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 numba==0.68.1 opencv-python-headless==5.1.0.95 OpenEXR==3.5.5 pillow==13.0.0 mujoco==4.2.0 scikit-image==0.26.0 warp-lang==1.20.1 pyproj shapely || { echo FAILED installing; exit 1; }
  $PY -c "import bpy" || { apt-get update -qq; apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libxkbcommon0 libsm6 libice6; $PY -c "import bpy" || { echo FAILED bpy; exit 1; }; }
fi; echo "python ready"; mkdir -p out/nb out/ox out/sb/h out/sb out/tt out/mw; export PATH=/home/user/blender-env/bin:$PATH
while [ ! -f out/nb/map.ok ]; do rm -rf /home/user/nb-in; git clone -q --depth 1 --single-branch -b claude/nb-maps $U /home/user/nb-in && $PY long/blast/maps.py unpack /home/user/nb-in && touch out/nb/map.ok || sleep 30; done; echo "maps ready"
[ -f cine/tex/earth2.raw ] || bash cine/setup.sh > out/sb/h/cine.log 2>&1
W=/home/user/sb-push; B=claude/sb-frames-$n; [ -d $W/.git ] || { git clone -q --depth 1 --single-branch -b $B $U $W 2>/dev/null || { mkdir -p $W; git -C $W init -q -b $B; git -C $W remote add origin $U; }; }
id() { git -C $1 config user.name "$(git config user.name || echo render)"; git -C $1 config user.email "$(git config user.email || echo render@localhost)"; git -C $1 config commit.gpgsign false; }; id $W
put() { mkdir -p $W/$1 $W/logs; grep -v 'cycles\|render  ' out/sb/h/$1.log 2>/dev/null | tail -25 | cut -c1-400 > $W/logs/$1.txt; for j in out/sb/h/$1/?????.jpg; do [ -f $j ] && [ ! -f $W/$1/$(basename $j) ] && cp $j $W/$1/; done; git -C $W add -A; git -C $W commit -qm "Frames $1 share $n" 2>/dev/null; git -C $W push -q origin $B 2>&1 | tail -1; echo "$(date +%H:%M) $1: $(ls $W/$1 | wc -l) frames pushed"; }
send() { D=/home/user/sb-out; k=$(basename $1); rm -rf $D; mkdir -p $D; tar c -C out $1 | split -b 90m - $D/data.tar.; (cd $D; sha256sum data.tar.* > sums; git init -q -b claude/sb-data-$k); id $D; git -C $D add -A; git -C $D commit -qm "Temporary render data: $k"; for t in 1 2 3; do git -C $D push -qf $U claude/sb-data-$k && echo "$k sent $(du -sm $D/.git | cut -f1) MB" && break; sleep 10; done; rm -rf $D; }
while :; do
  git pull -q --ff-only origin main 2>/dev/null || { git fetch -q origin main; git checkout -q FETCH_HEAD -- gpu long/saber blender; }
  grep -q '^end' long/saber/stage.txt && { echo ALLDONE; break; }
  J=""; while read -r k a h c; do case ",${h:-}," in *,$n,*) [ ! -f out/sb/h/$(basename $a).fin ] && { J="$k $a $c"; break; };; esac; done < long/saber/stage.txt
  if [ -z "$J" ]; then echo "$(date +%H:%M) waiting for the next job"; sleep 40; continue; fi
  read -r k a c <<< "$J"; b=$(basename $a); echo "$(date +%H:%M) $k $a"
  if [ $k = sim ]; then (eval "$c") > out/sb/h/$b.log 2>&1; tail -1 out/sb/h/$b.log; mkdir -p $W/logs; tail -25 out/sb/h/$b.log | cut -c1-300 > $W/logs/$b.txt; send $a; put logs_
  else set -- $c; w=$1; p=$2; s=$3; shift 3; mkdir -p out/sb/h/$b; cp -n $W/$b/*.jpg out/sb/h/$b/ 2>/dev/null; bash long/saber/get.sh ${1//,/ }; rm -f out/sb/h/$b.end
  (for t in 1 2 3 4; do HELPER=$n OUT=out/sb/h/$b $PY gpu/sbshoot.py $w $p $s >> out/sb/h/$b.log 2>&1 && break; done; touch out/sb/h/$b.end) &
  while [ ! -f out/sb/h/$b.end ]; do sleep 40; put $b; done; put $b; tail -1 out/sb/h/$b.log | cut -c1-200; fi; touch out/sb/h/$b.fin
done
